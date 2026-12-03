"""The resumable generation loop: plan, synthesise, convert, recognise, cross-check, score, degrade.

Every step writes its result to the progress database before the next step starts, so an
interrupted run continues where it stopped and never repeats a request that already produced an
output. A first attempt is charged to its pool; a retry is charged to the reserve. The run stops
at the first sign that free access has ended (HTTP 402, 401 or 403, or a catalogue price that is
no longer zero) and records a halt that only a person clears. There is no fallback model.
"""

from __future__ import annotations

import dataclasses
import random
import time
from decimal import Decimal, InvalidOperation
from pathlib import Path

from . import audio, licensing, planning, qc, scoring, variants
from .budget import Budget, BudgetExhausted
from .config import Settings
from .localasr import LocalAsr, LocalAsrUnavailable
from .providers import Provider, ProviderError
from .store import Store, utc_day, utc_now

STAGE_ORDER = ["planned", "tts_done", "converted", "asr_done", "cross_checked", "scored", "complete"]


class Halt(Exception):
    """Free access cannot be confirmed. Nothing more is requested until a person clears the halt."""


class SampleFailed(Exception):
    pass


def _decimal(value) -> Decimal | None:
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


class Runner:
    def __init__(self, settings: Settings, store: Store, provider: Provider, budget: Budget, licence: dict,
                 local_asr: LocalAsr | None = None, sleep=time.sleep, log=print):
        self.settings, self.store, self.provider, self.budget, self.licence = settings, store, provider, budget, licence
        self.local_asr, self.sleep, self.log = local_asr, sleep, log
        self.inference_calls = 0
        self.name = provider.name

    # ------------------------------------------------------------------ guards
    def halt_reason(self) -> str | None:
        halt = self.store.get(f"halt:{self.name}")
        if halt:
            return f"halted at {halt['at']}: {halt['reason']}"
        alert = self.store.get(f"cost_alert:{self.name}")
        if alert:
            return f"cost alert at {alert['at']}: {alert['detail']}"
        return None

    def _halt(self, reason: str) -> None:
        self.store.set(f"halt:{self.name}", {"reason": reason, "at": utc_now()})
        raise Halt(reason)

    def preflight(self, uses: tuple[str, ...]) -> dict:
        """Everything that must hold before the first request. Returns the evidence for the report."""
        reason = self.halt_reason()
        if reason:
            raise Halt(reason)
        cfg = self.provider.config
        if not cfg.enabled:
            raise Halt(f"provider {self.name} is disabled: {cfg.disabled_reason}")
        for use in uses:
            licensing.require(self.licence, self.name, (cfg.tts_model, cfg.asr_model), use)
        free = self.provider.check_free()
        if not free["free"]:
            self._halt(f"free access not confirmed: {free['models']}")
        try:
            account = self.provider.account()
        except ProviderError as error:
            self._halt(f"cannot read the account's spend, so cost cannot be verified: {error}")
        except (KeyError, ValueError) as error:
            self._halt(f"unreadable account response: {error!r}")
        limit = account.get("daily_limit")
        self.budget.set_account_limit(limit if isinstance(limit, int) else None,
                                      account.get("daily_remaining") if isinstance(account.get("daily_remaining"), int) else None)
        return {"free_check": free, "account_before": account}

    def _recheck_price(self) -> None:
        free = self.provider.check_free()
        if not free["free"]:
            self._halt(f"price check during the run: free access removed: {free['models']}")

    # ------------------------------------------------------------------ one request
    def _call(self, kind: str, sample_id: str, part: int | None, fn):
        model = self.provider.config.tts_model if kind == "tts" else self.provider.config.asr_model
        attempts = self.settings.max_attempts
        last = ""
        for attempt in range(1, attempts + 1):
            if self.inference_calls and self.inference_calls % self.settings.price_recheck_every == 0:
                self._recheck_price()
            request_id = self.budget.acquire(kind, model, sample_id, part, attempt)
            self.inference_calls += 1
            try:
                result = fn()
            except ProviderError as error:
                last = str(error)
                outcome = {"rate_limited": "rate_limited", "retry": "network_error" if error.status is None else "http_error"}.get(error.kind, "http_error")
                self.budget.finish(request_id, outcome, error.status, last)
                if error.kind == "stop":
                    self._halt(f"{self.name} refused a request ({error.status}): {last[:300]}")
                if error.kind == "reject":
                    raise SampleFailed(f"{kind} rejected: {last[:300]}") from None
                if error.kind == "rate_limited" and ((error.retry_after or 0) > 300 or "day" in last.lower()):
                    raise BudgetExhausted("account", f"{self.name}: the account's daily limit looks reached: {last[:200]}") from None
                self.sleep(min(error.retry_after if error.retry_after is not None else 2.0 ** attempt, 120.0))
                continue
            except BaseException:
                self.budget.finish(request_id, "network_error", None, "interrupted")  # still counted
                raise
            self.budget.finish(request_id, "ok", 200, None, getattr(result, "generation_id", None))
            return result
        raise SampleFailed(f"{kind} failed after {attempts} attempts: {last[:300]}")

    # ------------------------------------------------------------------ stages
    def _tts(self, sample: dict) -> None:
        sid, fmt = sample["sample_id"], self.settings.response_format
        folder = self.settings.dataset_dir / "original"
        originals = list(sample.get("originals") or [])
        for index in range(len(originals), len(sample["turns"])):
            turn = sample["turns"][index]
            path = folder / f"{sid}_p{index}.{fmt}"
            generation_id = None
            if path.exists() and path.stat().st_size > 0:  # written before a crash: adopt it, do not ask again
                data = path.read_bytes()
            else:
                voice = sample["voices"][turn["speaker"]]
                text = planning.compose(turn)
                result = self._call("tts", sid, index, lambda: self.provider.speech(text, voice["voice_id"], None, 1.0, fmt))
                if len(result.audio) < 500:
                    raise SampleFailed(f"speech response too small ({len(result.audio)} bytes)")
                audio.write_atomic(path, result.audio)
                data, generation_id = result.audio, result.generation_id
            originals.append({"part": index, "path": str(path), "format": fmt, "bytes": len(data), "sha256": audio.sha256_bytes(data),
                              "generation_id": generation_id, "text_sent": planning.compose(turn), "voice_key": turn["voice_key"]})
            self.store.update_sample(sid, originals=originals)
        self.store.update_sample(sid, stage="tts_done", generation_date=utc_day(), original_format=fmt)

    def _convert(self, sample: dict) -> None:
        sid = sample["sample_id"]
        try:
            parts = [audio.decode_to_samples(Path(o["path"]).read_bytes(), o["format"]) for o in sample["originals"]]
        except ValueError as error:
            raise SampleFailed(f"conversion: {error}") from None
        rng = random.Random(sid)
        pauses = [rng.randint(*self.settings.dialogue_pause_ms) for _ in range(len(parts) - 1)]
        samples = audio.join(parts, pauses)
        path = self.settings.dataset_dir / "wav16k" / f"{sid}.wav"
        audio.write_wav(path, samples)
        info = scoring.inspector().inspect_wav(path)
        stats = audio.stats(samples)
        self.store.update_sample(sid, stage="converted", wav_path=str(path), wav_sha256=audio.sha256_file(path),
                                 duration_seconds=round(info["duration_seconds"], 2), metrics={"audio": {**stats, "pauses_ms": pauses}})

    def _asr(self, sample: dict) -> None:
        data = Path(sample["wav_path"]).read_bytes()
        result = self._call("asr", sample["sample_id"], None, lambda: self.provider.transcribe(data, "wav"))
        meta = {**(sample.get("provider_meta") or {}), "asr_generation_id": result.generation_id, "asr_response": result.raw}
        self.store.update_sample(sample["sample_id"], stage="asr_done", asr_text=result.text, provider_meta=meta)

    def _local(self, sample: dict) -> None:
        changes: dict = {"stage": "cross_checked"}
        if self.local_asr is not None:
            try:
                changes.update(local_asr_text=self.local_asr.transcribe(sample["wav_path"]), local_asr_model=self.local_asr.description)
            except LocalAsrUnavailable as error:
                self.log(f"local ASR unavailable, cross-check skipped: {error}")
                self.local_asr = None
        self.store.update_sample(sample["sample_id"], **changes)

    def _score(self, sample: dict) -> None:
        audio_stats = (sample.get("metrics") or {}).get("audio")
        metrics, reasons, status = qc.evaluate(sample, self.settings, audio_stats)
        self.store.update_sample(sample["sample_id"], stage="scored", metrics=metrics, quarantine_reasons=reasons,
                                 qc_status="quarantined" if reasons else "pass", verification_status=status)

    def _variants(self, sample: dict) -> None:
        if sample["qc_status"] == "pass":
            try:
                variants.make(self.store.sample(sample["sample_id"]), self.settings, self.store)
            except Exception as error:  # a missing encoder must not lose a good clip
                metrics = {**sample["metrics"], "variant_error": f"{type(error).__name__}: {error}"[:300]}
                self.store.update_sample(sample["sample_id"], metrics=metrics)
        self.store.update_sample(sample["sample_id"], stage="complete")

    def process(self, sample_id: str) -> str:
        """Advance one sample as far as the budget allows. Returns its stage."""
        steps = {"planned": self._tts, "tts_done": self._convert, "converted": self._asr, "asr_done": self._local,
                 "cross_checked": self._score, "scored": self._variants}
        while True:
            sample = self.store.sample(sample_id)
            step = steps.get(sample["stage"])
            if step is None:
                return sample["stage"]
            try:
                step(sample)
            except SampleFailed as error:
                self.store.update_sample(sample_id, stage="failed", error=f"{sample['stage']}: {error}")
                return "failed"

    # ------------------------------------------------------------------ pools and planning
    def pending_needs(self, batch_prefix: str) -> tuple[int, int]:
        tts = asr = 0
        for sample in self.store.samples(self.name):
            if not sample["batch"].startswith(batch_prefix) or sample["stage"] in ("complete", "failed"):
                continue
            rank = STAGE_ORDER.index(sample["stage"])
            if rank < STAGE_ORDER.index("tts_done"):
                tts += len(sample["turns"]) - len(sample.get("originals") or [])
            if rank < STAGE_ORDER.index("asr_done"):
                asr += 1
        return tts, asr

    def requeue_failed(self) -> int:
        count = 0
        for sample in self.store.samples(self.name, ("failed",)):
            if sample.get("asr_text") is not None:
                stage = "asr_done"
            elif sample.get("wav_sha256"):
                stage = "converted"
            elif sample.get("originals") and len(sample["originals"]) == len(sample["turns"]):
                stage = "tts_done"
            else:
                stage = "planned"
            self.store.update_sample(sample["sample_id"], stage=stage, error=None)
            count += 1
        return count

    # ------------------------------------------------------------------ a run
    def run(self, mode: str, max_new: int | None = None, plan_new: bool = True) -> dict:
        assert mode in ("pilot", "daily", "resume")
        batch_prefix = "pilot" if mode == "pilot" else "daily"
        if mode == "resume":
            # Unfinished samples carry the use they were planned for; each of those uses must still be cleared.
            batch_prefix = ""
            pending = [s for s in self.store.samples(self.name) if s["stage"] not in ("complete", "failed")]
            if not pending:
                return {"run_id": None, "provider": self.name, "mode": mode, "stopped_because": "nothing to resume", "queue": 0}
            uses = tuple(sorted({s["intended_use"] for s in pending}))
            use = "+".join(uses)
        else:
            use = "pilot_test" if mode == "pilot" else self.settings.intended_use
            uses = (use,)
            self.settings = dataclasses.replace(self.settings, intended_use=use)
            if mode == "pilot":
                self.settings = dataclasses.replace(self.settings, dialogue_share=self.settings.pilot_dialogue_share,
                                                    max_dialogue_turns=self.settings.pilot_max_dialogue_turns)
        settings = self.settings
        evidence = self.preflight(uses)
        run_id = f"{mode}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}"
        self.store.start_run(run_id, self.name, mode)
        self.budget.run_id = run_id
        summary: dict = {"run_id": run_id, "provider": self.name, "mode": mode, "use": use, **evidence,
                         "budget_before": self.budget.used(), "quota": dataclasses.asdict(self.budget.quota), "stopped_because": "finished"}
        exhausted: set[str] = set()
        try:
            if plan_new and mode != "resume":
                cap = max_new
                if mode == "pilot":
                    already = sum(1 for s in self.store.samples(self.name) if s["batch"].startswith("pilot") and s["stage"] != "failed")
                    cap = max(0, settings.pilot_max_clips - already)
                    cap = cap if max_new is None else min(cap, max_new)
                pending_tts, pending_asr = self.pending_needs(batch_prefix)
                planned = planning.plan(
                    settings, self.store, self.name, (self.provider.config.tts_model, self.provider.config.asr_model),
                    f"{batch_prefix}-{utc_day()}", self.budget.remaining("tts") - pending_tts, self.budget.remaining("asr") - pending_asr,
                    self.licence, max_samples=cap)
                summary["planned"] = {"samples": len(planned["planned"]), "dropped": planned["dropped"], "attempts": planned["attempts"]}
            queue = [s["sample_id"] for s in self.store.samples(self.name)
                     if s["batch"].startswith(batch_prefix) and s["stage"] not in ("complete", "failed")]
            summary["queue"] = len(queue)
            for sample_id in queue:
                try:
                    self.process(sample_id)
                except BudgetExhausted as error:
                    exhausted.add(error.pool)
                    self.log(str(error))
                    if {"tts", "asr"} <= exhausted or "account" in exhausted:
                        summary["stopped_because"] = f"budget exhausted: {sorted(exhausted)}"
                        break
        except Halt as error:
            summary["stopped_because"] = f"halt: {error}"
        finally:
            self.sleep(self.settings.usage_settle_seconds)
            summary.update(self._cost_check(summary.get("account_before")))
            summary["budget_after"] = self.budget.used()
            summary["requests_this_run"] = [dict(row) for row in self.store.request_outcomes(self.name, run_id=run_id)]
            counts = self.store.count_by("stage", self.name)
            summary["stages"] = counts
            self.store.finish_run(run_id, summary)
        return summary

    def _cost_check(self, before: dict | None) -> dict:
        """Compare the provider's own spend counter before and after the run. Anything above zero halts everything."""
        out: dict = {}
        try:
            after = self.provider.account()
        except (ProviderError, KeyError, ValueError) as error:
            out["cost_check"] = {"ok": False, "detail": f"could not read the account after the run: {error}"}
            return out
        out["account_after"] = after
        spent_before, spent_after = _decimal((before or {}).get("spend")), _decimal(after.get("spend"))
        if spent_before is None or spent_after is None:
            out["cost_check"] = {"ok": False, "detail": "spend counter missing"}
        else:
            delta = spent_after - spent_before
            out["cost_check"] = {"ok": delta == 0, "spend_before": str(spent_before), "spend_after": str(spent_after), "delta": str(delta),
                                 "counter": after.get("spend_field")}
            if delta != 0:
                detail = f"spend counter rose by {delta} during run ({spent_before} -> {spent_after})"
                self.store.set(f"cost_alert:{self.name}", {"at": utc_now(), "detail": detail})
        return out
