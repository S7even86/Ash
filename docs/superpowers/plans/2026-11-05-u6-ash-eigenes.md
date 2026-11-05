# Plan: Kapitel U6 „Ash-Eigenes und Gleichstand“ (UMPS-Umzug)

Datum: 2026-11-05 (vorbereitet ohne Editor, nur gelesen) · Bezug: [Entscheidung 0011](../../decisions/0011-umps-als-grundlage.md), [Entwurf Umzug](../specs/2026-11-04-umps-umzug-design.md), [Plan U3](2026-11-05-u3-umrechnung.md), [Liste: was in U3 nicht umzieht](../../analysis/2026-11-05-u3-nicht-umgezogen.md), [UMPS-Doku](../../reference/umps-doku.md)

## Ziel
Ash in `H:\ASH` steht auf demselben Stand wie das alte Projekt in `G:\Game\Ash`. Was Ash hat und UMPS nicht, kommt dazu: Holzsorten beim Fällen, Beute von Felsen und Tieren, Sammelpflanzen, Feinschliff der Waffen, Ställe nach UMPS-Züchten. Aus U3 kommt zurück: Verderben, Baupläne (Rezepte lernen), Stationsstufen, weitere Pfeilarten, Holzstall und Futtertrog. Am Ende ist die Testkarte vollständig, und die Tester bekommen einen neuen Build. Er ersetzt den Build vom 03.11. (`H:/AshBuild/TestV2`).

## Voraussetzungen
- U3a und U3b, U4 (Fenster) und U5 (Figur) sind im Handtest abgenommen (Entscheidung 0010). Ohne U4 fehlt die Anzeige für Verderben und gelernte Rezepte, ohne U5 der Koop-Weg über Steam.
- Ash-Namen nach `Tools/ash_tables/u3_umbenennen.csv` gelten überall (z. B. `Ash_Wood`, `Ash_Arrow_Wood`, `Ash_Arrow_Flint`).
- Rezept-Tabellen je Station liegen aus U3a vor (`DT_Crafting_Anvil`, `DT_Crafting_CookingPot` usw., Soll-Stand in `H:/ASH/Saved/u3/neu/`).
- Editor auf Englisch, MCP auf Port 8000, vor jedem Skript prüfen, ob Play läuft.

## Teilung in U6a und U6b
Festgelegt vom Koordinator am 05.11. Das lässt sich rückgängig machen, S7even bestätigt es am Morgen. Wie bei U3 bekommt jedes Kapitel einen eigenen Handtest.
- **U6a „Welt und Tiere“ (rund 26 h):** g1 Fällen, g2 Sammelpflanzen, g8 Ställe mit Holzstall und Futtertrog.
- **U6b „Fortschritt und Waffen“ (rund 74 h):** g3 Verderben, g4 Baupläne, g5 Stationsstufen, g6 Pfeilarten, g7 Waffen, g11–g15 Ash-Nahkampf (rund 28 h, seit 05.11.), g9 Testkarte, g10 Tester-Build. Vorschlag: Weil U6b damit größer als U3 wird, den Nahkampf (g11–g15) als eigenen Handtest abnehmen.
- Noch offen, S7even entscheidet am Morgen: Kommt U6b ganz oder teilweise erst nach dem Tester-Build? Siehe [Plan Tester-Build](2026-11-05-tester-build.md).

## Bestand UMPS (aus den .uasset-Namenslisten, nichts geändert)
- **Bäume:** `BP_Environmental_Tree` und 15 Kinder (`_Green_01` …) unter `/Game/Ash/World/Environment/`, Kind von `BP_Environmental`. Dort: `Health`, „Damage Types Multiplier“ (Schaden je Schadensart, z. B. `DT_Melee_Axe`), „Drop Items“ (Liste aus ID und Menge), Fall-Zeitleiste „Tree Fall“, „Init Respawn“. Alle Bäume geben `Wood` aus. Gleiches Muster bei `BP_Environmental_Rock` und `_SnowRock`.
- **Sammeln:** `BP_Harvestable_Environment_*` (Stamm, Rinde, Kraut, Äste, Steine, Pilze, Beerenstrauch), Eltern `BP_Harvestable`. Feldpflanzen `BP_Harvestable_Carrot`, `_Wheat`, `_Herb` mit eigenem Geist.
- **Tiere und Züchten:** nur `BP_Animal_Chicken` und `BP_Animal_Boar` (Kinder von `BP_AIBase`, „Items to Drop“). `BP_Breeder` mit Modell `SM_ChickenCoop` erzeugt per Zeitgeber neue Tiere („Animal to Spawn“, „Maximum Spawned Animals“, „Check Time“). Kein Füttern, kein Paar, keine Fläche, kein Zähmen.
- **Verderben:** fehlt ganz. `S_InventoryItemData` hat kein Zeitfeld. `S_InventoryItem` hat aber `DataKeys` und `DataValues` je Stapel (Vermutung: freie Zusatzwerte, die mitgespeichert werden; im Editor prüfen).
- **Rezepte lernen:** fehlt. `BP_Crafting_Master` kennt nur „Crafting Data Table“. Es gibt einen Fertigkeitsbaum (`BPC_SkillTreeComponent`, `DT_PowerSkills` …), laut U2 je Waffentyp.
- **Bogen:** `BP_Holdable_RangeWeapon_Bow` hat genau eine „Ammo Item ID“. `BP_Projectile_Arrow` legt beim Aufprall einen Pfeil zum Aufheben ab (`BP_ItemSpawner`). Köcher `BP_Holster_ArrowQuiver`.
- **Paket:** `GameDefaultMap` = `L_Redirector`, `ServerDefaultMap` = `/Game/Dreamrise_UMSE/Levels/L_Showcase` (Vorführ-Karte), Verpackung auf Shipping, keine Kartenliste (alle Karten werden gekocht), kein Steam-Plugin in `Ash.uproject`, `AdvancedSessions` im Ordner `Plugins`.

## Übersicht je Punkt
| Punkt | UMPS bringt | neu | Skripte (G:/Game/Tools) |
|---|---|---|---|
| Holzsorten, Fels- und Tierbeute | Fällen, Fall, Nachwachsen, „Drop Items“ je Baum, Felsen, Tiere mit Beute | Ash-Baumarten als Kinder von `BP_Environmental_Tree` mit Holzgruppe; Beute für Felsen (Stein, Kupfererz) und Tiere | `add_brushify_trees.py` (Baumliste), `baum_setup.py` (Modelle, Kronen), `ash_tables/apply_loot.py`, `DT_LootLists.csv` (`Ash_Tree_*`, `Ash_Mine_*`, `Ash_Tier_*`) |
| Sammelpflanzen | `BP_Harvestable_Environment` mit Nachwachsen | 29 Einträge (23 Wildpflanzen, 5 Wildfrüchte, Reisig) als Kinder | `pflanzen_setup.py` (Liste `PLAN`: Modell, Beute, Nachwachszeit), `set_herb_mesh.py`, `testkarte_v2/rohstoffe_streuen.py` |
| Verderben | nichts | Ash-Tabelle Haltbarkeit, Zeitprüfung im Inventar und in Kisten, Vorrat bremst | `ash_tables/apply_verderben.py` (Werte), `DT_Items.csv` (`CanDecay`, `DecayTime`, `DecayItem`) |
| Baupläne | nichts | Gelernte Rezepte je Spieler, Bauplan-Gegenstand, Fundorte | `ash_tables/apply_plans.py`, `ash_recipe_info.csv` (Unlock = Fund, 65 Rezepte), `add_station_level.mjs` (`LearnRecipe`) |
| Stationsstufen | eine Tabelle je Station | Tabelle wechselt nach Erweiterungen im Umkreis | `setup_station_level.py`, `add_station_level.mjs`, `check_station_level.py` |
| Pfeilarten | ein Pfeil je Bogen | Auswahl unter vier Pfeilen, Werte je Pfeil | `setup_arrow.py`, `add_arrow.mjs`, `make_arrow_meshes.py`, `ash_tables/ash_pfeil_treffer.csv`, `check_bogen.py` |
| Feinschliff Waffen | Nahkampf mit Verzögerung und Montagen, Holster | Ash-Werte, Kamerastoß, Trefferstopp, Schleifstein | `ash_tables/apply_weapons.py` + `ash_weapons.csv`, `ash_boegen.csv`, `bogen_leiter.py` (Leiter), `check_weapons.py` |
| Ställe, Holzstall, Trog | `BP_Breeder`, Huhn, Wildschwein | Ash-Stall als Kind von `BP_Breeder`, Trog, Nutztiere | `setup_zucht.py` (Arten, Futter, Fläche), `setup_gehege.py` (Trog, Zaun), `stall_holz_teile.py`, `stall_beweglich.json`, `check_zucht.py` |
| Testkarte | `L_AshTests` mit Platz 1 | alle Plätze aus U3–U6 | `testkarte_v2/umzug.json`, `testkarte_v2/handtest_seite.py`, `testkarte_v2/zucht.py`, `esche.py` |
| Tester-Build | Projekt-Einstellungen | Kartenliste, Startkarten, Steam | Ablauf Build 03.11. (STAND, Abschnitt Online-Test), Skill `unreal-packaging` |

## Aufgaben

### Aufgabe g1: Fällen und Abbauen mit Ash-Holzgruppen (8 h)
- Schritte: Je Ash-Baumart ein Kind von `BP_Environmental_Tree` mit Ash-Modell. Arten aus `add_brushify_trees.py` (17 Arten: Eiche a–f, Fichte, Kiefer 1–3, Tanne 1–3, Buche 1–4) und `BP_AshTree_Ash` (Esche, `SM_Tree_3`). „Drop Items“ nach Holzgruppe: Weichholz `Ash_Wood` (Fichte, Kiefer, Tanne), Hartholz `Ash_Wood_Oak` (Eiche, Buche), Eschenholz `Ash_Wood_Ash`. Mengen aus `Ash_Tree_*_FullDestruct`. „Damage Types Multiplier“: Beil voll, alles andere wenig. Die 15 UMPS-Bäume bekommen Weichholz. Felsen (`BP_Environmental_Rock`) nach `Ash_Mine_Stone_Stage`, dazu ein Kupferfelsen als Kind mit `Ash_Mine_Copper_Stage`. `BP_Animal_Chicken` und `_Boar` bekommen die Beute aus `Ash_Tier_Huhn` und `Ash_Tier_Schwein`. Ein Skript, eine Liste, Vorlage `setup_item_bps.py`.
- Nicht in U6: Kerbe, Zittern, Stücke, Totholz und Äste aus dem alten Fällen (UMPS fällt schon, Baustopp-Grund aus 0011). Kirschholz bleibt Endgame.
- Vermutung, im Editor prüfen: Die Demo-Bäume stehen als einzelne Actors, nicht als Foliage. Falls Foliage: Tausch-Weg wie `setup_foliage_resources.py`.
- Prüfung: Eiche gibt Hartholz, Fichte Weichholz, Esche Eschenholz. Messer fällt nicht. Steinfelsen gibt Stein, Kupferfelsen Kupfererz.
- Koop-Prüfung: Gast fällt, beide sehen den Fall, das Holz landet beim Gast. Nachwachsen bei beiden.
- Testkarte: Hof „Waldstück“ (`rohstoffe`): je Holzgruppe eine Baumreihe, Felsen-Reihe, Kiste „Beile“. Blaues Schild je Reihe, Prüfpunkte `AshT_<Nr>_Holzgruppen_P`, `AshT_<Nr>_Felsen_P`.
- Commit: `s7games/Ash` (Bäume, Felsen, Beute).

### Aufgabe g2: Sammelpflanzen (6 h)
- Schritte: Die Liste `PLAN` aus `pflanzen_setup.py` übernehmen (Kräuter Schafgarbe, Brennnessel, Moos, Eisenhut violett; Blau- und Himbeere; Steinpilz, Hallimasch, Fliegenpilz; Flachs, Hanf; Reisig, Grasbüschel, Schilf; Wildfrüchte Mais, Rübe, Kürbis, Paprika, Kohl). Je Eintrag ein Kind von `BP_Harvestable_Environment` mit Modell, Modell nach dem Sammeln, Beute-ID und Nachwachszeit. Pilz-Falle beachten: Größe über die Modell-Eckpunkte, nicht über die Bau-Skalierung (Gedächtnis „Pflanzen-Rohstoffe“). Die UMPS-Pilze und der Beerenstrauch zeigen auf die Ash-Namen aus U3a a1.
- Prüfung: Jede Pflanze einmal sammeln, richtiger Gegenstand, richtige Menge, wächst nach.
- Koop-Prüfung: Gast sammelt, beim Wirt verschwindet die Pflanze gleichzeitig, beide sehen das Nachwachsen.
- Testkarte: Hof „Waldstück“, Musterreihe mit einem Schild je Pflanze, Prüfpunkt `AshT_<Nr>_Sammelpflanzen_P`. Streuen außerhalb der Höfe nach `rohstoffe_streuen.py` (fester Zufallswert).
- Commit: `s7games/Ash`.

### Aufgabe g3: Verderben (10 h)
- Schritte: Werte aus `DT_Items.csv` für die 15 erreichbaren Gegenstände (rohes, gebratenes, verbranntes Fleisch, Fisch 1 und 2 roh und gebraten, drei Beeren, zwei Pilze, drei Suppen). Neue Ash-Tabelle `DT_AshSpoil` (ID, Zeit in Sekunden, Ergebnis), statt `S_InventoryItemData` zu ändern (Gefahr U1: Struktur-Änderung verbiegt alle Zeilen). Ergebnisse `Usable_SpoiledMeat`, `Ash_Berries_Spoiled`, `Ash_Mushroom_Spoiled` neu nach dem U3a-Muster in `DT_ItemData` (Vorlage `Apple`). Ablaufzeit je Stapel in `DataKeys`/`DataValues`. Eine Komponente am Inventar prüft alle 10 s auf dem Server und tauscht abgelaufene Stapel. Kisten genauso, der Vorrat (`Ash_Build_Larder`) halbiert die Zeit. Beim Stapeln gilt die kürzere Zeit. Anzeige im Ash-Tooltip aus U4.
- Vermutung, im Editor prüfen: `DataValues` wird mitgespeichert und beim Verschieben zwischen Plätzen mitgenommen. Falls nicht: eigene Liste im Spielstand.
- Prüfung: Zeiten kurz setzen (rohes Fleisch 60 s), Fleisch wird zu verdorbenem Fleisch, im Inventar, in der Kiste und im Vorrat langsamer. Speichern und Laden mitten in der Zeit.
- Koop-Prüfung: Gast hält Fleisch, es verdirbt bei ihm und wird beim Wirt richtig angezeigt. Gast legt Fleisch in eine Kiste, Wirt nimmt es heraus, die Restzeit bleibt.
- Testkarte: Hof „Bauernhof“ (`essen`): Tisch „Verderben“ mit Fleisch, Beeren und Pilzen auf Kurzzeit, daneben Kiste und Vorrat. Schild, Prüfpunkt `AshT_<Nr>_Verderben_P`.
- Commit: `s7games/Ash`, Werte-Liste in G:\Game.

### Aufgabe g4: Baupläne und gelernte Rezepte (10 h)
- Schritte: Liste „bekannte Rezepte“ je Spieler (Komponente am PlayerState, repliziert, im Spielstand). Rezepte mit Unlock = Fund (65) sind gesperrt, bis der Bauplan gelesen ist. Start, Beruf und Fest bleiben frei (siehe Frage 5). Bauplan-Gegenstände `Ash_Plan_<Rezept>` nach `apply_plans.py`, darunter vermutlich die 19 Deko-Pläne (Teppiche, Bilder; beim Einlesen zählen). Benutzen lehrt das Rezept und verbraucht den Plan, Muster `BP_Holdable_Edible` mit eigener Aktion. Das Herstellen-Fenster aus U4 zeigt gesperrte Rezepte grau. Fundorte: `DT_ItemSpawner_LootBox`, `BP_TreasureChest`, Banditen-Beute (`Ash_Bandit_*`). Die Debug-Kiste `Ash_Debug_Plaene` kommt auf die Testkarte.
- Prüfung: Rezept ist gesperrt, Bauplan lesen, Rezept ist frei, nach Laden noch frei. Doppelter Plan sagt „schon bekannt“ und bleibt im Inventar.
- Koop-Prüfung: Gast lernt, Wirt nicht. Nach dem Neu-Beitreten kennt der Gast das Rezept noch.
- Testkarte: Hof „Werkstatthof“ (`herstellen`): Kiste „Baupläne“ mit allen Plänen, Truhe mit Zufallsplan. Schild, Prüfpunkt `AshT_<Nr>_Bauplaene_P`.
- Commit: `s7games/Ash`.

### Aufgabe g5: Stationsstufen (4 h)
- Schritte: `AC_AshStationLevel` aus `add_station_level.mjs` nachbauen: Er zählt die Erweiterungen im Umkreis und setzt „Crafting Data Table“ am Amboss auf `DT_Crafting_Anvil`, `_Anvil2` oder `_Anvil3`. Die Tabellen bauen aufeinander auf: 16 Rezepte ab Stufe 1, 20 ab Stufe 2, 23 ab Stufe 3 (`ash_recipe_info.csv`, Spalte `List`). Stufe 2 braucht den Löschtrog (`Ash_Build_QuenchTrough`), Stufe 3 dazu den Blasebalg (`Ash_Build_Bellows`). `Campfire2` entfällt, weil der Kochtopf seit U3a eine eigene Station ist. `Furnace2` gibt es seit dem 29.10. nicht mehr.
- Vermutung, im Editor prüfen: Das Fenster liest die Tabelle beim Öffnen neu. Sonst nach dem Wechsel schließen und öffnen.
- Prüfung: Wie `check_station_level.py` (Amboss allein, mit Löschtrog, mit beiden, Reihenfolge falsch, Löschtrog weg).
- Koop-Prüfung: Gast baut den Blasebalg, beide sehen am Amboss Stufe 3.
- Testkarte: Hof „Werkstatthof“: drei Ambosse nebeneinander (Stufe 1, 2, 3) und ein Kasten mit Löschtrog und Blasebalg zum selber Setzen. Schild, Prüfpunkt `AshT_<Nr>_Stationsstufen_P`.
- Commit: `s7games/Ash`.

### Aufgabe g6: Weitere Pfeilarten (5 h)
- Schritte: Zu `Ash_Arrow_Wood` aus U3a kommen `Ash_Arrow_Flint`, `Ash_Arrow_Iron`, `Ash_Arrow_Steel` mit Modellen aus `/Game/Ash/Items/Arrow/` (schon umgezogen). Der Bogen nimmt nicht mehr die feste „Ammo Item ID“, sondern den gewählten Pfeil. Wahl: erster vorhandener Pfeil in fester Reihenfolge, eine Taste wechselt. Schaden je Pfeil als Faktor an `BP_Projectile_Arrow`. Bruch und Steckenbleiben nach `add_arrow.mjs` (10 % in der Welt, 25 % an Figuren). Ton und Wirkung je Boden aus `ash_pfeil_treffer.csv`.
- Prüfung: Jede Art schießen, Schaden steigt Holz < Feuerstein < Eisen < Stahl. Aufheben gibt dieselbe Art zurück. Köcher zeigt die Zahl.
- Koop-Prüfung: Gast wechselt den Pfeil, Wirt sieht das richtige Modell im Flug und im Ziel.
- Testkarte: Hof „Waffenhof“ (`waffen`): Kiste „Pfeile“ mit allen vier Arten, Zielpuppen in 10, 20 und 40 m. Schild, Prüfpunkt `AshT_<Nr>_Pfeilarten_P`.
- Commit: `s7games/Ash`.

### Aufgabe g7: Feinschliff der Waffen (6 h)
- Schritte: Skill `neue-waffe-werkzeug` je umgebauter Waffe. Werte aus `ash_weapons.csv` (Schaden, Holz- und Erzschaden, Haltbarkeit) an die Halte-Klassen aus U3a a4. Bogen-Leiter aus `ash_boegen.csv`: Holzbogen, Hartholzbogen, Legendärer Bogen (Spannzeit, Kraft, Pfeiltempo). Kamerastoß und Rückstoß kommen aus g13. Schleifstein (`Ash_Build_Grindstone`): Schärfe über die Haltbarkeit, Muster `AC_AshSharpen`. Sockel-Namen englisch (`AshGrip_*`).
- Prüfung: Je Waffe drei Treffer an der Zielpuppe, Schaden wie in der Tabelle. Schleifstein hebt die Haltbarkeit.
- Koop-Prüfung: Treffer des Gasts zählen beim Wirt, Kamerastoß nur beim Schlagenden.
- Testkarte: Hof „Waffenhof“: Tisch je Waffengruppe (Schwerter, Äxte, Speere, Bögen), Hof „Arena“ (`kampf`) mit Zielpuppen. Schild, Prüfpunkt `AshT_<Nr>_Waffen_P`.
- Commit: `s7games/Ash`, eine Waffengruppe je Commit.

### Aufgabe g8: Ställe nach UMPS-Züchten, Holzstall und Futtertrog (12 h)
- Schritte: `BP_AshStall` als Kind von `BP_Breeder`, Modell Holzstall (`stall_holz_teile.py`, Teile aus `stall_beweglich.json`). Je Art ein Eintrag (Tier, Futter, Fläche je Tier aus `setup_zucht.py`, Liste `ARTEN2`): Huhn mit Mais, Schwein mit Rübe, Rind mit Stroh, Schaf, Ziege. Nach Frage 3 dazu die Ash-Regeln: neues Tier nur mit Futter im Trog und Männchen plus Weibchen, „Maximum Spawned Animals“ aus der Gehegefläche, Trog füttert nur im eigenen Gehege (40 m ab Stallmitte). Trog `BP_AshTrog` als Behälter, setzbar wie die Kisten aus U3b. Gegenstände `Ash_Build_Stall_Holz` und `Ash_Build_Trog` mit Rezepten `Ash_Recipe_Stall_Holz` und `Ash_Recipe_Trog` (in U3 gestrichen). Nutztiere Rind, Schaf, Ziege und Ash-Huhn als Kinder von `BP_AIBase` (Vorlage `BP_Animal_Chicken`, Modelle aus `create_tiere.py`). Tiere erscheinen nur in Spielernähe.
- Prüfung: Stall und Trog herstellen und setzen. Ein Paar, Futter in den Trog, nach einem Spieltag ein Jungtier. Ohne Futter nichts. Volles Gehege: kein weiteres Tier. Speichern und Laden mit Tieren.
- Koop-Prüfung: Gast füllt den Trog, Jungtier erscheint bei beiden. Gast verlässt das Spiel, Tiere bleiben.
- Testkarte: Hof „Bauernhof“: Stall mit Gehege 39 × 60 m wie `testkarte_v2/zucht.py`, je Art ein Paar, Trog innen, Gegenprobe-Trog außen, Kiste mit Futter, Stall, Zäunen und Trog. Schild, Prüfpunkt `AshT_<Nr>_Stall_P`.
- Commit: `s7games/Ash`.

### Ash-Nahkampf (g11–g15, U6b, entschieden 05.11.)
S7even hat am 05.11. entschieden: Der Ash-Nahkampf kommt in U6, nicht erst nach dem Gleichstand. UMPS hat nur eine Verzögerung und eine Montagen-Liste je Waffe (`BP_Holdable_MeleeWeapon`). Vorbild ist der alte Bau in `G:\Game\Ash`: `/Game/Ash/Systems/Combat/AC_AshKampf` (Rollen je Schlag), Anleitung §43 (Faust, Block, Parade, Wumms) und §50 (Schwert), Gedächtnis „Kombo-System“, „Kampf-Wumms“, „Schwert-Kapitel“.
- **Gemeinsam für g11–g15:** In `H:\ASH` liegt noch nichts davon (kein `AC_AshKampf`, keine `A_Ash_Sword_*`). Die Clips liegen im alten Projekt unter `Vendor/BCD_Anims` (CoolSword V3: Hiebe, Stehen, Bewegung), `Vendor/SwordAnimations9CG` (Block, Parade) und `A_Ash_*`. Sie ziehen wie in U3a um (ganze Ordner, Sicherung nach `H:/ASH_Sicherung/Vendor/`, Liste in `u3_assets.py` ergänzen). Die ESRPG-Wege (`TryAttack`, `ContinueAttack`, `BP_Notify_TraceDamage`) gibt es in UMPS nicht. Sie werden als eigene Ash-Komponente `AC_AshKampf` am UMPS-Spieler neu gebaut, die Treffer laufen über das UMPS-Schadenssystem. Alles auf dem Server, Anzeige per Multicast.
- **Fallen aus dem alten Bau:** Jede Angriffs-Zeile braucht eine eigene Animation, weil die nächste Zeile in der Animation steckt. Montage anhalten nur mit Pause und Fortsetzen. `StopAllMontages` beendet die Kampfhaltung. Hinrichtungs-Clips sind mit den Opfer-Clips gepaart. MetaHuman: vorn ist +Y, rechts ist -X.

### Aufgabe g11: Kombo-Fenster und schwere Kombo (8 h)
- Schritte: `AC_AshKampf` am UMPS-Spieler. Linksklick leichte Kombo, Rechtsklick schwere Kombo (WH, WH2, WH3), je Schlag eine Montage mit Kombo-Fenster-Marke (nächster Schlag nur im Fenster) und Treffer-Marke. Werte je Waffe in einer Ash-Tabelle (Schaden je Schlag, Tempo, Fenster). Schwert zuerst, danach Faust, Axt, Speer mit denselben Bausteinen. Aufladen bleibt aus (S7even 24.10.). Die UMPS-Montagen-Liste der Halte-Klasse zeigt auf die Ash-Komponente.
- Prüfung: Drei Linksklicks im Takt geben A1, A2, A3. Zu spät geklickt beginnt wieder A1. Schwere Kombo dreimal. Schaden wie in der Tabelle.
- Koop-Prüfung: Gast schlägt eine Kombo, der Wirt sieht alle drei Schläge, der Schaden zählt beim Wirt.
- Testkarte: Hof „Arena“ (`kampf`): Tisch „Nahkampf“ mit Schwert, Axt, Speer, Zielpuppen. Schild, Prüfpunkt `AshT_<Nr>_Kombo_P`.
- Commit: `s7games/Ash`, Clips-Umzug getrennt vom Blueprint.

### Aufgabe g12: Block und Parade ohne Schild (6 h)
- Schritte: Strg halten blockt (mit und ohne Waffe). Strg kurz vor dem Treffer ist eine Parade (Fenster 0,2 s), der Angreifer taumelt 1,5 s, danach ist ein Linksklick ein Konter (1 s). Block kostet Ausdauer und bricht bei leerer Ausdauer, die Parade kostet nichts. Werte wie Anleitung §43.5 und §43.15. Clips: Block und Parade aus 9CG, Konter aus BCD.
- Prüfung: Block hält einen Schlag ab, Parade lässt den Gegner taumeln, Konter trifft. Leere Ausdauer bricht den Block.
- Koop-Prüfung: Gast pariert einen Gegner, beide sehen das Taumeln. Der Block-Zustand liegt auf dem Server (Lehre §43.6).
- Testkarte: Hof „Arena“: ein Gegner, der in festem Takt schlägt. Schild, Prüfpunkt `AshT_<Nr>_Parade_P`.
- Commit: `s7games/Ash`.

### Aufgabe g13: Taumeln mit Kamerastoß (5 h)
- Schritte: Treffer lassen den Gegner taumeln (0,6 s) und zurückweichen (20, 52, 72, 80 cm je Schlagstärke). Kamerastoß beim Schlagenden, Stärke nach Schaden (Vorlage `BP_AshTrefferStoss`, Frequenz in rad/s). Blut und Funken per Multicast (`AshTrefferFX`). Schalter `AshWumms 0|1` zum Vergleichen. Kein Trefferstopp als Hauptmittel (Videomessung Crimson Desert, Gedächtnis „Kampf-Wumms“). Skill `game-feel`.
- Prüfung: Gegner taumelt und weicht zurück, die Kamera stößt, mit `AshWumms 0` nichts davon.
- Koop-Prüfung: Kamerastoß nur beim Schlagenden, Taumeln und Blut bei beiden.
- Testkarte: Hof „Arena“, gleicher Platz wie g11. Prüfpunkt `AshT_<Nr>_Wumms_P`.
- Commit: `s7games/Ash`.

### Aufgabe g14: Lauf- und Schleich-Angriff (3 h)
- Schritte: Linksklick im Sprint nimmt die Zeile `_Run`, geduckt von hinten `_Schleich`. Wahl nach Lage wie im alten `AshLaufAngriff` (Vorrang Hinrichtung, dann Sprint, dann Schleichen, sonst A1). Schleich-Angriff macht mehrfachen Schaden an ahnungslosen Gegnern.
- Prüfung: Sprint-Schlag und Schleich-Schlag spielen den richtigen Clip, Schleich-Schaden höher.
- Koop-Prüfung: Gast schleicht, Wirt sieht den richtigen Clip.
- Testkarte: Hof „Arena“: Gegner mit dem Rücken zum Eingang. Prüfpunkt `AshT_<Nr>_Schleich_P`.
- Commit: `s7games/Ash`.

### Aufgabe g15: Hinrichtung (6 h)
- Schritte: Hinrichtung von vorn und von hinten an taumelnden oder ahnungslosen Gegnern, Spieler- und Opfer-Clip gepaart (alter `AshHinrichtungSuchen`). Vermutung, im Editor prüfen: Die UMPS-Gegner (Kinder von `BP_AIBase`) haben ein anderes Skelett, dann die Opfer-Clips umrechnen. Gegner erscheinen nur in Spielernähe.
- Prüfung: Vorn und hinten je einmal, Gegner tot, Figuren stehen danach richtig.
- Koop-Prüfung: Gast richtet hin, beide sehen beide Clips gleichzeitig.
- Testkarte: Hof „Arena“, gleicher Gegner wie g14. Prüfpunkt `AshT_<Nr>_Hinrichtung_P`.
- Commit: `s7games/Ash`.

### Aufgabe g9: Vollständige Testkarte (6 h)
- Schritte: Liste aller Plätze aus U3a, U3b, U4, U5 und U6 gegen `Tools/testkarte_v2/umzug.json` abgleichen. Jeder Raum dort (Mitte, Kleidung, Waffen, Kampf, Rohstoffe, Herstellen, Bauen, Essen, Wasser, Bewegung, Schlafen, Materialraum) hat auf `L_AshTests` einen Hof. Leer bleiben nur die drei „später“-Räume (Friedhof, Dorf, Steinkreis). Jeder Gegenstand aus `DT_ItemData` liegt in einer Kiste oder auf einem Tisch. Prüfung ohne Editor: neues Skript nach dem Muster von `testkarte_v2/pruefen.py` vergleicht die Gegenstands-IDs mit der Kisten-Beute und meldet Fehlendes. Temperatur-Zone und Wasser fehlen seit U2 (Bericht U2). Danach Handtest-Seite mit `handtest_seite.py` als Artifact mit Urteils-Knöpfen, deutscher Text, englische Spielnamen, genau welcher Gegenstand aus welcher Kiste wohin.
- Vermutung, im Editor prüfen: Die feste SaveID-Regel (`saveids.py`) betrifft nur das alte ESRPG-Speichern. In UMPS prüfen, ob gesetzte Actors beim Laden neu entstehen.
- Prüfung: Abgleich meldet 0 fehlende Gegenstände, 0 Räume ohne Hof. Handtest mit zwei Spielern bestanden.
- Koop-Prüfung: Ein Rundgang mit zwei Fenstern über alle Höfe, je Hof ein Prüfpunkt angelaufen.
- Testkarte: Raum-Übersicht `umzug.json` um die neuen Plätze ergänzen (Abschnitt „ziele“).
- Commit: `s7games/Ash` (Karte), Abgleich-Skript und Handtest-Liste in G:\Game.

### Aufgabe g10: Tester-Build (5 h, davon etwa 2 h Kochen)
- Schritte: Checkliste unten abarbeiten. Bauen mit `RunUAT BuildCookRun` wie am 03.11. Ausgabe `H:/AshBuild/Gleichstand/Windows`, der alte Build bleibt als Rückweg.
- Prüfung: Liste „Prüfung vor Weitergabe“ grün.
- Koop-Prüfung: zwei Instanzen auf einem Rechner über IP, danach mit dem Freund über Steam, falls U5 Steam eingerichtet hat.
- Testkarte: keine Änderung, sie ist die Tester-Welt.
- Commit: `s7games/Ash` (Config), Bericht in G:\Game.

## Liste für den Tester-Build
**Packaging-Einstellungen** (`Config/DefaultGame.ini`, Projekt-Einstellungen → Packaging)
- [ ] Bauart Development wie am 03.11. (Protokoll und Konsole bleiben für Fehlerberichte). Steht heute auf Shipping.
- [ ] Kartenliste setzen: `L_Redirector`, `L_Lobby`, `L_AshTests`. Ohne Liste kocht er alle Karten, auch die Vorführ-Karten `L_Demo`, `L_Showcase` und House Forge `Showcase`.
- [ ] `ServerDefaultMap` von `L_Showcase` auf `L_AshTests`. Startkarten in `BP_AshGameInstance` prüfen (Lehre 01.11.: „Neues Spiel“ lief ins Leere).
- [ ] `IncludeCrashReporter=True` für Tester, `bCompressed=True` (alter Build 11–12 GB).
- [ ] Visual Studio 2022 und .NET Framework 4.8.1 SDK vorhanden, `-unrealexe=…/UnrealEditor-Cmd.exe`.
- [ ] Vorher `UnrealEditor-Cmd Ash.uproject -run=DataValidation`, alle Fehler weg. Leere 0-Byte-`.uasset` suchen (ließen am 31.10. den Kochlauf scheitern).

**Was drin sein muss**
- [ ] Alles aus U3a bis U6: 431 Gegenstände, Stationen, Bauen, Ash-Fenster, Figur mit Kleidung, Fällen, Pflanzen, Verderben, Baupläne, Stufen, Pfeile, Stall.
- [ ] Lobby mit Charakter-Erstellung, „New Game“, „Host“ und „Join“, Speichern und Fortsetzen.
- [ ] Discord-Eintrag im Menü (`https://discord.gg/da2UfGsZff`), wie im Build vom 03.11.

**Was ausgeschaltet wird**
- [ ] Spawner und Abwurf moderner Dinge auf der Karte: `BP_AirdropWorldSpawner`, `BP_CarSpawner`, Waffen-Spawner (`DT_ItemSpawner_Weapons`, `_Ammo`, `_Airdrop`).
- [ ] Editor-Plugins `ModelContextProtocol` und `AllToolsets` dürfen nicht ins Paket. Vermutung: Sie sind nur Editor-Module, im Paket-Protokoll prüfen.
- [ ] `AppleARKitFaceSupport`, `LiveLink`, `ChaosVehiclesPlugin`: nur abschalten, wenn kein Inhalt sie braucht (Fahrzeuge sind laut U2 „später“). Vermutung, im Editor prüfen.
- [ ] Keine Paket-Spuren: Im Ausgabeordner und im Protokoll keine Namen UMPS, Dreamrise, UMSE, UMSP. Gekochte Dateien aus `/Game/Dreamrise_UMSE/` zählen und klären.

**Prüfung vor Weitergabe**
- [ ] Paket starten, Lobby, neue Welt, 5 Minuten spielen, speichern, beenden, fortsetzen.
- [ ] Protokoll `Saved/Logs/Ash.log` ohne „Accessed None“, „Ensure condition failed“ und „invalid ShaderMap“. Die SM5-Falle der Haut-Materialien (`M_AshFaceBaked`, `M_AshSkinBaked`, Fehler X4510) erneut prüfen.
- [ ] Zwei Instanzen: Wirt eröffnet, Gast tritt bei, beide bauen, kämpfen, handeln über eine Kiste.
- [ ] Kurzer Durchgang der Handtest-Seite aus g9 im Paket (5 Stichproben).
- [ ] Tester-Hinweis: alte Spielstände vom 03.11. gelten nicht, neue Welt anlegen. Versand und Discord-Beitrag nur nach Ja von S7even.

**Steam und Koop** (belegt aus STAND, Online-Test 31.10. bis 03.11.)
- [ ] UE 5.8 hat keinen `SteamNetDriver`: Plugin `SteamSockets` und Treiber in `DefaultEngine.ini` wie im alten Projekt. In `H:\ASH` ist Steam noch nicht eingerichtet (Bericht U2), Entscheidung in U5.
- [ ] `AdvancedSessions` und `AdvancedSteamSessions` (Fassung für 5.8 neu bauen, Quelle `UMSP_SteamPack_V5`), Einladung annehmen und „Join“ aus der Freundesliste.
- [ ] `steam_appid.txt` (Test-ID 480) neben die Programmdateien. Der Test mit dem Freund ist noch nie gelaufen, er ist Pflicht vor dem Versand.

## Abschluss
- Bericht nach `docs/analysis/` (Gebaut, Entscheidungen, Gelernt, Fehler, Offen), Zeile in `docs/STAND.md`, Kapitel-Stand in `docs/ROADMAP.md`, Push `s7games/Ash`.
- **Schätzung: 100 h, also etwa 12–13 Arbeitstage** (g1 8, g2 6, g3 10, g4 10, g5 4, g6 5, g7 6, g8 12, g9 6, g10 5, g11 8, g12 6, g13 5, g14 3, g15 6). Das ist mehr als die 3–4 Tage der Roadmap. Gründe: Verderben, Baupläne und der Ash-Nahkampf fehlen in UMPS ganz, die Nutztiere auch.
- Danach ist der Gleichstand erreicht. Die Kapitel-Tabelle der Roadmap wird für `H:\ASH` neu sortiert. Qualität (Gut, Meister) und der Dorf-Händler kommen als normale Kapitel.

## Fragen für den Morgen
1. **U6 teilen wie U3?** Vom Koordinator vorläufig entschieden (siehe „Teilung in U6a und U6b“), S7even bestätigt am Morgen. Noch offen: Kommt U6b ganz oder teilweise erst nach dem Tester-Build?
2. **Nahkampf:** Entschieden 05.11.: Der Ash-Nahkampf kommt in U6b (Aufgaben g11–g15).
3. **Stall:** UMPS-Brüter allein oder mit Ash-Regeln? Vorschlag: `BP_Breeder` als Grundlage plus zwei Ash-Regeln: nur mit Futter im Trog und Fläche bestimmt die Tierzahl. Anlocken mit Futter in der Hand später.
4. **Tierarten:** UMPS hat nur Huhn und Wildschwein. Vorschlag: in U6 nur die Nutztiere für den Stall (Rind, Schaf, Ziege, Ash-Huhn). Wolf, Bär, Hirsch und die übrigen Wildtiere als eigenes Kapitel direkt nach dem Gleichstand.
5. **Berufs-Rezepte:** 173 Rezepte waren in Ash an eine Berufsstufe gebunden. Vorschlag: in U6 frei lassen und nur die 65 Bauplan-Rezepte sperren. Die Berufe kommen später mit dem Fertigkeitsbaum.
