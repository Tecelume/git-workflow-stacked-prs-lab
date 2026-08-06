import unittest

from scripts.concurrent_counter import counter_variant, next_counter


class ConcurrentCounterVariantCTest(unittest.TestCase):
    def test_counter_variant_identifies_developer_c(self) -> None:
        self.assertEqual(counter_variant(), "C")

    def test_variant_c_counts_down(self) -> None:
        self.assertEqual(next_counter(10), 9)

    def test_variant_c_crosses_zero(self) -> None:
        self.assertEqual(next_counter(0), -1)


if __name__ == "__main__":
    unittest.main()
