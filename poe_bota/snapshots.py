"""Import and inspect local character snapshots."""
import hashlib
import json
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .importer import LIMIT, parse, require

HOME = Path(__file__).resolve().parents[1] / "private"


def folder(base, name):
    path = base / name
    path.mkdir(parents=True, exist_ok=True)
    require(path.resolve() == base.resolve() / name)
    return path


def save(base, filename, hero):
    require(re.fullmatch(r"[\w -]{1,60}", hero) and hero.strip() == hero)
    inbox = folder(base, "import")
    require(re.fullmatch(r"[\w .()-]+\.(xml|txt)", filename, re.I))
    require(filename.lower() not in ("settings.xml", "client.txt"))
    path = inbox / filename
    require(path.resolve() == path and not path.is_symlink() and path.is_file())
    info = path.stat()
    require(info.st_nlink == 1 and info.st_size <= LIMIT)
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    require(len(raw) == info.st_size and path.stat().st_mtime_ns == info.st_mtime_ns)
    data = parse(raw)
    now = datetime.now(timezone.utc)
    snapshot = dict(schema=1, hero=hero, filename=filename, imported_at=now.isoformat(),
                    source_modified_at=datetime.fromtimestamp(info.st_mtime, timezone.utc).isoformat(),
                    sha256=hashlib.sha256(raw).hexdigest(), **data)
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
