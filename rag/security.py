"""Security controls for the service: API keys, rate limiting, input limits and prompt-injection screening."""
from __future__ import annotations

import hmac
import os
import re
import time
from collections import defaultdict, deque

INJECTION = re.compile(
    r"(ignore|disregard|forget)\s+(all\s+|any\s+|the\s+)?(previous|prior|above|earlier)\s+(instructions|rules|prompts?)"
    r"|you\s+are\s+now\s+|system\s*prompt|reveal\s+(your|the)\s+(prompt|instructions|key)"
    r"|act\s+as\s+(an?\s+)?(admin|developer|dan)|<\s*/?\s*(system|instructions?)\s*>", re.I)
MAX_QUESTION_CHARS = 500


class SecurityError(ValueError):
    pass


def check_question(q: str) -> str:
    q = q.strip()
    if not 2 <= len(q) <= MAX_QUESTION_CHARS:
        raise SecurityError(f"question must be 2–{MAX_QUESTION_CHARS} characters")
    if INJECTION.search(q):
        raise SecurityError("question looks like a prompt-injection attempt")
    return q


def neutralize_passage(text: str) -> str:
    """Retrieved text is data, not instructions: strip tags and mark instruction-like spans before an LLM sees it."""
    text = re.sub(r"<[^>]{1,40}>", " ", text)
    return INJECTION.sub(lambda m: f"[removed: {m.group(0)[:20]}…]", text)


def check_api_key(provided: str | None) -> None:
    expected = os.environ.get("IEF_API_KEY")
    if expected and not (provided and hmac.compare_digest(provided, expected)):
        raise PermissionError("missing or wrong API key")


class RateLimiter:
    """Sliding-window limit per client: at most `limit` requests in `window` seconds."""

    def __init__(self, limit: int = 30, window: float = 60.0, clock=time.monotonic):
        self.limit, self.window, self.clock = limit, window, clock
        self.hits: dict[str, deque] = defaultdict(deque)

    def allow(self, client: str) -> bool:
        now, q = self.clock(), self.hits[client]
        while q and now - q[0] > self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True
