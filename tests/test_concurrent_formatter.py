import unittest

from scripts.concurrent_formatter import format_concurrent_change


class ConcurrentFormatterTest(unittest.TestCase):
    def test_formats_developer_branch_and_sorted_paths(self):
        self.assertEqual(
            format_concurrent_change(
                developer="dev-b",
                branch="test/LAB-302-concurrent-formatter-b",
                paths=("tests/test_concurrent_formatter.py", "scripts/concurrent_formatter.py"),
            ),
            "dev-b@test/LAB-302-concurrent-formatter-b: "
            "scripts/concurrent_formatter.py, tests/test_concurrent_formatter.py",
        )

    def test_rejects_empty_paths(self):
        with self.assertRaisesRegex(ValueError, "at least one path is required"):
            format_concurrent_change(
                developer="dev-b",
                branch="test/LAB-302-concurrent-formatter-b",
                paths=(),
            )


if __name__ == "__main__":
    unittest.main()
