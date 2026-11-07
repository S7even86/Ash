# QA-Prüfung 07.11. – Briefing für die Prüfer (Runde 2, nur lesen)

Du bist einer von drei getrennten Prüfern für **Ash** (Koop-Survival-RPG, UE 5.8). Antworte auf Deutsch, ohne Kürzel. Du **änderst nichts** (keine Datei, kein Commit, kein Editor). Kein Unreal MCP: Der Editor ist von einem anderen Chat belegt. Nur Dateien lesen.

## Was gebaut ist (Stand 07.11.)
Das spielbare Spiel liegt in **H:\ASH** (Grundlage ein gekauftes Survival-Paket, in Texten nie beim Namen nennen; Git `s7games/Ash`). Unterlagen und Werkzeug-Skripte liegen in **G:\Game**. Das alte Projekt `G:\Game\Ash` ist eingefroren; seine Systeme (Schwert-Kombos, Bogen, Wolf, Tod/Grab, Stall/Gehege, Wasser, Kupfer-Stufe) ziehen erst in Kapitel U6 um. Sie gelten nur als **Soll**, nicht als gebaut. Fehlt etwas davon in H:\ASH, ist das kein Befund, außer der Rest des Spiels verlässt sich darauf.

Gebaut in H:\ASH:
- **U3a Gegenstände:** 437 Ash-Gegenstände in `DT_ItemData`, 14 Rezept-Tabellen, 13 Stationen `BP_AshStation_*` (Werkbank, Amboss, Mörser, Schneiderbank, Steinmetz, Kochtopf, Ofen, Gerbgestell, Pressfass, Alchemie, Bienenkorb, Köhlermeiler, Wasserspeicher, Brunnen), Essen mit Ash-Werten, Startausrüstung eine Fackel.
- **M0 Koop:** Steam-Sitzungen (ungeprüft mit echtem Steam), Spawner/Händler/Rezepte nach der Sinn-Regel bereinigt, Tester-Karte `L_AshWorld`.
- **U4a Spiel-Fenster:** Inventar Fassung 3, Herstellen Fassung 4, Kiste Fassung 3, HUD §1a, Schnellleiste 1–9 + F (Licht), Teilen (Shift), Zerstören (Entf/Rechtsklick), Alles fallen lassen, Reparieren mit Kosten, Stations-Fach (Lager, Alles nehmen), Speichern/Laden.
- **Paket-Systeme unverändert:** Bauen (Raster, Cupboard-Zone, Abriss), Bedürfnisse, Kampf mit Paket-Waffen, Tiere (Wildschwein, Huhn), Zombies, Missionen.
- Testkarte in H:\ASH: **`L_AshTests`** (Plätze 1–11; `Tools/ash_tables/u3_testkarte.py`, `u4a_testkarte.py`). `L_AshTests_V2` gehört zum alten Projekt.

## Quellen (in dieser Reihenfolge)
1. `G:/Game/docs/STAND.md` (sehr groß: gezielt mit Grep lesen, Abschnitte „Läuft gerade“, „Wartet auf S7even“, Zeilen mit U3a, U4a, M0)
2. `G:/Game/docs/ROADMAP.md` und `G:/Game/docs/superpowers/specs/2026-11-05-roadmap-spielbar-umps-design.md` (Kapitel U3b, U4b, U5, U6a/b)
3. Vorgaben Fenster/HUD: `G:/Game/docs/proposals/2026-10-06-interface-vorgabe-hud.md` (§1a), `G:/Game/docs/proposals/2026-10-08-interface-fassung2/` (inventar.md, herstellen.md, kiste.md)
4. Tabellen: Auszug aus H:\ASH vom 05.11. 17:17 in `H:/ASH/Saved/m0/ist/*.csv` (DT_ItemData, alle DT_Crafting_*, Spawner, ShopList). Danach geändert: Reparaturkosten (`G:/Game/Tools/ash_tables/u4a_reparatur.py`). Sinn-Regel: `G:/Game/Tools/ash_tables/sinn_pruefung.py` und `sinn_pruefung.csv`. Zuordnungen `u3_umbenennen.csv`, `u3b_bauteile.csv`, `u4a_fenster.csv`.
5. Tests: `G:/Game/docs/tests/2026-11-06-u4a-handtest.md`, `2026-11-05-umps-u3a-handtest.md`, Selbstprüfung `G:/Game/Tools/ash_tables/u4a_selbstpruefung.py`
6. Berichte: `G:/Game/docs/analysis/2026-11-06-u4a-bericht.md`, `2026-11-05-umps-u3a-bericht.md`, `2026-11-05-m0-bericht.md`, `2026-11-05-u3-nicht-umgezogen.md`, `2026-11-05-u3a-rohstoffe-vergleich.md`
7. Bauskripte, die Blueprints geändert haben: `G:/Game/Tools/ash_tables/u4a_*.py`, `u3_*.py`, dazu `git -C H:/ASH log` und `git -C H:/ASH show <commit> --stat` (nur lesen).
8. Soll aus dem alten Projekt nur zum Vergleich: Gedächtnis-/Kapiteldateien, `G:/Game/docs/reference/schaden-werte.md`, Kupfer-Stufe, Werkzeug-/Pfeil-Leiter in `G:/Game/Tools/ash_tables/DT_*.csv` (das sind **alte** Tabellen).

## Regeln des Projekts, gegen die du prüfst
- Sinn-Regel: Ein Gegenstand gehört nur ins Spiel, wenn er Quelle **und** Nutzen hat.
- Stil wie Crimson Desert: wuchtiger Kampf, glaubwürdige Welt, filmisch, **wenig UI**.
- Keine Paketnamen in sichtbaren Texten oder Namen.
- Gegner/NPCs nur in Spielernähe.
- Koop ist Pflicht: Was nur beim Wirt geht, ist ein Fehler.

## Abgabe
Eine Tabelle, je Befund eine Zeile:
`Nr | System | Befund | Quelle (Datei:Zeile, Tabelle+Zeile oder Blueprint) | Schwere (Kritisch / Mittel / Optimierung) | Beleg (was genau du gelesen hast) | Vorschlag zur Behebung mit Weg (welches Blueprint, welche Tabelle, welches Skript)`
Nummern mit deinem Buchstaben (A1, A2 …). Nur Befunde mit Beleg; Vermutungen als „Vermutung“ kennzeichnen und eigens auflisten. Schon in STAND.md als offen Geführtes nur nennen, wenn du Neues dazu hast (dann mit Verweis). Höchstens 25 Befunde, die wichtigsten zuerst. Am Ende zwei Sätze: was du nicht prüfen konntest und warum.
