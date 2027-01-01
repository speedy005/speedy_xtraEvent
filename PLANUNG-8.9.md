# speedy_xtraEvent 8.9

## Umgesetzt – Bildersuche über den Originaltitel

- Deutsche Filmtitel und Seriennamen aus dem EPG automatisch dem englischen beziehungsweise internationalen Originaltitel zuordnen. Das Erscheinungsjahr und verfügbare Film- und Serien-IDs zum Abgleich heranziehen. Bleibt die Zuordnung mehrdeutig, keine fremdsprachige Zuordnung übernehmen und keinen ungeprüften Treffer speichern.
- Poster, Banner, Backdrops und weitere unterstützte Bildarten bei Fanart.tv, TMDB, TVDB und allen weiteren vorhandenen Bildanbietern zusätzlich über den Originaltitel suchen. Bei ID-basierten Anbietern die zugehörige ID für den Bildabruf verwenden.
- Für jede Bildart deutsche Grafiken bevorzugen. Nur wenn keine passende deutsche Grafik verfügbar ist, auf englische Grafiken zurückgreifen.
- Neue Bilder weiterhin nach dem bisherigen Dateinamensschema unter dem deutschen EPG-Titel speichern, damit alle Renderer sie finden. Vorhandene Bilder und Dateinamen unverändert erhalten.

## Prüfkriterien für 8.9

1. Einen Film und eine Serie mit abweichendem Originaltitel testen. Auch Bilder, die nur über den Originaltitel auffindbar sind, müssen unter dem deutschen EPG-Titel abrufbar sein.
2. Bei gleichnamigen Werken und Neuverfilmungen die Zuordnung anhand von Jahr und IDs prüfen. Bei unklarer Zuordnung darf kein Bild eines anderen Werks übernommen werden.
3. Die Sprachauswahl mit deutschen und englischen Treffern sowie mit ausschließlich englischen Treffern prüfen. Bei wiederholtem Download müssen vorhandene Bilder und Dateinamen unverändert bleiben.
4. In allen zehn Skins jeweils unter HD, FHD und WQHD prüfen, ob alle Renderer vorhandene und neu geladene Bilder korrekt anzeigen (30 Kombinationen).

## Freigabeprüfung

Die Offline-Tests decken die Zuordnung, die Wiederverwendung des Bildbestands, alle zehn Skins und die Installation ab. Auf dem Receiver bleiben Bildabrufe mit echten Schlüsseln, die Anzeige im laufenden EPG, der GUI-Neustart und der Rollback zu prüfen. Die Prüfschritte stehen in [qa/README.md](qa/README.md).
