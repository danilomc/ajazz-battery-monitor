"""
Build script for Ajazz Mouse Battery Monitor executables.
Generates assets/app_icon.ico and builds:
  - dist/AjazzBatteryMonitor.exe
  - dist/Desinstalar_AjazzBatteryMonitor.exe
  - dist/Instalar_AjazzBatteryMonitor.exe (bundles both EXEs above)
"""

import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
ICON_PATH = os.path.join(ASSETS_DIR, "app_icon.ico")
VERSION_FILE = os.path.join(ROOT_DIR, "version_info.txt")
DIST_DIR = os.path.join(ROOT_DIR, "dist")


def generate_icon():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(
        [8, 8, size - 8, size - 8],
        radius=48,
        fill=(22, 26, 33, 255),
        outline=(0, 215, 255, 255),
        width=8,
    )

    try:
        font = ImageFont.truetype("arialbd.ttf", 112)
    except Exception:
        font = ImageFont.load_default()
    draw.text((size // 2, size // 2 - 22), "100", font=font, fill=(0, 215, 255, 255), anchor="mm")

    bx0, by0, bx1, by1 = 44, size - 62, size - 54, size - 28
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=8, outline=(220, 220, 220, 230), width=5)
    draw.rectangle([bx1, by0 + 8, bx1 + 10, by1 - 8], fill=(220, 220, 220, 230))
    draw.rounded_rectangle([bx0 + 8, by0 + 8, bx1 - 8, by1 - 8], radius=4, fill=(0, 215, 255, 255))

    img.save(ICON_PATH, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (256, 256)])
    print(f"Ícone gerado em: {ICON_PATH}")


def run_pyinstaller(args):
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean"] + args
    print("Executando:", " ".join(cmd))
    subprocess.run(cmd, cwd=ROOT_DIR, check=True)


def main():
    generate_icon()

    run_pyinstaller([
        "--onefile",
        "--windowed",
        "--name", "AjazzBatteryMonitor",
        "--icon", ICON_PATH,
        "--version-file", VERSION_FILE,
        "ajazz_battery.pyw",
    ])

    run_pyinstaller([
        "--onefile",
        "--windowed",
        "--name", "Desinstalar_AjazzBatteryMonitor",
        "--icon", ICON_PATH,
        "uninstaller.py",
    ])

    monitor_exe = os.path.join(DIST_DIR, "AjazzBatteryMonitor.exe")
    uninst_exe = os.path.join(DIST_DIR, "Desinstalar_AjazzBatteryMonitor.exe")
    run_pyinstaller([
        "--onefile",
        "--windowed",
        "--name", "Instalar_AjazzBatteryMonitor",
        "--icon", ICON_PATH,
        "--add-data", f"{monitor_exe};.",
        "--add-data", f"{uninst_exe};.",
        "installer.py",
    ])

    print("\nBuild concluído! Executáveis em:", DIST_DIR)


if __name__ == "__main__":
    main()
