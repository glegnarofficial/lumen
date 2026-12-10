# Lumen – ein Launcher für alle deine Spiele

> Steam, Epic, GOG, Ubisoft, EA, Battle.net, Rockstar, Riot, Amazon, Xbox und eigene Spiele in einer cleanen Bibliothek – dazu Preisvergleich in Euro, Wunschliste mit Preisalarm, Bewertungen und ein Check, wie gut ein Spiel auf deinem PC läuft.

## Installieren (empfohlen)

1. Auf **[Releases → Lumen-Setup.exe](https://github.com/glegnarofficial/lumen/releases/latest)** klicken und herunterladen.
2. Doppelklicken und durchklicken – fertig. **Kein Python nötig, keine Admin-Rechte.**

Lumen landet im Startmenü (auf Wunsch auch auf dem Desktop und im Autostart). Updates holt sich Lumen danach selbst – Knopf **Updates** unten links. Deinstallieren geht ganz normal über *Einstellungen → Apps*.

> **„Der Computer wurde durch Windows geschützt“?** Das zeigt Windows bei jedem Programm, das (noch) nicht kostenpflichtig signiert ist. Auf **Weitere Informationen → Trotzdem ausführen** klicken.

Lieber ohne Installation? In den Releases liegt auch **Lumen-portable.zip** – entpacken, `Lumen.exe` starten.

Lumen sammelt deine installierten Spiele aus **Steam, Epic Games, GOG, Ubisoft Connect, EA App, Battle.net, Rockstar, Riot, Amazon Games und Xbox/Game Pass** automatisch in einer aufgeräumten Bibliothek. Jede andere `.exe` (z. B. Minecraft) kannst du per Klick ergänzen.

## Aus dem Quellcode starten (für Bastler)

1. **Python installieren** (einmalig): https://www.python.org/downloads/ – beim Installieren den Haken bei **„Add python.exe to PATH“** setzen.
2. Oben auf **Code → Download ZIP**, entpacken, Doppelklick auf **`Lumen_starten.bat`**.
   Beim ersten Start richtet sich Lumen kurz selbst ein (ca. 30 Sekunden), danach startet es sofort.

Lumen nutzt WebView2 für die Oberfläche. Unter Windows 11 ist das schon installiert, unter Windows 10 meistens auch (der Installer ergänzt es sonst automatisch).

### Installer selbst bauen
Nach dem ersten Start **`Installer_bauen.bat`** ausführen. Das baut Lumen als Programm und daraus `dist\Lumen-Setup.exe` (Inno Setup wird bei Bedarf automatisch installiert). Automatisch passiert das auch auf GitHub: jede neue Versionsnummer in `version.py` erzeugt eine neue Release mit Installer.

## Alle deine Spiele – auch nicht installierte

Lumen zeigt auch Spiele, die dir gehören, aber nicht installiert sind – grau mit **Installieren**-Knopf (öffnet die Installation im Store).

- **Steam:** Lumen liest automatisch die Bibliothek deines Steam-Clients auf diesem PC (einfach Steam einmal starten und die Bibliothek öffnen). Für eine immer vollständige Liste unter **Einstellungen → Konten** Steam-Profil und einen kostenlosen **Web-API-Schlüssel** eintragen (steamcommunity.com/dev/apikey, Domain „localhost“). Ohne Schlüssel gibt Steam die Spieleliste seit 2025 nicht mehr heraus. Der Schlüssel bleibt auf deinem PC.
- **Epic:** alle Spiele des Kontos (auch eingesammelte Gratis-Spiele) automatisch aus dem Epic Games Launcher.

## Plugins

Unter **Erweiterungen → Plugins** lassen sich Zusatzfunktionen mit einem Klick installieren, an- und ausschalten oder wieder entfernen. Plugins kommen nur aus diesem Repository (Ordner [`plugins`](plugins)).

**Lüftersteuerung** – leise im Alltag, kühl beim Zocken:
1. Plugin installieren. Falls noch nicht vorhanden, installiert der Knopf **Jetzt installieren** das kostenlose [Fan Control](https://getfancontrol.com).
2. In Fan Control zwei Konfigurationen speichern, z. B. **Leise** und **Spielen**.
3. In Lumen „Profil normal“ und „Profil beim Spielen“ wählen – fertig. Sobald ein Spiel aus deiner Bibliothek läuft (egal wie gestartet), schaltet Lumen um und nach dem Spielen wieder zurück.

Dazu: eigenes Profil pro Spiel, Temperatur/Lüfter/Last der Grafikkarte (NVIDIA), Hitze-Warnung und optional alle Sensoren aus LibreHardwareMonitor. Lumen steuert die Lüfter bewusst nicht selbst – dafür bräuchte es einen Kernel-Treiber mit Admin-Rechten; Fan Control macht das sicher und erprobt.

**Temperaturen** – Prozessor, Grafikkarte, Mainboard, SSD und Lüfter auf einen Blick:
1. Plugin installieren. Die Grafikkarte (NVIDIA) erscheint sofort.
2. Für Prozessor, Mainboard und SSD über den Knopf das kostenlose **LibreHardwareMonitor** installieren, einmal als Administrator starten und unter *Options* „Start Minimized“, „Minimize To Tray“, „Run On Windows Startup“ sowie *Remote Web Server → Run* einschalten. Alternativ HWiNFO mit *Settings → Shared Memory Support*.

Jeder Sensor mit Verlaufskurve und Höchstwert, Höchstwerte deiner letzten Spiele und eine Hitze-Warnung (nur beim Spielen oder immer). Die Lüftersteuerung zeigt die Werte automatisch mit an.

**RGB-Beleuchtung** – alles in einem Look:
1. Plugin installieren, dann **OpenRGB** über den Knopf installieren (kostenlos, Open Source, unterstützt Mainboards, Grafikkarten, RAM, ARGB-Lüfter/Hubs, LED-Streifen und viel Peripherie).
2. OpenRGB einmal mit Admin-Rechten starten, damit es alle Geräte findet, und in den Einstellungen „Start at Login“, „Start Server“ und „Start minimized“ anhaken.
3. In Lumen eine Vorlage anklicken – z. B. **Vice City** (GTA-6-Look), **Night City**, **Arktis** oder **Regenbogen** – oder eigene Farben mit Effekt (Welle, Atmen, Flackern …) zusammenstellen.

Beim Spielen wechselt die Beleuchtung auf Wunsch automatisch: passend zum Spiel (GTA → Vice City, Cyberpunk → Night City …) oder mit einer eigenen Vorlage pro Spiel. Der Temperatur-Modus färbt alles von Grün bis Rot je nach Grafikkarten-Temperatur.

Eigene Plugins schreiben: siehe [plugins/README.md](plugins/README.md).

## Fenster

Lumen ist ein ganz normales Windows-Fenster mit dunkler Titelleiste – alle Windows-Funktionen gehen:

- an den **linken/rechten Rand ziehen** → halbe Bildschirmhälfte (oder `Win + ←/→`)
- an den **oberen Rand ziehen** → Vollbild (oder `Win + ↑`, Doppelklick auf die Titelleiste)
- Snap-Layouts beim Überfahren des Maximieren-Knopfs (Windows 11), Größe am Rand ändern
- Lumen merkt sich Größe, Position und ob es maximiert war

## Startseite

Begrüßung, Gesamtspielzeit, **Weiterspielen**, **Statistik** (Spielzeit nach Store, Top 5),, reduzierte Spiele deiner Wunschliste, **Gerade gratis** und deine meistgespielten Spiele. Der Knopf **„Was soll ich spielen?“** schlägt ein zufälliges Spiel vor – wenig gespielte bevorzugt.

Für Steam-Spiele liest Lumen die **echte Spielzeit** und „zuletzt gespielt“ direkt aus Steam. In der Bibliothek kannst du nach Name, zuletzt gespielt, **Spielzeit**, **Größe** oder neu hinzugefügt sortieren und die **Covergröße** mit dem Regler anpassen – oder auf die **Listenansicht** mit Spalten umschalten.

## Detailansicht

Oben ein großes Titelbild, darunter Kacheln mit **Spielzeit**, **zuletzt gespielt**, **Erfolgen** (Steam) und **Spieldauer** laut HowLongToBeat.

- **Erfolge:** Fortschritt, zuletzt freigeschaltet, dein seltenster Erfolg und die nächsten Ziele. Für die komplette Liste in Steam unter Profil → Privatsphäre die *Spieldetails* öffentlich machen – sonst zeigt Lumen einen Auszug aus dem Steam-Client.
- **Wie lange dauert es?** Hauptstory, Story + Extras und 100 % – mit Markierung deiner eigenen Spielzeit.

Außerdem: Beschreibung, Bewertungen, **Screenshots**, **Neuigkeiten/Patchnotes** (Steam) (Klick = groß, Pfeiltasten blättern), Leistungs-Check, Spielzeit und Größe. Im ⋯-Menü: Sammlung, Preise vergleichen, **Store-Seite**, Cover, Umbenennen, Ordner, Ausblenden.

Nach jedem Update zeigt Lumen einmal kurz, **was neu ist** (siehe auch `CHANGELOG.md`). Angedockt in einem halben Bildschirm passt sich die Oberfläche automatisch an.

## Startoptionen

Im ⋯-Menü eines Spiels → **Startoptionen …** (z. B. `-dx11 -novid`). Funktioniert für Steam-Spiele und alle Spiele, die direkt per .exe starten.

## Sammlungen

Eigene Gruppen wie „Mit Freunden“ oder „Story-Spiele“: Rechtsklick auf ein Spiel → **Zu Sammlung …** (oder das **+** neben „Sammlungen“ in der Seitenleiste). Ein Spiel kann in mehreren Sammlungen sein; umbenennen und löschen direkt in der Sammlung.

## Spielzeit

- **Steam:** echte Spielzeit aus Steam
- **GOG Galaxy:** Spielzeit aus der Galaxy-Datenbank (auch für dort verknüpfte Epic-/Ubisoft-Spiele)
- **Eigene Spiele (.exe):** Lumen misst die Zeit selbst, wenn du sie über Lumen startest

## Steuerung

| Taste | Aktion |
|---|---|
| `Strg K` | Suchen |
| `Strg 1–5` | Start · Bibliothek · Favoriten · Preisvergleich · Wunschliste |
| `← ↑ → ↓` | zwischen Spielen bewegen, `Enter` öffnet |
| `Strg ,` | Einstellungen |
| `F5` | neu scannen |
| `?` | alle Tastenkürzel |

**Großbild-Modus:** `F11` (oder Select/View am Controller) – Vollbild ohne Seitenleiste, große Cover, perfekt für den Fernseher.

**Controller** (Xbox/PlayStation): Steuerkreuz/Stick bewegen, A öffnen/spielen, B zurück, LB/RB Ansicht wechseln, Y Favorit.

Findet die Bibliothekssuche nichts, bietet Lumen an, das Spiel direkt im Preisvergleich zu suchen.

## Einstellungen (Auswahl)

- **Beim Spielstart minimieren**
- **Mit Windows starten** (minimiert) – damit die Wunschliste auch im Hintergrund Preise prüft
- **Windows-Benachrichtigungen** bei Preisalarmen
- **Neue Gratis-Spiele melden**
- **Akzentfarbe** (Lila, Blau, Grün, Rot, Orange, Pink)
- **Daten sichern / wiederherstellen** – eine JSON-Datei mit Bibliothek, Favoriten, Sammlungen, Wunschliste und Einstellungen

## Bedienung

| Aktion | So geht's |
|---|---|
| Spiel starten | Play-Knopf auf dem Cover, Doppelklick oder in der Detailansicht „Spielen“ |
| Details öffnen | Cover anklicken |
| Suchen | Einfach lostippen oder `Strg + K` |
| Treffer öffnen | `Enter` in der Suche öffnet das erste Ergebnis |
| Schließen | `Esc` |
| Mehr Optionen | Rechtsklick auf ein Cover oder „⋯“ in der Detailansicht |

Im Menü kannst du: als Favorit markieren, **eigenes Cover** setzen, umbenennen, den Spielordner öffnen und Spiele ausblenden (z. B. Tools oder Benchmarks).

## Preisvergleich

In der Seitenleiste unter **Shop → Preisvergleich** findest du jedes Spiel zum besten Preis.

**Quellen** (laufen gleichzeitig, Preise in deiner Währung):

| Quelle | Was sie liefert | Key nötig? |
|---|---|---|
| Steam | Suche, echte €-Preise, Angebote, Tags | nein |
| GOG | Katalog, echte €-Preise, Genres | nein |
| Epic Games | aktuelle und kommende Gratis-Spiele | nein |
| IsThereAnyDeal | 50+ weitere offizielle Shops (Humble, Fanatical, Gamesplanet, GreenManGaming …) mit echten €-Preisen und Tiefstpreis | ja, kostenlos |
| CheapShark | weitere Shops, Preise **aus US-Dollar umgerechnet** (mit ≈ markiert) | nein, abschaltbar |

**Außerhalb der Stores** (Bereich „Indie & Gratis“ bzw. „Open Source“ oben im Preisvergleich):

| Quelle | Was sie liefert |
|---|---|
| itch.io | Indie-Spiele, viele kostenlos (Preise aus US-$ umgerechnet, ≈) |
| FreeToGame | Datenbank kostenloser Free-to-Play-PC-Spiele |
| GamerPower | aktuelle Gratis-Aktionen auf Steam, GOG, itch.io, Ubisoft u. a. (auch in „Gerade gratis“) |
| GitHub | Open-Source-Spiele mit Sternen, Lizenz und Link zu den Downloads |

Mit dem Umschalter **Alles / Shops / Indie & Gratis / Open Source** legst du fest, wo gesucht wird.

**Suche & Filter:**
- Live-Suche beim Tippen – oder ganz ohne Suchbegriff nur mit Filtern stöbern
- **Kostenlos**, **Im Angebot**, Preisgrenzen **bis 5 / 10 / 20 / 30 €**
- **Tags**: Action, Abenteuer, Rollenspiel, Strategie, Shooter, Simulation, Open World, Survival, Horror, Rennspiel, Sport, Puzzle, Indie, Casual, Koop, Multiplayer (mehrere Tags werden kombiniert)
- Sortieren nach Relevanz, Preis, Rabatt oder Name
- „Gerade gratis“-Leiste mit den Epic-Gratisspielen
- Spiele, die du schon hast, sind markiert; Rechtsklick auf ein Spiel in der Bibliothek → „Preise vergleichen“

Unter der Suche siehst du, welche Quellen geantwortet haben (grün) und welche nicht (rot, mit Grund).

**IsThereAnyDeal-Key (optional, empfohlen):**
1. Auf https://isthereanydeal.com kostenlos registrieren und eine App anlegen – dort steht dein API-Key (Anleitung: https://docs.isthereanydeal.com).
2. In Lumen unten links **Einstellungen** öffnen, Key einfügen, Speichern.

Es werden nur offizielle Shops und autorisierte Händler gelistet, keine Graumarkt-Keyshops.

## Bewertungen

Lumen sammelt Bewertungen von **Steam** (Prozent positiver Nutzerreviews), **GOG** und **Metacritic**. Sie stehen als farbiges ★-Abzeichen auf jeder Karte und ausführlich in der Detailansicht.
Im Preisvergleich filterst du mit **70 %+ / 80 %+ / 90 %+** und sortierst nach **„Beste Bewertung“**.

## Läuft das auf meinem PC?

Lumen erkennt deine Hardware (Grafikkarte inkl. echtem Grafikspeicher, Prozessor, Arbeitsspeicher) und vergleicht sie mit den **Mindest- und empfohlenen Systemanforderungen** des Spiels (von Steam):

| Einschätzung | Bedeutung |
|---|---|
| Läuft super | deutlich über „Empfohlen“ – hohe/maximale Details, 60+ FPS in 1080p |
| Läuft flüssig | „Empfohlen“ erfüllt – hohe Details, ~60 FPS in 1080p |
| Spielbar | „Minimum“ erfüllt – mittlere/niedrige Details, ~30–60 FPS |
| Knapp | etwas unter Minimum |
| Zu schwach | deutlich unter Minimum |

- Abzeichen auf Karten in Bibliothek und Preisvergleich (werden beim Scrollen nachgeladen)
- Detailansicht mit Balken für Grafikkarte, Prozessor und RAM gegenüber Minimum/Empfohlen
- Filter **„Läuft auf meinem PC“** im Preisvergleich
- Wird etwas falsch erkannt (z. B. bei Laptops mit zwei Grafikchips): **Einstellungen → Dein PC** und Modell eintragen

Das ist eine **Schätzung** auf Basis einer eingebauten Leistungstabelle (über 300 Grafikkarten und Prozessoren) – keine Garantie. Funktioniert für Spiele, die es auf Steam gibt.

## Wunschliste

Im Preisvergleich auf das **Herz** bei einem Spiel tippen (oder „Merken“ in der Detailansicht). Unter **Shop → Wunschliste** siehst du:

- aktuellen Bestpreis mit Shop und Rabatt
- **Preisverlauf** als kleine Kurve und wie viel es seit dem Merken gefallen ist
- ein Feld für deinen **Wunschpreis** – ist er erreicht, leuchtet das Spiel grün und die Seitenleiste zeigt eine Zahl

**Steam-Wunschliste importieren:** Knopf „Von Steam importieren“ übernimmt deine öffentliche Steam-Wunschliste (das angemeldete Steam-Konto wird automatisch erkannt; sonst SteamID64 oder Profil-Link eingeben).

Lumen prüft die Preise automatisch alle 6 Stunden (solange es läuft) oder per Knopf „Preise prüfen“ und meldet sich, wenn ein Preis fällt oder dein Wunschpreis erreicht ist.

## Cover

Lumen probiert mehrere Bildquellen nacheinander, bis ein Bild lädt:

1. **Eigenes Cover** (Rechtsklick → „Cover ändern …“)
2. **Steam-Bildcache auf deinem PC** – für alle installierten Steam-Spiele, funktioniert sogar offline
3. **Steam-Datenbank** mit den echten aktuellen Bildadressen (auch für ganz neue Spiele)
4. **GOG-Datenbank** für GOG-Spiele
5. **SteamGridDB** (optional, kostenloser Key) – riesige Community-Sammlung, findet Cover für fast alles, auch Epic-, Ubisoft- und eigene Spiele. Key holen: https://www.steamgriddb.com/profile/preferences/api → in Lumen unter **Einstellungen** einfügen.

Epic-, Ubisoft- und eigene Spiele sucht Lumen über den Namen in der Steam-Datenbank. Passt nichts, gibt es eine farbige Kachel mit dem Namen.

Falsches oder fehlendes Cover?
- Rechtsklick → **„Cover neu suchen“**
- Spiel **umbenennen** auf den offiziellen Namen – dann sucht Lumen damit erneut
- Oder ein eigenes Bild setzen (Hochformat 2:3, z. B. 600×900)

## Updates

Unten links auf **Updates** klicken:

- **Update aus ZIP installieren …** – die neue `Lumen.zip` auswählen (muss nicht entpackt werden). Lumen legt ein Backup an, ersetzt die Programmdateien, installiert ggf. neue Pakete und startet neu. Deine Bibliothek, Favoriten, Cover und Einstellungen bleiben erhalten. Geht etwas schief, wird automatisch die alte Version wiederhergestellt.
- **Online nach Updates suchen** – wenn Lumen in einem GitHub-Repository liegt (Repo unter „Automatisch über GitHub aktualisieren“ eintragen, z. B. `nutzer/lumen`). Lumen prüft dann beim Start, ob es ein neueres Release oder eine neuere `version.py` gibt, und zeigt einen grünen Punkt am Update-Knopf.

Backups der letzten drei Versionen liegen in `%APPDATA%\Lumen\backups`.
Die installierte Version (Lumen-Setup.exe) lädt beim Update einfach den neuen Installer und startet danach neu. Die portable ZIP-Version aktualisierst du, indem du die neue ZIP entpackst.

## Wenn Lumen nicht startet

Lumen zeigt dann ein Fenster mit der Fehlermeldung und schreibt Details nach `%APPDATA%\Lumen\lumen_fehler.log`. Alternativ `Lumen_Fehlersuche.bat` starten – dort sind alle Meldungen sichtbar. Screenshot oder Logdatei an Claude schicken.

## Wo liegen die Daten?

Favoriten, Spielzeiten, eigene Spiele und Cover liegen in `%APPDATA%\Lumen`. Wenn du den Ordner löschst, fängt Lumen frisch an.

## Gut zu wissen

- Steam-, EA-, Ubisoft- und Battle.net-Spiele brauchen weiterhin ihren Launcher im Hintergrund – Lumen startet ihn automatisch mit. GOG-Spiele starten direkt.
- „Zuletzt gespielt“ und „x× gestartet“ zählt Lumen selbst, also nur für Starts über Lumen.
- EA-, Rockstar- und Riot-Spiele findet Lumen über die Windows-Programmliste, Battle.net-Spiele starten über den Battle.net-Launcher. Fehlt etwas (z. B. Heroic), einfach über „Spiel hinzufügen“ ergänzen.
- Beim Gestalten hilft: `ui/index.html` lässt sich auch direkt im Browser öffnen – dann zeigt Lumen Beispieldaten.
- Debug-Modus mit Entwicklertools: vor dem Start `set LUMEN_DEBUG=1`.

## Aufbau

```
app.py        Fenster + Schnittstelle zur Oberfläche (pywebview)
scanners.py   findet Spiele von Steam, Epic, GOG, Ubisoft
artwork.py    sucht Cover und Hintergrundbilder
updater.py    Updates aus ZIP oder GitHub
version.py    aktuelle Versionsnummer
winutil.py    Windows: Titelleiste, Icon, Autostart, Benachrichtigungen
net.py        Internet mit Zertifikats-Rückfall
assets/       App-Icon
perf.py       Hardware-Erkennung und Leistungs-Check
deals.py      Preisvergleich (Steam, GOG, Epic, IsThereAnyDeal, CheapShark)
ui/           Oberfläche (HTML, CSS, JavaScript)
```

Einen weiteren Store ergänzt du, indem du in `scanners.py` eine neue `scan_…`-Funktion schreibst und sie zu `SCANNERS` hinzufügst.
