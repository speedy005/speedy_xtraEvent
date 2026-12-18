# 🎬 speedy_xtraEvent 7.5

### Bring your Enigma2 experience to life.

**Posters · Backdrops · Banners · Logos · Movie Information**

![Version](https://img.shields.io/badge/Version-7.5-blue)
![Platform](https://img.shields.io/badge/Platform-Enigma2-orange)
![Python](https://img.shields.io/badge/Python-2%20%7C%203-green)
![Resolution](https://img.shields.io/badge/Resolution-HD%20%7C%20FHD%20%7C%20WQHD-purple)

**🇩🇪 Deutsch | 🇬🇧 English**

---

# 🇩🇪 Deutsch

## 🎥 Dein TV-Erlebnis. Visuell aufgewertet.

**speedy_xtraEvent** erweitert Enigma2 um eine moderne, bildbasierte Darstellung von Filmen, Serien und TV-Sendungen.

Hochwertige Poster, Backdrops, Banner, Logos und zusätzliche Filminformationen verwandeln kompatible Skins in eine attraktive Multimedia-Oberfläche.

## 🚀 Highlights

- Automatischer und manueller Bilderdownload
- Poster, Backdrops, Banner und Logos
- Erweiterte Film- und Serieninformationen
- Unterstützung verschiedener Online-Datenbanken
- Zeitgesteuerte Downloads
- Individuelle API-Schlüssel
- Mehrsprachige Benutzeroberfläche
- Unterstützung für HD, FHD und WQHD
- Individuelle Speicherpfade
- Eigenständige speedy_xtraEvent-Renderer und Converter
- Python-2- und Python-3-Kompatibilität als Entwicklungsziel

## 🛡️ Neu in Version 7.5

### Intelligentes Cache-Management

- Dauerhafter Cache-Index
- SHA256-basierte Dateiprüfung bei geschützten Löschvorgängen
- Erkennung mehrdeutiger Dateinamen
- Schutz vor unbeabsichtigtem Überschreiben
- Verbesserte Behandlung von Sonderzeichen und Umlauten
- Schutz vorhandener Bilder und Benutzerdaten
- Wiederherstellungsmöglichkeiten bei fehlgeschlagenen Dateioperationen

### Sichere Speicherverwaltung

Die automatische Bereinigung kann aktiviert oder deaktiviert werden.

Bei aktivierter Bereinigung werden ausschließlich dafür vorgesehene eigene Cache-Dateien berücksichtigt, die älter als 72 Stunden sind.

Manuelle Löschvorgänge erfordern eine ausdrückliche Bestätigung.

## 🌐 Unterstützte Datenquellen

Je nach Konfiguration stehen verschiedene Anbieter zur Verfügung:

| Anbieter | Inhalte |
|---|---|
| TMDB | Filme, Serien, Bilder und Informationen |
| TVDB | Serieninformationen und Bilder |
| Fanart.tv | Poster, Backdrops, Banner und Logos |
| OMDb | Film- und Serieninformationen |
| TVmaze | Serieninformationen und Bilder |
| ElCinema | Arabische Film- und Serieninformationen |

Einige Anbieter benötigen eigene API-Schlüssel. Die Verfügbarkeit der Inhalte hängt vom jeweiligen Anbieter ab.

## 🖥️ Bildschirmauflösungen

| Auflösung | Pixel |
|---|---|
| HD | 1280 × 720 |
| FHD | 1920 × 1080 |
| WQHD | 2560 × 1440 |

Die Darstellung setzt einen kompatiblen Skin mit entsprechenden speedy_xtraEvent-Renderern voraus.

## 📂 Speicherstruktur

Empfohlener Basispfad:

`/media/usb/poster/`

speedy_xtraEvent ergänzt seinen eigenen Unterordner automatisch.

    /media/usb/poster/
    └── speedy_xtraEvent/
        ├── poster/
        ├── backdrop/
        ├── banner/
        ├── logo/
        └── weitere Cache-Verzeichnisse/

**Wichtig:** Im Plugin nur den Basispfad einstellen.

## ⚙️ Einstellungen

Die Plugin-Einstellungen werden in folgender Datei gespeichert:

`/etc/enigma2/settings`

Konfigurationspräfix:

`config.plugins.speedy_xtraEvent.`

Beispiel:

    config.plugins.speedy_xtraEvent.loc=/media/usb/poster/
    config.plugins.speedy_xtraEvent.deletFiles=False

Persistente Plugin-Daten:

`/etc/enigma2/speedy_xtraEvent/`

API-Schlüssel sollten niemals öffentlich weitergegeben werden.

## 📦 Installation

1. Vorhandene Plugin-Dateien und Einstellungen sichern.
2. Das speedy_xtraEvent-Archiv entpacken.
3. Die Dateien entsprechend der enthaltenen Verzeichnisstruktur auf den Receiver übertragen.
4. Enigma2 neu starten.
5. Speicherpfad, Datenquellen und API-Schlüssel konfigurieren.

## 🔄 Migration von xtraEvent

speedy_xtraEvent verwendet eigene Plugin-Namen, Konfigurationseinträge und Cache-Verzeichnisse.

Vorhandene Bilder können nach einer gesicherten Migration weiterverwendet werden.

Vor der Umstellung sollten alle Einstellungen und Bilder gesichert werden.

## 🧪 Entwicklungs- und Teststatus

- Python 2.7 und Python 3 lokal getestet
- Native Praxistests auf GigaBlue Quad 4K Pro mit openATV
- Cache-Integritäts- und SHA256-Prüfungen
- Tests für Dateioperationen und Wiederherstellung
- Prüfungen für mehrdeutige Dateinamen
- HD-, FHD- und WQHD-Layoutprüfungen

Weitere Receiver-, Image- und DreamOS-Kompatibilitätsprüfungen stehen teilweise noch aus.

Die jüngsten Titelkorrekturen für Abkürzungen wie A.I. und S.W.A.T. befinden sich in der abschließenden Receiver-Abnahme.

---

# 🇬🇧 English

## 🎥 Your TV experience. Visually enhanced.

**speedy_xtraEvent** enhances Enigma2 with a modern, artwork-driven presentation of movies, TV series and television programmes.

High-quality posters, backdrops, banners, logos and additional movie information transform compatible skins into an attractive multimedia interface.

## 🚀 Highlights

- Automatic and manual artwork downloads
- Posters, backdrops, banners and logos
- Extended movie and TV series information
- Multiple online metadata providers
- Scheduled downloads
- Custom API keys
- Multilingual user interface
- HD, FHD and WQHD support
- Custom storage locations
- Dedicated speedy_xtraEvent renderers and converters
- Python 2 and Python 3 compatibility as a development goal

## 🛡️ What's new in version 7.5?

### Intelligent cache management

- Persistent cache index
- SHA256-based file verification for protected deletion operations
- Ambiguous filename detection
- Protection against accidental overwriting
- Improved handling of special characters and accented letters
- Protection of existing artwork and user data
- Recovery mechanisms for failed file operations

### Safe storage management

Automatic cache cleanup can be enabled or disabled.

When enabled, cleanup considers only eligible plugin-owned cache files older than 72 hours.

Manual deletion operations require explicit confirmation.

## 🌐 Supported metadata providers

| Provider | Content |
|---|---|
| TMDB | Movies, TV series, artwork and metadata |
| TVDB | TV series information and artwork |
| Fanart.tv | Posters, backdrops, banners and logos |
| OMDb | Movie and TV series information |
| TVmaze | TV series information and artwork |
| ElCinema | Arabic movie and TV series information |

Some providers require personal API keys. Content availability depends on the respective provider.

## 🖥️ Supported resolutions

| Resolution | Pixels |
|---|---|
| HD | 1280 × 720 |
| FHD | 1920 × 1080 |
| WQHD | 2560 × 1440 |

A compatible skin using the appropriate speedy_xtraEvent renderers is required.

## 📂 Storage structure

Recommended base directory:

`/media/usb/poster/`

The plugin automatically adds its own speedy_xtraEvent subdirectory.

    /media/usb/poster/
    └── speedy_xtraEvent/
        ├── poster/
        ├── backdrop/
        ├── banner/
        ├── logo/
        └── additional cache directories/

**Important:** Configure only the base directory in the plugin settings.

## ⚙️ Configuration

Plugin settings are stored in:

`/etc/enigma2/settings`

Configuration prefix:

`config.plugins.speedy_xtraEvent.`

Example:

    config.plugins.speedy_xtraEvent.loc=/media/usb/poster/
    config.plugins.speedy_xtraEvent.deletFiles=False

Persistent plugin data:

`/etc/enigma2/speedy_xtraEvent/`

Never share your personal API keys publicly.

## 📦 Installation

1. Back up your existing plugin files and settings.
2. Extract the speedy_xtraEvent archive.
3. Transfer the files to your receiver using the included directory structure.
4. Restart Enigma2.
5. Configure your storage location, metadata providers and API keys.

## 🔄 Migration from xtraEvent

speedy_xtraEvent uses its own plugin names, configuration entries and cache directories.

Existing artwork can be reused following a backed-up migration.

Always back up your settings and artwork before migrating.

## 🧪 Development and testing

- Local Python 2.7 and Python 3 testing
- Native testing on GigaBlue Quad 4K Pro with openATV
- Cache integrity and SHA256 verification
- File operation and recovery testing
- Ambiguous filename testing
- HD, FHD and WQHD layout testing

Additional receiver, image and DreamOS compatibility testing remains pending.

The latest title-handling corrections for abbreviations such as A.I. and S.W.A.T. are awaiting final receiver validation.

---

## 🙏 Credits

Based on the original xtraEvent project by **digiteng**, with contributions and modifications by **mnasr** and other contributors.

Further development, integration, testing and maintenance by **speedy005**.

Thanks to the entire Enigma2 community, skin developers, testers and everyone contributing ideas and feedback.

## ⚖️ Legal notice

All trademarks, movie posters, artwork and metadata belong to their respective owners.

Third-party services are subject to their own terms of use. Original copyright and attribution notices must be preserved. Redistribution rights for third-party components must be respected.

---

### ❤️ Developed for the Enigma2 community

**speedy_xtraEvent — More than just a TV programme.**

Enjoy your receiver. Enjoy your skin. Enjoy speedy_xtraEvent.

**Made with passion by speedy005.**
