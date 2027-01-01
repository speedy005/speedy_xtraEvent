# Smart Artwork Edition · 9.0

## Bilder auswählen und korrigieren

Im aktivierten Plugin mit MENU die Bildverwaltung öffnen. Sie liest die ersten 100 EPG-Einträge des laufenden Senders. Der Bildspeicher muss angeschlossen und eingerichtet sein. Bei leerem EPG zuerst einen Sender mit Programmdaten auswählen.

| Taste | Funktion |
| --- | --- |
| ↑ ↓ | Sendung wechseln |
| ← → | Poster, Banner oder Hintergrund markieren |
| OK | Alternative laden. Erneut drücken, um weiterzublättern. |
| Grün | Gezeigte Alternative speichern. Ohne Alternative startet die Vorschau. |
| Gelb | Vorhandenes intaktes Bild mit ★ schützen oder Schutz aufheben |
| Blau | Titelkorrektur speichern. Leere Eingabe entfernt die Korrektur. |
| MENU | Reparatur, Speicher, Diagnose, Profile und Sicherung |
| Rot oder EXIT | Schließen und ungespeicherte Vorschau verwerfen |

Für die Suche ist ein eigener TMDB-Schlüssel sinnvoll. Die Anbieter der gewünschten Bildart müssen aktiviert sein. Die Zuordnung prüft das Jahr und bekannte IDs. Einträge wie „S02E04“, „Staffel 3“, „Folge 7“ oder „(Wdh.)“ werden für die Suche bereinigt. Bei leerem deutschen TMDB-Ergebnis folgt eine englische Suche. Originaltitel können auch in anderen Sprachen vorliegen. Bei widersprüchlichen Daten die Zuordnung prüfen. Ein falsch erkanntes Bild bleibt bis zum manuellen Austausch bestehen.

Blau akzeptiert einen Titel oder zusätzlich Jahr und Kennung, getrennt durch senkrechte Striche. Gültig sind beispielsweise „Das Boot | 1981 | movie:387“ oder „Das Boot | 1981 | tt0082096“. Für eine Serie „tv:“ mit der numerischen TMDB-Serien-ID verwenden. Eine manuelle Angabe hat Vorrang vor den EPG-Daten. Die Korrektur gilt für denselben bereinigten deutschen EPG-Titel. Gleichnamige Werke mit identischem Cache-Namen teilen sich weiterhin den Bildplatz. Im Zweifel eine Alternative vor dem Speichern visuell prüfen.

Die Anbieter liefern deutsche, danach englische und zuletzt sprachneutrale Grafiken. Bei TMDB zählt innerhalb einer Sprache zunächst die Breite und dann die Bewertung. Ein Bild wird erst nach dem Dekodieren übernommen. Die Reparatur bearbeitet die drei Bildarten der ausgewählten Sendung. Bei einem fehlgeschlagenen Abruf bleibt eine defekte Datei erhalten. Eine neue Markierung als Favorit oder eine zwischenzeitlich geänderte Datei verhindert die Übernahme.

## Speicher und Diagnose

Der zusätzliche RAM-Cache hält höchstens 128 komprimierte Bilder von jeweils maximal 1 MiB und insgesamt maximal 8 MiB vor. Er arbeitet bei Unterstützung für memfd und /proc/self/fd. Laufende Schreibvorgänge für dasselbe Ziel werden pro Prozess zusammengeführt, indem eine zweite Anforderung entfällt. Im Speicherfenster werden das belegte Bildvolumen, der freie Speicher sowie Anzahl und Größe der Löschkandidaten angezeigt. Abbrechen ist voreingestellt. Nur direkte Bilder in poster, banner, backdrop und logo kommen infrage. Dateien mit mehreren Hardlinks, symbolische Links, geschützte Bilder und Unterverzeichnisse sind ausgenommen.

Die 30-Tage-Regel nutzt Zugriffs-, Änderungs- und Statuszeiten sowie im laufenden Prozess erfasste Abrufe. Bei noatime kann der letzte Zugriff auf dem Datenträger fehlen. Häufig genutzte Bilder vor einer Bereinigung als Favorit markieren. Die automatische Altersbereinigung bleibt auf Metadaten beschränkt.

Die Anbieterstatistik zählt Anfragen pro Bildart und Quelle seit dem Start der GUI. Die Prozentzahl zeigt den Anteil mit mindestens einem passenden Bild. ↓ zählt gespeicherte Downloads, ! die erkannten Fehler. API-Probleme erscheinen auch unter dem Hostnamen mit der letzten Fehlerklasse und dem HTTP-Code. Bei 401 oder 403 Schlüssel und Berechtigung prüfen, bei 429 später erneut versuchen. Die Anzeige enthält keine Schlüssel.

## Zeitplan und Profile

Im erweiterten Menü einen vorhandenen Intervall- oder Uhrzeitplan wählen. Der Nachtmodus erlaubt automatische Starts von 00:00 bis vor 06:00 Uhr Receiverzeit. Tagsüber ausgelassene Termine werden nicht nachgeholt. Bei täglichem Betrieb eine Uhrzeit im Nachtfenster einstellen. Laufende Downloads werden nicht abgebrochen.

Das Profil gilt für die EPG-Sammelsuche. Aus schließt den Sender aus. 5 oder 20 begrenzen die Anzahl der geprüften Sendungen zusätzlich zum globalen Wert. ∞ verwendet den globalen Wert. ↺ entfernt die Regel. Der Sender hat Vorrang vor dem ersten passenden Bouquet. Das Bouquet enthält die beim Speichern erfassten Sender. Nach Änderungen der Senderliste das Profil neu setzen.

## Darstellung und Sicherung

In den erweiterten Einstellungen Akzentfarbe, Schriftgröße von 90 bis 110 % und Transparenz auswählen. Nach dem Speichern das Plugin erneut öffnen. Die Werte 20, 40 und 60 sind hexadezimale Enigma2-Alpha-Werte. Die Einstellung auto verwendet den Skin-Standard. Für lange Texte bei HD eine kleinere Schrift wählen.

Die Bildverwaltung schreibt settings-9.0.json in das eingerichtete Bildverzeichnis von speedy_xtraEvent. Eine erneute Sicherung ersetzt die vorherige Datei nach Bestätigung. Sie enthält Einstellungen, Profile, Favoriten und Titelkorrekturen. Nur eigene unveränderte Sicherungen wiederherstellen und danach die GUI neu starten. Die separate API-Sicherung im Hauptmenü bleibt für Zugangsdaten zuständig. Bilddateien sind separat zu sichern. Vor einem Rollback auf eine ältere Version die 9.0-Einstellungen sichern.

## Offene Praxistests

- [ ] Receiver mit Pillow und echten Tasten prüfen. Aktuellen Sender und Bouquet wechseln, Bilder vorschauen, ersetzen, schützen, reparieren und Zuordnungen wiederherstellen.
- [ ] Mit eigenen Schlüsseln TMDB, TVDB, Fanart.tv, TVMaze, IMDb, TVMovie, Bing, Google und elCinema soweit verfügbar prüfen. Deutsche Titel, Remakes, Serienfolgen, Sprache, fehlende Bilder und gesperrte API-Zugriffe vergleichen.
- [ ] Zehn Skins in HD, FHD und WQHD am Fernseher prüfen, einschließlich Arabisch, großer Schrift, Transparenz, Fokus, Bannerproportionen und aller Renderer und Converter.
- [ ] Nachtzeit, Standby, Umschalten, Last, Speicherverbrauch und abgezogenes USB-Laufwerk unter realen Bedingungen prüfen. Löschvorschau zunächst auf einem Testdatenträger prüfen.
- [ ] FULL, Update von 8.9, Rücksicherung und beide Antworten auf die GUI-Neustartfrage am Receiver prüfen. Nach Veröffentlichung zusätzlich den echten Online-Download prüfen.
