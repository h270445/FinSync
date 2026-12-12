"""Limits on failed web sign-ins, so a password cannot be guessed by trying many in a row.

The supervisor asked for it before the public demo (2026-12-01); the rules are in
[ADR 0014](../../docs/architecture/decisions/0014-failed-sign-in-limits.md). Failures are counted
in three sliding windows of 15 minutes:

- per login and client address (5): one person mistyping, or one machine guessing one account;
- per client address (20): one machine trying many accounts (password spraying);
- per login (30): many machines guessing one account.

When any count is reached, the next attempt is refused with ``429`` and ``Retry-After`` before the
password is checked, so a refused attempt costs no scrypt work and tells nothing about the password.
There is no lockout that a stranger can trigger from one address: the per-login limit is high enough
that locking out a demo account needs many addresses. A successful sign-in clears the count of its
login and address. The counts are kept in memory, because the API runs as one process (ADR 0007);
a restart clears them.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import math
import threading
import time
from typing import Callable

WINDOW_SECONDS = 15 * 60
MAX_PER_LOGIN_AND_ADDRESS = 5
MAX_PER_ADDRESS = 20
MAX_PER_LOGIN = 30
# Bounds memory when someone sends attempts with endless made-up logins; oldest keys go first.
_MAX_KEYS = 50_000


class TooManySignInAttempts(Exception):
    """Raised when a sign-in is refused because of earlier failures; `retry_after` is in seconds."""

    def __init__(self, retry_after: int) -> None:
        super().__init__("Too many failed sign-in attempts. Try again later.")
        self.retry_after = retry_after


@dataclass(frozen=True)
class _Limit:
    name: str
    maximum: int


_LIMITS = (
    _Limit("login+address", MAX_PER_LOGIN_AND_ADDRESS),
    _Limit("address", MAX_PER_ADDRESS),
    _Limit("login", MAX_PER_LOGIN),
)


def normalize_login(login: str) -> str:
    """The same key for every spelling the sign-in accepts: e-mail addresses in any case, ids as typed."""
    login = login.strip()
    return login.lower() if "@" in login else login


class SignInLimiter:
    """Counts failed sign-ins per login, per client address and per both, in a sliding window."""

    def __init__(self, clock: Callable[[], float] = time.monotonic, window: float = WINDOW_SECONDS) -> None:
        self._clock = clock
        self._window = window
        self._failures: dict[tuple[str, str], deque[float]] = {}
        self._lock = threading.Lock()

    def _keys(self, login: str, address: str) -> list[tuple[str, str]]:
        login = normalize_login(login)
        return [("login+address", f"{login}\n{address}"), ("address", address), ("login", login)]

    def _recent(self, key: tuple[str, str], now: float) -> deque[float]:
        times = self._failures.get(key)
        if times is None:
            return deque()
        while times and times[0] <= now - self._window:
            times.popleft()
        if not times:
            del self._failures[key]
        return times

    def check(self, login: str, address: str) -> None:
        """Raise TooManySignInAttempts when any limit is reached for this login or address."""
        now = self._clock()
        with self._lock:
            wait = 0.0
            for key, limit in zip(self._keys(login, address), _LIMITS):
                times = self._recent(key, now)
                if len(times) >= limit.maximum:
                    # Free again when enough of the oldest failures leave the window.
                    wait = max(wait, times[len(times) - limit.maximum] + self._window - now)
            if wait > 0:
                raise TooManySignInAttempts(max(1, math.ceil(wait)))

    def failed(self, login: str, address: str) -> None:
        """Count one failed attempt (unknown login, member without a password or wrong password)."""
        now = self._clock()
        with self._lock:
            for key in self._keys(login, address):
                self._recent(key, now)
                self._failures.setdefault(key, deque()).append(now)
            while len(self._failures) > _MAX_KEYS:
                del self._failures[next(iter(self._failures))]

    def succeeded(self, login: str, address: str) -> None:
        """A correct password clears the count of this login from this address (not the other two)."""
        with self._lock:
            self._failures.pop(self._keys(login, address)[0], None)
