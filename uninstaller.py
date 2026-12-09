"""
Uninstaller GUI for Ajazz Mouse Battery Monitor.
Stops running monitor, removes startup/uninstall registry entries, removes Start Menu shortcut,
and schedules self-deletion of %LOCALAPPDATA%\\AjazzBatteryMonitor.
"""

import os
import subprocess
import tkinter as tk
from tkinter import messagebox
import winreg

import psutil

APP_NAME = "Ajazz Mouse Battery Monitor"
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


def remove_registry_entries():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            for val_name in (APP_NAME, "AjazzBatteryMonitor"):
                try:
                    winreg.DeleteValue(key, val_name)
                except FileNotFoundError:
                    pass
    except FileNotFoundError:
        pass

    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, REG_UNINSTALL_KEY)
    except FileNotFoundError:
        pass


def remove_shortcuts():
    if os.path.exists(START_MENU_LNK):
        try:
            os.remove(START_MENU_LNK)
        except OSError:
            pass


def schedule_install_dir_removal():
    if os.path.isdir(INSTALL_DIR):
        cmd = f'ping 127.0.0.1 -n 3 > nul & rmdir /s /q "{INSTALL_DIR}"'
        subprocess.Popen(
            ["cmd.exe", "/c", cmd],
            creationflags=subprocess.CREATE_NO_WINDOW,
            close_fds=True,
        )


def main():
    root = tk.Tk()
    root.withdraw()
    confirm = messagebox.askyesno(
        f"Desinstalar {APP_NAME}",
        f"Deseja remover o {APP_NAME} do seu computador?\n\n"
        "Isso encerrará o monitor, removerá a inicialização automática e apagará os arquivos instalados.",
    )
    if not confirm:
        root.destroy()
        return

    try:
        stop_running_instances()
        remove_registry_entries()
        remove_shortcuts()
        schedule_install_dir_removal()
        messagebox.showinfo(
            f"Desinstalar {APP_NAME}",
            f"{APP_NAME} foi desinstalado com sucesso.",
        )
    except Exception as e:
        messagebox.showerror("Erro na desinstalação", f"Ocorreu um erro:\n{e}")
    finally:
        root.destroy()


if __name__ == "__main__":
    main()
