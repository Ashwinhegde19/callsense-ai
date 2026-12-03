"""HTTP clients for the two gateways that serve the Fish Audio models: OpenRouter and Vercel AI Gateway.

Both clients do the same four things: check the catalogue price of the two models, read the
account's spend, synthesise speech, and transcribe audio. Neither names a fallback model, and
neither sends a request to a model whose catalogue price it has not just seen to be zero.

Request shapes follow the published documentation read on 2026-12-03:
- OpenRouter: POST /api/v1/audio/speech (raw audio back), POST /api/v1/audio/transcriptions (JSON),
  GET /api/v1/models/{id}/endpoints (public), GET /api/v1/key.
- Vercel: POST /v4/ai/speech-model and /v4/ai/transcription-model (JSON with base64 audio),
  GET /v1/models (public), GET /v1/credits.
Standard library only.
"""

from __future__ import annotations

import base64
import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from .config import ProviderConfig

OPENROUTER_BASE = "https://openrouter.ai/api/v1"
VERCEL_BASE = "https://ai-gateway.vercel.sh"
USER_AGENT = "synthetic-speech-pipeline/1"  # generic on purpose: no project or user details leave this machine


@dataclass
class HttpResponse:
    status: int
    headers: dict[str, str]
    body: bytes


class ProviderError(Exception):
    """A failed call. kind decides what the runner does next.

    retry        temporary: 5xx, timeouts, network errors
    rate_limited 429
    stop         the run must end: payment required, key rejected, or the model is no longer free
    reject       this request will never work (4xx): fail the sample, keep the run going
    """

    def __init__(self, kind: str, message: str, status: int | None = None, retry_after: float | None = None):
        super().__init__(message)
        self.kind, self.status, self.retry_after = kind, status, retry_after


@dataclass
class SpeechResult:
    audio: bytes
    format: str
    generation_id: str | None = None
    warnings: list = field(default_factory=list)


@dataclass
class TranscriptResult:
    text: str
    raw: dict
    generation_id: str | None = None


def default_transport(method: str, url: str, headers: dict[str, str], body: bytes | None, timeout: float) -> HttpResponse:
    request = urllib.request.Request(url, data=body, method=method, headers={"User-Agent": USER_AGENT, **headers})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return HttpResponse(response.status, {k.lower(): v for k, v in response.headers.items()}, response.read())
    except urllib.error.HTTPError as error:
        return HttpResponse(error.code, {k.lower(): v for k, v in error.headers.items()}, error.read())
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as error:
        raise ProviderError("retry", f"network error: {type(error).__name__}: {getattr(error, 'reason', error)}") from None


def _is_zero(value) -> bool:
    try:
        return Decimal(str(value)) == 0
    except (InvalidOperation, ValueError):
        return False


def _retry_after(headers: dict[str, str]) -> float | None:
    try:
        return max(0.0, float(headers.get("retry-after", "")))
    except ValueError:
        return None


class Provider:
    name = ""
    media_types = {"mp3": "audio/mpeg", "wav": "audio/wav", "pcm": "audio/pcm"}

    def __init__(self, config: ProviderConfig, api_key: str | None, transport=default_transport, timeout: float = 120):
        self.config, self.api_key, self.transport, self.timeout = config, api_key or "", transport, timeout
        self.verified_free: set[str] = set()  # models whose price this process has seen to be zero

    # ---- shared plumbing ----
    def _redact(self, text: str) -> str:
        return text.replace(self.api_key, "[key]") if self.api_key else text

    def _auth(self) -> dict[str, str]:
        if not self.api_key:
            raise ProviderError("stop", f"{self.config.api_key_env} is not set in the environment")
        return {"Authorization": f"Bearer {self.api_key}"}

    def _send(self, method: str, url: str, headers: dict[str, str], payload: dict | None = None) -> HttpResponse:
        body = json.dumps(payload).encode() if payload is not None else None
        if body is not None:
            headers = {"Content-Type": "application/json", **headers}
        response = self.transport(method, url, headers, body, self.timeout)
        if 200 <= response.status < 300:
            return response
        detail = self._redact(response.body[:400].decode("utf-8", "replace"))
        message = f"HTTP {response.status}: {detail}"
        if response.status == 429:
            raise ProviderError("rate_limited", message, 429, _retry_after(response.headers))
        if response.status in (401, 402, 403):
            raise ProviderError("stop", message, response.status)  # 402: payment required, so no longer free for us
        if response.status >= 500 or response.status == 408:
            raise ProviderError("retry", message, response.status, _retry_after(response.headers))
        raise ProviderError("reject", message, response.status)

    def _require_free(self, model: str) -> None:
        if model not in (self.config.tts_model, self.config.asr_model):
            raise ProviderError("stop", f"{model} is not one of the configured free models")
        if model not in self.verified_free:
            raise ProviderError("stop", f"{model}: price has not been checked in this run; refusing to call it")

    def check_free(self) -> dict:
        """Look up both models in the public catalogue. Fills verified_free and returns the evidence."""
        result = {"provider": self.name, "models": {}, "free": True}
        self.verified_free.clear()
        for role, model in (("tts", self.config.tts_model), ("asr", self.config.asr_model)):
            entry = self._price(model)
            result["models"][role] = {"model": model, **entry}
            if entry["free"]:
                self.verified_free.add(model)
            else:
                result["free"] = False
        return result

    # ---- per-provider ----
    def _price(self, model: str) -> dict:
        raise NotImplementedError

    def account(self) -> dict:
        raise NotImplementedError

    def speech(self, text: str, voice: str | None, instructions: str | None, speed: float, response_format: str) -> SpeechResult:
        raise NotImplementedError

    def transcribe(self, audio: bytes, audio_format: str) -> TranscriptResult:
        raise NotImplementedError


class OpenRouter(Provider):
    name = "openrouter"

    def _price(self, model: str) -> dict:
        if not model.endswith(":free"):
            return {"free": False, "reason": "model id does not end in :free", "pricing": None}
        try:
            response = self._send("GET", f"{OPENROUTER_BASE}/models/{model}/endpoints", {})
            endpoints = json.loads(response.body)["data"]["endpoints"]
        except (ProviderError, KeyError, ValueError) as error:
            return {"free": False, "reason": f"catalogue lookup failed: {error}", "pricing": None}
        if not endpoints:
            return {"free": False, "reason": "no endpoint serves this model", "pricing": []}
        pricing = [endpoint.get("pricing", {}) for endpoint in endpoints]
        free = all(prices and all(_is_zero(value) for value in prices.values()) for prices in pricing)
        return {"free": free, "reason": "" if free else "a listed price is not zero", "pricing": pricing}

    def account(self) -> dict:
        data = json.loads(self._send("GET", f"{OPENROUTER_BASE}/key", self._auth()).body)["data"]
        daily = data.get("free_model_daily_requests") or {}
        return {
            "spend": str(data.get("usage")), "spend_field": "usage (credits used, all time)",
            "spend_today": data.get("usage_daily"), "is_free_tier": data.get("is_free_tier"),
            "credit_limit_remaining": data.get("limit_remaining"),
            "daily_limit": daily.get("limit"), "daily_used": daily.get("used"), "daily_remaining": daily.get("remaining"),
        }

    def speech(self, text, voice, instructions, speed, response_format) -> SpeechResult:
        self._require_free(self.config.tts_model)
        payload: dict = {"model": self.config.tts_model, "input": text, "response_format": response_format}
        if voice:
            payload["voice"] = voice
        if instructions:
            payload["instructions"] = instructions
        if speed and abs(speed - 1.0) > 1e-6:  # Fish's own speed control; OpenRouter's top-level "speed" is not for Fish
            payload["provider"] = {"options": {"fish-audio": {"prosody": {"speed": speed}}}}
        response = self._send("POST", f"{OPENROUTER_BASE}/audio/speech", self._auth(), payload)
        if "json" in response.headers.get("content-type", ""):
            raise ProviderError("retry", "speech endpoint answered with JSON instead of audio: " + response.body[:200].decode("utf-8", "replace"))
        return SpeechResult(response.body, response_format, response.headers.get("x-generation-id"))

    def transcribe(self, audio, audio_format) -> TranscriptResult:
        self._require_free(self.config.asr_model)
        payload = {"model": self.config.asr_model, "input_audio": {"data": base64.b64encode(audio).decode(), "format": audio_format}}
        response = self._send("POST", f"{OPENROUTER_BASE}/audio/transcriptions", self._auth(), payload)
        body = json.loads(response.body)
        return TranscriptResult((body.get("text") or "").strip(), {k: v for k, v in body.items() if k != "text"},
                                response.headers.get("x-generation-id"))


class VercelGateway(Provider):
    """Vercel AI Gateway.

    The transcription model has no "-free" name here: Vercel lists fish-audio/transcribe-2-pro at
    $0, and a standard name starts billing by itself if its price changes. So the price is
    re-read before and during every run, and spend is compared before and after.
    """

    name = "vercel"
    PROTOCOL = {"ai-gateway-protocol-version": "0.0.1"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._catalogue: dict[str, dict] | None = None

    def check_free(self) -> dict:
        self._catalogue = None  # one fresh download for both models
        return super().check_free()

    def _price(self, model: str) -> dict:
        try:
            if self._catalogue is None:
                data = json.loads(self._send("GET", f"{VERCEL_BASE}/v1/models", {}).body)["data"]
                self._catalogue = {entry["id"]: entry for entry in data}
        except (ProviderError, KeyError, ValueError) as error:
            return {"free": False, "reason": f"catalogue lookup failed: {error}", "pricing": None}
        entry = self._catalogue.get(model)
        if entry is None:
            return {"free": False, "reason": "model is not in the catalogue", "pricing": None}
        pricing = entry.get("pricing") or {}
        free = bool(pricing) and all(_is_zero(value) for value in pricing.values())
        if model == self.config.tts_model and not model.endswith("-free"):
            free = False
        return {"free": free, "reason": "" if free else "a listed price is not zero, or the speech model is not a -free name",
                "pricing": pricing, "name_guarantees_free": model.endswith("-free")}

    def account(self) -> dict:
        data = json.loads(self._send("GET", f"{VERCEL_BASE}/v1/credits", self._auth()).body)
        return {"spend": str(data.get("total_used")), "spend_field": "total_used (lifetime spend, USD)",
                "balance": str(data.get("balance")), "daily_limit": None, "daily_used": None, "daily_remaining": None}

    def _headers(self, kind: str, model: str) -> dict[str, str]:
        return {**self._auth(), **self.PROTOCOL, f"ai-{kind}-model-specification-version": "4", "ai-model-id": model}

    @staticmethod
    def _generation_id(headers: dict[str, str]) -> str | None:
        for name, value in headers.items():
            if "generation" in name:
                return value
        return headers.get("x-vercel-id")

    def speech(self, text, voice, instructions, speed, response_format) -> SpeechResult:
        self._require_free(self.config.tts_model)
        payload: dict = {"text": text, "outputFormat": response_format}
        if voice:
            payload["voice"] = voice
        if instructions:
            payload["instructions"] = instructions
        if speed and abs(speed - 1.0) > 1e-6:
            payload["speed"] = speed
        response = self._send("POST", f"{VERCEL_BASE}/v4/ai/speech-model", self._headers("speech", self.config.tts_model), payload)
        body = json.loads(response.body)
        if not body.get("audio"):
            raise ProviderError("retry", "speech response held no audio")
        return SpeechResult(base64.b64decode(body["audio"]), response_format, self._generation_id(response.headers), body.get("warnings") or [])

    def transcribe(self, audio, audio_format) -> TranscriptResult:
        self._require_free(self.config.asr_model)
        payload = {"audio": base64.b64encode(audio).decode(), "mediaType": self.media_types[audio_format]}
        response = self._send("POST", f"{VERCEL_BASE}/v4/ai/transcription-model",
                              self._headers("transcription", self.config.asr_model), payload)
        body = json.loads(response.body)
        return TranscriptResult((body.get("text") or "").strip(), {k: v for k, v in body.items() if k != "text"},
                                self._generation_id(response.headers))


CLIENTS = {"openrouter": OpenRouter, "vercel": VercelGateway}


def make_provider(config: ProviderConfig, api_key: str | None, transport=default_transport, timeout: float = 120) -> Provider:
    return CLIENTS[config.name](config, api_key, transport, timeout)
