"""Render an illustrated SVG to a 2x PNG with headless Chrome.

Usage: python3 render.py picture.svg   ->  writes picture.png next to it
The SVG must set width and height in px on its root <svg> element.
__FONT_DIR__ in the SVG is replaced with this skill's bundled fonts folder.
Set CHROME to the browser binary if it isn't in a usual place.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

FONTS = Path(__file__).resolve().parent / "assets" / "fonts"
CANDIDATES = [
    os.environ.get("CHROME"),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome"),
    shutil.which("chromium"),
    shutil.which("chromium-browser"),
    shutil.which("chrome"),
]


def find_chrome():
    for c in CANDIDATES:
        if c and Path(c).exists():
            return c
    sys.exit("Chrome or Chromium not found; set CHROME to its path")


src = Path(sys.argv[1]).resolve()
text = src.read_text()
w = int(re.search(r'<svg[^>]*\bwidth="(\d+)', text).group(1))
h = int(re.search(r'<svg[^>]*\bheight="(\d+)', text).group(1))
out = src.with_suffix(".png")
# Render a filled-in copy beside the source so relative icon hrefs still resolve.
tmp = src.with_name(f".{src.stem}.render.svg")
tmp.write_text(text.replace("__FONT_DIR__", FONTS.as_uri()))
try:
    subprocess.run([find_chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=2", f"--window-size={w},{h}",
                    "--default-background-color=ffffffff",
                    f"--screenshot={out}", tmp.as_uri()],
                   check=True, capture_output=True)
finally:
    tmp.unlink(missing_ok=True)
print(out)
