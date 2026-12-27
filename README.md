# speedy_xtraEvent 8.2

Artwork and programme information for Enigma2. The main screen places the version beside a PNG signal indicator in HD, Full HD and WQHD, with both standard and transparent skins.

## Connection indicator

Green bars mean that a background TCP connection succeeded. Crossed grey bars mean both checks failed. The indicator stays hidden until the first result. The receiver checks 8.8.8.8 on port 53 and, if necessary, 1.1.1.1 on port 443. A firewall may block these destinations. This test does not measure signal strength or check individual artwork providers.

Checks repeat after 30 seconds online and 10 seconds offline. Hiding or closing the window stops refreshes. The openATV layout fix introduced in 8.1 remains in place.

## Image statistics

The right panel counts non-empty picture files by extension under the configured plugin cache. Each top-level folder includes its descendants. Select Subfolders in the menu to see individual nested paths and their direct counts. These do not add to the total a second time. Long lists turn pages every six seconds. A dash means the storage could not be checked. Symlinks and metadata files are skipped.

Updates run in the background on opening the screen, after changes and every 30 seconds while visible. The two cleanup actions require confirmation and operate only on image files in known plugin artwork folders. Custom folders are counted but excluded from cleanup.

## Update from 8.1

Once released, use the built-in updater and confirm version 8.2. It checks the GitHub asset digest and managed files, creates a backup and supports rollback. Restart the GUI after installation or rollback. The release asset is `speedy_xtraEvent-8.2-Update.zip`. It requires an existing 8.1 installation.

## Deutsch

Im Hauptbildschirm steht die Version direkt neben den Signalbalken. Grün bedeutet erreichbar, durchgestrichene graue Balken bedeuten, dass beide Verbindungsversuche fehlgeschlagen sind. Die Anzeige prüft die Erreichbarkeit der oben genannten Ziele, nicht die Empfangsstärke. Die Prüfung pausiert bei ausgeblendetem Fenster. Nach dem Update oder der Wiederherstellung die Oberfläche neu starten.

Unter dem Bild stehen die Anzahl pro Bildordner und die Gesamtsumme. Die Hauptordner enthalten alle Bilder ihrer Unterordner. Über Menü → Unterordner sind die direkten Dateizahlen je Unterordner abrufbar. Die Detailansicht zählt die Bilder nicht erneut zur Gesamtsumme. Lange Listen blättern nach sechs Sekunden weiter. Gezählt werden nicht leere Dateien anhand ihrer Bildendung. Bei nicht erreichbarem Speicher erscheint ein Strich. Löschaktionen erfordern eine Bestätigung.

See NOTICE.txt for credits and distribution restrictions.

The download panel counts six categories including metadata. The main panel counts only images. Progress tracks titles processed, including skipped titles. Time is elapsed, not an estimate.
