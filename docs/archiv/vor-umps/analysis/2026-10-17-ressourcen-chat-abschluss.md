# Abschluss Chat „Ressourcen bearbeiten“ (16.–17.10.2026)

Kapitel Ressourcen (Roadmap Schritt H), Teile **Holz** und **Pflanzen**. Stein/Erz und Kadaver sind noch nicht begonnen.
Ausführlich: `docs/archiv/vor-umps/analysis/2026-10-16-kapitel-ressourcen.md` (Kapitel), `2026-10-16-waldtest.md` (Leistung),
`2026-10-17-pflanzen-rohstoffe-einbauplan.md` (Pflanzen §1–§9).

## Gebaut (mit Commits)

**Sichtung (16.10.)** – Lager-Karten mit Nummern und Leistungswerten für Holz (181 Modelle) und Stein/Erz (266), Werkzeug
`Tools/lager_ressourcen_karte.py` misst Nanite-Netz, Kollision, Materialien und größte Textur (6ce5db91d, 4b9c0d31f, 4d431897f, ef3bc7401, aca473f5e).

**Bäume fällen, Tasks 0–6 mit Fix-Runden (16.–17.10.)** – `BP_AshTree_Base` mit Kerbe je Hieb, Zittern und Blättern; Fall vom Schläger weg
mit Hindernis-Abfrage, Fallschaden, Knarzen; liegender Stamm wird in Stücke gehackt (besseres Beil = mehr Holz); Nachwachsen mit
Setzling, Reste verrotten nach 30 Minuten; Fäll-Zustand im Spielstand; echte Modelle für Eiche, Fichte, Buche
(408c080be … 1eaac50f1, 3be0454aa, c3792523f, 69a904dc5). Vorgabe a0bdc9933, Bauplan 8c02e8683.

**Holzgruppen (16.10.)** – Weichholz (Fichte), Hartholz (Eiche und Buche) (80799b134, 7a121be01).

**Wald-Leistung (16.–17.10.)** – Waldtest-Karte und sieben Messungen (dc85f5394 … c5870bbf2); Ergebnis: Foliage-Typ je Baum,
Eiche/Buche halbe Dichte, Wind nur bis 15 m, junge Bäume blenden bei 180–200 m aus (b3ab2a46f, 4c6a04688), Projekt-Einstellung
`r.Shadow.Virtual.Clipmap.WPODisableDistance.LodBias=1` (ffd7e12a5).

**Holzteile (17.10.)** – Äste als Sammelgut, Holz am Boden als Scheite je Holzgruppe, Totholz als fällbarer Baum, Testfläche „Wald“
auf `L_AshTests` (738a5cf2b, 2e7c00baa, e0a50c092 Prüfungen PASSED).

**Pflanzen-Rohstoffe (17.10.)** – Bedarf und Einbauplan (7758f98ed), Lager-Sichtungskarte `L_Sichtung_9_Pflanzen` mit 293 Modellen
(bf1a43e97, 932c21363), Auswahl-Seite mit S7evens Nummern, Entscheidungen (dc79e29d9 … e9202de03).
Teil 1 ohne Editor (2a2706e2f): Harz, Eisenhut, 3 Beeren, 3 Pilze, Flachs, Hanf, Pflanzenschnur in den Tabellen, Beute, 3 Rezepte,
Bauskript `Tools/archiv-altes-ash/pflanzen_setup.py`. Teil 2 im Editor (15caee11c, 1c874e3a1): 4 Pakete aus dem Lager, Tabellen eingespielt,
23 Sammelpflanzen gebaut (Prüfung PASSED), Testreihe im Wald. Rezept-Quelle nachgetragen (fdcadd883).

## Entscheidungen von S7even

- Baumarten Eiche, Fichte, Buche; Esche später. **Alle Bäume bleiben**, keine anderen Bäume kaufen; Leistung über Einstellungen.
- Holzgruppen: Weichholz, Hartholz, Eschenholz (Baum später), **Kirschholz als Endgame aus der Megaplants-Yoshino-Kirsche – nach dem Slice**.
- Reste eines gefällten Baums verrotten nach 30 echten Minuten.
- Schatten sollen sich weiter bewegen (darum nur „Wind-Schatten nah neu zeichnen“, nicht Wind ganz aus).
- Lager-Modelle kommen nach `Ash/Content/Vendor/`.
- Pflanzen: Eisenhut = passende Blüte violett gefärbt; Pilze essbar und giftig (Fliegenpilz), später für Tränke; Flachs zusätzlich,
  Leinen weiter auch aus Fasern; **Hanf ist ein eigener Rohstoff mit allen 4 Modellen**; Claudes Vorauswahl übernommen, nur die
  Brennnessel neu (Medieval_Environment `SM_Plant_05` und `_Var01`).
- Teil 1 der Pflanzen „ohne Editor“; danach darf Claude Ash selbst öffnen und dafür das Lager schließen.

## Gelernt

- **Wald-Leistung:** Bei Laubbäumen kostet nicht die Dreieckszahl, sondern der Wind: bewegte Blätter zwingen die Sonnen-Schatten
  (Virtual Shadow Maps) jedes Bild neu. Die Einstellung `…WPODisableDistance.LodBias=1` zeichnet Wind-Schatten nur nah neu.
- **Lager-Karte im offenen Lager:** `delete_asset` kann eine geladene Karte nicht ersetzen → Reihen im offenen Lager anhängen statt neu bauen.
- **Kontrollbilder:** nur ein `HighResShot` je Python-Lauf, sonst bleibt nur das letzte.
- **Listen aus Unreal-Python** haben Windows-Zeilenenden: vor Schleifen in Bash `tr -d '\r'`, sonst findet `cp` die Dateien nicht.
- **Bau-Skalierung** (`build_scale3d`) wirkt nicht bei jedem Modell (DzenGame-Pilze blieben 72 cm, auch nach Neubau). Sicher: Eckpunkte
  über die Mesh-Beschreibung verkleinern, neu bauen, Kollision neu anlegen.
- **Wiesenblumen-Materialien** (PN Meadow Flowers) haben den Farb-Parameter `Tint`.
- **Rezept-Info ist eine erzeugte Datei:** `ash_recipe_info.csv` kommt aus `Tools/archiv-altes-ash/build_recipe_info.py`; neue Rezepte gehören in
  `ash_recipe_extra.csv`. Das Werkzeug ist derzeit nicht im Gleichstand (würde 30 Bauteil-Rezepte streichen) → nicht laufen lassen.
- **Lager → Ash:** ganzes Paket im Lager mit `lager_sort_pack.py` nach Vendor, `scan_broken_mis.py`, Lager mit `quit_editor` schließen,
  `robocopy` nach Ash. Einzelne Modelle eines Pakets, das schon unter Vendor liegt: Abhängigkeiten auflisten und genau diese Dateien kopieren.
- **Ash startet nicht weiter?** Fenstertitel des Prozesses abfragen: „Restore Packages“ wartet auf S7evens Entscheidung.
  Die Bildschirmsteuerung kennt den Unreal-Editor nicht (nicht in der App-Liste).
- `Ash/Content/Vendor/` ist von Git ausgenommen; Pakete dort sind nur auf der Platte (Nachweis in `vendor-migrationen.md`).

## Fehler (eigene)

- Eine Konsolen-Einstellung genannt, die es nicht gibt (`MaxMaterialPositionInvalidationRange`) → richtig ist `WPODisableDistance.LodBias`.
- Gewinn von „Wind bis 15 m“ zu hoch geschätzt (gemessen kaum Gewinn) – offen gesagt und nachgemessen.
- Beim Audio-Hänger zuerst „Restore ist in Ordnung“ geraten, dann auf „Skip Restore“ korrigiert.
- Pflanzen-Rezepte zuerst nur in die erzeugte Rezept-Datei geschrieben (Hinweis vom Waffen-Chat) → in die Quelle nachgetragen.
- Pilz-Verkleinerung wie bei den Büschen angenommen, ohne die Größe danach zu prüfen → erst das Kontroll-Skript zeigte 72 cm.
- Brennnessel-Kopie lief zuerst wegen der Zeilenenden ins Leere (1 von 10 Dateien), zweiter Lauf vollständig.

## Offen

- **Handtests für S7even:** Pflanzen `docs/archiv/vor-umps/tests/2026-10-17-pflanzen-handtest.md`; Bäume fällen `docs/archiv/vor-umps/tests/baeume-faellen-handtest.md`
  (u. a. Schatten am sonnigen Waldrand, dünner unsichtbarer „Stab“ am liegenden Stamm).
- **Pflanzen Schritt 4:** eigene Symbole (heute Paprika/Zucker/Blumen/Faser als Platzhalter) und Boden-Modelle.
- **Pflanzen als Foliage malen:** Foliage-Typen `FT_AshCollectable_*` sind angelegt, aber noch nirgends gemalt (Tal wird am Schluss neu gebaut).
- **Gift:** Fliegenpilz essen und Giftpfeil brauchen einen Gift-Zustand (gibt es in ESRPG nicht) → mit den Tränken bzw. im Waffen-Chat.
- **Rezept-Werkzeug:** Bauteil-Rezepte in die Quelle von `build_recipe_info.py` bringen (Vorschlag des Waffen-Chats als eigene Aufgabe).
- **Kapitel Ressourcen Rest:** Stein/Erz und Kadaver; Eschen-Baum; Kirschholz und Megaplants nach dem Slice; Farn nur Deko (freiwillig).
- `L_AshTests` ist auf der Platte gespeichert (mit der Pflanzenreihe), aber nicht committet – enthält auch Änderungen anderer.
- Lager aufräumen: an den alten Orten `/Game/Mushrooms`, `/Game/PN_giantReed`, `/Game/PN_MeadowFlowers` liegen noch Umleitungen.
- Nicht von hier: `apply_meshes --check` meldet 13 Fehler bei Kupfer-/Eisen-/Stahl-Werkzeugzeilen.
