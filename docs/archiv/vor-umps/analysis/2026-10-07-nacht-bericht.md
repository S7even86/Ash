# Nachtbericht 07.10.2026 (Fenster „Offen“, 00:30 – ca. 02:30)

Mandat S7even 00:30: „arbeite das alles ab, ich will gute Ergebnisse sehen.“ Alles lokal committet (3891487e0 … Fix-Pass), nichts gepusht. Editor: Ash offen, kein Play, Testkarte L_AshTests. Ledger mit allen Entscheidungen: `.superpowers/sdd/2026-10-07-offen-nacht/progress.md`. Seite zum Abhaken: [Ash Offene Punkte](https://claude.ai/artifact/R7j4cpfLwM7fWvaL4y9wWS).

## Gebaut und automatisch geprüft

| Was | Wo | Prüfung |
|---|---|---|
| **Asset-Leiter Block B:** Lagerfeuer (Medieval Campfire), Werkbank (Potting Bench 1,4-fach, `BP_AshWorkbench`), Truhe (MGE Holztruhe, `BP_AshChest`, Deckel fest), Flagge (Fantasy Flag02 0,35-fach, `BP_AshFlag`, heißt „Flagge“), Tür (Medieval Houses, Versatz berechnet), Wandfackel (Fantasy Torch02, `BP_AshWallTorch`) | `Tools/archiv-altes-ash/building_meshes_plan.py`, `setup_building_meshes.py`, `ash_tables/apply_building_meshes.py` | `check_building_meshes.py` PASSED (9 Objekte im Play mit neuem Modell) |
| **Block B7:** Bett, Fenster, Stehfackel = ESRPG-Form als Ash-Kopie mit dunklem Holz `MI_Ash_Holz_Dunkel` (Brushify `MI_Wood_Brown`, Physik `PM_Wood`) | `/Game/Ash/Items/Meshes/SM_Ash*`, `/Game/Ash/Items/Materials/` | dito |
| **Physik-Materialien** auf 17 Hersteller-Materialien der neuen Modelle (Stein/Erz/Eisen/Lagerfeuer `PM_Rock`, Holz/Bank/Tür/Fackel/Flagge `PM_Wood`) | `Tools/archiv-altes-ash/fix_vendor_physmats.py` (nach Neu-Import wiederholen) | `--check` PASSED |
| **38 Inventar-Symbole** für alle getauschten Modelle (256 px, UI-Gruppe), Kontaktbogen `docs/reference/galerie-basics/symbole_0710.png` | `Tools/archiv-altes-ash/render_icons.py`, `ash_tables/apply_icons.py`, `/Game/Ash/UI/Icons/` | `check_icons.py` PASSED |
| **k7** Teleport beim Loslassen in der Seitrolle: Bewegungseingabe während der Rolle aus (0,95 s) | `AC_AshDodge.LockMoveInput` (`Tools/archiv-altes-ash/add_dodge.mjs`) | `check_combat` PASSED |
| **ng7b / g7** Flucht rückwärts: Bandit schaut jetzt in Laufrichtung (Wahrnehmung aus, Ziel gelöscht, Fokuspunkt = Etappenziel) | `AC_AshBandit.FleeTick` (`Tools/archiv-altes-ash/add_bandit.mjs`) | `check_bandits flucht` Blick −1,00 → 1,00; Gesamtlauf 19/19 |
| **nr1 / ws3** Regen: Kasten 85 → 110 m (sichtbar bis ca. 55 m), Rate = Stärke^1,5 × 60000 (Starkregen doppelt dicht) | `NS_AshRain`, `BP_AshSkyDriver` | `check_weather_assets`, `check_weather_fx` PASSED |
| **c9** Ziel aus den ersten 0,1 s landet im Blackboard (`RefreshTarget`); **c10** 37 Prüfskripte messen in Spielzeit | `add_bandit.mjs`, `Tools/check_*.py` | `check_bandits werte`, `check_survival` PASSED |

## Was du testen solltest (Seite „Ash Testlauf Offen“, Gruppe 5, und Seite „Ash Offene Punkte“ a6/a7)

- Werkzeuge in der Hand: Drehung von Beil und Hacke (90° angenommen), Griffpunkt der Schaufel, Fackel-Flamme (a6).
- Bauobjekte: Setzen und Andocken, Feuer auf der Glut, Fackelkopf, Tür-Drehachse, Werkbank-Fenster und Reparieren, Truhe öffnen (a7).
- ok7 Seitrolle loslassen, ol2 Abstand mit Lock-on, ong7 Flucht vorwärts, onr1 Regen in der Ferne (+ `stat fps`), ows3 Starkregen, ows7 Spritzer-Fotos A/B.

## Offen geblieben / zurückgestellt

- **k2** Gesicht beim Rückwärtsrollen: braucht dein Video.
- **g5** Ausholen mit Ton und Animation: Animations-Kapitel (keine lizenzierte Quelle).
- **ws7** Ringe statt Kronen: Fotos A (aktuell) / B (doppelt) in `docs/tests/bilder/`; die Ringe können auch die Pfützen-Ringe des nassen Bodens sein – gemeinsam ansehen.
- **c11** Schwarze Lager-Aufnahmen: nicht angefasst (zweiter Editor stört die Prüfungen).
- **Block C** der Asset-Leiter: Speer (Blender), Pfeil mit Paket 7c, Köcher getragen (Ausrüstungskapitel).
- **Bett/Fenster/Stehfackel** bekommen keinen Schnee und keine Nässe (Brushify-Master ohne Wetterfunktion, wie Kisten und Fässer).
- Werkbank-Material „dunkler“ und Artisan-Deko-Werkzeuge auf der Bank: offen.

## Entscheidungen, die ich unterwegs getroffen habe (Kurzfassung, Wortlaut im Ledger)

1. Geerbte Bauteile der Kindklassen über `get_object_for_blueprint` (Vorlage im Kind), ESRPG-Eltern unberührt.
2. Baukollision ohne Play aus der Kind-Vorlage geprüft (ESRPG entfernt die Box am fertigen Objekt).
3. Prüf-Actors vor dem Play in die Editor-Welt, danach gelöscht, Karte nicht gespeichert.
4. Tür-Versatz rechnerisch (−59/−1/−149,5), Drehachse = Handtest.
5. Wandfackel-Flamme auf (0, 50, 50/55) geschätzt, Handtest justiert.
6. Flaggen-Text deutsch nach der Land-Claim-Regel vom 30.09.
7. Holz = Brushify-Preset MI_Wood_Brown als Ash-Instanz (MGE hat keine kachelbaren Holz-Oberflächen).
8. Eisen/Barren/Erz → PM_Rock, Flaggenstoff → PM_Wood (ESRPG kennt nur fünf Typen).
9. Symbole: Tiefenmaske statt Alpha, 256 px wie ESRPG, Fotos statt Zeichnungen – Stil entscheidest du.
10. Eingabesperre der Rolle ab Tastendruck; abgelehnte Rolle sperrt bis 0,95 s.
11. l2 ohne weitere Änderung (automatisch 300 → 302 cm), Nachtest zusammen mit k7.
12. Flucht: Fokuspunkt statt OrientRotationToMovement.
13. Regen-Kasten war schon 85 m (Setup-Kommentar „45 × 45“ war veraltet); jetzt 110 m, bis 132 000 GPU-Partikel – Bildrate prüfen.
14. ws7 ohne Material-Änderung, nur Fotos; g5 und c11 zurückgestellt.
15. „verteilen“ flattert am 45°-Kriterium (bekannt), zweiter Lauf grün.

## Durchsicht (frischer Prüfer, 02:10) und Fix-Pass

16 Befunde. Sechs wichtige wurden behoben, jeweils mit roter Prüfung davor und grüner danach:

1. Rollensperre nur, wenn der Server die Rolle annimmt (lebt, Ausdauer, Boden, kein Wasser, nicht überladen, kein Schlag vor dem Treffer-Moment, Abklingzeit) – sonst stand die Figur 0,95 s still.
2. Sperre lädt bei verketteten Rollen neu (sonst kam k7 beim schnellen Rollen zurück).
3. Vorplatzierte Werkbank der Testkarte (ESRPG-Elternklasse) gegen `BP_AshWorkbench` getauscht (`Tools/archiv-altes-ash/swap_placed_buildings.py`), **Karte nicht gespeichert** – bitte mit e4 zusammen speichern. Im Tal steht `Start_Werkbank` noch in der Elternklasse: Skript dort laufen lassen, wenn das Tal geladen ist.
4. Rezeptliste: 35 Rezepte zeigen jetzt die neuen Symbole, das Flaggen-Rezept heißt „Flagge“.
5. `ash_items_slice.csv` hätte Messer und Kupfererz beim nächsten `apply_slice`/`apply_items` still auf ESRPG-Modelle zurückgesetzt – `item_row` behält jetzt Modell, Handles und Symbol getauschter Zeilen; `apply_meshes.py --check` prüft das.
6. `check_water.py` fehlte beim Umstellen auf die Spielzeit-Uhr – nachgerüstet, Becken-Prüfung grün.

Zehn kleine Befunde sind im Ledger als „deferred“ notiert (Uhr-Block liest die erste statt der Server-Welt; Symbol-Renderer ohne try/finally und ohne Deckungs-Mindestwert; Tabellen-Commits nacheinander; Wetter-Schwelle sieht die neue Rate nicht; Flucht-Blickprüfung nur bei Tempo; k7 nur am Host geprüft; keine Kollisionsprüfung der Vendor-Meshes).

## Nachtrag 07.10. morgens

- **Werkbank/Truhe im Spiel unsichtbar** (dein Handtest): ESRPG blendet nach dem Bauen das Standmodell aus und zeigt das Skelett-Modell; die neuen Kinder haben keins. Behoben über das Bauteil `AC_AshShowStaticMesh` (blendet 0,1 s nach dem Start das Standmodell ein). Prüfung erweitert und grün.
- **Kisten-Reihe** auf der Testkarte neu und sortiert (9 Kisten mit Nummern-Schildern), Testkarte gespeichert und committet.
- **Bauteile nicht setzbar** (dein Handtest): die Landschaft der Testkarte hatte „Generate Overlap Events“ aus, damit war ESRPGs Stützprüfung immer rot – nicht die neuen Modelle. Behoben wie im Tal (Bau-Fix mit `--map`), Testkarte gespeichert; `check_building_meshes.py` fragt jetzt ESRPGs Setzprüfung für Vorschau-Objekte auf dem Boden ab (grün). Bett geht nur auf gebautem Boden (ESRPG-Vorgabe), zum Testen erst ein Fundament setzen.
- **Seitrolle** (dein Handtest „springt zurück, bricht ab“): nicht die Eingabesperre, sondern die Ausblendzeit 0,4 s vom 04.10. schnitt die Rolle nach 0,6 s ab (Ausblenden beginnt sonst 0,4 s vor dem Ende). Jetzt läuft sie ganz durch und blendet erst 0,1 s vor dem Ende weich aus. Die Nacht-Prüfungen liefen übrigens mit 3 Bildern/s (Editor im Hintergrund gedrosselt) – Einstellung „Use Less CPU when in Background“ ist seit 07.10. aus, `check_dodge_release.py` misst die Rolle je Bild.
