# Plan: Charakter-Erstellung vor Spielbeginn, Teil 1 (25.10.2026)

> Für Bauer-Sitzungen: superpowers:subagent-driven-development (empfohlen) oder superpowers:executing-plans, Aufgabe für Aufgabe. Kästchen `- [ ]` zum Abhaken.

**Entwurf:** [2026-10-25-charakter-erstellung-design.md](../../archiv/vor-umps/superpowers/specs/2026-10-25-charakter-erstellung-design.md), von S7even am 25.10. freigegeben („ok lets go“). Vorbereitung und Probe: [analysis/2026-10-25-charakter-erstellung-vorbereitung.md](../../archiv/vor-umps/analysis/2026-10-25-charakter-erstellung-vorbereitung.md).

## Ziel

Jeder Spieler stellt vor „Ins Tal“ seine Figur zusammen (Kopf, Hautton, Haar und Farbe, Bart und Farbe, Brauen, Augenfarbe, Name), sieht sie dabei als echte, drehbare Figur, die Wahl liegt in einer Figur-Datei je Spieler, kommt beim Welt-Eröffnen und beim Beitreten an den Host, ist bei allen gleich zu sehen und überlebt Tod und Neuladen. Teil 2 (Narben, Tätowierungen, Sommersprossen, Schmutz, Alter) folgt in einem eigenen Plan.

**Bauart:** Bauteil `AC_AshFigur` mit Listen aus CSV (wie `AC_AshKleidung`, keine eigenen Strukturen: Struktur-Glieder gehen nur über die Oberfläche, Lehre Kleidung Aufgabe 3), Wahl als `Wahl` (Name-Liste in fester Feldfolge) + `FigurName` (String), repliziert mit RepNotify; Figur-Datei `SG_AshFigur` (SaveGame-Blueprint); Übergabe an den Server über ein Server-Ereignis an `BP_AshPlayerCharacter`; Ablage im `BP_AshPlayerState` für das Wiedererscheinen; Vorschau-Aktor `BP_AshFigurVorschau` in `L_AshMainMenu` mit Bildaufnahme ins Render-Ziel; Fenster = erweiterte `WBP_AshCharacterPick` (Kacheln bleiben die Geschlechtswahl).

**Werkzeuge:** Python im Editor über `Tools/ue_remote.py`; Blueprint-Logik als DSL über `node Tools/add_figur.mjs` und `node Tools/add_figur_menu.mjs` (Muster `add_kleidung.mjs`, Baukasten aus `add_menus.mjs`); Variablen-Replikation `set_variable_replication` (Muster `add_tod_grab.mjs`); Server-Ereignis `node Tools/ash_rpc.mjs`; Tabellen `Tools/ash_tables/apply_figur.py` (Muster `apply_kleidung.py`); Play-Prüfung `Tools/check_figur.py` (Muster `check_kleidung.py`: `STEPS`, Urteil `ASH-FIGURCHECK PASSED/FAILED`), Start über `bash Tools/run_check.sh Tools/check_figur.py ASH-FIGURCHECK`.

## Feste Regeln (gelten für jede Aufgabe)

- Editor in Englisch; vor jedem Skript prüfen, ob Play läuft; wenn ja, warten. Kein `reload_packages` auf Ungespeichertes. Nach DSL-Änderungen speichern und das Protokoll nach Fehlern lesen. Sammelfunktionen nie mit einem alten Skript neu schreiben; `BeginPlay`, `UserConstructionScript`, `AshAfterRespawn` und Knopf-Funktionen nur **anhängen** (DSL lesen, Aufruf ergänzen, zurückschreiben), nie ersetzen.
- **Creator-Vorlagen nie per `load_asset` im Arbeits-Editor laden** (Absturz 25.10. 19:54: baut Kleidung und Texturen, Speicher reicht nicht). Köpfe baut S7even in der Creator-Oberfläche (Aufgabe 2).
- Vor Änderungen `git fetch` und reflog; nur eigene Dateien committen; kein `git stash`. Binärdateien, die fremde ungespeicherte Änderungen tragen (`BP_AshPlayerCharacter`, `BP_AshPlayerState`, `WBP_AshCharacterPick`, `L_AshMainMenu`), vor dem Commit mit `git diff --stat` ansehen und im Commit-Text nennen.
- Neue Ordner unter `Ash/Content` nur nach Ja von S7even (Voraussetzungen). Namen englisch: `AC_AshFigur`, `SG_AshFigur`, `BP_AshFigurVorschau`, `RT_AshFigurPreview`, `MI_AshFigurPreview`, `M_AshFaceBaked`, Köpfe `MH_Ash_M_K1…K4`, Grooms wie im Bestand.
- Bilder sparsam: je Prüfteil ein Bild, Bildserie nur in Aufgabe 5 (Vorschau).
- Play-Regel: höchstens drei Zwei-Spieler-Läufe je Editor-Sitzung, Lumen-Konsolenwerte bei Prüfungen aus (Lehre 08.10.).

## Prüf-Schwerpunkte (Dinge, die der Entwurf nicht ausspricht, aber Spieler treffen)

1. Figur-Datei nennt einen Zeilennamen, den es nicht mehr gibt (Teil entfernt) → Standard (erster Eintrag der Art), kein Fehler im Protokoll (Prüfteil `unbekannt`, Aufgabe 3).
2. Gast tritt ohne Figur-Datei bei (nie das Fenster gesehen, z. B. alter Spielstand) → Standardfigur, Host sieht sie (Prüfteil `koop_ohne_datei`, Aufgabe 4).
3. Name leer, zu lang oder mit Steuerzeichen → Server kürzt auf 16 Zeichen, entfernt Zeilenumbrüche, leer = Steam-Name (Prüfteil `name`, Aufgabe 4).
4. Ich-Sicht nach `Anwenden`: neuer Kopf und neue Grooms bleiben in der Ich-Sicht ausgeblendet (Prüfteil `ich_sicht`, Aufgabe 3).
5. Spät beitretender Gast sieht die Figuren der schon anwesenden Spieler (RepNotify beim ersten Empfang) (Prüfteil `koop_spaet`, Aufgabe 4).

## Voraussetzungen

- Editor von S7even neu gestartet (Absturz 25.10. 19:54), Verbindung unreal-mcp (Port 8000) steht, kein Play.
- S7even hat die Ordner freigegeben: `/Game/Ash/Characters/Player/Figur/` (Bauteil, Spielstand-Klasse, Vorschau-Aktor, Render-Ziel, Material), `/Game/Ash/Characters/MetaHumans/Koepfe/` (gebackene Köpfe), `/Game/Ash/Characters/MetaHumans/Grooms/` (Grooms und Bindungen).
- Git-Tag `vor-figur` lokal auf den Stand vor Aufgabe 1 (`git tag vor-figur`; Push nur mit Ja).
- Kleidung-Handtest ist offen (Regel 0010): S7even hat den Bau heute ausdrücklich freigegeben („heute abend machen wir den charakter creator“).

## Aufgaben

### Aufgabe 0: Vorbereitung ohne Editor (CSV, Skript-Gerüste)

Dateien: `Tools/ash_tables/ash_figur_teile.csv` (neu), `Tools/ash_tables/ash_figur_farben.csv` (neu), `Tools/ash_tables/ash_figur_bindungen.csv` (neu, zunächst nur Kopf), `Tools/ash_tables/apply_figur.py` (neu), `Tools/check_figur.py` (neu, Gerüst).

Schnittstelle (für alle späteren Aufgaben):
- Feldfolge der Wahl, Index = Feld: `FELDER = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Sommersprossen", "Alter", "Schmutz"]` (13 Einträge; Narbe bis Schmutz bleiben in Teil 1 leer = Standard). Steht als Konstante in `apply_figur.py`, `check_figur.py`, `add_figur.mjs`, `add_figur_menu.mjs`.
- `ash_figur_teile.csv`: Kopf `art,row,name_de,name_en,geschlecht,asset,reihenfolge`. `art` ∈ Kopf, Haar, Bart, Brauen. `row` = Zeilenname (z. B. `Kopf_K1`, `Haar_BrushCut`, `Bart_Keiner`). `asset` = Pfad des Gesichts-Meshes (Kopf) oder Groom-Assets (Haar/Bart/Brauen), leer bei `Haar_Keins`/`Bart_Keiner`. `geschlecht` ∈ M, F, MF.
- `ash_figur_farben.csv`: Kopf `art,row,name_de,name_en,hex,p1,p2`. `art` ∈ Hautton (p1 = Rot-, p2 = Helligkeitsfaktor 0–1 für `AshSkinTint`), Haarfarbe (p1 = Melanin, p2 = Rötung), Augenfarbe (p1 = Iris Primary Color Hue, p2 = Iris Primary Color Value). `hex` = Kachelfarbe.
- `ash_figur_bindungen.csv`: Kopf `kopf,groom,binding` (Zeilennamen + Asset-Pfad der Bindung), gefüllt in Aufgabe 2.
- `apply_figur.py` füllt im Vorgabe-Objekt von `AC_AshFigur` die gleichlangen Listen `TeileArt`, `TeileZeile`, `TeileName` (String, Deutsch; Englisch über die vorhandene Sprach-Tabelle, Anleitung §48), `TeileGeschlecht`, `TeileAsset` (Object), `FarbenArt`, `FarbenZeile`, `FarbenName`, `FarbenFarbe` (LinearColor), `FarbenP1`, `FarbenP2`, `BindKopf`, `BindGroom`, `BindAsset` (Object). Aufruf `ue_remote.py "G:/Game/Tools/ash_tables/apply_figur.py [--dry] [--check]"`, Urteil `ASH-FIGUR PASSED/FAILED`.

Schritte:
- [ ] 1. `ash_figur_teile.csv` mit den Zeilen aus dem Bestand: `Kopf_K1` (`/Game/MetaHumans/MH_Ash_M/Face/SKM_MH_Ash_M_FaceMesh`, Platzhalter bis Aufgabe 2), `Haar_Keins`, `Haar_BrushCut` (`/Game/MetaHumans/MH_Ash_M/Grooms/GroomAsset_0`), `Bart_Keiner`, `Bart_Curly` (`…/Grooms/Beard_S_Curly`), `Brauen_FlatThick` (`…/Grooms/Eyebrows_M_FlatThick`); weitere Grooms kommen in Aufgabe 2.
- [ ] 2. `ash_figur_farben.csv`: sechs Hauttöne (`Haut_Hell` … `Haut_Dunkel`, p1/p2 als Faktoren für den Farbton-Multiplikator: Hell 1,00/1,00, Blass 0,97/1,04, Mittel 0,92/0,88, Gebräunt 0,85/0,74, Braun 0,72/0,55, Dunkel 0,55/0,35), acht Haarfarben (Melanin/Rötung: Schwarz 1,0/0,0, Dunkelbraun 0,85/0,1, Braun 0,65/0,2, Kastanie 0,6/0,55, Rot 0,45/0,95, Dunkelblond 0,4/0,2, Blond 0,2/0,15, Grau 0,05/0,0), sechs Augenfarben (Hue/Value: Braun 0,08/0,25, Haselnuss 0,10/0,45, Grün 0,33/0,45, Blau 0,60/0,55, Grau 0,58/0,35, Dunkel 0,05/0,12). Werte sind Startwerte, werden in Aufgabe 3 Schritt 7 am Bild nachgestellt.
- [ ] 3. `apply_figur.py` nach dem Muster `apply_kleidung.py` (CSV lesen, Assets laden, Listen am Vorgabe-Objekt setzen, `--dry`, `--check`). Pfad des Bauteils `/Game/Ash/Characters/Player/Figur/AC_AshFigur`.
- [ ] 4. `check_figur.py` Gerüst: `TAG = "ASH-FIGURCHECK"`, Teile-Schalter `PART`, `STEPS`, `err`, `world()`, `pawn()`, Play starten/beenden wie `check_kleidung.py`; Teile `teile`, `unbekannt`, `ich_sicht`, `datei`, `respawn`, `name`, `koop`, `koop_ohne_datei`, `koop_spaet` als leere Funktionen, die bis zur Umsetzung `FAILED (nicht gebaut)` melden.
- [ ] 5. Prüfung: `python -c "import csv;[list(csv.DictReader(open(f,encoding='utf-8'))) for f in ['Tools/ash_tables/ash_figur_teile.csv','Tools/ash_tables/ash_figur_farben.csv']]"` läuft ohne Fehler; `apply_figur.py --dry` ohne Editor nicht möglich, deshalb `python -m py_compile Tools/ash_tables/apply_figur.py Tools/check_figur.py`.
- [ ] 6. Commit: `Charakter-Erstellung: CSV und Skript-Gerüste (Aufgabe 0)`.

### Aufgabe 1: Bauteil, Spielstand-Klasse, Variablen (Editor, kein Play)

Dateien: `Tools/archiv-altes-ash/setup_figur.py` (neu), `Tools/add_figur.mjs` (neu, Teil `vars`), `Tools/archiv-altes-ash/setup_combat_components.py` (Zeile `NAMES`/`ORDNER` um `AC_AshFigur` ergänzen).

Schnittstelle:
- `AC_AshFigur` (ActorComponent, Bauteil-Name `AshFigur` an `BP_AshPlayerCharacter`): Variablen `Wahl` (Name-Liste, RepNotify → `OnRep_Wahl`), `FigurName` (String, Replicated), Listen aus Aufgabe 0, Laufzeit-Verweise `Face`, `Body`, `Hair`, `Beard`, `Brows` (SkeletalMeshComponent/GroomComponent, nicht repliziert), `Vorschau` (bool: ohne Server, für den Vorschau-Aktor).
- `SG_AshFigur` (SaveGame): `Wahl` (Name-Liste), `FigurName` (String), `Version` (int, Vorgabe 1). Slot-Name `AshFigur`, Nutzer-Index 0.
- `BP_AshPlayerState`: `AshFigurWahl` (Name-Liste, Replicated), `AshFigurName` (String, Replicated), `AshFigurGesetzt` (bool, Replicated).

Schritte:
- [ ] 1. `setup_combat_components.py`: `NAMES["AC_AshFigur"] = "AshFigur"`, `ORDNER["AC_AshFigur"] = "/Game/Ash/Characters/Player/Figur"`. Lauf: `ue_remote.py "G:/Game/Tools/archiv-altes-ash/setup_combat_components.py AC_AshFigur" --timeout 120` → Bauteil liegt an der Spielfigur (Ausgabe `ASH-COMBATCOMP … AshFigur`).
- [ ] 2. `setup_figur.py sg`: legt `SG_AshFigur` an (`BlueprintFactory`, `parent_class = unreal.SaveGame`, Muster `setup_menus.py` Zeile 59) und speichert.
- [ ] 3. `add_figur.mjs vars`: Variablen über `ensureVar` (Muster `add_kleidung.mjs`) mit `container_type: "Array"` für Listen; Replikation `set_variable_replication` (`Wahl`: `RepNotify`, `FigurName`: `Replicated`; `BP_AshPlayerState`: alle drei `Replicated`); `SG_AshFigur`: `Wahl`, `FigurName`, `Version`. Danach `compile_blueprint` je Blueprint, Fehlerliste leer.
- [ ] 4. Speichern: `ue_remote.py` mit `unreal.EditorAssetLibrary.save_loaded_asset` für `AC_AshFigur`, `SG_AshFigur`, `BP_AshPlayerCharacter`, `BP_AshPlayerState`.
- [ ] 5. Prüfung ohne Play: `apply_figur.py --check` → `ASH-FIGUR FAILED` nur wegen leerer Listen; dann `apply_figur.py` → Listen gefüllt → `--check` → `PASSED`. `node Tools/archiv-altes-ash/dump_bp_dsl.mjs` auf `AC_AshFigur` zeigt die Variablen mit Replikation.
- [ ] 6. Commit: `Charakter-Erstellung: AC_AshFigur, SG_AshFigur, Spielerzustand-Felder (Aufgabe 1)` (Binärdateien nennen).

### Aufgabe 2: Köpfe, Grooms, Bindungen (Editor; Köpfe durch S7even im Creator)

Dateien: `Tools/figur_grooms.py` (neu), `Tools/archiv-altes-ash/figur_bindungen.py` (neu), `Tools/ash_tables/ash_figur_teile.csv`, `Tools/ash_tables/ash_figur_bindungen.csv`, Anleitung `docs/anleitungen/editor-einstellungen.md` (neuer § „Köpfe im MetaHuman Creator backen“, nächste freie Nummer nach §53).

Schnittstelle: Köpfe `MH_Ash_M_K1…K4` liegen als MetaHuman-Character-Assets in `/Game/Ash/Characters/MetaHumans/Koepfe/` und gebacken mit Gesichts-Mesh `SKM_MH_Ash_M_K<n>_FaceMesh` (Standard-Ausgabe des Creators `Content/MetaHumans/<Name>/Face/`, danach per `EditorAssetLibrary.rename_asset` in den Köpfe-Ordner; die Umleitungen räumt `fix_redirectors` auf). Jeder Kopf: gleicher Körper wie `MH_Ash_M`, **ohne Haar, Brauen, Bart, Schnurrbart, Wimpern bleiben** (Wimpern sind kein wählbares Teil).

Schritte:
- [x] 1. Anleitung §54 geschrieben. **Ergänzung 25.10. spät:** Köpfe backt `Tools/archiv-altes-ash/figur_koepfe.py K<n>` (Optimized/High, Haar ab); nur das Vorlagen-Gesicht wählt S7even im Creator (Remove Rig → Presets → Create Full Rig → speichern), weil Presets bei gerigtem Asset gesperrt sind und `get_face_model_coefficients` für Vorlage und Figur dieselben Werte liefert. Ursprünglicher Text: im Content Browser `MH_Ash_M` duplizieren → `Koepfe/MH_Ash_M_K2`; öffnen (MetaHuman Creator); Reiter „Head“ → Vorlage wählen (Galerie, nur Kopf übernehmen, Körper unverändert lassen); Reiter „Hair“: Hair = None, Eyebrows = None, Beard = None, Mustache = None; „Assemble“ (Qualität Cinematic/Optimized wie beim Bestand: Optimized); Ergebnis unter `Content/MetaHumans/MH_Ash_M_K2/`. Dreimal (K2, K3, K4). K1 = heutige Figur, wird ebenfalls einmal ohne Haar neu gebacken (`MH_Ash_M_K1`), damit kein Kopf gebackene Frisur trägt.
- [ ] 2. S7even wählt und backt die vier Köpfe (Handarbeit, ~5 min je Kopf). Claude wartet; währenddessen Schritt 3 vorbereiten (kein Editor-Zugriff, Lehre „Köpfe im Creator“ = Speicherlast).
- [ ] 3. `figur_grooms.py`: kopiert aus `/MetaHumanCharacter/Optional/Grooms/` nach `/Game/Ash/Characters/MetaHumans/Grooms/`: Frisuren `Hair_S_BrushCut`, `Hair_S_BuzzCut`, `Hair_M_Shaggy`, `Hair_M_Wavy`, `Hair_L_Straight`, `Hair_S_Balding` (Namen beim Lauf gegen die Ordnerliste prüfen, `EditorAssetLibrary.list_assets`, nur `GroomAsset`-Dateien, keine Bindungen), Bärte `Beard_S_Curly`, `Beard_M_Full`, `Goatee_M_Soulpatch`, Brauen `Eyebrows_M_FlatThick`, `Eyebrows_M_Dense`, `Eyebrows_L_Shaded`. Schreibt die Zeilen in `ash_figur_teile.csv` (art, row = `Haar_<Name ohne Präfix>`, asset).
- [x] 4a. **Befund 25.10. spät (ersetzt Schritt 4):** Plugin-Grooms über den Archetyp-Kopf zu übertragen verschiebt Haar und Brauen. Epics Bindungen haben keinen Quell-Kopf: der Creator passt die Groom-Kopie beim Zusammenbau ans Gesicht an. Deshalb `Tools/archiv-altes-ash/figur_grooms_build.py <Kopf>`: je Frisur eine Wegwerf-Kopie des Kopfes mit genau diesem Groom bauen (Optimized/High), angepasste Groom-Kopie + MI_WI-Materialien nach `Grooms/<Kopf>/`, Bindung direkt an das kahle Gesicht (`create_new_groom_binding_asset_with_path(pfad, groom, gesicht, 100, None, 0)`), Kopie löschen; schreibt `ash_figur_grooms.csv` (kopf, groom, asset, materialien) und `ash_figur_bindungen.csv`. `AC_AshFigur` bekommt die Liste `BindGroomAsset` (angepasste Kopie je Kopf × Groom), `Anwenden` nimmt sie statt `TeileAsset`, wenn gefüllt. Die Standardfigur (`figur_standard_kahl.py`) nutzt die alten Creator-Kopien aus `MH_Ash_M/Grooms`.
- [ ] 4. (überholt, nur noch als Rückfall) `figur_bindungen.py`: je Kopf (CSV Kopf-Zeilen) × Groom (CSV Haar/Bart/Brauen mit Asset): `unreal.GroomBlueprintLibrary.create_new_groom_binding_asset_with_path("/Game/Ash/Characters/MetaHumans/Grooms/Bindings/<Groom>_<Kopf>", groom, face_mesh, …)` mit den Vorgaben aus den vorhandenen Bindungen (`Beard_S_Curly_Binding`: Quell-Mesh `source_skeletal_mesh`, `num_interpolation_points`, `matching_section`) – Werte per `get_editor_property` vom Bestand lesen; dann `GroomBindingAsset.build()`/Speichern; Zeile in `ash_figur_bindungen.csv`. Ausgabe `ASH-FIGUR Bindungen n/n`.
- [ ] 5. `apply_figur.py` erneut (Listen inkl. Köpfe, Grooms, Bindungen) → `--check PASSED`.
- [ ] 6. Prüfung: `check_player_hair.py` erweitern: akzeptiert als Groom-Material entweder `MI_WI_*` oder dynamische Instanzen mit Vorlage `MI_Hair`/`MI_WI_*` (Aufgabe 3 setzt Farben über dynamische Instanzen); Lauf grün.
- [ ] 7. Commit: `Charakter-Erstellung: vier Köpfe ohne Haar, 12 Grooms, Bindungen je Kopf (Aufgabe 2)` (Köpfe-Assets sind groß: Größe im Commit-Text nennen; Lizenz-Zeile in `docs/reference/lager-lizenzen.md`: MetaHuman-Grooms Epic, kein Fab-Kauf).

### Aufgabe 3: Anwenden (Kopf, Grooms, Farben) in `AC_AshFigur`

Dateien: `Tools/add_figur.mjs` (Teil `logik`), `Tools/archiv-altes-ash/figur_material.py` (neu), `Tools/check_figur.py` (Teile `teile`, `unbekannt`, `ich_sicht`), `Tools/check_player_hair.py`.

Schnittstelle:
- `AC_AshFigur.Anwenden()` – wiederholbar, läuft auf Server und Clients, auch am Vorschau-Aktor.
- `AC_AshFigur.SetzeFigurLokal(Wahl, FigurName)` – setzt beides und ruft `Anwenden` (Vorschau und Server-Seite).
- `AC_AshFigur.FindeTeil(Art, Zeile) → Asset, Gefunden`, `FindeFarbe(Art, Zeile) → Farbe, P1, P2, Gefunden`, `FindeBindung(Kopf, Groom) → Bindung`, `BauteilNachName(Name) → Component`.
- Material-Parameter: Haut `AshSkinTint` (Vector, Multiplikator in Basisfarbe) in `M_AshSkinBaked` (Körper, eigenes Elternmaterial vom 25.10.) und neu `M_AshFaceBaked` (Kopie des Epic-Elternmaterials von `MI_Face_Skin_Baked_LOD1`, Multiplikator vor der Basisfarbe); Augen `Iris Primary Color Hue`/`Iris Primary Color Value` (vorhanden in `MI_EyeL/R_Baked`); Haar `Melanin`/`Redness` am Groom-Material (Namen in Schritt 1 prüfen).

Schritte:
- [ ] 1. Parameter-Namen prüfen (Editor, Python): `unreal.MaterialEditingLibrary.get_scalar_parameter_names(MI_WI_Hair_S_BrushCut_Hair.get_base_material())` enthält `Melanin` und `Redness`; sonst die Namen in `apply_figur.py` Konstante `HAAR_PARAM` anpassen. Ergebnis in die Anleitung (§ Figur).
- [ ] 2. `figur_material.py`: dupliziert das Elternmaterial von `MI_Face_Skin_Baked_LOD1` nach `/Game/Ash/Characters/Player/Figur/M_AshFaceBaked`, fügt per `MaterialEditingLibrary` einen `VectorParameter` `AshSkinTint` (Vorgabe 1,1,1) und ein `Multiply` vor den Basisfarben-Eingang ein, kompiliert; hängt die drei Gesichts-Instanzen (`LOD1`, `LOD3`, `LOD5to7`) jedes Kopfes auf `M_AshFaceBaked` um (`MaterialEditingLibrary.set_material_instance_parent`, Textur-Parameter bleiben). Gleiches `AshSkinTint` in `M_AshSkinBaked` (Körper) ergänzen, falls noch nicht da. Speichern. Prüfung: Figur im Editor-Viewport unverändert (Bild).
- [ ] 3. `add_figur.mjs logik`: Funktionen per `writeFn` (DSL; Knoten-Kennungen vorher mit `find_node_types` prüfen, Lehre 13.10.):
  - `BauteilNachName`: `GetComponentsByClass(ActorComponent)` am Besitzer, Schleife, `GetDisplayName == Name` → Rückgabe.
  - `Init` (aus `BeginPlay`): `Face = BauteilNachName("MH_Face")`, `Body = BauteilNachName("Mesh")`, `Hair = …("MH_Hair")`, `Beard = …("MH_Beard")`, `Brows = …("MH_Eyebrows")`.
  - `Anwenden`: Wahl prüfen (Länge 13, sonst mit leeren Namen auffüllen) → `FindeTeil("Kopf", Wahl[0])` → `SetSkeletalMeshAsset(Face, Mesh)` (nur wenn verschieden) → Haut der Stufe 1 auf `head_LOD3_shader_shader`/`head_LOD57_shader_shader` (wie `UseUnbakedScalpSkin`) → Hautton: dynamische Instanz von Slot `head_LOD1_shader_shader` (vorhandene MID weiterverwenden, sonst `CreateDynamicMaterialInstance`), `SetVectorParameterValue("AshSkinTint", (P1, P1·0,97, P2·0,95) · P2)` – Formel ist Startwert, Schritt 7 stellt sie am Bild nach –, dieselbe MID auf LOD3/LOD57; Körper: Material Slot 0 von `Body` → wenn MID (von `AC_AshKleidung`) → Parameter setzen, sonst MID anlegen → setzen → Grooms: je Art `FindeTeil` → leer = `SetGroomAsset(None)`, sonst `SetGroomAsset`, `SetBindingAsset(FindeBindung(Kopf, Groom))`; Haarfarbe/Bartfarbe: je Material-Slot des Grooms MID anlegen, `Melanin`/`Redness` setzen (Brauen bekommen die Haarfarbe) → Augen: MID auf `eyeLeft_shader_shader`/`eyeRight_shader_shader`, `Iris Primary Color Hue/Value` aus `FindeFarbe("Augenfarbe", …)`.
  - `OnRep_Wahl` → `Anwenden`. `SetzeFigurLokal` → Variablen setzen → `Anwenden`.
  - `BeginPlay`-Anhang im Bauteil: `Init`, dann wenn `Wahl` schon gefüllt (Spätbeitritt) → `Anwenden`.
- [ ] 4. Kompilieren, speichern, Protokoll lesen.
- [ ] 5. `check_figur.py teile`: Play starten, Figur holen, `AC_AshFigur` → `SetzeFigurLokal` mit `["Kopf_K2","Haut_Dunkel","Haar_BuzzCut","Haarfarbe_Rot","Bart_Curly","Haarfarbe_Schwarz","Brauen_Dense","Augen_Blau","","","","",""]` → nach 0,5 s: `MH_Face.skeletal_mesh_asset` = K2-Gesicht, `MH_Hair.groom_asset` = BuzzCut, `binding_asset` = Bindung BuzzCut_K2, Körper-MID `AshSkinTint` ≈ Dunkel-Werte, Haar-MID `Melanin` 0,45, Augen-MID Hue 0,60. Dann `Haar_Keins` → `groom_asset` None. Urteil PASSED.
- [ ] 6. `check_figur.py unbekannt`: Wahl mit `Kopf_Gibtsnicht`, `Haar_Weg` → Kopf = K1, Haar = erster Haar-Eintrag mit Asset, keine `Error`-Zeile mit `AshFigur` im Protokoll. `ich_sicht`: Ich-Sicht an (`AC_AshCameraMode`, Taste V wie `check_first_person.py`), nach `Anwenden` Kopf und Grooms `is_visible() == False` (ausgeblendet wie heute), Körper sichtbar.
- [ ] 7. Bildserie Farben: `Tools/archiv-altes-ash/shot_menus.py`-Muster oder `CaptureViewport`: je Hautton ein Bild, je Haarfarbe ein Bild (Kopfnahaufnahme); S7even stellt Werte in den CSV nach, `apply_figur.py` erneut.
- [ ] 8. Commit: `Charakter-Erstellung: Anwenden (Kopf, Grooms, Haut-, Haar-, Augenfarbe), Prüfungen teile/unbekannt/ich_sicht (Aufgabe 3)`.

### Aufgabe 4: Figur-Datei, Übergabe an den Server, Koop, Wiedererscheinen

Dateien: `Tools/add_figur.mjs` (Teil `datei`), `Tools/ash_rpc.mjs` (Aufruf), `Tools/add_tod_grab.mjs` (nur lesen: Stelle `AshAfterRespawn`), `Tools/check_figur.py` (Teile `datei`, `name`, `respawn`, `koop`, `koop_ohne_datei`, `koop_spaet`).

Schnittstelle:
- `AC_AshFigur.SpeichereFigurDatei(Wahl, FigurName)`: `CreateSaveGameObject(SG_AshFigur)` → Felder → `SaveGameToSlot("AshFigur", 0)`.
- `AC_AshFigur.LadeFigurDatei() → Wahl, FigurName, Gefunden`: `DoesSaveGameExist("AshFigur", 0)` → `LoadGameFromSlot` → Cast `SG_AshFigur`.
- `AC_AshFigur.NamePruefen(Eingabe) → Name`: Zeilenumbrüche entfernen, trimmen, auf 16 Zeichen kürzen; leer → `GetNetworkedPlayerName` (ESRPG `GameLibrary|Utility`).
- `BP_AshPlayerCharacter.AshServerSetzeFigur(Wahl, FigurName)` (Custom Event, Run on Server, Reliable über `ash_rpc.mjs`): `AC_AshFigur.SetzeFigurLokal(Wahl, NamePruefen(FigurName))` → `BP_AshPlayerState.AshFigurWahl/AshFigurName/AshFigurGesetzt = true`.
- `BP_AshPlayerCharacter.BeginPlay`-Anhang: wenn `IsLocallyControlled` und nicht `Vorschau` → `LadeFigurDatei` → gefunden → `AshServerSetzeFigur(Wahl, FigurName)`; nicht gefunden → nichts (Standardfigur).
- `AshAfterRespawn`-Anhang (Server): wenn `PlayerState.AshFigurGesetzt` → `AC_AshFigur.SetzeFigurLokal(PlayerState.AshFigurWahl, PlayerState.AshFigurName)`.

Schritte:
- [ ] 1. `add_figur.mjs datei`: die vier Funktionen in `AC_AshFigur`; Custom Event `AshServerSetzeFigur` in `BP_AshPlayerCharacter` (EventGraph: nur **anhängen**); `BeginPlay`- und `AshAfterRespawn`-Anhänge per DSL lesen → Aufruf ergänzen → zurückschreiben (Lehre: Sammelgraphen nie ersetzen).
- [ ] 2. `MSYS_NO_PATHCONV=1 node Tools/ash_rpc.mjs /Game/Ash/Characters/Player/BP_AshPlayerCharacter AshServerSetzeFigur` → Häkchen „Run on Server“ + „Reliable“ gesetzt (Oberfläche), kompilieren, speichern.
- [ ] 3. `check_figur.py datei`: `SpeichereFigurDatei` mit Testwahl → Datei `Ash/Saved/SaveGames/AshFigur.sav` existiert → `LadeFigurDatei` liefert dieselben Werte. `name`: `NamePruefen("  Ragnar\nvon Ash, der Unbeugsame ")` → `Ragnar von Ash, de` (16 Zeichen, kein Umbruch); `NamePruefen("")` → Steam-/Spielername.
- [ ] 4. `check_figur.py respawn`: Figur-Datei mit Testwahl schreiben → Play → nach 3 s Kopf = K2 (BeginPlay-Weg) → Spieler töten (`check_tod_grab.py`-Muster, `ApplyDamage`) → Wiedererscheinen → Kopf = K2, Haar wie gewählt, ohne erneutes Senden (Protokoll: `AshServerSetzeFigur` nur einmal).
- [ ] 5. `check_figur.py koop` (zwei Fenster, Muster `check_kleidung.py koop_beitritt` bzw. `check_menus.py` Zwei-Instanzen-Start): Host-Datei K2/BuzzCut, Gast-Datei K3/Shaggy (zweite Datei: vor dem Gast-Start Slot überschreiben, da beide Fenster denselben `Saved`-Ordner nutzen → Gast-Wahl stattdessen per `SetzeFigurLokal` am Gast-Client aufrufen und `AshServerSetzeFigur` auslösen) → Host-Welt: Gast-Figur trägt K3, Gast-Welt: Host-Figur trägt K2. `koop_ohne_datei`: Slot löschen, Gast tritt bei → Standard K1, `AshFigurGesetzt` false, keine Fehler. `koop_spaet`: Host setzt Figur, danach tritt Gast bei → Gast sieht K2 beim Host (RepNotify beim ersten Empfang).
- [ ] 6. Commit: `Charakter-Erstellung: Figur-Datei, Server-Übergabe, Wiedererscheinen, Koop-Prüfungen (Aufgabe 4)`.

### Aufgabe 5: Fenster und Vorschau-Figur im Hauptmenü

Dateien: `Tools/archiv-altes-ash/setup_figur.py` (Teil `vorschau`), `Tools/add_figur_menu.mjs` (neu, Baukasten-Kopf aus `add_menus.mjs`: `rpc`, `call`, `build`, `BOX`, `BTN`, `STYLE`, `WV`, `BPP`, `CLS`), `Tools/check_menus.py` (Teil `figur`), `Tools/sprache/*` (neue Texte `figur_*`), `L_AshMainMenu` (Vorschau-Aktor platziert).

Schnittstelle:
- `BP_AshFigurVorschau` (Actor, `/Game/Ash/Characters/Player/Figur/`): Bauteile `Mesh` (SkeletalMesh `SKM_MH_Ash_M_BodyMesh`, Animation: Einzelclip Stehen aus `DT_AshAnimations_Player` Zeile `Idle` über `Tools/archiv-altes-ash/anim_namen.json`, Schleife), `MH_Face` (Kind von Mesh, Leader Pose), `MH_Hair`/`MH_Beard`/`MH_Eyebrows`/`MH_Eyelashes` (Groom, Kinder von MH_Face), `MH_LODSync` (ForcedLOD 0 für die Vorschau), `MH_Outfit` (Bruche `SK_AshBruche_Knie`, `MI_AshBruche_Leinen`), `AshFigur` (`AC_AshFigur`, `Vorschau = true`), `Capture` (SceneCapture2D, Render-Ziel `RT_AshFigurPreview` 1024×1536, nur `ShowOnlyActors` = sich selbst, Ganzkörper-Stellung: 320 cm vor der Figur, Höhe 100 cm; Gesichts-Stellung: 70 cm vor dem Kopf, Höhe 160 cm), `Licht` (SpotLight warm, 3-Punkt reicht nicht, ein Spot + Himmelslicht der Karte), `Sockel` (StaticMesh Zylinder aus dem Engine-Bestand, dunkel). Funktionen `Drehe(DeltaYaw)`, `Gesicht(bool)`.
- `MI_AshFigurPreview`: Material (UI-Domäne) mit `RT_AshFigurPreview`.
- `WBP_AshCharacterPick` erweitert (Kacheln = Geschlecht; „Frau“ gedimmt und nicht wählbar bis zum Frauen-Abend): links `FigurListe` (VerticalBox, 8 Zeilen Teil 1: Kopf, Hautton, Haar, Haarfarbe, Bart, Bartfarbe, Brauen, Augen; je Zeile `Button Prev`, `TextBlock Label`, `TextBlock Wert`/`Image Farbe`, `Button Next`), `NameFeld` (EditableTextBox, 16 Zeichen), rechts `Vorschau` (Image, Pinsel `MI_AshFigurPreview`, 480×720), Knöpfe `Zufall`, `Gesicht`, bestehende `Zurück` und `Ins Tal`/`Beitreten`. Funktionen `FigurInit`, `FigurWechsel(Zeile, Richtung)`, `FigurAnzeigen`, `FigurZufall`, `FigurGesicht`, Maus: `OnMouseButtonDown/Up/Move` auf `Vorschau` → `Drehe(DeltaX · 0,5)`.

Schritte:
- [ ] 1. `setup_figur.py vorschau`: Aktor-Blueprint anlegen (Bauteile wie oben per `SubobjectDataSubsystem`, Muster `create_player_character.py`), Render-Ziel und Material anlegen, Aktor in `L_AshMainMenu` an (0, 0, −5000) platzieren (abseits der Siegelbild-Szene), speichern (Karte nur mit Ja von S7even speichern: `L_AshMainMenu` ist eine eigene Datei, keine fremden Änderungen bekannt – prüfen mit `git status`).
- [ ] 2. `add_figur_menu.mjs`: Widgets über `UMGToolSet` (Workflow: `list_properties` → `set_properties`), Texte in die Sprach-Tabelle (`figur_kopf`, `figur_hautton`, `figur_haar`, `figur_haarfarbe`, `figur_bart`, `figur_bartfarbe`, `figur_brauen`, `figur_augen`, `figur_name`, `figur_zufall`, `figur_gesicht`, je de/en, Anleitung §48), Funktionen per `writeFn`:
  - `FigurInit`: Vorschau-Aktor = `GetActorOfClass(BP_AshFigurVorschau)`; `LadeFigurDatei` (am AC der Vorschau) → gefunden → `SetzeFigurLokal`, sonst Standard (`Wahl` = 13 leere Namen, Name = Spielername); `FigurAnzeigen`.
  - `FigurWechsel`: Liste der Zeilennamen der Art aus `TeileArt/TeileZeile` (Geschlecht M oder MF) bzw. `FarbenArt/FarbenZeile`; Index ± 1 mit Umlauf; `Wahl[Feld]` setzen; `SetzeFigurLokal`; `FigurAnzeigen`; Zeilen Kopf/Haar/Bart/Brauen/Augen → `Gesicht(true)`, Hautton → `Gesicht(false)`.
  - `FigurAnzeigen`: je Zeile `Wert` = `TeileName`/`FarbenName` der gewählten Zeile; Farbkachel = `FarbenFarbe`.
  - `FigurZufall`: je Feld zufälliger Index; `SetzeFigurLokal`.
  - `Ins Tal`/`Beitreten`-Klick: vorhandene Funktion lesen, am Anfang `SpeichereFigurDatei(Wahl, NameFeld)` anhängen, Rest unverändert.
  - `Setup`-Anhang: `FigurInit` am Ende; Kachel „Frau“: `SetIsEnabled false`, Tint `sTextDim`.
- [ ] 3. Kompilieren, speichern; `check_menus.py --widgets` weiter grün (zwei Kacheln bleiben).
- [ ] 4. `check_menus.py figur`: `L_AshMainMenu` Play → Neues Spiel → Fenster offen → 8 Zeilen vorhanden → `FigurWechsel(Kopf, +1)` → `Wert` = Name K2 und `MH_Face` des Vorschau-Aktors = K2-Gesicht → `FigurZufall` ändert mindestens drei Felder → `Ins Tal` → `AshFigur.sav` existiert und enthält die Wahl (LadeFigurDatei) → Spiel startet mit dieser Figur (Kopf des Spielers = K2 nach 3 s).
- [ ] 5. Bildserie Vorschau: Ganzkörper, Gesicht, drei Köpfe, Maus-Drehung 90° (`shot_menus.py`-Muster, vier Bilder), Seite für S7even (Artifact mit Urteilen, Regel Handtests interaktiv).
- [ ] 6. Commit: `Charakter-Erstellung: Fenster mit Vorschau-Figur, Figur-Datei beim Start (Aufgabe 5)` (Binärdateien nennen: `WBP_AshCharacterPick`, `L_AshMainMenu`, neue Figur-Assets).

### Aufgabe 6: Handtest, Unterlagen, Abschluss Teil 1

Dateien: `docs/tests/2026-10-25-charakter-erstellung-handtest.md` (neu), `docs/anleitungen/editor-einstellungen.md` (§ Figur: Tabellen, Skripte, Parameter-Namen, Köpfe backen), `docs/STAND.md`, `docs/ROADMAP.md`, `docs/README.md`, Gedächtnis.

Schritte:
- [ ] 1. Handtest-Liste (Format: Nummer, Ort, So geht's, Erwartet; Urteile passt/falsch/später): 1 Fenster öffnet mit Standardfigur; 2 Kopf wechseln, Vorschau folgt; 3 Hautton Gesicht und Körper gleich (Nahaufnahme Hals); 4 Frisuren aus 2 m und 10 m (keine gebackene Frisur sichtbar); 5 Bart, Brauen, Augen; 6 Name; 7 Zufall; 8 Drehen und Gesichts-Zoom; 9 Ins Tal → Figur im Tal; 10 Tod → gleiche Figur; 11 Koop: Freund tritt bei, beide sehen die richtige Figur des anderen; 12 Ich-Sicht ohne Kopf; 13 Welt laden → Figur aus der Datei; 14 Frau-Kachel gedimmt.
- [ ] 2. Interaktive Handtest-Seite (Artifact, Urteils-Knöpfe, Sammlung `bewertung`), Link in die Liste.
- [ ] 3. Anleitung § Figur; STAND (Fertig/Offen/Wartet auf S7even), ROADMAP-Kapitelzeile, README-Landkarte; Gedächtnis: Lehren aus dem Bau (`feedback-*`/`unreal-mcp-howto`).
- [ ] 4. Commit: `Charakter-Erstellung: Handtest, Anleitung, Stand (Teil 1 Abschluss)`.

## Abschluss

- Teil 1 ist fertig, wenn `check_figur.py` alle Teile PASSED meldet, `check_menus.py figur` grün ist, `check_player_hair.py` grün ist und die Bildserie aus Aufgabe 5 von S7even abgenommen wurde.
- Danach Plan Teil 2 (Haut-Auflagen) aus dem Entwurf §3 Punkt 4 und §6, Masken-Quellen zuerst im Lager sichten.
- Probe-Kopie `/Game/Ash/Dev/Spike/MH_SpikePalette` ist durch den Absturz nicht gespeichert worden; falls doch vorhanden: mit Ja von S7even löschen.
