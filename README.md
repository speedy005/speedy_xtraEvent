![speedy_xtraEvent by speedy005](speedy-xtra.png)

<div align="center">

[![Version 9.2](https://img.shields.io/badge/version-9.2-147d79?style=for-the-badge)][release]
[![GitHub downloads](https://img.shields.io/github/downloads/speedy005/speedy_xtraEvent/total?style=for-the-badge&color=3265ad)](https://github.com/speedy005/speedy_xtraEvent/releases)
[![License notice](https://img.shields.io/badge/license-see_NOTICE-865727?style=for-the-badge)](usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent/NOTICE.txt)

# speedy_xtraEvent 9.2

**Programme artwork and event information for Enigma2**  
**Programmbilder und Sendungsinformationen für Enigma2**

[English](#english) · [Deutsch](#deutsch) · [Skins](#skins) · [Installation](#installation) · [Online-Update](#online-update) · [Changelog](CHANGELOG.md)

[**FULL ZIP**][full]　·　[**UPDATE ZIP · 8.4 / 8.5 / 8.6 / 8.7 / 8.8 / 8.9 / 9.0 / 9.1 → 9.2**][update]　·　[**SHA-256**][sums]

</div>

## Bildgrößen / Image sizes

**DE** Banner 920 × 220 und Poster 275 × 385 sind auch in den Größenlisten der Anbieter und der manuellen Suche wählbar.

**EN** Choose 920 × 220 banners and 275 × 385 posters in provider settings and manual search.

**DE** In den Einstellungen unter Banner oder Poster die Größe mit ← und → wählen und speichern. Die globale Auswahl „Anbietergröße“ verwendet die jeweilige Anbietereinstellung. Eine feste globale Größe gilt für alle Quellen. Die bisherigen Formate bleiben erhalten. FULL für Neuinstallationen, kumulatives Update von 8.4 bis 9.1.

**EN** Use ← and → under Banner or Poster and save. Choose “Provider size” to use each provider’s setting. A fixed global size applies to all sources. Existing sizes remain available. Use FULL for a new installation or the cumulative update from 8.4 through 9.1.

## Hauptmenü / Main menu

**DE** Im Plugin-Menü speedy_xtraEvent öffnen und **Im Enigma2-Hauptmenü anzeigen** auf **Ja** setzen. Die Einstellungen verlassen und das Hauptmenü erneut öffnen. **Nein** entfernt den zusätzlichen Eintrag und ist die Voreinstellung. Der Zugang über das Plugin-Menü bleibt bei beiden Einstellungen erhalten. [Bedienung und Sicherung](docs/HAUPTMENUE.md)

**EN** Open speedy_xtraEvent from the plugin menu and set **Show in the Enigma2 main menu** to **Yes**. Exit settings and reopen the main menu. **No** is the default and hides the extra entry. The plugin menu remains available either way.

## Smart Artwork Edition

**DE** Unter MENU → Bildverwaltung mit ↑ ↓ die Sendung und mit ← → die Bildart wählen. OK zeigt Alternativen, Grün übernimmt die Vorschau, Gelb schützt Favoriten und Blau korrigiert die Suche. MENU öffnet Reparatur, Speicherübersicht, Anbieterstatistik, Sender- und Bouquetprofile sowie die Sicherung. Nachtbetrieb und Skin-Designer stehen in den erweiterten Einstellungen. [Bedienung und Grenzen](docs/SMART-9.0.md)

**EN** Open MENU → Artwork centre. Use ↑ ↓ to select the programme and ← → for the image type. OK previews alternatives, green saves, yellow protects a favourite and blue overrides the search title. MENU opens repair, storage, statistics, profiles and backup. Extended settings offer night scheduling and skin controls.

## Originaltitel / Original titles

**DE** Für die automatische Zuordnung einen TMDB-Schlüssel eintragen. Die Suche prüft das Erscheinungsjahr und verfügbare TMDB-, IMDb- und TVDB-IDs. Bei mehreren passenden Werken bleibt der Bildplatz frei. In der manuellen Suche Jahr und Medienart angeben. Fanart.tv nutzt bei Filmen die TMDB-ID, bei Serien die TVDB-ID. Für die jeweiligen Anbieter werden eigene Schlüssel benötigt. Pro Bildart haben deutsche Grafiken Vorrang vor englischen und sprachneutralen. Webtreffer ohne Sprachangabe lassen sich nicht zuverlässig filtern. Die Zuordnung ersetzt keine vorhandenen Bilder. Die automatische Altersbereinigung betrifft nur Metadaten. Bilder lassen sich weiterhin manuell löschen.

**EN** Configure a TMDB key to resolve international titles. The lookup checks release year and available IDs. For ambiguous matches use manual search with the year and media type. Fanart.tv uses TMDB movie IDs and TVDB series IDs. Configure provider keys separately. German artwork precedes English and unlabelled images. Web results may lack language tags. Existing EPG filenames and images are preserved. Automatic expiry applies only to metadata. Artwork can still be removed manually.

## Skins

**9.2 · Bilder / Images** · [Einstellungen](docs/HAUPTMENUE.md) · [Bilder und Diagnose](docs/BILDER.md)

Alle zehn Designs aus 9.0 bleiben erhalten. Unter **Skin** auswählen, speichern und das Plugin erneut öffnen. Die Vorschaubilder unten zeigen die vier bisherigen Designs.

All ten designs from 9.0 remain available. Choose a skin, save and reopen the plugin. The previews below show the original designs.

| Skin | Farbgebung und Akzente | Layout |
|---|---|---|
| Fjord | Eisblau mit doppelter Kopflinie | Neon Future |
| Solar | Gold mit segmentierter Leiste | Neon Future |
| Jade | Grün mit seitlichen Linien | Cinema Premium |
| Iris | Violett mit Eckmarkierungen | Cinema Premium |
| Ruby | Rubinrot mit geteiltem Balken | Original 2 |
| Graphite | Anthrazit mit schmalem Rahmen | Original 2 |


| Original 1 | Original 2 |
|:---:|:---:|
| [![Original 1 · Blue with statistics on the right](docs/skins/atlas.png)](docs/skins/atlas.png) | [![Original 2 · Purple with controls at the top](docs/skins/studio.png)](docs/skins/studio.png) |
| **Neon Future** | **Cinema Premium** |
| [![Neon Future · Cyan selection and left-hand statistics](docs/skins/neon.png)](docs/skins/neon.png) | [![Cinema Premium · Amber selection and dark panels](docs/skins/cinema.png)](docs/skins/cinema.png) |

*Select a preview to enlarge it. Rendered from the 8.4 layouts with sample data.*  
*Zum Vergrößern eine Vorschau anklicken. Die Ansichten wurden mit Beispieldaten aus den 8.4-Layouts gerendert.*

| Display | Resolution · Auflösung |
|---|---|
| HD | 1280 × 720 |
| Full HD | 1920 × 1080 |
| WQHD | 2560 × 1440 |

**11 languages · 11 Sprachen**  
English · Deutsch · Français · Español · Italiano · Português · Türkçe · Русский · Polski · Ελληνικά · العربية

## English

speedy_xtraEvent downloads posters, backdrops, banners, logos and cast images for programmes in your electronic programme guide. Choose a writable storage folder and select the bouquets or providers to include. For a single title, use manual search.

### Performance and previews in 9.0

The preview uses the space reserved by each skin. Posters, logos, banners and backdrops are centred without stretching. The image renderer checks whether a file has changed before reopening it. Small flat metadata records are shared across renderers and converters. The cache holds up to 32 records and 128 recent filename or cast lookups.

The download worker reuses HTTP connections within each batch and clears cookies between calls. Version 9.0 shares the selected title and provider IDs across image types. Downloads are read in 64 KiB chunks and decoded before creating a new image file.

### Using the plugin

**Understand your image library.** The main screen counts non-empty images in the plugin cache, including custom folders. The first figures arrive while a background scan checks file sizes. A separate status line reports pending scans and unreadable entries. A single unreadable image no longer stops the entire count. Choose **Menu → Subfolders** to inspect individual directories. The main totals already include their subfolders.

**Read the download figures.** The download screen counts the files managed by the downloader, including information files. Custom image folders appear only in the main inventory. This explains why the totals can differ. Solid backgrounds keep the figures legible over live TV. The progress bar and elapsed time show how the current job is progressing.

**Run a download after a GUI restart.** Open the bouquet or provider selection and save your list. Choose **Plugin download** for a foreground run, **Timer download** for a background run, or **Back** to return. Confirming the timer option restarts Enigma2. The first background attempt follows about 30 seconds later. If storage or EPG data is still loading, the plugin retries. A one-time request leaves a disabled schedule disabled. Cancel or let the confirmation expire to stay in the current session.

**Navigate with the remote.** The arrow, number and highlighted row move together, including when you wrap from the last item to the first. Toggling one or all bouquets keeps the cursor in place. Dedicated plugin dialogs avoid conflicts with system ChoiceBox, MessageBox and front-panel summaries. After changing skins, close and reopen the plugin.

## Deutsch

speedy_xtraEvent lädt Poster, Hintergründe, Banner, Logos und Besetzungsbilder zu Sendungen aus dem elektronischen Programmführer. Wähle einen beschreibbaren Speicherort und die gewünschten Bouquets oder Anbieter. Für einzelne Titel steht die manuelle Suche bereit.

### Geschwindigkeit und Bilddarstellung in 9.0

Die Vorschau übernimmt die Bildfläche des gewählten Skins. Poster, Logos, Banner und Hintergründe werden proportional eingepasst und zentriert. Der Renderer öffnet unveränderte Bilder bei erneuter Anzeige seltener. Renderer und Converter teilen sich bis zu 32 kleine, flache Metadatensätze. Weitere 128 Einträge puffern für höchstens eine Sekunde Namenssuchen und Besetzungslisten.

Der Downloader verwendet HTTP-Verbindungen innerhalb eines Auftrags erneut und löscht Cookies zwischen Anfragen. Version 9.0 verwendet die ermittelte Zuordnung für mehrere Bildarten. Der Downloader liest die Daten in 64-KiB-Blöcken und prüft das Bild vor dem Anlegen der Datei.

### Bedienung

**Den Bildbestand prüfen.** Der Hauptbildschirm zählt nicht leere Bilder im Plugin-Verzeichnis einschließlich eigener Bildordner. Die ersten Werte erscheinen, während die Hintergrundprüfung noch die Dateigrößen ermittelt. Eine eigene Statuszeile meldet laufende Prüfungen und nicht lesbare Einträge. Ein einzelner Lesefehler bricht die Zählung nicht mehr ab. Unter **Menü → Unterordner** siehst du die direkten Treffer pro Verzeichnis. Die Hauptsumme enthält die Unterordner bereits.

**Die Downloadstatistik verstehen.** Im Downloadfenster zählen auch die vom Downloader verwalteten Infodateien. Eigene Bildordner erscheinen nur in der Hauptstatistik. Deshalb können die Summen voneinander abweichen. Deckende Statistikzeilen verhindern ein Durchscheinen des Fernsehbilds. Fortschrittsbalken und Laufzeit zeigen den Stand des aktuellen Auftrags.

**Nach dem GUI-Neustart im Hintergrund laden.** Öffne die Bouquet- oder Anbieterauswahl und speichere deine Liste. **Plugin-Download** startet den normalen Download, **Timer-Download** öffnet die Rückfrage zum GUI-Neustart. Mit **Zurück** verlässt du die Auswahl. Nach der Bestätigung startet Enigma2 neu. Der erste Downloadversuch folgt etwa 30 Sekunden später. Sind Speicher oder EPG noch nicht bereit, versucht es das Plugin erneut. Ein deaktivierter Zeitplan bleibt nach dem einmaligen Auftrag ausgeschaltet. Bei Abbruch oder Zeitablauf erfolgt kein Neustart.

**Mit der Fernbedienung navigieren.** Pfeil, Nummer und Farbbalken wechseln gemeinsam die Zeile, auch beim Sprung vom letzten zum ersten Eintrag. Beim Markieren einzelner oder aller Bouquets bleibt der Cursor an seiner Position. Eigene Dialoge vermeiden Konflikte mit ChoiceBox, MessageBox und der Anzeige im Frontdisplay. Nach einem Skinwechsel das Plugin schließen und erneut öffnen.

## Installation

**DE** Die Anzeige im Hauptmenü erfordert ein Image mit Unterstützung für Menüerweiterungen. Das Plugin-Menü bleibt unabhängig davon verfügbar.

**EN** Main menu integration requires an image that supports menu extensions. The plugin menu remains available independently.

### Deutsch

Lade die sieben Dateien aus dem Ordner [packages](packages) zusammen auf einen eingehängten USB-Datenträger. Die [installer.sh](installer.sh) im Repository ist identisch mit der Release-Datei. Verwende immer den zur ZIP-Version gehörenden Installer. Die Archive bleiben gepackt.

**Voraussetzungen** openATV mit Enigma2, Python 3 ab 3.9 einschließlich der Basismodule für ZIP, SHA-256 und Dateizugriffe sowie eine interaktive SSH-Sitzung als root. Sichere die Einstellungen und warte das Ende von Aufnahmen und Downloads ab. Vergleiche die Prüfsumme des Installers mit einer vertrauenswürdigen Kopie. Wechsle auf dem Receiver in den Ordner mit den Dateien, hier beispielsweise `/media/usb/sxe-install`.

```sh
cd /media/usb/sxe-install
sha256sum -c SHA256SUMS.txt && sh installer.sh check
```

Fehlt das Plugin, dürfen die 19 Renderer, zwei Converter und `Tools/speedy_xtraTool.py` ganz oder teilweise vorhanden sein. Der Installer akzeptiert je Pfad nur die SHA-256-Werte der geprüften FULL-Stände 8.4 bis 9.2. Er meldet die Anzahl gefundener und zu ersetzender Dateien. Unbekannte Inhalte oder eine offene Updater-Transaktion stoppen die Installation. Nichts manuell löschen.

Bei der Installation werden die erkannten Dateien und ein vorhandener abgeschlossener Updater-Status unter `/usr/lib/enigma2/python/.speedy_xtraEvent-updates/reinstall-…` gesichert und geprüft. Alte Backup-Ordner bleiben erhalten. Nur abweichende Komponenten werden ersetzt. Bei abweichender Dateiliste archiviert der Installer die historische Sicherung samt Status unter `historical/`. Der Befehl `sh installer.sh rollback` stellt die geprüften Restdateien wieder her. Das historische Archiv bleibt inaktiv. Bei einer nachträglichen Änderung betroffener Dateien stoppt die Rücksicherung.

Die Vorprüfung zeigt fehlende Abhängigkeiten an. Bei Prüfsummen- oder Versionsfehlern abbrechen. Für die **Neuinstallation auf einem Receiver ohne speedy_xtraEvent** gilt folgender Befehl.

```sh
sh installer.sh install
```

Für das **Update von 8.4, 8.5, 8.6, 8.7, 8.8, 8.9, 9.0 oder 9.1** gilt stattdessen folgender Befehl.

```sh
sh installer.sh update
```

Bestätige die angezeigte Aktion mit **JA**. Falls erforderlich, bezieht der Installer Requests, Pillow, Python-Zusatzmodule und CA-Zertifikate per `opkg` aus den konfigurierten Paketquellen. Er prüft die Importe, TLS sowie JPEG und PNG erneut. Scheitert das, bleiben die Plugin-Dateien unverändert und die GUI läuft weiter. Bei erfolgreicher Prüfung stoppt der Installer die laufende GUI und startet sie nach dem Vorgang wieder.

Einstellungen, API-Schlüssel, eigene Bouquets und Bilder bleiben beim Update erhalten. Vor dem Austausch sichert der Updater die verwalteten Dateien. Mit `sh installer.sh rollback` stellst du die letzte gesicherte Version wieder her. Nach einer Neuinstallation entfernt der Befehl nur die dabei angelegten, unveränderten Dateien. Gemeinsam genutzte Systempakete bleiben installiert. Bei einer unterbrochenen Transaktion verwende `sh installer.sh recover`. Bewahre den Installer und die zugehörigen ZIPs auf.

### English

Copy all seven files from the [packages directory](packages) to a mounted USB drive. The [root installer](installer.sh) matches the release asset. Use the installer supplied with your ZIP version. Leave both archives intact.

**Requirements** openATV with Enigma2, Python 3.9 or later including the basic ZIP, SHA-256 and filesystem modules, and an interactive root SSH session. Back up your settings and wait for recordings and downloads to finish. Check the installer digest against a trusted copy. On your receiver, change to the directory containing the files and run the checks.

```sh
cd /media/usb/sxe-install
sha256sum -c SHA256SUMS.txt && sh installer.sh check
```

If the plugin is missing, some or all of the 19 renderers, two converters and `Tools/speedy_xtraTool.py` may remain. Each path must match a verified 8.4–9.2 FULL checksum. Unknown content or an unfinished updater transaction blocks installation. Do not delete the old files. Installation backs up and verifies recognized files and the inactive updater state under `/usr/lib/enigma2/python/.speedy_xtraEvent-updates/reinstall-…`. It only replaces differing components. If the managed file list differs, the installer archives the historical backup and its state under `historical/`. Rollback restores verified components, leaves that archive inactive and stops on conflicting changes.

The check reports missing dependencies. Stop on any checksum or version error. For a **fresh installation without speedy_xtraEvent** use the following command.

```sh
sh installer.sh install
```

For an **upgrade from 8.4, 8.5, 8.6, 8.7, 8.8, 8.9, 9.0 or 9.1**, use this command instead.

```sh
sh installer.sh update
```

Confirm with **YES**. If required, the installer uses `opkg` and your configured feeds to install Requests, Pillow, Python modules and CA certificates. It checks imports, TLS, JPEG and PNG support again before stopping a running GUI. If dependency installation fails, the plugin files stay unchanged. After the operation, the installer restarts a GUI that was previously running.

Updates preserve settings, API keys, custom bouquets and artwork. The updater backs up managed files before replacing them. Run `sh installer.sh rollback` to restore the previous version or undo a fresh installation. The latter removes only unchanged files created during that installation. Shared system packages remain installed. Use `sh installer.sh recover` for an interrupted transaction. Keep the matching installer and ZIP files.

## Online-Update

**DE** Ab der Update-Oberfläche 8.7 erscheint nach erfolgreicher Installation die Frage nach dem GUI-Neustart. Die Anzeige nennt die vorherige und die installierte Version. „Nein“ ist vorausgewählt. Grün oder OK öffnet die Frage bei Bedarf erneut. Bei einem Fehler gibt es keinen Neustart. Die laufende Oberfläche 8.6 zeigt beim Wechsel auf 8.7 noch den bisherigen Hinweis. Für die neue Abfrage schon bei diesem Wechsel gibt es eine [optionale Erweiterung](tools/README.md).

**EN** The 8.7 update screen offers a GUI restart only after successful installation. It displays both versions and defaults to No. Green or OK reopens the question. The running 8.6 screen still uses its manual restart notice. The [optional extension](tools/README.md) provides the new prompt during this transition.

**DE** Unter **Menü → Aktualisieren** die angebotene Version prüfen und mit Grün bestätigen. Das gemeinsame UPDATE-ZIP unterstützt die freigegebenen 8.4-, 8.5-, 8.6-, 8.7-, 8.8-, 8.9-, 9.0- und 9.1-Dateistände. Die gelbe Taste öffnet die Rücksicherung. Nach einem Online-Update oder Rollback die GUI neu starten. Wer noch 8.2 oder 8.3 verwendet, benötigt zuerst die separate Migration auf 8.4.

**EN** Open **Menu → Update**, review the offered version and confirm with Green. The same UPDATE ZIP supports the 8.4, 8.5, 8.6, 8.7, 8.8, 8.9, 9.0 and 9.1 baselines. Yellow opens rollback. Restart the GUI after an online update or rollback. Versions 8.2 and 8.3 require the separate migration to 8.4 first.

---

**© speedy005 · Author / Autor** · [GitHub](https://github.com/speedy005)  
Based on / Auf Basis von xtraEvent v7.1 by digiteng, kitte888 and mnasr.  
[Copyright and distribution notice · Urheber- und Weitergabehinweise](usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent/NOTICE.txt)

[full]: packages/speedy_xtraEvent-9.2-FULL.zip
[update]: packages/speedy_xtraEvent-9.2-Update.zip
[sums]: packages/SHA256SUMS.txt

[release]: RELEASE-NOTES.md
