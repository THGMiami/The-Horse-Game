# Pferdegrafiken

Drei Dateien, genau so benannt:

- `hannoveraner-fuchs.png`
- `hannoveraner-brauner.png`
- `hannoveraner-rappe.png`

Format: PNG mit transparentem Hintergrund, 1200 × 900 Pixel (4:3).
Alle in gleicher Pose, Blickrichtung und Größe, möglichst unter 500 KB.
Fehlt eine Datei, zeigt das Spiel nur den Farbpunkt.

## Quellen und Ebenen

Die Grafiken werden aus `grafik/horse.py` erzeugt (`cd grafik && python3 horse.py`, braucht Playwright).
Die SVG-Dateien daneben haben benannte Ebenen: `fell`, `beine-dunkel`, `schweif`, `maehne`, `kopf`.
Für später sind `abzeichen` (weiße Male) und `ausruestung` noch leer.
Mähnen- und Schweiffarbe stehen je Fellfarbe in der Tabelle `COATS`.
