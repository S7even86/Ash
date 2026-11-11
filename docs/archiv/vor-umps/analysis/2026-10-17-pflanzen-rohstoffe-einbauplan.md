# Pflanzliche Rohstoffe – Bedarf, Kandidaten, Einbauplan (17.10.2026)

Auftrag S7even 17.10.: „Suche die anderen pflanzlichen Rohstoffe, die wir noch brauchen, auch einen Busch für Stöcke usw. Erstelle einen
Einbauplan, mindestens 2 Beispiele pro Rohstoff. Sprich dich mit dem Waffen-Chat ab.“ Gehört zum Kapitel Ressourcen (Roadmap Schritt H),
Teil Pflanzen. Holz, Bäume, Totholz und Äste sind fertig (siehe `docs/archiv/vor-umps/analysis/2026-10-16-kapitel-ressourcen.md`).

**Nur gesucht und geplant – noch nichts gebaut.** Absprache Waffen-Chat (17.10. nachts): Er baut den Spieler-Bogen im Editor; ich baue erst
nach seinem „frei“. Er braucht von hier **Eisenhut** (`Ash_Herb_Aconite`, Giftpfeil) und **Harz** (`Ash_Resin`, Feuerpfeil) – beide sind unten eingeplant.

## 1. Was es schon gibt (Bestand)

| Rohstoff (Gegenstand) | Sammelobjekt heute | Modell heute | Problem |
|---|---|---|---|
| Stock (`Ash_Stick`) | **Busch S/M/L** (`BP_AshCollectable_Bush_*`, Stock 2–4 + Fasern 60 %, schrumpft L→M→S, 900 s) und Äste A–C | MAE Liguster / Winterbeere | Busch passt; Stöcke werden kaum verbraucht (nur Pfeile) |
| Faser (`Component_Fiber`) | Gras A/B (2–3), Schilf A/B/C (2–4) | MGE ThatchingGrass, MS_Aquatic Sumpfgras | gut; Faser-Gegenstand hat noch ESRPG-Boden/Symbol |
| Schafgarbe (`Ash_Herb_Yarrow`) | `Herb_Yarrow` | Brushify Blütenbüschel | keine echte Schafgarbe |
| Brennnessel (`Ash_Herb_Nettle`) | `Herb_Nettle` | UltimateFarming **Minze** | botanisch falsch |
| Moos (`Ash_Herb_Moss`) | `Herb_Moss` | bemooster **Stein** | sieht nicht wie Moos aus |
| Waldbeeren (`Ash_Berries`) | `Berry` | PN Brombeere | Gegenstand ist technisch noch **Banane** (verdirbt zu fauler Banane, Paprika-Symbol); nur eine Beerenart |
| Leinen, Stroh | keine (nur Handwerk aus Fasern) | – | Stroh hat Palmblatt-Optik |

## 2. Was fehlt

| Rohstoff | Wofür | Quelle im Spiel (Vorschlag) |
|---|---|---|
| **Harz** `Ash_Resin` (neu) | Feuerpfeil (Waffen-Chat), später Fackeln/Kleber | Beute beim Fällen von Fichte (30 %, 1–2), dazu Fichten-Totholz |
| **Eisenhut** `Ash_Herb_Aconite` (neu) | Giftpfeil (Waffen-Chat) | seltene Sammelpflanze, feuchte Waldränder |
| **Pilze** (neu) | Essen, später Tränke | Sammelobjekt am Waldboden |
| **Flachs** (neu, Entscheidung offen) | eigentliche Leinen-Quelle (heute 3 Fasern → Leinen) | Sammelpflanze oder Feld |
| Reet (aus Schilf) | Dach | Schilf gibt zusätzlich Reet/Stroh statt nur Fasern |

## 3. Kandidaten – mindestens 2 je Rohstoff

Ash = liegt schon in Ash, Lager = `G:\AshLager`, Fab = besessen, noch nicht geladen. **Megaplants** = beste Optik, aber Skelett-Modelle mit
experimentellem Plugin (im Waldtest am 16.10. geprüft: passt nicht zum Sammel-/Foliage-Weg ohne Umbau) → nur „später“.

| Rohstoff | Beispiel 1 | Beispiel 2 | Beispiel 3 / später | Empfehlung |
|---|---|---|---|---|
| **Busch für Stöcke** | MAE Liguster/Winterbeere (Ash, **läuft schon**) | MGE `DeadBroomBush` – toter Reisig-Busch, 9 Varianten (Ash) | Quixel Common Hazel – Hasel (Fab, schwer); Megaplants Hasel/Holunder | Busch bleibt; **Reisig-Busch dazu** (gibt mehr Stöcke, kein Fasern) |
| **Beeren** | PN Brombeere (Ash, läuft) | PN **Heidelbeere** und **Himbeere** (Ash, gleiches Pack, 4 LODs) | Megaplants Preiselbeere/Holunder/Eberesche | 3 Beerenarten aus PN; **Banane-Platzhalter ersetzen** |
| **Schafgarbe** | MGE `WhiteEverlasting` – weiße Doldenblüte, 16 Varianten (Ash) | PN Meadow Flowers (Fab, Wiesenblumen-Pack) | Brushify-Blüte (heute) | MGE WhiteEverlasting (sieht Schafgarbe am nächsten) |
| **Brennnessel** | MGE `KidneyWeed` / `GroundCoverA` (Ash) | PN Ground Foliage (Fab, 72 Kräuter) | **Megaplants Stinging Nettle** (exakt, aber Skelett) | jetzt PN Ground Foliage (laden), Megaplants nach dem Slice |
| **Moos** | MGE `MattedPratia` – Bodenpolster, 11 Varianten (Ash) | MGE Nordic Moss als Polster-Fläche (Ash) | – | MattedPratia statt Stein |
| **Eisenhut** (neu) | MAE `Green_Hellebore` – Nieswurz, echte Giftpflanze (Ash) | PN Meadow Flowers – violette Hochstaude, falls enthalten (Fab) | Brushify/MGE-Blüte violett eingefärbt (Ash) | **kein echtes Eisenhut-Modell vorhanden** → Nieswurz als Platzhalter oder Einfärbung (Frage an S7even) |
| **Harz** (neu) | Beute beim Fällen von Fichte – kein Modell, nur Symbol | Beute aus Fichten-Totholz | (Harztropfen-Modell gibt es nicht) | Beute am Baum, eigenes Symbol |
| **Pilze** (neu) | DzenGame „Mushrooms“ – Fliegenpilz, Steinpilz, Hallimasch u. a. (Fab, leicht) | UltimateFarming Steinpilz (Ash) | – | DzenGame laden (Steinpilz essbar, Fliegenpilz giftig) |
| **Fasern** | MGE ThatchingGrass (Ash, läuft) | MGE WheatGrass A/B (Ash) | Megaplants Brennnessel | bleibt |
| **Flachs** (offen) | UltimateFarming `SM_Flax` (Ash, Stil prüfen) | – (kein zweites Flachs-Modell gefunden) | Feld statt Wildpflanze | erst Optik prüfen, sonst bleibt Leinen aus Fasern |
| **Schilf/Reet** | MS_Aquatic Sumpfgras (Ash, läuft) | PN Mediterranean Giant Reed (Fab) | Megaplants Rohrkolben | bleibt, gibt zusätzlich Reet/Stroh |
| Farn/Bodendecker (Deko) | MGE FernB (Ash) | MAE Wurmfarn (Ash) | PN Fern Collection (Fab) | nur Deko, kein Rohstoff |

## 4. Einbauplan

**Schritt 0 – Sichtung (Editor, ohne Play):** alle Kandidaten oben nebeneinander im Bereich „Wald“ bzw. auf einer Lager-Karte mit Nummern
und blauen Schildern; S7even wählt je Rohstoff. (Fab-Pakete vorher von S7even laden lassen.)

**Schritt 1 – für den Waffen-Chat zuerst:** `Ash_Resin` (Gegenstand + Symbol, Beute `Ash_Tree_Spruce_DestructTop` 30 % 1–2, Fichten-Totholz)
und `Ash_Herb_Aconite` (Gegenstand, Sammelobjekt wie Schafgarbe, seltene Foliage). Danach Zeilen an den Waffen-Chat melden.

**Schritt 2 – vorhandene Sammelobjekte richtig aussehen lassen:** Schafgarbe, Brennnessel, Moos auf gewählte Modelle; Beeren in 3 Arten
(eigener Gegenstand statt Banane, Verderb und Symbol passend); Reisig-Busch dazu.

**Schritt 3 – neue Rohstoffe:** Pilze (essbar/giftig), ggf. Flachs; Schilf gibt zusätzlich Reet/Stroh.

**Schritt 4 – Gegenstände am Boden und Symbole:** eigene Boden-Modelle und Symbole für Faser, Stock, Kräuter, Beeren, Harz, Pilze (wie beim Holz).

**Schritt 5 – Foliage und Testbereich:** je Sammelobjekt ein Foliage-Typ (Muster `setup_foliage_resources.py`), einige im Bereich „Wald“ malen;
Play-Prüfungen sammeln/verderben/nachwachsen (eine Prüfung je Sammelart).

**Technik:** alles über das vorhandene ESRPG-Sammel-System (`BP_Collectable_*`, Muster `BP_AshCollectable_Herb_*`, `Tools/archiv-altes-ash/create_resources.py`,
`Tools/archiv-altes-ash/setup_foliage_resources.py`), Beute in `ash_loot_slice.csv`, Gegenstände in `ash_items_slice.csv`, Änderungen an ESRPG-Tabellen in
`docs/reference/esrpg-lehren.md`. Keine Megaplants im Slice.

**Waffen-Chat, Nachtrag 17.10. morgens:** Editor ist frei. Gewünscht zusätzlich (nicht fest): eine **Pflanzenfaser als Ersatz-Bogensehne** (heute nur `Ash_Sinew` vom Wolf) – Vorschlag: gedrehte Schnur aus Brennnessel- oder Flachsfaser an der Werkbank; Eschenholz für Bögen/Schäfte passt zur Holzgruppe Eschenholz (Baum kommt später). Nicht anfassen: Bogen-Assets (AC_AshBogen, AC_AshKampf, AC_AshDodge, BP_AshPfeil*, BP_AshPlayerCharacter, ABP_AshFigur, Bogen-Zeilen in DT_AshAnimations_Player, Bewegung/MH/Bogen), seine Skripte und Prüfflächen (um x≈600/y≈−900 und x≈5100–5750/y≈−1400…−600); L_AshTests nie aus Skripten speichern (ungespeicherte Änderungen von S7even).

**Editor-Absprache:** Bauen erst nach „frei“ vom Waffen-Chat; Play nur nach Ankündigung; `L_AshTests` nur im Bereich „Wald“ ändern.

## 5. Fragen an S7even (einzeln)

1. ~~Eisenhut-Optik~~ → **entschieden 17.10.: passende Blüte violett einfärben** (hohe Staude mit Blütenrispe, eigene Material-Instanz).
2. ~~Pilze~~ → **entschieden 17.10.: essbare (z. B. Steinpilz, Hallimasch) und giftige (Fliegenpilz); später auch für Tränke.**
3. ~~Flachs~~ → **entschieden 17.10.: beides** – Flachs als zusätzliche Sammelpflanze (bessere Leinen-Quelle), Leinen geht weiter auch aus Fasern.
4. ~~Fab-Pakete~~ → **erledigt 17.10.: alle 8 Pakete liegen im Lager** (Sichtungskarte §6).

## 6. Sichtungskarte (gebaut 17.10.)

Lager `/Game/Sichtung/L_Sichtung_9_Pflanzen` – 276 Modelle aus 14 Packs, je Pack eine Reihe mit blauem Schild und Nummer
(gebaut mit `Tools/lager_ressourcen_karte.py pflanzen`, Werte `AshLager/Saved/ressourcen_pflanzen.json`):

| Nummern | Reihe |
|---|---|
| 1–3 | Busch für Stöcke: MAE Büsche (Liguster, Winterbeere) – heute im Spiel |
| 4–18 | Busch für Stöcke: MGE Reisig (DeadBroomBush, DeadBranches) |
| 19–26 | Busch für Stöcke: Quixel Common Hazel (Hasel, schwer) |
| 27–46 | Busch: Free Shrubs Pack |
| 47–86 | Kräuter: PN Ground Foliage |
| 87–126 | Blumen (Schafgarbe, Eisenhut-Vorlage): PN Meadow Flowers |
| 127–152 | Kräuter/Blumen: MGE (WhiteEverlasting, KidneyWeed, Löwenzahn, GroundCover) |
| 153–160 | Kräuter: MAE Bodenpflanzen (Wegerich, Nieswurz, Farn) |
| 161–171 | Moos: MGE MattedPratia |
| 172–182 | Pilze: Mushrooms (DzenGame) |
| 183–196 | Faser: MGE Gräser (Thatching, Wheat) |
| 197–216 | Schilf: PN giant Reed |
| 217–246 | Farn: PN Fern Collection |
| 247–276 | Gras: PN optimized Grass Library |
| 277–293 | NEU Flachs (277–287, mit Ernte-Stufen), Hanf (288–291), Steinpilz (292–293): UltimateFarming |

Nicht auf der Karte: PN Wild Berries (liegen nur in Ash; Brombeere,
Heidelbeere, Himbeere), Megaplants (Skelett-Modelle, nach dem Slice). Lager öffnen: `G:\AshLager\AshLager\AshLager.uproject`.

**S7even 17.10.: Hanf wird ein eigener abbaubarer Rohstoff** („Hanf“, neuer Gegenstand), alle 4 Modelle UltimateFarming `SM_Hemp_A/B/C` + `SM_Hemp_Starter` (Karte Nr. 288–291). Wofür (Seil, Sehne, Stoff) klären beim Bau.

## 7. Auswahl S7even (17.10.)

Vorauswahl von Claude übernommen (Seite https://claude.ai/artifact/Ya67CSBYWgpHoihZTD6exV, Dokument `auswahl/pflanzen`): Busch 3, 2, 11 · Schafgarbe 150, 151 ·
Eisenhut 91, 100 (violett) · Moos 162, 168 · Pilze 176, 174 (essbar), 172 (Fliegenpilz) · Faser-Gras 186, 183, 191 · Schilf 197, 205 · Flachs 281/282, 285/286 ·
Hanf 288–291 · Farn 159, 160 · Beeren alle drei. **Brennnessel = Medieval_Environment `SM_Plant_05` + `SM_Plant_05_Var01`** (S7even, ohne Kartennummer),
im Paket als „Ferns_Nettles“ verteilt, liegt nur im Lager (`/Game/Vendor/Medieval_Environment/Real_Landscape/Default/Meshes/Plants`) → beim Einbau nach Ash `/Game/Vendor/` holen; Megaplants Stinging Nettle erst nach dem Slice.

## 8. Einbau Teil 1 – ohne Editor (17.10., S7even: „Ja, aber ohne Editor“)

**Eingetragen, noch nicht eingespielt** (die Tabellen kommen erst mit den apply-Skripten im Editor in die ESRPG-Datentabellen; dann auch `docs/reference/esrpg-lehren.md`):

| Tabelle | Neu / geändert |
|---|---|
| `ash_items_slice.csv` | **Harz** `Ash_Resin` · **Eisenhut** `Ash_Herb_Aconite` · `Ash_Berries` heißt jetzt **Brombeeren** und verdirbt zu `Ash_Berries_Spoiled` statt zur fauligen Banane · **Heidelbeeren** `Ash_Berries_Blueberry` · **Himbeeren** `Ash_Berries_Raspberry` · Verdorbene Beeren · **Steinpilz** `Ash_Mushroom_Porcini` und **Hallimasch** `Ash_Mushroom_Honey` (essbar, verderben in 15 min) · **Fliegenpilz** `Ash_Mushroom_FlyAgaric` (nicht essbar, Zutat für später) · Verdorbene Pilze · **Flachs** `Ash_Flax` · **Hanf** `Ash_Hemp` · **Pflanzenschnur** `Ash_PlantString` |
| `ash_loot_slice.csv` | Fichte gefällt (`Ash_Tree_Spruce_DestructTop`) + 30 % Harz 1–2 · Totholz-Stück + 15 % Harz 1 · Schilf + 50 % Stroh 1–2 · neue Zeilen je Sammelpflanze (Eisenhut 1–2, Heidelbeeren 3–6, Himbeeren 3–5, Steinpilz 1–2, Hallimasch 2–4, Fliegenpilz 1, Flachs 2–3, Hanf 2–4, Reisig-Busch `Ash_Bush_Dead` Stöcke 3–5) · Prüfkiste `Ash_Debug_Pflanzen` |
| `ash_recipes_slice.csv` + `ash_recipe_info.csv` | Werkbank: Leinen aus 2 Flachs (statt 3 Fasern) · Pflanzenschnur aus 2 Hanf oder 3 Flachs (Ersatz-Bogensehne; ob Bögen sie annehmen, entscheidet der Waffen-Chat) |

**Platzhalter bis Schritt 4 (eigene Symbole):** Beeren und Pilze zeigen das Paprika-Symbol, Harz das Zucker-Symbol, Eisenhut/Fliegenpilz die
blauen/roten Blumen, Flachs/Hanf/Schnur das Faser-Symbol; Boden-Modelle von der ESRPG-Vorlage. Fliegenpilz-Gift beim Essen und Gift-Wirkung
gibt es noch nicht (kein Gift-Zustand in ESRPG) → mit den Tränken. Farn bleibt Deko (kein Sammelobjekt).

**Bauskript für den Editor:** `Tools/archiv-altes-ash/pflanzen_setup.py` (noch nie gelaufen) legt je Pflanze Ernte-Blueprint, Tausch-Teil und Foliage-Typ an,
23 Einträge: Schafgarbe/Brennnessel/Moos je 2 Modelle (die heutigen bekommen das gewählte Modell), Eisenhut 2 (violett eingefärbte Kopien),
Heidelbeere, Himbeere, 3 Pilze (verkleinerte Kopien, ca. 13–20 cm), Flachs 2 (mit abgeerntetem Modell), Hanf 4, Reisig-Busch, Faser-Gras C
(Weizengras), Schilf D/E (Riesenschilf); `pruefen` liest alles gegen. Heidelbeere/Himbeere nehmen Variante 08 wie die Brombeere – im Editor ansehen.

**Reihenfolge im Editor (Teil 2, braucht Absprache mit dem Waffen-Chat):**
1. Ash schließen, im Lager `lager_deps.py`/`lager_migrate.py` für PN_MeadowFlowers, Mushrooms, PN_giantReed und Medieval_Environment-Pflanzen (nur die Brennnessel) → Ash `/Game/Vendor/`, Herkunft in `lager-lizenzen.md`.
2. Ash öffnen: `apply_items.py` (die 12 neuen Zeilen + `Ash_Berries`), `apply_loot.py`, `apply_recipes.py` (3 Rezepte), `apply_crafting_lists.py`; `docs/reference/esrpg-lehren.md` nachtragen.
3. `pflanzen_setup.py bauen`, dann `pruefen`; Eisenhut-Farbe ansehen.
4. Im Bereich „Wald“ von `L_AshTests` je Pflanze ein paar malen (S7even speichert die Karte), Play-Prüfung sammeln/essen/verderben/nachwachsen, Harz beim Fichtefällen.

## 9. Einbau Teil 2 – im Editor (17.10. abends, S7even: „kannst“)

- **Lager → Ash:** Pilze, Riesenschilf und Wiesenblumen als ganze Pakete nach `Vendor/` (Ablauf in `docs/reference/vendor-migrationen.md`), Brennnessel als 10 Einzeldateien. Herkunft in `lager-lizenzen.md`.
- **Tabellen eingespielt:** `apply_items.py` (12 neu + Brombeeren), `apply_loot.py` (10 neu, 3 geändert, Werte zurückgelesen), `apply_recipes.py` (3), `apply_crafting_lists.py` (Werkbank 54 → 57, sonst nichts geändert); Einträge in `docs/reference/esrpg-lehren.md`.
- **`pflanzen_setup.py bauen`:** 23/23 Sammelpflanzen, `pruefen` PASSED. Eisenhut: die Wiesenblumen-Materialien haben den Parameter `Tint` → violett. **Lehre Pilze:** die Bau-Skalierung (wie bei den Büschen) griff bei den Pilz-Modellen nicht, sie blieben 72–78 cm → Eckpunkte direkt verkleinert und Kollision als Kiste neu (jetzt 12–19 cm); das Skript macht es jetzt gleich so.
- **Testreihe:** `pflanzen_setup.py testreihe` setzt die 23 Pflanzen mit blauen Schildern vor den Wald auf `L_AshTests` (x −4700 … −1950, y 1750). Karte nicht gespeichert – S7even speichert.
- **Nicht gemacht:** keine Play-Prüfung (Sammeln läuft über dieselbe ESRPG-Klasse wie die bisherigen Kräuter, nur andere Werte) → Handtest `docs/archiv/vor-umps/tests/2026-10-17-pflanzen-handtest.md`. Foliage-Typen sind angelegt, aber nirgends gemalt. Eigene Symbole und Boden-Modelle (Schritt 4) offen. Farn bleibt Deko.
