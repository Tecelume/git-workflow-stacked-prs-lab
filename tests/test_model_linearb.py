import unittest

from scripts.model_linearb import model_pull_request


class ModelLinearBPullRequestTest(unittest.TestCase):
    def test_models_included_elite_pr_from_git_events(self):
        result = model_pull_request(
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
            excluded_base_prefixes=("release", "staging"),
        )

        self.assertTrue(result["scope"]["included"])
        self.assertEqual(result["pr_size"], {"changes": 46, "band": "elite"})
        self.assertEqual(
            result["phases"]["coding"],
            {
                "status": "observed",
                "seconds": 328,
                "basis": "first_commit",
                "madeiramadeira_comparable": False,
            },
        )
        self.assertEqual(result["phases"]["pickup"]["status"], "not_observed")
        self.assertEqual(result["phases"]["review"]["status"], "not_observed")
        self.assertEqual(result["phases"]["deploy"]["status"], "not_observed")

    def test_excludes_intermediate_release_and_staging_bases(self):
        for base in ("release-LAB-100", "staging"):
            with self.subTest(base=base):
                result = model_pull_request(
                    {
                        "number": 10,
                        "base": base,
                        "additions": 101,
                        "deletions": 55,
                        "created_at": "2026-08-05T12:00:00Z",
                        "merged_at": None,
                        "commits": [{"authored_at": "2026-08-05T11:00:00Z"}],
                        "review_events": [],
                        "deployment_at": None,
                        "jira_in_progress_at": None,
                    },
                    excluded_base_prefixes=("release", "staging"),
                )

                self.assertFalse(result["scope"]["included"])
                self.assertEqual(result["scope"]["matched_prefix"], base.split("-")[0])
                self.assertEqual(result["pr_size"]["band"], "fair")

    def test_uses_jira_start_and_review_and_deployment_events_when_present(self):
        result = model_pull_request(
            {
                "number": 11,
                "base": "production",
                "additions": 80,
                "deletions": 20,
                "created_at": "2026-08-05T12:00:00Z",
                "merged_at": "2026-08-05T14:00:00Z",
                "commits": [{"authored_at": "2026-08-05T11:00:00Z"}],
                "review_events": [{"at": "2026-08-05T12:30:00Z", "author": "reviewer"}],
                "deployment_at": "2026-08-05T15:00:00Z",
                "jira_in_progress_at": "2026-08-05T10:00:00Z",
            },
            excluded_base_prefixes=("release", "staging"),
        )

        self.assertEqual(
            result["phases"]["coding"],
            {
                "status": "observed",
                "seconds": 7200,
                "basis": "jira_in_progress",
                "madeiramadeira_comparable": True,
            },
        )
        self.assertEqual(result["phases"]["pickup"]["seconds"], 1800)
        self.assertEqual(result["phases"]["review"]["seconds"], 5400)
        self.assertEqual(result["phases"]["deploy"]["seconds"], 3600)

    def test_pr_size_bands_match_current_linearb_benchmarks(self):
        expectations = ((99, "elite"), (100, "good"), (155, "good"), (156, "fair"), (228, "fair"), (229, "needs_focus"))

        for size, band in expectations:
            with self.subTest(size=size):
                result = model_pull_request(
                    {
                        "number": 12,
                        "base": "production",
                        "additions": size,
                        "deletions": 0,
                        "created_at": "2026-08-05T12:00:00Z",
                        "merged_at": None,
                        "commits": [],
                        "review_events": [],
                        "deployment_at": None,
                        "jira_in_progress_at": None,
                    },
                    excluded_base_prefixes=(),
                )

                self.assertEqual(result["pr_size"]["band"], band)


if __name__ == "__main__":
    unittest.main()
