![speedy_xtraEvent • Enigma2 • Smart Artwork](docs/media/cinema.svg)

[English](README.md) · **Deutsch**

[![9.3](docs/media/version.svg)](RELEASE-NOTES.md) [![Downloads](docs/media/download.svg)](#downloads) [![Enigma2](docs/media/platform.svg)](#kompatibilität) [![Nichtkommerziell · Rechte](docs/media/license.svg)](usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent/NOTICE.txt)

# speedy_xtraEvent 9.3

Poster, Banner, Hintergründe, Logos und Besetzungsbilder für deinen Enigma2-Programmführer. Wähle das passende Motiv mit der Fernbedienung und schütze deine Favoriten.

[Installation](#installation) · [Smart Artwork](#smart-artwork) · [Skins](#skins) · [Downloads](#downloads) · [FAQ](#faq) · [Support](#support)

## Installation

> **Nichtkommerzielles Projekt** · Laut Projektleitung haben kitte888 und mnasr der Weiterentwicklung und Veröffentlichung zugestimmt. Für Inhalte Dritter gelten eigene Bedingungen. [Urheber und Rechte](usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent/NOTICE.txt) · Der Installationsbefehl setzt das veröffentlichte Release `v9.3` voraus.

### Ein Befehl in PuTTY

Verbinde dich per SSH als root. Sichere die Einstellungen und warte das Ende von Aufnahmen und Downloads ab. Kopiere nach der Veröffentlichung die ganze Zeile aus der vertrauenswürdigen README von **9.3**.

```sh
python3 -IB -c 'import urllib.request as u,ssl,hashlib,tempfile,pathlib,subprocess,sys;R=u.HTTPRedirectHandler;r=R.redirect_request;R.redirect_request=lambda s,q,f,c,m,h,x:r(s,q,f,c,m,h,x) if x.startswith("https://") else None;b=u.urlopen("https://github.com/speedy005/speedy_xtraEvent/releases/download/v9.3/installer.sh",context=ssl.create_default_context(),timeout=30).read(131073);hashlib.sha256(b).hexdigest()=="22a44004fd13547833b82d678b46b3320606223a429ea5ec4fc72eca06123c00" or sys.exit("STOP: SHA-256");d=tempfile.TemporaryDirectory(dir="/tmp");p=pathlib.Path(d.name)/"installer.sh";p.write_bytes(b);sys.exit(subprocess.call(["/bin/sh",str(p),"auto"]))'
```

**Bestätige mit `JA` oder `YES`**, wenn die Oberfläche neu starten darf. Jede andere Antwort bricht ab. Der Befehl prüft den Installer vor dem Start gegen den eingebetteten SHA-256-Wert. Der Installer prüft das Paket gegen einen eigenen festen Prüfwert. Beide Downloads verwenden HTTPS.

| Receiver | Aktion |
|---|---|
| Neuinstallation | FULL |
| 8.4 bis 9.2 | Kumulatives Delta |
| 9.3 | Nur prüfen |
| Unbekannte oder veränderte Dateien | Anhalten und Meldung prüfen |

Öffne nach dem Neustart **Plugins → speedy_xtraEvent**. Wähle einen beschreibbaren Bildspeicher und die Bouquets. Aktiviere die gewünschten Anbieter und trage bei Bedarf eigene Schlüssel ein.

## Smart Artwork

Öffne **MENU → Bildverwaltung**. Zur Auswahl stehen die ersten 100 EPG-Einträge des aktuellen Senders.

| Fernbedienung | Aktion |
|---|---|
| ↑ ↓ / ← → | Sendung / Bildart |
| OK | Nächstes Motiv vorab ansehen |
| 🟢 Grün | Vorschau speichern |
| 🟡 Gelb | Bild schützen oder entsperren ★ |
| 🔵 Blau | Titel, Jahr oder Anbieter-ID korrigieren |
| MENU | Fehlende Bilder reparieren, Speicher prüfen und Profile verwalten |

| Funktion | Verhalten |
|---|---|
| Internationale Suche | Verwendet verfügbare Originaltitel, Jahresangaben und IDs. Deutsche Grafiken haben Vorrang vor englischen. |
| Lokale Namen | EPG-Schreibweise, Umlaute und Teilnummern bleiben erhalten. Alte Dateinamen werden ohne Umbenennung gesucht. |
| Bildgröße | Optional Banner mit 920 × 220 und Poster mit 275 × 385 Pixeln. Proportionen bleiben erhalten. |
| Hauptmenü | Optionaler Eintrag. Der Zugang über das Plugin-Menü bleibt erhalten. |

Neue manuelle Suchen nutzen jeweils einen eigenen Vorschauordner. Die Bildlöschung über die gelbe Taste und die Ziffern 1–3 im Downloadbildschirm erfordert eine Bestätigung. Geschützte Bilder bleiben erhalten.

**Beispiel** — Aus `Tatort (2026)` wird `Tatort 2026.jpg`. `Spiderman I`, `Spiderman 1` und `Der Hannes Teil 1` behalten ihre Teilnummern.

[Smart Artwork im Detail](docs/SMART-9.0.md) · [Bildgrößen](docs/BILDER.md) · [Hauptmenü](docs/HAUPTMENUE.md)

## Skins

**Schrift und Farben → OK** öffnet den Designer. Wähle Global oder den aktiven Skin. ↑ ↓ wählt die Zeile, ← → ändert den Wert. Die Vorschau zeigt 17 Gruppen, darunter Uhrzeit, Filmtitel, Statistik und vier Farbtasten. Wähle Farbe, relative Größe, verfügbare Schriftart und Schriftstil. Gelb setzt den gewählten Bereich zurück, Grün speichert und Rot verwirft. Öffne den Bildschirm danach erneut.

| Skin | Farbwelt |
|---|---|
| Original 1 | 🔵 Atlas |
| Original 2 | 🟣 Studio |
| Neon Future | 🩵 Cyan |
| Cinema Premium | 🟠 Amber |
| Fjord | 🔵 #8EDFFF |
| Jade | 🟢 #82F6C1 |
| Ruby | 🔴 #FFABC5 |
| Solar | 🟡 #FFCF54 |
| Iris | 🟣 #DFAAFF |
| Graphite | ⚪ #F4F6FA |

**Archivbild · 9.0** — Die Downloadansicht zeigt die damalige Oberfläche.

[![Download • 9.0](docs/media/download-9.0.jpg)](docs/media/download-9.0.jpg)

<details>
<summary>Vier historische Layoutvorschauen mit Beispieldaten (8.4)</summary>

[Atlas](docs/skins/atlas.png) · [Studio](docs/skins/studio.png) · [Neon](docs/skins/neon.png) · [Cinema](docs/skins/cinema.png)

</details>

## Kompatibilität

| Voraussetzung | Details |
|---|---|
| Enigma2 | Python ab 3.9, übliche Modulpfade und interaktive Root-Shell |
| Online-Installation | TLS, aktuelle Stammzertifikate, korrekte Receiver-Uhrzeit und beschreibbares /tmp |
| Abhängigkeiten | Requests, Pillow und Standardmodule. Automatische Nachinstallation benötigt funktionierende opkg-Paketquellen. |
| Oberfläche | SysV init 4/3 oder aktiver systemd-Dienst enigma2.service |
| Anzeige | HD 1280 × 720, FHD 1920 × 1080, WQHD 2560 × 1440 |

Die openATV-Verzeichnisstruktur und die OpenPLi-Menüschnittstelle wurden simuliert. Die Kompatibilität mit dem konkreten Receiver muss im Betrieb geprüft werden.

English · Deutsch · Français · Español · Italiano · Português · Türkçe · Русский · Polski · Ελληνικά · العربية

## Downloads

[**FULL ZIP**](packages/speedy_xtraEvent-9.3-FULL.zip) · [**Delta ZIP**](packages/speedy_xtraEvent-9.3-Update.zip) · [Installer](packages/installer.sh) · [SHA-256](packages/SHA256SUMS.txt)

[Changelog](CHANGELOG.md) · [Release notes](RELEASE-NOTES.md)

### Offline-Installation und Wiederherstellung

Kopiere [alle sieben Dateien](packages) in denselben Ordner und öffne ihn in der SSH-Shell. Prüfe zuerst den Installer gegen den vertrauenswürdigen Prüfwert.

```sh
echo "22a44004fd13547833b82d678b46b3320606223a429ea5ec4fc72eca06123c00  installer.sh" | sha256sum -c - && sha256sum -c SHA256SUMS.txt && sh installer.sh check
```

Wähle erst nach erfolgreicher Prüfung **eine** Aktion in diesem Ordner.

| Aktion | SSH |
|---|---|
| Neuinstallation | `sh installer.sh install` |
| Update 8.4–9.2 | `sh installer.sh update` |
| Letzte Änderung zurücknehmen | `sh installer.sh rollback` |
| Abgebrochenen Vorgang reparieren | `sh installer.sh recover` |

**Am Receiver** — MENU → Aktualisieren sucht neue Versionen. Grün bestätigt das Update, Gelb öffnet die Rücknahme. Starte die Oberfläche anschließend neu.

## FAQ

**Keine Bilder?** Prüfe Datenträger, EPG-Einträge, Bouquets und Anbieterzugänge. Mit Blau kannst du eine falsche Zuordnung korrigieren.

**Download oder Prüfsumme fehlerhaft?** Halte an. Prüfe Release-Version, Systemzeit und Stammzertifikate. Lass TLS und Prüfsummenprüfung aktiviert.

**Wo sind die Skins?** Wähle den Skin in den Plugin-Einstellungen. Die Schriften hängen vom Receiver ab. Der Designer begrenzt Größen anhand des verfügbaren Platzes.

## Support

Auf der [Projektseite](https://github.com/speedy005/speedy_xtraEvent) findest du die Kontaktmöglichkeiten. Nenne Receivermodell, Image-Version, Plugin-Version und Schritte zum Nachstellen. Entferne Passwörter, API-Schlüssel und private Daten aus Protokollen.

Danke an die **Enigma2-Community** für Tests, Übersetzungen und Rückmeldungen. Basierend auf xtraEvent 7.1 von digiteng, kitte888 und mnasr.

© speedy005 · Weiterentwicklung, Integration, Tests und Wartung. Die Urhebervermerke der jeweiligen Beiträge bleiben erhalten. · [Rechte und Weitergabe](usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent/NOTICE.txt)
