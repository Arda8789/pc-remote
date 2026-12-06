# PyInstaller tarifi: TactPad.exe (konsolsuz) + uygulamanın ilk kopyası + telemetri eklentisi
# Çalıştırma (Windows, depo kökünden):  pyinstaller --noconfirm installer/tactpad.spec
import os
from PyInstaller.utils.hooks import collect_all

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))
datas, binaries, hidden = [], [], []
for pkg in ("aiortc", "aioice", "av", "pylibsrtp", "vgamepad", "pystray", "aiohttp", "google_crc32c", "ifaddr", "pyee", "dns", "webview", "clr_loader", "pythonnet"):
    try:
        d, b, h = collect_all(pkg)
        datas += d; binaries += b; hidden += h
    except Exception:
        pass

def tree(src, dst, skip=("__pycache__", ".venv", "themepack", "config.json")):
    out = []
    for base, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in skip]
        for f in files:
            if f in skip or f.endswith(".pyc"):
                continue
            full = os.path.join(base, f)
            rel = os.path.relpath(base, src)
            out.append((full, os.path.normpath(os.path.join(dst, rel))))
    return out

datas += tree(os.path.join(ROOT, "pc"), "appsrc/pc")
datas += tree(os.path.join(ROOT, "web"), "appsrc/web")
datas += [(os.path.join(ROOT, "installer", "tactpad.ico"), ".")]

a = Analysis([os.path.join(ROOT, "pc", "launcher.py")], pathex=[os.path.join(ROOT, "pc")], binaries=binaries, datas=datas,
             hiddenimports=hidden + ["pcremote", "telemetry", "tkinter", "tkinter.ttk", "PIL.Image", "pystray._win32",
                                     "winreg", "aiohttp.web", "aiortc.contrib.media", "clr", "webview.platforms.winforms", "webview.platforms.edgechromium"],
             excludes=["matplotlib", "numpy.tests", "scipy"], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="TactPad", console=False, icon=os.path.join(ROOT, "installer", "tactpad.ico"),
          version=None, uac_admin=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="TactPad")
