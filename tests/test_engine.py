import unittest
from poe2_planner import engine

BUILD = b"""<PathOfBuilding2>
<Build targetVersion="0_1" level="40" className="Sorceress" ascendClassName="None" mainSocketGroup="1" characterLevelAutoMode="false"/>
<Tree activeSpec="1"><Spec treeVersion="1_0" classId="8" classInternalId="7" ascendClassId="0" nodes=""/></Tree>
<Items activeItemSet="1"><ItemSet id="1"/></Items>
<Skills activeSkillSet="1"><SkillSet id="1"><Skill enabled="true" mainActiveSkill="1">
<Gem nameSpec="Spark" gemId="Metadata/Items/Gems/SkillGemSpark" level="8" quality="0" enabled="true"/>
</Skill></SkillSet></Skills>
</PathOfBuilding2>"""


class EngineTests(unittest.TestCase):
    def test_reference(self):
        actual = engine.calculate(BUILD)
        self.assertEqual(actual["version"], "0.27.0")
        self.assertTrue(actual["verified"])
        self.assertIn("GUI", actual["warnings"][0])
        stats = actual["stats"]
        self.assertEqual(len(stats), 843)
        self.assertEqual(stats["Life"], 510)
        self.assertEqual(stats["Mana"], 220)
        self.assertEqual(stats["EnergyShield"], 0)
        for element in ("Fire", "Cold", "Lightning"):
            self.assertEqual(stats[element + "Resist"], -60)
        self.assertAlmostEqual(stats["CombinedDPS"], 18.296428571429)

    def test_verification_pins(self):
        from unittest.mock import patch
        for field in ("VERSION", "CHECKED", "_SCRIPT"):
            with self.subTest(field=field), patch.object(engine, field, b"changed"):
                self.assertFalse(engine._gui_checked())
        with patch.object(engine.Path, "read_bytes", return_value=b"changed"):
            self.assertFalse(engine._gui_checked())

    def test_gui_variants(self):
        from poe2_planner.experiments import experiment
        cases = [
            (dict(kind="passive", add=[44871]), "EnergyShield", 10),
            (dict(kind="support", group=1, name="Controlled Destruction"), "CombinedDPS", 22.142857142857),
        ]
        for change, key, expected in cases:
            with self.subTest(change=change):
                result = experiment(BUILD, change)
                self.assertTrue(result["verified"])
                self.assertAlmostEqual(result["after"][key], expected)

    def test_recalculate_code(self):
        import base64
        import zlib
        xml = BUILD.replace(b'level="8"', b'level="15"').replace(
            b'characterLevelAutoMode="false"/>',
            b'characterLevelAutoMode="false"><PlayerStat stat="Life" value="99999"/></Build>')
        code = base64.urlsafe_b64encode(zlib.compress(xml)).rstrip(b"=")
        stats = engine.calculate(code)["stats"]
        self.assertEqual(stats["Life"], 510)
        self.assertAlmostEqual(stats["CombinedDPS"], 49.05)

    def test_reject(self):
        for raw in (None, b"", b"account:secret", b"https://example.org/secret",
                    b"<secret>", BUILD.replace(b'level="40"', b'level="secret"'),
                    BUILD.replace(b'1_0', b'../secret')):
            with self.assertRaises(ValueError) as error:
                engine.calculate(raw)
            self.assertNotIn("secret", str(error.exception))

    def test_ring(self):
        from poe2_planner.experiments import experiment
        xml = BUILD.replace(b'<ItemSet id="1"/>', b'<ItemSet id="1"><Slot name="Ring 1" itemId="0"/></ItemSet>')
        ring = """Rarity: RARE
Test Band
Iron Ring
Item Level: 40
+50 to maximum Life
+20% to Fire Resistance"""
        result = experiment(xml, dict(kind="item", slot="Ring 1", text=ring))
        self.assertTrue(result["verified"])
        self.assertEqual(result["after"]["Life"], 560)
        self.assertEqual(result["delta"]["Life"], 50)
        self.assertEqual(result["delta"]["FireResist"], 20)
