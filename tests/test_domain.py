import unittest

from lab.domain import DeliverySlice


class DeliverySliceTest(unittest.TestCase):
    def test_requires_one_lab_key(self):
        delivery = DeliverySlice(key="LAB-101", name="domain")

        self.assertEqual(delivery.identifier, "LAB-101:domain")

    def test_rejects_non_lab_key(self):
        with self.assertRaisesRegex(ValueError, "invalid delivery key"):
            DeliverySlice(key="PARENT-100", name="domain")


if __name__ == "__main__":
    unittest.main()
