"""Deterministic counter behavior for concurrent developer laboratory."""


def apply_variant_a(initial: int) -> dict[str, int | str]:
    """Apply developer A's single-step counter change."""

    delta = 1
    return {
        "variant": "A",
        "initial": initial,
        "delta": delta,
        "result": initial + delta,
    }
