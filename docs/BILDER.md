# Bilder und Diagnose in 9.3

Mit ← und → die Größe wählen und die Einstellungen speichern. In der manuellen Suche zuerst Bildart und Quelle einstellen. Für Banner eignen sich TVDB, Fanart, Bing und Google. Manuell übernommene Banner werden im Bannerordner unter dem Sendungstitel gespeichert.

| Bildart | Ausgabe | Eigene Größenauswahl |
|---|---|---|
| Banner | 920 × 220 px | TVDB, Fanart |
| Poster | 275 × 385 px | TMDB, TVDB, Fanart, IMDb (manuelle Suche) |

Die Einstellung „Anbietergröße“ erlaubt unterschiedliche Größen je Quelle. Ein festes Format in der allgemeinen Zeile „(px)“ gilt für alle Quellen, die Suche im Web und die Bildoptimierung. Bei Bing und Google ändert die manuelle Größenwahl diese allgemeine Einstellung. Die Optimierung kann die Herkunft bestehender Dateien nicht erkennen.

Unter Poster und Banner bleibt die Anbietergröße voreingestellt. Optional lassen sich 275 × 385 Pixel für Poster und 920 × 220 Pixel für Banner speichern. Bei abweichendem Seitenverhältnis entstehen schwarze Ränder. Der Download überspringt vorhandene Dateien. Die ausdrücklich gestartete Bildoptimierung bearbeitet auch vorhandene JPEG-Dateien der ausgewählten Kategorie. Favoriten sind geschützt.

Während großer Downloads bleibt die Bestandsanzeige nach der ersten Zählung bis zum Ende auf dem letzten Stand. Der Fortschritt zählt abgeschlossene Titel einschließlich übersprungener Einträge. 100 % bedeutet, dass die Liste abgearbeitet ist. Fehlende Bilder sind möglich. Eine vorübergehende Netzwerkstörung erlaubt einen zweiten Versuch. Bei einer Anbietersperre pausieren Anfragen an den betroffenen Host.

## Diagnose aktivieren

Unter Einstellungen die Protokollierung einschalten und einen dauerhaft eingebundenen Datenträger wählen. Nach dem Test wieder ausschalten. Unterhalb des eingestellten Pfades liegen im Ordner speedy_xtraEvent die Dateien download-debug.jsonl und gegebenenfalls download-debug.jsonl.1. Jede Datei ist auf 1 MiB begrenzt. Das Protokoll enthält Sendungstitel, Position, Dienst, Ergebnis, Prozessnummer, Speicherwerte in KiB und Threadanzahl. Sendungstitel können persönliche Sehgewohnheiten erkennen lassen. Die Dateien vor einer Weitergabe prüfen. Bei einem Schreibfehler oder einem fehlenden Laufwerk kann die Aufzeichnung fehlen.

Die Uhr zeigt Stunden, Minuten und Sekunden standardmäßig fett. Im Designer lassen sich Schriftstil und Farbe ändern.
