"""Format bounded evidence for one concurrent developer change."""

from collections.abc import Iterable


def format_concurrent_change(
    *, developer: str, branch: str, paths: Iterable[str]
) -> str:
    """Return stable text regardless of input path order."""

    ordered_paths = sorted(paths)
    if not ordered_paths:
        raise ValueError("at least one path is required")

    return f"{developer}@{branch}: {', '.join(ordered_paths)}"
