"""Create bounded evidence from a GitHub push event."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


def build_evidence(event: dict[str, Any]) -> dict[str, Any]:
    """Select only fields required to reason about production updates."""

    return {
        "before": event.get("before"),
        "after": event.get("after"),
        "commit_count": len(event.get("commits", [])),
        "created": event.get("created"),
        "forced": event.get("forced"),
    }


def write_summary(target: Path, evidence: dict[str, Any]) -> None:
    """Write evidence to a GitHub step summary."""

    target.write_text(
        "## Production push evidence\n\n```json\n"
        + json.dumps(evidence, indent=2)
        + "\n```\n"
    )


def main() -> None:
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    evidence = build_evidence(event)
    write_summary(Path(os.environ["GITHUB_STEP_SUMMARY"]), evidence)
    print(json.dumps(evidence, sort_keys=True))


if __name__ == "__main__":
    main()

