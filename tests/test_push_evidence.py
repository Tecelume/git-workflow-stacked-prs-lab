import json
import tempfile
import unittest
from pathlib import Path

from scripts.push_evidence import build_evidence, write_summary


class PushEvidenceTest(unittest.TestCase):
    def test_builds_bounded_push_evidence(self):
        event = {
            "before": "a" * 40,
            "after": "b" * 40,
            "commits": [{"id": "1"}, {"id": "2"}],
            "created": False,
            "forced": False,
            "pusher": {"email": "must-not-be-copied@example.com"},
        }

        self.assertEqual(
            build_evidence(event),
            {
                "before": "a" * 40,
                "after": "b" * 40,
                "commit_count": 2,
                "created": False,
                "forced": False,
            },
        )

    def test_writes_json_summary(self):
        evidence = {"before": "a", "after": "b", "commit_count": 1}
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "summary.md"

            write_summary(target, evidence)

            rendered = target.read_text()
            self.assertIn("## Production push evidence", rendered)
            self.assertIn(json.dumps(evidence, indent=2), rendered)


if __name__ == "__main__":
    unittest.main()
