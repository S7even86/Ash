# Bericht: Kapitel U3a „Gegenstände“ (UMPS-Umzug)

Datum: 2026-11-05 (Nacht, Koordinator-Auftrag, S7even schläft) · Bezug: [Plan U3](../superpowers/plans/2026-11-05-u3-umrechnung.md), [Liste: was nicht umzieht](2026-11-05-u3-nicht-umgezogen.md) · Handtest: [Liste](../tests/2026-11-05-umps-u3a-handtest.md), [Seite](https://claude.ai/artifact/22Tg94VDrmgcqcqSWRz7QT)

Stand: **gebaut, Handtest offen.** Alles in `H:\ASH`, gepusht nach `s7games/Ash` (ad6d092 bis zum Testkarten-Commit). Skripte in `G:/Game/Tools/ash_tables/u3_*.py`.

## Gebaut
- **a2 Modelle und Symbole** (ad6d092): 868 Pakete aus `G:/Game` kopiert, 457 davon unter `Ash/UI` und `Ash/Items` (im Git), Rest unter `Vendor` (16 Pakete, 1,8 GB, gesichert in `H:/ASH_Sicherung/Vendor`, `WIEDERHERSTELLEN.md` ergänzt). Umleitungen für `Weapon_Pack` und `MAEOakForest` in `DefaultEngine.ini` (wirken nach dem nächsten Editor-Start). ESRPG-Modelle kamen nicht mit, dort gilt das Modell der Vorlage-Zeile.
- **a3 Gegenstände** (c98e8cf): `DT_ItemData` hat jetzt 590 Zeilen (153 UMPS + 437 Ash). Jede Ash-Zeile ist eine Kopie der UMPS-Vorlage ihrer Art (`Wood`, `Apple`, `Axe`, `Pickaxe`, `Knife`, `Sword`, `Spear`, `Bow`, `Arrow`, `Torch`, `FishingRod`, `BuildingPlan`, `BlackJacket`, `Backpack`, `Bandage`) mit Ash-Name, -Beschreibung, -Symbol, -Modell, Stapel, Gewicht und Preis. 14 neue Rezept-Tabellen, `DT_Crafting_Player` 106 und `DT_Crafting_Workbench` 205 Zeilen. Eingespielt mit Vergleich vor dem Speichern (`u3_einspielen.py`), kein JSON, kein `reload_packages`.
- **a1 Rohstoffe zusammengelegt**: in Rezepten, Spawnern und Händler (zwei Commits) und in 42 Blueprints (Sammel-Objekte, Bäume, Felsen, Kakteen, Barrikaden, Feuer und Ofen, Angel, Bogen). UMPS-Rohstoff-Zeilen bleiben (Löschen erst mit Ja).
- **a4 Essen** (37 Klassen `BP_AshEdible_*` unter `Items/Holdable/Edibles/Ash`): Ash-Werte in „Survival Item Data“, in `DT_ItemData` eingetragen. Das Modell in der Hand kommt bei UMPS aus der Tabelle.
- **a5 Stationen und Start**: 13 Stationen `BP_AshStation_*` (Kind von `BP_Workbench`, eigene Tabelle) unter `Buildings/CraftingStations/<Station>/`. Startausrüstung wie `Ash_Start`: eine Fackel.
- **a6 Testkarte** `L_AshTests`: Plätze 2 Resources (69), 3 Tools and Weapons (55), 4 Clothing (58), 5 Food and Potions (42), 6 Crafting Stations (13), je mit blauem Schild und Prüfpunkt `AshT_<Platz>_P`. Kurzer Play-Lauf: 224 Welt-Gegenstände mit Ash-ID und Modell, Spieler startet mit `Ash_Torch`.

## Entscheidungen (umkehrbar, Standard genommen, siehe „Fragen für den Morgen“ im Plan)
- Werkzeuge und Waffen nutzen in U3a die UMPS-Halte-Klassen mit UMPS-Schaden.
- Gegenstände liegen auf dem Boden statt in Kisten.
- Haltbarkeit: UMPS rechnet 0 bis 1, jede Zeile startet bei 1.
- Zweite Rezepte für denselben Gegenstand (5 Stück) heißen `<ID>_2`.

## Gelernt
- **UMPS-CSV-Export** nutzt Anzeigenamen der Aufzählungen (`Item Type=Food`), damit ist die Vorlage-Zeile ohne `NewEnumeratorN` nutzbar.
- **Apostroph:** UE exportiert `'` in `NSLOCTEXT` als `\'`. Das Soll muss es genauso schreiben, sonst scheitert der Vergleich.
- **Spawner und Händler** haben die ID als eigene Spalte, nicht als `ID="…"` im Text.
- **Blueprint-Standardwerte** gehen über `get_editor_property("<Variablenname mit Leerzeichen>")` und `export_text`/`import_text`. Veredeln speichert Ergebnisse als Map `(("CookedFish", 1))`.
- **Falle:** Ein Trockenlauf mit `import_text` auf einer Kopie aus `get_editor_property` änderte die CDO doch (die Struktur zeigt auf denselben Speicher). Danach erkennt der echte Lauf nichts mehr und speichert nicht. Abhilfe: Nachprüfung, die alles mit neuen IDs speichert.
- **Kisten:** `Inventory` und `Inventory Size` der Kisten sind an Instanzen gesperrt, und UMPS legt das Inventar beim Start neu an. `BP_InventoryItem` („Item Data“) lässt sich je Stück setzen.
- **Boden messen:** Ein Strahl trifft Bäume und Felsen. Nur Treffer auf der Landschaft zählen, andere Actors ignorieren und neu messen.

## Fehler
- Erster Testkarten-Aufbau setzte Teile bis 30 m hoch in Bäume, behoben (Landschaft-Messung).
- Neun Test-Kisten-Klassen unter `/Game/Ash/Dev/U3a` sind ungenutzt (nicht im Git, Löschwunsch).

## Hinweise für U3b ([Schrittliste U3b](../superpowers/plans/2026-11-05-u3b-bauen-schritte.md))
- **Einspielen weiterverwenden:** `u3_umrechnen.py` baut die ganze Soll-Tabelle, `u3_einspielen.py` vergleicht mit dem zuletzt eingespielten Stand (`H:/ASH/Saved/u3/eingespielt/`) und speichert nur bei Gleichheit. U3b ergänzt dort `BuildingData` und die Aufwert-Zeilen, keine zweite Pipeline.
- **Stationen und Platzierbares** stehen schon als Gegenstände in `DT_ItemData`, aber mit der Vorlage `Wood` (keine Halte-Klasse, `BuildingData` leer). U3b setzt `Holdable Class` auf `BP_Holdable_Building` und `Final Building Class` auf `BP_AshStation_<Station>`.
- **`DT_Crafting_Building`** hat noch nur die UMPS-Zeilen, die 94 Aufwertungen fehlen.
- **Brennstoff:** In `Fuel Types` von Feuer und Ofen stehen nur `Ash_Wood`, `Ash_Plank`, `Ash_Stick` (und `Cash`). Eiche, Esche, Holzkohle und Stroh fehlen, sobald das Feuer setzbar ist.
- **Testkarte:** `u3_testkarte.py` (Boden nur auf der Landschaft, eigene Actors je Ordner wiederholbar) lässt sich für den Platz Hausteile erweitern. Gesetzte Kisten leeren sich beim Start.
- **Blueprint-Standardwerte** setzt man über `export_text`/`import_text` (siehe `u3_bp_ids.py`, Falle im Abschnitt Gelernt).

## Nachträge 05./06.11. (nach dem ersten Handtest)

**Gebaut (H:\ASH, alles gepusht):**
- Bogen und Knoten-Werte mit alten IDs (e3264ca), Missionen, Steine, Neuspeichern (0ea92f9). Damit sind Tiere, Zombies und Missionen auf Ash-IDs.
- Neue `L_AshTests` mit Plätzen 1 bis 6 und Welt-Ecke „Gather, Fire, Animals“ (832dadf).
- 40 Weltmodelle getauscht (c4969ff), Werkbank-Rezepte bereinigt (f947ecd), Test Kit am PlayerStart (4ab06ec).
- Kleidung bis U5 mit Grundkörper (8ae1b2c). Siegel in Lobby und Pause entzerrt, Kommandanten-Funk beim Missions-Update aus (0b106d1).

**Gelernt:**
- Nach einem Kompilieren keine Bauteil-Vorlagen lesen, sonst stürzt der Editor ab. Nur Blueprints mit alten IDs auf der Platte bearbeiten.
- Keinen festen PNG-Exporter vorgeben. HDR-Symbole gehen über `export_texture2d` heraus.
- Gesetzte Kisten verlieren „Random Loot Spawn Count“ beim Neuaufbau. Deshalb eine Kind-Klasse (`BP_AshTestKit`).
- Die UMPS-Figur hat keinen eigenen Oberkörper unter der Kleidung. Ein leeres Rüstungsmodell blendet Oberkörper und Arme aus.
- Wenn der MCP in Claude Code getrennt ist, gehen Graphen und Widgets über `Tools/archiv-altes-ash/mcp_call.mjs` (Werkzeugsätze `editor_toolset.toolsets.blueprint.BlueprintTools` und `UMGToolSet.UMGToolSet`).

**Handtest:** Alle U3a-Punkte bestanden (S7even 05.11.).

## Offen
- Nachtest p14: Kleidung anziehen.
- Die Ladebild- und Tester-Build-Punkte K1, L2, L3, L4 und L6 prüft S7even später. Sie stehen in STAND unter M0.
- Ash-Hölzer, Holzkohle und Stroh fehlen in den Brennstoff-Listen von Feuer und Ofen.
- Löschliste (Nails, MetalScrap, alte Test-Kisten-Klassen unter `/Game/Ash/Dev/U3a`) liegt beim Koordinator.
- Weltmodelle Schritt 4 und 5 (Fremdpakete, neue Modelle) sind nicht freigegeben.

## Aus STAND übernommen (09.11.2026)

- **Kapitel U3a Gegenstände fertig (05.11. nachts, H:\ASH, gepusht), [Handtest](https://claude.ai/artifact/22Tg94VDrmgcqcqSWRz7QT) bestanden (U3a-Punkte T0, p1–p13, p3b, p5b alle „passt“; die Punkte L1–L7 und K1–K3 auf derselben Seite gehören zu Ladebildern und Tester-Build: K1, L2, L4, L6 falsch, L3 ohne Urteil) ([Liste](tests/2026-11-05-umps-u3a-handtest.md), [Bericht](analysis/2026-11-05-umps-u3a-bericht.md)):** 437 Ash-Gegenstände in `DT_ItemData` (Vorlage-Zeile je Art), 14 neue Rezept-Tabellen, 13 Stationen `BP_AshStation_*` (noch im Werkbank-Aussehen), 37 Essen-Klassen mit Ash-Werten, Startausrüstung eine Fackel, UMPS-Rohstoffe in Tabellen und 42 Blueprints auf Ash-Namen, 868 Modelle und Symbole aus G:\Game (Vendor gesichert). Testkarte `L_AshTests` Plätze 2–6 (Gegenstände in Reihen am Boden, Kisten leeren sich beim Start). **Wartet auf S7even:** Handtest, 10 Fragen für den Morgen und Löschwünsche im [Plan](superpowers/plans/2026-11-05-u3-umrechnung.md). Offen: Tiere, Zombies und Missionen geben noch UMPS-Fleisch; Ash-Hölzer fehlen als Brennstoff. Spielstand U2 liegt als `DefaultServerSave.sav.u2_beiseite` daneben. **Danach (05.11. nachts):** Ash-Ladebilder, Menü-Siegel, Funk beim Beitritt aus, UMPS-Texte und -Links in 7 Fenstern geleert ([Schrittliste](superpowers/plans/2026-11-05-ash-ladebilder-funk.md), H:\ASH eaffe8c; Fallschirm: kein Absprung beim Erscheinen gefunden, nur Gleiten mit dem Gegenstand „Parachute“, nichts geändert; Rest: Link in `Mission/W_PauseMenu`), Prüfpunkte L1–L7 auf der U3a-Handtest-Seite. U3b Schritt 1 abgelesen und Vorbereitung mit U3a abgeglichen ([U3b-Schritte](superpowers/plans/2026-11-05-u3b-bauen-schritte.md): Treppe = Ground, Raster 300 cm, Abriss gibt `DecraftItems` nicht zurück, Bauen nur in Cupboard-Zone). **Tester-Build (a)–(c) (05.11. nachts, H:\ASH 623b49d, 1875013, 6ebe5dc):** Link „dreamrise.ai“ im Pause-Menü geleert; `ServerDefaultMap` = `L_AshTests`, `L_Redirector` bleibt Startkarte (öffnet `L_Lobby` über den Namen); Spielstand-Fenster bietet „Ash Test World“ (`L_AshTests`) statt Showcase, Lobby-Tutorial und PlayDemo öffnen `L_AshTests`, „Testing Hub“ (UMPS-Demo) bleibt vorerst. Standalone lädt Lobby ohne Fehler, Prüfpunkte K1–K3 auf der U3a-Handtest-Seite. **Beim Beenden des Editors:** 11 Blueprints sind nur durch Lesen als geändert markiert (Bau-Teile, Gamemode, PlayerComponent, BFL_Shortcuts, W_LevelChooser), dort „Don't Save“.
