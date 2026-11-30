"""Windows-spezifische Helfer: dunkle Titelleiste, Fenster-Icon, Bildschirmprüfung, Autostart.

Lumen nutzt ein ganz normales Windows-Fenster. Dadurch funktionieren alle Windows-Funktionen:
an den Rand ziehen zum Andocken, an den oberen Rand ziehen für Vollbild, Snap-Layouts (Win + Pfeiltasten),
Größe am Rand ändern und Doppelklick auf die Titelleiste.
"""
from __future__ import annotations

import ctypes
import os
import sys
from ctypes import wintypes
from pathlib import Path

IS_WIN = os.name == "nt"
APP_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ICON = APP_DIR / "assets" / "lumen.ico"

DWMWA_USE_IMMERSIVE_DARK_MODE_OLD = 19
DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_WINDOW_CORNER_PREFERENCE = 33
DWMWA_BORDER_COLOR = 34
DWMWA_CAPTION_COLOR = 35
DWMWA_TEXT_COLOR = 36


def _colorref(hex_color: str) -> int:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return r | (g << 8) | (b << 16)


def find_hwnd(window, title: str):
    """Fenster-Handle über pywebview (WinForms) oder notfalls über den Fenstertitel."""
    if not IS_WIN:
        return None
    native = getattr(window, "native", None)
    if native is not None:
        try:
            handle = native.Handle
            for attr in ("ToInt64", "ToInt32"):
                if hasattr(handle, attr):
                    return int(getattr(handle, attr)())
            return int(str(handle))
        except Exception:
            pass
    try:
        hwnd = ctypes.windll.user32.FindWindowW(None, title)
        return hwnd or None
    except Exception:
        return None


def _set_attr(hwnd, attr, value: int) -> bool:
    val = ctypes.c_int(value)
    try:
        res = ctypes.windll.dwmapi.DwmSetWindowAttribute(wintypes.HWND(hwnd), ctypes.c_uint(attr),
                                                         ctypes.byref(val), ctypes.sizeof(val))
        return res == 0
    except Exception:
        return False


def style_titlebar(hwnd, caption="#0a0b10", text="#c9cdd8", border="#1a1d29"):
    """Dunkle Titelleiste in Lumen-Farben (Windows 11; unter Windows 10 nur der Dunkelmodus)."""
    if not IS_WIN or not hwnd:
        return
    if not _set_attr(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, 1):
        _set_attr(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE_OLD, 1)
    _set_attr(hwnd, DWMWA_CAPTION_COLOR, _colorref(caption))
    _set_attr(hwnd, DWMWA_TEXT_COLOR, _colorref(text))
    _set_attr(hwnd, DWMWA_BORDER_COLOR, _colorref(border))
    _set_attr(hwnd, DWMWA_WINDOW_CORNER_PREFERENCE, 2)  # runde Ecken
    try:  # Rahmen neu zeichnen lassen, damit die Farben sofort sichtbar sind
        SWP_NOSIZE, SWP_NOMOVE, SWP_NOZORDER, SWP_FRAMECHANGED = 0x1, 0x2, 0x4, 0x20
        ctypes.windll.user32.SetWindowPos(wintypes.HWND(hwnd), None, 0, 0, 0, 0,
                                          SWP_NOSIZE | SWP_NOMOVE | SWP_NOZORDER | SWP_FRAMECHANGED)
    except Exception:
        pass


def set_icon(hwnd, path: Path = ICON):
    if not IS_WIN or not hwnd or not path.is_file():
        return
    try:
        user32 = ctypes.windll.user32
        user32.LoadImageW.restype = wintypes.HANDLE
        IMAGE_ICON, LR_LOADFROMFILE = 1, 0x10
        WM_SETICON, ICON_SMALL, ICON_BIG = 0x80, 0, 1
        small = user32.LoadImageW(None, str(path), IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
        big = user32.LoadImageW(None, str(path), IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
        if small:
            user32.SendMessageW(wintypes.HWND(hwnd), WM_SETICON, ICON_SMALL, small)
        if big:
            user32.SendMessageW(wintypes.HWND(hwnd), WM_SETICON, ICON_BIG, big)
    except Exception:
        pass


def set_app_id(app_id: str = "Glegnar.Lumen"):
    """Eigene Taskleisten-Gruppe mit Lumen-Icon statt Python-Icon."""
    if not IS_WIN:
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ctypes.c_wchar_p(app_id))
    except Exception:
        pass


def point_visible(x, y) -> bool:
    """Liegt der Punkt auf einem angeschlossenen Bildschirm? (Schutz, falls ein Monitor abgesteckt wurde.)"""
    if not IS_WIN:
        return True
    try:
        pt = wintypes.POINT(int(x), int(y))
        return bool(ctypes.windll.user32.MonitorFromPoint(pt, 0))  # MONITOR_DEFAULTTONULL
    except Exception:
        return True


# --------------------------------------------------------------------------- Autostart
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "Lumen"


def _autostart_command():
    exe = Path(sys.executable)
    if getattr(sys, "frozen", False):
        return f'"{exe}" --minimized'
    if exe.name.lower() == "python.exe" and exe.with_name("pythonw.exe").exists():
        exe = exe.with_name("pythonw.exe")
    return f'"{exe}" "{Path(__file__).resolve().parent / "app.py"}" --minimized'


def autostart_enabled() -> bool:
    if not IS_WIN:
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, RUN_NAME)
            return True
    except OSError:
        return False


def set_autostart(enabled: bool) -> bool:
    if not IS_WIN:
        return False
    import winreg
    try:  # CreateKeyEx legt den Schlüssel an, falls er (z. B. bei neuen Windows-Konten) noch fehlt
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            if enabled:
                winreg.SetValueEx(k, RUN_NAME, 0, winreg.REG_SZ, _autostart_command())
            else:
                try:
                    winreg.DeleteValue(k, RUN_NAME)
                except OSError:
                    pass
        return True
    except OSError:
        return False


# --------------------------------------------------------------------------- Windows-Benachrichtigungen
_PS_APP_ID = r"{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe"


def toast(title: str, body: str) -> bool:
    """Zeigt eine Windows-Benachrichtigung (rechts unten / Info-Center). Läuft im Hintergrund."""
    if not IS_WIN:
        return False
    import base64
    import subprocess
    from xml.sax.saxutils import escape
    xml = (f'<toast><visual><binding template="ToastGeneric"><text>{escape(title)}</text>'
           f'<text>{escape(body)}</text></binding></visual></toast>')
    script = (
        "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null;"
        "[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] > $null;"
        "$d = New-Object Windows.Data.Xml.Dom.XmlDocument;"
        f"$d.LoadXml(@'\n{xml}\n'@);"
        "$t = [Windows.UI.Notifications.ToastNotification]::new($d);"
        f"[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('{_PS_APP_ID}').Show($t)"
    )
    try:
        encoded = base64.b64encode(script.encode("utf-16-le")).decode()
        subprocess.Popen(["powershell", "-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden",
                          "-EncodedCommand", encoded], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return True
    except Exception:
        return False


# --------------------------------------------------------------------------- Herunterfahren erkennen
SHUTDOWN_CLASS = "LumenShutdownWatcher"
_shutdown_refs = []  # Fensterprozedur am Leben halten


def watch_shutdown(callback) -> bool:
    """Ruft callback() auf, sobald Windows herunterfährt, neu startet oder abmeldet.

    Dafür braucht es ein unsichtbares, normales Fenster (reine Nachrichtenfenster bekommen
    die Rundmeldung WM_QUERYENDSESSION nicht).
    """
    if not IS_WIN:
        return False
    import threading

    def run():
        user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
        LRESULT = ctypes.c_ssize_t
        WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
        user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        user32.DefWindowProcW.restype = LRESULT
        fired = {"done": False}

        def proc(hwnd, msg, wparam, lparam):
            if msg in (0x0011, 0x0016) and not fired["done"]:  # WM_QUERYENDSESSION / WM_ENDSESSION
                if msg == 0x0011 or wparam:
                    fired["done"] = True
                    try:
                        callback()
                    except Exception:
                        pass
                if msg == 0x0011:
                    return 1  # Herunterfahren nicht aufhalten
            return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

        wndproc = WNDPROC(proc)
        _shutdown_refs.append(wndproc)

        class WNDCLASSW(ctypes.Structure):
            _fields_ = [("style", wintypes.UINT), ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int), ("cbWndExtra", ctypes.c_int),
                        ("hInstance", wintypes.HINSTANCE), ("hIcon", wintypes.HICON), ("hCursor", wintypes.HANDLE),
                        ("hbrBackground", wintypes.HBRUSH), ("lpszMenuName", wintypes.LPCWSTR), ("lpszClassName", wintypes.LPCWSTR)]
        hinst = kernel32.GetModuleHandleW(None)
        wc = WNDCLASSW()
        wc.lpfnWndProc = wndproc
        wc.hInstance = hinst
        wc.lpszClassName = SHUTDOWN_CLASS
        user32.RegisterClassW(ctypes.byref(wc))
        user32.CreateWindowExW.restype = wintypes.HWND
        hwnd = user32.CreateWindowExW(0, SHUTDOWN_CLASS, "Lumen", 0, 0, 0, 0, 0, None, None, hinst, None)
        if not hwnd:
            return
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

    threading.Thread(target=run, daemon=True, name="lumen-shutdown").start()
    return True
