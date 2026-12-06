"""TactPad · oyun algılama ve canlı telemetri (Windows).

- Oyun algılama: çalışan süreçlere bakar (ETS2, ATS, Assetto Corsa, EA FC ...).
- ETS2 / ATS: "scs-telemetry" eklentisinin (RenCloud/scs-sdk-plugin) paylaşılan belleği  Local\\SCSTelemetry
  Bellek düzeni: scs-telemetry/inc/scs-telemetry-common.hpp (bölge ofsetleri dosyadaki yorumlarla doğrulandı).
  Eklenti kurulu değilse oyun klasörüne (bin/win_x64/plugins) otomatik kopyalanır.
- Assetto Corsa: oyunun kendi paylaşılan belleği  Local\\acpmf_physics / Local\\acpmf_static
"""
import asyncio
import ctypes
import logging
import os
import re
import shutil
import struct
import subprocess
import time
from pathlib import Path

log = logging.getLogger("pcremote")

GAMES = {
    "eurotrucks2.exe": ("ets2", "Euro Truck Simulator 2", "wheel"),
    "amtrucks.exe": ("ats", "American Truck Simulator", "wheel"),
    "acs.exe": ("ac", "Assetto Corsa", "wheel"),
    "acc.exe": ("acc", "Assetto Corsa Competizione", "wheel"),
    "beamng.drive.x64.exe": ("beamng", "BeamNG.drive", "wheel"),
    "fc26.exe": ("fc", "EA SPORTS FC 26", "pad"),
    "fc25.exe": ("fc", "EA SPORTS FC 25", "pad"),
    "fc24.exe": ("fc", "EA SPORTS FC 24", "pad"),
    "forzahorizon5.exe": ("fh5", "Forza Horizon 5", "wheel"),
    "rocketleague.exe": ("rl", "Rocket League", "pad"),
}

FILE_MAP_READ = 0x0004


class SharedMem:
    """Var olan bir Windows paylaşılan belleğini SALT OKUNUR açar (oluşturmaz)."""

    def __init__(self, name: str, size: int):
        self.name, self.size, self.addr, self.h = name, size, None, None

    def open(self) -> bool:
        if os.name != "nt":
            return False
        if self.addr:
            return True
        k32 = ctypes.windll.kernel32
        k32.OpenFileMappingW.restype = ctypes.c_void_p
        k32.MapViewOfFile.restype = ctypes.c_void_p
        k32.MapViewOfFile.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_size_t]
        h = k32.OpenFileMappingW(FILE_MAP_READ, False, self.name)
        if not h:
            return False
        a = k32.MapViewOfFile(h, FILE_MAP_READ, 0, 0, self.size)
        if not a:
            k32.CloseHandle(ctypes.c_void_p(h))
            return False
        self.h, self.addr = h, a
        return True

    def read(self) -> bytes | None:
        if not self.addr:
            return None
        return ctypes.string_at(self.addr, self.size)

    def close(self):
        if os.name == "nt" and self.addr:
            k32 = ctypes.windll.kernel32
            k32.UnmapViewOfFile.argtypes = [ctypes.c_void_p]
            k32.UnmapViewOfFile(ctypes.c_void_p(self.addr))
            k32.CloseHandle(ctypes.c_void_p(self.h))
        self.addr = self.h = None


# ---------------------------------------------------------------- ETS2 / ATS (scs-telemetry, revision 10+)
def parse_scs(b: bytes) -> dict | None:
    if not b or len(b) < 1640 or not b[0]:          # sdkActive
        return None
    u = lambda o: struct.unpack_from("<I", b, o)[0]
    i = lambda o: struct.unpack_from("<i", b, o)[0]
    f = lambda o: struct.unpack_from("<f", b, o)[0]
    bo = lambda o: bool(b[o])
    gear = i(508)                                     # gearDashboard: >0 ileri, 0 boş, <0 geri
    fuel, cap = f(1000), f(704)
    return {
        "paused": bool(b[4]), "game": u(52),
        "speed": round(abs(f(948)) * 3.6, 1),         # m/s → km/h
        "rpm": round(f(952)), "rmax": round(f(740)) or 2500,
        "gear": gear, "gears": u(68), "rgears": u(72),
        "cc": bo(1589), "ccs": round(f(988) * 3.6),
        "fuel": round(100 * fuel / cap) if cap > 1 else None,
        "limit": round(f(1068) * 3.6),
        "pb": bo(1566), "eng": bo(1576), "el": bo(1575), "wip": bo(1577),
        "bl": bo(1578), "br": bo(1579), "blOn": bo(1580), "brOn": bo(1581),
        "park": bo(1582), "lo": bo(1583), "hi": bo(1584), "beacon": bo(1585), "hz": bo(1588),
        "mb": bo(1567),
        "warn": {"air": bo(1568), "fuel": bo(1570), "oil": bo(1572), "water": bo(1573), "bat": bo(1574)},
    }


# ---------------------------------------------------------------- Assetto Corsa
def parse_ac(phys: bytes, stat: bytes | None) -> dict | None:
    if not phys or len(phys) < 32:
        return None
    pid, gas, brake, fuel, gear, rpm, steer, speed = struct.unpack_from("<ifffiiff", phys, 0)
    if pid == 0:
        return None
    rmax = 0
    if stat and len(stat) >= 416:
        rmax = struct.unpack_from("<i", stat, 412)[0]   # SPageFileStatic.maxRpm
    return {"speed": round(speed, 1), "rpm": rpm, "rmax": rmax if 1000 < rmax < 25000 else 8000,
            "gear": gear - 1,                              # AC: 0=R 1=N 2=1. vites → -1/0/1..
            "fuel": None, "pb": False}


# ---------------------------------------------------------------- ETS2/ATS eklentisini kur
def steam_libraries() -> list[Path]:
    libs = []
    if os.name != "nt":
        return libs
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
            sp = Path(winreg.QueryValueEx(k, "SteamPath")[0])
        libs.append(sp)
        vdf = sp / "steamapps" / "libraryfolders.vdf"
        if vdf.exists():
            for m in re.finditer(r'"path"\s+"([^"]+)"', vdf.read_text("utf-8", "ignore")):
                libs.append(Path(m.group(1).replace("\\\\", "\\")))
    except Exception:
        pass
    for d in ("C:/Program Files (x86)/Steam", "C:/Program Files/Steam", "D:/Steam", "D:/SteamLibrary", "E:/SteamLibrary"):
        if Path(d).exists():
            libs.append(Path(d))
    out, seen = [], set()
    for p in libs:
        if str(p).lower() not in seen:
            seen.add(str(p).lower()); out.append(p)
    return out


def install_scs_plugin(dll: Path, exe_path: str | None = None) -> list[str]:
    """scs-telemetry.dll'i bulunan ETS2/ATS kurulumlarının plugins klasörüne kopyalar. Kurulanları döndürür."""
    done = []
    if not dll.exists():
        return done
    targets = []
    if exe_path:                                     # çalışan oyunun kendi klasörü (Steam dışı kurulumlar dahil)
        targets.append(Path(exe_path).parent / "plugins")
    for lib in steam_libraries():
        for g in ("Euro Truck Simulator 2", "American Truck Simulator"):
            d = lib / "steamapps" / "common" / g / "bin" / "win_x64"
            if d.exists():
                targets.append(d / "plugins")
    for t in targets:
        try:
            dst = t / "scs-telemetry.dll"
            if dst.exists() and dst.stat().st_size == dll.stat().st_size:
                continue
            t.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dll, dst)
            done.append(str(dst))
            log.info("ETS2/ATS telemetri eklentisi kuruldu: %s", dst)
        except Exception as e:
            log.warning("Telemetri eklentisi kopyalanamadı (%s): %s", t, e)
    return done


# ---------------------------------------------------------------- süreç listesi
def running_games() -> list[tuple[str, str, str, str]]:
    """[(oyun_id, ad, mod, exe_yolu)] — çalışan bilinen oyunlar."""
    if os.name != "nt":
        return []
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command",
                              "Get-Process | Where-Object {$_.Path} | Select-Object -Property ProcessName,Path | ConvertTo-Csv -NoTypeInformation"],
                             capture_output=True, text=True, timeout=8, creationflags=0x08000000).stdout
    except Exception:
        return []
    found = []
    for line in out.splitlines()[1:]:
        m = re.match(r'"([^"]*)","([^"]*)"', line)
        if not m:
            continue
        exe = (m.group(1) + ".exe").lower()
        if exe in GAMES:
            gid, name, mode = GAMES[exe]
            found.append((gid, name, mode, m.group(2)))
    return found


class Telemetry:
    """Oyunu algılar, telemetriyi okur ve bağlı telefonlara gönderir."""

    def __init__(self, hub, plugin_dll: Path):
        self.hub, self.dll = hub, plugin_dll
        self.game = None                 # {"id","name","mode"}
        self.state = None                # son telemetri
        self.ok = False                  # telemetri akıyor mu
        self.scs = SharedMem("Local\\SCSTelemetry", 32 * 1024)
        self.acp = SharedMem("Local\\acpmf_physics", 1024)
        self.acs = SharedMem("Local\\acpmf_static", 1024)
        self.plugin_note = ""
        self._last_sent = None
        self._plugin_tried = set()

    def info(self) -> dict:
        return {"game": self.game, "ok": self.ok, "note": self.plugin_note}

    def broadcast(self, obj):
        for s in list(self.hub.sessions.values()):
            s.send_json(obj)

    def hello(self, session):
        """Yeni bağlanan telefona mevcut oyunu bildir."""
        if self.game is not None:
            session.send_json({"t": "game", **self.game, "tel": self.ok})

    async def fake(self):
        """Test: PCR_FAKE_TEL=1 iken (Windows dışında) ETS2 telemetrisi taklit edilir."""
        import math
        self.game, self.ok = {"id": "ets2", "name": "Euro Truck Simulator 2", "mode": "wheel"}, True
        self.broadcast({"t": "game", **self.game, "tel": True})
        t0 = time.monotonic()
        while True:
            t = time.monotonic() - t0
            st = {"speed": round(45 + 40 * math.sin(t / 6), 1), "rpm": round(1200 + 600 * math.sin(t / 2)), "rmax": 2500, "gear": 6, "gears": 12,
                  "pb": False, "eng": True, "bl": True, "br": False, "blOn": (t % 0.8) < 0.4, "brOn": False, "hz": False,
                  "lo": True, "hi": False, "park": False, "cc": True, "ccs": 80, "limit": 90, "fuel": 62, "wip": False}
            self.state = st
            self.broadcast({"t": "tel", **st})
            await asyncio.sleep(0.066)

    async def run(self):
        if os.name != "nt":
            if os.environ.get("PCR_FAKE_TEL"):
                await self.fake()
            return
        install_scs_plugin(self.dll)               # Steam kütüphanelerindeki ETS2/ATS'ye baştan kur
        last_scan = 0.0
        while True:
            now = time.monotonic()
            if now - last_scan > 3:
                last_scan = now
                games = await asyncio.get_running_loop().run_in_executor(None, running_games)
                g = games[0] if games else None
                gid = g[0] if g else None
                if gid != (self.game or {}).get("id"):
                    if g:
                        self.game = {"id": g[0], "name": g[1], "mode": g[2]}
                        log.info("Oyun algılandı: %s", g[1])
                        if g[0] in ("ets2", "ats") and g[3] not in self._plugin_tried:
                            self._plugin_tried.add(g[3])
                            if install_scs_plugin(self.dll, g[3]):
                                self.plugin_note = "Telemetri eklentisi kuruldu: oyunu yeniden başlatın"
                    else:
                        log.info("Oyun kapandı")
                        self.game, self.state, self.ok = None, None, False
                        for m in (self.scs, self.acp, self.acs):
                            m.close()
                    self.broadcast({"t": "game", **(self.game or {"id": None}), "tel": self.ok})
            st = None
            gid = (self.game or {}).get("id")
            if gid in ("ets2", "ats") and self.scs.open():
                st = parse_scs(self.scs.read())
            elif gid in ("ac",) and self.acp.open():
                self.acs.open()
                st = parse_ac(self.acp.read(), self.acs.read())
            ok = st is not None
            if ok != self.ok:
                self.ok = ok
                if ok:
                    self.plugin_note = ""
                self.broadcast({"t": "game", **(self.game or {"id": None}), "tel": ok})
            if st and st != self._last_sent:
                self._last_sent = st
                self.state = st
                self.broadcast({"t": "tel", **st})
            await asyncio.sleep(0.066 if self.game else 1.0)   # ~15 Hz
