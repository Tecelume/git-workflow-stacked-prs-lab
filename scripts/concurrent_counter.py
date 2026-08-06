"""Synthetic counter variant used to provoke a concurrent add/add conflict."""


def counter_variant() -> str:
    """Return the intentionally incompatible implementation identity."""

    return "C"


def next_counter(current: int) -> int:
    """Move downward, deliberately conflicting with the other lab variant."""

    return current - 1
