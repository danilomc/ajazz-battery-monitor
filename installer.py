"""
Installer GUI for Ajazz Mouse Battery Monitor.
Installs AjazzBatteryMonitor.exe and Desinstalar_AjazzBatteryMonitor.exe into %LOCALAPPDATA%\\AjazzBatteryMonitor,
registers Startup & Uninstall entries, and optionally creates a Start Menu shortcut.
"""

import os
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk
import winreg

import psutil

APP_NAME = "Ajazz Mouse Battery Monitor"
APP_VERSION = "1.0.0"
PUBLISHER = "Danilo Moreira"
EXE_NAME = "AjazzBatteryMonitor.exe"
UNINSTALLER_NAME = "Desinstalar_AjazzBatteryMonitor.exe"
INSTALL_DIR = os.path.join(
    os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
    "AjazzBatteryMonitor",
)
REG_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
REG_UNINSTALL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\AjazzBatteryMonitor"
START_MENU_LNK = os.path.join(
    os.environ.get("APPDATA", os.path.expanduser("~")),
    "Microsoft",
    "Windows",
    "Start Menu",
    "Programs",
    "Ajazz Mouse Battery Monitor.lnk",
)


def get_bundled_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist")


def stop_running_instances():
    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            name = (p.info.get("name") or "").lower()
            cmd = " ".join(p.info.get("cmdline") or []).lower()
            if "ajazzbatterymonitor.exe" in name or "ajazz_battery.pyw" in cmd:
                p.terminate()
                try:
                    p.wait(timeout=3)
                except Exception:
                    p.kill()
        except Exception:
            pass


def create_shortcut(target_exe, shortcut_path, work_dir):
    ps_script = (
        '$ws = New-Object -ComObject WScript.Shell; '
        f'$sc = $ws.CreateShortcut("{shortcut_path}"); '
        f'$sc.TargetPath = "{target_exe}"; '
        f'$sc.WorkingDirectory = "{work_dir}"; '
        f'$sc.IconLocation = "{target_exe},0"; '
        '$sc.Save()'
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
        check=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )


def perform_install(enable_autostart, enable_shortcut, launch_now):
    bundled = get_bundled_dir()
    src_exe = os.path.join(bundled, EXE_NAME)
    src_uninst = os.path.join(bundled, UNINSTALLER_NAME)

    if not os.path.exists(src_exe) or not os.path.exists(src_uninst):
        raise FileNotFoundError(
            f"Arquivos de instalação não encontrados em:\n{bundled}\n"
            "Execute build.py antes de rodar o instalador."
        )

    stop_running_instances()
    os.makedirs(INSTALL_DIR, exist_ok=True)

    dst_exe = os.path.join(INSTALL_DIR, EXE_NAME)
    dst_uninst = os.path.join(INSTALL_DIR, UNINSTALLER_NAME)
    shutil.copy2(src_exe, dst_exe)
    shutil.copy2(src_uninst, dst_uninst)

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_RUN_KEY) as key:
        try:
            winreg.DeleteValue(key, "AjazzBatteryMonitor")
        except FileNotFoundError:
            pass
        if enable_autostart:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, f'"{dst_exe}"')
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_UNINSTALL_KEY) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, f"{dst_exe},0")
        winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'"{dst_uninst}"')
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, PUBLISHER)
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, APP_VERSION)
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, INSTALL_DIR)
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)

    if enable_shortcut:
        os.makedirs(os.path.dirname(START_MENU_LNK), exist_ok=True)
        create_shortcut(dst_exe, START_MENU_LNK, INSTALL_DIR)

    if launch_now:
        subprocess.Popen([dst_exe], cwd=INSTALL_DIR, close_fds=True)


def main():
    root = tk.Tk()
    root.title(f"Instalar {APP_NAME}")
    root.resizable(False, False)

    frame = ttk.Frame(root, padding=20)
    frame.pack(fill="both", expand=True)

    ttk.Label(
        frame,
        text=APP_NAME,
        font=("Segoe UI", 13, "bold"),
    ).pack(anchor="w")
    ttk.Label(
        frame,
        text=f"Instalação em: {INSTALL_DIR}",
        foreground="#555555",
    ).pack(anchor="w", pady=(2, 14))

    var_autostart = tk.BooleanVar(value=True)
    var_shortcut = tk.BooleanVar(value=True)
    var_launch = tk.BooleanVar(value=True)

    ttk.Checkbutton(
        frame,
        text="Iniciar com o Windows (Ajazz Mouse Battery Monitor)",
        variable=var_autostart,
    ).pack(anchor="w", pady=3)
    ttk.Checkbutton(
        frame,
        text="Criar atalho no Menu Iniciar",
        variable=var_shortcut,
    ).pack(anchor="w", pady=3)
    ttk.Checkbutton(
        frame,
        text="Iniciar o monitor após a instalação",
        variable=var_launch,
    ).pack(anchor="w", pady=3)

    btn_frame = ttk.Frame(frame)
    btn_frame.pack(fill="x", pady=(18, 0))

    def on_install():
        try:
            perform_install(var_autostart.get(), var_shortcut.get(), var_launch.get())
            messagebox.showinfo(
                "Instalação concluída",
                f"{APP_NAME} foi instalado com sucesso!\n\n"
                "Você pode gerenciar a inicialização no Gerenciador de Tarefas "
                "ou desinstalar pelo Painel de Controle / Configurações do Windows.",
            )
            root.destroy()
        except Exception as e:
            messagebox.showerror("Erro na instalação", f"Falha ao instalar:\n{e}")

    ttk.Button(btn_frame, text="Cancelar", command=root.destroy).pack(side="right", padx=(8, 0))
    ttk.Button(btn_frame, text="Instalar", command=on_install).pack(side="right")

    root.update_idletasks()
    w = root.winfo_width()
    h = root.winfo_height()
    x = (root.winfo_screenwidth() - w) // 2
    y = (root.winfo_screenheight() - h) // 2
    root.geometry(f"{w}x{h}+{x}+{y}")
    root.mainloop()


if __name__ == "__main__":
    main()
