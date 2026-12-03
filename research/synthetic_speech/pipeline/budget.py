"""Daily request budget and rate limit for one provider, both kept in the progress database.

Each provider has its own counters, so OpenRouter and Vercel quotas never mix. A first attempt
is charged to its own pool (tts or asr); a retry is charged to the reserve. The counter includes
failed attempts and attempts that never returned.
"""

from __future__ import annotations

import time

from .config import Quota
from .store import Store, utc_day


class BudgetExhausted(Exception):
    """The pool, the daily total, or the account's own limit has no requests left today."""

    def __init__(self, pool: str, message: str):
        super().__init__(message)
        self.pool = pool


class Budget:
    def __init__(self, store: Store, provider: str, quota: Quota, clock=time.time, sleep=time.sleep):
        self.store, self.provider, self.quota = store, provider, quota
        self.clock, self.sleep = clock, sleep
        self.account_remaining: int | None = None  # what the provider itself reports, when it reports it
        self.run_id: str | None = None

    def set_account_limit(self, limit: int | None, remaining: int | None) -> None:
        """Shrink the budget to the account's real daily limit, keeping the 45/45/10 split."""
        if limit is not None:
            self.quota = self.quota.scaled_to(limit)
        self.account_remaining = remaining

    def used(self) -> dict[str, int]:
        return self.store.requests_used(self.provider, utc_day(self.clock()))

    def remaining(self, pool: str) -> int:
        used = self.used()
        cap = {"tts": self.quota.daily_tts, "asr": self.quota.daily_asr, "reserve": self.quota.daily_reserve}[pool]
        left = min(cap - used[pool], self.quota.daily_total - used["total"])
        if self.account_remaining is not None:
            left = min(left, self.account_remaining)
        return max(0, left)

    def _wait_for_rate_limit(self) -> None:
        """Keep both a minimum gap between requests and at most N requests in any 60 seconds."""
        limit = self.quota.requests_per_minute
        gap = 60.0 / limit
        while True:
            now = self.clock()
            recent = self.store.request_times_since(self.provider, now - 60.0)
            wait = 0.0
            if len(recent) >= limit:
                wait = recent[len(recent) - limit] + 60.0 - now
            if recent:
                wait = max(wait, recent[-1] + gap - now)
            if wait <= 0:
                return
            self.sleep(wait)

    def acquire(self, kind: str, model: str, sample_id: str | None = None, part: int | None = None, attempt: int = 1) -> int:
        """Reserve one request and return its row id, or raise BudgetExhausted. Blocks for the rate limit."""
        pool = kind if attempt == 1 else "reserve"
        if self.remaining(pool) <= 0:
            raise BudgetExhausted(pool, f"{self.provider}: no {pool} requests left today ({self.used()})")
        self._wait_for_rate_limit()
        request_id = self.store.start_request(self.provider, kind, pool, sample_id, part, attempt, model, self.clock(), self.run_id)
        if self.account_remaining is not None:
            self.account_remaining -= 1
        return request_id

    def finish(self, request_id: int, outcome: str, http_status: int | None = None, detail: str | None = None,
               generation_id: str | None = None) -> None:
        self.store.finish_request(request_id, outcome, http_status, detail, generation_id)
