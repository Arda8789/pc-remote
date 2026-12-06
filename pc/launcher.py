"""TactPad · PC Remote — Windows başlatıcısı (TactPad.exe).

Görevleri:
1. Tek kopya: uygulama zaten açıksa yalnızca pencereyi öne getirir.
2. Güncelleme: her açılışta GitHub'daki sürümü kontrol eder.
   - Yalnızca uygulama kodu değiştiyse: kodu indirip uygular (ilerleme çubuklu küçük pencere), sonra açılır.
   - Çalışma ortamı değiştiyse (yeni Python paketi vb.): yeni kurulum dosyasını indirip sessizce kurar.
3. Uygulamayı arka planda çalıştırır; sistem tepsisinde simge gösterir (sağ tık: Open / Exit).
   Exit her şeyi kapatır: bağlantılar kopar, sanal kol/direksiyon kaldırılır, simge kaybolur.

Uygulama kodu: %LOCALAPPDATA%\\TactPad\\app (pc/ + web/); ayarlar ve tema paketi güncellemede korunur.
"""
import io
import json
import os
import shutil
import socket
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile
from pathlib import Path

REPO = "Arda8789/pc-remote"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/"
ZIP = f"https://codeload.github.com/{REPO}/zip/refs/heads/main"
SETUP = f"https://github.com/{REPO}/releases/latest/download/TactPad-Setup.exe"
PORT = 8777
NAME = "TactPad - PC Remote"

FROZEN = getattr(sys, "frozen", False)
BUNDLE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
SRC = BUNDLE / "appsrc" if FROZEN else Path(__file__).resolve().parent.parent      # ilk kopya
HOME = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "TactPad"
APP = HOME / "app"
KEEP = {"config.json", "themepack", "plugins", ".venv", "__pycache__"}

# Windows'ta konsolsuz çalışırken print/log hatası olmasın
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")
os.environ.setdefault("VGAMEPAD_SKIP_VIGEMBUS_INSTALL", "true")   # sürücüyü kurulum dosyası kurar

if False:  # noqa — PyInstaller'ın uygulamanın tüm bağımlılıklarını pakete alması için
    import aiohttp, aiortc, PIL, vgamepad  # noqa: F401,E401
    import pystray  # noqa: F401


def vtuple(v: str):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except Exception:
        return (0,)


def read_json(p: Path) -> dict:
    try:
        return json.loads(p.read_text("utf-8"))
    except Exception:
        return {}


def running() -> bool:
    try:
        with socket.create_connection(("127.0.0.1", PORT), timeout=.4):
            return True
    except OSError:
        return False


def open_window():
    url = f"http://127.0.0.1:{PORT}/panel"
    if os.name == "nt":
        for c in (r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe", r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe",
                  r"%ProgramFiles%\Google\Chrome\Application\chrome.exe", r"%LocalAppData%\Google\Chrome\Application\chrome.exe"):
            p = os.path.expandvars(c)
            if os.path.exists(p):
                import subprocess
                subprocess.Popen([p, f"--app={url}", "--start-maximized", "--window-size=1600,900"])
                return
    import webbrowser
    webbrowser.open(url)


def copy_tree(src: Path, dst: Path):
    for item in src.iterdir():
        if item.name in KEEP:
            if not (dst / item.name).exists() and item.name in ("plugins",):
                shutil.copytree(item, dst / item.name)
            continue
        t = dst / item.name
        if item.is_dir():
            t.mkdir(parents=True, exist_ok=True)
            copy_tree(item, t)
        else:
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, t)


def ensure_app():
    """İlk açılış: paketteki uygulama kopyasını yerel klasöre çıkar; telemetri eklentisini yerleştir."""
    for sub in ("pc", "web"):
        if not (APP / sub).exists():
            shutil.copytree(SRC / sub, APP / sub, ignore=shutil.ignore_patterns("config.json", "themepack", ".venv", "__pycache__"))
    plug = SRC / "pc" / "plugins" / "scs-telemetry.dll"
    if plug.exists():
        (APP / "pc" / "plugins").mkdir(parents=True, exist_ok=True)
        dst = APP / "pc" / "plugins" / "scs-telemetry.dll"
        if not dst.exists() or dst.stat().st_size != plug.stat().st_size:
            shutil.copy2(plug, dst)


# ------------------------------------------------------------------ güncelleme penceresi
class Splash:
    """Küçük, kenarlıksız güncelleme penceresi (tkinter)."""

    def __init__(self):
        import tkinter as tk
        from tkinter import ttk
        self.tk = tk
        r = self.root = tk.Tk()
        r.overrideredirect(True)
        r.configure(bg="#0b0d1f")
        w, h = 440, 170
        r.geometry(f"{w}x{h}+{(r.winfo_screenwidth() - w) // 2}+{(r.winfo_screenheight() - h) // 2}")
        r.attributes("-topmost", True)
        try:
            r.iconbitmap(str(BUNDLE / "tactpad.ico"))
        except Exception:
            pass
        tk.Label(r, text="TACTPAD", fg="#b9c4ff", bg="#0b0d1f", font=("Segoe UI", 18, "bold")).pack(pady=(22, 0))
        tk.Label(r, text="PC Remote", fg="#7c86b8", bg="#0b0d1f", font=("Segoe UI", 9)).pack()
        self.msg = tk.Label(r, text="Güncellemeler kontrol ediliyor…", fg="#e6e9ff", bg="#0b0d1f", font=("Segoe UI", 10))
        self.msg.pack(pady=(14, 6))
        st = ttk.Style(r)
        try:
            st.theme_use("clam")
        except Exception:
            pass
        st.configure("T.Horizontal.TProgressbar", troughcolor="#1b1f3a", background="#7c9cff", bordercolor="#0b0d1f", lightcolor="#a5b8ff", darkcolor="#5f7cff")
        self.bar = ttk.Progressbar(r, style="T.Horizontal.TProgressbar", length=360, mode="determinate", maximum=100)
        self.bar.pack()
        self.pct = tk.Label(r, text="", fg="#7c86b8", bg="#0b0d1f", font=("Segoe UI", 8))
        self.pct.pack(pady=(4, 0))
        self._q = []

    def set(self, text=None, pct=None):
        self._q.append((text, pct))

    def _pump(self):
        while self._q:
            t, p = self._q.pop(0)
            if t is not None:
                self.msg.config(text=t)
            if p is not None:
                self.bar.config(value=p)
                self.pct.config(text=f"%{int(p)}")
        self.root.after(50, self._pump)

    def run(self, work):
        """work(splash) arka planda çalışır; bitince pencere kapanır."""
        done = {}

        def bg():
            try:
                done["r"] = work(self)
            except Exception as e:
                done["e"] = e
            finally:
                self.root.after(250, self.root.destroy)
        threading.Thread(target=bg, daemon=True).start()
        self._pump()
        self.root.mainloop()
        return done.get("r")


def download(url, sp, label, timeout=30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "TactPad-Updater"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        total = int(r.headers.get("Content-Length") or 0)
        buf, got = io.BytesIO(), 0
        while True:
            chunk = r.read(64 * 1024)
            if not chunk:
                break
            buf.write(chunk)
            got += len(chunk)
            if total:
                sp.set(label, got * 100 / total)
            else:
                sp.set(f"{label} ({got // 1024} KB)", min(95, got / 1024 / 60))
        return buf.getvalue()


def update(sp) -> str:
    """'ok' | 'installer' (yeni kurulum başlatıldı) | 'offline'"""
    local = read_json(APP / "web" / "version.json")
    bundled = read_json(SRC / "web" / "version.json")
    runtime = int(bundled.get("runtime", 1))
    try:
        req = urllib.request.Request(RAW + "web/version.json?ts=" + str(int(time.time())), headers={"User-Agent": "TactPad-Updater", "Cache-Control": "no-cache"})
        with urllib.request.urlopen(req, timeout=5) as r:
            remote = json.loads(r.read().decode("utf-8"))
    except Exception:
        sp.set("Çevrimdışı · mevcut sürüm açılıyor", 100)
        time.sleep(.6)
        return "offline"
    if int(remote.get("runtime", 1)) > runtime and FROZEN:
        sp.set("Yeni sürüm indiriliyor…", 0)
        data = download(SETUP, sp, "Yeni sürüm indiriliyor…", timeout=120)
        exe = Path(tempfile.gettempdir()) / "TactPad-Setup.exe"
        exe.write_bytes(data)
        sp.set("Kuruluyor… (TactPad birazdan yeniden açılacak)", 100)
        import subprocess
        subprocess.Popen([str(exe), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"], close_fds=True)
        return "installer"
    if vtuple(remote.get("v", "0")) > vtuple(local.get("v", "0")):
        lbl = f"Güncelleme indiriliyor · v{remote.get('v')}"
        sp.set(lbl, 0)
        data = download(ZIP, sp, lbl)
        sp.set("Güncelleme uygulanıyor…", 97)
        with zipfile.ZipFile(io.BytesIO(data)) as z, tempfile.TemporaryDirectory() as td:
            z.extractall(td)
            root = next(Path(td).iterdir())
            for sub in ("pc", "web"):
                if (root / sub).exists():
                    (APP / sub).mkdir(parents=True, exist_ok=True)
                    copy_tree(root / sub, APP / sub)
        sp.set(f"Güncel · v{remote.get('v')}", 100)
        time.sleep(.4)
    else:
        sp.set(f"Güncel · v{local.get('v', '?')}", 100)
        time.sleep(.3)
    return "ok"


# ------------------------------------------------------------------ uygulama + tepsi
def run_app():
    sys.path.insert(0, str(APP / "pc"))
    os.chdir(APP / "pc")
    import asyncio
    import pcremote  # uygulamanın güncel kopyası (APP/pc)
    if hasattr(pcremote, "setup_runtime"):
        pcremote.setup_runtime(str(HOME / "tactpad.log"))
    else:
        import logging
        logging.basicConfig(filename=str(HOME / "tactpad.log"), level=logging.INFO, format="%(asctime)s  %(message)s")
    app = pcremote.App()
    state = {"loop": None}

    def serve():
        loop = asyncio.new_event_loop()
        state["loop"] = loop
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(app.run(True))
        finally:
            loop.close()
    th = threading.Thread(target=serve, daemon=True)
    th.start()

    import pystray
    from PIL import Image

    def on_open(icon, item):
        open_window()

    def on_exit(icon, item):
        icon.visible = False
        lp = state["loop"]
        if lp and lp.is_running():
            lp.call_soon_threadsafe(app.stop.set)
        th.join(timeout=6)
        icon.stop()

    img = Image.open(BUNDLE / "tactpad.ico") if (BUNDLE / "tactpad.ico").exists() else Image.new("RGBA", (64, 64), "#7c9cff")
    icon = pystray.Icon("TactPad", img, NAME, menu=pystray.Menu(
        pystray.MenuItem("Open", on_open, default=True),
        pystray.MenuItem("Exit", on_exit)))

    def watch():                       # paneldeki "Çıkış" ile kapanırsa simge de gitsin
        th.join()
        try:
            icon.stop()
        except Exception:
            pass
    threading.Thread(target=watch, daemon=True).start()
    icon.run()
    os._exit(0)                        # arka planda hiçbir şey kalmasın


def selftest():
    """CI: paketlenmiş exe'nin uygulamayı ve tüm bağımlılıkları yükleyebildiğini doğrular."""
    out = Path(os.environ["TACTPAD_SELFTEST"])
    res = []
    try:
        ensure_app()
        sys.path.insert(0, str(APP / "pc"))
        for m in ("pcremote", "telemetry", "aiohttp", "aiortc", "av", "PIL", "pystray", "tkinter"):
            try:
                __import__(m); res.append(f"OK {m}")
            except Exception as e:
                res.append(f"FAIL {m}: {type(e).__name__}: {e}")
        import pcremote
        app = pcremote.App()
        res.append(f"OK App v{pcremote.VERSION}")
        res.append("OK plugin" if (APP / "pc" / "plugins" / "scs-telemetry.dll").exists() else "WARN plugin yok")
    except Exception as e:
        res.append(f"FAIL genel: {type(e).__name__}: {e}")
    out.write_text("\n".join(res), "utf-8")


def main():
    if os.environ.get("TACTPAD_SELFTEST"):
        return selftest()
    HOME.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.CreateMutexW(None, False, "TactPadPCRemote")   # kurulum dosyası açık uygulamayı tanır
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TactPad.PCRemote")
        except Exception:
            pass
    if running():                      # zaten açık: pencereyi getir
        open_window()
        return
    ensure_app()
    try:
        res = Splash().run(update)
    except Exception:
        res = "ok"
    if res == "installer":
        return
    ensure_app()
    run_app()


if __name__ == "__main__":
    main()
