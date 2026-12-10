# Was ist neu in Lumen

## 2.14.0
- Neues Plugin „Temperaturen“: Prozessor, Grafikkarte, Mainboard, SSD und alle Lüfter auf einen Blick – mit Verlaufskurve und Höchstwerten
- Merkt sich, wie heiß Prozessor und Grafikkarte in deinen letzten Spielen wurden, und warnt bei Hitze
- Grafikkarte (NVIDIA) klappt sofort; Prozessor, Mainboard und SSD kommen aus dem kostenlosen LibreHardwareMonitor oder aus HWiNFO
- Lüftersteuerung 1.2: zeigt jetzt alle Temperaturen und Lüfterdrehzahlen live direkt bei den Profilen

## 2.13.0
- Neue Spielseite: großes Titelbild über die ganze Breite und darunter vier Kacheln mit Spielzeit, zuletzt gespielt, Erfolgen und Spieldauer
- Steam-Erfolge: Fortschritt, zuletzt freigeschaltete, dein seltenster Erfolg und die nächsten, die die meisten Spieler schaffen (mit Seltenheit in %)
- „Wie lange dauert es?“: Hauptstory, Story + Extras und 100 % laut HowLongToBeat – mit Markierung, wo du gerade stehst

## 2.12.3
- RGB-Beleuchtung: Licht geht beim Herunterfahren und Neustarten jetzt automatisch aus (abschaltbar unter „Geräte & Anschlüsse“)
- Neu: optional Licht aus, wenn Lumen beendet wird

## 2.12.2
- Lüftersteuerung: Die Standard-Konfiguration von Fan Control wird jetzt als Profil angezeigt, mit Hinweis, wie du ein zweites Profil fürs Spielen anlegst

## 2.12.1
- Gekaufte Steam-Spiele erscheinen jetzt automatisch – Lumen liest dafür die Bibliothek des Steam-Clients auf deinem PC (Steam gibt Spielelisten ohne Schlüssel nicht mehr heraus)
- Optional: Steam-Profil und kostenloser API-Schlüssel für eine immer vollständige Liste

## 2.12.0
- Alle deine Spiele in Lumen: Steam-Profil verbinden (Startseite oder Einstellungen → Konten) – gekaufte, nicht installierte Spiele erscheinen grau mit „Installieren“-Knopf
- Auch Epic-Spiele aus dem Epic-Launcher (inklusive aller eingesammelten Gratis-Spiele) und Steam-Spiele aus deinem Spielverlauf
- Neue Filter „Installiert“ und „Nicht installiert“ in der Bibliothek
- Startseite neu sortiert: Gratis-Spiele und Angebote zuerst, „Weiterspielen“ nur mit installierten Spielen, darunter Vorschläge aus deiner Bibliothek
- Gratis-Alarm prüft alle 3 Stunden und erinnert, wenn ein Gratis-Spiel in weniger als 24 Stunden abläuft und dir noch nicht gehört

## 2.11.0
- Aufgeräumt: Die Seitenleiste zeigt nur noch Start, Bibliothek, Preisvergleich, Wunschliste, Sammlungen und deine Plugins
- Favoriten, Zuletzt gespielt, Noch nicht gespielt und die Stores sind jetzt Filter direkt in der Bibliothek
- Plugin-Seiten sind kompakter: Wichtiges oben, alles Weitere in aufklappbaren Bereichen
- RGB-Beleuchtung erkennt Lüfter-Anschlüsse ohne LED-Zahl (z. B. D_LED/JRAINBOW am Mainboard) und du stellst die Anzahl direkt in Lumen ein
- Neu angeschlossene RGB-Geräte werden automatisch erkannt, dazu „Geräte neu einlesen“

## 2.10.0
- Neues Plugin „RGB-Beleuchtung“: Lüfter, Grafikkarte, Mainboard, RAM und LED-Streifen in einem Look – über das kostenlose OpenRGB, ohne Hersteller-Software
- 13 Vorlagen: Vice City (GTA-6-Look), Neon Nights, Night City, Arktis, Lumen, Matrix, Lagerfeuer, Ozean, Sunset Drive, Regenbogen, Reinweiß, Temperatur und Aus
- Effekte Welle, Farbwechsel, Atmen, Flackern, Regenbogen und Temperatur-Modus (Farbe folgt der Grafikkarte); Helligkeit und Tempo einstellbar
- Eigene Farben (bis zu 6) und passende Beleuchtung pro Spiel – z. B. automatisch Vice City, sobald GTA läuft
- Geräte einzeln ausnehmen, z. B. die Tastatur

## 2.9.0
- Neu: Plugins! Unter „Erweiterungen → Plugins“ zusätzliche Funktionen installieren, an- und ausschalten oder entfernen
- Erstes Plugin „Lüftersteuerung“: leise im Alltag, kühl beim Zocken – schaltet Fan-Control-Profile automatisch um, sobald ein Spiel läuft
- Eigenes Lüfter-Profil pro Spiel, Rückschalt-Verzögerung nach dem Spielen, Hitze-Warnung für die Grafikkarte
- Lumen erkennt laufende Spiele jetzt selbst – auch wenn sie nicht über Lumen gestartet wurden

## 2.8.0
- Shop neu aufgeräumt: Suche oben, darunter klare Leiste mit Bereich, Quellen und Sortierung
- Filter in Gruppen: Preis, Bewertung und Extras – auf einen Blick, was aktiv ist
- Quellen einzeln an- und ausschalten (Knopf „Quellen“): Steam, GOG, Epic, IsThereAnyDeal, CheapShark, itch.io, FreeToGame, GamerPower, GitHub – mit Status und Trefferzahl
- Aktive Filter erscheinen als Chips über den Ergebnissen und lassen sich einzeln mit × entfernen
- Suchergebnisse sind nach „In Shops“, „Indie & Free-to-Play“ und „Open Source“ gegliedert

## 2.7.0
- Richtiger Windows-Installer: Lumen-Setup.exe herunterladen, doppelklicken, fertig – ohne Python und ohne Admin-Rechte
- Startmenü- und Desktop-Verknüpfung, Eintrag unter „Apps“ zum sauberen Deinstallieren
- Fehlt WebView2, installiert der Installer es automatisch mit
- Die installierte Version aktualisiert sich per Knopfdruck selbst (neuer Installer läuft still im Hintergrund)
- Steam-Bewertungen werden wieder zuverlässig angezeigt
- Preisvergleich über CheapShark funktioniert wieder
- Steam-Neuigkeiten zeigen nur noch offizielle Ankündigungen

## 2.6.1
- Lumen läuft nur noch einmal: ein zweiter Start holt das vorhandene Fenster nach vorne
- Neustart nach einem Update wartet sauber, bis die alte Version beendet ist

## 2.6.0
- Startoptionen pro Spiel (z. B. -dx11), auch für Steam-Spiele – im ⋯-Menü oder per Rechtsklick
- Statistik auf der Startseite: Spielzeit nach Store, Top 5, angespielte Spiele, Speicherplatz

## 2.5.0
- Einstellungen in Reiter aufgeteilt: Allgemein, Cover, Dein PC, Preise, Daten
- Links wie „ändern“ öffnen direkt den passenden Reiter
- Willkommens-Fenster beim ersten Start mit den wichtigsten Tipps

## 2.4.1
- Oberfläche wird über einen festen Pfad geladen – zuverlässig auch beim Autostart und nach Updates

## 2.4.0
- Großbild-Modus (F11 oder Select am Controller): Vollbild, große Cover, ideal für Fernseher und Couch
- Daten sichern und wiederherstellen (Einstellungen) – Bibliothek, Favoriten, Sammlungen, Wunschliste und Einstellungen

## 2.3.0
- Listenansicht für die Bibliothek mit Spalten (Spielzeit, zuletzt gespielt, Größe, PC-Check) – Klick auf die Spaltenüberschrift sortiert
- Nach dem Schließen der Detailansicht bleibt die Auswahl auf dem Spiel (praktisch mit Tastatur/Controller)

## 2.2.1
- Battle.net-Spiele starten direkt (nicht nur die Launcher-Seite)
- Lumen sucht auch bei langer Laufzeit regelmäßig nach Updates
- Stabiler: sicheres Speichern bei gleichzeitigen Änderungen, kein Speicherleck bei langen Sitzungen
- Fix: Detailansicht verschwand, wenn man sie direkt nach dem Schließen wieder öffnete

## 2.2.0
- Erkennt jetzt auch Spiele von EA App, Battle.net, Rockstar, Riot, Amazon Games und Xbox/Game Pass
- Alle Stores werden gleichzeitig gescannt – schnellerer Start beim ersten Mal
- Doppelte Einträge (z. B. EA-Spiel über Steam) werden automatisch zusammengeführt

## 2.1.1
- Aufgeräumter Preisvergleich: Genres hinter einem eigenen Knopf
- Seitenleiste: Aktionen unten als kompakte Symbolleiste, Navigation scrollt bei vielen Sammlungen

## 2.1.0
- Neuigkeiten und Patchnotes zu deinen Steam-Spielen in der Detailansicht
- Meldung, wenn es neue Gratis-Spiele gibt (Epic, Steam, GOG & Co.)
- Akzentfarbe wählbar (Einstellungen)
- „Spielen“-Knopf steht jetzt direkt unter dem Titel
- Fix: Detailansicht im Preisvergleich stürzte mit IsThereAnyDeal-Key ab

## 2.0.0
- Fenster „Was ist neu“ nach jedem Update, Änderungen schon vor dem Installieren sichtbar
- Screenshots in der Detailansicht (Bibliothek und Preisvergleich), groß ansehen per Klick
- „Store-Seite öffnen“ für Steam-Spiele
- Feinschliff und kleinere Fehlerbehebungen

## 1.9.0
- Sammlungen: eigene Gruppen per Rechtsklick, umbenennen und löschen
- Spielzeit aus GOG Galaxy (auch für dort verknüpfte Spiele)
- Lumen misst die Spielzeit von .exe-Spielen, die über Lumen starten

## 1.8.1
- Steam-Wunschliste mit einem Klick importieren
- Neue Ansicht „Noch nicht gespielt“
- Cover-Updates ohne Flackern

## 1.8.0
- Echtes Windows-Fenster: Andocken links/rechts, Vollbild am oberen Rand, Snap-Layouts, dunkle Titelleiste
- Merkt sich Fenstergröße und -position, eigenes App-Icon
- Sofortstart aus dem Cache, Bibliothek wird im Hintergrund gescannt
- Startseite mit Weiterspielen, Wunschliste-Deals, Gerade gratis, Meistgespielt und Zufallsspiel
- Echte Steam-Spielzeit, Sortierung nach Spielzeit/Größe, Covergröße-Regler
- Pfeiltasten- und Controller-Steuerung, Tastenkürzel
- Beim Spielstart minimieren, Mit Windows starten, Windows-Benachrichtigungen

## 1.7.3
- Updater robuster (mehrere Wege zu GitHub, Zertifikats-Rückfall, genaue Fehlermeldungen)

## 1.7.0
- Bewertungen (Steam, GOG, Metacritic) mit Filter
- Leistungs-Check: Läuft das Spiel auf deinem PC?

## 1.6.0
- Wunschliste mit Preisalarm
- Suche außerhalb der Stores: itch.io, FreeToGame, GamerPower, GitHub
- Animationen
