import unittest

from scripts.concurrent_counter import apply_variant_a


class ConcurrentCounterVariantATest(unittest.TestCase):
    def test_variant_a_increments_by_one_with_stable_identity(self):
        self.assertEqual(
            apply_variant_a(10),
            {
                "variant": "A",
                "initial": 10,
                "delta": 1,
                "result": 11,
            },
        )

    def test_variant_a_accepts_zero(self):
        self.assertEqual(apply_variant_a(0)["result"], 1)


if __name__ == "__main__":
    unittest.main()
