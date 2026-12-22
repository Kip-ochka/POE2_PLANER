"""Local PoB 2 exports. No Lua execution, network or account access."""
import base64
import math
import re
import zlib
from xml.etree import ElementTree as ET

from .engine import SOURCE

LIMIT = 5 * 1024 * 1024
TREES = SOURCE / "src/TreeData"


def require(condition):
    if not condition:
        raise ValueError("Некорректный или неполный экспорт PoB 2.")


def decode(raw):
    require(0 < len(raw) <= LIMIT)
    raw = raw.removeprefix(b"\xef\xbb\xbf").strip()
    if not raw.startswith(b"<"):
        code = b"".join(raw.split())
        packed = base64.b64decode(code + b"=" * (-len(code) % 4), altchars=b"-_", validate=True)
        stream = zlib.decompressobj()
        try:
            raw = stream.decompress(packed, LIMIT + 1)
        except zlib.error:
            raise ValueError("Повреждённый код PoB.") from None
        require(len(raw) <= LIMIT and stream.eof and not stream.unused_data)
    # Force UTF-8 before parsing so UTF-16 cannot hide a DTD.
    xml = raw.decode("utf-8-sig").strip()
    require("\0" not in xml and "<!DOCTYPE" not in xml and "<!ENTITY" not in xml)
    require(xml.count("<") < 60000)
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        raise ValueError("Повреждённый XML.") from None
    require(root.tag == "PathOfBuilding2")
    for tag in ("Build", "Items", "Skills", "Tree"):
        require(len(root.findall(tag)) == 1)
    return root


def select(section, tag):
    sets = section.findall(tag)
    if not sets:
        return section
    selected = section.get("active" + tag, sets[0].get("id"))
    matches = [s for s in sets if s.get("id") == selected]
    require(len(matches) == 1)
    return matches[0]


def node_names(version, ids):
    # Parse only the top-level node keys and their name, never evaluate Lua.
    if not re.fullmatch(r"\d{1,3}_\d{1,3}", version):
        return {}
    path = TREES / version / "tree.lua"
    if not path.is_file():
        return {}
    names = {}
    key = None
    with path.open(encoding="utf-8") as lines:
        for line in lines:
            if line.startswith("\tnodes={"):
                break
        for line in lines:
            if line.startswith("\t}"):
                break
            match = re.match(r"^\t\t\[(\d+)\]=\{", line)
            if match:
                key = match[1]
            elif key in ids and line.startswith('\t\t\tname="'):
                names[key] = line.split('"', 2)[1]
    return names


def tree_data(section):
    index = int(section.get("activeSpec", 1))
    specs = section.findall("Spec")
    require(1 <= index <= len(specs))
    spec = specs[index - 1]
    require("nodes" in spec.attrib)

    def nodes(element):
        value = element.get("nodes", "")
        require(re.fullmatch(r"[0-9,]*", value))
        return [v for v in value.split(",") if v]

    ids = nodes(spec)
    split = {str(i): nodes(e) for i in range(1, 4)
             if (e := spec.find(f"WeaponSet{i}")) is not None}
    specific = {v for group in split.values() for v in group}
    version = spec.get("treeVersion", "")
    return spec, dict(spec=index, version=version, nodes=ids, weapon_sets=split,
                      shared=[v for v in ids if v not in specific],
                      names=node_names(version, set(ids) | specific),
                      masteries=spec.get("masteryEffects", ""),
                      overrides=[{"type": e.tag, **fields(e, "nodeId effectId strNodes intNodes dexNodes")}
                                 for e in spec.findall("Overrides/*")])


def fields(element, keys):
    return {k: element.get(k) for k in keys.split() if k in element.attrib}


def equipment(section, spec):
    selected = select(section, "ItemSet")
    active = int(selected.get("weaponSet") or section.get("weaponSet") or
                 (2 if selected.get("useSecondWeaponSet") == "true" else 1))
    require(active in (1, 2, 3))
    catalog = {e.get("id"): e for e in section.findall("Item")}
    require(None not in catalog and len(catalog) == len(section.findall("Item")))
    equipped = {}
    size = 0
    for slot in selected.findall("Slot") + spec.findall("Sockets/Socket"):
        ref = slot.get("itemId")
        if ref in ("0", "nil", ""):
            continue
        name = slot.get("name") if slot.tag == "Slot" else "Jewel " + slot.get("nodeId", "")
        require(name and ref in catalog and name not in equipped)
        item = catalog[ref]
        size += len(item.text or "")
        require(size <= LIMIT)
        lines = [s.strip() for s in (item.text or "").splitlines() if s.strip()]
        require(lines)
        rarity = next((i for i, s in enumerate(lines) if s.startswith("Rarity:")), -1)
        title = lines[rarity + 1] if rarity + 1 < len(lines) else lines[0]
        weapon = None
        if name.startswith("Weapon "):
            weapon = 3 if name.endswith(" Set 3") else 2 if name.endswith(" Swap") else 1
        equipped[name] = dict(id=ref, name=title, weapon_set=weapon,
                              active=slot.get("active") == "true" if "active" in slot.attrib else None,
                              text="\n".join(lines), **fields(item, "variant variantAlt"))
    return selected.get("id"), active, equipped


def parse(raw):
    root = decode(raw)
    build = root.find("Build")
    level = int(build.get("level", "0"))
    require(1 <= level <= 100 and build.get("className"))
    spec, tree = tree_data(root.find("Tree"))
    item_set, weapon_set, items = equipment(root.find("Items"), spec)
    skills = select(root.find("Skills"), "SkillSet")
    groups = []
    for group in skills.findall("Skill"):
        if group.get("removed") == "true":
            continue
        gems = [fields(g, "nameSpec skillId gemId variantId level quality enabled count")
                for g in group.findall("Gem")]
        groups.append(dict(index=len(groups) + 1, gems=gems,
                           **fields(group, "slot enabled set1 set2 set3 includeInFullDPS mainActiveSkill")))
    stats = {}
    for stat in build.findall("PlayerStat"):
        key, value = stat.get("stat"), stat.get("value")
        if key and value:
            try:
                number = float(value)
            except ValueError:
                continue
            stats[key] = number if math.isfinite(number) else None
    return dict(level=level, character_class=build.get("className"),
                ascendancy=build.get("ascendClassName"), auto_level=build.get("characterLevelAutoMode") == "true",
                main_group=int(build.get("mainSocketGroup") or 1), item_set=item_set,
                weapon_set=weapon_set, equipment=items, skill_set=skills.get("id"),
                skills=groups, tree=tree, exported_stats=stats)
