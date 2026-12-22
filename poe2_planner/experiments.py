"""Local, disposable PoB edits. Only the calculator supplies statistics."""
import json
import math
import re
from functools import lru_cache
from xml.etree import ElementTree as ET

from . import importer


def _check(ok):
    if not ok:
        raise ValueError("Некорректный экспорт или параметры эксперимента.")


def _at(elements, index):
    _check(type(index) is int and 1 <= index <= len(elements))
    return elements[index - 1]


def _spec(root):
    tree = root.find("Tree")
    return _at(tree.findall("Spec"), int(tree.get("activeSpec", "1")))


def _item(root, change):
    items = root.find("Items")
    name, text = change["slot"], change["text"]
    _check(isinstance(name, str) and name and isinstance(text, str)
           and 0 < len(text.strip()) <= importer.LIMIT)
    if name.startswith("Jewel "):
        slots = [s for s in _spec(root).findall("Sockets/Socket")
                 if s.get("nodeId") == name[6:]]
    else:
        slots = [s for s in importer.select(items, "ItemSet").findall("Slot")
                 if s.get("name") == name]
    _check(len(slots) == 1)
    # Other sets may still reference the old item.
    ids = {int(i.get("id")) for i in items.findall("Item")}
    new_id = str(next(i for i in range(1, len(ids) + 2) if i not in ids))
    item = ET.Element("Item", id=new_id)
    item.text = "\n" + text.strip() + "\n"
    items.insert(0, item)
    slots[0].set("itemId", new_id)
    slots[0].attrib.pop("itemPbURL", None)


@lru_cache(maxsize=2)
def _nodes(version):
    _check(re.fullmatch(r"[0-9]{1,3}_[0-9]{1,3}", version))
    data = json.loads((importer.TREES / version / "tree.json").read_bytes())
    return {key for key, node in data["nodes"].items()
            if node.get("group") and not node.get("classesStart")
            and not node.get("isAscendancyStart") and not node.get("isProxy")}


def _ids(values):
    _check(isinstance(values, list))
    _check(all(type(v) in (str, int) and re.fullmatch(r"[1-9][0-9]*", str(v))
               for v in values))
    result = list(map(str, values))
    _check(len(result) == len(set(result)))
    return result


def _passive(root, change):
    spec = _spec(root)
    add = _ids(change.get("add", []))
    remove = set(_ids(change.get("remove", [])))
    current = [v for v in spec.attrib["nodes"].split(",") if v]
    _check((add or remove) and remove.issubset(current) and not set(add).intersection(current))
    _check((remove | set(add)) <= _nodes(spec.get("treeVersion", "")))

    def kept(csv):
        return [v for v in csv.split(",") if v and v not in remove]

    spec.set("nodes", ",".join(kept(spec.get("nodes")) + add))
    if not remove:
        return
    for element in spec:
        if element.tag.startswith("WeaponSet"):
            element.set("nodes", ",".join(kept(element.get("nodes", ""))))
    for section in spec.findall("Overrides") + spec.findall("Sockets"):
        for entry in list(section):
            if entry.get("nodeId") in remove:
                section.remove(entry)
            elif entry.tag == "AttributeOverride":
                for key in ("strNodes", "intNodes", "dexNodes"):
                    if key in entry.attrib:
                        entry.set(key, ",".join(kept(entry.get(key))))
    if spec.get("masteryEffects"):
        pairs = re.findall(r"\{([0-9]+),([0-9]+)\}", spec.get("masteryEffects"))
        spec.set("masteryEffects", ",".join("{%s,%s}" % (n, e) for n, e in pairs
                                             if n not in remove))


@lru_cache(maxsize=1)
def _supports():
    source = (importer.TREES.parent / "Data/Gems.lua").read_text(encoding="utf-8")
    catalog = {}
    for block in source.split('\n\t["')[1:]:
        fields = dict(re.findall(r'^\t\t(\w+) = "([^"]+)",', block, re.M))
        if fields.get("gemType") == "Support":
            catalog.setdefault(fields["name"].casefold(), []).append(fields)
    return catalog


def _support(root, change):
    skills = importer.select(root.find("Skills"), "SkillSet")
    group = _at([g for g in skills.findall("Skill") if g.get("removed") != "true"],
                change["group"])
    gems = group.findall("Gem")
    name = change["name"]
    _check(gems and isinstance(name, str))
    catalog = _supports()
    matches = catalog.get(name.strip().casefold(), [])
    _check(len(matches) == 1)
    data = matches[0]
    gem = ET.Element("Gem", nameSpec=data["name"], gemId=data["gameId"],
                     variantId=data["variantId"], skillId=data["grantedEffectId"],
                     level="1", quality="0", enabled="true", count="1")
    if "replace" in change:
        old = _at(gems, change["replace"])
        _check(old.get("nameSpec", "").casefold() in catalog
               or old.get("skillId", "").startswith("Support"))
        group.insert(list(group).index(old), gem)
        group.remove(old)
    else:
        group.append(gem)


def _modified(raw, change):
    try:
        _check(isinstance(raw, bytes) and isinstance(change, dict))
        root = importer.decode(raw)
        actions = {"item": _item, "passive": _passive, "support": _support}
        actions[change["kind"]](root, change)
        result = ET.tostring(root, encoding="utf-8")
        importer.decode(result)
        return result
    except (ValueError, KeyError, TypeError, OSError, RecursionError, OverflowError):
        raise ValueError("Не удалось применить изменение к экспорту PoB.") from None


def _calculate(raw):
    from .engine import calculate
    return calculate(raw)


def experiment(raw: bytes, change: dict) -> dict:
    modified = _modified(raw, change)
    warnings = []
    verified = True

    def run(source):
        nonlocal verified
        result = _calculate(source)
        verified &= result.get("verified") is True
        warnings.extend(result.get("warnings", []))
        return {k: v for k, v in result["stats"].items()
                if type(v) in (int, float) and math.isfinite(v)}

    before = run(raw)
    try:
        after = run(modified)
    finally:
        restored = run(raw)
    if restored.keys() != before.keys() or any(
        not math.isclose(v, restored[k], rel_tol=1e-10, abs_tol=1e-10)
        for k, v in before.items()
    ):
        verified = False
        warnings.append("Повторный расчёт исходного билда дал другие характеристики.")
    if before.keys() != after.keys():
        warnings.append("Разница рассчитана только для общих числовых характеристик.")
    delta = {k: after[k] - v for k, v in before.items() if k in after}
    if not delta or not all(map(math.isfinite, delta.values())):
        verified = False
        delta = {}
        warnings.append("Нет сопоставимых конечных значений.")
    if not verified:
        warnings.append("Расчёт не подтверждён. Не использовать для ранжирования.")
    return dict(before=before, after=after, delta=delta, verified=verified,
                warnings=list(dict.fromkeys(warnings)))
