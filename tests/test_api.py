import unittest

from lab.api import describe_delivery
from lab.domain import DeliverySlice


class DeliveryApiTest(unittest.TestCase):
    def test_describes_domain_slice(self):
        delivery = DeliverySlice(key="LAB-102", name="api")

        self.assertEqual(describe_delivery(delivery), {"id": "LAB-102:api"})


if __name__ == "__main__":
    unittest.main()
