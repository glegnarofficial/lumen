"""Updates für Lumen – aus einer ZIP-Datei oder automatisch von GitHub.

Ablauf beim Installieren:
  1. ZIP prüfen (muss app.py und ui/index.html enthalten)
  2. Aktuelle Version als Backup sichern (%APPDATA%\\Lumen\\backups)
  3. Neue Dateien über die alten kopieren (.venv, Logs und deine Daten bleiben unangetastet)
  4. Falls sich requirements.txt geändert hat: fehlende Pakete nachinstallieren
  5. Lumen neu starten
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import net
from version import VERSION

APP_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
KEEP = {".venv", "einrichtung_log.txt", "dist", "build", "__pycache__", "Lumen.spec", ".github", "tests", "tools", "_selftest_appdata"}
_HEADERS = {"User-Agent": "Lumen-Updater", "Accept": "application/vnd.github+json"}


class UpdateError(Exception):
    pass


def is_frozen() -> bool:
    return getattr(sys, "frozen", False)


SETUP_NAME = "Lumen-Setup.exe"


def is_installed() -> bool:
    """True, wenn Lumen über Lumen-Setup.exe installiert wurde (dann aktualisiert der Installer)."""
    return is_frozen() and any(Path(sys.executable).parent.glob("unins*.exe"))


def parse_version(v: str):
    nums = re.findall(r"\d+", v or "")
    return tuple(int(n) for n in nums[:3]) + (0,) * (3 - len(nums[:3]))


def _get(url, timeout=20, api=False):
    headers = dict(_HEADERS) if api else {"User-Agent": _HEADERS["User-Agent"]}
    req = urllib.request.Request(url, headers=headers)
    with net.urlopen(req, timeout=timeout) as resp:
        return resp.read()


# ------------------------------------------------------------------ ZIP prüfen
def _find_root(folder: Path):
    """Sucht den Ordner, der app.py + ui/index.html enthält (ZIPs haben oft einen Überordner)."""
    for candidate in [folder, *[p for p in folder.rglob("app.py")]]:
        root = candidate if candidate.is_dir() else candidate.parent
        if (root / "app.py").is_file() and (root / "ui" / "index.html").is_file():
            return root
    return None


def _read_version(root: Path) -> str:
    vf = root / "version.py"
    if vf.is_file():
        m = re.search(r'VERSION\s*=\s*["\']([^"\']+)', vf.read_text("utf-8", "ignore"))
        if m:
            return m.group(1)
    return "0.0.0"


def inspect_zip(zip_path: str) -> dict:
    """Entpackt die ZIP in einen Temp-Ordner und prüft sie. Liefert Infos für die Rückfrage."""
    zp = Path(zip_path)
    if not zp.is_file() or zp.suffix.lower() != ".zip":
        raise UpdateError("Bitte eine Lumen-ZIP-Datei auswählen.")
    tmp = Path(tempfile.mkdtemp(prefix="lumen_update_"))
    try:
        with zipfile.ZipFile(zp) as z:
            for member in z.namelist():  # Schutz gegen ../-Pfade
                target = (tmp / member).resolve()
                if not str(target).startswith(str(tmp.resolve())):
                    raise UpdateError("Die ZIP-Datei enthält ungültige Pfade.")
            z.extractall(tmp)
    except zipfile.BadZipFile as exc:
        raise UpdateError("Die ZIP-Datei ist beschädigt.") from exc
    root = _find_root(tmp)
    if not root:
        shutil.rmtree(tmp, ignore_errors=True)
        raise UpdateError("Das ist keine Lumen-ZIP (app.py oder ui/index.html fehlt).")
    return {"root": str(root), "tmp": str(tmp), "version": _read_version(root), "current": VERSION}


# ------------------------------------------------------------------ Installieren
def _backup(backup_dir: Path):
    backup_dir.mkdir(parents=True, exist_ok=True)
    target = backup_dir / f"lumen_{VERSION}_{time.strftime('%Y%m%d_%H%M%S')}"
    shutil.copytree(APP_DIR, target, ignore=shutil.ignore_patterns(*KEEP))
    old = sorted(backup_dir.glob("lumen_*"))  # nur die letzten 3 Backups behalten
    for p in old[:-3]:
        shutil.rmtree(p, ignore_errors=True)
    return target


def _copy_over(src: Path, dst: Path):
    for item in src.iterdir():
        if item.name in KEEP:
            continue
        target = dst / item.name
        if item.is_dir():
            shutil.copytree(item, target, dirs_exist_ok=True)
        else:
            shutil.copy2(item, target)


def _install_requirements(old_req: str):
    req = APP_DIR / "requirements.txt"
    if not req.is_file() or req.read_text("utf-8", "ignore") == old_req:
        return
    python = Path(sys.executable)
    if python.name.lower() == "pythonw.exe":
        python = python.with_name("python.exe")
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    result = subprocess.run([str(python), "-m", "pip", "install", "-q", "-r", str(req)],
                            cwd=APP_DIR, capture_output=True, text=True, creationflags=flags)
    if result.returncode != 0:
        raise UpdateError("Neue Pakete konnten nicht installiert werden:\n" + (result.stderr or "")[-400:])


def install(info: dict, backup_dir: Path) -> dict:
    if info.get("setup"):
        return run_setup(info)
    if is_frozen():
        raise UpdateError("Die EXE-Version kann sich nicht selbst aktualisieren. "
                          "Bitte Lumen-Setup.exe von GitHub installieren oder die neue portable ZIP entpacken.")
    root, tmp = Path(info["root"]), Path(info["tmp"])
    if not root.is_dir():
        raise UpdateError("Update-Dateien nicht mehr vorhanden – bitte erneut auswählen.")
    old_req = (APP_DIR / "requirements.txt").read_text("utf-8", "ignore") if (APP_DIR / "requirements.txt").is_file() else ""
    backup = _backup(backup_dir)
    try:
        _copy_over(root, APP_DIR)
        # Windows-Zeilenenden für .bat-Dateien sicherstellen
        for bat in APP_DIR.glob("*.bat"):
            data = bat.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            bat.write_bytes(data)
        _install_requirements(old_req)
    except Exception as exc:
        _copy_over(backup, APP_DIR)  # zurückrollen
        raise UpdateError(f"Update fehlgeschlagen, alte Version wiederhergestellt. ({exc})") from exc
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return {"version": info["version"], "backup": str(backup)}


def inspect_setup(path: str, version: str = "?") -> dict:
    p = Path(path)
    if not p.is_file() or p.stat().st_size < 1_000_000 or p.read_bytes()[:2] != b"MZ":
        raise UpdateError("Das ist kein gültiger Lumen-Installer.")
    return {"setup": str(p), "version": version}


def run_setup(info: dict) -> dict:
    """Startet den neuen Installer still – er schließt Lumen, ersetzt die Dateien und startet Lumen neu."""
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    try:
        subprocess.Popen([info["setup"], "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART",
                          "/CLOSEAPPLICATIONS", "/FORCECLOSEAPPLICATIONS", "/RELAUNCH=1"],
                         creationflags=flags, close_fds=True)
    except OSError as exc:
        raise UpdateError(f"Installer konnte nicht gestartet werden ({exc}).") from exc
    return {"version": info.get("version", "?"), "backup": "", "setup": True}


def check_release(repo: str) -> dict:
    """Für die installierte Version: neueste GitHub-Release mit Lumen-Setup.exe."""
    repo = normalize_repo(repo)
    page = f"https://github.com/{repo}/releases/latest"
    tag, notes, err = "", "", None
    try:
        rel = json.loads(_get(f"https://api.github.com/repos/{repo}/releases/latest", api=True))
        tag, notes = rel.get("tag_name") or "", (rel.get("body") or "").strip()[:1500]
    except Exception as exc:  # noqa: BLE001  (z. B. API-Limit) -> Weiterleitung der Release-Seite lesen
        err = exc
        try:
            req = urllib.request.Request(page, method="HEAD", headers={"User-Agent": "Lumen"})
            with net.urlopen(req, timeout=20) as resp:
                tag = resp.geturl().rstrip("/").rsplit("/", 1)[-1]
        except Exception as exc2:  # noqa: BLE001
            err = exc2
    if not tag or tag == "latest":
        raise UpdateError("GitHub ist nicht erreichbar: " + (net.describe(err) if err else "keine Release gefunden"))
    version = tag.lstrip("vV")
    changes = []
    try:
        changes = parse_changelog(_get(f"https://raw.githubusercontent.com/{repo}/{tag}/CHANGELOG.md").decode("utf-8", "ignore"), VERSION)
    except Exception:  # noqa: BLE001
        pass
    url = f"https://github.com/{repo}/releases/download/{tag}/{SETUP_NAME}"
    return {"version": version, "url": url, "notes": notes, "changes": changes, "current": VERSION,
            "browser_url": page, "setup": True}


def restart():
    """Startet Lumen neu (neuer Prozess), der alte beendet sich danach."""
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    subprocess.Popen([sys.executable, str(APP_DIR / "app.py"), "--after-update"], cwd=APP_DIR, creationflags=flags, close_fds=True)


# ------------------------------------------------------------------ GitHub
def normalize_repo(repo: str) -> str:
    repo = (repo or "").strip().strip("/")
    repo = re.sub(r"^(https?://)?(www\.)?github\.com/", "", repo)
    repo = re.sub(r"\.git$", "", repo)
    repo = "/".join(repo.split("/")[:2])
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise UpdateError("Bitte das GitHub-Repo im Format nutzer/repo angeben.")
    return repo


def parse_changelog(text: str, newer_than: str = "0.0.0", limit: int = 5):
    """Liefert [(version, [punkte])] für alle Versionen, die neuer sind als newer_than."""
    out = []
    for m in re.finditer(r"^##\s*v?([\d.]+)\s*\n(.*?)(?=^##\s|\Z)", text or "", re.M | re.S):
        ver, body = m.group(1), m.group(2)
        if parse_version(ver) <= parse_version(newer_than):
            continue
        points = [re.sub(r"^[-*]\s*", "", l).strip() for l in body.splitlines() if l.strip().startswith(("-", "*"))]
        out.append((ver, points))
    return out[:limit]


def local_changelog():
    try:
        return (APP_DIR / "CHANGELOG.md").read_text("utf-8")
    except OSError:
        return ""


def zip_url(repo: str, branch: str = "main") -> str:
    return f"https://codeload.github.com/{normalize_repo(repo)}/zip/refs/heads/{branch}"


def check_github(repo: str) -> dict:
    """repo = 'nutzer/lumen'. Liest version.py direkt aus dem main-Branch (mehrere Adressen),
    erst danach die GitHub-API (Releases)."""
    repo = normalize_repo(repo)
    errors = []
    for branch in ("main", "master"):
        for url in (f"https://raw.githubusercontent.com/{repo}/{branch}/version.py",
                    f"https://github.com/{repo}/raw/{branch}/version.py"):
            try:
                text = _get(url).decode("utf-8", "ignore")
            except urllib.error.HTTPError as exc:
                if exc.code == 404:
                    break  # Branch gibt es nicht -> nächster Branch
                errors.append(net.describe(exc))
                continue
            except Exception as exc:  # noqa: BLE001
                errors.append(net.describe(exc))
                continue
            m = re.search(r'VERSION\s*=\s*["\']([^"\']+)', text)
            if not m:
                break
            notes = []
            try:
                cl = _get(url.replace("version.py", "CHANGELOG.md")).decode("utf-8", "ignore")
                notes = parse_changelog(cl, VERSION)
            except Exception:  # noqa: BLE001
                pass
            return {"version": m.group(1), "url": zip_url(repo, branch), "notes": "", "changes": notes,
                    "current": VERSION, "browser_url": zip_url(repo, branch)}
    try:  # Rückfall: Releases über die API
        rel = json.loads(_get(f"https://api.github.com/repos/{repo}/releases/latest", api=True))
        asset = next((a for a in rel.get("assets", []) if a.get("name", "").lower().endswith(".zip")
                      and "portable" not in a.get("name", "").lower()), None)
        url = asset["browser_download_url"] if asset else rel.get("zipball_url")
        return {"version": (rel.get("tag_name") or "").lstrip("vV"), "url": url,
                "notes": (rel.get("body") or "").strip()[:1500], "current": VERSION, "browser_url": url}
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            errors.append(net.describe(exc))
    except Exception as exc:  # noqa: BLE001
        errors.append(net.describe(exc))
    if errors:
        raise UpdateError("GitHub ist nicht erreichbar: " + errors[0])
    raise UpdateError("Im Repo wurde keine version.py gefunden.")


def download(url: str) -> str:
    try:
        data = _get(url, timeout=180)
    except Exception as exc:  # noqa: BLE001
        raise UpdateError("Download fehlgeschlagen: " + net.describe(exc)) from exc
    suffix = ".exe" if url.lower().endswith(".exe") else ".zip"
    fd, path = tempfile.mkstemp(prefix="lumen_dl_", suffix=suffix)
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)
    return path
