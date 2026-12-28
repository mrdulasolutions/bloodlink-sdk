import unittest

from driver import decode


class Contract(unittest.TestCase):
    def test_unknown(self):
        with self.assertRaises(ValueError):
            decode("unknown.action", b"")
