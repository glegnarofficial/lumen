# Lumen-Plugins

Plugins erweitern Lumen um neue Funktionen. In Lumen: **Erweiterungen → Plugins** – installieren, an/aus, entfernen.

## Verfügbare Plugins

| Plugin | Was es macht |
|---|---|
| **RGB-Beleuchtung** (`rgb`) | Steuert alle Geräte, die [OpenRGB](https://openrgb.org) kennt: 13 Vorlagen (u. a. Vice City im GTA-6-Look), Effekte, eigene Farben, Temperatur-Modus, Vorlage pro Spiel. |
| **Temperaturen** (`temps`) | Prozessor, Grafikkarte, Mainboard, SSD und Lüfter mit Verlauf, Höchstwerte pro Spiel, Hitze-Warnung. Liest [LibreHardwareMonitor](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor), HWiNFO (Shared Memory) und nvidia-smi. |
| **Lüftersteuerung** (`fancontrol`) | Schaltet Profile von [Fan Control](https://getfancontrol.com) automatisch um, wenn ein Spiel läuft (auch pro Spiel), zeigt Temperatur/Lüfter der Grafikkarte, warnt bei Hitze, optional LibreHardwareMonitor. |

## Eigenes Plugin schreiben

Ein Plugin ist ein Ordner unter `plugins/<id>/` mit zwei Dateien und einem Eintrag in `plugins/index.json`.

**plugin.json**
```json
{ "id": "meinplugin", "name": "Mein Plugin", "version": "1.0.0", "icon": "plug", "color": "#8b7bff",
  "entry": "plugin.py", "min_lumen": "2.9.0", "summary": "Ein Satz.", "description": "Ein paar Sätze." }
```

**plugin.py**
```python
class MeinPlugin:
    def __init__(self, ctx):
        self.ctx = ctx                      # Zugriff auf Lumen (siehe unten)

    def ui(self):                           # wird alle 3 s neu abgefragt, solange die Seite offen ist
        return [{"type": "status", "items": [{"label": "Hallo", "value": "Welt", "icon": "plug"}]},
                {"type": "toggle", "key": "an", "label": "Etwas einschalten", "value": self.ctx.get("an", False)}]

    def action(self, name, payload):        # Knöpfe und Eingaben
        if name == "set":
            self.ctx.set(payload["key"], payload["value"])
        return {"toast": "Gespeichert"}     # optional: {"error": "…"}

    def on_game_start(self, game): ...      # optional – Lumen erkennt laufende Spiele selbst
    def on_game_stop(self, game, still_running): ...
    def stop(self): ...                     # Plugin wird ausgeschaltet / Lumen beendet

def create(ctx):
    return MeinPlugin(ctx)
```

**Bausteine für `ui()`**: `status` (Kacheln mit `label`, `value`, `sub`, `tone` ok/warn/bad/muted, `icon`, `meter` 0–100),
`notice` (`title`, `text`, `tone`, `actions`), `heading` (`text`, `sub`), `text`, `toggle`, `select` (`options`),
`number` (`min`, `max`, `step`, `unit`), `buttons` (`items` mit `label`, `action`, `payload`, `icon`, `primary`),
`list` (`items` mit `title`, `sub`, `right`, `action`, `actionLabel` oder `switch`), `pair` (zwei Auswahlfelder + Knopf),
`presets` (Kacheln mit `colors`, `effect`, `active`), `colors` (Farbwähler, `max`), `slider` (`min`, `max`, `unit`),
`group` (aufklappbarer Bereich mit `id`, `title`, `sub`, `icon`, `collapsed`, `blocks`).
Eingaben rufen `action("set", {"key": …, "value": …})` auf.

**ctx** bietet: `get/set` (eigene Einstellungen), `toast`, `notify` (Windows-Benachrichtigung), `refresh`,
`pick_file`, `games`, `running_games`, `processes`, `open_url`, `run`, `spawn`, `http_json`, `data_dir`, `log`.

Nur Module der Python-Standardbibliothek verwenden, die Lumen selbst nutzt (json, os, subprocess, threading, urllib, pathlib …) –
die installierte Lumen.exe enthält keine weiteren Pakete.
