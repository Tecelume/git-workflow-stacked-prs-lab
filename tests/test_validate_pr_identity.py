import unittest

from scripts.validate_pr_identity import extract_keys, validate_identity


class ValidatePullRequestIdentityTest(unittest.TestCase):
    def test_extracts_unique_keys(self):
        self.assertEqual(extract_keys("feat/LAB-101-domain LAB-101"), {"LAB-101"})

    def test_accepts_one_consistent_key(self):
        errors = validate_identity(
            branch="feat/LAB-101-domain",
            title="feat(LAB-101): add domain layer",
            body="Delivery identity: LAB-101",
            commits=["feat(LAB-101): add model", "test(LAB-101): cover model"],
        )

        self.assertEqual(errors, [])

    def test_rejects_parent_and_subtask_keys_in_one_layer(self):
        errors = validate_identity(
            branch="feat/LAB-100-LAB-101-domain",
            title="feat(LAB-101): add domain layer",
            body="Parent LAB-100; delivery LAB-101",
            commits=["feat(LAB-101): add model"],
        )

        self.assertIn("expected exactly one unique LAB key, found LAB-100, LAB-101", errors)

    def test_rejects_inconsistent_commit_key(self):
        errors = validate_identity(
            branch="feat/LAB-101-domain",
            title="feat(LAB-101): add domain layer",
            body="Delivery identity: LAB-101",
            commits=["test(LAB-102): cover model"],
        )

        self.assertIn("commit 1 does not use LAB-101", errors)


if __name__ == "__main__":
    unittest.main()
