import unittest

from algebra import UNDEFINED, UNKNOWN, ZERO, L, Lift, difference, logarithm, s, t


class Test(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(
            [Lift(k * s.sqrt(t), t).limit() for k in (-1, 0, 1)],
            ["zero", "no limit", "pole"],
        )

    def test_sheet(self):
        z = Lift(t, L, 1)
        self.assertIs(difference(z, Lift(t, L)), ZERO)
        self.assertEqual((z * z.inverse()).log(), 0)
        self.assertIs(logarithm(ZERO), UNDEFINED)
        self.assertIs(logarithm(UNKNOWN), UNKNOWN)
