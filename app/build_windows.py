"""Builds dist/N64RA-Bridge-windows.zip: "N64RA Bridge\\N64RA Bridge.exe" and
its files (Python included), with PyInstaller. Run on Windows, from anywhere:

    py -m pip install pyinstaller pyserial pillow
    py app\\build_windows.py

The bridge is inside the same .exe: the window starts it as
"N64RA Bridge.exe --bridge ...", so one program asks for network access.
"""
import os
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD = os.path.join(HERE, "build")
DIST = os.path.join(HERE, "dist")
NAME = "N64RA Bridge"
VERSION = os.environ.get("N64RA_VERSION", "1.0").lstrip("v")


def version_file(path):
    nums = (VERSION.split(".") + ["0", "0", "0"])[:4]
    t = ", ".join(str(int(n)) if n.isdigit() else "0" for n in nums)
    open(path, "w", encoding="utf-8").write(f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers=({t}), prodvers=({t})),
  kids=[StringFileInfo([StringTable('040904B0', [
    StringStruct('FileDescription', 'N64RA Bridge: RetroAchievements on a real N64 through a SummerCart64'),
    StringStruct('ProductName', 'N64RA Bridge'),
    StringStruct('FileVersion', '{VERSION}'),
    StringStruct('ProductVersion', '{VERSION}'),
    StringStruct('OriginalFilename', 'N64RA Bridge.exe')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])])
""")


def main():
    from PIL import Image
    shutil.rmtree(BUILD, ignore_errors=True)
    os.makedirs(BUILD)
    os.makedirs(DIST, exist_ok=True)
    ico = os.path.join(BUILD, "icon.ico")
    Image.open(os.path.join(HERE, "icon.png")).save(
        ico, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    ver = os.path.join(BUILD, "version.txt")
    version_file(ver)
    sep = ";" if os.name == "nt" else ":"
    subprocess.check_call([
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed",
        "--name", NAME, "--icon", ico, "--version-file", ver,
        "--distpath", os.path.join(BUILD, "dist"), "--workpath", os.path.join(BUILD, "work"),
        "--specpath", BUILD,
        "--paths", os.path.join(ROOT, "bridge"),
        "--hidden-import", "n64ra_bridge", "--hidden-import", "serial.tools.list_ports",
        "--add-data", os.path.join(HERE, "icon.png") + sep + ".",
        os.path.join(HERE, "n64ra_gui.pyw")])
    app = os.path.join(BUILD, "dist", NAME)
    out = os.path.join(DIST, "N64RA-Bridge-windows.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for d, _, files in os.walk(app):
            for f in files:
                p = os.path.join(d, f)
                z.write(p, os.path.join(NAME, os.path.relpath(p, app)))
        z.write(os.path.join(HERE, "windows", "READ ME.txt"), "READ ME.txt")
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
