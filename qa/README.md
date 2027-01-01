# 9.3 · Offline-Prüfung

Im Quellordner unter Linux mit Python 3, Requests, Pango und ImageMagick ausführen. Für Installationstests ein temporäres Dateisystem mit POSIX-Rechten verwenden.

```sh
python3 -B qa/build.py --check
python3 -B qa/clean_install.py
python3 -B qa/upgrade.py
python3 -B qa/auto93.py
python3 -B qa/putty93.py
bash qa/test.sh
```

audit88.py prüft die Ressourcen und alle 240 dynamischen Varianten. screens83.py lädt die Screens mit simulierten Enigma2-Komponenten. Die bisherigen Textbreitentests arbeiten mit den 96 gemeinsamen Vorlagen und DejaVu Sans als Ersatz für Regular.

## Prüfung von 9.3
 
`qa/components89.py` lädt alle 19 Renderer und beide Converter mit simulierten Enigma2-Schnittstellen. `python3 -B qa/verify89.py packages` prüft die sieben Release-Dateien, Installer-Metadaten, die vollständige Dateiliste und die exakte Vereinigung der Änderungen aller acht Basen. Statt `packages` kann der bereitgestellte Ordner `Releases/9.3` angegeben werden.

Die neun unveränderten FULL-Archive in qa sind die Grundlagen für 8.4 bis 9.2. Nach Quelländerungen zuerst `python3 -B qa/version.py` und `python3 -B qa/build.py` ausführen. Die obigen Tests prüfen die Pakete. `python3 -B qa/future_test.py` simuliert zusätzlich den nächsten Versionswechsel und einen veralteten Installer.

`qa/artwork89.py` verwendet lokale Antworten für TMDB, Fanart.tv, TVDB, TVMaze, TVMovie, IMDb, Bing, Google und elCinema. Fehlt Pillow, prüft ImageMagick die Bilddaten über einen Testadapter. Der Receiver benötigt weiterhin Pillow. Die automatische Altersbereinigung betrifft nur Metadaten.

## Abnahme auf einem Testreceiver

1. FULL in einem leeren Testslot installieren. Im zweiten Slot 8.8 mit vorhandenen Bildern und eigenen Einstellungen sichern, dann das Delta installieren. Vor und nach dem Update Dateinamen und SHA-256 der vorhandenen Bilder vergleichen.
2. Einen deutschen Film und eine Serie mit abweichenden Originaltiteln im EPG wählen. Medienart, Jahr und IDs kontrollieren. Mit gültigen eigenen Schlüsseln jeden Anbieter einzeln prüfen. Danach deutsche und englische Treffer gemeinsam testen, anschließend einen Titel ohne deutsche Grafik. Mehrdeutige Titel dürfen kein fremdes Bild erhalten.
3. Den Download wiederholen. Poster, Banner, Hintergrund, Logo, Besetzung und Metadaten in der manuellen Suche, im EPG und in den Beispiel-Panels prüfen. Die Verzeichnisse dürfen keine zusätzlichen Dateinamen mit übersetzten Titeln enthalten.
4. Die zehn Skins je in HD, FHD und WQHD öffnen. In Hauptmenü, Downloads, manueller Suche und Bouquets die Vorschau, Platzhalter und Tasten kontrollieren. In allen elf Sprachen Hilfe, Änderungsverlauf und Neustartdialog prüfen.
5. Bei freiem Receiver Neustart ablehnen und erneut aufrufen, danach bestätigen. Rollback auf 8.8 und unveränderte Einstellungen, Bilder und Bouquets prüfen. Testergebnisse vor der Veröffentlichung dokumentieren.

## Historische Prüfung

# 8.7 · Testprotokoll und Paketbau

Die Neuinstallation wird mit python3 -B qa/clean_install.py in einem temporären Verzeichnis ohne vorherige Plugin-Dateien getestet. Das Skript simuliert Gerätepfade, Paketquellen und GUI. Für die Hardwareprüfung einen leeren Testslot mit openATV verwenden und die Installationsanleitung in README.md befolgen.

## Messung auf der Gigablue Quad 4K Pro mit openATV

1. Unter Windows im Ordner qa die Datei receiver85.cmd mit der IP-Adresse als Argument starten. Sie führt über den vorhandenen SSH-Zugang das lesende Python-Skript im Arbeitsspeicher aus und schreibt die Messwerte auf D: neben das Skript. Keine Passwörter im Skript hinterlegen.
2. Je eine Runde auf 8.4 und auf 8.5 und 8.6 mit gleichem Sender, Datenbestand und Bouquet durchführen. Jeweils 30 Sekunden Leerlauf, 30 Sekunden Hauptmenü mit Bildstatistik und 30 Sekunden manuelle Suche mit wechselnden Formaten messen. Danach bei freiem Receiver den Timer-Download bestätigen. Die GUI startet neu. Die SSH-Messung verfolgt den Prozesswechsel. Etwa 30 Sekunden nach dem GUI-Start sollte genau ein Hintergrundauftrag beginnen, sofern EPG und Speicher bereit sind. Einmal mit deaktiviertem Zeitplan und einmal mit aktivem Timer prüfen. Einen Abbruch separat testen.
3. Das Protokoll receiver85.jsonl enthält die Version und je Sekunde Prozessnummer, Speicherbelegung in MiB, CPU in Prozent eines Kerns sowie gelesene und geschriebene Bytes des Prozesses. Die Daten betreffen den gesamten Enigma2-Prozess. Beim GUI-Neustart meldet waiting_for_gui eine Pause. new_process_baseline setzt die Zähler für den neuen Prozess zurück. Fehlt Enigma2 beim Start, bricht das Skript sofort ab, während der Messung wartet es bis zu 60 Sekunden. io_status=storage bedeutet verfügbare Speicherzähler. logical_only kennzeichnet logische Ein-/Ausgaben (rchar und wchar), unavailable fehlende Zähler. Fehlende Werte sind keine Nullen. Die I/O-Zähler trennen USB und interne Datenträger nicht. Die Messung startet keine Downloads und verändert keine Einstellungen.
4. Alle vier Skins öffnen, insbesondere Neon Future mit linker Vorschau und Cinema Premium. In manueller Suche und Download zwischen Postern, Bannern und Hintergründen wechseln. Auf freie Statistik- und Bedienflächen, unverzerrte Bilder und Rückkehr zum Platzhalter achten.

## Lokale Vergleichsmessungen

qa/tests/performance85.py liefert unter Linux gemessene Medianwerte über sieben Wiederholungen. Die Metadatenprobe nutzt 3.000 Zugriffe auf dasselbe flache JSON mit 8.000 Zeichen Text. Der Dateinamentest wiederholt dieselbe Suche 24-mal in einem Verzeichnis mit 6.002 Einträgen. Der Rendertest prüft 4.000-mal dasselbe bereits angezeigte Bild. Der Spitzenwert von tracemalloc bezieht sich nur auf einen weiteren warmen Aufruf. Er enthält weder die bereits gefüllten Caches noch den Gesamtspeicher der GUI. Die begrenzten Caches belegen zusätzlichen Speicher, um wiederholte Arbeit zu vermeiden. Die Werte sind keine USB-, Netzwerk- oder Hardwaremessungen.

Die Tests prüfen die Widgets, Timer, Dateizugriffe und die drei Online-Updatewege. Die GitHub-Antworten einschließlich des CDN wurden simuliert. Die FULL-Archive für 8.4, 8.5 und 8.6 in qa dienen als unveränderte Testgrundlage. Die Installationspakete für 8.7 liegen in packages.

Zum Wiederholen im 8.7-Projekt unter Linux mit Python 3, requests und Pango zunächst python3 -B qa/build.py und bash qa/test.sh ausführen. Anschließend python3 -B qa/upgrade.py ausführen. Für den Leistungsvergleich im Unterordner qa/tests den Befehl python3 -B performance85.py verwenden.

## Release-Vorbereitung

Das aktuelle FULL der vertrauenswürdigen Ausgangsversion 8.4 bleibt im Ordner qa. Zusätzliche unterstützte Zwischenversionen dort als vollständige, geprüfte Archive ablegen. Die Plugin-Version und managed.sha256 vor dem Paketbau aktualisieren. Der Befehl `python3 -B qa/build.py` liest die Version direkt aus dem Plugin und erzeugt aus qa/installer.in sowohl installer.sh im Repository-Stamm als auch packages/installer.sh. Er erzeugt die Prüfsummen und prüft das Update gegen alle angegebenen Ausgangsversionen. Der Befehl `python3 -B qa/build.py --check` vergleicht die geprüften Ergebnisse mit den bereitgestellten Dateien.

Der vorbereitete GitHub-Workflow testet Pull Requests auf master und manuell gestartete Läufe. Ein leeres Eingabefeld führt nur die Prüfungen aus. Der Veröffentlichungsteil setzt einen manuellen Start auf master und die ausdrückliche Eingabe des freigegebenen Tags voraus. Erst nach allen lokalen Prüfungen schreibt er den Installer und die zugehörigen Pakete, legt einen neuen Tag an und prüft die Anhänge im Entwurf vor der Veröffentlichung als Latest. Der Ablauf darf bestehende Tags nicht ersetzen. GitHub muss Schreibrechte für diesen Job erlauben. Die Datei wurde lokal vorbereitet und noch nicht auf GitHub ausgeführt. Manuell außerhalb des Workflows erstellte Releases werden davon nicht kontrolliert.

## Neustartdialog

Mit `bash qa/test.sh` werden unter anderem mit `qa/sizes92.py` die Größenauswahl und Bildverarbeitung für 330 Kombinationen aus Sprache, Skin und Auflösung geprüft. `python3 -B qa/transition87.py` prüft den gesonderten Übergang mit dem echten 8.6-Updater, der optionalen Oberfläche und simulierten Netzwerk- und Enigma2-Schnittstellen. Die unveränderte Oberfläche aus 8.6 enthält die neue Abfrage noch nicht. Die Installation auf einem echten Receiver und der echte GUI-Neustart stehen aus.

Zusätzlicher Test mit python3 -B qa/clean_install.py für openATV 8.1.0 im temporären Verzeichnis. Geprüft werden 22 Restdateien aus 8.4, 8.5 und 8.6, ein echtes abgeschlossenes Backup-Ticket mit pending=false, veränderte Dateien, Links, korrupte Sicherungen, Prozessabbruch, recover und rollback. Der Test simuliert die Receiver-Umgebung.

Die Vorprüfung für 8.7 meldet bei ungültigen Restdateien den betroffenen Pfad und die verletzte Bedingung. Bei einem alten Sicherungsticket stehen auch Sicherungsordner und Prüfschritt im Protokoll. Die Prüfläufe simulieren unter anderem zusätzliche Hardlinks, beschädigte JSON-Daten und ungültige Dateilisten. Bei STOP keine Dateien oder Sicherungen löschen. Zuerst die vollständige Ausgabe von sh installer.sh check sichern.

### Historische Updater-Sicherung bei fehlendem Plugin

Bei abweichender Pfadliste und abgeschlossenem Vorgang prüft 8.7 die Manifest-Prüfsumme gegen das Ticket und behandelt den Inhalt ausschließlich als Archiv. Die Meldung „Archive only“ im schreibfreien check kündigt diesen Fall an. Erst install kopiert das referenzierte backup-* und state.json nach .speedy_xtraEvent-updates/reinstall-*/historical/ und prüft die Kopie per SHA-256. Die Originaldateien im backup-* bleiben erhalten. Die Kopierprüfung bestätigt keine Installierbarkeit der alten Daten.

rollback und recover verwenden die separat gesicherten, bekannten Komponenten. Das historische Ticket bleibt inaktiv (last=null). Bei laufendem Update, unsicheren Dateien oder Prüffehlern anhalten und das Protokoll prüfen. Keine Sicherungen manuell entfernen. Der Test mit backup-ku6mikkz verwendet nachgebildete Daten.

qa/smart90.py prüft die neuen Funktionen mit simulierten Plattformdiensten. Auf D: TMPDIR auf einen separaten Ordner außerhalb der Quelle setzen. Bei langsamen Datenträgern erhöht SXE_POLL_LIMIT=12000 die maximale Wartezeit der Testschleife. Die Standardgrenze bleibt 500. Der Receiver verwendet diese Variable nicht.

Die zusätzlichen Tests qa/center90.py und qa/design90.py prüfen die Fernbedienung mit simulierten Widgets und echten JPEG-Daten sowie die Schriftgrößen, Akzentfarben und Transparenz. Bei Laufwerken ohne POSIX-Rechte sind die vom Installer erwarteten Linux-Modi in der isolierten Testumgebung nachzubilden. Bei der Erzeugung eines Release-Pakets prüft qa/release.py die identische Neuinstallation einmal und jedes Update mit eigener Installations- und Rollback-Prüfung in getrennten temporären Verzeichnissen.

Mit python3 -B qa/menu91.py die Menüregistrierung, Ja/Nein, die Sprachtexte und das Einlesen älterer Sicherungen prüfen. Der Test simuliert die Enigma2-Schnittstellen. Die Bedienung auf einem echten Receiver bleibt gesondert zu prüfen.
