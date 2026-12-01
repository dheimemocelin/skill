import unittest
from decimal import Decimal

from pricing import final_total


class FinalTotalTest(unittest.TestCase):
    def test_discount_applies_at_threshold(self):
        self.assertEqual(final_total(Decimal("100.00")), Decimal("90.00"))
