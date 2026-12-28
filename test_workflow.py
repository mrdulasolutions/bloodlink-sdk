import json
import tempfile
import unittest
from pathlib import Path

import registry
import workflow as w


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.profile = {
            "adapter": "mentra",
            "transport": "BLE",
            "capabilities": [
                {"id": "battery.read", "action": "mentra"},
                {
                    "id": "camera.capture",
                    "action": None,
                    "source": "https://example.org/sdk",
                },
            ],
        }

    def test_decisions(self):
        self.assertEqual(w.plan()["next"]["action"], "inspect")

        def next_stage(results):
            return w.plan(self.profile, results, root=self.root)["next"]["stage"]

        self.assertEqual(next_stage({}), "verify")
        self.assertEqual(next_stage({"mentra": {"passed": False}}), "diagnose")
        passed = {"mentra": {"passed": True}}
        self.assertEqual(next_stage(passed), "scaffold")
        path = Path(w.scaffold("mentra-live", root=self.root)["draft"])
        registry.validate(json.loads((path / "manifest.json").read_text()))
        self.assertEqual(next_stage(passed), "research")
        w.record(
            "mentra-live",
            "camera.capture",
            "https://example.org/notes",
            "needs consent",
            root=self.root,
        )
        self.assertEqual(next_stage(passed), "implement_offline")
        (path / "test_camera_capture.py").write_text("raise SystemExit()")
        self.assertEqual(next_stage(passed), "implement_offline")
        w.attest("mentra-live", "camera.capture", "manual test", root=self.root)
        self.assertEqual(next_stage(passed), "review")
        (path / "driver.py").write_text("changed")
        self.assertEqual(next_stage(passed), "implement_offline")
        self.assertEqual(
            len(w.plan(self.profile, passed, root=self.root)["verified"]), 1
        )

    def test_unknown(self):
        profile = {
            "adapter": "demo",
            "transport": "usb",
            "capabilities": [{"id": "custom.sensor", "action": "mentra"}],
        }
        draft = w.plan(profile, root=self.root)["next"]
        self.assertEqual(draft["args"][-1], "usb")
        w.scaffold("demo", "usb", root=self.root)
        got = w.plan(profile, {"mentra": {"passed": True}}, root=self.root)
        self.assertEqual(got["next"]["stage"], "research")
        self.assertFalse(got["verified"])

    def test_input(self):
        with self.assertRaises(ValueError):
            w.scaffold("../oops", root=self.root)
        w.scaffold("test", root=self.root)
        with self.assertRaises(FileExistsError):
            w.scaffold("test", root=self.root)
        with self.assertRaises(ValueError):
            w.record("test", "read", "file:///tmp/test", "x", root=self.root)
        (self.root / "test" / "sources.jsonl").symlink_to(self.root / "other")
        with self.assertRaises(ValueError):
            w.record("test", "read", "https://example.org", "x", root=self.root)
