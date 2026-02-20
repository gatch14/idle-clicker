import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import format_number


class TestFormatNumber(unittest.TestCase):

    def test_zero(self):
        self.assertEqual(format_number(0), "0")

    def test_below_1000(self):
        self.assertEqual(format_number(1), "1")
        self.assertEqual(format_number(999), "999")
        self.assertEqual(format_number(500), "500")

    def test_exactly_1000(self):
        # Exactly 1000 is the K threshold — must return "1.0K" per spec
        self.assertEqual(format_number(1000), "1.0K")

    def test_k_range(self):
        self.assertEqual(format_number(1500), "1.5K")
        # 999_999 is just below 1M — stays in K range (no rounding to M)
        self.assertEqual(format_number(999_999), "1000.0K")

    def test_m_range(self):
        self.assertEqual(format_number(1_000_000), "1.0M")
        self.assertEqual(format_number(1_500_000), "1.5M")

    def test_b_range(self):
        self.assertEqual(format_number(1_000_000_000), "1.0B")
        self.assertEqual(format_number(2_300_000_000), "2.3B")

    def test_t_range(self):
        self.assertEqual(format_number(1_000_000_000_000), "1.0T")
        self.assertEqual(format_number(4_100_000_000_000), "4.1T")


if __name__ == '__main__':
    unittest.main()
