"""
create_shortcut.py - Masaüstüne PyQR kısayolu oluşturma betiği
"""

import os
import sys
import win32com.client


def create_desktop_shortcut():
    desktop = os.path.join(os.environ["USERPROFILE"], "Desktop")
    shortcut_path = os.path.join(desktop, "PyQR.lnk")

    python_dir = os.path.dirname(sys.executable)
    pythonw_path = os.path.join(python_dir, "pythonw.exe")
    if not os.path.isfile(pythonw_path):
        pythonw_path = sys.executable

    pyqr_dir = os.path.dirname(os.path.abspath(__file__))
    main_py_path = os.path.join(pyqr_dir, "main.py")
    icon_path = os.path.join(pyqr_dir, "PyQR.ico")

    shell = win32com.client.Dispatch("WScript.Shell")
    shortcut = shell.CreateShortcut(shortcut_path)
    shortcut.TargetPath = pythonw_path
    shortcut.Arguments = f'"{main_py_path}"'
    shortcut.WorkingDirectory = pyqr_dir
    if os.path.isfile(icon_path):
        shortcut.IconLocation = f"{icon_path},0"
    shortcut.Description = "PyQR - QR Kod Oluşturucu"
    shortcut.Save()

    print(f"Kısayol başarıyla oluşturuldu: {shortcut_path}")
    print(f"Hedef: {pythonw_path} {shortcut.Arguments}")
    print(f"Çalışma Dizini: {pyqr_dir}")
    print(f"İkon: {icon_path}")


if __name__ == "__main__":
    create_desktop_shortcut()
