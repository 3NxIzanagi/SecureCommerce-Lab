"""Deterministic component verification of account throttling."""

import pytest

from apps.common.throttling import AccountThrottle


class FakeClock:
    """Provide deterministic policy time."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def policy(clock):
    return AccountThrottle(clock=clock)


def test_initial_state(policy):
    """THR-01: New synthetic state is unrestricted."""

    assert policy.retry_after("fixture") == 0
    assert policy.state_count == 1


def test_failure_threshold(policy):
    """THR-02: Threshold activates temporary protection."""

    key = "fixture"
    assert policy.retry_after(key) == 0

    for _ in range(policy.FAILURE_THRESHOLD - 1):
        policy.record_failure(key)

    assert policy.retry_after(key) == 0

    policy.record_failure(key)

    assert policy.retry_after(key) == policy.INITIAL_COOLDOWN


def test_cooldown_recovery(policy, clock):
    """THR-03: Temporary restriction expires automatically."""

    key = "fixture"
    policy.retry_after(key)

    for _ in range(policy.FAILURE_THRESHOLD):
        policy.record_failure(key)

    clock.advance(policy.INITIAL_COOLDOWN)

    assert policy.retry_after(key) == 0


def test_cooldown_cap(policy, clock):
    """THR-04: Synthetic state escalation remains bounded."""

    key = "fixture"

    for expected in (30, 60, 120, 120):
        assert policy.retry_after(key) == 0

        for _ in range(policy.FAILURE_THRESHOLD):
            policy.record_failure(key)

        assert policy.retry_after(key) == expected

        clock.advance(expected)


def test_active_cooldown_not_extended(policy, clock):
    """THR-05: Restricted state does not extend indefinitely."""

    key = "fixture"
    policy.retry_after(key)

    for _ in range(policy.FAILURE_THRESHOLD):
        policy.record_failure(key)

    clock.advance(5)

    policy.record_failure(key)

    assert policy.retry_after(key) == 25


def test_success_clears_state(policy):
    """THR-06: Successful authentication clears state."""

    key = "fixture"

    policy.retry_after(key)
    policy.record_failure(key)
    policy.record_success(key)

    assert policy.state_count == 0
    assert policy.retry_after(key) == 0


def test_independent_states(policy):
    """THR-07: Distinct synthetic states remain independent."""

    policy.retry_after("fixture-a")

    for _ in range(policy.FAILURE_THRESHOLD):
        policy.record_failure("fixture-a")

    assert policy.retry_after("fixture-b") == 0


def test_instance_isolation(policy, clock):
    """THR-08: Policy instances do not share state."""

    policy.retry_after("fixture")

    separate = AccountThrottle(clock=clock)

    assert separate.state_count == 0
    assert separate.retry_after("fixture") == 0


def test_bounded_capacity(clock):
    """THR-09: State storage remains within capacity."""

    policy = AccountThrottle(
        clock=clock,
        max_entries=2,
    )

    assert policy.retry_after("fixture-a") == 0
    assert policy.retry_after("fixture-b") == 0

    assert policy.retry_after("fixture-c") > 0
    assert policy.state_count == 2


def test_idle_state_expiry(policy, clock):
    """THR-10: Inactive state is automatically removed."""

    policy.retry_after("fixture-a")
    policy.record_failure("fixture-a")

    clock.advance(policy.IDLE_EXPIRY)

    assert policy.retry_after("fixture-b") == 0
    assert policy.state_count == 1
