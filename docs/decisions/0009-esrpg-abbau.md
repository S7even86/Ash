# Entscheidung 0009: ESRPG eingefroren, Ersetztes wird schrittweise gelöscht

Datum: 2026-10-08 · Status: **entschieden (S7even): keine ESRPG-Updates mehr; ersetzte ESRPG-Inhalte werden in Runden gelöscht** · Bezug: 0007 (ESRPG-Fassung), 0008 (Interface-Umbauweg), `docs/archiv/esrpg/esrpg-changes.md`

## Frage
Wie entfernen wir nach und nach die ESRPG-Inhalte, die wir selbst neu gemacht haben?

## Entscheidung
- ESRPG bleibt auf der jetzigen Fassung, es wird **nicht mehr aktualisiert** („wir machen unser eigenes Ding“). Damit ist Löschen unter `Content/EasySurvivalRPG` erlaubt; die Upgrade-Sicherheit aus Spec v2 §2 entfällt.
- Nachschlagen bleibt möglich: sauberer Download `E:\Unreal Projekte Clean\EasySurvivalRPGV5`, Fab-Bibliothek, Git-Verlauf.

## Ablauf je Runde
1. Ersetztes ESRPG-Asset per **Replace References** (Content Browser) auf das Ash-Asset umhängen.
2. Skript listet ESRPG-Assets ohne Verweise (Asset Registry); S7even sieht die Liste durch.
3. Löschen auf eigenem Zweig, danach Prüfskripte, Testkarte, kurzer Zwei-Spieler-Test. Git ist die Sicherung.
4. Eintrag in `docs/archiv/esrpg/esrpg-changes.md` (gelöscht, ersetzt durch).

## Reihenfolge
1. Demo-Karten (`Demo_*`, `Overview_Animations`) – halten fast alles am Leben; ohne Kochliste im Projekt würden sie sonst mit ins Spiel gepackt.
2. Ersetzte Modelle, Symbole, Materialien (Asset-Leiter).
3. Alte Spielfiguren (Survivor, Corsair, Captain, Archer, Guard).
4. Tote Tabellenzeilen (z. B. `Component_Cloth`), die Modelle/Symbole festhalten.
5. Fenster/Menüs erst nach dem Interface-Paket (Ash-Fenster sind noch Kind-Klassen, 0008).
6. ESRPG-Kern (Figur-Grundlage, Inventar, Herstellen, Bauen, Speichern) bleibt – Ersatz wäre ein Neubau, nicht im Slice.
