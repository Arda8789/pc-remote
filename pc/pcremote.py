#!/usr/bin/env python3
"""TactPad · PC Remote — bilgisayar tarafı.

Telefondan gelen kol verisini alır ve Windows'a gerçek bir oyun kolu (Xbox 360 veya
DualShock 4) olarak tanıtır (ViGEmBus sürücüsü + vgamepad).

Bağlantı yolları:
  1) WebRTC DataChannel  — Vercel'deki sayfa. Eşleşme internet üzerinden, veri doğrudan
     telefon <-> bilgisayar (aynı Wi-Fi'da yerel ağdan) akar. Sırasız + yeniden göndermesiz.
  2) Wi-Fi doğrudan WebSocket — telefon http://<pc-ip>:8777 adresini açarsa.

Yönetim paneli: http://127.0.0.1:8777/panel
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import secrets
import socket
import re
import struct
import mimetypes
mimetypes.add_type("image/webp", ".webp")
import subprocess
import sys
import time
import webbrowser
from collections import deque
from pathlib import Path

from aiohttp import ClientSession, ClientTimeout, WSMsgType, web

try:
    from aiortc import RTCConfiguration, RTCIceServer, RTCPeerConnection, RTCSessionDescription
    RTC_ERR = None
except Exception as e:  # pragma: no cover
    RTC_ERR = f"{type(e).__name__}: {e}"

VERSION = "8.2.7"
ROOT = Path(__file__).resolve().parent
WEB = ROOT.parent / "web"
CFG_PATH = ROOT / "config.json"
PORT = int(os.environ.get("PCR_PORT", "8777"))
WIN_HOOK = None          # başlatıcının yerel penceresi (varsa) öne getirilir
ALPH = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
MAX_PLAYERS = 4
FAILSAFE_S = 0.35          # bu sürede paket gelmezse kol nötre çekilir (takılı tuş olmaz)
KEEP_PAD_S = 90            # bağlantı koparsa sanal kol bu kadar süre tutulur (oyun "kol çıkarıldı" demesin)

log = logging.getLogger("pcremote")


class RingLog(logging.Handler):
    """Son olayları yönetim panelinde göstermek için bellekte tutar."""

    def __init__(self, size: int = 300):
        super().__init__(logging.INFO)
        self.items: list[dict] = []
        self.rev = 0
        self.size = size

    def emit(self, record: logging.LogRecord) -> None:
        try:
            self.items.append({"t": time.strftime("%H:%M:%S", time.localtime(record.created)),
                               "lvl": record.levelname, "msg": record.getMessage()})
            del self.items[:-self.size]
            self.rev += 1
        except Exception:
            pass


RING = RingLog()

# --------------------------------------------------------------------------- ayarlar

def new_code() -> str:
    return "".join(secrets.choice(ALPH) for _ in range(6))


DEFAULTS = {
    "code": None,
    "pad_type": "x360",                       # x360 | ds4
    "web_url": "https://pc-remote-two.vercel.app",
    "sig_url": "wss://0.peerjs.com/peerjs",
    "sig_key": "peerjs",
    "open_panel": True,
}


def load_cfg() -> dict:
    cfg = dict(DEFAULTS)
    if CFG_PATH.exists():
        try:
            cfg.update(json.loads(CFG_PATH.read_text("utf-8")))
        except Exception:
            log.warning("config.json okunamadı, varsayılanlar kullanılıyor")
    if cfg.get("web_url") in ("https://pc-remote.vercel.app", "", None):
        cfg["web_url"] = DEFAULTS["web_url"]
    if not cfg.get("code"):
        cfg["code"] = new_code()
    if os.environ.get("PCR_SIG"):
        cfg["sig_url"] = os.environ["PCR_SIG"]
    save_cfg(cfg)
    return cfg


def save_cfg(cfg: dict) -> None:
    try:
        CFG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), "utf-8")
    except Exception as e:
        log.warning("config.json yazılamadı: %s", e)


def lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()

# --------------------------------------------------------------------------- sanal kol

try:
    import vgamepad as vg  # type: ignore
    VG_ERR = None
except Exception as e:  # Windows dışında ya da sürücü yoksa
    vg = None
    VG_ERR = f"{type(e).__name__}: {e}"

# Telefon -> bit sırası (web/app.js ile aynı)
A, B, X, Y, LB, RB, BACK, START, LS, RS, HOME, UP, DOWN, LEFT, RIGHT, TOUCH = (1 << i for i in range(16))

X360_MAP = [(A, 0x1000), (B, 0x2000), (X, 0x4000), (Y, 0x8000), (LB, 0x0100), (RB, 0x0200),
            (BACK, 0x0020), (START, 0x0010), (LS, 0x0040), (RS, 0x0080), (HOME, 0x0400),
            (UP, 0x0001), (DOWN, 0x0002), (LEFT, 0x0004), (RIGHT, 0x0008), (TOUCH, 0x0020)]
DS4_MAP = [(X, 1 << 4), (A, 1 << 5), (B, 1 << 6), (Y, 1 << 7), (LB, 1 << 8), (RB, 1 << 9),
           (BACK, 1 << 12), (START, 1 << 13), (LS, 1 << 14), (RS, 1 << 15)]
# HAT: kuzey=0 ... kuzeybatı=7, yok=8
DS4_HAT = {UP: 0, UP | RIGHT: 1, RIGHT: 2, DOWN | RIGHT: 3, DOWN: 4, DOWN | LEFT: 5, LEFT: 6, UP | LEFT: 7}


def _s8(v: int) -> int:
    """0..255 değerini ctypes c_byte (işaretli) alanına uygun hale getir."""
    v = max(0, min(255, v))
    return v - 256 if v > 127 else v


def _axis8(v: int) -> int:
    return max(0, min(255, round(128 + v / 256)))


class VirtualPad:
    def __init__(self, kind: str, on_rumble):
        self.kind = kind
        self.dev = None
        self.error = VG_ERR
        if vg is None:
            return
        try:
            self.dev = vg.VDS4Gamepad() if kind == "ds4" else vg.VX360Gamepad()
        except Exception as e:
            self.error = f"{type(e).__name__}: {e}"
            log.error("Sanal kol oluşturulamadı: %s (ViGEmBus kurulu mu?)", self.error)
            self.dev = None
            return

        def cb(client, target, large_motor, small_motor, led_or_color, user_data):
            try:
                on_rumble(int(large_motor), int(small_motor))
            except Exception:
                pass
        self._cb = cb
        try:
            self.dev.register_notification(callback_function=cb)
        except Exception as e:
            log.debug("Titreşim bildirimi kaydedilemedi: %s", e)

    @property
    def ok(self) -> bool:
        return self.dev is not None

    def apply(self, b: int, lx: int, ly: int, rx: int, ry: int, lt: int, rt: int) -> None:
        d = self.dev
        if d is None:
            return
        r = d.report
        if self.kind == "ds4":
            w = 0
            for src, dst in DS4_MAP:
                if b & src:
                    w |= dst
            if lt:
                w |= 1 << 10
            if rt:
                w |= 1 << 11
            w |= DS4_HAT.get(b & (UP | DOWN | LEFT | RIGHT), 8)
            r.wButtons = w
            r.bSpecial = (1 if b & HOME else 0) | (2 if b & TOUCH else 0)
            r.bThumbLX = _s8(_axis8(lx))
            r.bThumbLY = _s8(_axis8(-ly))
            r.bThumbRX = _s8(_axis8(rx))
            r.bThumbRY = _s8(_axis8(-ry))
            r.bTriggerL = _s8(lt)
            r.bTriggerR = _s8(rt)
        else:
            w = 0
            for src, dst in X360_MAP:
                if b & src:
                    w |= dst
            r.wButtons = w
            r.bLeftTrigger = lt
            r.bRightTrigger = rt
            r.sThumbLX = max(-32768, min(32767, lx))
            r.sThumbLY = max(-32768, min(32767, ly))
            r.sThumbRX = max(-32768, min(32767, rx))
            r.sThumbRY = max(-32768, min(32767, ry))
        d.update()

    def close(self) -> None:
        d, self.dev = self.dev, None
        if d is not None:
            try:
                self.apply_neutral(d)
            except Exception:
                pass
            del d  # vgamepad __del__ sanal kolu çıkarır

    def apply_neutral(self, d) -> None:
        d.reset()
        d.update()

# --------------------------------------------------------------------------- direksiyon seti (vJoy veya Xbox 360 yedeği)
#
# Telefon "direksiyon" modundayken 22 baytlık tip-4 paket gönderir:
#   tip, bayrak, sıra, direksiyon(int16), gaz, fren, debriyaj, el freni (uint16), tuşlar(uint32), vites(int8), vites modu(uint8), -
# Bayraklar: bit0 = otomatikte vites darbesi gönder, bit1 = H vitesini sıralı darbelerle gönder
# Vites modu: 0 = manuel sıralı (+/−), 1 = manuel H, 2 = otomatik (vites: 0=P 1=R 2=N 3=D)
# Manuel viteste: -1 = geri (R), 0 = boş (N), 1..7 = ileri
WHEEL = struct.Struct("<BBHhHHHHIbBH")
WHEEL_NEUTRAL = (0, 0, 0, 0, 0, 0, 0, 2, 0)   # direksiyon, gaz, fren, debriyaj, el freni, tuşlar, vites, mod, bayrak

# vJoy düğme numaraları (oyunda bu numaralar görünür; Ayarlar → Kontroller'de atanır)
VJ_UP, VJ_DOWN = 1, 2
VJ_GEAR = {1: 3, 2: 4, 3: 5, 4: 6, 5: 7, 6: 8, 7: 9, -1: 10}
VJ_AUTO = {0: 11, 1: 12, 2: 13, 3: 14}           # P R N D
VJ_ACTION_BASE = 15                             # telefondaki eylem tuşları: bit2 → 15, bit3 → 16 ...
ACTION_NAMES = ["El freni", "Korna", "Farlar", "Sol sinyal", "Sağ sinyal", "Dörtlü", "Motor", "Kamera",
                "Silecek", "Hız sabitleyici", "Duraklat / Menü", "Ekstra 1", "Ekstra 2", "Uzun far",
                "Aktarma (Range)", "Ara vites (Splitter)"]
ACTION_NAMES[6] = "Kontak"
HID_X, HID_Y, HID_Z, HID_RX, HID_RY = 0x30, 0x31, 0x32, 0x33, 0x34
VJOY_URL = "https://github.com/BrunnerInnovation/vJoy/releases/download/v2.2.2.0/vJoySetup_v2.2.2.0_Win10_Win11.exe"
VJOY_CFG_ARGS = "1 -f -a x y z rx ry rz sl0 sl1 -b 32"


def vjoy_dir() -> Path | None:
    for base in (os.environ.get("ProgramW6432"), os.environ.get("ProgramFiles"), r"C:\Program Files"):
        if base:
            d = Path(base) / "vJoy" / "x64"
            if (d / "vJoyInterface.dll").exists():
                return d
    return None


class VJoyLib:
    """vJoyInterface.dll'e ctypes ile erişim (yapı sürümünden bağımsız: SetAxis/SetBtn)."""
    STAT = {0: "bu uygulamada", 1: "boşta", 2: "başka uygulamada", 3: "yok", 4: "bilinmiyor"}

    def __init__(self):
        self.dll = None
        self.error = None
        if os.name != "nt":
            self.error = "yalnızca Windows"
            return
        d = vjoy_dir()
        if d is None:
            self.error = "vJoy kurulu değil"
            return
        try:
            import ctypes
            from ctypes import c_bool, c_int, c_long, c_uint, c_ubyte, POINTER
            dll = ctypes.CDLL(str(d / "vJoyInterface.dll"))
            dll.vJoyEnabled.restype = c_bool
            dll.GetVJDStatus.argtypes = [c_uint]; dll.GetVJDStatus.restype = c_int
            dll.AcquireVJD.argtypes = [c_uint]; dll.AcquireVJD.restype = c_bool
            dll.RelinquishVJD.argtypes = [c_uint]; dll.RelinquishVJD.restype = None
            dll.ResetVJD.argtypes = [c_uint]; dll.ResetVJD.restype = c_bool
            dll.SetAxis.argtypes = [c_long, c_uint, c_uint]; dll.SetAxis.restype = c_bool
            dll.SetBtn.argtypes = [c_bool, c_uint, c_ubyte]; dll.SetBtn.restype = c_bool
            dll.GetVJDButtonNumber.argtypes = [c_uint]; dll.GetVJDButtonNumber.restype = c_int
            dll.GetVJDAxisExist.argtypes = [c_uint, c_uint]; dll.GetVJDAxisExist.restype = c_bool
            dll.GetVJDAxisMax.argtypes = [c_uint, c_uint, POINTER(c_long)]; dll.GetVJDAxisMax.restype = c_bool
            self.ctypes, self.c_long = ctypes, c_long
            if not dll.vJoyEnabled():
                self.error = "vJoy sürücüsü kapalı"
                return
            self.dll = dll
        except Exception as e:
            self.error = f"vJoy yüklenemedi: {e}"
            self.dll = None

    @property
    def ok(self) -> bool:
        return self.dll is not None

    def device_report(self, rid: int = 1) -> dict:
        if not self.dll:
            return {"ok": False, "why": self.error}
        st = self.dll.GetVJDStatus(rid)
        if st == 3:
            return {"ok": False, "why": "vJoy cihazı 1 tanımlı değil", "fix": True}
        btn = self.dll.GetVJDButtonNumber(rid)
        axes = all(self.dll.GetVJDAxisExist(rid, a) for a in (HID_X, HID_Y, HID_Z, HID_RX, HID_RY))
        if btn < 32 or not axes:
            return {"ok": False, "why": f"vJoy cihazı eksik yapılandırılmış ({btn} düğme)", "fix": True}
        return {"ok": True, "why": "hazır" if st in (0, 1) else self.STAT.get(st, "?")}


VJ = None   # ilk kullanımda yüklenir


def vjoy() -> VJoyLib:
    global VJ
    if VJ is None:
        VJ = VJoyLib()
    return VJ


class VJoyWheel:
    """Bir vJoy cihazını direksiyon seti olarak kullanır: X=direksiyon, Y=gaz, Z=fren, RX=debriyaj, RY=el freni."""

    def __init__(self, rid: int = 1):
        self.rid = rid
        self.lib = vjoy()
        self.ok = False
        self.error = self.lib.error
        self.axes = {}
        self.btns = 0
        if not self.lib.ok:
            return
        rep = self.lib.device_report(rid)
        if not rep["ok"]:
            self.error = rep["why"]
            return
        if not self.lib.dll.AcquireVJD(rid):
            self.error = "vJoy cihazı başka bir uygulamada kullanılıyor"
            return
        self.max = {}
        for a in (HID_X, HID_Y, HID_Z, HID_RX, HID_RY):
            m = self.lib.c_long(0x7FFF)
            if not self.lib.dll.GetVJDAxisMax(rid, a, self.lib.ctypes.byref(m)) or m.value <= 0:
                m.value = 0x7FFF
            self.max[a] = m.value
        self.lib.dll.ResetVJD(rid)
        self.ok = True
        self.error = None

    def axis(self, a: int, frac: float) -> None:
        v = int(round(max(0.0, min(1.0, frac)) * self.max[a]))
        if self.axes.get(a) != v:
            self.axes[a] = v
            self.lib.dll.SetAxis(v, self.rid, a)

    def buttons(self, mask: int) -> None:
        diff = mask ^ self.btns
        if not diff:
            return
        for i in range(32):
            if diff >> i & 1:
                self.lib.dll.SetBtn(bool(mask >> i & 1), self.rid, i + 1)
        self.btns = mask

    def close(self) -> None:
        if self.ok:
            try:
                self.lib.dll.ResetVJD(self.rid)
                self.lib.dll.RelinquishVJD(self.rid)
            except Exception:
                pass
        self.ok = False


class WheelOut:
    """Telefondan gelen direksiyon durumunu oyuna aktarır; vites mantığını (H, sıralı, otomatik) yönetir."""

    def __init__(self, session: "Session"):
        self.s = session
        self.state = WHEEL_NEUTRAL
        self.dev: VJoyWheel | None = None
        self.backend = "none"
        self.cur_gear = 0            # oyundaki tahmini vites (sıralı darbe öykünmesi için)
        self.pulses: deque = deque() # +1 = yükselt, -1 = düşür
        self.pulse_btn = 0           # şu an basılı darbe düğmesi maskesi
        self._pulse_task = None
        self.ov_btn: set[int] = set()        # bağlama yardımcısı: geçici basılı vJoy düğmeleri
        self.ov_axis: dict[str, float] = {}  # bağlama yardımcısı: geçici eksen değerleri (0..1)
        prefer = session.hub.cfg.get("wheel_backend", "auto")
        if prefer in ("auto", "vjoy"):
            used = {x.wheel.dev.rid for x in session.hub.sessions.values()
                    if x is not session and getattr(x, "wheel", None) and x.wheel.dev}
            err = None
            for rid in (1, 2):
                if rid in used:
                    continue
                d = VJoyWheel(rid)
                if d.ok:
                    self.dev, self.backend = d, "vjoy"
                    break
                err = err or d.error
                if not vjoy().ok:
                    break
            if self.dev is None:
                self.vjoy_error = err or "boş vJoy cihazı yok"
        if self.dev is None:
            self.backend = "x360" if (session.pad and session.pad.ok) else "none"
        log.info("Direksiyon modu: %s (oyuncu %d)%s", {"vjoy": "vJoy direksiyon", "x360": "Xbox 360 kolu üzerinden", "none": "sürücü yok"}[self.backend],
                 session.slot, "" if self.backend == "vjoy" else f" — vJoy: {getattr(self, 'vjoy_error', '-')}")

    def info(self) -> dict:
        return {"backend": self.backend, "vjoy_err": getattr(self, "vjoy_error", None)}

    # --- vites darbeleri (sıralı öykünme)
    def _queue_to(self, target: int) -> None:
        if target == self.cur_gear:
            return
        # sıra: R(-1) < N(0) < 1 < 2 ...
        step = 1 if target > self.cur_gear else -1
        n = abs(target - self.cur_gear)
        self.pulses.extend([step] * n)
        self.cur_gear = target
        if self._pulse_task is None or self._pulse_task.done():
            self._pulse_task = asyncio.ensure_future(self._run_pulses())

    async def _run_pulses(self) -> None:
        while self.pulses:
            d = self.pulses.popleft()
            self.pulse_btn = 1 if d > 0 else 2      # bit0 = yükselt, bit1 = düşür
            self.apply(self.state)
            await asyncio.sleep(0.07)
            self.pulse_btn = 0
            self.apply(self.state)
            await asyncio.sleep(0.07)

    def set_state(self, st) -> None:
        steer, gas, brake, clutch, hb, btn, gear, gmode, flags = st
        prev = self.state
        self.state = st
        # vites değişimi → gerekirse sıralı darbe
        if gmode == 2:
            if (flags & 1 or self.backend == "x360") and (prev[7] != 2 or prev[6] != gear):
                self._queue_to({0: 0, 1: -1, 2: 0, 3: 1}[gear] if gear in (0, 1, 2, 3) else 0)
        elif gmode == 1:
            if (flags & 2 or self.backend == "x360") and (prev[7] != 1 or prev[6] != gear):
                self._queue_to(gear)
        else:
            self.cur_gear = 0 if prev[7] != 0 else self.cur_gear
        self.apply(st)

    def apply(self, st) -> None:
        steer, gas, brake, clutch, hb, btn, gear, gmode, flags = st
        seq_bits = (btn & 3) | self.pulse_btn
        ov = self.ov_axis
        if self.backend == "vjoy" and self.dev:
            d = self.dev
            d.axis(HID_X, ov.get("x", (steer + 32768) / 65535))
            d.axis(HID_Y, ov.get("y", gas / 65535))
            d.axis(HID_Z, ov.get("z", brake / 65535))
            d.axis(HID_RX, ov.get("rx", clutch / 65535))
            d.axis(HID_RY, ov.get("ry", hb / 65535))
            m = 0
            if seq_bits & 1: m |= 1 << (VJ_UP - 1)
            if seq_bits & 2: m |= 1 << (VJ_DOWN - 1)
            if gmode == 1 and not (flags & 2) and gear in VJ_GEAR:
                m |= 1 << (VJ_GEAR[gear] - 1)
            if gmode == 2 and gear in VJ_AUTO:
                m |= 1 << (VJ_AUTO[gear] - 1)
            for i in range(len(ACTION_NAMES)):
                if btn >> (2 + i) & 1:
                    n = VJ_ACTION_BASE + i
                    if n <= 32:
                        m |= 1 << (n - 1)
            if hb > 32767:
                m |= 1 << (VJ_ACTION_BASE - 1)       # el freni hem eksen hem düğme
            for n in self.ov_btn:
                m |= 1 << (n - 1)
            try:
                d.buttons(m)
            except Exception as e:
                log.error("vJoy güncellenemedi: %s", e)
        elif self.backend == "x360" and self.s.pad and self.s.pad.ok:
            # Xbox 360 yedeği: LX = direksiyon, RT = gaz, LT = fren, sağ çubuk Y = debriyaj, RB/LB = vites
            b = 0
            if seq_bits & 1: b |= RB
            if seq_bits & 2: b |= LB
            order = [A, B, X, Y, BACK, START, LS, RS, UP, DOWN, LEFT, RIGHT]
            for i, bit in enumerate(order):
                if btn >> (2 + i) & 1:
                    b |= bit
            if hb > 32767:
                b |= A
            x360_btn = {1: RB, 2: LB, **{15 + i: bit for i, bit in enumerate(order)}}
            for n in self.ov_btn:
                b |= x360_btn.get(n, 0)
            sx = int((ov["x"] * 2 - 1) * 32767) if "x" in ov else steer
            gv = int(ov["y"] * 65535) if "y" in ov else gas
            bv = int(ov["z"] * 65535) if "z" in ov else brake
            cv = int(ov["rx"] * 65535) if "rx" in ov else clutch
            try:
                self.s.pad.apply(b, sx, 0, 0, cv // 2, bv >> 8, gv >> 8)
            except Exception as e:
                log.error("Kol güncellenemedi: %s", e)

    async def test(self, kind: str, n=None, axis=None) -> None:
        """Oyunun 'tuşa bas / ekseni oynat' ekranı için: tek düğmeye kısa basış veya eksen süpürmesi."""
        if kind == "btn" and isinstance(n, int) and 1 <= n <= 32:
            self.ov_btn.add(n); self.apply(self.state)
            await asyncio.sleep(0.35)
            self.ov_btn.discard(n); self.apply(self.state)
        elif kind == "axis" and axis in ("x", "y", "z", "rx", "ry"):
            if axis == "x":
                seq = [0.5 + 0.5 * i / 20 for i in range(21)] + [1 - i / 40 for i in range(41)] + [i / 40 * 0.5 for i in range(21)]
            else:
                seq = [i / 20 for i in range(21)] + [1] * 8 + [1 - i / 20 for i in range(21)]
            for v in seq:
                self.ov_axis[axis] = v; self.apply(self.state)
                await asyncio.sleep(0.02)
            self.ov_axis.pop(axis, None); self.apply(self.state)

    def neutral(self) -> None:
        st = self.state
        self.pulses.clear()
        self.pulse_btn = 0
        self.state = (0, 0, 0, 0, 0, 0, st[6], st[7], st[8])
        self.apply(self.state)

    def close(self) -> None:
        self.pulses.clear()
        if self.dev:
            self.dev.close()
            self.dev = None


async def install_vjoy(notify) -> None:
    """vJoy'u indirir, sessizce kurar ve cihaz 1'i direksiyon için yapılandırır (tek yönetici onayı)."""
    import tempfile
    if os.name != "nt":
        notify("vJoy yalnızca Windows'ta kurulabilir"); return
    try:
        notify("vJoy indiriliyor…")
        tmp = Path(tempfile.gettempdir())
        exe = tmp / "vJoySetup.exe"
        async with ClientSession(timeout=ClientTimeout(total=300)) as http:
            async with http.get(VJOY_URL) as r:
                r.raise_for_status()
                exe.write_bytes(await r.read())
        ps = tmp / "tactpad-vjoy.ps1"
        ps.write_text(
            "$ErrorActionPreference='Continue'\n"
            "$d=Join-Path $env:ProgramFiles 'vJoy\\x64'\n"
            f"if (-not (Test-Path (Join-Path $d 'vJoyInterface.dll'))) {{ Start-Process -FilePath '{exe}' -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART' -Wait }}\n"
            "Start-Sleep -Seconds 2\n"
            f"& (Join-Path $d 'vJoyConfig.exe') {VJOY_CFG_ARGS}\n"
            f"& (Join-Path $d 'vJoyConfig.exe') {VJOY_CFG_ARGS.replace('1 -f', '2 -f', 1)}\n", "utf-8")
        notify("Yönetici izni isteniyor: açılan pencerede 'Evet' deyin")
        import ctypes
        rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", "powershell.exe",
                                                 f'-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "{ps}"', None, 0)
        if rc <= 32:
            notify("Kurulum iptal edildi (yönetici izni verilmedi)"); return
        notify("vJoy kuruluyor… (1-2 dakika)")
        for _ in range(120):
            await asyncio.sleep(2)
            global VJ
            VJ = None
            rep = vjoy().device_report(1)
            if rep["ok"]:
                notify("vJoy hazır: telefonda direksiyon moduna yeniden girin")
                log.info("vJoy kuruldu ve yapılandırıldı")
                return
        notify("vJoy kurulumu tamamlanamadı: " + vjoy().device_report(1).get("why", "?"))
    except Exception as e:
        notify(f"vJoy kurulamadı: {e}")
        log.error("vJoy kurulamadı: %s", e)

# --------------------------------------------------------------------------- oturumlar

STATE = struct.Struct("<BBHIhhhhBB")   # 18 bayt: tip, -, sıra, tuşlar, lx, ly, rx, ry, lt, rt
NEUTRAL = (0, 0, 0, 0, 0, 0, 0)


class Session:
    def __init__(self, hub: "Hub", cid: str, name: str, slot: int):
        self.hub, self.cid, self.name, self.slot = hub, cid, name, slot
        self.link = None
        self.pad: VirtualPad | None = None
        self.state = NEUTRAL
        self.mode = "pad"
        self.wheel: WheelOut | None = None
        self.last_seq: int | None = None
        self.last_rx = time.monotonic()
        self.detached_at: float | None = None
        self.rtt: float | None = None
        self.rumble = (0, 0)
        self.pkts = 0
        self.hz = None
        self.rtt_hist: deque = deque(maxlen=60)   # panel grafiği (saniyede bir)
        self.since = time.monotonic()
        self.loss = 0.0                           # son saniyedeki kayıp paket yüzdesi
        self._exp = 0
        self._got = 0
        self.rate = 0.0
        self._rate_n = 0
        self._rate_t = time.monotonic()

    def send_json(self, obj) -> None:
        if self.link:
            self.link.send_text(json.dumps(obj))

    def set_state(self, st) -> None:
        if st != self.state:
            self.state = st
            if self.pad:
                try:
                    self.pad.apply(*st)
                except Exception as e:
                    log.error("Kol güncellenemedi: %s", e)

    def info(self) -> dict:
        b, lx, ly, rx, ry, lt, rt = self.state
        return {"id": self.cid, "name": self.name, "slot": self.slot,
                "connected": self.link is not None and time.monotonic() - self.last_rx < 3,
                "transport": getattr(self.link, "kind", None),
                "rtt": self.rtt, "rate": round(self.rate), "hz": self.hz, "loss": round(self.loss, 1),
                "hist": list(self.rtt_hist), "up": int(time.monotonic() - self.since), "rumble": list(self.rumble), "pad_ok": bool(self.pad and self.pad.ok),
                "pad_err": (self.pad.error if self.pad and not self.pad.ok else None),
                "b": b, "lx": lx, "ly": ly, "rx": rx, "ry": ry, "lt": lt, "rt": rt,
                "mode": self.mode, "wheel": self.wheel_info(), "look": getattr(self, "look", None)}

    def wheel_info(self):
        w = self.wheel
        if not w:
            return None
        steer, gas, brake, clutch, hb, btn, gear, gmode, flags = w.state
        return {"steer": steer, "gas": gas, "brake": brake, "clutch": clutch, "hb": hb, "btn": btn,
                "gear": gear, "gmode": gmode, "backend": w.backend, "err": getattr(w, "vjoy_error", None)}

    def enter_mode(self, mode: str) -> None:
        if mode == "wheel":
            if self.wheel is None:
                self.set_state(NEUTRAL)
                self.wheel = WheelOut(self)
                if self.wheel.backend == "vjoy" and self.pad:
                    # gerçek direksiyon varken oyun ikinci bir kol görmesin
                    self.pad.close()
                    self.pad = None
            self.mode = "wheel"
        else:
            if self.wheel:
                self.wheel.close()
                self.wheel = None
            self.mode = "pad"
            if self.pad is None or not self.pad.ok:
                self.pad = VirtualPad(self.hub.cfg["pad_type"], lambda l, r, s=self: self.hub._rumble(s, l, r))
        w = self.wheel
        self.send_json({"t": "modeok", "m": self.mode, "backend": w.backend if w else None,
                        "vjoy_err": getattr(w, "vjoy_error", None) if w else None,
                        "pad_ok": bool(self.pad and self.pad.ok)})


class Hub:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        PACK.hub = self
        self.sessions: dict[str, Session] = {}
        self.loop: asyncio.AbstractEventLoop | None = None

    # -- bağlantı yaşam döngüsü
    def attach(self, cid: str, name: str, link) -> Session | None:
        cid = str(cid)[:40] or secrets.token_hex(6)
        name = str(name)[:30] or "Telefon"
        s = self.sessions.get(cid)
        if s is None:
            used = {x.slot for x in self.sessions.values()}
            free = [i for i in range(1, MAX_PLAYERS + 1) if i not in used]
            if not free:
                # en eski kopuk oturumu boşalt
                stale = [x for x in self.sessions.values() if x.link is None]
                if not stale:
                    link.send_text(json.dumps({"t": "reject", "reason": f"En fazla {MAX_PLAYERS} kol bağlanabilir"}))
                    return None
                old = min(stale, key=lambda x: x.detached_at or 0)
                self.remove(old)
                free = [old.slot]
            s = Session(self, cid, name, free[0])
            self.sessions[cid] = s
        if s.link is not None and s.link is not link:
            old = s.link
            s.link = None
            old.close()
        s.name = name
        s.link = link
        s.last_seq = None
        if s.link is not link or s.detached_at:
            s.since = time.monotonic()
        s.detached_at = None
        s.last_rx = time.monotonic()
        if (s.pad is None or not s.pad.ok) and not (s.wheel and s.wheel.backend == "vjoy"):
            s.pad = VirtualPad(self.cfg["pad_type"], lambda l, r, s=s: self._rumble(s, l, r))
        link.session = s
        log.info("Bağlandı: %s (oyuncu %d, %s)", name, s.slot, link.kind)
        s.send_json({"t": "welcome", "slot": s.slot, "pad": self.cfg["pad_type"], "pad_ok": bool(s.pad and s.pad.ok) or bool(s.wheel), "v": VERSION, "pack": PACK.version, "items": getattr(PACK, "hashes", {})})
        if TELE:
            TELE.hello(s)
        return s

    def detach(self, link) -> None:
        s = getattr(link, "session", None)
        if s and s.link is link:
            s.link = None
            s.detached_at = time.monotonic()
            s.rumble = (0, 0)
            s.set_state(NEUTRAL)
            if s.wheel:
                s.wheel.neutral()
            log.info("Bağlantı kesildi: %s (oyuncu %d)", s.name, s.slot)

    def remove(self, s: Session) -> None:
        self.sessions.pop(s.cid, None)
        if s.link:
            s.link.send_text(json.dumps({"t": "kick"}))
            s.link.close()
            s.link = None
        if s.pad:
            s.pad.close()
            s.pad = None
        if s.wheel:
            s.wheel.close()
            s.wheel = None

    def _rumble(self, s: Session, large: int, small: int) -> None:
        if self.loop:
            self.loop.call_soon_threadsafe(self.send_rumble, s, large, small)

    def send_rumble(self, s: Session, large: int, small: int) -> None:
        """Oyunun kola gönderdiği titreşimi telefona aktar (yalnızca değiştiğinde)."""
        if (large, small) == s.rumble:
            return
        s.rumble = (large, small)
        s.send_json({"t": "rumble", "l": large, "r": small})

    async def test_rumble(self, s: Session) -> None:
        for l, r, d in ((230, 120, 0.35), (0, 0, 0.25), (120, 255, 0.2), (0, 0, 0)):
            self.send_rumble(s, l, r)
            await asyncio.sleep(d)

    # -- veri
    def on_binary(self, link, data: bytes) -> None:
        s = getattr(link, "session", None)
        if s is None or not data:
            return
        t = data[0]
        if t == 1 and len(data) >= STATE.size:
            _, _, seq, b, lx, ly, rx, ry, lt, rt = STATE.unpack_from(data)
            if s.last_seq is not None:
                d = (seq - s.last_seq) & 0xFFFF
                if d == 0 or d >= 0x8000:   # eski/yinelenen paket (sırasız kanal)
                    return
                s._exp += d
                s._got += 1
            s.last_seq = seq
            s.last_rx = time.monotonic()
            s.pkts += 1
            s._rate_n += 1
            s.set_state((b & 0xFFFF, lx, ly, rx, ry, lt, rt))
        elif t == 4 and len(data) >= WHEEL.size:
            _, flags, seq, steer, gas, brake, clutch, hb, btn, gear, gmode, _r = WHEEL.unpack_from(data)
            if s.last_seq is not None:
                d = (seq - s.last_seq) & 0xFFFF
                if d == 0 or d >= 0x8000:
                    return
                s._exp += d
                s._got += 1
            s.last_seq = seq
            s.last_rx = time.monotonic()
            s.pkts += 1
            s._rate_n += 1
            if s.wheel is None:
                s.enter_mode("wheel")
            st = (steer, gas, brake, clutch, hb, btn, gear, gmode, flags)
            if st != s.wheel.state:
                s.wheel.set_state(st)
        elif t == 2 and len(data) >= 12:  # ping -> pong (aynen geri gönder)
            link.send_bin(b"\x03" + bytes(data[1:12]))

    def on_text(self, link, text: str) -> None:
        try:
            m = json.loads(text)
        except Exception:
            return
        s = getattr(link, "session", None)
        t = m.get("t")
        if t == "rtt" and s:
            try:
                s.rtt = float(m.get("v"))
                s.rtt_hist.append(round(s.rtt, 1))
                s.hz = int(m.get("hz") or 0) or None
            except Exception:
                pass
        elif t == "bye" and s:
            s.set_state(NEUTRAL)
            if s.wheel:
                s.wheel.neutral()
        elif s and t == "wtest":
            if s.wheel is None:
                s.enter_mode("wheel")
            asyncio.ensure_future(s.wheel.test(str(m.get("k")), m.get("n"), m.get("a")))
        elif s and t == "mode":
            s.last_seq = None
            s.enter_mode("wheel" if m.get("m") == "wheel" else "pad")
        elif s and t == "diag":
            v = str(m.get("v"))[:300]
            if getattr(s, "_diag", None) != v:            # aynı tanıyı tekrar tekrar yazma
                s._diag = v
                ok = "Tüm stil kuralları yüklü" in v
                (log.info if ok else log.warning)("Telefon görünümü (%s): %s", s.name, v.split(" || ")[0] if ok else v)
        elif s and t == "look":
            s.look = {"wt": str(m.get("wt") or "tactpad")[:32], "th": str(m.get("th") or "tactpad")[:32]}
        elif s and t in ("m", "mb", "ms"):
            MOUSE.handle(m)
        elif s and t == "packreq":
            keys = m.get("keys")
            asyncio.ensure_future(PACK.send(link, set(keys) if isinstance(keys, list) else None))

    async def janitor(self) -> None:
        while True:
            await asyncio.sleep(0.05)
            now = time.monotonic()
            for s in list(self.sessions.values()):
                if s.state != NEUTRAL and now - s.last_rx > FAILSAFE_S:
                    s.set_state(NEUTRAL)
                if s.wheel and now - s.last_rx > FAILSAFE_S and (s.wheel.state[:6] != (0, 0, 0, 0, 0, 0)):
                    s.wheel.neutral()
                if now - s._rate_t >= 1.0:
                    s.rate = s._rate_n / (now - s._rate_t)
                    s._rate_n, s._rate_t = 0, now
                    s.loss = 100.0 * (s._exp - s._got) / s._exp if s._exp else 0.0
                    s._exp = s._got = 0
                if s.link is None and s.detached_at and now - s.detached_at > KEEP_PAD_S:
                    log.info("Sanal kol kaldırıldı: oyuncu %d", s.slot)
                    self.remove(s)

    def rebuild_pads(self) -> None:
        for s in self.sessions.values():
            if s.wheel and s.wheel.backend == "vjoy":
                continue
            if s.pad:
                s.pad.close()
            s.pad = VirtualPad(self.cfg["pad_type"], lambda l, r, s=s: self._rumble(s, l, r))
            s.send_json({"t": "welcome", "slot": s.slot, "pad": s.pad.kind, "pad_ok": s.pad.ok, "v": VERSION})

# --------------------------------------------------------------------------- Touchpad -> Windows faresi

class Mouse:
    """Telefondaki touchpad hareketlerini gerçek fare hareketine çevirir (Windows SendInput/mouse_event)."""
    MOVE, LDOWN, LUP, RDOWN, RUP, MDOWN, MUP, WHEEL, HWHEEL = 0x1, 0x2, 0x4, 0x8, 0x10, 0x20, 0x40, 0x800, 0x1000

    def __init__(self):
        self.fn = None
        self.rx = self.ry = 0.0
        self.sx = self.sy = 0.0
        if os.name == "nt":
            try:
                import ctypes
                self.fn = ctypes.windll.user32.mouse_event
            except Exception as e:
                log.warning("Fare denetimi kullanılamıyor: %s", e)

    def _ev(self, flags, dx=0, dy=0, data=0):
        if self.fn:
            self.fn(flags, int(dx), int(dy), int(data) & 0xFFFFFFFF, 0)

    def handle(self, m: dict) -> None:
        t = m.get("t")
        self.count = getattr(self, "count", 0) + 1
        try:
            if t == "m":                       # göreli hareket (alt piksel birikimli)
                self.rx += float(m.get("x", 0)); self.ry += float(m.get("y", 0))
                ix, iy = int(self.rx), int(self.ry)
                if ix or iy:
                    self.rx -= ix; self.ry -= iy
                    self._ev(self.MOVE, ix, iy)
            elif t == "mb":                    # tuş: l/r/m + click/down/up
                b = {"l": (self.LDOWN, self.LUP), "r": (self.RDOWN, self.RUP), "m": (self.MDOWN, self.MUP)}.get(m.get("b"), (self.LDOWN, self.LUP))
                a = m.get("a", "click")
                if a in ("click", "down"):
                    self._ev(b[0])
                if a in ("click", "up"):
                    self._ev(b[1])
            elif t == "ms":                    # kaydırma (120 = bir çentik)
                self.sy += float(m.get("y", 0)); self.sx += float(m.get("x", 0))
                iy, ix = int(self.sy), int(self.sx)
                if iy:
                    self.sy -= iy; self._ev(self.WHEEL, data=iy)
                if ix:
                    self.sx -= ix; self._ev(self.HWHEEL, data=ix)
        except Exception as e:
            log.debug("fare: %s", e)


MOUSE = Mouse()

# --------------------------------------------------------------------------- Tema paketi (gerçek logolar / görseller)
# Görseller depoda TUTULMAZ: themepack.json yalnızca bağlantıları içerir. Uygulama ilk açılışta
# indirir, pc/themepack/ klasörüne saklar ve bağlanan telefona aktarır. Yalnızca kişisel kullanım.

import base64
import hashlib

PACK_UA = f"TactPad/{VERSION} (https://github.com/Arda8789/pc-remote; personal theme pack) aiohttp"
# Logoların işlenmiş kopyaları depo içindeki ayrı "themepack" dalında durur (GitHub her ağda açılır);
# oraya ulaşılamazsa asıl kaynaktan (Wikimedia vb.) indirilir.
PACK_MIRROR = "https://raw.githubusercontent.com/Arda8789/pc-remote/themepack/"


class ThemePack:
    def __init__(self):
        self.dir = ROOT / "themepack"
        self.items: dict[str, tuple[str, bytes]] = {}
        self.total = 0
        self.version = ""
        self.status = "hazırlanıyor"
        try:
            self.manifest = json.loads((ROOT / "themepack.json").read_text("utf-8"))
        except Exception:
            self.manifest = {}
        self.total = len(self.manifest)

    @staticmethod
    def _mime(name: str) -> str:
        ext = name.rsplit(".", 1)[-1].lower()
        return {"svg": "image/svg+xml", "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp"}.get(ext, "application/octet-stream")

    async def ensure(self) -> None:
        self.dir.mkdir(exist_ok=True)
        self.load()                       # elde olanı hemen kullanıma aç
        self.notify()
        for round_ in range(1000):
            missing = [(k, v) for k, v in self.manifest.items() if not (self.dir / v["file"]).exists()]
            if not missing:
                break
            self.status = f"indiriliyor ({len(missing)})"
            log.info("Tema paketi indiriliyor: %d görsel", len(missing))
            async with ClientSession(timeout=ClientTimeout(total=45), headers={"User-Agent": PACK_UA, "Accept": "image/*,*/*;q=0.8"}) as http:
                for k, v in missing:
                    err = None
                    for url in (PACK_MIRROR + v["file"], v["url"]):
                        for attempt in range(3):
                            try:
                                async with http.get(url) as r:
                                    if r.status in (429, 503):
                                        err = f"HTTP {r.status}"
                                        await asyncio.sleep(3 + attempt * 4)
                                        continue
                                    if r.status != 200:
                                        err = f"HTTP {r.status}"
                                        break           # bu kaynak olmuyor, sıradakini dene
                                    data = await r.read()
                                    if len(data) < 64:
                                        raise ValueError("boş dosya")
                                    (self.dir / v["file"]).write_bytes(self.process(data, v))
                                    err = None
                                    break
                            except Exception as e:
                                err = str(e) or type(e).__name__
                                await asyncio.sleep(1 + attempt)
                        if (self.dir / v["file"]).exists():
                            self.load()
                            self.notify()           # her yeni görselde bağlı telefonlara haber ver
                            break
                    if err and not (self.dir / v["file"]).exists():
                        log.warning("Tema görseli indirilemedi (%s): %s", k, err)
            self.load()
            if len(self.items) < self.total:
                self.status = f"hazır ({len(self.items)}/{self.total}) · eksikler tekrar denenecek"
                await asyncio.sleep(min(600, 60 * (round_ + 1)))   # internet gelince kendiliğinden tamamlar
        self.load()

    @staticmethod
    def process(data: bytes, spec: dict) -> bytes:
        """Büyük PNG/JPG'leri kırp ve küçült (Pillow varsa): telefona hızlı aktarılsın."""
        if not spec.get("file", "").lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            return data
        try:
            import io
            from PIL import Image
            im = Image.open(io.BytesIO(data))
            im.load()
            if spec.get("trim") and im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA")
                box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
                if box:
                    im = im.crop(box)
            mx = int(spec.get("max", 1024))
            if max(im.size) > mx:
                im.thumbnail((mx, mx), Image.LANCZOS)
            if spec["file"].lower().endswith(".png"):
                outs = []
                for variant in (im, im.convert("RGBA").quantize(256, method=Image.FASTOCTREE)):
                    o = io.BytesIO(); variant.save(o, "PNG", optimize=True); outs.append(o.getvalue())
                return min(outs, key=len)
            out = io.BytesIO()
            im.convert("RGB").save(out, "JPEG", quality=84, optimize=True, progressive=True)
            return out.getvalue()
        except Exception as e:
            log.debug("görsel işlenemedi: %s", e)
            return data

    def load(self) -> None:
        h = hashlib.sha1()
        self.items = {}
        self.hashes: dict[str, str] = {}
        for k, v in self.manifest.items():
            f = self.dir / v["file"]
            if f.exists():
                data = f.read_bytes()
                self.items[k] = (self._mime(v["file"]), data)
                self.hashes[k] = hashlib.sha1(data).hexdigest()[:10]
                h.update(k.encode()); h.update(hashlib.sha1(data).digest())
        self.version = h.hexdigest()[:12] if self.items else ""
        self.status = f"hazır ({len(self.items)}/{self.total})"
        if self.items:
            log.info("Tema paketi hazır: %d/%d görsel", len(self.items), self.total)

    def notify(self) -> None:
        hub = getattr(self, "hub", None)
        if hub and self.version:
            for s in list(hub.sessions.values()):
                s.send_json({"t": "packinfo", "v": self.version, "items": self.hashes})

    async def send(self, link, keys=None) -> None:
        if not self.items:
            return
        CH = 48000
        for k, (mime, data) in self.items.items():
            if keys is not None and k not in keys:
                continue
            b64 = base64.b64encode(data).decode()
            parts = [b64[i:i + CH] for i in range(0, len(b64), CH)] or [""]
            for i, part in enumerate(parts):
                link.send_text(json.dumps({"t": "pack", "k": k, "m": mime, "i": i, "n": len(parts), "d": part}))
                await asyncio.sleep(0.012)
        link.send_text(json.dumps({"t": "packdone", "v": self.version, "items": self.hashes}))
        log.info("Tema paketi telefona gönderildi (%d görsel)", len(self.items))


PACK = ThemePack()

# --------------------------------------------------------------------------- Wi-Fi doğrudan (WebSocket)

class WsLink:
    kind = "lan"

    def __init__(self, ws: web.WebSocketResponse):
        self.ws = ws
        self.session = None

    def send_bin(self, data: bytes) -> None:
        if not self.ws.closed:
            asyncio.ensure_future(self.ws.send_bytes(data))

    def send_text(self, text: str) -> None:
        if not self.ws.closed:
            asyncio.ensure_future(self.ws.send_str(text))

    def close(self) -> None:
        asyncio.ensure_future(self.ws.close())

# --------------------------------------------------------------------------- WebRTC + eşleşme sunucusu

class RtcLink:
    kind = "webrtc"

    def __init__(self, pc):
        self.pc = pc
        self.pad = None
        self.ctl = None
        self.session = None
        self.closed = False

    def send_bin(self, data: bytes) -> None:
        ch = self.pad
        if ch is not None and ch.readyState == "open":
            try:
                ch.send(data)
            except Exception:
                pass

    def send_text(self, text: str) -> None:
        ch = self.ctl
        if ch is not None and ch.readyState == "open":
            try:
                ch.send(text)
            except Exception:
                pass

    def close(self) -> None:
        if not self.closed:
            self.closed = True
            asyncio.ensure_future(self.pc.close())


async def resolve_mdns_candidates(sdp: str) -> str:
    """iPhone/Safari yerel IP'yi 'xxxx.local' adıyla gizler. aiortc bunu çözmek için 5353 portunu
    açmaya çalışır; Windows bu portu kendine ayırdığı için teklif işlenemez. Adları Windows'un
    kendi çözücüsüyle önceden çözüyoruz; çözülemeyen aday atılır (bağlantı yine de
    'peer-reflexive' adayla kurulur)."""
    lines = sdp.split("\r\n") if "\r\n" in sdp else sdp.split("\n")
    loop = asyncio.get_running_loop()
    hosts = {}
    for ln in lines:
        if ln.startswith("a=candidate:"):
            parts = ln.split()
            if len(parts) > 5 and parts[4].endswith(".local"):
                hosts[parts[4]] = None

    async def res(h):
        try:
            info = await asyncio.wait_for(loop.getaddrinfo(h, None, family=socket.AF_INET), 1.5)
            hosts[h] = info[0][4][0] if info else None
        except Exception:
            hosts[h] = None
    if hosts:
        await asyncio.gather(*(res(h) for h in list(hosts)))
    out = []
    for ln in lines:
        if ln.startswith("a=candidate:"):
            parts = ln.split()
            if len(parts) > 5 and parts[4].endswith(".local"):
                ip = hosts.get(parts[4])
                if not ip:
                    log.info("Telefonun gizli yerel adresi çözülemedi (%s), yedek yöntemle devam", parts[4][:12] + "…")
                    continue
                parts[4] = ip
                ln = " ".join(parts)
        out.append(ln)
    return "\r\n".join(out)


class Signaling:
    """PeerJS uyumlu açık eşleşme sunucusu üzerinden SDP alışverişi (yalnızca kurulumda)."""

    def __init__(self, hub: Hub):
        self.hub = hub
        self.status = "kapalı"
        self.ws = None
        self.links: set[RtcLink] = set()

    @property
    def peer_id(self) -> str:
        return "pcremote-" + self.hub.cfg["code"].lower()

    async def run(self) -> None:
        if RTC_ERR:
            self.status = "WebRTC kütüphanesi yok: " + RTC_ERR
            log.error(self.status)
            return
        delay = 1
        while True:
            cfg = self.hub.cfg
            url = f"{cfg['sig_url']}?key={cfg['sig_key']}&id={self.peer_id}&token={secrets.token_hex(5)}&version=1.5.4"
            try:
                self.status = "bağlanıyor"
                async with ClientSession(timeout=ClientTimeout(total=None, sock_connect=10)) as http:
                    async with http.ws_connect(url, heartbeat=None, autoping=True) as ws:
                        self.ws = ws
                        hb = asyncio.ensure_future(self._heartbeat(ws))
                        try:
                            async for msg in ws:
                                if msg.type == WSMsgType.TEXT:
                                    await self._on_msg(json.loads(msg.data))
                                elif msg.type in (WSMsgType.ERROR, WSMsgType.CLOSED):
                                    break
                        finally:
                            hb.cancel()
                            self.ws = None
                delay = 1
                self.status = "koptu, yeniden deneniyor"
            except asyncio.CancelledError:
                raise
            except Exception as e:
                self.status = f"bağlanamadı ({type(e).__name__})"
                log.warning("Eşleşme sunucusuna bağlanılamadı: %s", e)
            await asyncio.sleep(delay)
            delay = min(delay * 2, 15)

    async def restart(self) -> None:
        if self.ws is not None:
            await self.ws.close()

    async def _heartbeat(self, ws) -> None:
        while not ws.closed:
            await asyncio.sleep(5)
            try:
                await ws.send_str('{"type":"HEARTBEAT"}')
            except Exception:
                return

    async def send(self, type_: str, dst: str, payload: dict) -> None:
        if self.ws is not None and not self.ws.closed:
            await self.ws.send_str(json.dumps({"type": type_, "dst": dst, "payload": payload}))

    async def _on_msg(self, m: dict) -> None:
        t = m.get("type")
        if t == "OPEN":
            self.status = "çevrimiçi"
            log.info("Eşleşme sunucusu hazır. Kod: %s", self.hub.cfg["code"])
        elif t == "ID-TAKEN":
            self.status = "kod başka bir bilgisayarda kullanımda — yeni kod oluşturun"
            log.warning("Bu kod şu an başka bir yerde açık. Birkaç saniye içinde tekrar denenecek.")
            await asyncio.sleep(5)
            if self.ws is not None:
                await self.ws.close()
        elif t == "OFFER":
            asyncio.ensure_future(self._on_offer(m.get("src"), m.get("payload") or {}))
        elif t in ("ERROR", "INVALID-KEY"):
            self.status = "hata: " + str((m.get("payload") or {}).get("msg", t))
            log.warning("Eşleşme sunucusu: %s", m)

    async def _on_offer(self, src: str, p: dict) -> None:
        if not src or "sdp" not in p:
            return
        pc = RTCPeerConnection(RTCConfiguration(iceServers=[
            RTCIceServer(urls=["stun:stun.l.google.com:19302", "stun:stun.cloudflare.com:3478"]),
            RTCIceServer(urls=["turn:openrelay.metered.ca:80", "turn:openrelay.metered.ca:443?transport=tcp"],
                         username="openrelayproject", credential="openrelayproject")]))
        link = RtcLink(pc)
        self.links.add(link)
        hub = self.hub
        cid, name = p.get("id", ""), p.get("name", "Telefon")

        @pc.on("datachannel")
        def on_dc(ch):
            if ch.label == "pad":
                link.pad = ch

                @ch.on("message")
                def _m(msg):
                    if isinstance(msg, (bytes, bytearray)):
                        hub.on_binary(link, msg)
            else:
                link.ctl = ch

                @ch.on("message")
                def _c(msg):
                    if isinstance(msg, str):
                        try:
                            if json.loads(msg).get("t") == "hello":
                                if hub.attach(cid, name, link) is None:
                                    link.close()
                                return
                        except Exception:
                            pass
                        hub.on_text(link, msg)

        @pc.on("connectionstatechange")
        async def on_state():
            if pc.connectionState == "connected":
                log.info("WebRTC bağlandı: %s", name)
            if pc.connectionState == "failed":
                log.warning("Doğrudan bağlantı kurulamadı (%s). Telefon ve PC aynı Wi-Fi'da mı? Güvenlik duvarı?", name)
            if pc.connectionState in ("failed", "closed"):
                hub.detach(link)
                self.links.discard(link)
                if not link.closed:
                    link.closed = True
                    await pc.close()

        log.info("Bağlantı isteği: %s", name)
        t0 = time.monotonic()
        try:
            sdp = await resolve_mdns_candidates(p["sdp"])
            await pc.setRemoteDescription(RTCSessionDescription(sdp=sdp, type="offer"))
            await pc.setLocalDescription(await pc.createAnswer())
            await self.send("ANSWER", src, {"sdp": pc.localDescription.sdp,
                                            "lan": f"http://{lan_ip()}:{PORT}/#pc={self.hub.cfg['code']}"})
            kinds = sorted(set(re.findall(r" typ (\w+)", pc.localDescription.sdp)))
            log.info("Aday türleri (PC): %s · telefon: %s", ",".join(kinds), ",".join(sorted(set(re.findall(r" typ (\w+)", p["sdp"])))))
            log.info("Cevap gönderildi (%.0f ms), doğrudan bağlantı kuruluyor…", (time.monotonic() - t0) * 1000)
        except Exception as e:
            log.error("WebRTC teklif işlenemedi: %s: %s", type(e).__name__, e)
            try:
                await self.send("ANSWER", src, {"error": f"Bilgisayar bağlantıyı kuramadı ({type(e).__name__})"})
            except Exception:
                pass
            self.links.discard(link)
            await pc.close()

# --------------------------------------------------------------------------- HTTP sunucusu

sys.path.insert(0, str(ROOT))
from telemetry import Telemetry  # noqa: E402
TELE = None


class App:
    def __init__(self):
        self.cfg = load_cfg()
        self.hub = Hub(self.cfg)
        global TELE
        TELE = Telemetry(self.hub, ROOT / "plugins" / "scs-telemetry.dll")
        round_window_corners()
        self.sig = Signaling(self.hub)
        self.stop = asyncio.Event()
        self.ip = lan_ip()

    def lan_url(self) -> str:
        return f"http://{self.ip}:{PORT}/#pc={self.cfg['code']}"

    def web_url(self) -> str:
        return self.cfg["web_url"].rstrip("/") + "/#pc=" + self.cfg["code"]

    def panel_state(self, with_logs: bool = False) -> dict:
        st = self._panel_state()
        if with_logs:
            st["logs"] = RING.items
        st["log_rev"] = RING.rev
        return st

    def _panel_state(self) -> dict:
        return {"t": "state", "v": VERSION, "ip": self.ip, "port": PORT, "code": self.cfg["code"], "pad_type": self.cfg["pad_type"],
                "web_url": self.cfg["web_url"], "pair_url": self.web_url(), "lan_url": self.lan_url(),
                "sig": self.sig.status, "pack": PACK.status, "mouse_ev": getattr(MOUSE, "count", 0), "vg_ok": vg is not None, "vg_err": VG_ERR, "rtc_err": RTC_ERR,
                "tele": TELE.info() if TELE else None,
                "vjoy": self.vjoy_state(), "wheel_backend": self.cfg.get("wheel_backend", "auto"),
                "sessions": sorted((s.info() for s in self.hub.sessions.values()), key=lambda x: x["slot"])}

    def vjoy_state(self) -> dict:
        now = time.monotonic()
        if now - getattr(self, "_vj_t", 0) > 3:
            self._vj_t = now
            try:
                rep = vjoy().device_report(1) if vjoy().ok else {"ok": False, "why": vjoy().error}
            except Exception as e:
                rep = {"ok": False, "why": str(e)}
            rep["installed"] = vjoy_dir() is not None
            rep["win"] = os.name == "nt"
            self._vj = rep
        r = dict(self._vj)
        r["msg"] = getattr(self, "vjoy_msg", "")
        return r

    def _vj_notify(self, msg: str) -> None:
        self.vjoy_msg = msg
        self._vj_t = 0

    # -- yönlendirmeler
    async def h_env(self, req):
        return web.Response(text="window.PCR_LAN = true;", content_type="application/javascript",
                            headers={"Cache-Control": "no-store"})

    async def h_winshow(self, req):
        """Başlatıcı penceresini öne getir (ikinci açılış)."""
        if WIN_HOOK:
            import threading
            threading.Thread(target=WIN_HOOK, daemon=True).start()   # pencere işlemleri sunucuyu asla bekletmesin
            return web.Response(text="ok")
        raise web.HTTPNotFound()

    async def h_packlogo(self, req):
        """Panel: telefondaki direksiyonun göbek logosu (tema paketinden)."""
        v = PACK.manifest.get(req.match_info["key"]) if PACK else None
        f = PACK.dir / v["file"] if v else None
        if not f or not f.exists():
            raise web.HTTPNotFound()
        return web.FileResponse(f, headers={"Cache-Control": "max-age=3600"})

    async def h_index(self, req):
        return serve_file(WEB / "index.html", "no-store")

    async def h_panel(self, req):
        if not _is_local(req):
            raise web.HTTPForbidden(text="Panel yalnızca bu bilgisayardan açılabilir")
        return serve_file(ROOT / "panel.html", "no-store")

    async def h_ws(self, req):
        ws = web.WebSocketResponse(max_msg_size=8192, compress=False, heartbeat=10)
        await ws.prepare(req)
        sock = req.transport.get_extra_info("socket") if req.transport else None
        if sock is not None:
            try:
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            except OSError:
                pass
        link = WsLink(ws)
        try:
            async for msg in ws:
                if msg.type == WSMsgType.BINARY:
                    self.hub.on_binary(link, msg.data)
                elif msg.type == WSMsgType.TEXT:
                    try:
                        m = json.loads(msg.data)
                    except Exception:
                        continue
                    if m.get("t") == "hello":
                        if str(m.get("code", "")).upper() != self.cfg["code"]:
                            await ws.send_str(json.dumps({"t": "reject", "reason": "Kod hatalı. Paneldeki QR kodu okutun."}))
                            break
                        if self.hub.attach(m.get("id", ""), m.get("name", "Telefon"), link) is None:
                            break
                    else:
                        self.hub.on_text(link, msg.data)
        finally:
            self.hub.detach(link)
        return ws

    async def h_panel_ws(self, req):
        if not _is_local(req):
            raise web.HTTPForbidden()
        ws = web.WebSocketResponse(heartbeat=10)
        await ws.prepare(req)

        async def pusher():
            rev = -1
            while not ws.closed:
                try:
                    with_logs = RING.rev != rev
                    rev = RING.rev
                    await ws.send_str(json.dumps(self.panel_state(with_logs)))
                except Exception:
                    return
                await asyncio.sleep(1 / 20)
        task = asyncio.ensure_future(pusher())
        try:
            async for msg in ws:
                if msg.type != WSMsgType.TEXT:
                    continue
                m = json.loads(msg.data)
                t = m.get("t")
                if t == "pad_type" and m.get("v") in ("x360", "ds4"):
                    self.cfg["pad_type"] = m["v"]
                    save_cfg(self.cfg)
                    self.hub.rebuild_pads()
                elif t == "web_url" and str(m.get("v", "")).startswith("http"):
                    self.cfg["web_url"] = str(m["v"]).strip()
                    save_cfg(self.cfg)
                elif t == "new_code":
                    self.cfg["code"] = new_code()
                    save_cfg(self.cfg)
                    for s in list(self.hub.sessions.values()):
                        self.hub.remove(s)
                    await self.sig.restart()
                elif t == "kick":
                    s = self.hub.sessions.get(m.get("id"))
                    if s:
                        self.hub.remove(s)
                elif t == "install_vjoy":
                    if not getattr(self, "_vj_busy", False):
                        self._vj_busy = True

                        async def _inst():
                            try:
                                await install_vjoy(self._vj_notify)
                            finally:
                                self._vj_busy = False
                        asyncio.ensure_future(_inst())
                elif t == "wheel_backend" and m.get("v") in ("auto", "x360"):
                    self.cfg["wheel_backend"] = m["v"]
                    save_cfg(self.cfg)
                elif t == "test_rumble":
                    s = self.hub.sessions.get(m.get("id"))
                    if s:
                        asyncio.ensure_future(self.hub.test_rumble(s))
                elif t == "quit":
                    self.stop.set()
        finally:
            task.cancel()
        return ws

    async def run(self, open_panel: bool) -> None:
        self.hub.loop = asyncio.get_running_loop()
        @web.middleware
        async def nocache(request, handler):
            resp = await handler(request)
            # telefon her açılışta güncel dosyaları alsın (Safari eski sürümü önbellekte tutmasın)
            resp.headers.setdefault("Cache-Control", "no-cache")
            return resp

        app = web.Application(middlewares=[nocache])
        app.router.add_get("/", self.h_index)
        app.router.add_get("/index.html", self.h_index)
        app.router.add_get("/env.js", self.h_env)
        app.router.add_get("/panel", self.h_panel)
        app.router.add_get("/ws", self.h_ws)
        app.router.add_get("/panel-ws", self.h_panel_ws)
        app.router.add_get("/packlogo/{key}", self.h_packlogo)
        app.router.add_get("/winshow", self.h_winshow)
        app.router.add_get("/assets/{path:.+}", lambda r: serve_dir(ROOT / "assets", r.match_info["path"]))
        app.router.add_get("/{path:.+}", lambda r: serve_dir(WEB, r.match_info["path"]))
        runner = web.AppRunner(app, access_log=None)
        await runner.setup()
        await web.TCPSite(runner, "0.0.0.0", PORT).start()

        tasks = [asyncio.ensure_future(self.sig.run()), asyncio.ensure_future(self.hub.janitor()), asyncio.ensure_future(PACK.ensure()), asyncio.ensure_future(TELE.run())]
        panel = f"http://127.0.0.1:{PORT}/panel"
        banner(self, panel)
        if open_panel:
            open_app_window(panel)
        try:
            await self.stop.wait()
        finally:
            for t in tasks:
                t.cancel()
            for s in list(self.hub.sessions.values()):
                self.hub.remove(s)
            for l in list(self.sig.links):
                l.close()
            await runner.cleanup()


def _is_local(req) -> bool:
    return req.remote in ("127.0.0.1", "::1", "localhost")


def banner(app: App, panel: str) -> None:
    line = "=" * 62
    print(f"\n{line}\n  TACTPAD · PC REMOTE v{VERSION}  —  telefonunuz artık bir oyun kolu\n{line}")
    print(f"  Bağlantı kodu      : {app.cfg['code']}")
    print(f"  Telefonda aç       : {app.web_url()}")
    print(f"  Wi-Fi doğrudan     : {app.lan_url()}")
    print(f"  Yönetim paneli     : {panel}")
    print(f"  Sanal kol sürücüsü : {'HAZIR' if vg else 'YOK -> ' + str(VG_ERR)}")
    print(f"{line}\n  Kapatmak için bu pencerede Ctrl+C veya paneldeki 'Kapat'.\n")


# ---------------------------------------------------------------- dosya sunumu
# Windows'ta aiohttp'nin dosya akıtması (sendfile yedeği) bazı dosyaları telefona BOZUK ulaştırıyordu
# (Safari: "SyntaxError ... app.js"). Dosyalar tek parça okunur, tür ve UTF-8 kodlaması açıkça bildirilir.
_CT = {".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".json": "application/json",
       ".svg": "image/svg+xml", ".webmanifest": "application/manifest+json", ".txt": "text/plain",
       ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".ico": "image/x-icon",
       ".woff2": "font/woff2", ".mp3": "audio/mpeg", ".wav": "audio/wav"}


def serve_file(f: Path, cache: str = "no-cache"):
    try:
        data = f.read_bytes()
    except OSError:
        raise web.HTTPNotFound()
    ct = _CT.get(f.suffix.lower(), "application/octet-stream")
    if ct.startswith("text/") or ct.endswith(("javascript", "json", "xml")):
        ct += "; charset=utf-8"
    return web.Response(body=data, headers={"Content-Type": ct, "Cache-Control": cache, "X-Content-Type-Options": "nosniff"})


async def serve_dir(base: Path, rel: str):
    base = base.resolve()
    f = (base / rel).resolve()
    if base not in f.parents or not f.is_file():         # klasör dışına çıkılamaz
        raise web.HTTPNotFound()
    return serve_file(f)


def round_window_corners() -> None:
    """Windows 11: panel penceresinin köşelerini yuvarlat (DWM). Pencere açılıp kapandıkça arka planda yeniden uygular."""
    if os.name != "nt":
        return
    import ctypes
    import threading
    from ctypes import wintypes

    def worker():
        try:
            u32, dwm = ctypes.windll.user32, ctypes.windll.dwmapi
        except Exception:
            return
        done: set[int] = set()
        PROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def cb(hwnd, _):
            n = u32.GetWindowTextLengthW(hwnd)
            if n and hwnd not in done and u32.IsWindowVisible(hwnd):
                buf = ctypes.create_unicode_buffer(n + 1)
                u32.GetWindowTextW(hwnd, buf, n + 1)
                if buf.value.startswith("TactPad"):
                    pref = ctypes.c_int(2)                  # DWMWCP_ROUND
                    dwm.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(pref), 4)   # DWMWA_WINDOW_CORNER_PREFERENCE
                    dark = ctypes.c_int(1)                  # koyu başlık çubuğu
                    dwm.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark), 4)
                    cap = ctypes.c_int(0x00140A04)          # başlık rengi (koyu lacivert, BGR)
                    dwm.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(cap), 4)
                    done.add(hwnd)
            return True
        proc = PROC(cb)
        while True:
            try:
                u32.EnumWindows(proc, 0)
            except Exception:
                return
            time.sleep(2)
    threading.Thread(target=worker, daemon=True).start()


def open_app_window(url: str) -> None:
    """Paneli adres çubuksuz ayrı bir uygulama penceresi olarak aç (Edge/Chrome --app)."""
    if os.name == "nt":
        cands = [r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe",
                 r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe",
                 r"%ProgramFiles%\Google\Chrome\Application\chrome.exe",
                 r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe",
                 r"%LocalAppData%\Google\Chrome\Application\chrome.exe"]
        for c in cands:
            p = os.path.expandvars(c)
            if os.path.exists(p):
                try:
                    subprocess.Popen([p, f"--app={url}", "--window-size=1600,900", "--start-maximized"])
                    return
                except Exception:
                    pass
    try:
        webbrowser.open(url)
    except Exception:
        pass


def setup_runtime(log_file: str | None = None) -> None:
    """Günlük, Windows zamanlayıcı çözünürlüğü ve olay döngüsü politikası (başlatıcı da bunu çağırır)."""
    kw = {"filename": log_file, "encoding": "utf-8"} if log_file else {}
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S", **kw)
    if RING not in log.handlers:
        log.addHandler(RING)
    logging.getLogger("aioice").setLevel(logging.WARNING)
    logging.getLogger("aiortc").setLevel(logging.WARNING)
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.winmm.timeBeginPeriod(1)
        except Exception:
            pass
        try:
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        except Exception:
            pass


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
    log.addHandler(RING)
    logging.getLogger("aioice").setLevel(logging.WARNING)
    logging.getLogger("aiortc").setLevel(logging.WARNING)
    if os.name == "nt":
        try:  # Windows zamanlayıcı çözünürlüğünü 1 ms'ye indir (daha düşük gecikme)
            import ctypes
            ctypes.windll.winmm.timeBeginPeriod(1)
        except Exception:
            pass
        try:
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())  # aiortc ile en uyumlu
        except Exception:
            pass
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    open_panel = "--no-panel" not in sys.argv
    try:
        asyncio.run(App().run(open_panel))
    except KeyboardInterrupt:
        pass
    print("TactPad kapatıldı.")


if __name__ == "__main__":
    main()
