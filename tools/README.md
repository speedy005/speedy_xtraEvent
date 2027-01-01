# Hinweise zu 8.9

Für das kumulative Delta 8.4 bis 8.8 ist kein zusätzlicher Dialog erforderlich. Das historische Hilfsprogramm unten gehört ausschließlich zum Übergang auf 8.7.

# Optionaler Übergang von 8.6 auf 8.7

Die Oberfläche, die das Update startet, bleibt bis zum Ende geladen. Das reguläre Update aus 8.6 funktioniert ohne Zusatz. Es zeigt noch den bisherigen Hinweis zum manuellen GUI-Neustart. Ab der geladenen Oberfläche 8.7 ist der neue Dialog eingebaut.

Für die Sofortabfrage schon beim Wechsel aus 8.6 gibt es die separate Erweiterung SpeedyUpdate86. Sie nutzt den vorhandenen Online-Updater mit seiner Versions-, SHA-256-, Sicherungs- und Rollback-Prüfung. Das Hilfspaket ist kein Bestandteil der sieben Release-Dateien.

1. Erst verwenden, wenn 8.7 als Latest verfügbar ist. Nur auf einem Receiver mit 8.6 einsetzen. Das ZIP aus dem Ordner Optional verwenden oder im Repository mit `python3 -B tools/bridge86.py ../Optional` erzeugen.
2. Die zugehörige .sha256-Datei mit sha256sum prüfen. Das ZIP lokal entpacken und ausschließlich den neuen Ordner SpeedyUpdate86 unter /usr/lib/enigma2/python/Plugins/Extensions/ einfügen. Vorhandene Ordner nicht ersetzen.
3. Erweiterungsliste neu laden oder die GUI vorab neu starten. Im Plugin-Menü **speedy_xtraEvent 8.6 → 8.7** starten. Mit Grün die Installation bestätigen. Erst nach geprüfter Installation kann die GUI neu gestartet werden. Nein oder Zurück schließt die Frage. Grün oder OK stellt sie erneut.
4. Nach dem Wechsel ist der Zusatz beim nächsten GUI-Start ausgeblendet. Der separate Ordner SpeedyUpdate86 kann anschließend entfernt werden. Den Hauptordner speedy_xtraEvent behalten.

## English

The original 8.6 screen remains loaded during installation and shows the previous manual restart notice. The standard upgrade works without an extension. To see the new prompt on this first transition, verify the optional ZIP, copy only the separate SpeedyUpdate86 folder to /usr/lib/enigma2/python/Plugins/Extensions/, reload the plugin list and select **speedy_xtraEvent 8.6 → 8.7** once 8.7 is Latest. The extension uses the installed updater. After the upgrade and GUI restart, remove only SpeedyUpdate86. The 8.7 interface includes the prompt.
