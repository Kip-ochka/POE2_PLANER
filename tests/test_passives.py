import json
import unittest
from unittest.mock import patch

from poe2_planner.passives import advise


class PassiveTests(unittest.TestCase):
    def setUp(self):
        self.tree = dict(version="1_0", nodes=[], weapon_sets={})
        self.hero = dict(character_class="Witch", weapon_set=2, tree=self.tree)

    def test_versions_and_goals(self):
        for version in ("0_1", "0_2", "0_3", "0_4", "0_5", "1_0"):
            self.tree["version"] = version
            result = advise(self.hero, dict(limit=1))
            self.assertEqual([r["goal"] for r in result["routes"]], ["damage", "defense", "resources"])
            json.dumps(result, allow_nan=False)

    def test_path_and_variant(self):
        opts = dict(targets=[1755, "4739", 999999], max_points=2)
        result = advise(self.hero, opts)
        self.assertEqual(result["missing"][0]["id"], "999999")
        route = result["routes"][1]
        self.assertEqual(route["add"], ["4739", "18845", "1755"])
        self.assertEqual(route["cost"], 3)
        self.assertFalse(route["within_limit"])
        self.assertIn("Minion", route["path"][-1]["name"])
        self.hero["character_class"] = "Sorceress"
        self.assertEqual(advise(self.hero, opts)["routes"][1]["path"][-1]["name"], "Spell Damage")

    def test_weapon_sets(self):
        self.tree.update(nodes=["4739", "18845"], weapon_sets={"2": ["18845"]})
        opts = dict(targets=[1755], weapon_set="active", weapon_limit=1)
        route = advise(self.hero, opts)["routes"][0]
        self.assertEqual(route["start"], "18845")
        self.assertEqual(route["cost"], 1)
        self.assertFalse(route["within_limit"])
        for mode in ("shared", 1, 3):
            result = advise(self.hero, dict(targets=[18845], weapon_set=mode))
            self.assertEqual(result["missing"][0]["reason"], "unavailable")

    def test_global_nodes(self):
        self.assertTrue(advise(self.hero, dict(targets=[52]))["routes"])
        self.assertFalse(advise(self.hero, dict(targets=[52], weapon_set=2))["routes"])

    def test_localization_and_budget(self):
        ru = advise(self.hero, dict(query="мана", goal="ресурсы", max_points=3))
        en = advise(self.hero, dict(query="mana", goal="resources", lang="en", max_points=3))
        self.assertEqual(ru["routes"][0]["target"], en["routes"][0]["target"])
        self.assertEqual(len(en["routes"]), 1)
        self.assertFalse(advise(self.hero, dict(max_points=0))["routes"])

    def test_experiment(self):
        opts = dict(raw=b"private", targets=[4739, 1755])
        with patch.dict("sys.modules", {"poe2_planner.experiments": unittest.mock.Mock()}) as modules:
            experiment = modules["poe2_planner.experiments"].experiment
            experiment.return_value = dict(verified=False, delta={"Life": -10}, warnings=["unknown"])
            result = advise(self.hero, opts)
            experiment.assert_called_once_with(b"private", dict(kind="passive", add=[4739], remove=[]))
            self.assertFalse(result["routes"][0]["effect"]["verified"])
            self.assertNotIn("private", json.dumps(result))
            advise(self.hero, dict(opts, weapon_set=2))
            self.assertEqual(experiment.call_count, 1)

    def test_bad_options(self):
        for opts in (dict(limit=True), dict(max_points=-1), dict(targets=["x"]),
                     dict(weapon_set=4), dict(goal="unknown")):
            with self.assertRaises(ValueError):
                advise(self.hero, opts)
        self.tree["version"] = "../"
        with self.assertRaises(ValueError):
            advise(self.hero, {})
