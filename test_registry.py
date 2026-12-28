"""No live devices, local state, or network access required."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import registry


class CatalogTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.bundle = Path(tmp.name)
        self.local = self.bundle / "installed"
        env = patch.dict(os.environ, {"BLOODLINK_REGISTRY": str(self.local)})
        env.start()
        self.addCleanup(env.stop)
        self.manifest = {
            "schema": 1,
            "id": "example",
            "version": "1.0.0",
            "name": "Example",
            "transport": "ble",
            "actions": ["devices", "inspect"],
        }
        self.file = self.bundle / "example.json"
        self.file.write_text(json.dumps(self.manifest))

    def test_import_and_export(self):
        pin = registry.build_index(self.bundle)["sha256"]
        self.assertEqual(
            registry.search(self.bundle, pin, "Inspect")[0]["id"], "example"
        )
        self.assertEqual(registry.search(self.bundle, pin, "missing"), [])
        record = registry.import_entry(self.bundle, "example", pin)
        self.assertEqual(record["origin"], "community")
        self.assertEqual(registry.get_adapter("example"), record)
        self.assertEqual(registry.install(self.file, record["sha256"]), record)
        self.assertEqual(
            {a["id"] for a in registry.list_adapters()}, {"mentra-live", "example"}
        )
        self.assertEqual(registry.get_adapter("mentra-live")["origin"], "builtin")
        raw, _ = registry._get_raw("example")
        self.assertEqual(raw, self.file.read_bytes())
        with self.assertRaises(FileExistsError):
            registry._write_new(self.file, b"changed")

    def test_tamper(self):
        pin = registry.build_index(self.bundle)["sha256"]
        digest = registry.search(self.bundle, pin)[0]["sha256"]
        registry.install(self.file, digest)
        (self.local / "example.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            registry.get_adapter("example")
        self.file.write_text("{}")
        with self.assertRaisesRegex(ValueError, "mismatch"):
            registry.import_entry(self.bundle, "example", pin)
        with self.assertRaisesRegex(ValueError, "mismatch"):
            registry.search(self.bundle, "0" * 64)

    def test_forged_index(self):
        pin = registry._write_new(
            self.bundle / "index.json", json.dumps({"../evil": "0" * 64}).encode()
        )["sha256"]
        with self.assertRaisesRegex(ValueError, "Invalid adapter"):
            registry.search(self.bundle, pin)
        with self.assertRaises(ValueError):
            registry.search(self.bundle, None)

    def test_bad_input(self):
        for change in (
            {"id": "../x"},
            {"name": "a\ncmd"},
            {"version": "2"},
            {"schema": True},
            {"actions": ["shell; echo ok"]},
            {"actions": ["x", "x"]},
            {"entry": "run.sh"},
            {"transport": "unknown"},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                registry.validate({**self.manifest, **change})
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            registry._parse(b'{"id":"a","id":"b"}')
        self.file.write_bytes(b" " * 17000)
        with self.assertRaisesRegex(ValueError, "large"):
            registry._read(self.file)

    def test_no_symlink_or_builtin_replacement(self):
        alias = self.bundle / "link.json"
        alias.symlink_to(self.file)
        with self.assertRaises(OSError):
            registry._read(alias)
        with self.assertRaisesRegex(ValueError, "builtin"):
            registry.install(
                registry.BUILTINS["mentra-live"],
                registry.get_adapter("mentra-live")["sha256"],
            )
        with self.assertRaises(ValueError):
            registry.install(self.file, None)
