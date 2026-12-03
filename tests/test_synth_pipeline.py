"""Tests for the daily synthetic speech pipeline (research/synthetic_speech/pipeline).

No test calls a real service: providers get a fake transport or are replaced by a fake client,
and audio is generated in temporary folders. Needs numpy and ffmpeg.
"""

import base64
import dataclasses
import io
import json
import math
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research" / "synthetic_speech"))

import numpy as np  # noqa: E402

from pipeline import audio, licensing, manifest, planning, qc, report  # noqa: E402
from pipeline import providers as P  # noqa: E402
from pipeline.budget import Budget, BudgetExhausted  # noqa: E402
from pipeline.config import PROVIDERS, Quota, Settings  # noqa: E402
from pipeline.runner import Halt, Runner  # noqa: E402
from pipeline.store import Store  # noqa: E402


class Clock:
    def __init__(self):
        self.now = 1_800_000_000.0

    def time(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


def tone(seconds: float, amplitude: float = 0.3) -> np.ndarray:
    t = np.arange(int(audio.SR * seconds)) / audio.SR
    return (amplitude * np.sin(2 * math.pi * 220 * t)).astype(np.float32)


def sample_row(**changes) -> dict:
    row = {
        "sample_id": "synfish-test", "transcript": "आपकी EMI पच्चीस हज़ार रुपये है", "duration_seconds": 3.0,
        "expected_amounts": [{"value_inr": 25000, "form": "hi_standard"}], "turns": [{"style": "calm", "pace": "normal"}],
        "asr_text": "आपकी EMI पच्चीस हज़ार रुपये है", "local_asr_text": "आपकी EMI पच्चीस हज़ार रुपये है",
    }
    return {**row, **changes}


class FakeProvider(P.Provider):
    """Stands in for a gateway. Speech is a tone; recognition returns the intended transcript from the store."""

    def __init__(self, store: Store, name="openrouter", spend=("0", "0"), asr_text=None, fail_tts_on=None):
        super().__init__(PROVIDERS[name], "k")
        self.store, self.name = store, name
        self.tts_calls, self.asr_calls, self.fail_tts_on, self.asr_text = [], [], fail_tts_on, asr_text
        self.spend = list(spend)
        self.free = True
        self.verified_free = {self.config.tts_model, self.config.asr_model}

    def check_free(self):
        self.verified_free = {self.config.tts_model, self.config.asr_model} if self.free else set()
        return {"provider": self.name, "free": self.free, "models": {"tts": {}, "asr": {}}}

    def account(self):
        value = self.spend.pop(0) if len(self.spend) > 1 else self.spend[0]
        return {"spend": value, "spend_field": "fake", "daily_limit": None, "daily_remaining": None}

    def speech(self, text, voice, instructions, speed, response_format):
        self.tts_calls.append(text)
        if self.fail_tts_on is not None and len(self.tts_calls) == self.fail_tts_on:
            raise KeyboardInterrupt  # a crash in the middle of a run
        frequency = 150 + int(audio.sha256_bytes(text.encode())[:4], 16) % 700  # a different sound for every text
        samples = tone(0.4 * len(text.split()))
        samples = (0.3 * np.sin(2 * math.pi * frequency * np.arange(len(samples)) / audio.SR)).astype(np.float32)
        return P.SpeechResult(audio.wav_bytes(samples), "mp3", f"gen-{len(self.tts_calls)}")

    def _sample_for(self, wav: bytes):
        digest = audio.sha256_bytes(wav)
        return next(s for s in self.store.samples() if s.get("wav_sha256") == digest)

    def transcribe(self, wav, audio_format):
        self.asr_calls.append(len(wav))
        text = self.asr_text if self.asr_text is not None else self._sample_for(wav)["transcript"]
        return P.TranscriptResult(text, {"language": "hi"}, f"asr-{len(self.asr_calls)}")


class FakeLocal:
    description = "fake local"

    def __init__(self, store, text=None):
        self.store, self.text = store, text

    def transcribe(self, path):
        digest = audio.sha256_file(path)
        return self.text if self.text is not None else next(s for s in self.store.samples() if s["wav_sha256"] == digest)["transcript"]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.settings = Settings(data_root=self.root, usage_settle_seconds=0.0)
        self.store = Store(self.settings.db_path)
        self.addCleanup(self.store.close)
        self.licence = licensing.load()
        self.clock = Clock()

    def runner(self, provider, local=True, quota=None, store=None):
        store = store or self.store
        budget = Budget(store, provider.name, quota or PROVIDERS[provider.name].quota, self.clock.time, self.clock.sleep)
        return Runner(self.settings, store, provider, budget, self.licence, FakeLocal(store) if local is True else local,
                      sleep=self.clock.sleep, log=lambda *_: None)


class BudgetTests(Base):
    def budget(self, name="openrouter", quota=None):
        return Budget(self.store, name, quota or Quota(), self.clock.time, self.clock.sleep)

    def test_pools_and_total(self):
        b = self.budget(quota=Quota(daily_total=10, daily_tts=4, daily_asr=4, daily_reserve=2, requests_per_minute=19))
        for _ in range(4):
            b.finish(b.acquire("tts", "m"), "ok")
        with self.assertRaises(BudgetExhausted) as caught:
            b.acquire("tts", "m")
        self.assertEqual(caught.exception.pool, "tts")
        b.finish(b.acquire("asr", "m"), "ok")
        self.assertEqual(b.remaining("asr"), 3)

    def test_retry_is_charged_to_reserve_and_failed_attempts_count(self):
        b = self.budget(quota=Quota(daily_total=10, daily_tts=4, daily_asr=4, daily_reserve=2, requests_per_minute=19))
        b.finish(b.acquire("tts", "m"), "http_error", 500, "boom")
        b.finish(b.acquire("tts", "m", attempt=2), "ok")
        b.acquire("tts", "m", attempt=3)  # never finished: still counted
        self.assertEqual(b.used(), {"tts": 1, "asr": 0, "reserve": 2, "total": 3})
        with self.assertRaises(BudgetExhausted):
            b.acquire("tts", "m", attempt=2)

    def test_counter_survives_a_restart_and_providers_are_independent(self):
        self.budget("openrouter").acquire("tts", "m")
        self.store.close()
        reopened = Store(self.settings.db_path)
        self.addCleanup(reopened.close)
        other = Budget(reopened, "openrouter", Quota(), self.clock.time, self.clock.sleep)
        self.assertEqual(other.used()["tts"], 1)
        self.assertEqual(Budget(reopened, "vercel", Quota(), self.clock.time, self.clock.sleep).used()["total"], 0)

    def test_rate_stays_below_twenty_per_minute(self):
        b = self.budget(quota=Quota(requests_per_minute=15))
        start = self.clock.now
        for _ in range(40):
            b.finish(b.acquire("asr" if _ % 2 else "tts", "m"), "ok")
        times = self.store.request_times_since("openrouter", start - 1)
        self.assertEqual(len(times), 40)
        for i, t in enumerate(times):
            self.assertLess(len([x for x in times if t - 60 < x <= t]), 20)
        self.assertGreaterEqual(min(b - a for a, b in zip(times, times[1:])), 60 / 15 - 1e-6)

    def test_account_limit_shrinks_the_quota_in_the_same_shares(self):
        b = self.budget()
        b.set_account_limit(50, 50)
        self.assertEqual((b.quota.daily_tts, b.quota.daily_asr, b.quota.daily_reserve), (22, 22, 6))
        b.set_account_limit(None, 3)
        self.assertEqual(b.remaining("tts"), 3)

    def test_quota_must_stay_below_twenty_per_minute(self):
        with self.assertRaises(ValueError):
            Quota(requests_per_minute=20)
        with self.assertRaises(ValueError):
            Quota(daily_total=100, daily_tts=60, daily_asr=60)


class ProviderTests(unittest.TestCase):
    def transport(self, responses, log):
        def send(method, url, headers, body, timeout):
            log.append((method, url, headers, json.loads(body) if body else None))
            return responses.pop(0) if isinstance(responses, list) else responses(method, url)
        return send

    def test_openrouter_speech_and_transcription_shapes(self):
        log = []
        responses = [P.HttpResponse(200, {"content-type": "audio/mpeg", "x-generation-id": "g1"}, b"A" * 600),
                     P.HttpResponse(200, {}, json.dumps({"text": "नमस्ते", "language": "hi"}).encode())]
        client = P.make_provider(PROVIDERS["openrouter"], "sk-secret", self.transport(responses, log))
        client.verified_free = {"fish-audio/s3-pro:free", "fish-audio/transcribe-2-pro:free"}
        speech = client.speech("hello", "voiceid", None, 1.0, "mp3")
        self.assertEqual((speech.audio, speech.generation_id), (b"A" * 600, "g1"))
        method, url, headers, body = log[0]
        self.assertEqual(url, "https://openrouter.ai/api/v1/audio/speech")
        self.assertEqual(body, {"model": "fish-audio/s3-pro:free", "input": "hello", "response_format": "mp3", "voice": "voiceid"})
        self.assertEqual(headers["Authorization"], "Bearer sk-secret")
        client.transcribe(b"RIFF", "wav")
        self.assertEqual(log[1][1], "https://openrouter.ai/api/v1/audio/transcriptions")
        self.assertEqual(log[1][3]["model"], "fish-audio/transcribe-2-pro:free")
        self.assertEqual(base64.b64decode(log[1][3]["input_audio"]["data"]), b"RIFF")

    def test_vercel_speech_and_transcription_shapes(self):
        log = []
        responses = [P.HttpResponse(200, {}, json.dumps({"audio": base64.b64encode(b"B" * 600).decode(), "warnings": []}).encode()),
                     P.HttpResponse(200, {}, json.dumps({"text": "ok", "durationInSeconds": 2}).encode())]
        client = P.make_provider(PROVIDERS["vercel"], "vck_secret", self.transport(responses, log))
        client.verified_free = {"fish-audio/s3-pro-free", "fish-audio/transcribe-2-pro"}
        self.assertEqual(client.speech("hi", "v", None, 1.0, "mp3").audio, b"B" * 600)
        _, url, headers, body = log[0]
        self.assertEqual(url, "https://ai-gateway.vercel.sh/v4/ai/speech-model")
        self.assertEqual(headers["ai-model-id"], "fish-audio/s3-pro-free")
        self.assertEqual(body, {"text": "hi", "outputFormat": "mp3", "voice": "v"})
        client.transcribe(b"RIFF", "wav")
        self.assertEqual(log[1][2]["ai-model-id"], "fish-audio/transcribe-2-pro")
        self.assertEqual(log[1][3]["mediaType"], "audio/wav")

    def test_no_request_for_a_model_whose_price_was_not_just_checked(self):
        client = P.make_provider(PROVIDERS["openrouter"], "k", self.transport([], []))
        with self.assertRaises(P.ProviderError) as caught:
            client.speech("x", None, None, 1.0, "mp3")
        self.assertEqual(caught.exception.kind, "stop")

    def test_error_kinds_and_key_redaction(self):
        for status, kind in ((429, "rate_limited"), (402, "stop"), (403, "stop"), (401, "stop"), (503, "retry"), (400, "reject")):
            client = P.make_provider(PROVIDERS["openrouter"], "sk-secret", self.transport(
                [P.HttpResponse(status, {"retry-after": "7"}, b'{"error":"bad sk-secret"}')], []))
            client.verified_free = {"fish-audio/s3-pro:free"}
            with self.assertRaises(P.ProviderError) as caught:
                client.speech("x", None, None, 1.0, "mp3")
            self.assertEqual(caught.exception.kind, kind, status)
            self.assertNotIn("sk-secret", str(caught.exception))
        self.assertEqual(caught.exception.status, 400)

    def test_openrouter_price_check(self):
        def free(price):
            body = {"data": {"endpoints": [{"pricing": {"prompt": price, "completion": "0"}}]}}
            return lambda m, u: P.HttpResponse(200, {}, json.dumps(body).encode())
        client = P.make_provider(PROVIDERS["openrouter"], "k", self.transport(free("0"), []))
        self.assertTrue(client.check_free()["free"])
        client = P.make_provider(PROVIDERS["openrouter"], "k", self.transport(free("0.000001"), []))
        self.assertFalse(client.check_free()["free"])
        client = P.make_provider(PROVIDERS["openrouter"], "k", self.transport(
            lambda m, u: P.HttpResponse(200, {}, json.dumps({"data": {"endpoints": []}}).encode()), []))
        self.assertFalse(client.check_free()["free"])

    def test_vercel_price_check_needs_zero_prices_and_the_free_speech_name(self):
        def catalogue(tts_price="0", asr_price="0", tts_id="fish-audio/s3-pro-free"):
            data = [{"id": tts_id, "pricing": {"input": tts_price}}, {"id": "fish-audio/transcribe-2-pro", "pricing": {"x": asr_price}}]
            return lambda m, u: P.HttpResponse(200, {}, json.dumps({"data": data}).encode())
        self.assertTrue(P.make_provider(PROVIDERS["vercel"], "k", self.transport(catalogue(), [])).check_free()["free"])
        self.assertFalse(P.make_provider(PROVIDERS["vercel"], "k", self.transport(catalogue(asr_price="0.0001"), [])).check_free()["free"])
        self.assertFalse(P.make_provider(PROVIDERS["vercel"], "k", self.transport(catalogue(tts_price="0.00005"), [])).check_free()["free"])

    def test_missing_key_stops(self):
        client = P.make_provider(PROVIDERS["vercel"], None, self.transport([], []))
        with self.assertRaises(P.ProviderError):
            client.account()


class LicensingTests(unittest.TestCase):
    def test_training_is_not_cleared_but_the_pilot_is(self):
        registry = licensing.load()
        models = tuple(registry["models"]["openrouter"])
        licensing.require(registry, "openrouter", models, "pilot_test")
        with self.assertRaises(licensing.NotPermitted):
            licensing.require(registry, "openrouter", models, "asr_training")
        with self.assertRaises(licensing.NotPermitted):
            licensing.require(registry, "openrouter", ("some/other-model",), "pilot_test")
        self.assertEqual(licensing.status(registry, "unlisted use"), "not_cleared")

    def test_sample_fields_never_clear_training(self):
        fields = licensing.sample_fields(licensing.load(), "pilot_test")
        self.assertEqual(fields["training_permission"], "not_cleared")
        self.assertNotEqual(fields["permission_status"], "cleared")


class QcTests(Base):
    def test_clean_clip_with_both_recognisers_is_machine_checked(self):
        metrics, reasons, status = qc.evaluate(sample_row(), self.settings)
        self.assertEqual((reasons, status), ([], "machine_checked"))

    def test_look_alike_amount_is_quarantined(self):
        _, reasons, status = qc.evaluate(sample_row(asr_text="आपकी EMI पचास हज़ार रुपये है"), self.settings)
        self.assertIn("fish_asr_amount_mismatch", reasons)
        self.assertEqual(status, "unverified")
        _, reasons, _ = qc.evaluate(sample_row(local_asr_text="आपकी EMI पचास हज़ार रुपये है"), self.settings)
        self.assertEqual(reasons, ["local_asr_amount_mismatch"])

    def test_speaker_tags_and_digits_do_not_quarantine_a_good_clip(self):
        row = sample_row(transcript="ok, चौदह हज़ार सात सौ दस रुपये, ठीक है?", expected_amounts=[{"value_inr": 14710}],
                         asr_text="<|speaker:0|> Okay, 14,710 रुपए, ठीक है?", local_asr_text="Okay, 14,710 रुपए, ठीक है?", duration_seconds=3.7)
        metrics, reasons, status = qc.evaluate(row, self.settings)
        self.assertEqual((reasons, status), ([], "machine_checked"))
        self.assertNotIn(0, metrics["fish_asr"]["amounts_lenient"]["found"])  # the tag is not read as a number

    def test_words_gate_takes_the_better_recogniser(self):
        reference = "status में processed दिख रहा है, चौंतीस हज़ार credit हो जाएगा"
        urdu = "status میں processed دیکھ رہا ہے, 34,000 credit ہو جائے گا"
        row = sample_row(transcript=reference, expected_amounts=[{"value_inr": 34000}], asr_text=urdu,
                         local_asr_text="status में processed दिख रहा है, 34,000 credit हो जाएगा", duration_seconds=4.5)
        self.assertEqual(qc.evaluate(row, self.settings)[1], [])
        row["local_asr_text"] = "something else entirely 34,000"
        self.assertIn("words_not_recognised", qc.evaluate(row, self.settings)[1])

    def test_without_the_local_recogniser_the_clip_stays_unverified(self):
        metrics, reasons, status = qc.evaluate(sample_row(local_asr_text=None), self.settings)
        self.assertEqual((reasons, status), ([], "unverified"))
        self.assertIn("local ASR", metrics["not_machine_checked_because"])

    def test_empty_garbage_and_silent_audio(self):
        self.assertIn("fish_asr_empty", qc.evaluate(sample_row(asr_text=""), self.settings)[1])
        self.assertIn("fish_asr_length_ratio", qc.evaluate(sample_row(asr_text="हाँ"), self.settings)[1])
        self.assertIn("words_not_recognised", qc.evaluate(sample_row(asr_text="पच्चीस हज़ार कुछ नहीं", local_asr_text="पच्चीस हज़ार ये वो"), self.settings)[1])
        _, reasons, _ = qc.evaluate(sample_row(), self.settings, {"peak": 0.001, "clipped_fraction": 0.0})
        self.assertIn("audio_silent", reasons)
        _, reasons, _ = qc.evaluate(sample_row(duration_seconds=40.0), self.settings)
        self.assertIn("speech_rate_out_of_range", reasons)

    def test_a_direction_read_aloud_is_flagged(self):
        row = sample_row(turns=[{"style": "calm everyday conversation"}], asr_text="everyday आपकी EMI पच्चीस हज़ार रुपये है")
        self.assertIn("style_direction_spoken", qc.evaluate(row, self.settings)[1])

    def test_a_machine_never_sets_a_human_status(self):
        for row in (sample_row(), sample_row(asr_text="x"), sample_row(local_asr_text=None)):
            self.assertIn(qc.evaluate(row, self.settings)[2], ("unverified", "machine_checked"))


class PlanningTests(Base):
    def plan(self, **kwargs):
        args = dict(tts_left=40, asr_left=30, max_samples=20)
        args.update(kwargs)
        return planning.plan(self.settings, self.store, "openrouter", ("fish-audio/s3-pro:free", "fish-audio/transcribe-2-pro:free"),
                             "pilot-test", licence_registry=self.licence, **args)

    def test_plans_within_the_request_pools_and_dedupes(self):
        result = self.plan()
        rows = result["planned"]
        self.assertTrue(10 <= len(rows) <= 20, len(rows))
        self.assertLessEqual(sum(len(r["turns"]) for r in rows), 40)
        self.assertEqual(len({r["text_key"] for r in rows}), len(rows))
        self.assertEqual(len({r["sample_id"] for r in rows}), len(rows))
        self.assertEqual(self.store.count_by("stage"), {"planned": len(rows)})

    def test_every_planned_amount_is_readable_by_the_project_scorer(self):
        from pipeline import scoring
        amounts = scoring.amounts()
        for row in self.plan()["planned"]:
            expected = scoring.expected_values(row["expected_amounts"])
            self.assertTrue(all(amounts.match_amounts(expected, amounts.extract_numbers(row["transcript"], True))), row["transcript"])

    def test_voices_and_templates_never_cross_splits(self):
        registry = planning.load_voices()
        rows = self.plan(tts_left=120, asr_left=60, max_samples=60)["planned"]
        split_of_voice = {v["key"]: v["split"] for v in registry["voices"]}
        group_splits = {}
        for r in rows:
            group_splits.setdefault(r["split_group"], set()).add(r["planned_split"])
            for voice in r["voices"].values():
                self.assertEqual(split_of_voice[voice["key"]], r["planned_split"])
            if r["mode"] == "dialogue":
                self.assertEqual(len({v["key"] for v in r["voices"].values()}), len(r["voices"]))
        self.assertTrue(all(len(s) == 1 for s in group_splits.values()))

    def test_planning_never_picks_a_voice_outside_the_registry_or_a_reserved_source(self):
        row = self.plan(max_samples=3)["planned"][0]
        self.assertTrue(row["sample_id"].startswith("synfish-"))
        self.assertNotIn("coshe", str(self.settings.dataset_dir))
        with self.assertRaises(ValueError):
            dataclasses.replace(self.settings, dataset_slug="coshe-eval").dataset_dir

    def test_text_covers_the_requested_phenomena(self):
        rows = self.plan(tts_left=400, asr_left=200, max_samples=200)["planned"]
        forms = {f for r in rows for f in r["coverage"]["forms"]}
        self.assertTrue({"hi_standard", "en_words"} <= forms, forms)
        self.assertTrue(any(r["mode"] == "dialogue" for r in rows))
        text = " ".join(r["transcript"] for r in rows)
        for marker in ("नहीं", "लाख", "डेढ़"):
            self.assertIn(marker, text)
        self.assertTrue(any(t in text for t in ("uh", "हम्म")))
        self.assertTrue(any(r["template_id"].startswith(("confusable", "invoice", "address", "refund", "bank_dispute", "fd_")) for r in rows))

    def test_compose_adds_direction_and_pace(self):
        self.assertEqual(planning.compose({"text": "नमस्ते", "style": "calm", "pace": "normal"}), "[calm] नमस्ते")
        self.assertEqual(planning.compose({"text": "नमस्ते", "style": "calm", "pace": "slow"}), "[calm] <slow>नमस्ते</slow>")


class RunnerTests(Base):
    def run_pilot(self, provider, **kwargs):
        runner = self.runner(provider, **kwargs)
        return runner, runner.run("pilot", max_new=6)

    def test_end_to_end_with_variants_and_manifest(self):
        provider = FakeProvider(self.store)
        runner, summary = self.run_pilot(provider)
        self.assertEqual(summary["stopped_because"], "finished", summary)
        samples = self.store.samples()
        self.assertTrue(samples and all(s["stage"] == "complete" for s in samples), [s["stage"] for s in samples])
        for s in samples:
            self.assertEqual(s["qc_status"], "pass", (s["transcript"], s["quarantine_reasons"]))
            self.assertEqual(s["verification_status"], "machine_checked")
            self.assertTrue(Path(s["wav_path"]).exists())
            with wave.open(s["wav_path"], "rb") as wav:
                self.assertEqual((wav.getframerate(), wav.getnchannels(), wav.getsampwidth()), (16000, 1, 2))
            self.assertEqual(audio.sha256_file(s["wav_path"]), s["wav_sha256"])
            for original in s["originals"]:  # the original bytes are kept as received
                self.assertEqual(audio.sha256_file(original["path"]), original["sha256"])
        used = self.store.requests_used("openrouter", report.utc_day(self.clock.time()))
        self.assertEqual(used["tts"], sum(len(s["turns"]) for s in samples))
        self.assertEqual(used["asr"], len(samples))
        self.assertEqual(used["reserve"], 0)
        self.assertTrue(summary["cost_check"]["ok"])
        variants = self.store.variants()
        self.assertEqual(len(variants), 3 * len(samples))
        self.assertEqual({v["family"] for v in variants}, {"telephone", "noise", "compression"})
        info = manifest.write(self.store, self.settings)
        self.assertEqual((info["originals"], info["variants"], info["quarantined"]), (len(samples), len(variants), 0))
        rows = [json.loads(line) for line in (self.settings.dataset_dir / "manifest" / "manifest.jsonl").read_text().splitlines()]
        needed = {"clip_id", "transcript", "asr_transcript", "expected_amounts", "voices", "tts_model", "generation_settings", "duration_seconds",
                  "audio_sha256", "quality_status", "verification_status", "license", "permission_status", "split", "generation_date"}
        self.assertTrue(needed <= set(rows[0]))
        self.assertFalse({r["verification_status"] for r in rows} & {"verified", "double_checked", "rejected"})
        self.assertTrue(all(r["training_permission"] == "not_cleared" for r in rows))
        parents = {r["clip_id"]: r["split"] for r in rows if r["row_type"] == "original"}
        for r in rows:
            if r["row_type"] == "variant":
                self.assertEqual(r["split"], parents[r["parent_sample_id"]])

    def test_without_the_local_recogniser_nothing_is_machine_checked(self):
        runner, summary = self.run_pilot(FakeProvider(self.store), local=None)
        self.assertEqual({s["verification_status"] for s in self.store.samples()}, {"unverified"})

    def test_mismatched_clips_are_quarantined_and_get_no_variants(self):
        runner, _ = self.run_pilot(FakeProvider(self.store, asr_text="कुछ और"))
        samples = self.store.samples()
        self.assertTrue(all(s["qc_status"] == "quarantined" for s in samples))
        self.assertEqual(self.store.variants(), [])
        manifest.write(self.store, self.settings)
        quarantined = (self.settings.dataset_dir / "manifest" / "quarantine.jsonl").read_text().splitlines()
        self.assertEqual(len(quarantined), len(samples))

    def test_interrupted_run_resumes_without_a_duplicate_request(self):
        first = FakeProvider(self.store, fail_tts_on=3)
        with self.assertRaises(KeyboardInterrupt):
            self.runner(first).run("pilot", max_new=5)
        used_after_crash = self.store.requests_used("openrouter", report.utc_day(self.clock.time()))
        self.assertEqual(used_after_crash["tts"], 3)  # the interrupted request still counts
        second = FakeProvider(self.store)
        summary = self.runner(second).run("resume")
        samples = self.store.samples()
        self.assertTrue(all(s["stage"] == "complete" for s in samples))
        parts = sum(len(s["turns"]) for s in samples)
        # every part was requested once, plus the one that was interrupted and had to be asked again
        self.assertEqual(len(first.tts_calls) - 1 + len(second.tts_calls), parts - 1 + 1)
        self.assertEqual(len(first.asr_calls) + len(second.asr_calls), len(samples))  # one recognition per clip, none repeated
        self.assertEqual(len({c for c in first.tts_calls[:2]} & set(second.tts_calls)), 0)  # finished parts were not asked again
        used = self.store.requests_used("openrouter", report.utc_day(self.clock.time()))
        self.assertEqual(used["tts"] + used["reserve"], parts + 1)

    def test_a_rerun_after_completion_makes_no_request_and_adds_nothing_twice(self):
        self.run_pilot(FakeProvider(self.store))
        count = len(self.store.samples())
        provider = FakeProvider(self.store)
        self.runner(provider).run("resume")
        self.assertEqual((provider.tts_calls, provider.asr_calls), ([], []))
        self.assertEqual(len(self.store.samples()), count)

    def test_pilot_is_capped_at_the_configured_clip_count_in_total(self):
        self.settings = dataclasses.replace(self.settings, pilot_max_clips=4)
        provider = FakeProvider(self.store)
        self.runner(provider).run("pilot")
        self.runner(provider).run("pilot")
        self.assertLessEqual(len(self.store.samples()), 4)

    def test_budget_exhaustion_stops_the_run_and_leaves_work_for_tomorrow(self):
        provider = FakeProvider(self.store)
        quota = Quota(daily_total=10, daily_tts=4, daily_asr=4, daily_reserve=2, requests_per_minute=19)
        summary = self.runner(provider, quota=quota).run("pilot", max_new=20)
        used = self.store.requests_used("openrouter", report.utc_day(self.clock.time()))
        self.assertLessEqual((used["tts"], used["asr"], used["total"]), (4, 4, 10))
        self.assertGreater(len(self.store.samples()), 0)

    def test_payment_required_halts_the_run_and_blocks_the_next_one(self):
        class Paywalled(FakeProvider):
            def speech(self, *args, **kwargs):
                raise P.ProviderError("stop", "HTTP 402: insufficient credits", 402)

        summary = self.runner(Paywalled(self.store)).run("pilot", max_new=3)
        self.assertIn("halt", summary["stopped_because"])
        self.assertTrue(self.store.get("halt:openrouter"))
        with self.assertRaises(Halt):
            self.runner(FakeProvider(self.store)).run("pilot", max_new=3)
        self.assertEqual(FakeProvider(self.store).tts_calls, [])

    def test_a_price_that_is_no_longer_zero_halts_before_any_request(self):
        provider = FakeProvider(self.store)
        provider.free = False
        with self.assertRaises(Halt):
            self.runner(provider).run("pilot", max_new=3)
        self.assertEqual(provider.tts_calls, [])

    def test_price_is_rechecked_during_the_run(self):
        self.settings = dataclasses.replace(self.settings, price_recheck_every=2)

        class Turns(FakeProvider):
            def speech(self, *args, **kwargs):
                if len(self.tts_calls) == 3:
                    self.free = False  # the price changes mid-run
                return super().speech(*args, **kwargs)

        provider = Turns(self.store)
        summary = self.runner(provider).run("pilot", max_new=10)
        self.assertIn("free access removed", summary["stopped_because"])
        self.assertLessEqual(len(provider.tts_calls), 4)

    def test_any_rise_in_the_spend_counter_raises_a_cost_alert(self):
        provider = FakeProvider(self.store, spend=("0", "0.0004"))
        summary = self.runner(provider).run("pilot", max_new=2)
        self.assertFalse(summary["cost_check"]["ok"])
        self.assertTrue(self.store.get("cost_alert:openrouter"))
        with self.assertRaises(Halt):
            self.runner(FakeProvider(self.store)).run("pilot", max_new=2)

    def test_transient_errors_are_retried_from_the_reserve(self):
        class Flaky(FakeProvider):
            def speech(self, *args, **kwargs):
                if not self.tts_calls:
                    self.tts_calls.append("failed")
                    raise P.ProviderError("rate_limited", "HTTP 429", 429, 1.0)
                return super().speech(*args, **kwargs)

        self.runner(Flaky(self.store)).run("pilot", max_new=2)
        used = self.store.requests_used("openrouter", report.utc_day(self.clock.time()))
        self.assertEqual(used["reserve"], 1)
        self.assertTrue(all(s["stage"] == "complete" for s in self.store.samples()))

    def test_both_providers_keep_separate_quotas(self):
        a, b = FakeProvider(self.store, "openrouter"), FakeProvider(self.store, "vercel")
        b.config = dataclasses.replace(b.config, enabled=True)  # quota separation still holds if Vercel is ever re-enabled
        self.runner(a).run("pilot", max_new=2)
        day = report.utc_day(self.clock.time())
        before = self.store.requests_used("openrouter", day)
        self.assertEqual(self.store.requests_used("vercel", day)["total"], 0)
        self.runner(b).run("pilot", max_new=2)
        self.assertEqual(self.store.requests_used("openrouter", day), before)
        self.assertGreater(self.store.requests_used("vercel", day)["total"], 0)

    def test_daily_run_is_refused_while_training_use_is_not_cleared(self):
        with self.assertRaises(licensing.NotPermitted):
            self.runner(FakeProvider(self.store)).run("daily")
        self.assertEqual(self.store.samples(), [])

    def test_report_summarises_requests_accuracy_and_licence(self):
        self.run_pilot(FakeProvider(self.store))
        data, path = report.write(self.store, self.settings, self.licence)
        text = Path(path).read_text(encoding="utf-8")
        self.assertIn("not human-verified", text)
        self.assertEqual(data["samples"]["human_verified"], 0)
        self.assertEqual(data["accuracy"]["fish_asr"]["amounts"]["lenient"]["rate"], 1.0)
        self.assertEqual(data["licence"]["asr_training"], "not_cleared")


class ManifestTests(Base):
    def test_leakage_check_raises_when_a_voice_is_in_two_splits(self):
        row = {"split_group": "t1", "split": "train", "voices": json.dumps({"a": {"key": "sarah"}})}
        other = {"split_group": "t2", "split": "test", "voices": json.dumps({"a": {"key": "sarah"}})}
        with self.assertRaises(AssertionError):
            manifest._check_leakage([row, other])
        manifest._check_leakage([row, {**row}])

    def test_protected_manifests_are_not_touched(self):
        protected = [ROOT / "manifests" / "final_test_locked.csv", ROOT / "manifests" / "dev_eval.csv"]
        before = [p.read_bytes() if p.exists() else None for p in protected]
        self.run_a_little()
        self.assertEqual(before, [p.read_bytes() if p.exists() else None for p in protected])

    def run_a_little(self):
        self.runner(FakeProvider(self.store)).run("pilot", max_new=2)
        manifest.write(self.store, self.settings)

    def runner(self, provider):
        budget = Budget(self.store, provider.name, PROVIDERS[provider.name].quota, self.clock.time, self.clock.sleep)
        return Runner(self.settings, self.store, provider, budget, self.licence, FakeLocal(self.store), sleep=self.clock.sleep, log=lambda *_: None)


class DisabledProviderTests(Base):
    def test_vercel_is_disabled_and_refused(self):
        from pipeline import cli
        self.assertFalse(PROVIDERS["vercel"].enabled)
        self.assertEqual(cli._names("all"), ["openrouter"])
        with self.assertRaises(SystemExit):
            cli._names("vercel")
        provider = FakeProvider(self.store, "vercel")
        provider.config = PROVIDERS["vercel"]
        with self.assertRaises(Halt):
            self.runner(provider).run("pilot", max_new=1)
        self.assertEqual(provider.tts_calls, [])


class CliTests(Base):
    def test_daily_is_refused_until_enabled_and_enabling_is_refused_while_training_is_not_cleared(self):
        from pipeline import cli
        self.assertEqual(cli.main(["--data-root", str(self.root), "daily", "--provider", "openrouter"]), 2)
        self.assertEqual(cli.main(["--data-root", str(self.root), "enable-daily", "--provider", "openrouter", "--reviewer", "t"]), 2)
        self.assertEqual(Store(self.settings.db_path).get("daily_enabled:openrouter"), None)

    def test_settings_reject_unknown_keys_and_unknown_providers(self):
        with self.assertRaises(ValueError):
            Settings.load(None, nonsense=1)
        with self.assertRaises(ValueError):
            Settings.load(None, provider="paid-gateway")

    def test_models_cannot_be_overridden_to_a_paid_one(self):
        with self.assertRaises(ValueError):
            Settings.load(None, tts_model="fish-audio/s3-pro")


if __name__ == "__main__":
    unittest.main()
