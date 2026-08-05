"""Validate one fictitious delivery identity across a pull request layer."""

from __future__ import annotations

import re
from collections.abc import Iterable


KEY_PATTERN = re.compile(r"(?<![A-Z0-9])LAB-[0-9]+(?![A-Z0-9])")


def extract_keys(value: str) -> set[str]:
    """Return unique LAB keys found in a string."""

    return set(KEY_PATTERN.findall(value))


def validate_identity(
    *, branch: str, title: str, body: str, commits: Iterable[str]
) -> list[str]:
    """Return deterministic validation errors for one PR layer."""

    commit_messages = list(commits)
    surfaces = [branch, title, body, *commit_messages]
    all_keys = set().union(*(extract_keys(surface) for surface in surfaces))
    errors: list[str] = []

    if len(all_keys) != 1:
        rendered = ", ".join(sorted(all_keys)) or "none"
        errors.append(f"expected exactly one unique LAB key, found {rendered}")

    branch_keys = extract_keys(branch)
    expected_key = next(iter(branch_keys)) if len(branch_keys) == 1 else None
    if expected_key is None:
        errors.append("branch must contain exactly one LAB key")
        return errors

    for label, value in (("title", title), ("body", body)):
        if extract_keys(value) != {expected_key}:
            errors.append(f"{label} does not use {expected_key}")

    for index, message in enumerate(commit_messages, start=1):
        if extract_keys(message) != {expected_key}:
            errors.append(f"commit {index} does not use {expected_key}")

    return errors
