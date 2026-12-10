"""Bounded account authentication throttling."""

from dataclasses import dataclass
from math import ceil
from threading import Lock
from time import monotonic


@dataclass
class AccountState:
    """Temporary authentication policy state."""

    failures: int = 0
    cooldown: int = 0
    blocked_until: float = 0.0
    last_activity: float = 0.0


class AccountThrottle:
    """Manage temporary, bounded account cooldowns."""

    FAILURE_THRESHOLD = 5
    INITIAL_COOLDOWN = 30
    MAX_COOLDOWN = 120
    IDLE_EXPIRY = 300

    def __init__(self, clock=monotonic, max_entries=1024):
        if type(max_entries) is not int or max_entries < 1:
            raise ValueError("Invalid state capacity")

        self._clock = clock
        self._max_entries = max_entries
        self._states = {}
        self._lock = Lock()

    def _prune(self, now):
        """Remove inactive states outside active cooldowns."""

        expired = [
            key
            for key, state in self._states.items()
            if now - state.last_activity >= self.IDLE_EXPIRY
            and now >= state.blocked_until
        ]

        for key in expired:
            del self._states[key]

    def retry_after(self, key):
        """Return the remaining temporary restriction."""

        with self._lock:
            now = self._clock()
            self._prune(now)

            state = self._states.get(key)

            if state is None:
                if len(self._states) >= self._max_entries:
                    return self.INITIAL_COOLDOWN

                state = AccountState(last_activity=now)
                self._states[key] = state

            remaining = state.blocked_until - now

            if remaining > 0:
                return ceil(remaining)

            state.last_activity = now

            return 0

    def record_failure(self, key):
        """Record one completed authentication failure."""

        with self._lock:
            now = self._clock()
            state = self._states.get(key)

            if state is None:
                return

            if now < state.blocked_until:
                return

            state.failures += 1
            state.last_activity = now

            if state.failures >= self.FAILURE_THRESHOLD:
                state.cooldown = min(
                    state.cooldown * 2 or self.INITIAL_COOLDOWN,
                    self.MAX_COOLDOWN,
                )

                state.blocked_until = now + state.cooldown
                state.failures = 0

    def record_success(self, key):
        """Clear temporary state after successful authentication."""

        with self._lock:
            self._states.pop(key, None)

    @property
    def state_count(self):
        """Return the current number of retained states."""

        with self._lock:
            return len(self._states)
