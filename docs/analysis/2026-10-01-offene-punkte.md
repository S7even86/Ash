# Offene Punkte – Stand 1. Oktober 2026, abends

Gesammelt vor dem PC-Neustart. Reihenfolge: zuerst, was du entscheiden oder testen musst, dann bekannte Lücken.

## A. Wartet auf dich

1. **Handtest Woche 6 (Paket 6)** auf der Seite „Ash Testlauf Woche 6“: Bisher sind 13 von 33 Punkten erledigt. Neu sind **x1–x8** (Wetter sichtbar). Danach exportiere ich die Tabellen, committe und setze den Tag `week-06`.
   Seite: https://claude.ai/artifact/Mdb9JPySvGgoQkXc6Apzdf
   Wichtig: Play neu starten. Der Regen-Fix (Befund 9: „klar, aber es regnet“) wirkt erst in einem neuen Play.
2. **Ich-Sicht: Haltung und Blickfeld wählen** (Paket 7). Antwort z. B. „3 und 100“.
   Seite: https://claude.ai/artifact/FSMcvYL2PKecxkfsVZE2Cm
3. **Wetter-Optik beurteilen** (Seite „Ash Wetter-Vergleich“): Nebel morgens ist eher kräftig – soll er schwächer werden?
   Seite: https://claude.ai/artifact/VgnqKZVp83PkrdhLEBP659
4. **Heute Abend: Karte bauen** – Banditenlager im Tal (läuft über die Session „Fragen“; TargetPoints `Bandit_Nah_1..3`, `Bandit_Bogen_1..2`, `Bandit_Anfuehrer`).

## B. Paket 6 – bekannte Lücken (dir schon gesagt)

- Die Figur legt sich dort hin, wo sie steht, nicht ins Bett.
- Körpertemperatur und Müdigkeit je Spieler werden nicht gespeichert (→ Paket 8).
- Ein Bett gibt man nur durch Abbauen wieder frei.
- Die Symbole „Unterkühlt“, „Frierend“ und „Erschöpft“ sind ESRPG-Platzhalter.
- Die Anzeige oben rechts bleibt sichtbar, wenn ESRPG-Menüs offen sind.

## C. Wetter – bekannte Lücken / Optionen

- **Keine Aufprall-Spritzer** als Partikel (Pfützen haben Regenringe). Machbar, aber ein eigenes, größeres System.
- **Gewitter/Blitz** aus UMSP (gekauft) – „später“ vereinbart.
- **Weit entfernte Fichten** bleiben im Winter grün (Fernansicht `MA_Imposter` passt technisch nicht zur Schnee-Funktion).
- **Holzkisten** (mit Gurten) bekommen keinen Schnee – Material noch nicht zugeordnet.
- **Später beitretende Spieler** sehen zuerst trockenen Boden, der dann nass wird (Nässe rechnet jeder Rechner selbst).
- **Testkarte nachts** heller als das Tal (dort Auto-Belichtung, im Tal MGE-Belichtung) – nur Testkarte.
- **Hersteller-Materialien** (MGE-Grundmaterialien, Gras, Stroh, Fichten) sind per Skript verändert und nicht in git. Nach einer Neuinstallation eines Pakets: `Tools/setup_weather_ground.py` erneut ausführen. Sicherungen: `Ash/Saved/VendorBackup/2026-10-01/`, Originale auf `I:\MedievalGameEnvironment\Content`.

## D. Paket 7 (Kampf) – vorbereitet, nicht begonnen

- Ich-Sicht-Halte-Pose nach deiner Wahl ins echte Spiel einbauen. Beim Zuschlagen die Hand loslassen, damit der Schwung durchs Bild geht. Die Hand-Position an das Blickfeld anpassen.
- Weiter offen aus Paket 3: Körper-Ausrichtung für Mitspieler in der Ich-Sicht auf dem Server, Blickgrenzen ±80°.
- Ideen aus dem Hyper-Bericht (`docs/reference/hyper-pakete.md`): Lock-on, Trefferreaktion nach Richtung, Block nur von vorn.

## E. Andere Session („Fragen“ / Lager)

- AshLager: erster Durchlauf mit dem Wolf (Animal Variety Pack) – Plan `docs/superpowers/plans/2026-09-30-ash-lager.md`, noch nicht umgesetzt.
- Ungespeicherte Dateien der anderen Session liegen auf der Platte (Lager-Plan/-Spec, `mesh-quellen.md`, Slice-Plan/-Spec, `Tools/lager_probe.py`, `Tools/check_vendor_migration.py`).

## F. Editor-Hinweis

- `ABP_Jess_MH` erscheint im Editor manchmal als ungespeichert, das kommt nur von Lese-Zugriffen. Immer **„Don't Save“** wählen.
