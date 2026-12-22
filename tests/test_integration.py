import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from poe2_planner import __main__ as cli, server
from tests.test_engine import BUILD


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        self.enterContext(patch.object(server, "HOME", home))
        self.enterContext(patch.object(cli, "HOME", home))
        self.xml = home / "import" / "example.xml"
        self.xml.parent.mkdir()
        self.xml.write_bytes(BUILD)
        self.original = self.call("import_snapshot", hero="Example", filename=self.xml.name)
        self.params = dict(snapshot_id=self.original["snapshot_id"], filename=self.xml.name)

    def call(self, name, **args):
        request = dict(jsonrpc="2.0", id=1, method="tools/call", params=dict(name=name, arguments=args))
        result = server.reply(request, ready=True)["result"]
        self.assertFalse(result["isError"], result)
        return json.loads(result["content"][0]["text"])

    def cli(self, *args):
        with patch.object(sys, "argv", ["poe2_planner", *args]), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(), 0)
            return json.loads(out.getvalue())

    def test_compare(self):
        self.assertEqual(self.call("history", hero="Example")["snapshots"], [self.original])
        self.assertEqual(self.call("history", hero="Other")["snapshots"], [])
        self.assertEqual(self.call("show", snapshot_id=self.params["snapshot_id"])["level"], 40)
        keys = ["CombinedDPS", "Life", "MissingStat"]
        base = self.call("calculate", **self.params, stats=keys)
        self.assertTrue(base["verified"])
        self.assertIsNone(base["stats"]["MissingStat"])
        self.assertEqual(self.cli("calculate", "--hero", "Example", "--stats", *keys)["stats"], base["stats"])
        change = dict(kind="support", name="Controlled Destruction", group=1)
        result = self.call("experiment", **self.params, change=change, stats=keys)
        self.assertTrue(result["verified"])
        self.assertEqual(result["before"], base["stats"])
        self.assertAlmostEqual(result["after"]["CombinedDPS"], 22.142857142857)
        via_cli = self.cli("experiment", "--hero", "Example", "--change", json.dumps(change), "--stats", *keys)
        self.assertEqual(via_cli["delta"], result["delta"])
        self.assertEqual(self.xml.read_bytes(), BUILD)

    def test_changed_export(self):
        self.xml.write_bytes(BUILD.replace(b'level="40"', b'level="41"'))
        with self.assertRaises(ValueError):
            server.dispatch("calculate", self.params)

    def test_reject_paths_and_wrong_inputs(self):
        for filename in ("../outside.xml", "Settings.xml", "Client.txt", "plan.build"):
            with self.assertRaises(ValueError):
                server.dispatch("import_snapshot", dict(filename=filename, hero="Example"))

    def test_tree(self):
        routes = self.call("passives", **self.params, options=dict(targets=[44871], evaluate=0))
        self.assertEqual(routes["routes"][0]["cost"], 1)
