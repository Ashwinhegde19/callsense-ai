"""Persistent progress database (SQLite): every request, every sample and its stage, every variant.

The file lives under data/, which Git ignores. A request row is written before the HTTP call is
made, so an attempt that crashes or times out still counts against the daily budget.
"""

from __future__ import annotations

import json
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

STAGES = ("planned", "tts_done", "converted", "asr_done", "cross_checked", "scored", "complete", "failed")
JSON_COLUMNS = ("turns", "voices", "settings", "expected_amounts", "expected_numbers", "quarantine_reasons", "metrics",
                "originals", "coverage", "provider_meta")

SCHEMA = """
CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    provider TEXT NOT NULL, day_utc TEXT NOT NULL, ts_utc REAL NOT NULL,
    kind TEXT NOT NULL,            -- tts | asr
    pool TEXT NOT NULL,            -- tts | asr | reserve
    sample_id TEXT, part INTEGER, attempt INTEGER NOT NULL, model TEXT NOT NULL,
    outcome TEXT NOT NULL,         -- started | ok | http_error | network_error | rate_limited
    http_status INTEGER, detail TEXT, generation_id TEXT, run_id TEXT
);
CREATE INDEX IF NOT EXISTS requests_day ON requests (provider, day_utc);
CREATE TABLE IF NOT EXISTS samples (
    sample_id TEXT PRIMARY KEY, batch TEXT NOT NULL, provider TEXT NOT NULL, created_utc TEXT NOT NULL,
    generation_date TEXT, mode TEXT NOT NULL,            -- utterance | dialogue
    conversation_id TEXT NOT NULL, template_id TEXT NOT NULL, scenario TEXT NOT NULL,
    split_group TEXT NOT NULL, planned_split TEXT NOT NULL,
    transcript TEXT NOT NULL, turns TEXT NOT NULL, voices TEXT NOT NULL, settings TEXT NOT NULL,
    expected_amounts TEXT NOT NULL, expected_numbers TEXT NOT NULL, coverage TEXT NOT NULL,
    text_key TEXT NOT NULL UNIQUE,                       -- hash of text + voices + settings: no duplicates
    stage TEXT NOT NULL, error TEXT,
    tts_model TEXT, asr_model TEXT, originals TEXT, original_format TEXT,
    wav_path TEXT, wav_sha256 TEXT, duration_seconds REAL,
    asr_text TEXT, local_asr_model TEXT, local_asr_text TEXT, provider_meta TEXT,
    metrics TEXT, qc_status TEXT NOT NULL DEFAULT 'pending', quarantine_reasons TEXT NOT NULL DEFAULT '[]',
    verification_status TEXT NOT NULL DEFAULT 'unverified',
    license TEXT NOT NULL, intended_use TEXT NOT NULL, permission_status TEXT NOT NULL, training_permission TEXT NOT NULL,
    updated_utc TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS samples_stage ON samples (provider, stage);
CREATE TABLE IF NOT EXISTS variants (
    variant_id TEXT PRIMARY KEY, sample_id TEXT NOT NULL REFERENCES samples (sample_id),
    family TEXT NOT NULL, condition TEXT NOT NULL, path TEXT NOT NULL, sha256 TEXT NOT NULL,
    duration_seconds REAL NOT NULL, info TEXT NOT NULL, created_utc TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY, provider TEXT NOT NULL, mode TEXT NOT NULL,
    started_utc TEXT NOT NULL, finished_utc TEXT, summary TEXT
);
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def utc_day(timestamp: float | None = None) -> str:
    return datetime.fromtimestamp(time.time() if timestamp is None else timestamp, timezone.utc).strftime("%Y-%m-%d")


class Store:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, timeout=30, isolation_level=None)  # autocommit: every write is durable at once
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    # ---- key/value ----
    def get(self, key: str, default=None):
        row = self.db.execute("SELECT value FROM kv WHERE key = ?", (key,)).fetchone()
        return json.loads(row["value"]) if row else default

    def set(self, key: str, value) -> None:
        self.db.execute("INSERT INTO kv (key, value) VALUES (?, ?) ON CONFLICT (key) DO UPDATE SET value = excluded.value",
                        (key, json.dumps(value, ensure_ascii=False)))

    def delete(self, key: str) -> None:
        self.db.execute("DELETE FROM kv WHERE key = ?", (key,))

    # ---- requests ----
    def start_request(self, provider: str, kind: str, pool: str, sample_id: str | None, part: int | None, attempt: int,
                      model: str, now: float, run_id: str | None) -> int:
        cursor = self.db.execute(
            "INSERT INTO requests (provider, day_utc, ts_utc, kind, pool, sample_id, part, attempt, model, outcome, run_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'started', ?)",
            (provider, utc_day(now), now, kind, pool, sample_id, part, attempt, model, run_id))
        return cursor.lastrowid

    def finish_request(self, request_id: int, outcome: str, http_status: int | None = None, detail: str | None = None,
                       generation_id: str | None = None) -> None:
        self.db.execute("UPDATE requests SET outcome = ?, http_status = ?, detail = ?, generation_id = ? WHERE id = ?",
                        (outcome, http_status, (detail or "")[:500] or None, generation_id, request_id))

    def requests_used(self, provider: str, day: str) -> dict[str, int]:
        """Requests counted against each pool on one UTC day, including failed and unfinished attempts."""
        used = {"tts": 0, "asr": 0, "reserve": 0}
        for row in self.db.execute("SELECT pool, COUNT(*) AS n FROM requests WHERE provider = ? AND day_utc = ? GROUP BY pool", (provider, day)):
            used[row["pool"]] = row["n"]
        used["total"] = sum(used.values())
        return used

    def request_times_since(self, provider: str, since: float) -> list[float]:
        return [row["ts_utc"] for row in self.db.execute(
            "SELECT ts_utc FROM requests WHERE provider = ? AND ts_utc > ? ORDER BY ts_utc", (provider, since))]

    def request_outcomes(self, provider: str, day: str | None = None, run_id: str | None = None) -> list[sqlite3.Row]:
        query, args = "SELECT kind, pool, outcome, http_status, COUNT(*) AS n FROM requests WHERE provider = ?", [provider]
        if day:
            query, args = query + " AND day_utc = ?", args + [day]
        if run_id:
            query, args = query + " AND run_id = ?", args + [run_id]
        return self.db.execute(query + " GROUP BY kind, pool, outcome, http_status ORDER BY kind, pool, outcome", args).fetchall()

    # ---- samples ----
    def add_sample(self, row: dict) -> bool:
        """Insert a planned sample. Returns False when the same text, voices and settings already exist."""
        row = {**row, "updated_utc": utc_now()}
        for key in JSON_COLUMNS:
            if key in row and not isinstance(row[key], str):
                row[key] = json.dumps(row[key], ensure_ascii=False)
        columns = ", ".join(row)
        try:
            self.db.execute(f"INSERT INTO samples ({columns}) VALUES ({', '.join('?' * len(row))})", list(row.values()))
        except sqlite3.IntegrityError:
            return False
        return True

    def update_sample(self, sample_id: str, **changes) -> None:
        changes["updated_utc"] = utc_now()
        for key in JSON_COLUMNS:
            if key in changes and changes[key] is not None and not isinstance(changes[key], str):
                changes[key] = json.dumps(changes[key], ensure_ascii=False)
        assignments = ", ".join(f"{key} = ?" for key in changes)
        self.db.execute(f"UPDATE samples SET {assignments} WHERE sample_id = ?", [*changes.values(), sample_id])

    @staticmethod
    def _decode(row: sqlite3.Row) -> dict:
        sample = dict(row)
        for key in JSON_COLUMNS:
            if sample.get(key) is not None:
                sample[key] = json.loads(sample[key])
        return sample

    def sample(self, sample_id: str) -> dict | None:
        row = self.db.execute("SELECT * FROM samples WHERE sample_id = ?", (sample_id,)).fetchone()
        return self._decode(row) if row else None

    def samples(self, provider: str | None = None, stages: tuple[str, ...] | None = None, batch: str | None = None) -> list[dict]:
        query, args = "SELECT * FROM samples WHERE 1 = 1", []
        if provider:
            query, args = query + " AND provider = ?", args + [provider]
        if stages:
            query, args = query + f" AND stage IN ({', '.join('?' * len(stages))})", args + list(stages)
        if batch:
            query, args = query + " AND batch = ?", args + [batch]
        return [self._decode(row) for row in self.db.execute(query + " ORDER BY created_utc, sample_id", args)]

    def count_by(self, column: str, provider: str | None = None, batch: str | None = None) -> dict[str, int]:
        assert column in ("stage", "qc_status", "verification_status", "template_id", "planned_split", "mode", "scenario")
        query, args = f"SELECT {column} AS k, COUNT(*) AS n FROM samples WHERE 1 = 1", []
        if provider:
            query, args = query + " AND provider = ?", args + [provider]
        if batch:
            query, args = query + " AND batch = ?", args + [batch]
        return {row["k"]: row["n"] for row in self.db.execute(query + f" GROUP BY {column}", args)}

    # ---- variants ----
    def add_variant(self, row: dict) -> None:
        row = {**row, "info": json.dumps(row["info"], ensure_ascii=False), "created_utc": utc_now()}
        self.db.execute(f"INSERT OR REPLACE INTO variants ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})", list(row.values()))

    def variants(self, sample_id: str | None = None) -> list[dict]:
        query, args = "SELECT * FROM variants", []
        if sample_id:
            query, args = query + " WHERE sample_id = ?", [sample_id]
        return [{**dict(row), "info": json.loads(row["info"])} for row in self.db.execute(query + " ORDER BY variant_id", args)]

    # ---- runs ----
    def start_run(self, run_id: str, provider: str, mode: str) -> None:
        self.db.execute("INSERT INTO runs (run_id, provider, mode, started_utc) VALUES (?, ?, ?, ?)", (run_id, provider, mode, utc_now()))

    def finish_run(self, run_id: str, summary: dict) -> None:
        self.db.execute("UPDATE runs SET finished_utc = ?, summary = ? WHERE run_id = ?",
                        (utc_now(), json.dumps(summary, ensure_ascii=False), run_id))

    def runs(self, provider: str | None = None) -> list[dict]:
        query, args = "SELECT * FROM runs", []
        if provider:
            query, args = query + " WHERE provider = ?", [provider]
        return [{**dict(row), "summary": json.loads(row["summary"]) if row["summary"] else None}
                for row in self.db.execute(query + " ORDER BY started_utc", args)]
