"""Aggregate source-bounded LinearB observations for a pull request stack."""

from __future__ import annotations

from collections import Counter
from typing import Any

from scripts.model_linearb import classify_size_band, model_pull_request


def model_stack(
    pull_requests: list[dict[str, Any]],
    *,
    excluded_base_prefixes: tuple[str, ...],
) -> dict[str, Any]:
    """Summarize observable stack inputs and state evidence limitations."""

    pr_results = [
        model_pull_request(
            pull_request,
            excluded_base_prefixes=excluded_base_prefixes,
        )
        for pull_request in pull_requests
    ]
    included_prs = [
        result["number"] for result in pr_results if result["scope"]["included"]
    ]
    excluded_prs = [
        result["number"] for result in pr_results if not result["scope"]["included"]
    ]
    size_bands = dict(
        sorted(Counter(result["pr_size"]["band"] for result in pr_results).items())
    )
    combined_changes = sum(result["pr_size"]["changes"] for result in pr_results)
    combined_size_band = classify_size_band(combined_changes)

    phase_coverage = {
        "jira_comparable_coding": sum(
            result["phases"]["coding"]["madeiramadeira_comparable"]
            for result in pr_results
        ),
        "git_fallback_coding": sum(
            result["phases"]["coding"]["basis"] == "first_commit"
            for result in pr_results
        ),
        "pickup": sum(
            result["phases"]["pickup"]["status"] == "observed"
            for result in pr_results
        ),
        "review": sum(
            result["phases"]["review"]["status"] == "observed"
            for result in pr_results
        ),
        "deploy": sum(
            result["phases"]["deploy"]["status"] == "observed"
            for result in pr_results
        ),
    }

    limits: list[str] = []
    if combined_size_band == "elite":
        limits.append(
            "combined change was already elite; this baseline does not prove PR-size improvement"
        )
    if phase_coverage["jira_comparable_coding"] == 0:
        limits.append(
            "no Jira transition events; Git fallback coding is not MadeiraMadeira-comparable"
        )
    if phase_coverage["pickup"] == 0 and phase_coverage["review"] == 0:
        limits.append(
            "no human review events; pickup and review effects are not measurable"
        )
    if phase_coverage["deploy"] == 0:
        limits.append("no deployment events; deploy time is not measurable")

    return {
        "pr_count": len(pr_results),
        "included_prs": included_prs,
        "excluded_prs": excluded_prs,
        "size_bands": size_bands,
        "combined_changes": combined_changes,
        "combined_size_band": combined_size_band,
        "phase_coverage": phase_coverage,
        "limits": limits,
        "pr_results": pr_results,
    }
