# speedy_xtraEvent 8.8

## Vorbereitet am 01.01.2027

- Grundlage ist das FULL-Archiv 8.7 aus dem Original-Manager in Downloads. Die vier bestehenden Skin-IDs und die unveränderlichen Updater-Dateien bleiben erhalten.
- Zehn Designs für Hauptmenü, Downloads, manuelle Suche und Bouquets. Die beiden XML-Varianten je Auflösung werden über die vorhandenen Loader geprüft. Die 96 Vorlagen bleiben im Paket. Sechs Designs entstehen beim Laden aus diesen Vorlagen.
- Enigma2 stellt Regular, Label, Progress, ClockToText, EventName und ServiceName bereit. Der Installer prüft Python 3, Requests und Pillow. Die Beispiel-Panels benötigen keine zusätzlichen Laufschriftmodule.
- Die sieben Dateien in packages gehören zusammen. Das Delta enthält alle Änderungen gegenüber mindestens einer der vier Basen. Die Schutzprüfungen von 8.7 bleiben aktiv.

## Offen vor Freigabe

1. Auf einem Testreceiver HD, Full HD und WQHD prüfen. Für jeden Skin Kopfzeile, Listenfokus, Bildvorschau, Tasten, arabische Schrift und Abschnittswechsel kontrollieren. Die gelieferten Beispiel-Panels im jeweiligen Zielskin testen.
2. FULL auf einer sauberen Testinstallation und Delta auf 8.7 prüfen. Einstellungen, Bildcache, Neustart mit Ja und Nein sowie Rollback kontrollieren.
3. Erst nach Freigabe den Original-Manager unter Downloads verwenden. Quelle ist der Ordner Quelle auf D:. Vor Veröffentlichung die sieben Dateien und den Zielbestand erneut abgleichen. Keine Signierung oder Veröffentlichung im Rahmen dieser Vorbereitung.
