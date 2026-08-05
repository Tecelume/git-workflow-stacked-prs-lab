import unittest

from lab.ui import render_delivery


class DeliveryUiTest(unittest.TestCase):
    def test_renders_complete_delivery(self):
        self.assertEqual(render_delivery("LAB-103"), "Delivery LAB-103:ui")


if __name__ == "__main__":
    unittest.main()
