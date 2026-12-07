"""Simulated clients for the streaming server, and the scenarios that exercise it.

A client generates a synthetic tone, streams it as 20 ms chunks in real time over a
WebSocket, and checks everything the server reports back:

- every processed block has the hash the client expects, so no audio was lost, repeated,
  reordered, or mixed with another session's audio;
- how long each block took from the moment its audio was due to the moment its result
  arrived;
- how often the server asked the client to wait, and how late chunks were sent as a result.

Run as a script, it starts a local server, runs two clients at the same time under one
or more scenarios, and prints a report. No speech model, external service, or recorded
audio is used. Standard library only.

Usage, from the repository root:
    stream_clients.py [--scenario all] [--json results.json]
    stream_clients.py --connect 127.0.0.1:8765 --scenario normal
"""

import argparse
import asyncio
import hashlib
import importlib.util
import json
import math
import struct
import sys
import time
from pathlib import Path


def _load(name: str):
    """Load a sibling script as a module. The scripts folder is not a package."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


simulator = _load("stream_simulator")
ws_protocol = _load("ws_protocol")
stream_server = _load("stream_server")

CHUNK_BYTES = stream_server.CHUNK_BYTES
START = {"type": "start", "sample_rate_hz": simulator.SAMPLE_RATE_HZ, "channels": 1, "sample_format": "s16le", "chunk_ms": simulator.CHUNK_MS}


def tone(frequency_hz: float, samples: int, amplitude: float = 0.5) -> bytes:
    """A sine tone as 16 kHz mono signed 16-bit little-endian PCM."""
    step = 2 * math.pi * frequency_hz / simulator.SAMPLE_RATE_HZ
    return struct.pack(f"<{samples}h", *(round(32767 * amplitude * math.sin(step * n)) for n in range(samples)))


def _percentile(values: list[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, round(fraction * (len(ordered) - 1)))]


async def run_client(
    host: str,
    port: int,
    name: str,
    audio: bytes,
    delay_ms: float | None = None,
    cooperative: bool = True,
    real_time: bool = True,
    disconnect_after_ms: float | None = None,
    keep_blocks: bool = False,
) -> dict:
    """Stream one piece of audio and return what happened.

    cooperative: stop sending while the server signals backpressure, as a well-behaved
    client should. A client that is not cooperative keeps sending and relies on the
    connection itself to slow it down.
    disconnect_after_ms: drop the connection without warning after this long.
    keep_blocks: also return every per-block message the server sent.
    """
    chunks = [audio[start : start + CHUNK_BYTES] for start in range(0, len(audio), CHUNK_BYTES)]
    result: dict = {
        "name": name, "status": "unknown", "close_code": None, "samples_total": len(audio) // 2, "chunks_total": len(chunks),
        "chunks_sent": 0, "samples_sent": 0, "blocks": 0, "blocks_matching": 0, "backpressure_signals": 0, "overload_notice": None, "error": None, "done": None,
    }
    if keep_blocks:
        result["block_messages"] = []
    checked_bytes = 0  # how much of the audio the server's blocks have covered so far
    latencies: list[float] = []
    lateness: list[float] = []
    queue_chunks: list[int] = []
    may_send = asyncio.Event()
    may_send.set()
    stop_sending = asyncio.Event()

    ws = await ws_protocol.connect(host, port)
    start = dict(START)
    if delay_ms is not None:
        start["simulated_delay_ms"] = delay_ms
    await ws.send_text(json.dumps(start))
    started_at = time.perf_counter()  # the moment the first chunk is due

    def due(chunk_index: int) -> float:
        return started_at + chunk_index * simulator.CHUNK_MS / 1000 if real_time else started_at

    async def send() -> None:
        for index, chunk in enumerate(chunks):
            wait = due(index) - time.perf_counter()
            if wait > 0:
                await asyncio.sleep(wait)
            if disconnect_after_ms is not None and 1000 * (time.perf_counter() - started_at) >= disconnect_after_ms:
                ws.abort()
                result["status"] = "client_disconnected"
                return
            if cooperative:
                await may_send.wait()  # the chunk stays with the client until the server has room
            if stop_sending.is_set():
                return
            await ws.send_bytes(chunk)
            lateness.append(1000 * (time.perf_counter() - due(index)))
            result["chunks_sent"] += 1
            result["samples_sent"] += len(chunk) // 2
        await ws.send_text(json.dumps({"type": "end"}))

    async def receive() -> None:
        nonlocal checked_bytes
        while True:
            message = json.loads(await ws.receive())
            kind = message.get("type")
            if kind == "ready":
                result["session_id"] = message["session_id"]
            elif kind == "block":
                # The block must be exactly the next stretch of this client's own audio.
                mine = audio[checked_bytes : checked_bytes + message["samples"] * 2]
                checked_bytes += len(mine)
                last_chunk = max(0, (checked_bytes - 1) // CHUNK_BYTES)
                latencies.append(1000 * (time.perf_counter() - due(last_chunk)))
                queue_chunks.append(message["queue_chunks"])
                result["blocks"] += 1
                result["blocks_matching"] += message["block"] == result["blocks"] - 1 and message["sha256"] == hashlib.sha256(mine).hexdigest()
                if keep_blocks:
                    result["block_messages"].append(message)
            elif kind == "backpressure":
                result["backpressure_signals"] += message["state"] == "on"
                if message["state"] == "on":
                    may_send.clear()
                else:
                    may_send.set()
            elif kind == "overload":
                result["overload_notice"] = {"lag_ms": message["lag_ms"], "max_lag_ms": message["max_lag_ms"], "at_ms": 1000 * (time.perf_counter() - started_at)}
                stop_sending.set()
                may_send.set()  # wake the sender so that it can stop
            elif kind == "done":
                result["done"] = message
            elif kind == "error":
                result["error"] = message
                stop_sending.set()
                may_send.set()

    sender = asyncio.create_task(send())
    receiver = asyncio.create_task(receive())
    try:
        await asyncio.wait({sender, receiver}, return_when=asyncio.FIRST_COMPLETED)
        if sender.done() and result["status"] != "client_disconnected":
            await receiver  # wait for the server's results and its close
    except ws_protocol.ConnectionClosed as error:
        result["close_code"] = error.code
    finally:
        for task in (sender, receiver):
            if not task.done():
                task.cancel()
        outcomes = await asyncio.gather(sender, receiver, return_exceptions=True)
        for outcome in outcomes:
            if isinstance(outcome, ws_protocol.ConnectionClosed) and result["close_code"] is None:
                result["close_code"] = outcome.code
        if result["status"] != "client_disconnected":
            await ws.close()

    done = result["done"] or {}
    processed = done.get("processed_samples", 0)
    if result["status"] != "client_disconnected":
        result["status"] = done.get("status") or ("error" if result["error"] else "connection_closed")
    result.update(
        samples_accepted=done.get("accepted_samples", 0),
        samples_processed=processed,
        samples_not_accepted=result["samples_total"] - done.get("accepted_samples", 0) if done else None,
        # Every block hash matched, and the server's hash of all processed audio equals the client's hash of the same samples.
        audio_intact=bool(done) and result["blocks"] == result["blocks_matching"] == done.get("blocks") and done.get("sha256") == hashlib.sha256(audio[: processed * 2]).hexdigest(),
        last_block_samples=done.get("last_block_samples"),
        latency_ms_mean=sum(latencies) / len(latencies) if latencies else 0.0,
        latency_ms_p50=_percentile(latencies, 0.5),
        latency_ms_p95=_percentile(latencies, 0.95),
        latency_ms_max=max(latencies, default=0.0),
        latency_ms_first=latencies[0] if latencies else 0.0,
        latency_ms_last=latencies[-1] if latencies else 0.0,
        send_lateness_ms_mean=sum(lateness) / len(lateness) if lateness else 0.0,
        send_lateness_ms_max=max(lateness, default=0.0),
        queue_chunks_seen_max=max(queue_chunks, default=0),
        duration_ms=1000 * (time.perf_counter() - started_at),
    )
    return result


# The two test signals: different pitch and different length, so that neither ends on a
# chunk or block boundary and one session's audio cannot be mistaken for the other's.
SIGNAL_A = {"name": "A (440 Hz)", "frequency_hz": 440.0, "samples": 161_120}  # 10.07 s
SIGNAL_B = {"name": "B (880 Hz)", "frequency_hz": 880.0, "samples": 152_480}  # 9.53 s

SCENARIOS = {
    "normal": {
        "title": "Normal: both clients at 50 ms per block",
        "max_lag_ms": 2000.0, "clients": [{"delay_ms": 50}, {"delay_ms": 50}],
    },
    "overload-wait": {
        "title": "Overloaded, backpressure only: both clients at 150 ms per block, no lag limit",
        "max_lag_ms": None, "clients": [{"delay_ms": 150}, {"delay_ms": 150}],
    },
    "overload-reject": {
        "title": "Overloaded, with a 2 second lag limit: both clients at 150 ms per block",
        "max_lag_ms": 2000.0, "clients": [{"delay_ms": 150}, {"delay_ms": 150}],
    },
    "isolation": {
        "title": "Isolation: client A at 50 ms and client B at 150 ms, at the same time",
        "max_lag_ms": 2000.0, "clients": [{"delay_ms": 50}, {"delay_ms": 150}],
    },
    "disconnect": {
        "title": "Disconnection: client B drops its connection after 3 seconds",
        "max_lag_ms": 2000.0, "clients": [{"delay_ms": 50}, {"delay_ms": 50, "disconnect_after_ms": 3000}],
    },
}


async def run_scenario(key: str, connect: tuple[str, int] | None = None) -> dict:
    """Run both clients at once, against a fresh local server unless connect names one."""
    scenario = SCENARIOS[key]
    signals = [SIGNAL_A, SIGNAL_B]
    audio = [tone(signal["frequency_hz"], signal["samples"]) for signal in signals]

    async def clients(host: str, port: int) -> list[dict]:
        return list(await asyncio.gather(*(run_client(host, port, signal["name"], sound, **options) for signal, sound, options in zip(signals, audio, scenario["clients"]))))

    if connect is not None:
        return {"scenario": key, "title": scenario["title"], "clients": await clients(*connect), "server_sessions": None, "open_sessions_after": None}
    config = stream_server.ServerConfig(port=0, max_lag_ms=scenario["max_lag_ms"])
    async with stream_server.StreamServer(config) as server:
        results = await clients(config.host, server.port)
        for _ in range(100):  # give the server a moment to finish closing sessions
            if not server.sessions:
                break
            await asyncio.sleep(0.02)
        return {
            "scenario": key, "title": scenario["title"], "queue_limit_chunks": config.queue_chunks, "max_lag_ms": config.max_lag_ms,
            "clients": results, "server_sessions": sorted(server.finished, key=lambda s: s["session_id"]), "open_sessions_after": len(server.sessions),
        }


def print_report(outcome: dict) -> None:
    print(f"\n== {outcome['title']}")
    rows = [
        ("status", lambda c, s: c["status"]),
        ("close code", lambda c, s: c["close_code"]),
        ("audio sent / total (s)", lambda c, s: f"{c['samples_sent'] / 16000:.2f} / {c['samples_total'] / 16000:.2f}"),
        ("accepted by server (s)", lambda c, s: f"{(s or {}).get('accepted_samples', c['samples_accepted']) / 16000:.2f}"),
        ("processed by server (s)", lambda c, s: f"{(s or {}).get('processed_samples', c['samples_processed']) / 16000:.2f}"),
        ("blocks / last block (ms)", lambda c, s: f"{(s or {}).get('blocks', c['blocks'])} / {simulator.to_ms((s or {}).get('last_block_samples') or 0):.0f}"),
        ("processed audio matches sent", lambda c, s: ("yes" if c["audio_intact"] else "NO") if c["done"] else "not confirmed"),
        ("RTF, full blocks", lambda c, s: f"{s['rtf_full_blocks_mean']:.2f}" if s else "-"),
        ("latency ms: mean / p95 / max", lambda c, s: f"{c['latency_ms_mean']:.0f} / {c['latency_ms_p95']:.0f} / {c['latency_ms_max']:.0f}"),
        ("queue max (chunks)", lambda c, s: s["queue_max_chunks"] if s else c["queue_chunks_seen_max"]),
        ("backpressure: times / total ms", lambda c, s: f"{s['backpressure_events']} / {s['backpressure_ms']:.0f}" if s else c["backpressure_signals"]),
        ("chunk sent late, max (ms)", lambda c, s: f"{c['send_lateness_ms_max']:.0f}"),
        ("overload notice at (ms)", lambda c, s: f"{c['overload_notice']['at_ms']:.0f}" if c["overload_notice"] else "-"),
        ("discarded by server (s)", lambda c, s: f"{s['discarded_samples'] / 16000:.2f}" if s else "-"),
    ]
    sessions = {s["session_id"]: s for s in outcome["server_sessions"] or []}
    by_client = [sessions.get(c.get("session_id")) for c in outcome["clients"]]
    width = 30
    print(f"{'':{width}} " + " ".join(f"{c['name']:>22}" for c in outcome["clients"]))
    for label, value in rows:
        print(f"{label:{width}} " + " ".join(f"{str(value(c, s)):>22}" for c, s in zip(outcome["clients"], by_client)))
    if outcome["open_sessions_after"] is not None:
        print(f"{'sessions still open afterwards':{width}} {outcome['open_sessions_after']:>22}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run two simulated clients against the streaming server")
    parser.add_argument("--scenario", default="all", choices=["all", *SCENARIOS], help="Which scenario to run (default all)")
    parser.add_argument("--connect", metavar="HOST:PORT", help="Use a server that is already running instead of starting one")
    parser.add_argument("--json", type=Path, help="Write the full results to this file")
    arguments = parser.parse_args()
    connect = None
    if arguments.connect:
        host, _, port = arguments.connect.rpartition(":")
        connect = (host, int(port))
    outcomes = []
    for key in SCENARIOS if arguments.scenario == "all" else [arguments.scenario]:
        outcome = asyncio.run(run_scenario(key, connect))
        outcomes.append(outcome)
        print_report(outcome)
    if arguments.json:
        arguments.json.write_text(json.dumps(outcomes, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
