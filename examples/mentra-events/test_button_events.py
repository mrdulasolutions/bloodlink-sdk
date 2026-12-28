from unittest import TestCase

from driver import decode


class Events(TestCase):
    def test_normalized(self):
        payload = b'{"type":"button_press","buttonId":"primary","pressType":"long"}'
        self.assertEqual(
            decode("button.events", payload),
            {"buttonId": "primary", "pressType": "long"},
        )

    def test_defaults(self):
        self.assertEqual(
            decode("button.events", b'{"type":"button_press"}'),
            {"buttonId": "unknown", "pressType": "short"},
        )

    def test_malformed(self):
        for frame in (
            b"{}",
            b"bad",
            b"[]",
            b'{"type":"button_press","buttonId":3}',
            b"a" * 65537,
        ):
            with self.assertRaises(ValueError):
                decode("button.events", frame)
