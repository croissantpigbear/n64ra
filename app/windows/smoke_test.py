"""Checks the Windows build on a Windows machine (GitHub Actions):
the bridge inside the .exe runs and its output reaches the window's pipe,
and the window opens; saves a screenshot of it.

usage: smoke_test.py "path\\to\\N64RA Bridge.exe" screenshot.png"""
import os
import subprocess
import sys
import time

exe, shot = sys.argv[1], sys.argv[2]
NO_WINDOW = 0x08000000
rom = os.path.join(os.environ.get("RUNNER_TEMP", "."), "fake.z64")
with open(rom, "wb") as f:
    f.write(b"\x80\x37\x12\x40" + bytes(0x1C) + b"N64RA SMOKE TEST    " + bytes(0x1000 - 0x34))

# 1. the bridge, as the window starts it
r = subprocess.run([exe, "--bridge", "--hash", rom], capture_output=True, text=True, timeout=120,
                   creationflags=NO_WINDOW)
print(r.stdout, r.stderr)
assert "RetroAchievements hash" in r.stdout, "no output from the bridge through the pipe"
assert "N64RA SMOKE TEST" in r.stdout

# 2. no SC64 plugged in: it says so, and stops
r = subprocess.run([exe, "--bridge", "--gui"], capture_output=True, text=True, timeout=120, creationflags=NO_WINDOW)
print(r.stdout, r.stderr)
assert "no SummerCart64 found" in (r.stdout + r.stderr), "the bridge did not report the missing SC64"

# 3. the window, started with the bridge running (it keeps looking for the SC64)
p = subprocess.Popen([exe, "--autostart"])
time.sleep(15)
assert p.poll() is None, f"the window closed by itself (code {p.returncode})"
from PIL import ImageGrab
ImageGrab.grab().save(shot)
subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
print("smoke test passed")
