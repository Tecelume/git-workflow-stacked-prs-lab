"""Model observable LinearB inputs without pretending to reproduce LinearB."""

from __future__ import annotations

from datetime import datetime
from typing import Any


def _timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _duration_seconds(start: str, end: str) -> int:
    return int((_timestamp(end) - _timestamp(start)).total_seconds())


def classify_size_band(changes: int) -> str:
    if changes < 100:
        return "elite"
    if changes <= 155:
        return "good"
    if changes <= 228:
        return "fair"
    return "needs_focus"


def model_pull_request(
    pull_request: dict[str, Any], *, excluded_base_prefixes: tuple[str, ...]
) -> dict[str, Any]:
    """Return reproducible observations from supplied Git/Jira/deploy events."""

    base = pull_request["base"]
    normalized_base = base.lower()
    matched_prefix = next(
        (
            prefix
            for prefix in excluded_base_prefixes
            if normalized_base.startswith(prefix.lower())
        ),
        None,
    )
    changes = pull_request["additions"] + pull_request["deletions"]

    jira_start = pull_request.get("jira_in_progress_at")
    commits = pull_request.get("commits", [])
    created_at = pull_request["created_at"]
    if jira_start:
        coding = {
            "status": "observed",
            "seconds": _duration_seconds(jira_start, created_at),
            "basis": "jira_in_progress",
            "madeiramadeira_comparable": True,
        }
    elif commits:
        first_commit = min(commit["authored_at"] for commit in commits)
        coding = {
            "status": "observed",
            "seconds": _duration_seconds(first_commit, created_at),
            "basis": "first_commit",
            "madeiramadeira_comparable": False,
        }
    else:
        coding = {
            "status": "not_observed",
            "seconds": None,
            "basis": None,
            "madeiramadeira_comparable": False,
        }

    review_events = sorted(
        pull_request.get("review_events", []), key=lambda event: event["at"]
    )
    merged_at = pull_request.get("merged_at")
    if review_events:
        first_review = review_events[0]["at"]
        pickup = {
            "status": "observed",
            "seconds": _duration_seconds(created_at, first_review),
        }
        review = (
            {
                "status": "observed",
                "seconds": _duration_seconds(first_review, merged_at),
            }
            if merged_at
            else {"status": "in_progress", "seconds": None}
        )
    else:
        pickup = {"status": "not_observed", "seconds": None}
        review = {"status": "not_observed", "seconds": None}

    deployment_at = pull_request.get("deployment_at")
    if merged_at and deployment_at:
        deploy = {
            "status": "observed",
            "seconds": _duration_seconds(merged_at, deployment_at),
        }
    else:
        deploy = {"status": "not_observed", "seconds": None}

    return {
        "number": pull_request["number"],
        "scope": {
            "included": matched_prefix is None,
            "matched_prefix": matched_prefix,
        },
        "pr_size": {"changes": changes, "band": classify_size_band(changes)},
        "phases": {
            "coding": coding,
            "pickup": pickup,
            "review": review,
            "deploy": deploy,
        },
    }
