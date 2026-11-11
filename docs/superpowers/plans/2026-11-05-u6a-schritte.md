# Plan: U6a „Welt und Tiere“, Schritte bis zum Handtest

Datum: 2026-11-05 (Nachtmodus, ohne Editor vorbereitet, in H:\ASH nur Dateilisten und Namen aus `.uasset`-Dateien gelesen) · Bezug: [U6-Plan](2026-11-05-u6-ash-eigenes.md) (Aufgaben g1, g2, g8, Fragen 1–5), [Liste: was in U3 nicht umzieht](../../analysis/2026-11-05-u3-nicht-umgezogen.md), Zuordnung [`Tools/ash_tables/u6a_welt.csv`](../../../Tools/ash_tables/u6a_welt.csv)

## Ziel
In H:\ASH geben Bäume Holz nach Ash-Holzgruppen, Felsen Stein und Erz, Wildtiere Ash-Beute. Die Ash-Sammelpflanzen wachsen nach. Ein Holzstall mit Futtertrog züchtet Huhn, Schwein, Rind, Schaf und Ziege nach Ash-Regeln. Alles gilt im Koop und übersteht Speichern und Laden. Ende: Höfe „Waldstück“ und „Bauernhof“ auf `L_AshTests`, Handtest mit zwei Fenstern bestanden.

## Feste Regeln (gelten für jeden Schritt)
1. **Vor jedem Skript prüfen, ob Play läuft.** Wenn ja: warten. Die Wiederherstellungsdatei nicht wegschieben.
2. **Kein `reload_packages`.** Ungespeichertes nie neu laden. Lieber S7even den Editor neu starten lassen.
3. **Sammelfunktionen nie mit alten Skripten überschreiben.** `add_baum.mjs`, `add_wolf.mjs`, `add_stall_info.mjs` sind nur Vorlagen. Nach jedem mjs-Lauf per `read_graph_dsl` zurücklesen, erst dann speichern. Jeden Graphen nur in einem Skript-Schritt schreiben.
4. **Blueprint-DSL nur bei englischer Oberfläche.** Nach jeder DSL-Änderung speichern.
5. **Alle Bäume fällbar.** Jeder Baum auf einer Karte ist ein Kind von `BP_Environmental_Tree`. Keine Deko-Bäume, auch nicht als Foliage.
6. **Gegner und Tiere erscheinen nur in Spielernähe** (60 m an, 80 m aus) und verschwinden, wenn die Spieler weit weg sind. Auf die Karte kommen keine Tiere als feste Actors, nur Stall und Zahlen.
7. **Keine Play-Prüfketten bei ausgeschaltetem Bildschirm** (Grafikspeicher voll, Bluescreen 0x18). Nur kleine Stücke, mindestens 40 s Abstand.
8. **Testkarte `L_AshTests` mitziehen:** Neues bekommt Platz im passenden Hof, Kiste oder Tisch, blaues Schild mit englischem Spielnamen und Prüfpunkt. Kisten leeren sich beim Spielstart, deshalb liegen die Gegenstände als Welt-Gegenstände davor (wie `u3_testkarte.py`).
9. **Ordner:** Platzierbares unter `/Game/Ash/Buildings/…`, Welt unter `/Game/Ash/World/…`, Fremdpakete unter `/Game/Vendor/<Paket>/`. Keine Namen mit UMPS, Dreamrise, UMSE oder UMSP.
10. **Nur ein Editor offen.** Beide Projekte heißen `Ash`. Umzug nur bei geschlossenem H:\ASH-Editor.
11. Bauteile brauchen „Component Replicates“. Server rechnet, Clients zeigen an.
12. Beim Beenden des Editors das Fenster „Save Content“ prüfen und bewusst „Save Selected“ oder „Don't Save“ wählen.
13. Git in H:\ASH nur `git commit -- <pfade>`. Vor jedem Löschen `git ls-files`, gelöscht wird nur nach Ja von S7even, gesammelt am Schluss.

### Aufrufe
```bash
PY="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
# Play-Prüfung vor jedem Skript (Regel 1):
"$PY" /g/Game/Tools/ue_remote.py "import unreal; print('PLAY', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())" --timeout 10
# Skript im Editor:
"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/<skript>.py <teil>" --timeout <N>
# Play-Prüfung mit Urteil:
ASH_ROOT=H:/ASH bash /g/Game/Tools/run_check.sh "Tools/ash_tables/u6a_check.py <teil>" ASH-U6A
# DSL:
MSYS_NO_PATHCONV=1 node /g/Game/Tools/ash_tables/u6a_zucht.mjs <abschnitt>
```

### Koop-Block (gilt, wo „Koop“ steht)
- **K1** Listen Server, zwei Fenster (Play → Net Mode „Play As Listen Server“, 2 Spieler).
- **K2** Was der Server tut, sieht der Client richtig, und umgekehrt.
- **K3** Wiederbeitritt: Client verlässt das Spiel, tritt neu bei, Stand ist gleich. Spät beitretender Spieler sieht alles.
- **K4** Speichern und Laden: Spielstand speichern, Karte neu öffnen, Stand ist gleich.

## Voraussetzungen
- U3a, U3b, U4 und U5 im Handtest abgenommen (Entscheidung 0010). U3b liefert Zäune, Tore und Kisten, U4 das Kisten-Fenster.
- Aus U5 fertig: `run_check.sh` mit `ASH_ROOT` (u1.1), `lager_deps_offline.py` mit `--quelle` und `--ziel` (u2.1), `u3_einspielen.py` mit Ordner-Parameter (u5.3).
- Plan-Fragen 1, 3 und 4 beantwortet. Neue Fragen 1–5 (unten) beantwortet.
- Editor auf Englisch, MCP auf Port 8000.

## Die Zuordnung (`u6a_welt.csv`, 238 Zeilen)
| Aufgabe | Gruppe | Zeilen | Aktion |
|---|---|---|---|
| g1 | UMPS-Grundklassen (`BP_Environmental`, `_Tree`, `_Rock`, `_SnowRock`) | 4 | 2 nutzen, 2 anpassen |
| g1 | UMPS-Bäume (`BP_Environmental_Tree_*`) | 14 | anpassen |
| g1 | Ash-Bäume `BP_AshTree_*` | 27 | neu |
| g1 | Felsen `BP_AshRock_*` | 4 | neu |
| g1 | Tierbeute Huhn, Wildschwein · Beute-Zeilen aus `DT_LootLists` | 2 · 9 | anpassen |
| g1 | Schadensarten und Halte-Klassen | 5 | nutzen |
| g1 | Ash-Modelle · Fremdpakete | 3 · 5 | umziehen |
| g1 | alte Baumteile · Skripte | 6 · 12 | entfällt bzw. 3 neu, 9 nur Vorlage |
| g2 | UMPS-Sammeln (`BP_Harvestable*`) | 15 | nutzen |
| g2 | Ash-Sammelpflanzen `BP_AshCollectable_*` | 37 | neu (28 aus `PLAN`, 9 ältere) |
| g2 | Ash-Modelle · Fremdpakete | 8 · 7 | umziehen |
| g2 | Äste, Platzhalter-Beere, Foliage-Teile · Skripte | 4 · 5 | entfällt |
| g8 | UMPS-Teile (`BP_Breeder`, `BP_AIBase`, Kisten, `S_BuildSave` …) | 7 | nutzen |
| g8 | Stall, Trog, Geister, Bauteile, Anzeige · Daten- und Rezeptzeilen | 7 · 4 | neu |
| g8 | Nutztiere `BP_AshAnimal_*` | 15 | neu |
| g8 | Modelle, Symbole, Fremdpakete, Türliste | 9 | umziehen |
| g8 | Beute-Zeilen · Skripte U3a | 4 · 2 | anpassen |
| g8 | alte ESRPG-Ställe, Kadaver, Herde … · Skripte | 9 · 12 | entfällt |

Spalten: `ash_teil, art, ash_quelle, umps_gegenstueck, ziel_pfad_h_ash, eltern_bp, komponente, replikation, aktion, aufgabe, skript, pruefung, notiz`. Vermutungen tragen „Vermutung, im Editor prüfen“.

## Funde aus den Namenslisten (neu gegenüber dem Plan)
- **27 Ash-Bäume, nicht 18:** 6 Eichen, 10 Fichten (`Spruce`, `_Half_01–04`, `_Small_05–07`), 3 Kiefern, 3 Tannen, 4 Buchen, 1 Esche.
- **14 UMPS-Bäume, nicht 15.** Alle werfen `Ash_Wood` und `Ash_Apple`, darunter eine Palme (`Tree_Desert_01`).
- **Fremdmodelle fehlen in H:\ASH fast ganz:** Bäume, Stümpfe, Pflanzen, Tiere, Stalltüren. Dort liegen nur Teile von Brushify (63 Dateien), MAEOakForest (10), MedievalGameEnvironment (20), Modular_MedievalTown_WI (7) und UltimateFarming (46).
- **Bäume auf `L_AshTests` sind Actors** (zum Beispiel 84 × `Tree_Golden_02`). Die drei `InstancedFoliageActor` tragen nur Gras und Büsche. Die Vermutung im Plan stimmt nach der Datei.
- **Felsen** geben über „Mined Item ID“ (`Ash_Stone`), „Drop Items“ gibt es in der Basis auch.
- **UMPS-Pilze und Beerenstrauch** zeigen schon auf `Ash_Mushroom_Porcini`, `_FlyAgaric`, `Ash_Berries`.
- **Huhn** wirft `RawChickenMeat` (UMPS-ID, noch in `DT_ItemData`).
- **`BP_Breeder`** wird gesetzt wie jedes Bauteil gespeichert und geladen (Ort, Klasse): `BP_Holdable_Building`/`_BuildingPlan` hängen beim Setzen `BPC_BuildingComponent` per AddComponentByClass an, „Load Buildings“ im `SurvivalGamemode` erzeugt ihn neu. `BPI_ServerSaveSystem` hat kein Bauteil, nur `BPC_ServerSaveSystem` und `SurvivalGamemode`. Nicht gespeichert: „Spawned Animals“; nach dem Laden zählt er ab 0 und erzeugt neue Tiere bis zum Maximum, jedes kostet ihn 30 Schaden (ApplyDamage self), kein Futter-Teil (Leseprüfung U2, 05.11.). `S_BuildSave` hat `CustomString`.
- **Alte ESRPG-Ställe** `Ash_Farm_ChickenCoop`, `_PigCoop`, `_ChickenFeeder`, `_PigFeeder` sind in H:\ASH samt Werkbank-Rezept (neue Frage 2).
- **Eisenerz hat keine Quelle** (neue Frage 4).
- **Alte Tiere und ihre ABPs** sind Kinder von `BP_AshEnemy_Wolf` (ESRPG). Sie werden neu geschrieben, nicht umgezogen.
- **`u3_testkarte.py`** entfernt bei jedem Lauf die Ordner `2_` bis `6_`. U6a legt deshalb eigene Ordner `AshTests/U6a_*` an.
- **Fichten-Modelle** hängen an `/Game/Ash/World/Regions/Valley/MI_Ash_Fichte_Blatt`.
- **`PLAN`** hat 28 Einträge: 23 Sammelpflanzen (Reisig = `Bush_Dead` gehört dazu) und 5 Wildfrüchte. Dazu 9 ältere Sammelobjekte (Busch S/M/L, Gras A/B, Schilf A–C, Lehm).

## Testkarte: Plätze
- **Hof „Waldstück“** = Platz 2 „Resources“ aus U3a, ausgebaut (neue Frage 5). Ordner `AshTests/U6a_Waldstueck`. Prüfpunkte `AshT_2_Holzgruppen_P`, `AshT_2_Felsen_P`, `AshT_2_Tierbeute_P`, `AshT_2_Sammelpflanzen_P`.
- **Hof „Bauernhof“** = Platz 5 „Food and Potions“ aus U3a, ausgebaut. Ordner `AshTests/U6a_Bauernhof`. Prüfpunkt `AshT_5_Stall_P`.
- Streugut außerhalb der Höfe: Ordner `AshTests/U6a_Streu`.
- Lage hinter der Platz-Reihe, weg von Platz 1–7 (Vermutung, im Editor prüfen, ob die Fläche frei ist). U5 belegt Platz 4 und 7.

## Aufgaben

### g1: Fällen und Abbauen mit Ash-Holzgruppen (8 h 10 min)

#### g1.1 Bestand ablesen (30 min)
- Tun: H:\ASH-Editor offen, englisch. Play prüfen. `u6a_welt.py lesen` gibt es noch nicht, darum diesmal Python direkt: Standardwerte von `BP_Environmental`, `_Tree`, `_Rock`, `_Tree_Green_01` drucken (Health, Maximum Health, Damage Types Multiplier, Drop Items, Mined Item ID, Respawn Timeout, Normal Mesh, Destroyed Mesh). Auf `L_AshTests` alle StaticMeshActors mit Baum-Modell zählen. Einmal Play allein: einen UMPS-Baum mit dem Beil fällen, Fall-Richtung und Nachwachsen ansehen. Nichts speichern.
- CSV: Zeilen `BP_Environmental`, `BP_Environmental_Tree`, `BP_Environmental_Rock`, `BP_AshInstanced_<Baum>`.
- Prüfung: Jede Vermutung dieser Zeilen bestätigt oder ersetzt. Werte in `H:/ASH/Saved/u6a/bestand.txt`.
- Koop: – (nur allein).
- Testkarte: keine Änderung.

#### g1.2 Umzugsliste ohne Editor (30 min)
- Tun: Eine Liste für g1, g2 und g8, damit der Editor nur einmal wechselt. Alle Zeilen mit `aktion = umziehen` aus der CSV:
  `python -I /g/Game/Tools/archiv-altes-ash/lager_deps_offline.py H:/ASH/Saved/u6a/umzug.txt --quelle G:/Game/Ash/Content --ziel H:/ASH/Content /Game/Ash/Items/Resources/SM_AshTree_Spruce_Gruen /Game/Ash/Items/Resources/SM_AshPilz_Porcini_v1 … /Game/Ash/Systems/Farming/Stall /Game/Ash/UI/Icons/T_AshIcon_Ash_Build_Stall /Game/Ash/UI/Icons/T_AshIcon_Ash_Build_Trog /Game/Ash/Characters/Animals/M_AshStier`, dazu die Modellpfade aus den Spalten `notiz` der Baum-, Fels- und Pflanzenzeilen sowie Tier-Modelle und Animationen.
- CSV: alle 32 Zeilen `umziehen`.
- Prüfung: Liste ohne `/Game/EasySurvivalRPG`, ohne `BP_AshEnemy_Wolf`, ohne BlackCherryBrokenTrunks01. Größe je Paket notiert (EuropeanBeech: nur die vier Buchen).
- Koop: –.
- Testkarte: keine Änderung.

#### g1.3 Sicherung (15 min)
- Tun: `H:/ASH_Sicherung` erneuern. `/Content/Vendor/` ist in H:\ASH git-ignoriert: `H:/ASH/WIEDERHERSTELLEN.md` um die neuen Pakete ergänzen.
- CSV: Zeilen `/Game/Vendor/*`.
- Prüfung: Sicherung hat den Stand von heute.
- Koop: –. Testkarte: keine Änderung.

#### g1.4 Umzug (45 min)
- Tun: H:\ASH-Editor zu, G:\Game-Editor offen.
  `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/lager_migrate.py H:/ASH/Saved/u6a/umzug.txt H:/ASH/Content" --timeout 1200`
  Danach G:\Game-Editor schließen („Don't Save“, Pakete ansehen).
- CSV: alle Zeilen `umziehen`.
- Prüfung: Dateizahl je Ordner gleich der Liste. Keine Datei in H:\ASH überschrieben.
- Koop: –. Testkarte: keine Änderung.

#### g1.5 Prüfen und Lizenzen (30 min)
- Tun: H:\ASH-Editor öffnen. Play prüfen. Je Paket
  `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_vendor_migration.py Vendor/<Paket>" --timeout 600`, ebenso für `Ash/Items/Resources`, `Ash/Systems/Farming/Stall`, `Ash/UI/Icons`.
  Herkunft in `docs/reference/lager-lizenzen.md` mit Ziel H:\ASH.
- CSV: alle Zeilen `umziehen`.
- Prüfung: alles grün, keine fehlende Textur im Log.
- Koop: –. Testkarte: keine Änderung.

#### g1.6 `u6a_welt.py` schreiben (60 min, ohne Editor)
- Tun: Neues Skript `Tools/ash_tables/u6a_welt.py`. Liest `u6a_welt.csv` und `DT_LootLists.csv`, rechnet alte Namen über `u3_umbenennen.csv` um. Teile: `lesen`, `ordnen`, `baeume`, `umps_baeume`, `deko_baeume`, `felsen`, `tierbeute`, `pflanzen`, `pruefen`. Bricht bei Play ab. Kinder nur anlegen, wenn sie fehlen, Werte nur beim Anlegen oder mit `--werte` (Muster `setup_item_bps.py`). Speichert nur eigene Assets. Teil `pruefen` läuft auch ohne Editor (`python -I … pruefen --dry`) und vergleicht jede Beute-ID mit den Namen in `DT_ItemData`.
- CSV: Zeile `ash_tables/u6a_welt.py`, alle Beute-Zeilen.
- Prüfung: `python -I Tools/ash_tables/u6a_welt.py pruefen --dry` meldet 0 fehlende IDs.
- Koop: –. Testkarte: keine Änderung.

#### g1.7 Ordnen und Ash-Bäume anlegen (50 min)
- Tun: Play prüfen. Erst die umgezogenen Ash-Modelle in die Ziel-Ordner der CSV verschieben (`rename_asset`, danach Weiterleitungen auflösen), dann die Bäume:
  `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_welt.py ordnen" --timeout 300`
  `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_welt.py baeume" --timeout 600`
  27 Kinder von `BP_Environmental_Tree` unter `/Game/Ash/World/Environment/Trees/`: Normal Mesh, Destroyed Mesh (Stumpf), Health nach Höhe, Drop Items nach Holzgruppe (Menge nach neuer Frage 3), Damage Types Multiplier (Beil 1,0, Messer 0, sonst 0,1), Respawn Timeout aus 3 Spieltagen.
- CSV: 27 Zeilen `BP_AshTree_*`, dazu alle Ash-Modelle mit `ordnen` (`SM_AshTree_Spruce_Gruen*`, `SM_AshRock_*`, `SM_AshPilz_*`, `SM_AshEisenhut_*`, `SM_AshBush_*`, `SM_AshClay_Mound`, `SM_AshStall_HolzFertig`, `M_AshStallHolz_*`).
- Prüfung: Keine Weiterleitung unter `/Game/Ash/Items/Resources/` und `/Game/Ash/Systems/Farming/` übrig. Buchen-Texturen auf 4096. `u6a_welt.py pruefen` zeigt je Baum Modell, Holz-ID, Faktoren. Eiche `Ash_Wood_Oak`, Fichte `Ash_Wood`, Esche `Ash_Wood_Ash`.
- Koop: –. Testkarte: keine Änderung.

#### g1.8 UMPS-Bäume anpassen (20 min)
- Tun: Play prüfen. `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_welt.py umps_baeume" --timeout 300`. Drop Items Weichholz, `Ash_Apple` nach neuer Frage 3, Faktoren wie die Ash-Bäume.
- CSV: 14 Zeilen `BP_Environmental_Tree_*`.
- Prüfung: kein UMPS-Baum ohne `Ash_Wood`.
- Koop: –. Testkarte: die gesetzten UMPS-Bäume der Karte geben jetzt Ash-Beute. Nichts verschieben.

#### g1.9 Deko-Bäume suchen (15 min)
- Tun: `u6a_welt.py deko_baeume` (nur lesen) auf `L_AshTests` und `L_Lobby`: jeder StaticMeshActor oder Foliage-Eintrag mit Baum-Modell.
- CSV: Zeilen `BP_AshInstanced_<Baum>`, `FT_AshTree_*`.
- Prüfung: 0 Treffer. Sonst Liste an S7even (Regel 5), nichts entfernen.
- Koop: –. Testkarte: keine Änderung.

#### g1.10 Felsen (30 min)
- Tun: Play prüfen. `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_welt.py felsen" --timeout 300`. `BP_Environmental_Rock` und `_SnowRock` mit Ash-Stein-Beute, neue Kinder `BP_AshRock_Stone_01`, `_02`, `_Copper` (und `_Iron` nach neuer Frage 4) unter `/Game/Ash/World/Environment/Rocks/`. Spitzhacke 1,0, Messer 0, sonst 0,1.
- CSV: Zeilen `BP_Environmental_Rock`, `_SnowRock`, 4 × `BP_AshRock_*`, `Ash_Mine_*`, `Mine_DestructStage_Iron`.
- Prüfung: `u6a_welt.py pruefen` zeigt Beute je Fels.
- Koop: –. Testkarte: keine Änderung (kommt in g1.12).

#### g1.11 Tierbeute (20 min)
- Tun: Play prüfen. `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_welt.py tierbeute" --timeout 120`. Items to Drop von `BP_Animal_Chicken` nach `Ash_Tier_Huhn`, von `BP_Animal_Boar` nach `Ash_Tier_Schwein`.
- CSV: Zeilen `BP_Animal_Chicken`, `BP_Animal_Boar`, `Ash_Tier_Huhn`, `Ash_Tier_Schwein`.
- Prüfung: Werte zurückgelesen, keine UMPS-ID mehr.
- Koop: –. Testkarte: Das Huhn und das Wildschwein der Demo bleiben, wo sie sind.

#### g1.12 Hof „Waldstück“ (60 min)
- Tun: `Tools/ash_tables/u6a_testkarte.py` neu (Muster `u3_testkarte.py`, `testkarte_v2/esche.py`), Teil `waldstueck`. Play prüfen.
  `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_testkarte.py waldstueck" --timeout 300`
  - Baumreihe „Softwood“: `BP_AshTree_Spruce`, `_Pine_01`, `_Fir_01`, dazu ein UMPS-`Tree_Green_01`.
  - Baumreihe „Hardwood“: `BP_AshTree_Oak`, `_Beech_01`.
  - Baumreihe „Ash Wood“: zwei `BP_AshTree_Ash`.
  - Felsenreihe „Rocks“: `BP_AshRock_Stone_01`, `_Stone_02`, `_Copper`, `_Iron`, ein UMPS-`BP_Environmental_Rock`.
  - Kiste „Hatchets“ (`BP_BigChest`), davor als Welt-Gegenstände: `Ash_Hatchet_Stone`, `_Copper`, `_Metal`, `_Steel`, `Ash_Pickaxe_Stone`, `_Copper`, `_Metal`, `_Steel`, `Ash_Knife_Copper` (Gegenprobe).
  - Blaues Schild je Reihe, Prüfpunkte `AshT_2_Holzgruppen_P`, `AshT_2_Felsen_P`, `AshT_2_Tierbeute_P` (freie Fläche, dort lässt `u6a_check.py tierbeute` die Tiere erscheinen).
- CSV: Zeile `ash_tables/u6a_testkarte.py`.
- Prüfung: `u6a_testkarte.py pruefen` zählt Schilder, Prüfpunkte, Reihen. Kein Teil in Ordnern `2_` bis `6_`. Karte speichern.
- Koop: –. Testkarte: siehe oben.

#### g1.13 Prüfung allein (45 min)
- Tun: `Tools/ash_tables/u6a_check.py` neu (Muster `check_valley_trees.py`, `check_zucht.py`), Teile `faellen`, `felsen`, `tierbeute`. Prüfzeiten kurz (Respawn Timeout 60 s nur im Play). Je Teil einzeln, 40 s Abstand:
  `ASH_ROOT=H:/ASH bash /g/Game/Tools/run_check.sh "Tools/ash_tables/u6a_check.py faellen" ASH-U6A`, danach `felsen`, `tierbeute`.
- CSV: Zeile `ash_tables/u6a_check.py`, alle g1-Zeilen mit Prüfung `u6a_check.py`.
- Prüfung: PASSED. Eiche gibt Hartholz, Fichte Weichholz, Esche Eschenholz. Messer fällt nicht. Steinfels gibt Stein, Kupferfels Kupfererz. Huhn gibt Fleisch und Federn. Gefällter Baum wächst nach.
- Koop: – (kommt in g1.14).
- Testkarte: Prüfpunkte `AshT_2_Holzgruppen_P`, `AshT_2_Felsen_P`, `AshT_2_Tierbeute_P`.

#### g1.14 Koop (30 min)
- Koop K1–K4:
  - Client fällt die Eiche, beide sehen den Fall, das Holz landet beim Client. Server fällt die Fichte, ebenso umgekehrt.
  - Client baut den Kupferfels ab, Erz beim Client, Fels verschwindet bei beiden.
  - Nachwachsen bei beiden zur gleichen Zeit.
  - K3: Spät beitretender Spieler sieht den Stumpf, nicht den stehenden Baum.
  - K4: Speichern mit gefälltem Baum, Laden. Erwartung: Stumpf bleibt oder Baum wächst gleich nach (Verhalten von UMPS ablesen, Vermutung, im Editor prüfen).
- Tun zusätzlich: `u6a_check.py koop_faellen` über `run_check.sh`.
- Testkarte: Hof „Waldstück“, Prüfpunkt `AshT_2_Holzgruppen_P`.

#### g1.15 Commit (10 min)
- Commit `s7games/Ash`: Bäume, Felsen, Beute, `L_AshTests`. G:\Game: `git commit -- Tools/ash_tables/u6a_welt.py Tools/ash_tables/u6a_testkarte.py Tools/ash_tables/u6a_check.py`.
- Koop: –. Testkarte: im Commit.

### g2: Sammelpflanzen (5 h 15 min)

#### g2.1 Bestand ablesen (20 min)
- Tun: Play prüfen. `u6a_welt.py lesen` für `BP_Harvestable` und `BP_Harvestable_Environment`: Harvestable Stages (Mesh, GrowthTime), Items to Drop, Interaction Time, Is Growing. Einmal Play allein: UMPS-Kraut sammeln, Nachwachsen ansehen. Festhalten: Welche Stufe zeigt sich nach dem Sammeln? Wird gesammelt gespeichert?
- CSV: Zeilen `BP_Harvestable`, `BP_Harvestable_Environment`.
- Prüfung: Vermutungen dieser Zeilen ersetzt.
- Koop: –. Testkarte: keine Änderung.

#### g2.2 Pilze und Eisenhut prüfen (20 min)
- Tun: Play prüfen. Höhe von `SM_AshPilz_*_v1` und `SM_AshEisenhut_*_v1` aus den Grenzen lesen. Pilz-Falle: falsche Größe nur über die Eckpunkte richten (Muster `pflanzen_setup.py pilz`), nie über die Bau-Skalierung. Violettes Material am Eisenhut sichtbar.
- CSV: Zeilen `SM_AshPilz_*`, `SM_AshEisenhut_*`.
- Prüfung: Pilze 10–20 cm hoch, Eisenhut violett.
- Koop: –. Testkarte: keine Änderung.

#### g2.3 Sammelpflanzen anlegen (60 min)
- Tun: Play prüfen.
  `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_welt.py pflanzen" --timeout 900`
  37 Kinder von `BP_Harvestable_Environment` unter `/Game/Ash/World/Environment/Plants/`: Stufen (nach dem Sammeln, voll), GrowthTime, Items to Drop, Ausblend-Abstand aus `PLAN`.
- CSV: 37 Zeilen `BP_AshCollectable_*` mit `aktion = neu_schreiben`.
- Prüfung: `u6a_welt.py pruefen`: je Pflanze Modell, Beute-ID, Zeit.
- Koop: –. Testkarte: keine Änderung.

#### g2.4 UMPS-Sammelobjekte gegenlesen (15 min)
- Tun: `u6a_welt.py pruefen` für die 13 `BP_Harvestable_Environment_*`: jede ID steht in `DT_ItemData`. Nichts ändern.
- CSV: 13 Zeilen `BP_Harvestable_Environment_*`.
- Prüfung: 0 fehlende IDs.
- Koop: –. Testkarte: keine Änderung.

#### g2.5 Musterreihe (45 min)
- Tun: Play prüfen. `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_testkarte.py pflanzen" --timeout 300`. Im Hof „Waldstück“ eine Musterreihe: 37 Ash-Pflanzen und die 13 UMPS-Sammelobjekte in Reihen zu 10, Abstand 2 m. Je Pflanze ein kleines blaues Schild mit dem englischen Namen aus `DT_ItemData` (zum Beispiel „Yarrow“, „Monkshood“, „Fly Agaric“, „Wild Corn“). Prüfpunkt `AshT_2_Sammelpflanzen_P`.
- CSV: alle g2-Zeilen `BP_AshCollectable_*` und `BP_Harvestable_Environment_*`.
- Prüfung: `u6a_testkarte.py pruefen`: 50 Pflanzen, 50 Schilder. Karte speichern.
- Koop: –. Testkarte: siehe oben.

#### g2.6 Streuen (40 min)
- Tun: Play prüfen. `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_testkarte.py streuen" --timeout 600`. Ash-Pflanzen außerhalb der Höfe nach Gegend wie `rohstoffe_streuen.py` (Kräuter und Fasern auf Wiesen, Pilze, Moos, Beeren am Waldrand, Schilf und Lehm am Wasser), fester Zufallswert. Höfe, Platz 1–7, Wege und Stall-Gehege bleiben frei.
- CSV: Zeilen `BP_AshCollectable_*`.
- Prüfung: Zweiter Lauf gibt dieselben Orte. Nichts im Umriss eines Hofs.
- Koop: –. Testkarte: Ordner `AshTests/U6a_Streu`, Karte speichern.

#### g2.7 Prüfung allein (60 min)
- Tun: Teil `sammeln` in `u6a_check.py`: jede Pflanze der Musterreihe einmal sammeln, GrowthTime im Play auf 30 s. In Stücken zu 10 Pflanzen, 40 s Abstand:
  `ASH_ROOT=H:/ASH bash /g/Game/Tools/run_check.sh "Tools/ash_tables/u6a_check.py sammeln 1-10" ASH-U6A`, danach `11-20` bis `41-50`.
- CSV: alle g2-Zeilen mit Prüfung `u6a_check.py sammeln`.
- Prüfung: PASSED. Richtiger Gegenstand, Menge im Bereich, wächst nach.
- Koop: – (kommt in g2.9).
- Testkarte: Prüfpunkt `AshT_2_Sammelpflanzen_P`.

#### g2.8 Kontrollbild (15 min)
- Tun: Ein Bild der Musterreihe vom Prüfpunkt aus, Figur daneben als Maß.
- Prüfung: Pilze am Boden, nichts schwebt, Größen stimmig. Abweichungen offen nennen.
- Koop: –. Testkarte: keine Änderung.

#### g2.9 Koop (30 min)
- Koop K1–K4:
  - Client sammelt Schafgarbe, beim Server verschwindet sie im selben Augenblick. Server sammelt Steinpilz, ebenso umgekehrt.
  - Beide sehen das Nachwachsen.
  - K3: Spät beitretender Spieler sieht die gesammelte Pflanze als gesammelt.
  - K4: Speichern mit gesammelter Pflanze, Laden, Stand gleich.
- Tun zusätzlich: `u6a_check.py koop_sammeln` über `run_check.sh`.
- Testkarte: Prüfpunkt `AshT_2_Sammelpflanzen_P`.

#### g2.10 Commit (10 min)
- Commit `s7games/Ash`: Pflanzen, `L_AshTests`. G:\Game: geänderte Skripte.
- Koop: –. Testkarte: im Commit.

### g8: Ställe nach UMPS-Züchten, Holzstall und Futtertrog (9 h 20 min, gekürzt am 05.11.)

**Was das UMPS-Züchten kann** (05.11. ohne Editor aus den Namen in `BP_Breeder`, `BP_Animal_Chicken`, `BP_Ghost_ChickenCoop` und den Tabellen gelesen, in g8.1 bestätigen):
- Gegenstand `ChickenCoop` in `DT_ItemData` (Bau-Klasse `BP_Breeder`, Vorschau `BP_Ghost_ChickenCoop`, Symbol `T_ChickenCoop`), Rezept in `DT_Crafting_Workbench` und `DT_Crafting_Building`. Herstellen und Setzen gibt es also.
- `BP_Breeder`: nur auf dem Server (`Switch Has Authority`). Ein Zeitgeber („Check Time“) ruft „Spawn New Animal“: Ist „Spawned Animals“ kleiner als „Maximum Spawned Animals“, legt er „Animal to Spawn“ seitlich vom Stall an und merkt es in der Liste „Animals“. „Check Animal Validity“ trägt tote Tiere aus. Dazu eine Halten-Aktion (`BPI_AshInteraction`, `ApplyDamage` mit `DT_InternalDamage`, Blut `NS_BloodSplash`). Vermutung: E halten schlachtet ein Tier.
- `BP_Animal_Chicken`: nur Schaden, Tod, Beute („Items to Drop“, `RawChickenMeat`), Ton. Kein Hunger, kein Alter, kein Geschlecht, kein Zähmen.
- **Fehlt in UMPS:** Futter und Trog, Paar aus Männchen und Weibchen, Jungtier und Wachsen, Höchstzahl nach Fläche, Speichern der Tiere (der Stall selbst wird gespeichert, seine Tiere nicht), Spielernähe (die Tiere bleiben immer da).
- **Gekürzt dadurch:** Anlegen der Tiere, Liste und Austragen toter Tiere kommen aus `BP_Breeder` statt neu (g8.8 −40 min). Die Stall-Vorschau ist eine Kopie von `BP_Ghost_ChickenCoop` (g8.6 −10 min). g8.1 liest nur noch Speichern und Schlachten nach (−15 min). Dazu ein Tier-ABP je Skelett statt je Tier, 8 statt 15 (g8.5 −25 min). Neu gebaut wird nur, was oben fehlt.

#### g8.1 Bestand ablesen (15 min)
- Tun: Play prüfen. `u6a_welt.py lesen` für `BP_Breeder` und `BP_BigChest`. Nur noch festhalten: Werden Stall oder Tiere gespeichert? Was macht die Halten-Aktion am Stall? Welche Klassen haben die U3b-Zäune `Ash_Build_Zaun`, `_ZaunTor`, `_ZaunPfosten`? Den Rest oben nur gegenlesen.
- CSV: Zeilen `BP_Breeder`, `BP_AIBase`, `BP_AISpawner`, `S_BuildSave`, `BP_AshStall`.
- Prüfung: Neue Frage 1 mit Befund bestätigt oder ersetzt.
- Koop: –. Testkarte: keine Änderung.

#### g8.2 Soll-Tabelle ohne Editor (40 min)
- Tun: `u3_umrechnen.py` bekommt Teil `u6a`: Gegenstände `Ash_Build_Stall_Holz` und `Ash_Build_Trog` (Vorlage-Zeilen der CSV, Halte-Klasse `BP_Holdable_Building`, Symbole), Rezepte `Ash_Recipe_Stall_Holz` (Ash_Wood 30, Ash_Fiber 10) und `Ash_Recipe_Trog` (Ash_Wood 8) in `DT_Crafting_Workbench`. Nach neuer Frage 2 die vier Rezepte der alten ESRPG-Ställe aus der Werkbank-Liste. Aus demselben Grund (ein Stall für alle Arten) die zwei Rezepte des UMPS-Hühnerstalls `ChickenCoop` aus `DT_Crafting_Workbench` und `DT_Crafting_Building`. Die Gegenstandszeile `ChickenCoop` bleibt. Vorschlag, wie Frage 2.
  `python -I /g/Game/Tools/ash_tables/u3_umrechnen.py u6a`
- CSV: Zeilen `Ash_Build_Stall_Holz`, `Ash_Build_Trog`, `Ash_Recipe_*`, `Ash_Farm_*`, `ash_tables/u3_umrechnen.py`.
- Prüfung: Soll-Stand in `H:/ASH/Saved/u6a/neu`. Nur diese Zeilen anders als in `H:/ASH/Saved/u3/eingespielt/`.
- Koop: –. Testkarte: keine Änderung.

#### g8.3 Einspielen (20 min)
- Tun: Play prüfen. `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_einspielen.py u6a" --timeout 300`. Vergleich vor dem Speichern, kein `reload_packages`.
- CSV: wie g8.2.
- Prüfung: Nur 2 Gegenstands- und 2 Rezeptzeilen neu (plus die Werkbank-Zeilen nach Frage 2). Alle anderen gleich.
- Koop: –. Testkarte: keine Änderung.

#### g8.4 Nutztiere anlegen (60 min)
- Tun: `Tools/ash_tables/u6a_stall.py` neu (Muster `setup_zucht.py`, `create_tiere.py`). Play prüfen.
  `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_stall.py tiere" --timeout 600`
  15 Kinder von `BP_AIBase` unter `/Game/Ash/Characters/Animals/`: Modell, Größe, Health, Gehen und Rennen, Verhalten (Fluchttiere nach `BT_Animal_Chicken`, Männchen wehren sich), Items to Drop aus `Ash_Tier_*`.
- CSV: 15 Zeilen `BP_AshAnimal_*`, `M_AshStier`, `Ash_Tier_Rind`, `_Schaf`, `_Ziege`, `_KleinFleisch`.
- Prüfung: `u6a_stall.py pruefen`: 15 Tiere, je Tier Modell und Beute.
- Koop: –. Testkarte: keine Änderung.

#### g8.5 Animationen je Skelett (35 min)
- Tun: `Tools/ash_tables/u6a_zucht.mjs` neu, Abschnitt `abp` (aus `add_wolf.mjs abp`, ohne `BP_AshEnemy_Wolf`). Ein ABP je Skelett, nicht je Tier: FarmAnimalsPack Huhn (Huhn, Hahn, Küken), Schwein (Schwein, Ferkel), Kuh (Kuh, Kalb), Schaf (Schaf, Widder, Lamm), Ziege (Ziege, Zicklein), dazu Animal_pack_ultra Eber, Stier, Ziegenbock. Acht Läufe:
  `MSYS_NO_PATHCONV=1 node /g/Game/Tools/ash_tables/u6a_zucht.mjs abp Huhn` … `abp Ziegenbock`. Nach jedem Lauf `read_graph_dsl` zurücklesen, dann speichern.
- CSV: 15 Zeilen `BP_AshAnimal_*` (Spalte komponente: das ABP ihres Skeletts).
- Prüfung: Kompiliert. Im Play allein (ein Tier am Prüfpunkt erscheinen lassen): Stehen, Gehen, Rennen, Tod.
- Koop: –. Testkarte: keine Änderung.

#### g8.6 Holzstall (50 min)
- Tun: Play prüfen. `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_stall.py stall" --timeout 600`. `BP_AshStall` und `BP_AshStallGhost` (Kopie von `BP_Ghost_ChickenCoop`, nur Modell und Maße neu) unter `/Game/Ash/Buildings/Farming/Stall/` nach neuer Frage 1 (Eltern `BP_BigChest` oder `BP_Breeder`). Modell `SM_AshStall_HolzFertig`, 10 Türen aus `stall_beweglich.json` („holz“), Behälter 8 Plätze, `BuildCollision` und `SupportChecker` wie `setup_zucht.py`. Bauteil `AshStallDoor` angelegt (Logik in g8.8).
- CSV: Zeilen `BP_AshStall`, `BP_AshStallGhost`, `AC_AshStallDoor`, `stall_beweglich.json`, `SM_AshStall_HolzFertig`, `M_AshStallHolz_*`.
- Prüfung: `u6a_stall.py pruefen`. **Nahbild von vorn** des gesetzten Stalls neben einem G:\Game-Bild.
- Koop: –. Testkarte: keine Änderung.

#### g8.7 Futtertrog (30 min)
- Tun: Play prüfen. `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_stall.py trog" --timeout 300`. `BP_AshTrog` (Kind von `BP_Chest`) und `BP_AshTrogGhost` unter `/Game/Ash/Buildings/Farming/Trough/`, Modell `SM_OldWoodenTrough`, 8 Plätze, Tag `AshTrog`.
- CSV: Zeilen `BP_AshTrog`, `BP_AshTrogGhost`.
- Prüfung: Trog setzbar, E öffnet den Behälter.
- Koop: –. Testkarte: keine Änderung.

#### g8.8 Zucht-Logik (80 min)
- Übernommen aus `BP_Breeder`: Zeitgeber, Anlegen per „Spawn New Animal“ (aufgeschobenes Anlegen seitlich vom Stall), Liste „Animals“ und „Check Animal Validity“. Diese Knoten mit `read_graph_dsl` aus `BP_Breeder` lesen und in `logik` einsetzen statt neu ausdenken. Neu sind nur die Ash-Regeln unten.
- Tun: Play prüfen. Erst `u6a_stall.py zucht` (legt `AC_AshBreeding` an, fünf Bauteile `AshBreeding_<Art>` mit den Werten aus der CSV), dann DSL in zwei Läufen:
  `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_stall.py zucht" --timeout 300`
  `MSYS_NO_PATHCONV=1 node /g/Game/Tools/ash_tables/u6a_zucht.mjs logik`, zurücklesen, speichern.
  `MSYS_NO_PATHCONV=1 node /g/Game/Tools/ash_tables/u6a_zucht.mjs tueren`, zurücklesen, speichern.
  Regeln: Jungtier nur mit Futter im eigenen Trog (bis 40 m ab Stallmitte) und Männchen plus Weibchen. Höchstzahl aus Gehegefläche durch Fläche je Tier, höchstens 20. Ein Tag Futter verbraucht. Jungtier nach 2 Spieltagen erwachsen. Tiere erscheinen ab 60 m Spielerabstand und verschwinden ab 80 m. Zahlen je Art im Stall gespeichert (`S_BuildSave.CustomString`, Vermutung, im Editor prüfen).
- CSV: Zeilen `AC_AshBreeding`, `AC_AshStallDoor`, `ash_tables/u6a_zucht.mjs`, `ash_tables/u6a_stall.py`.
- Prüfung: Kompiliert. Graphen zurückgelesen. Keine ESRPG-Klasse im Paket (`grep -a EasySurvivalRPG` leer).
- Koop: –. Testkarte: keine Änderung.

#### g8.9 Stall-Anzeige (30 min)
- Tun: `MSYS_NO_PATHCONV=1 node /g/Game/Tools/ash_tables/u6a_zucht.mjs info`. `InfoText` und `SchriftText` repliziert mit OnRep (Lehre `setup_stall_schrift.py`), Schrift über dem Stall, Zeile im Kisten-Fenster aus U4. Zurücklesen, speichern.
- CSV: Zeile `WBP_AshStallInfo / WBP_AshStallContainer`.
- Prüfung: Schrift zeigt Tiere je Art und Futter.
- Koop: Kurz K1: Client sieht dieselbe Schrift wie der Server.
- Testkarte: keine Änderung.

#### g8.10 Hof „Bauernhof“ (60 min)
- Tun: Play prüfen. `"$PY" /g/Game/Tools/ue_remote.py "G:/Game/Tools/ash_tables/u6a_testkarte.py bauernhof" --timeout 600` (Muster `testkarte_v2/zucht.py`):
  - Holzstall mit Gehege 39 × 60 m (Ecke 35,8 m ab Stallmitte), Zaunring aus `Ash_Build_Zaun`, ein `Ash_Build_ZaunTor`.
  - Je Art ein Paar als Zahl im Stall (Weibchen 1, Männchen 1), keine Tiere als feste Actors.
  - Trog innen, Gegenprobe-Trog außen vor dem Tor.
  - Kiste „Farm“, davor als Welt-Gegenstände: `Ash_Corn`, `Ash_Beet`, `Ash_Straw` (je 20), `Ash_Build_Stall_Holz`, 2 × `Ash_Build_Trog`, 20 × `Ash_Build_Zaun`, `Ash_Build_ZaunTor`, 4 × `Ash_Build_ZaunPfosten`.
  - Blaue Schilder „Wooden Stable“, „Feeding Trough“, „Trough outside“, „Farm“. Prüfpunkt `AshT_5_Stall_P`.
  - Das Skript meldet fremde Actors im Gehege-Umriss und nimmt nur UMPS-Sammelgut und UMPS-Bäume darin aus der Karte (keine Assets).
- CSV: Zeile `ash_tables/u6a_testkarte.py`, `BP_AshStall`, `BP_AshTrog`.
- Prüfung: `u6a_testkarte.py pruefen`: Gehege dicht, Fläche gemessen, nur der innere Trog im Umriss. Karte speichern.
- Koop: –. Testkarte: siehe oben.

#### g8.11 Prüfung allein (60 min)
- Tun: Teile in `u6a_check.py`, je Teil einzeln, 40 s Abstand:
  `ASH_ROOT=H:/ASH bash /g/Game/Tools/run_check.sh "Tools/ash_tables/u6a_check.py zucht_stall" ASH-U6A` (Stall und Trog an der Werkbank herstellen und setzen, Bauvorschau, Türen, E öffnet Behälter, Abriss gibt Inhalt zurück), danach `zucht_lage`, `zucht_futter Huhn 5`, `zucht_tag`, `zucht_voll Huhn`.
- CSV: alle g8-Zeilen mit Prüfung `u6a_check.py zucht_*`, `BP_AISpawner`.
- Prüfung: PASSED. Paar und Futter: nach einem Spieltag ein Jungtier. Ohne Futter nichts. Futter nur im Trog außen: nichts. Volles Gehege: kein weiteres Tier. Spieler 100 m weg: Tiere weg, zurück: Tiere da. `BP_AISpawner` gemeldet, wenn er Tiere ohne Spielernähe erzeugt.
- Koop: – (kommt in g8.13).
- Testkarte: Prüfpunkt `AshT_5_Stall_P`.

#### g8.12 Speichern und Laden (30 min)
- Tun: `ASH_ROOT=H:/ASH bash /g/Game/Tools/run_check.sh "Tools/ash_tables/u6a_check.py zucht_save" ASH-U6A`: Stall mit Tieren und Futter speichern, Karte neu öffnen, laden.
- CSV: Zeilen `S_BuildSave`, `AC_AshBreeding`, `BP_AshStall`, `BP_AshTrog`.
- Prüfung: Gleiche Zahl je Art, Jungtiere bleiben Jungtiere, Futter im Trog gleich.
- Koop: K4 allein vorgeprüft, mit zwei Fenstern in g8.13.
- Testkarte: Prüfpunkt `AshT_5_Stall_P`.

#### g8.13 Koop (40 min)
- Koop K1–K4:
  - Client füllt den Trog, das Jungtier erscheint bei beiden.
  - Server öffnet eine Tür, der Client sieht sie offen.
  - Client baut einen zweiten Trog außerhalb: zählt nicht.
  - Client tötet ein Huhn: Beute beim Client, Zahl im Stall sinkt bei beiden.
  - K3: Client verlässt das Spiel, Tiere bleiben. Neu beitretender Spieler sieht Tiere und Schrift.
  - K4: Speichern mit Tieren, Laden mit zwei Fenstern.
- Tun zusätzlich: `u6a_check.py koop_zucht` über `run_check.sh`.
- Testkarte: Prüfpunkt `AshT_5_Stall_P`.

#### g8.14 Commit (10 min)
- Commit `s7games/Ash`: Tiere, Stall, Trog, Daten, `L_AshTests`. G:\Game: `git commit -- Tools/ash_tables/u6a_stall.py Tools/ash_tables/u6a_zucht.mjs Tools/ash_tables/u3_umrechnen.py`.
- Koop: –. Testkarte: im Commit.

## Abschluss (2 h 10 min)

#### A.1 Handtest-Liste und Seite (40 min)
- Tun: `docs/tests/2026-11-xx-u6a-welt-handtest.md` und Seite mit `testkarte_v2/handtest_seite.py` (Quelle angepasst) als Artifact mit Urteils-Knöpfen. Text Deutsch, Spielnamen englisch, genau: welcher Gegenstand aus welcher Kiste wohin. Punkte: je Holzgruppe ein Baum, Messer-Gegenprobe, drei Felsen, Huhn und Wildschwein, fünf Pflanzen aus der Musterreihe, Stall herstellen und setzen, Trog füllen, ein Spieltag, Trog außen, volles Gehege, Speichern und Laden, Koop in beide Richtungen.

#### A.2 Handtest mit zwei Spielern (60 min, S7even)
- Koop: ganzer Handtest mit zwei Fenstern, K1–K4.

#### A.3 Bericht und Stand (30 min)
- Bericht nach `docs/analysis/`, Zeile in `docs/STAND.md`, Kapitel-Stand in `docs/ROADMAP.md`, Push `s7games/Ash` (vorher LFS prüfen).
- Löschfragen gesammelt, nur mit Ja und `git ls-files` vorher: alte ESRPG-Ställe `Ash_Farm_*` (nach Frage 2), Palme `BP_Environmental_Tree_Desert_01` auf `L_AshTests`, in G:\Game nichts.

## Zeit
g1 8 h 10 min (15 Schritte), g2 5 h 15 min (10 Schritte), g8 9 h 20 min (14 Schritte, am 05.11. um 1 h 30 min gekürzt), Abschluss 2 h 10 min (3 Schritte) = **24 h 55 min in 42 Schritten**. Der Plan nannte rund 26 h.

## Neue Fragen für die Morgen-Seite
1. **Elternklasse des Stalls:** `BP_Breeder` hat laut Namensliste weder Bauteil-Speichern (`BPC_BuildingComponent`) noch `BPI_ServerSaveSystem`. Stall und Tiere gingen beim Laden verloren. Vorschlag: `BP_AshStall` als Kind von `BP_BigChest` (Behälter, Speichern, Abriss sind da), Zucht im Bauteil `AC_AshBreeding`, Tierzahlen in `S_BuildSave.CustomString`. `BP_Breeder` bleibt nur Vorlage für das Anlegen der Tiere. g8.1 prüft das vorher im Editor.
2. **Alte ESRPG-Ställe:** `Ash_Farm_ChickenCoop`, `_PigCoop`, `_ChickenFeeder` und `_PigFeeder` sind mit Werkbank-Rezepten in H:\ASH umgezogen. Das widerspricht „ein Stall für alle Arten“. Vorschlag: In g8.2 die vier Rezepte aus der Werkbank nehmen, die Zeilen auf die Löschliste am Schluss.
3. **Holzmenge und Apfel:** UMPS wirft die Beute einmal beim Fall, Ash gab Holz je Stamm-Stück. Die 14 UMPS-Bäume werfen dazu `Ash_Apple`. Vorschlag: Menge = Stück-Beute × Stückzahl nach Größe (jung 2, mittel 3, groß 4) plus Krone (Stöcke, bei Nadelholz 30 % Harz). Apfel aus den Bäumen nehmen.
4. **Eisenerz:** `Ash_Ore_Iron` hat in H:\ASH keine Quelle, der alte `BP_AshMine_Iron` hatte nur ESRPG-Beute. Vorschlag: Eisenfels `BP_AshRock_Iron` in g1 mit `Ash_Ore_Iron` 3–6, `Ash_Stone` 4–8, `Ash_Flint` 50 % 1–3. Die Zeit steckt schon in g1.10.
5. **Platznummern der Testkarte:** U3a belegt Platz 2–6, der U4-Plan nennt 2–6 ein zweites Mal, U5 nimmt 7. Vorschlag: U6a baut Platz 2 zum Hof „Waldstück“ und Platz 5 zum Hof „Bauernhof“ aus (Prüfpunkte `AshT_2_*`, `AshT_5_*`, Ordner `AshTests/U6a_*`). U4 bekommt Nummern ab 8.
