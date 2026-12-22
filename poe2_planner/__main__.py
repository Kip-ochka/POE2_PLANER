"""Import and inspect local character snapshots."""
import argparse
import json
import sys

from .snapshots import HOME, history, save
from .importer import require
from .server import dispatch


def summary(data):
    tree = data["tree"]
    print(f"{data['hero']} / {data['character_class']} / {data['ascendancy'] or '—'} / ур. {data['level']}")
    print("Импорт", data["imported_at"], "· Файл изменён", data["source_modified_at"])
    if data["auto_level"]:
        print("В PoB включён автоматический уровень. Он может отличаться от игрового.")
    print("Сохранённые в PoB показатели", " ".join(
        f"{k}={v:g}" for k, v in data["exported_stats"].items()
        if k in ("Life", "EnergyShield", "Mana", "Spirit", "FireResist", "ColdResist",
                 "LightningResist", "ChaosResist", "CombinedDPS") and v is not None) or "—")
    print(f"Дерево {tree['version']} · узлов {len(tree['nodes'])} · набор оружия {data['weapon_set']}")
    for slot, item in data["equipment"].items():
        marker = " (резерв)" if item["weapon_set"] not in (None, data["weapon_set"]) else ""
        print(f"  {slot} — {item['name']}{marker}")
    for group in data["skills"]:
        mark = "*" if group["index"] == data["main_group"] else " "
        names = [(g.get("nameSpec") or g.get("skillId") or "?") +
                 (" [выкл.]" if g.get("enabled") == "false" else "") for g in group["gems"]]
        print(mark, " + ".join(names), "[группа выкл.]" if group.get("enabled") == "false" else "")


def main():
    parser = argparse.ArgumentParser(description="Снимки персонажей PoB 2")
    sub = parser.add_subparsers(dest="action", required=True)
    add = sub.add_parser("import", help="Импорт из private/import")
    add.add_argument("filename")
    add.add_argument("--hero", required=True, help="Локальное имя героя")
    sync = sub.add_parser("sync", help="Загрузить выделенное сохранение после обновления в PoB")
    sync.add_argument("--hero", required=True)
    for action in ("show", "history"):
        p = sub.add_parser(action)
        p.add_argument("--hero")
        if action == "show":
            p.add_argument("--json", action="store_true")
    for action in ("calculate", "experiment", "passives"):
        p = sub.add_parser(action, help="Пересчёт последнего снимка выбранного героя")
        p.add_argument("--hero", required=True)
        if action != "passives":
            p.add_argument("--stats", nargs="+", help="Имена показателей PoB")
        if action == "experiment":
            p.add_argument("--change", required=True, help="Изменение в JSON")
        if action == "passives":
            p.add_argument("--options", default="{}", help="Параметры маршрута в JSON")
    args = parser.parse_args()
    base = HOME
    try:
        require(base.resolve() == base)
        if args.action == "sync":
            print(json.dumps(dispatch("sync", dict(hero=args.hero)), ensure_ascii=False))
            return 0
        if args.action == "import":
            dest, data = save(base, args.filename, args.hero)
            print("Сохранено", dest.name)
        else:
            entries = history(base, args.hero)
            if args.action == "history":
                for path, data in entries:
                    print(path.name, data["hero"], data["character_class"], data["level"])
                return 0
            dest, data = next(entries, (None, None))
            if data is None:
                print("Нет снимков для выбранного героя.", file=sys.stderr)
                return 1
            if args.action != "show":
                params = dict(snapshot_id=dest.name, filename=data["filename"])
                if getattr(args, "stats", None):
                    params["stats"] = args.stats
                if args.action == "experiment":
                    params["change"] = json.loads(args.change)
                if args.action == "passives":
                    params["options"] = json.loads(args.options)
                result = dispatch(args.action, params)
                print(json.dumps(dict(hero=args.hero, snapshot_id=dest.name, **result),
                                 ensure_ascii=False, allow_nan=False))
                return 0
            if args.json:
                print(json.dumps(data, ensure_ascii=False, indent=2))
                return 0
        summary(data)
        return 0
    except (FileNotFoundError, RuntimeError) as error:
        print(f"Проверьте установку PoB и исходный экспорт. {error}", file=sys.stderr)
        return 2
    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        print("Проверьте параметры и соответствие исходного экспорта снимку PoB 2 (до 5 МиБ).",
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
