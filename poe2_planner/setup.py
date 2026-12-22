"""Install just the offline calculation files from a PoB 2 source archive."""
import argparse
from pathlib import Path
import shutil
import tempfile

from . import engine


def install(source):
    dest = engine.SOURCE
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
            stage = Path(temp) / dest.name
            stage.mkdir()
            for name in ("manifest.xml", "LICENSE.md", "src/Launch.lua", "src/GameVersions.lua",
                         "src/HeadlessWrapper.lua", "src/_SimpleGraphic.def.lua",
                         "runtime/lua51.dll", "runtime/lua-utf8.dll", "runtime/z.dll",
                         "runtime/zlib1.dll", "runtime/re2.dll", "runtime/abseil_dll.dll"):
                (stage / name).parent.mkdir(exist_ok=True)
                shutil.copyfile(source / name, stage / name)
            for name in ("src/Classes", "src/Data", "src/Modules", "src/TreeData", "runtime/lua"):
                shutil.copytree(source / name, stage / name,
                                ignore=shutil.ignore_patterns("*.png", "*.jpg", "*.zst"))
            # Use the same version and checksum checks as the worker before publishing.
            engine.SOURCE = stage
            try:
                engine._copy(False)
            finally:
                engine.SOURCE = dest
                engine._copy.cache_clear()
            stage.rename(dest)
    else:
        engine._copy(False)
    for subdir in ("import", "snapshots"):
        (engine.ROOT / "private" / subdir).mkdir(parents=True, exist_ok=True)
    print(f"PoB {engine.VERSION} OK — {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Unpacked PoB sources with src/ and runtime/")
    install(parser.parse_args().source)
