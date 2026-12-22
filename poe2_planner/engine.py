"""Offline PoB 2 worker. No installed game or profile is used."""
import ctypes as c
import functools
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET

VERSION = "0.27.0"
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research" / ("PoB2-" + VERSION)
CHECKED = "ebb4523335edcdb1488f40b56bd69d8dc8e287d40a55de13e5c5599382f93def"
REQUIRED = {"Life", "EnergyShield", "FireResist", "ColdResist", "LightningResist", "CombinedDPS"}


def _digest(directory):
    digest = hashlib.sha256()
    for path in sorted(directory.rglob("*")):
        if path.is_file():
            digest.update(path.relative_to(directory).as_posix().encode() + b"\0")
            with path.open("rb") as stream:
                digest.update(hashlib.file_digest(stream, "sha256").digest())
    return digest.hexdigest()


@functools.lru_cache(maxsize=2)
def _copy(portable):
    base = ROOT / "tools" / SOURCE.name if portable else SOURCE
    if ET.parse(base / "manifest.xml").find("Version").get("number") != VERSION:
        raise RuntimeError("PoB version mismatch")
    temp = tempfile.TemporaryDirectory()
    dst = Path(temp.name)
    runtime = base if portable else base / "runtime"
    src = base if portable else base / "src"
    for folder in ("Classes", "Data", "Modules", "TreeData"):
        shutil.copytree(src / folder, dst / folder,
                        ignore=shutil.ignore_patterns("*.png", "*.jpg", "*.zst"))
    for name in ("Launch.lua", "GameVersions.lua"):
        shutil.copyfile(src / name, dst / name)
    for name in ("HeadlessWrapper.lua", "_SimpleGraphic.def.lua"):
        shutil.copyfile(SOURCE / "src" / name, dst / name)
    shutil.copytree(runtime / "lua", dst / "lua")
    for name in ("lua51.dll", "lua-utf8.dll", "z.dll", "zlib1.dll", "re2.dll", "abseil_dll.dll"):
        shutil.copyfile(runtime / name, dst / name)
    # The source manifest selects devMode in Launch.lua, disabling update checks.
    shutil.copyfile(SOURCE / "manifest.xml", dst / "manifest.xml")
    if not portable and _digest(dst) != CHECKED:
        temp.cleanup()
        raise RuntimeError("PoB 0.27.0 изменён. Требуется повторная сверка.")
    return temp


_SCRIPT = b"""
arg = {}
package.path = './lua/?.lua;./lua/?/init.lua;./?.lua'
package.cpath = './?.dll'
os.execute,io.popen,os.getenv = nil,nil,function() end
os.remove,os.rename = nil,nil
local open = io.open
function io.open(path, mode)
    if path:find('..',1,true) or path:find(':') or path:sub(1,1)=='/' or path:find(string.char(92),1,true)
        or (mode and mode~='r' and mode~='rb') then return nil end
    return open(path,mode)
end
dofile('HeadlessWrapper.lua')
assert(build and __mainObject__.devMode)
loadBuildFromXML(input, 'offline')
assert(not __mainObject__.promptMsg and build.targetVersion and build.calcsTab)
for _, node in ipairs(require('xml').ParseXML(input)[1]) do
    if type(node)=='table' and node.elem=='Build' then
        assert(build.spec.curClassName == node.attrib.className)
    end
end
local stats = {}
for k,v in pairs(build.calcsTab.mainOutput) do
    if type(k)=='string' and type(v)=='number' and math.abs(v)<math.huge then
        stats[k]=v
    end
end
return require('dkjson').encode(stats)
"""


def _worker():
    dll = c.CDLL(str(Path.cwd() / "lua51.dll"))
    ptr, string, integer = c.c_void_p, c.c_char_p, c.c_int

    def bind(name, result, *args):
        f = getattr(dll, name)
        f.argtypes, f.restype = args, result
        return f

    state = bind("luaL_newstate", ptr)()
    bind("luaL_openlibs", None, ptr)(state)
    bind("lua_pushstring", None, ptr, string)(state, sys.stdin.buffer.read())
    bind("lua_setfield", None, ptr, integer, string)(state, -10002, b"input")
    error = bind("luaL_loadstring", integer, ptr, string)(state, _SCRIPT) or bind(
        "lua_pcall", integer, ptr, integer, integer, integer)(state, 0, 1, 0)
    value = bind("lua_tolstring", string, ptr, integer, ptr)(state, -1, None)
    if error:
        sys.exit(1)
    sys.stdout.buffer.write(b"\nRESULT " + value + b"\n")


def _run(xml, portable=False):
    directory = Path(_copy(portable).name)
    if not portable and _digest(directory) != CHECKED:
        raise RuntimeError("Изменены файлы рабочей копии PoB.")
    result = subprocess.run([sys.executable, "-I", __file__], input=xml,
                            cwd=directory, capture_output=True, timeout=40)
    payload = result.stdout.rpartition(b"\nRESULT ")[2]
    if result.returncode or not payload:
        raise ValueError("PoB calculation failed")
    stats = json.loads(payload.partition(b"\n")[0])
    if not REQUIRED.issubset(stats) or not all(math.isfinite(v) for v in stats.values()):
        raise ValueError("Incomplete PoB calculation")
    return stats


def _gui_checked():
    from ._gui_reference import REFERENCE

    source = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    return (VERSION, CHECKED, hashlib.sha256(source).hexdigest(),
            hashlib.sha256(_SCRIPT).hexdigest()) == REFERENCE


def calculate(raw: bytes) -> dict:
    """Recalculate the exported active setup using the reference-checked engine."""
    from .importer import decode

    try:
        if not isinstance(raw, bytes):
            raise ValueError
        root = decode(raw)
        build = root.find("Build")
        if not (1 <= int(build.get("level", "0")) <= 100 and build.get("className")
                and build.get("targetVersion") == "0_1"):
            raise ValueError
        specs = root.findall("Tree/Spec")
        if not 1 <= int(root.find("Tree").get("activeSpec", "1")) <= len(specs):
            raise ValueError
        for spec in specs:
            if spec.get("treeVersion") not in {"0_1", "0_2", "0_3", "0_4", "0_5", "1_0"}:
                raise ValueError
        stats = _run(ET.tostring(root, encoding="utf-8"))
    except (ValueError, RecursionError, OverflowError):
        raise ValueError("Не удалось рассчитать экспорт PoB 2.") from None
    except subprocess.TimeoutExpired:
        raise RuntimeError("Превышено время расчёта PoB 2.") from None
    verified = _gui_checked()
    warning = ("Сборка сверена с GUI PoB на Spark 8. Это не проверка конкретного билда "
               "или игры. Старые деревья, автолевел, миньоны и сложные настройки не проверены."
               if verified else "Эта сборка не сверена с GUI PoB. Не ранжируйте варианты.")
    return dict(stats=stats, version=VERSION, verified=verified, warnings=[warning])


if __name__ == "__main__":
    _worker()
