import unittest

from scripts.model_linearb_stack import model_stack


class ModelLinearBStackTest(unittest.TestCase):
    def test_summarizes_real_native_stack_baseline_without_overclaiming(self):
        pull_requests = [
            {
                "number": 2,
                "base": "production",
                "additions": 46,
                "deletions": 0,
                "created_at": "2026-08-05T16:09:07Z",
                "merged_at": "2026-08-05T16:11:04Z",
                "commits": [{"authored_at": "2026-08-05T16:03:39Z"}],
                "review_events": [],
                "deployment_at": None,
                "jira_in_progress_at": None,
            },
            {
                "number": 3,
                "base": "feat/LAB-101-domain",
                "additions": 24,
                "deletions": 0,
                "created_at": "2026-08-05T16:09:12Z",
                "merged_at": "2026-08-05T16:11:05Z",
                "commits": [{"authored_at": "2026-08-05T16:05:24Z"}],
                "review_events": [],
                "deployment_at": None,
                "jira_in_progress_at": None,
            },
            {
                "number": 4,
                "base": "feat/LAB-102-api",
                "additions": 24,
                "deletions": 0,
                "created_at": "2026-08-05T16:09:17Z",
                "merged_at": "2026-08-05T16:11:06Z",
                "commits": [{"authored_at": "2026-08-05T16:08:14Z"}],
                "review_events": [],
                "deployment_at": None,
                "jira_in_progress_at": None,
            },
        ]

        result = model_stack(
            pull_requests,
            excluded_base_prefixes=("release", "staging"),
        )

        self.assertEqual(result["pr_count"], 3)
        self.assertEqual(result["included_prs"], [2, 3, 4])
        self.assertEqual(result["excluded_prs"], [])
        self.assertEqual(result["size_bands"], {"elite": 3})
        self.assertEqual(result["combined_changes"], 94)
        self.assertEqual(result["combined_size_band"], "elite")
        self.assertEqual(
            result["phase_coverage"],
            {
                "jira_comparable_coding": 0,
                "git_fallback_coding": 3,
                "pickup": 0,
                "review": 0,
                "deploy": 0,
            },
        )
        self.assertTrue(
            any("combined change was already elite" in item for item in result["limits"])
        )
        self.assertTrue(
            any("no human review events" in item for item in result["limits"])
        )
        self.assertTrue(any("no deployment events" in item for item in result["limits"]))

    def test_exposes_release_base_exclusion_in_celebris_topology(self):
        result = model_stack(
            [
                {
                    "number": 20,
                    "base": "release-LAB-200",
                    "additions": 80,
                    "deletions": 20,
                    "created_at": "2026-08-05T12:00:00Z",
                    "merged_at": None,
                    "commits": [],
                    "review_events": [],
                    "deployment_at": None,
                    "jira_in_progress_at": None,
                },
                {
                    "number": 21,
                    "base": "production",
                    "additions": 250,
                    "deletions": 20,
                    "created_at": "2026-08-05T13:00:00Z",
                    "merged_at": None,
                    "commits": [],
                    "review_events": [],
                    "deployment_at": None,
                    "jira_in_progress_at": None,
                },
            ],
            excluded_base_prefixes=("release", "staging"),
        )

        self.assertEqual(result["excluded_prs"], [20])
        self.assertEqual(result["included_prs"], [21])
        self.assertEqual(result["pr_results"][1]["pr_size"]["band"], "needs_focus")


if __name__ == "__main__":
    unittest.main()
