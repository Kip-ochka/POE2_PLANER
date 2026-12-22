"""Read the pinned PoB tree as text. No Lua evaluation or network access."""
from collections import deque
from functools import lru_cache
import json
import re

from .importer import TREES

HELP = """passives.advise: lang ru|en, goal damage|defense|resources|all
(урон|защита|ресурсы|все), query EN name/stat or RU keyword, targets [ID,...]
(independent routes / отдельные пути), weapon_set shared (default)|1|2|3|active,
max_points 0..200 (additional nodes / новые узлы), weapon_limit 0..200
(total per set / всего на набор), limit 1..20 per goal (default 3),
notable_only bool, evaluate 0..5 (default 1 with raw, shared only)."""

GOALS = {
    "damage": ("урон", r"damage|critical hit|attack speed|cast speed|penetrat|accuracy"),
    "defense": ("защита", r"armour|evasion|resistance|maximum life|energy shield|block|damage taken|deflect"),
    "resources": ("ресурсы", r"mana|spirit|\brage\b|flask|recovery|regenerate|leech|skill cost"),
}
TERMS = dict(урон="damage", броня="armour", уклонение="evasion", мана="mana",
             жизнь="life", здоровье="life", дух="spirit", крит="critical",
             щит="energy shield", блок="block", сопротивление="resistance",
             огонь="fire", холод="cold", молния="lightning", приспешники="minion",
             скорость="speed", чары="spell", атака="attack", хаос="chaos")


@lru_cache(maxsize=3)
def _load(version):
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]{1,3}_[0-9]{1,3}", version):
        raise ValueError("Invalid tree version")
    try:
        data = json.loads((TREES / version / "tree.json").read_bytes())["nodes"]
    except (OSError, ValueError):
        raise ValueError("Unavailable tree") from None
    blocked = ("ascendancyName", "isOnlyImage", "isQuestReward", "isFreeAllocate",
               "unlockConstraint", "variantRequirement", "isMultipleChoiceOption")
    nodes = {key: n for key, n in data.items() if not any(n.get(k) for k in blocked)}
    edges = {key: set() for key in nodes}
    starts = {}
    for key, node in nodes.items():
        for cls in node.get("classesStart", []):
            starts[cls] = key
        for link in node["connections"]:
            other = str(link["id"])
            if other in nodes:
                edges[key].add(other)
                edges[other].add(key)
    return nodes, {k: sorted(v, key=int) for k, v in edges.items()}, starts


def _ids(values):
    if not isinstance(values, list) or any(type(v) not in (str, int) or
                                          not re.fullmatch("[0-9]{1,9}", str(v)) for v in values):
        raise ValueError("Invalid node list")
    return list(dict.fromkeys(map(str, values)))


def _search(nodes, edges, root, owned, forbidden, mode):
    # Only connected allocations are valid sources (exclude e.g. isolated grants).
    queue = deque([root])
    parent = {root: None}
    while queue:
        for key in edges[queue.popleft()]:
            if key in owned and key not in parent and "classesStart" not in nodes[key]:
                parent[key] = None
                queue.append(key)
    queue.extend(parent)
    while queue:
        prev = queue.popleft()
        for key in edges[prev]:
            if key in parent or key in forbidden or key in owned:
                continue
            flags = nodes[key]
            if "classesStart" in flags or (not mode and "isOnlyWeaponSet" in flags):
                continue
            if mode and flags.keys() & {"isKeystone", "isJewelSocket", "containJewelSocket"}:
                continue
            parent[key] = prev
            queue.append(key)
    return parent


def advise(snapshot, options):
    try:
        return _advise(snapshot, options)
    except (TypeError, KeyError, AttributeError, OverflowError):
        raise ValueError("Invalid passive input") from None


def _advise(snapshot, opt):
    def number(key, default, low=0, high=200):
        value = opt.get(key, default)
        if type(value) is not int or not low <= value <= high:
            raise ValueError("Invalid limit")
        return value

    lang = opt.get("lang", "ru")
    ru = lang == "ru"
    goal = opt.get("goal", "all").casefold()
    goal = {**{v[0]: k for k, v in GOALS.items()}, "все": "all"}.get(goal, goal)
    query = opt.get("query", "").strip().casefold()
    query = TERMS.get(query, query)
    targets = _ids(opt.get("targets", []))
    raw = opt.get("raw")
    notable = opt.get("notable_only", False)
    if (lang not in ("ru", "en") or goal not in (*GOALS, "all") or len(targets) > 20
            or type(notable) is not bool or raw is not None and type(raw) is not bytes):
        raise ValueError("Invalid passive options")
    limit = number("limit", 3, 1, 20)
    evaluate = number("evaluate", 1, 0, 5)
    tree = snapshot["tree"]
    nodes, edges, starts = _load(tree["version"])
    cls = snapshot["character_class"]
    root = starts[cls]
    mode = opt.get("weapon_set", "shared")
    if mode == "active":
        mode = snapshot["weapon_set"]
    if type(mode) not in (int, str) or str(mode) not in ("shared", "0", "1", "2", "3"):
        raise ValueError("Invalid weapon set")
    mode = 0 if mode == "shared" else int(mode)
    if not set(tree.get("weapon_sets", {})) <= {"1", "2", "3"}:
        raise ValueError("Invalid weapon sets")
    sets = {int(k): set(_ids(v)) for k, v in tree.get("weapon_sets", {}).items()}
    special = set().union(*sets.values())
    if len(special) != sum(map(len, sets.values())):
        raise ValueError("Overlapping weapon sets")
    shared = set(_ids(tree.get("shared", tree.get("nodes", [])))) - special
    current = sets.get(mode, set())
    owned = shared | current
    budget = number("max_points", 200)
    cap = number("weapon_limit", 200)
    if mode:
        budget = min(budget, max(0, cap - len(current)))
    parent = _search(nodes, edges, root, owned, special - current, mode)
    warnings = ["Статический поиск по формулировкам. Проверьте условия и штрафы узлов."
                if ru else "Text matches only. Check conditions and penalties."]
    if owned - parent.keys():
        warnings.append("Часть узлов вне доступного графа." if ru else "Some allocations outside supported graph.")

    def describe(key):
        flags = nodes[key]
        variants = flags["options"] if flags.get("isSwitchable") else {}
        variant = variants.get(cls) or variants.get(snapshot.get("ascendancy")) or {}
        return dict(id=key, name=variant.get("name", flags["name"]),
                    stats=list(variant.get("stats", flags["stats"])),
                    notable="isNotable" in flags, keystone="isKeystone" in flags,
                    choose_attribute="isAttribute" in flags)

    routes, missing = [], []
    groups = ["target"] if targets else (["search"] if query and goal == "all" else
                                        list(GOALS) if goal == "all" else [goal])
    for group in groups:
        candidates = []
        for key in targets or parent:
            if key not in parent or parent[key] is None:
                if targets:
                    missing.append(dict(id=key, reason="allocated" if key in owned or key == root else "unavailable"))
                continue
            node = describe(key)
            if not targets:
                text = " ".join([node["name"], *node["stats"]]).casefold()
                if notable and not node["notable"]:
                    continue
                matches = query == key if query.isdecimal() else query in text
                if not matches:
                    continue
                if group in GOALS and not re.search(GOALS[group][1], text):
                    continue
                if group == "damage" and "damage taken" in text and not query:
                    continue
            path = []
            cursor = key
            while parent[cursor] is not None:
                path.append(cursor)
                cursor = parent[cursor]
            if len(path) > budget and not targets:
                continue
            candidates.append((len(path), not node["notable"], int(key), cursor, path[::-1]))
        for cost, _, _, start, path in sorted(candidates)[:len(targets) or limit]:
            routes.append(dict(goal=group, label=GOALS.get(group, ("цель",))[0] if ru else group,
                               start=start, target=path[-1], cost=cost, within_limit=cost <= budget,
                               add=path, path=[describe(k) for k in path]))
    if raw and evaluate and routes:
        if mode:
            warnings.append("experiment не задаёт набор оружия." if ru else "experiment cannot assign a weapon set.")
        else:
            _evaluate(raw, routes, evaluate, warnings, ru)
    return dict(version=tree["version"], weapon_set=mode or "shared", used_in_set=len(current),
                budget=budget, routes=routes, missing=missing, warnings=warnings)


def _evaluate(raw, routes, limit, warnings, ru):
    effects = {}
    for route in routes:
        key = route["target"]
        if not route["within_limit"]:
            continue
        if key not in effects:
            if len(effects) >= limit:
                continue
            try:
                from .experiments import experiment
                result = experiment(raw, dict(kind="passive", add=list(map(int, route["add"])), remove=[]))
                effects[key] = {k: result[k] for k in ("verified", "delta", "warnings")}
            except (ImportError, ValueError, RuntimeError, OSError, KeyError):
                warnings.append("Расчёт experiment недоступен." if ru else "experiment calculation unavailable.")
                return
        route["effect"] = effects[key]
