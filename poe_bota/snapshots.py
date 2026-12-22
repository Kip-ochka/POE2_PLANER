"""Import and inspect local character snapshots."""
import hashlib
import json
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .importer import LIMIT, decode, parse, require

HOME = Path(__file__).resolve().parents[1] / "private"


def folder(base, name):
    path = base / name
    path.mkdir(parents=True, exist_ok=True)
    require(path.resolve() == base.resolve() / name)
    return path


def read_export(path):
    require(path.resolve() == path and not path.is_symlink() and path.is_file())
    info = path.stat()
    require(info.st_nlink == 1 and info.st_size <= LIMIT)
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    require(len(raw) == info.st_size and path.stat().st_mtime_ns == info.st_mtime_ns)
    return raw, info.st_mtime


def save(base, filename, hero):
    require(re.fullmatch(r"[\w -]{1,60}", hero) and hero.strip() == hero)
    inbox = folder(base, "import")
    require(re.fullmatch(r"[\w .()-]+\.(xml|txt)", filename, re.I))
    require(filename.lower() not in ("settings.xml", "client.txt"))
    raw, modified = read_export(inbox / filename)
    return store_snapshot(base, filename, hero, raw, modified)


def sync(base, hero):
    """Snapshot the dedicated GUI save. Only PoB itself contacts GGG."""
    require(re.fullmatch(r"[\w -]{1,60}", hero) and hero.strip() == hero)
    config = json.loads((base / "pob-sync.json").read_text(encoding="utf-8-sig"))[hero]
    builds = Path(config["builds"])
    require(builds.is_absolute() and builds.name == "Builds")
    raw, modified = read_export(builds / f"{hero} - Sync.xml")
    root = decode(raw)
    source = root.find("Import")
    # Match the character selection marker written by PoB ImportTab.lua.
    require(source is not None and source.get("lastRealm") == "PoE2")
    require(source.get("lastCharacterHash") == hashlib.sha1(hero.encode()).hexdigest())
    require(source.get("lastLeague") == config["league"] and config["league"])
    require(root.find("Build").get("className") == config["class"])
    require(root.find("Items/Item") is not None and root.find("Skills//Gem") is not None)
    require(not re.search(rb"POESESSID|lastRefreshToken|lastToken|Bearer\s+|access_token|refresh_token", raw, re.I))
    digest = hashlib.sha256(raw).hexdigest()
    filename = f"{hero} - {digest}.xml"
    copy = folder(base, "import") / filename
    latest, data = next(history(base, hero), (None, None))
    if data and data.get("source") == "pob_save":
        require(modified_time(modified) >= data["source_modified_at"])
    if copy.exists():
        require(read_export(copy)[0] == raw)
    else:
        # Validate before archiving the original bytes for repeatable experiments.
        parse(raw)
        with copy.open("xb") as out:
            out.write(raw)
    if (data and data.get("source") == "pob_save" and data["sha256"] == digest
            and data["source_modified_at"] == modified_time(modified)):
        return latest, data
    return store_snapshot(base, filename, hero, raw, modified, source="pob_save", league=config["league"])


def modified_time(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat(timespec="microseconds")


def store_snapshot(base, filename, hero, raw, modified, **metadata):
    data = parse(raw)
    now = datetime.now(timezone.utc)
    snapshot = dict(schema=1, hero=hero, filename=filename, imported_at=now.isoformat(),
                    source_modified_at=modified_time(modified),
                    sha256=hashlib.sha256(raw).hexdigest(), **metadata, **data)
    output = json.dumps(snapshot, ensure_ascii=False, indent=2, allow_nan=False)
    require(not re.search(r"POESESSID|lastRefreshToken|lastToken|Bearer\s+|access_token|refresh_token",
                          output, re.I))
    archive = folder(base, "snapshots")
    dest = archive / (now.strftime("%Y%m%dT%H%M%S%fZ") + ".json")
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=archive, delete=False) as tmp:
        tmp.write(output)
    Path(tmp.name).rename(dest)
    return dest, snapshot


def history(base, hero=None):
    for path in sorted(folder(base, "snapshots").glob("*.json"), reverse=True):
        if not re.fullmatch(r"\d{8}T\d{12}Z\.json", path.name) or path.is_symlink():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if hero is None or data["hero"] == hero:
            yield path, data
