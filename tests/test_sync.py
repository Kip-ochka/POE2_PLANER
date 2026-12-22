import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from poe2_planner import server
from tests.test_engine import BUILD


class SyncTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.enterContext(patch.object(server, "HOME", self.root))
        builds = self.root / "Builds"
        builds.mkdir()
        config = {"Example": {"builds": str(builds), "class": "Sorceress", "league": "Test"}}
        (self.root / "pob-sync.json").write_text(json.dumps(config), encoding="utf-8")
        self.source = builds / "Example - Sync.xml"
        marker = hashlib.sha1(b"Example").hexdigest()
        tag = f'<Import lastRealm="PoE2" lastCharacterHash="{marker}" lastLeague="Test"/>'
        self.raw = BUILD.replace(b"<Build ", tag.encode() + b"<Build ").replace(
            b'<ItemSet id="1"/>', b'<Item id="1">Ring</Item><ItemSet id="1"/>')
        self.source.write_bytes(self.raw)

    def sync(self):
        return server.dispatch("sync", {"hero": "Example"})

    def test_repeat_and_update(self):
        original = self.sync()
        self.assertEqual(self.sync(), original)
        self.assertEqual(original["source"], "pob_save")
        self.source.write_bytes(self.raw.replace(b'level="40"', b'level="41"'))
        updated = self.sync()
        self.assertEqual(updated["level"], 41)
        self.assertNotEqual(updated["filename"], original["filename"])
        self.assertEqual((self.root / "import" / original["filename"]).read_bytes(), self.raw)
        self.assertEqual(len(server.dispatch("history", {})["snapshots"]), 2)
        os.utime(self.source, (1, 1))
        with self.assertRaises(ValueError):
            self.sync()

    def test_wrong_hero_realm_league_class_or_incomplete_import(self):
        for field in (b"lastCharacterHash", b"PoE2", b"Test", b"Sorceress", b"Gem ", b'Item id="1">Ring</Item'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.source.write_bytes(self.raw.replace(field, b"wrong "))
                self.sync()
        self.assertFalse((self.root / "import").exists())

    def test_no_path_from_mcp(self):
        with self.assertRaises(ValueError):
            server.dispatch("sync", {"hero": "Example", "builds": str(self.root)})
