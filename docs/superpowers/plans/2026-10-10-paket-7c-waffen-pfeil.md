# Paket 7c – Waffen und Pfeil – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Schwert, Kampfaxt, Holzspeer und Bogen mit Pfeil sind herstellbar, nutzen sich ab, lassen sich an der Werkbank reparieren und fallen bei Banditen als Beute; Pfeile stecken nach dem Schuss, lassen sich aufsammeln, ein Teil bricht.

**Architecture:** Schwert und Kampfaxt werden Gegenstands-BPs nach dem Muster aus Schritt D (`Tools/item_bps_plan.py` → `setup_item_bps.py`, Prüfung `check_item_bps.py`); die Kampfaxt ist die umgewidmete ESRPG-Zeile `Weapon_Metal_Axe` (Rezept, Qualitätsstufen und Bauplan gibt es schon) mit eigenen Werten aus `ash_weapons.csv`. Der Pfeil bekommt ein eigenes Geschoss-Kind `BP_AshArrowProjectile`, das beim Aufprall auf dem Server entscheidet: brechen (kurz sichtbare Bruchstücke `BP_AshArrowBroken`) oder als aufsammelbarer Gegenstand `BP_AshArrowItem` stecken bleiben. Banditen-Beute läuft über ESRPGs `LootHandle` mit eigenen Zeilen in `DT_LootLists`. Eine Prüfdatei `Tools/archiv-altes-ash/check_weapons.py` (Tag `ASH-WEAPONCHECK`) wächst mit jedem Task.

**Tech Stack:** Unreal 5.8 Editor-Python über `Tools/ue_remote.py` (Engine-Python), Unreal MCP Blueprint-DSL (`Tools/add_*.mjs`-Muster), Git Bash, Tabellen-Werkzeuge unter `Tools/ash_tables/`.

**Spec:** `docs/archiv/vor-umps/analysis/2026-10-09-kern-schleife-entwuerfe.md` (Abschnitt „Paket 7c“ und „Gilt für alle vier Pakete“) mit den bindenden Antworten `docs/archiv/vor-umps/analysis/2026-10-10-fragerunde-kernschleife-antworten.md` (§7c); Hintergrund Spec Slice v2 §4.2 (`docs/superpowers/specs/2026-09-28-ash-slice-v2-design.md`), Gegenstands-BP-Spec `docs/superpowers/specs/2026-10-08-eigene-gegenstands-bps-design.md`.

**Ausführung:** ein Bauer (superpowers:executing-plans), am Ende ein frischer Prüfer für den ganzen Zweig (Gedächtnis „Token sparen“). Schätzung **13–17 Stunden in drei Sitzungen** (Sitzung 1: Task 1–2, Sitzung 2: Task 3–4, Sitzung 3: Task 5–7). Start erst auf Zuruf von S7even.

**Entschieden (S7even 10.10.):**
- Eigene **Kampfaxt** mit mehr Schaden, fällt keine Bäume; das Eisenbeil (`Tool_MetalHatchet`) bleibt Werkzeug.
- **Pfeile stecken** nach dem Schuss und lassen sich aufsammeln, ein Teil bricht.

**Annahmen (Bestätigung offen) – im Handtest (Task 7) einzeln abfragen:**
1. *Pfeil-Modell:* zuerst vorhandene Pakete. Vorschlag **Brushify `S_Arrow_Arrow`** (Fantasy-Paket, gekauft) mit den passenden Bruchstücken `S_ArrowBroken_01/02`; Ersatz `MedievalGameEnvironment/Meshes/Arrow/SM_Arrow`. Der gekaufte Bogen (Quixel) und das Archery-Paket bringen keinen einzelnen Pfeil mit (Quixel-Köcher „Full“ = ein Modell mit Pfeilen). Blender nur, wenn beide Kandidaten im Vorab-Test durchfallen.
2. *Speer:* **nur stechen**, kein Werfen (Werfen bräuchte eine eigene Animation). Der Holzspeer hat heute schon keine Wurf-Fähigkeit – bleibt so.
3. *Kampfaxt:* Zeile `Weapon_Metal_Axe` (ESRPG „Metal Axe“), Modell **`Weapon_Pack/…/SM_GreatAxe`** (Free Fantasy Weapon Sample Pack, laut Spec Waffen-Paket), Haltung **Polearm** (beidhändig, ESRPG-Axt-Haltung) – falls der Vorab-Test für Polearm keine MetaHuman-Animationen findet: `SM_Axe` mit Haltung **Sword**. Werte: **Schaden 24** (Schwert 18), **Holz- und Erzschaden 0**, Haltbarkeit 180 (ESRPG).
4. *Schwert:* Zeile `Weapon_Sword`, Modell **`Weapon_Pack/…/SM_Sword`**, Werte ESRPG (Schaden 18, Haltbarkeit 115).
5. *Bruch:* **25 %** beim Aufprall in der Welt, **50 %** in einer Figur. Steckende Pfeile bleiben **10 Minuten**, Bruchstücke **30 Sekunden**. Steckende Pfeile werden **nicht gespeichert** (Speichern = Paket 8).
6. *Pfeil in einer Figur* bleibt nicht sichtbar im Körper stecken: er bricht oder fällt unter der Figur zu Boden (Stecken im Körper braucht Anhängen an Knochen – später).
7. *Banditen-Beute:* Nahkämpfer Münzen, 30 % Schwert (beschädigt), Essen, Leinen; Bogenschütze Münzen, Pfeile, 25 % Bogen (beschädigt); Anführer Münzen, 60 % Kampfaxt, 40 % Schwert (beschädigt). Beschädigt = Haltbarkeit 20–60 % – damit die Werkbank-Reparatur einen Sinn hat.
8. *Beutebehälter:* zeigt der ESRPG-Behälter ein ESRPG-Modell, bekommt er ein Sack-Modell aus einem vorhandenen Paket (eine Eigenschaft im ESRPG-BP, protokolliert). Gräber für Spieler baut 7e.
9. *Namen* bleiben wie alle ESRPG-Gegenstände englisch („Curved Sword“, „Metal Axe“), bis die offene Entscheidung „deutsche Namen“ (Roadmap §5) fällt.
10. *Pfeil auf der Sehne beim Spannen:* ist heute einer sichtbar und ESRPG, bekommt er das neue Modell; ist keiner sichtbar (Bogen-Skelett wird nicht gezeichnet), bleibt das bis zum Animations-Kapitel.

## Bestätigt / geändert (Annahmen-Seite https://claude.ai/artifact/KDWFV5hb3XQEuc5naqMkmw (S7even 10.10.)) – geht dem Text unten vor

- Bestätigt wie vorgeschlagen: Pfeil-Modell (Brushify, sonst MGE, Blender zuletzt), Banditen-Beute beschädigt 20–60 %, Namen englisch.
- **Speer:** im Slice nur stechen; **Werfen später** mit eigener Animation (Animations-Kapitel) – auf die Liste des Animations-Kapitels setzen.
- **Kampfaxt macht Holzschaden** (S7even: „Holzschaden ja“): `WoodcuttingDamage` der Kampfaxt = Wert des Metallbeils
  (`Tool_MetalHatchet`, im Vorab-Test ablesen), `MiningDamage` 0. Alles im Plan, was „fällt keine Bäume“/Holzschaden 0 prüft
  (Annahme 3, Review Focus 4, Task 1 Punkt 1/6, Task 3 Teil `tabelle` und `nahkampf`, `ash_weapons.csv`), dreht sich um:
  Prüfung = Kampfaxt beschädigt den Prüfbaum wie das Metallbeil, aber keinen Stein/Erz.
- **Pfeile brechen seltener:** `BreakChanceWorld` **0.10**, `BreakChanceCharacter` **0.25** (statt 0.25 / 0.5). Prüf-Grenzen in Task 4
  entsprechend: bei 20 Schüssen in die Wand 0–6 gebrochen (statt 1–11), Commit-Text „10 % brechen“.

## Global Constraints

- Gebaut und getestet wird nur auf `L_AshTests` (Räume Ausrüstung, Herstellen, Kampf/Kampfecke). **`L_AshTests` nie speichern** (S7even baut dort von Hand), keine Kartenwechsel aus Skripten, das Tal nicht anfassen. Prüf-Hilfsobjekte (Prüfwand) werden vor dem Play in die Editor-Welt gesetzt und danach wieder entfernt (Muster `check_item_bps.py`).
- **Keine neuen Animationen**: nur vorhandene Zeilen in `/Game/Ash/Characters/Animations/DT_AshAnimations_Player`. Nichts Neues an der alten Figur Jess.
- **Höchstens drei Play-Läufe mit zwei Spielern je Sitzung**, Lumen aus. Prüfteile laufen mit **einem Spieler**; zwei Spieler nur für den Teil `koop` und `check_item_bps.py` zum Paket-Abschluss (Task 7). Keine Play-Ketten bei ausgeschaltetem Bildschirm.
- **Netz-Regeln:** Actor-Tags kommen beim Mitspieler nicht an – Logik und Prüfungen erkennen Pfeile, Bruchstücke und Waffen über ihre **Klasse** bzw. replizierte Variablen, nie über Tags. Was der Server auslöst, wird als replizierter Wert geführt (hier: `AshStuck` am Pfeil-Gegenstand mit RepNotify). Vorhandene Widgets unter `/Game/Ash/UI/Windows/` werden nur angebunden, nicht neu gebaut (7c braucht keins).
- **Keine sichtbaren ESRPG-Modelle**: Schwert, Kampfaxt, Pfeil im Flug, am Boden, auf der Sehne, Bruchstücke, Beutebehälter.
- **Gegner nur nahe Spielern spawnen**: 7c spawnt keine Gegner; Prüfungen nutzen die platzierten Testfiguren `Kampf_Bandit_*` (Tag `AshKampfBandit`) und `Kampf_Puppe_*` (Tag `AshKampfPuppe`).
- Tabellen **nur über CSV** (`export_data_table_to_csv_string` → ändern → `fill_data_table_from_csv_string`), vorher Sicherung nach `Tools/ash_tables/backup/`, danach alle anderen Zeilen unverändert prüfen (Helfer `Table` aus `apply_slice.py` bzw. `set_rows` aus `setup_item_bps.py`). Nie MCP-`DataTableTools`. Jede Tabellen- oder ESRPG-Asset-Änderung als Zeile in `docs/reference/esrpg-lehren.md` (ESRPG-Assets mit Sicherung unter `Ash/Saved/VendorBackup/waffen-7c/`).
- Geerbte Bauteile nur über `SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(data, child_bp)` ändern, Outer muss die Kindklasse sein (sonst Abbruch).
- **Vor jedem Editor-Skript prüfen, dass kein Play läuft** (`LevelEditorSubsystem.is_in_play_in_editor()`); Wiederherstellungsdateien nicht wegschieben.
- In Play-Prüfungen an Play-Actors nur `call_method` auf Funktionen/Server-Befehle und `set_actor_location`/`set_control_rotation` – **kein `set_editor_property` auf Play-Actors**.
- **Bogen-Regel:** in `BP_AshBow` bleibt das ESRPG-Skelett aktiv, wird nur nicht gezeichnet (Pfeil startet an dessen Socket). `setup_item_bps.py Bow --force` ist verboten.
- `unreal.Rotator` immer mit Schlüsselwörtern; Pfade in Python mit Vorwärts-Schrägstrichen; keine gebundene unreal-Funktion in einer Python-Variablen halten.
- Neue Assets: ein Ordner je Gegenstand unter `/Game/Ash/Items/<Name>/` (`Sword`, `BattleAxe`, `Arrow`) – so mit S7even vereinbart (Gedächtnis „Content-Ordner“); Modelle bleiben in ihrem Vendor-Ordner.
- Git: vor Task 1 `git fetch`, Tag `vor-7c`, Zweig `waffen-7c` vom aktuellen Stand (andere Sitzungen committen mit – vor jedem Umschreiben der Geschichte `git reflog` ansehen). Fremde ungespeicherte Dateien (u. a. `L_AshTests.umap`) nie einchecken.

## Review Focus

1. **Mitspieler und steckende Pfeile:** Der Mitspieler sieht den steckenden Pfeil an einer anderen Stelle, gar nicht, fallend, oder kann ihn nicht aufheben → Teil `koop` misst Lage in beiden Welten (≤ 5 cm) und lässt den Mitspieler aufheben (Task 7, Prüfung in Task 4 vorbereitet).
2. **Banditen-Bogenschütze:** Die neue Geschoss-Klasse ändert das Zielen oder Treffen der Banditen → Task 4 lässt `check_bandits.py pfeile` laufen (grün wie vorher).
3. **Pfeil ohne Wand:** Pfeil trifft eine Figur oder wird aus dem Inventar fallen gelassen → kein schwebender Pfeil: auf Figuren fällt er zu Boden oder bricht; fallen gelassene Pfeile sind normale Gegenstände mit Physik, kein steckender Pfeil (Teil `pfeil`, Schritte „Figur“ und „Fallenlassen“, Task 4).
4. **Kampfaxt fällt doch Bäume:** auch die Stufen gut/meisterhaft (Vervielfachung von 0 bleibt 0) und ein Grundwert des Spielers für Holzschaden → Teil `tabelle` prüft alle drei Zeilen, Teil `nahkampf` schlägt einen echten Baum (Task 3).
5. **Reparatur von Beute-Waffen und Pfeilen:** beschädigte Waffe aus der Banditen-Beute lässt sich reparieren, Pfeile (keine Haltbarkeit) werden nicht „repariert“ und verbrauchen nichts → Teil `werkbank` (Task 5).

---

### Task 1: Vorab-Prüfung (nur lesen und messen, Tabellen nur im Speicher)

**Files:**
- Create: `Tools/spike_7c.py` (Wegwerf, wird am Ende des Tasks gelöscht)
- Create: `Tools/archiv-altes-ash/weapons_7c_werte.py` (bleibt – Messwerte und Aufrufe für alle späteren Tasks)
- Create: `docs/analysis/waffen-7c-vorabtest.md`
- Create (Abzüge, nur lesen): `.superpowers/sdd/2026-10-08-eigene-gegenstands-bps/graphs/BP_Projectile_*`, `BP_Item__*`, `BP_LootContainer__*`, `BP_UsableItem_Bow__*`

**Interfaces:**
- Produces: `Tools/archiv-altes-ash/weapons_7c_werte.py` mit genau diesen Namen (Tasks 2–7 lesen sie per `exec`):
  - `SWORD = dict(mesh=str, rot="R P Y", offset="X Y Z", scale=float)` – Griff des Schwerts für `ash_meshes.csv`
  - `AXE = dict(mesh=str, rot=str, offset=str, scale=float, stance="Polearm" | "Sword")`
  - `ARROW = dict(mesh=str, broken=[str, str], rot=dict(roll=, pitch=, yaw=), length=float)` – `rot` dreht das Modell so, dass die Spitze auf +X zeigt wie ESRPG `SM_Arrow_Projectile`
  - `NOCK = dict(bp=str, component=str) | None` – Bauteil, das beim Spannen den Pfeil auf der Sehne zeigt (None = keiner sichtbar)
  - `SACK_MESH = str | None` – Sack-Modell für den Beutebehälter (None = Behälter zeigt kein ESRPG-Modell)
  - `LOOT_COMPONENT = str` – Name des Modell-Bauteils in `BP_LootContainer`
  - `SPOT_PLAYER, SPOT_WALL, SPOT_TREE = unreal.Vector(...)` – freie Stellen im Kampf-Raum von `L_AshTests`: Spieler, Prüfwand (liegt 8 m in **+Y oder −Y** von `SPOT_PLAYER`, die Wand steht quer zur Y-Achse), Prüfbaum (≥ 4 m von beiden)
  - `TREE_BP = "/Game/Ash/Items/Resources/BP_AshTree_Oak"`, `DUMMY_LABEL = "Kampf_Puppe_A"`
  - `DUR_PER_HIT = float`, `DUR_PER_SHOT = float` – Haltbarkeits-Verlust je Treffer/Schuss (positiv)
  - `BASE_WOODCUTTING = float` – Holzschaden des Spielers ohne Werkzeug
  - `LANDING = "A" | "B" | "C"` und `LANDING_FN = str` – wie das ESRPG-Geschoss landet (siehe Step 3)
  - Funktionen (nur `call_method`, kein `set_editor_property`): `swing(pawn, target_location)` (ein Nahkampf-Treffer auf dem Server), `charge(pawn)`, `release(pawn)` (Bogen spannen/loslassen – Host im Server-Fenster), `charge_client(pawn)`, `release_client(pawn)` (Mitspieler über seinen echten Client-Weg), `pickup(pawn, item_actor)`, `pickup_client(pawn, item_actor)`, `take_all(pawn, container_actor)`, `health(actor) -> float` (Figuren/Puppe), `tree_health(tree) -> float` (Baum-Actor)

- [ ] **Step 1: Graphen lesen (MCP, nur lesen)**

Skill `unreal-engine-skills-for-claude-code:unreal-mcp` laden, Editor muss offen sein, kein Play. Abzüge schreiben:

```bash
E=/Game/EasySurvivalRPG/Blueprints/InteractionObjects
BPS="$E/Projectiles/Base/BP_Projectile_Base.BP_Projectile_Base,$E/Projectiles/Base/BP_Projectile_Item_Base.BP_Projectile_Item_Base,$E/Projectiles/Presets/BP_Projectile_Arrow.BP_Projectile_Arrow,$E/Items/BP_Item.BP_Item,$E/Containers/Base/BP_LootContainer.BP_LootContainer,$E/UsableItems/Presets/Bow/BP_UsableItem_Bow.BP_UsableItem_Bow" \
  MSYS_NO_PATHCONV=1 node .superpowers/sdd/2026-10-08-eigene-gegenstands-bps/dump_graphs.mjs
```

(Liegt `BP_LootContainer` woanders: `find_assets` nach dem Namen, Pfad anpassen.) In eigenen Worten in die Analyse-Datei:
- Elternkette von `BP_Projectile_Arrow`; welche Funktion beim Aufprall läuft (`OnProjectileStop`/`OnHit` o. ä.), wo der Schaden entsteht, ob und wo ein `BP_Item` erzeugt wird (Zeile, Menge, Klasse aus `DT_Items.ItemClass` oder fest, Physik, Lage/Drehung, Lebensdauer).
- `BP_Item`: welche Variablen beim Spawnen gesetzt werden müssen (Zeile, Menge, Haltbarkeit – „Expose on Spawn“), wie Physik an/aus geht, wie das Modell aus `DT_Items` (Eintrag „Drop“) kommt, wie Aufheben läuft (`TryInteract_BPI`-Parameter).
- `BP_LootContainer`: Modell-Bauteil (Name, Modell), wie Inhalt gelesen wird (Container-Bauteil, `GetItem`), wie „Alles nehmen“ ausgelöst wird.
- `BP_UsableItem_Bow`: was beim Spannen sichtbar wird (Pfeil-Bauteil? `PlayChargeAnimation_BPI`).
- Aus den vorhandenen Abzügen `BP_Character_Player__TryChargeInteraction`, `__CheckChargeRelease`, `__Inputs`, `__TraceDealDamage_Server`, `__Shoot`: über welche Funktion/Variable der Spieler spannt und loslässt (Client → Server), und dass `TraceDealDamage_Server(Start, End)` den Treffer samt `TryToChangeItemDurability` macht (Bäume bekommen `GetWoodcuttingDamage`, Figuren `GetBaseDamage`).

- [ ] **Step 2: Probe-Skript ohne Play**

`Tools/spike_7c.py`:

```python
# WEGWERF-PROBE Paket 7c (Plan 2026-10-10 Task 1), Teil ohne Play: Maße der Modell-Kandidaten, Animationszeilen, Banditen-Beute,
# Beutebehälter, Pfeil auf der Sehne. Ändert nichts. Aufruf: ue_remote.py G:/Game/Tools/spike_7c.py --timeout 300
import csv, io, unreal
TAG = "ASH-SPIKE7C"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
V = "/Game/Vendor"
MESHES = [
    "/Game/EasySurvivalRPG/Meshes/Props/Ranged/SM_Arrow_Projectile", "/Game/EasySurvivalRPG/Meshes/Props/Ranged/SM_Arrow_001",
    "/Game/EasySurvivalRPG/Characters/Jess/Weapons/SM_Arrow",
    f"{V}/Brushify/DesignPacks/Fantasy/Props/Arrow/S_Arrow_Arrow", f"{V}/Brushify/DesignPacks/Fantasy/Props/Arrow/S_ArrowBroken_01",
    f"{V}/Brushify/DesignPacks/Fantasy/Props/Arrow/S_ArrowBroken_02", f"{V}/MedievalGameEnvironment/Meshes/Arrow/SM_Arrow",
    "/Game/EasySurvivalRPG/Meshes/Props/Melee/SM_Sword_003", "/Game/EasySurvivalRPG/Meshes/Props/Melee/SM_Axe_001",
    f"{V}/Weapon_Pack/Mesh/Weapons/Weapons_Kit/SM_Sword", f"{V}/Weapon_Pack/Mesh/Weapons/Weapons_Kit/SM_Axe",
    f"{V}/Weapon_Pack/Mesh/Weapons/Weapons_Kit/SM_GreatAxe", f"{V}/MedievalGameEnvironment/Megascans/3D_Assets/Sword/SM_Sword",
]
for p in MESHES:
    if not eal.does_asset_exist(p):
        # ESRPG-Pfade der Nahkampf-Modelle stehen in DT_UsableItems (Weapon_Sword / Weapon_Metal_Axe) – dort nachsehen
        print(f"{TAG} fehlt {p}"); continue
    b = unreal.load_asset(p).get_bounding_box()
    print(f"{TAG} {p.split('/')[-1]}: Größe X {b.max.x - b.min.x:.1f} Y {b.max.y - b.min.y:.1f} Z {b.max.z - b.min.z:.1f}, "
          f"min ({b.min.x:.1f}, {b.min.y:.1f}, {b.min.z:.1f}) max ({b.max.x:.1f}, {b.max.y:.1f}, {b.max.z:.1f})")
# Animationen: welche Haltungen haben MetaHuman-Zeilen?
dt = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))):
    if any(k in r["---"] for k in ("Sword", "Polearm", "Spear", "Bow")):
        refs = [v.split("/")[-1][:60] for v in r.values() if "/Game/" in v]
        print(f"{TAG} Animation {r['---']}: {refs[:3]}")
# Banditen: Beute-Zeile heute
EN = "/Game/Ash/Characters/Enemies"
for role in ("Base", "Melee", "Archer", "Leader"):
    cdo = unreal.get_default_object(unreal.load_asset(f"{EN}/BP_AshEnemy_Bandit_{role}").generated_class())
    print(f"{TAG} Bandit {role}: LootHandle {cdo.get_editor_property('LootHandle')}, Waffe fällt beim Tod "
          f"{cdo.get_editor_property('DropEquipmentItemsOnDeath')}, Zufalls-Ausrüstung {cdo.get_editor_property('RandomizeEquipment')}")
# Wer zeigt den Pfeil auf der Sehne / im Flug?
for p in ("/Game/EasySurvivalRPG/Characters/Jess/Weapons/SM_Arrow", "/Game/EasySurvivalRPG/Meshes/Props/Ranged/SM_Arrow_Projectile"):
    print(f"{TAG} Verweise auf {p.split('/')[-1]}: {eal.find_package_referencers_for_asset(p, False)}")
# Beutebehälter: Modell-Bauteile
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); sdl = unreal.SubobjectDataBlueprintFunctionLibrary
lc = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer")
for h in sds.k2_gather_subobject_data_for_blueprint(lc):
    o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
    if isinstance(o, unreal.StaticMeshComponent):
        print(f"{TAG} BP_LootContainer {o.get_name()}: {o.static_mesh.get_path_name() if o.static_mesh else None}")
# Sack-Kandidaten in vorhandenen Paketen
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_path("/Game/Vendor", recursive=True):
    n = str(a.asset_name)
    if str(a.asset_class_path.asset_name) == "StaticMesh" and any(k in n.lower() for k in ("sack", "bag", "pouch")):
        print(f"{TAG} Sack-Kandidat {a.package_name}")
```

Run: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py G:/Game/Tools/spike_7c.py --project Ash --timeout 300`
Expected: je Modell eine Größenzeile, Animationszeilen, vier `LootHandle`-Zeilen, Verweise, Sack-Kandidaten. Daraus entscheiden und notieren:
- **Pfeil:** Kandidat mit Länge 70–95 cm (ESRPG `SM_Arrow_Projectile` als Maßstab); `rot` so, dass die längste Achse auf +X liegt und die Spitze bei +X (Spitze = schmaleres Ende; im Zweifel ein Bild mit `HighResShot` vom gespawnten Modell). Brushify bevorzugt (Bruchstücke passen), sonst MGE.
- **Schwert/Axt:** `rot`/`offset`/`scale` so, dass Längsachse und Griff-Ende wie beim ESRPG-Modell (`SM_Sword_003` bzw. `SM_Axe_001`) liegen; Größe auf ESRPG-Länge ± 15 % (Klinge eines Einhandschwerts ca. 80–100 cm gesamt).
- **Haltung Kampfaxt:** zeigen `Attack_Polearm_A1..A3`, `Jump_Polearm`, `Block_HitReaction_Polearm` auf `_MH`-Animationen (Skelett `metahuman_base_skel`) → `AXE["stance"] = "Polearm"` mit `SM_GreatAxe`, sonst `"Sword"` mit `SM_Axe`.

- [ ] **Step 3: Probe im Play (1 Spieler, Tabellen nur im Speicher)**

Anhängen an `Tools/spike_7c.py` hinter `if "--play" in sys.argv:` (Aufruf dann `Tools/run_check.sh "Tools/spike_7c.py --play" ASH-SPIKE7C`). Ablauf im Slate-Tick-Muster von `Tools/archiv-altes-ash/check_item_bps.py` Teil 2 (Spielerzahl auf 1 stellen und zurücksetzen):
1. Vorher im Speicher: in `DT_Items` Zeile `Weapon_Metal_Axe` `WoodcuttingDamage` und `MiningDamage` auf 0 (Muster `edit()` aus Plan 2026-10-08 Task 1); eine Prüfwand (Würfel `/Engine/BasicShapes/Cube`, 0,5 × 4 × 3 m, Kollision `BlockAll`, Tag `AshSpike7c`) an eine freie Stelle im Kampf-Raum in die Editor-Welt setzen. Stelle: im Editor die Kampf-Raum-Wände (Labels) und `Kampf_*`-Figuren ausgeben und eine Fläche 12 × 4 m ohne Figuren wählen.
2. Play. Host: `Weapon_Bow`, 10 `Ammo_Arrow`, `Weapon_Sword`, `Weapon_Metal_Axe`, `Tool_MetalHatchet` geben (`AshWater.DebugGiveItem`), Bogen in die Schnellleiste und wählen (Muster `to_hotbar`/`select` aus `check_item_bps.py`), Spieler 8 m vor die Wand, Blick auf die Wand (`pc.set_control_rotation`).
3. Spannen/Loslassen mit den Kandidaten aus Step 1 ausprobieren, bis ein Pfeil fliegt; die funktionierende Folge notieren (Host) und dasselbe für einen Client-Weg (Funktion, die im Client-Fenster den Server-Befehl schickt) aus den Graphen ableiten – Messung im Zwei-Spieler-Lauf erst in Task 4.
4. Nach jedem Schuss 3 s lang alle neuen Actors in der Server-Welt ausgeben (Klasse, Zeile `ItemHandle`, Lage zur Wand, Physik an?, Drehung, `get_life_span()`); einmal auf `Kampf_Puppe_A` schießen, einmal in den Himmel.
5. Schwert wählen, `TraceDealDamage_Server(Start, End)` auf dem Host-Pawn von 1,2 m vor `Kampf_Puppe_A` auf die Puppe: Leben der Puppe vorher/nachher, Haltbarkeit des Schwerts in der Schnellleiste (`GetItem(slot).export_text()`, Feld `Durability=`) vorher/nachher.
6. Prüfbaum: vor dem Play einen `BP_AshTree_Oak` (`/Game/Ash/Items/Resources/`) an `SPOT_TREE` in die Editor-Welt setzen (wie die Prüfwand, danach löschen – Foliage-Bäume haben kein Label). Je ein Hieb mit `Weapon_Metal_Axe` (Holzschaden 0 im Speicher) und `Tool_MetalHatchet`; Leben des Baums (Eigenschaft im Baum-BP suchen → `tree_health`) vorher/nachher. Ergibt die Axt trotz 0 einen Abzug, ist das der Grundwert des Spielers → `BASE_WOODCUTTING`.7. Ende: Play beenden, Prüfwand löschen, Tabelle ungespeichert neu laden (Muster `spike_item_bps_reset.py`), `git status` zeigt `DT_Items` **nicht** geändert.

- [ ] **Step 4: `Tools/archiv-altes-ash/weapons_7c_werte.py` schreiben**

Gerüst – die gemessenen Werte und die in Step 3 gefundenen Aufrufe einsetzen; `swing` und `health` sind aus den Graphen bekannt:

```python
# Messwerte und Aufrufe aus dem Vorab-Test Paket 7c (docs/analysis/waffen-7c-vorabtest.md). Wird per exec von setup_arrow.py,
# check_weapons.py und den Tabellen-Skripten gelesen. Nur call_method auf Play-Actors, kein set_editor_property.
import unreal
SWORD = dict(mesh="/Game/Vendor/Weapon_Pack/Mesh/Weapons/Weapons_Kit/SM_Sword", rot="0 0 0", offset="0 0 0", scale=1.0)
AXE = dict(mesh="/Game/Vendor/Weapon_Pack/Mesh/Weapons/Weapons_Kit/SM_GreatAxe", rot="0 0 0", offset="0 0 0", scale=1.0, stance="Polearm")
ARROW = dict(mesh="/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Arrow/S_Arrow_Arrow",
             broken=["/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Arrow/S_ArrowBroken_01",
                     "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Arrow/S_ArrowBroken_02"],
             rot=dict(roll=0.0, pitch=0.0, yaw=0.0), length=80.0)
NOCK = None
SACK_MESH = None
LOOT_COMPONENT = "StaticMesh"
SPOT_PLAYER = unreal.Vector(0.0, 0.0, 100.0)
SPOT_WALL = unreal.Vector(0.0, 800.0, 150.0)
SPOT_TREE = unreal.Vector(0.0, 0.0, 0.0)
TREE_BP = "/Game/Ash/Items/Resources/BP_AshTree_Oak"
DUMMY_LABEL = "Kampf_Puppe_A"
DUR_PER_HIT = 1.0
DUR_PER_SHOT = 1.0
BASE_WOODCUTTING = 0.0
LANDING = "A"            # A: ESRPG erzeugt beim Aufprall einen BP_Item in eigener Funktion; B: ESRPG erzeugt nichts; C: Schaden und Gegenstand in einer Funktion
LANDING_FN = ""          # Name der ESRPG-Funktion, die das Kind überschreibt (A: Gegenstand-Funktion, B/C: Aufprall-Funktion)


def swing(pawn, target_location):
    # ein Nahkampf-Hieb wie die Treffer-Spur der Schlag-Animation: Schaden, Baum-/Erzschaden und Haltbarkeit (ESRPG)
    start = pawn.get_actor_location()
    pawn.call_method("TraceDealDamage_Server", (start, target_location))


def health(actor):
    return float(actor.get_editor_property("Health"))   # nur lesen


def tree_health(tree):
    raise NotImplementedError("Leben-Eigenschaft des Baum-BPs laut Vorab-Test eintragen")


def charge(pawn):
    pawn.call_method("TryChargeInteraction")             # laut Vorab-Test ersetzen, falls anderer Weg


def release(pawn):
    pawn.call_method("CheckChargeRelease")               # laut Vorab-Test ersetzen


def charge_client(pawn):
    raise NotImplementedError("Client-Weg laut Vorab-Test eintragen")


def release_client(pawn):
    raise NotImplementedError("Client-Weg laut Vorab-Test eintragen")


def pickup(pawn, item_actor):
    item_actor.call_method("TryInteract_BPI", (pawn,))   # Parameter laut BP_Item-Abzug


def pickup_client(pawn, item_actor):
    raise NotImplementedError("Client-Weg laut Vorab-Test eintragen")


def take_all(pawn, container_actor):
    raise NotImplementedError("laut BP_LootContainer-Abzug eintragen")
```

Am Ende des Tasks darf **kein** `NotImplementedError`, keine Stelle `Vector(0.0, 0.0, …)` und kein leerer `LANDING_FN` mehr in der Datei stehen. Prüfung:

Run: `grep -n "NotImplementedError\|Vector(0.0,\|LANDING_FN = \"\"" Tools/archiv-altes-ash/weapons_7c_werte.py`
Expected: keine Ausgabe.

- [ ] **Step 5: Ergebnis aufschreiben**

`docs/analysis/waffen-7c-vorabtest.md`: Messwerte je Frage (Modelle, Haltung, Pfeil-Landung A/B/C mit Funktionsnamen, Gegenstand-Variablen von `BP_Item`, Sehnen-Pfeil, Beutebehälter-Modell, Banditen-`LootHandle` heute, Haltbarkeit je Treffer/Schuss, Baum-Werte, Aufrufe) und die Entscheidungen:
- Pfeil-Modell (Annahme 1 bestätigt oder Ersatz), Kampfaxt-Modell und Haltung (Annahme 3).
- Pfeil-Landung: Weg A / B / C (Task 4 Step 3 richtet sich danach).
- Beutebehälter: Sack nötig ja/nein (Task 6 Step 4).
- `BASE_WOODCUTTING > 0` → Kampfaxt-Holzschaden in Task 3 = `-BASE_WOODCUTTING` statt 0.

- [ ] **Step 6: Aufräumen und Commit**

```bash
rm Tools/spike_7c.py
git add Tools/archiv-altes-ash/weapons_7c_werte.py docs/analysis/waffen-7c-vorabtest.md .superpowers/sdd/2026-10-08-eigene-gegenstands-bps/graphs
git commit -m "Paket 7c Task 1: Vorab-Prüfung Waffen und Pfeil – Messwerte, Aufrufe, Entscheidungen"
```

---

### Task 2: Schwert und Kampfaxt als Gegenstands-BPs

**Files:**
- Modify: `Tools/ash_tables/ash_meshes.csv` (6 Zeilen: `Weapon_Sword`, `_Gut`, `_Meister`, `Weapon_Metal_Axe`, `_Gut`, `_Meister`)
- Modify: `Tools/ash_tables/apply_meshes.py:150-160` (Hand-Zeile für neue BP-Gegenstände anlegen)
- Modify: `Tools/item_bps_plan.py` (`HAND` um `Sword`, `BattleAxe`)
- Create (Assets): `/Game/Ash/Items/Sword/BP_AshSword`, `/Game/Ash/Items/BattleAxe/BP_AshBattleAxe`; Symbole `/Game/Ash/UI/Icons/T_AshIcon_Weapon_Sword*`, `T_AshIcon_Weapon_Metal_Axe*`
- Modify (Tabellen): `DT_Items`, `DT_UsableItems`

**Interfaces:**
- Consumes: `SWORD`, `AXE` aus `Tools/archiv-altes-ash/weapons_7c_werte.py`; `_hand`, `setup_item_bps.py`, `check_item_bps.py` (Schritt D).
- Produces: `HAND["Sword"]` (BP `/Game/Ash/Items/Sword/BP_AshSword`, Zeilen `Ash_U_Weapon_Sword`, `_Gut`, `_Meister`), `HAND["BattleAxe"]` (BP `/Game/Ash/Items/BattleAxe/BP_AshBattleAxe`, Zeilen `Ash_U_Weapon_Metal_Axe`, `_Gut`, `_Meister`). Banditen mit `Weapon_Sword` (Nahkämpfer, Anführer) halten damit `BP_AshSword`.

- [ ] **Step 1: Prüfung zuerst – HAND ergänzen, Teil 1 muss scheitern**

In `Tools/item_bps_plan.py` nach `"WoodenSpear": …`:

```python
    # Paket 7c: Schwert und Kampfaxt (ESRPG-Zeile Weapon_Metal_Axe umgewidmet: Rezept, Qualitätsstufen und Bauplan gibt es schon;
    # das Eisenbeil Tool_MetalHatchet bleibt Werkzeug). Startwerte aus ash_meshes.csv (Griff aus dem Vorab-Test 7c).
    "Sword": _hand("Sword", "Weapon_Sword"),
    "BattleAxe": _hand("BattleAxe", "Weapon_Metal_Axe"),
```

Run: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_item_bps.py --table" --project Ash --timeout 120`
Expected: Abbruch mit `KeyError: 'Weapon_Sword'` (noch keine Zeile in `ash_meshes.csv`) – das ist das erwartete Rot.

- [ ] **Step 2: Zeilen in `ash_meshes.csv`**

Werte aus `Tools/archiv-altes-ash/weapons_7c_werte.py` (`SWORD`, `AXE`) eintragen; Spalten `row,drop,usable,src_usable,rot,offset,scale,stance,note,cls`:

```csv
Weapon_Sword,<SWORD.mesh>,<SWORD.mesh>,Weapon_Sword,<SWORD.rot>,<SWORD.offset>,<SWORD.scale>,,Paket 7c Schwert (Free Fantasy Weapon Sample Pack); Griff im BP_AshSword,
Weapon_Sword_Gut,<SWORD.mesh>,<SWORD.mesh>,Weapon_Sword,<SWORD.rot>,<SWORD.offset>,<SWORD.scale>,,wie Weapon_Sword,
Weapon_Sword_Meister,<SWORD.mesh>,<SWORD.mesh>,Weapon_Sword,<SWORD.rot>,<SWORD.offset>,<SWORD.scale>,,wie Weapon_Sword,
Weapon_Metal_Axe,<AXE.mesh>,<AXE.mesh>,Weapon_Metal_Axe,<AXE.rot>,<AXE.offset>,<AXE.scale>,<AXE.stance>,Paket 7c Kampfaxt (fällt keine Bäume); Griff im BP_AshBattleAxe,
Weapon_Metal_Axe_Gut,<AXE.mesh>,<AXE.mesh>,Weapon_Metal_Axe,<AXE.rot>,<AXE.offset>,<AXE.scale>,<AXE.stance>,wie Weapon_Metal_Axe,
Weapon_Metal_Axe_Meister,<AXE.mesh>,<AXE.mesh>,Weapon_Metal_Axe,<AXE.rot>,<AXE.offset>,<AXE.scale>,<AXE.stance>,wie Weapon_Metal_Axe,
```

(`<…>` = der jeweilige Wert aus der Werte-Datei, ausgeschrieben; Haltung `Polearm` ist schon die der Vorlagezeile – eingetragen wird sie trotzdem, damit `--check` sie prüft.)

- [ ] **Step 3: `apply_meshes.py` legt die Hand-Zeile neuer BP-Gegenstände an**

Heute überspringt das Skript jede `Ash_U_`-Zeile eines BP-Gegenstands – auch wenn es sie noch gar nicht gibt (Ledger Schritt D: „neue HAND-Einträge bekommen keine Ash_U_-Zeile“). Eine Bedingung an der einen Stelle:

```python
        if uname in BP_ROWS and uname in usables.before:
            print(f"ASH apply_meshes {m['row']}: Hand-Modell im BP – Ash_U_-Zeile bleibt")
        elif usables.before.get(uname) != {**u, "---": uname}:
```

(fehlt die Zeile, wird sie einmal als Kopie der Vorlage angelegt; `setup_item_bps.py` stellt sie danach auf den BP um.)

Run: `… Tools/ue_remote.py "G:/Game/Tools/ash_tables/apply_meshes.py --dry" --project Ash --timeout 300` → zeigt 6 Gegenstände und 6 neue Hand-Zeilen; dann ohne `--dry`.
Expected: `ASH apply_meshes: 6 Gegenstände, 6 Hand-Zeilen zu ändern`, `… fertig`.

- [ ] **Step 4: BPs anlegen**

Run: `… Tools/ue_remote.py "G:/Game/Tools/setup_item_bps.py Sword BattleAxe" --project Ash --timeout 300`
Expected: `BP_AshSword angelegt (Kind von BP_UsableItem_Base)`, `BP_AshBattleAxe angelegt …`, `DT_UsableItems: 6 Zeilen gesetzt, Sicherung …`.

- [ ] **Step 5: Teil 1 grün, `apply_meshes --check` grün**

Run: `… check_item_bps.py --table` und `… apply_meshes.py --check`
Expected: `ASH-ITEMBPCHECK PASSED (nur Teil 1 + 3)`; `ASH-MESHCHECK PASSED (0 Fehler, …)`.

- [ ] **Step 6: Symbole**

Run: `… Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/render_icons.py Weapon_Sword,Weapon_Sword_Gut,Weapon_Sword_Meister,Weapon_Metal_Axe,Weapon_Metal_Axe_Gut,Weapon_Metal_Axe_Meister" --project Ash --timeout 900`, danach `… apply_icons.py`, dann `bash Tools/run_check.sh Tools/archiv-altes-ash/check_icons.py ASH-ICONCHECK`.
Expected: 6 Symbole importiert; `ASH-ICONCHECK PASSED`.

- [ ] **Step 7: Doku + Commit**

`docs/reference/esrpg-lehren.md`: „<Baudatum JJJJ-MM-TT> | DT_Items, DT_UsableItems | Weapon_Sword(+_Gut/_Meister), Weapon_Metal_Axe(+…): Modelle Weapon_Pack, Hand-Zeilen Ash_U_* → BP_AshSword / BP_AshBattleAxe, Symbole T_AshIcon_* | Paket 7c Task 2“.

```bash
git add Tools/ash_tables/ash_meshes.csv Tools/ash_tables/apply_meshes.py Tools/item_bps_plan.py docs/reference/esrpg-lehren.md \
  Ash/Content/Ash/Items/Sword Ash/Content/Ash/Items/BattleAxe Ash/Content/Ash/UI/Icons/T_AshIcon_Weapon_Sword* Ash/Content/Ash/UI/Icons/T_AshIcon_Weapon_Metal_Axe* \
  Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_Items.uasset Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems.uasset \
  Tools/ash_tables/backup/DT_Items_Meshes_*.csv Tools/ash_tables/backup/DT_UsableItems_*.csv
git commit -m "Paket 7c Task 2: Schwert und Kampfaxt als Gegenstands-BPs (BP_AshSword, BP_AshBattleAxe)"
```

---

### Task 3: Kampfaxt-Werte und Nahkampf-Prüfung

**Files:**
- Create: `Tools/ash_tables/ash_weapons.csv`
- Create: `Tools/ash_tables/apply_weapons.py`
- Modify: `Tools/ash_tables/apply_quality.py` (optionale Rezept-Auswahl als Argument)
- Create: `Tools/archiv-altes-ash/check_weapons.py` (Gerüst, Teile `tabelle` und `nahkampf`)
- Modify (Tabelle): `DT_Items` (`Weapon_Metal_Axe`, `_Gut`, `_Meister`)

**Interfaces:**
- Consumes: `weapons_7c_werte.py` (`swing`, `health`, `tree_health`, `SPOT_*`, `TREE_BP`, `DUMMY_LABEL`, `DUR_PER_HIT`, `BASE_WOODCUTTING`), `HAND` (Task 2).
- Produces: `check_weapons.py` mit Gerüst `PARTS = {Teilname: [(Sekunde, Funktion), …]}`, Helfern `err`, `worlds`, `host_pc`, `host_pawn`, `part`, `give`, `count`, `hotbar`, `slot_rows`, `equip`, `durability`, `labeled`, `two_players` (bool je Teil); Tag `ASH-WEAPONCHECK`. `apply_weapons.py` liest `ash_weapons.csv` (`row,damage,woodcutting,mining,max_durability`, leere Zelle = unverändert). `apply_quality.py [Rezept,Rezept]`.

- [ ] **Step 1: Prüfgerüst und Teil `tabelle` schreiben**

`Tools/archiv-altes-ash/check_weapons.py`:

```python
# Prüfung Paket 7c Waffen und Pfeil (Plan docs/superpowers/plans/2026-10-10-paket-7c-waffen-pfeil.md). Wächst mit den Tasks.
# Aufruf: Tools/run_check.sh "Tools/archiv-altes-ash/check_weapons.py <Teil>" ASH-WEAPONCHECK   (Editor offen, L_AshTests geladen, kein Play)
#   tabelle  (ohne Play): Kampfaxt-Werte in allen drei Stufen (Schaden 24/28,8/33,6, Holz-/Erzschaden 0), Speer ohne Wurf-Fähigkeit,
#            Rezepte und Freischalt-Stufen der fünf Waffen-Rezepte
#   nahkampf (1 Spieler): Schwert und Kampfaxt treffen die Puppe, Kampfaxt mehr; je Treffer sinkt die Haltbarkeit; Kampfaxt am Baum
#            kein Schaden, Eisenbeil schon; Bandit hält BP_AshSword ohne ESRPG-Modell
#   pfeil    (1 Spieler, Task 4) · werkbank (1 Spieler, Task 5) · beute (1 Spieler, Task 6) · koop (2 Spieler, Task 7)
import csv, io, json, re, sys, unreal
TAG = "ASH-WEAPONCHECK"
PART = (sys.argv[1:] or ["tabelle"])[0]
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: L_AshTests nicht geladen – Karte nicht aus dem Skript wechseln (ungespeicherte Arbeit von S7even)")
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read())
exec(open("G:/Game/Tools/archiv-altes-ash/weapons_7c_werte.py", encoding="utf-8").read())
st = {"t": 0.0, "i": 0, "errs": [], "m": {}}
PARTS = {}          # Teilname -> [(Sekunde nach Play-Start, Funktion | None = Ende)], jeder Task trägt seinen Teil ein


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def table(name):
    dt = unreal.load_asset(DT + name)
    return {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}


def attrs(cell):
    return {t: float(v) for t, v in re.findall(r'TagName="EasyRPG\.Attributes\.Base\.(\w+)"\),Value=([-\d.]+)', cell)}


# ---------------------------------------------------------------- Teil tabelle (ohne Play)
def tabelle():
    it = table("DT_Items")
    for row, dmg in (("Weapon_Metal_Axe", 24.0), ("Weapon_Metal_Axe_Gut", 28.8), ("Weapon_Metal_Axe_Meister", 33.6)):
        a = attrs(it[row]["EquipmentAttributes"])
        print(f"{TAG} {row}: {a}")
        if abs(a.get("Damage", 0) - dmg) > 0.05:
            err(f"{row}: Schaden {a.get('Damage')} statt {dmg}")
        if a.get("WoodcuttingDamage", 0) + BASE_WOODCUTTING > 0.001 or a.get("MiningDamage", 0) > 0.001:
            err(f"{row}: Holz-/Erzschaden {a.get('WoodcuttingDamage')}/{a.get('MiningDamage')} – Kampfaxt darf nicht fällen")
        if "Tool.Hatchet" in it[row]["ItemTags"]:
            err(f"{row}: trägt das Werkzeug-Kennzeichen Tool.Hatchet")
    for row in ("Weapon_WoodenSpear", "Weapon_WoodenSpear_Gut", "Weapon_WoodenSpear_Meister"):
        if '("Ability"' in it[row]["Handles"]:
            err(f"{row}: hat eine Fähigkeit (Werfen) – Speer soll nur stechen")
    info = {r["Row"]: r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_recipe_info.csv", encoding="utf-8"))}
    want = {"Workbench_Sword": ("Beruf", "Schmieden", "3"), "Weapon_Metal_Axe": ("Beruf", "Schmieden", "4"),
            "Weapon_Bow": ("Beruf", "Holz", "2"), "Character_WoodenSpear": ("Start", "Holz", "1"), "Ammo_Arrow": ("Start", "Holz", "1")}
    bp = table("DT_Blueprints")
    for rec, (u, p, lvl) in want.items():
        r = info.get(rec)
        if not r or (r["Unlock"], r["Profession"], r["ProfessionLevel"]) != (u, p, lvl):
            err(f"Rezept {rec}: Freischaltung {r and (r['Unlock'], r['Profession'], r['ProfessionLevel'])} statt {(u, p, lvl)}")
        if rec not in bp:
            err(f"Rezept {rec} fehlt in DT_Blueprints")
    print(f"{TAG} Teil tabelle geprüft")
```

und am Dateiende der Ablauf (Teil `tabelle` ohne Play, alle anderen mit Play):

```python
# ---------------------------------------------------------------- Ablauf
TWO = {"koop"}      # Teile mit zwei Spielern (nur zum Paket-Abschluss)
if PART == "tabelle":
    tabelle()
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} Teil tabelle ({len(st['errs'])} Fehler)")
else:
    STEPS = PARTS[PART]
    cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
    SEC = ("Editor", "LevelEditor", "PlayIn")
    before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2 if PART in TWO else 1})))
    SPAWNED = list(PREPARE.get(PART, lambda: [])())     # Prüf-Hilfsobjekte in der Editor-Welt (Prüfwand), nach dem Play entfernt

    def tick(dt):
        st["t"] += dt
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                for a in SPAWNED:
                    eas.destroy_actor(a)
                cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
                print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} Teil {PART} ({len(st['errs'])} Fehler)")
            return
        when, fn = STEPS[st["i"]]
        if st["t"] < when:
            return
        st["i"] += 1
        try:
            fn() if fn else les.editor_request_end_play()
        except Exception as e:
            err(f"Ausnahme {e}")
            st["i"] = len(STEPS)
            les.editor_request_end_play()

    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} Play gestartet Teil {PART} ({'2 Spieler' if PART in TWO else '1 Spieler'})")
```

(`PREPARE` und `NAHKAMPF` stehen über dem Ablauf; beide kommen in Step 5. Spätere Tasks ergänzen `PREPARE[...]` und `PARTS[...]`, nie neu zuweisen.)

- [ ] **Step 2: Teil `tabelle` laufen lassen – muss scheitern**

Run: `… Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_weapons.py tabelle" --project Ash --timeout 120`
Expected: `FEHLER Weapon_Metal_Axe: Schaden 50.0 statt 24.0` und `… Holz-/Erzschaden 25.0/5.0 – Kampfaxt darf nicht fällen` (ebenso `_Gut`/`_Meister`), `FAILED Teil tabelle`.

- [ ] **Step 3: `ash_weapons.csv` + `apply_weapons.py` + Auswahl in `apply_quality.py`**

`Tools/ash_tables/ash_weapons.csv` (Holzschaden laut Vorab-Test: 0, oder `-BASE_WOODCUTTING`, wenn der Spieler einen Grundwert hat):

```csv
row,damage,woodcutting,mining,max_durability,note
Weapon_Metal_Axe,24,0,0,,Kampfaxt (S7even 10.10.): mehr Schaden als das Schwert (18), fällt keine Bäume; Eisenbeil Tool_MetalHatchet bleibt Werkzeug
```

`Tools/ash_tables/apply_weapons.py`:

```python
# Paket 7c: Kampfwerte einzelner Waffen aus ash_weapons.csv in DT_Items (Schaden, Holz-/Erzschaden, Haltbarkeit; leere Zelle =
# unverändert). Nur die genannten Zeilen; Sicherung backup/DT_Items_Weapons_<Zeit>.csv; Table.commit prüft die übrigen Zeilen.
# Danach apply_quality.py <Rezept> für die Stufen gut/meisterhaft. Aufruf: ue_remote.py G:/Game/Tools/ash_tables/apply_weapons.py
import csv
import os
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_weapons: Play läuft")
COLS = {"damage": "Damage", "woodcutting": "WoodcuttingDamage", "mining": "MiningDamage"}


def set_attr(cell, tag, value):
    key = f'TagName="EasyRPG.Attributes.Base.{tag}"),Value='
    if key not in cell:
        raise RuntimeError(f"ASH apply_weapons: {tag} fehlt in der Zeile – nur vorhandene Werte werden gesetzt")
    head, tail = cell.split(key, 1)
    num = tail.split(")")[0]
    return head + key + f"{float(value):.6f}" + tail[len(num):]


items = Table("DT_Items")
changed = []
for w in read_source("ash_weapons.csv"):
    row = dict(items.rows[w["row"]])
    for col, tag in COLS.items():
        if w.get(col, "") != "":
            row["EquipmentAttributes"] = set_attr(row["EquipmentAttributes"], tag, w[col])
    if w.get("max_durability"):
        row["MaxDurability"] = f"{float(w['max_durability']):.6f}"
    if row != items.before[w["row"]]:
        items.upsert(w["row"], row)
        changed.append(w["row"])
if changed:
    os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
    path = os.path.join(HERE, "backup", f"DT_Items_Weapons_{time.strftime('%Y%m%d_%H%M%S')}.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=items.header, lineterminator="\n")
        wr.writeheader()
        wr.writerows(items.before[k] for k in changed)
    items.commit()
print(f"ASH apply_weapons: {len(changed)} Zeilen geändert {changed}")
```

`Tools/ash_tables/apply_quality.py` – nur genannte Rezepte (heute läuft immer alles, das würde Symbole/Hand-Zeilen der anderen Stufen-Gegenstände auf den Stand der einfachen Zeile zurücksetzen):

```python
import sys
ONLY = set(sys.argv[1].split(",")) if len(sys.argv) > 1 and sys.argv[1] else set()
...
for q in csv.DictReader(open(os.path.join(HERE, "ash_quality.csv"), encoding="utf-8")):
    if ONLY and q["recipe"] not in ONLY:
        continue
```

Danach die Stufen-Zeilen der Axt neu ableiten und ihre Hand-Zeilen/Symbole wiederherstellen (apply_quality kopiert die einfache Zeile mit deren Handle und Symbol):

Run (nacheinander): `… apply_weapons.py`, `… "apply_quality.py Weapon_Metal_Axe"`, `… apply_meshes.py`, `… apply_icons.py`
Expected: `ASH apply_weapons: 1 Zeilen geändert ['Weapon_Metal_Axe']`, `ASH-QUALITY 2 Rezepte und Gegenstände angelegt`, apply_meshes setzt bei `Weapon_Metal_Axe_Gut/_Meister` das Handle wieder auf `Ash_U_…_Gut/_Meister`.

- [ ] **Step 4: Teil `tabelle` grün, Hand-Zeilen unverändert**

Run: `… check_weapons.py tabelle`, `… check_item_bps.py --table`, `… apply_meshes.py --check`
Expected: alle drei `PASSED`.

- [ ] **Step 5: Teil `nahkampf` (Play, 1 Spieler) schreiben**

Über dem Ablauf in `check_weapons.py` einfügen:

```python
# ---------------------------------------------------------------- Play-Helfer
def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host_pc():
    return unreal.GameplayStatics.get_player_controller(worlds()[0], 0)


def host_pawn():
    return host_pc().get_controlled_pawn()


def part(a, name):
    return next((c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def give(pawn, item, n):
    part(pawn, "AshWater").call_method("DebugGiveItem", (item, n))


def count(pawn, item):
    return part(pawn, "AshWater").call_method("DebugCountItem", (item,))


def manager(pc):
    return [c for c in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in c.get_class().get_name()][0]


def hotbar(pc):
    return manager(pc).get_editor_property("PlayerHotbar")


def slot_rows(c, n=40):
    out = []
    for k in range(n):
        try:
            m = re.search(r'RowName="([^"]*)"', c.call_method("GetItem", (k,)).export_text())
        except Exception:
            break
        out.append(m.group(1) if m and m.group(1) != "None" else "")
    return out


def equip(pc, item):
    """Gegenstand aus dem Inventar in die Schnellleiste legen und den Platz wählen (Muster check_item_bps.py); gibt den Platz zurück"""
    inv, hb = pc.call_method("GetInventoryContainer_BPI"), hotbar(pc)
    rows = slot_rows(inv)
    if item not in slot_rows(hb, 12) and item in rows:
        hb.call_method("TryAddItemFromContainer", (inv, rows.index(item), True))
    hrows = slot_rows(hb, 12)
    if item not in hrows:
        raise RuntimeError(f"{item} nicht in der Schnellleiste ({hrows})")
    manager(pc).call_method("TryToSelectHotbarSlot_Server", (hrows.index(item),))
    return hrows.index(item)


def durability(container, slot):
    m = re.search(r'Durability=([-\d.]+)', container.call_method("GetItem", (slot,)).export_text())
    return float(m.group(1)) if m else None


def labeled(world, label):
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor) if a.get_actor_label() == label), None)


# ---------------------------------------------------------------- Teil nahkampf (1 Spieler)
def nk_give():
    pawn = host_pawn()
    for it in ("Weapon_Sword", "Weapon_Metal_Axe", "Tool_MetalHatchet"):
        give(pawn, it, 1)


TREE_LABEL = "AshPruefBaum_7c"


def tree():
    # Prüfbaum vor dem Play in die Editor-Welt (Foliage-Bäume haben kein Label), nach dem Play entfernt; nie gespeichert
    a = eas.spawn_actor_from_class(unreal.load_asset(TREE_BP).generated_class(), SPOT_TREE, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(TREE_LABEL)
    return [a]


PREPARE = {"nahkampf": tree}


def life(label):
    a = labeled(worlds()[0], label)
    return tree_health(a) if label == TREE_LABEL else health(a)


def nk_hit(item, label, key, n=1):
    def f():
        pc, pawn = host_pc(), host_pawn()
        target = labeled(worlds()[0], label)
        slot = equip(pc, item)
        pawn.set_actor_location(target.get_actor_location() + unreal.Vector(-120.0, 0.0, 0.0), False, True)
        st["m"][key] = (life(label), durability(hotbar(pc), slot), slot)
        for _ in range(n):
            swing(pawn, target.get_actor_location())
    return f


def nk_read(item, label, key, n=1):
    def f():
        pc = host_pc()
        h0, d0, slot = st["m"][key]
        h1, d1 = life(label), durability(hotbar(pc), slot)
        st["m"][key + "_dmg"] = h0 - h1
        print(f"{TAG} {item} → {label}: Leben {h0:.1f} → {h1:.1f}, Haltbarkeit {d0} → {d1}")
        if label == DUMMY_LABEL:
            if h1 >= h0:
                err(f"{item}: kein Schaden an der Puppe")
            if d0 is None or d1 is None or abs((d0 - d1) - DUR_PER_HIT * n) > 0.01:
                err(f"{item}: Haltbarkeit {d0} → {d1}, erwartet −{DUR_PER_HIT * n}")
        elif item == "Weapon_Metal_Axe" and h1 < h0:
            err(f"Kampfaxt hat den Baum beschädigt ({h0} → {h1}) – soll keine Bäume fällen")
        elif item == "Tool_MetalHatchet" and h1 >= h0:
            err("Eisenbeil hat den Baum nicht getroffen – Prüfstelle oder Hieb falsch (Gegenprobe)")
    return f


def nk_compare():
    s, a = st["m"].get("sw_dmg", 0), st["m"].get("ax_dmg", 0)
    print(f"{TAG} Schaden je Hieb: Schwert {s:.1f}, Kampfaxt {a:.1f}")
    if a <= s:
        err(f"Kampfaxt ({a:.1f}) trifft nicht stärker als das Schwert ({s:.1f})")


def nk_bandit_sword():
    cls = unreal.load_asset("/Game/Ash/Items/Sword/BP_AshSword").generated_class()
    b = labeled(worlds()[0], "Kampf_Bandit_A")
    held = [x for x in b.get_attached_actors() if x.get_class() == cls]
    if not held:
        err(f"Kampf_Bandit_A hält kein BP_AshSword (angehängt: {[x.get_class().get_name() for x in b.get_attached_actors()]})")
        return
    ms = [c.static_mesh.get_path_name() for c in held[0].get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and c.is_visible()]
    if not ms or any("/EasySurvivalRPG/" in m for m in ms):
        err(f"Bandit-Schwert zeigt {ms}")


NAHKAMPF = [(8.0, nk_give), (8.5, nk_bandit_sword),
            (9.0, nk_hit("Weapon_Sword", DUMMY_LABEL, "sw")), (10.5, nk_read("Weapon_Sword", DUMMY_LABEL, "sw")),
            (11.0, nk_hit("Weapon_Metal_Axe", DUMMY_LABEL, "ax")), (12.5, nk_read("Weapon_Metal_Axe", DUMMY_LABEL, "ax")),
            (13.0, nk_compare),
            (13.5, nk_hit("Weapon_Metal_Axe", TREE_LABEL, "axt", 3)), (15.0, nk_read("Weapon_Metal_Axe", TREE_LABEL, "axt", 3)),
            (15.5, nk_hit("Tool_MetalHatchet", TREE_LABEL, "beil")), (17.0, nk_read("Tool_MetalHatchet", TREE_LABEL, "beil")),
            (17.5, None)]
PARTS["nahkampf"] = NAHKAMPF
```

Hinweis: Der Hieb zielt auf die Actor-Mitte; liegt die Baum-Kollision tiefer (Stamm-Mitte), statt `target.get_actor_location()` den Punkt 100 cm über dem Fuß nehmen (Vorab-Test Step 3.6 zeigt, welcher trifft). Die Testpuppen stehen fern der Banditen (`check_bandits.py`), es stört also kein Bandit.

- [ ] **Step 6: Teil `nahkampf` laufen lassen**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_weapons.py nahkampf" ASH-WEAPONCHECK`
Expected: `ASH-WEAPONCHECK PASSED Teil nahkampf (0 Fehler)` mit Ausgabe „Schaden je Hieb: Schwert ≈ x, Kampfaxt ≈ x·24/18“. Rot-Gegenprobe: vor Step 3 hätte die Axt den Baum beschädigt (im Vorab-Test mit 25 Holzschaden gemessen – im Ledger festhalten).

- [ ] **Step 7: Doku + Commit**

`docs/reference/esrpg-lehren.md`: „DT_Items Weapon_Metal_Axe(+Stufen): Schaden 24, Holz-/Erzschaden 0 (Kampfaxt) – ash_weapons.csv/apply_weapons.py“.

```bash
git add Tools/ash_tables/ash_weapons.csv Tools/ash_tables/apply_weapons.py Tools/ash_tables/apply_quality.py Tools/archiv-altes-ash/check_weapons.py docs/reference/esrpg-lehren.md \
  Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_Items.uasset Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints.uasset \
  Tools/ash_tables/backup/DT_Items_Weapons_*.csv
git commit -m "Paket 7c Task 3: Kampfaxt-Werte (Schaden 24, fällt keine Bäume), Prüfung tabelle + nahkampf"
```

---

### Task 4: Pfeil – Modell, steckt, lässt sich aufsammeln, ein Teil bricht

**Files:**
- Create: `Tools/archiv-altes-ash/setup_arrow.py` (legt die drei BPs an, setzt Modelle, `DT_Projectiles`-Zeile, Sehnen-Pfeil)
- Create: `Tools/archiv-altes-ash/add_arrow.mjs` (Logik in den BPs, MCP-DSL)
- Modify: `Tools/ash_tables/ash_meshes.csv` (Zeile `Ammo_Arrow`: Modell am Boden)
- Modify: `Tools/archiv-altes-ash/check_weapons.py` (Teil `pfeil`, Prüfwand in `PREPARE`)
- Create (Assets): `/Game/Ash/Items/Arrow/BP_AshArrowProjectile` (Kind von `BP_Projectile_Arrow`), `/Game/Ash/Items/Arrow/BP_AshArrowItem` (Kind von `BP_Item`), `/Game/Ash/Items/Arrow/BP_AshArrowBroken` (Kind von `Actor`); Symbol `T_AshIcon_Ammo_Arrow`
- Modify (Tabellen): `DT_Projectiles` (`Ammo_Bow_Arrow`), `DT_Items` (`Ammo_Arrow`)

**Interfaces:**
- Consumes: `ARROW`, `NOCK`, `LANDING`, `LANDING_FN`, `SPOT_PLAYER`, `SPOT_WALL`, `DUR_PER_SHOT`, `charge`, `release`, `pickup` aus `weapons_7c_werte.py`; Helfer aus `check_weapons.py` (Task 3).
- Produces:
  - `BP_AshArrowProjectile`: Variablen `BreakChanceWorld` (float, 0.25), `BreakChanceCharacter` (float, 0.5); Funktion `AshArrowLanded(Hit: HitResult)` (nur Server).
  - `BP_AshArrowItem`: `AshStuck` (bool, repliziert mit RepNotify `OnRep_AshStuck`, „Expose on Spawn“), `StuckLifetime` (float, 600).
  - `BP_AshArrowBroken`: repliziert, Lebensdauer 30 s, Bauteil `AshMesh` (Modell `ARROW.broken[0]` oder `[1]`).
  - `DT_Projectiles.Ammo_Bow_Arrow`: `ProjectileClass` = `BP_AshArrowProjectile`, `StaticMesh`/`CollisionMesh` = `ARROW.mesh`, `RelativeRotation` = `ARROW.rot`.

- [ ] **Step 1: Prüfung zuerst – Teil `pfeil` schreiben**

In `check_weapons.py`:

```python
# ---------------------------------------------------------------- Teil pfeil (1 Spieler)
# 20 Schüsse auf die Prüfwand: jeder Pfeil endet als steckender Pfeil-Gegenstand ODER als Bruchstück (zusammen 20), Bruch 1–11 von 20
# (Annahme 25 %), steckende Pfeile bewegen sich 3 s nicht (Physik aus), liegen an der Wand mit der Spitze voran, zeigen das Ash-Modell;
# 20 Pfeile weniger im Inventar, Bogen-Haltbarkeit −20·DUR_PER_SHOT; Aufheben gibt +1 Pfeil und entfernt ihn; Schuss auf die Puppe
# lässt nichts schweben; ein aus dem Inventar fallen gelassener Pfeil fällt zu Boden (normale Physik).
ARROW_ITEM = "/Game/Ash/Items/Arrow/BP_AshArrowItem"
ARROW_BROKEN = "/Game/Ash/Items/Arrow/BP_AshArrowBroken"
N_SHOTS = 20


def actors(world, path):
    return list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.load_asset(path).generated_class()))


def wall():
    # Prüfwand vor dem Play in die Editor-Welt (Kollision wie eine Holzwand), nach dem Play entfernt; nie gespeichert
    cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    a = eas.spawn_actor_from_object(cube, SPOT_WALL, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_scale3d(unreal.Vector(4.0, 0.5, 3.0))
    a.set_actor_label("AshPruefWand_7c")
    return [a]


def pf_start():
    pc, pawn = host_pc(), host_pawn()
    give(pawn, "Weapon_Bow", 1)
    give(pawn, "Ammo_Arrow", N_SHOTS + 2)
    st["m"]["bow_slot"] = equip(pc, "Weapon_Bow")
    pawn.set_actor_location(SPOT_PLAYER, False, True)
    pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(SPOT_PLAYER, SPOT_WALL))
    st["m"]["a0"] = count(pawn, "Ammo_Arrow")
    st["m"]["d0"] = durability(hotbar(pc), st["m"]["bow_slot"])
    st["m"]["seen"] = {}


def pf_charge():
    charge(host_pawn())


def pf_release():
    release(host_pawn())


def pf_watch():
    # jedes Bild: Lage aller steckenden Pfeile merken (für „bewegt sich nicht“)
    for a in actors(worlds()[0], ARROW_ITEM):
        st["m"]["seen"].setdefault(a.get_name(), []).append((st["t"], a.get_actor_location(), a.get_actor_rotation()))


def pf_check():
    w, pc, pawn = worlds()[0], host_pc(), host_pawn()
    items, broken = actors(w, ARROW_ITEM), actors(w, ARROW_BROKEN)
    print(f"{TAG} {N_SHOTS} Schüsse: {len(items)} stecken, {len(broken)} gebrochen")
    if len(items) + len(broken) != N_SHOTS:
        err(f"{len(items)} steckende + {len(broken)} gebrochene Pfeile, erwartet zusammen {N_SHOTS}")
    # ponytail: Zufall ohne festen Startwert – Grenze 1–11 von 20 bei 25 % hat ca. 0,4 % Fehlalarm; fester Startwert, wenn das stört
    if not 1 <= len(broken) <= 11:
        err(f"Bruch {len(broken)} von {N_SHOTS}, erwartet 1–11 (Annahme 25 %)")
    for a in items:
        track = st["m"]["seen"].get(a.get_name(), [])
        moved = max(((p - track[0][1]).length() for _, p, _ in track), default=0.0)
        ms = [c.static_mesh.get_path_name().split(".")[0] for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and c.is_visible()]
        if moved > 2.0:
            err(f"{a.get_name()}: steckender Pfeil bewegt sich ({moved:.1f} cm)")
        if ARROW["mesh"] not in ms:
            err(f"{a.get_name()}: Modell {ms} statt {ARROW['mesh'].split('/')[-1]}")
        if abs(a.get_actor_location().y - SPOT_WALL.y) > ARROW["length"] + 30:
            err(f"{a.get_name()}: liegt nicht an der Wand ({a.get_actor_location()})")
    a1, d1 = count(pawn, "Ammo_Arrow"), durability(hotbar(pc), st["m"]["bow_slot"])
    print(f"{TAG} Pfeile im Inventar {st['m']['a0']} → {a1}, Bogen-Haltbarkeit {st['m']['d0']} → {d1}")
    if st["m"]["a0"] - a1 != N_SHOTS:
        err(f"{st['m']['a0'] - a1} Pfeile verbraucht, erwartet {N_SHOTS}")
    if st["m"]["d0"] is None or d1 is None or abs((st["m"]["d0"] - d1) - DUR_PER_SHOT * N_SHOTS) > 0.01:
        err(f"Bogen-Haltbarkeit {st['m']['d0']} → {d1}, erwartet −{DUR_PER_SHOT * N_SHOTS}")
    if items:
        st["m"]["pick"] = (items[0].get_name(), count(pawn, "Ammo_Arrow"))
        pickup(pawn, items[0])


def pf_pick_check():
    w, pawn = worlds()[0], host_pawn()
    name, c0 = st["m"]["pick"]
    if any(a.get_name() == name for a in actors(w, ARROW_ITEM)):
        err("aufgehobener Pfeil liegt noch da")
    if count(pawn, "Ammo_Arrow") != c0 + 1:
        err(f"Aufheben: Pfeile {c0} → {count(pawn, 'Ammo_Arrow')}, erwartet +1")


def pf_figure():
    pc = host_pc()
    st["m"]["n_before"] = len(actors(worlds()[0], ARROW_ITEM)) + len(actors(worlds()[0], ARROW_BROKEN))
    pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(SPOT_PLAYER, labeled(worlds()[0], DUMMY_LABEL).get_actor_location()))


def pf_figure_check():
    w = worlds()[0]
    dummy = labeled(w, DUMMY_LABEL)
    floor = dummy.get_actor_location().z - 90.0     # Puppe steht auf dem Boden des Kampf-Raums (Kapsel-Mitte ≈ 90 cm)
    new = [a for a in actors(w, ARROW_ITEM) if (a.get_actor_location() - dummy.get_actor_location()).length() < 300]
    for a in new:
        if a.get_actor_location().z > floor + 40:
            err(f"Pfeil aus der Puppe schwebt bei z {a.get_actor_location().z - floor:.0f} cm über dem Boden")
    if len(actors(w, ARROW_ITEM)) + len(actors(w, ARROW_BROKEN)) != st["m"]["n_before"] + 1:
        err("Schuss auf die Puppe: weder steckender/fallender Pfeil noch Bruchstück entstanden (oder mehrere)")


def pf_drop():
    # Pfeil aus dem Inventar fallen lassen: normaler Gegenstand (ESRPG-Klasse aus DT_Items), fällt zu Boden
    pawn = host_pawn()
    pawn.set_actor_location(SPOT_PLAYER + unreal.Vector(300.0, 0.0, 0.0), False, True)
    part(pawn, "AshWater").call_method("DebugDropItem", ("Ammo_Arrow", 1))
    st["m"]["drop_t"] = st["t"]


def pf_drop_check():
    w = worlds()[0]
    stuck = [a for a in actors(w, ARROW_ITEM) if (a.get_actor_location() - (SPOT_PLAYER + unreal.Vector(300.0, 0.0, 0.0))).length() < 250]
    if stuck:
        err("fallen gelassener Pfeil ist ein steckender Pfeil (BP_AshArrowItem) – soll ein normaler Gegenstand sein")


PREPARE["pfeil"] = wall
PFEIL = [(8.0, pf_start)]
t = 9.0
for k in range(N_SHOTS):
    PFEIL += [(t, pf_charge), (t + 1.3, pf_release)]
    t += 2.2
PFEIL += [(t + 0.1 * k, pf_watch) for k in range(30)]      # 3 s beobachten
t += 3.2
PFEIL += [(t, pf_check), (t + 1.0, pf_pick_check), (t + 1.2, pf_figure), (t + 1.5, pf_charge), (t + 2.8, pf_release),
          (t + 6.0, pf_figure_check), (t + 6.2, pf_drop), (t + 8.5, pf_drop_check), (t + 9.0, None)]
```

und `PARTS["pfeil"] = PFEIL`. `DebugDropItem(Zeile, Menge)` gibt es noch nicht an `AC_AshWater` → in Step 4 mit anlegen (Server: ESRPG-Fallenlassen aus dem Inventar, Muster `DebugGiveItem`). Falls `pf_watch` zwischen den Schüssen zu selten läuft: die 30 Beobachtungen genügen, weil Pfeile auch während der letzten 3 s liegen bleiben müssen.

- [ ] **Step 2: Teil `pfeil` laufen lassen – muss scheitern**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_weapons.py pfeil" ASH-WEAPONCHECK`
Expected: `FEHLER 0 steckende + 0 gebrochene Pfeile, erwartet zusammen 20` (es gibt die Klassen noch nicht → Ausnahme „load_asset … None“ zählt ebenso als Rot), `FAILED Teil pfeil`.

- [ ] **Step 3: BPs und Tabellen – `Tools/archiv-altes-ash/setup_arrow.py`**

```python
# Paket 7c Task 4: Pfeil. Legt in /Game/Ash/Items/Arrow drei BPs an (fehlende nur), setzt Modelle und die Geschoss-Zeile.
#   BP_AshArrowProjectile – Kind von ESRPG BP_Projectile_Arrow; Logik (Bruch oder Stecken) aus Tools/archiv-altes-ash/add_arrow.mjs
#   BP_AshArrowItem       – Kind von ESRPG BP_Item; steckender, aufsammelbarer Pfeil (Physik aus, wenn AshStuck)
#   BP_AshArrowBroken     – Bruchstück (nur Anblick), repliziert, 30 s Lebensdauer
# DT_Projectiles.Ammo_Bow_Arrow: Klasse = BP_AshArrowProjectile, Modell im Flug = ARROW.mesh (Sicherung, übrige Zeilen geprüft).
# Sehnen-Pfeil (NOCK aus dem Vorab-Test): Modell des Bauteils im Kind-BP auf ARROW.mesh.
# Aufruf: ue_remote.py G:/Game/Tools/archiv-altes-ash/setup_arrow.py --timeout 300   (Editor offen, kein Play)
import unreal
TAG = "ASH-ARROW"
exec(open("G:/Game/Tools/archiv-altes-ash/weapons_7c_werte.py", encoding="utf-8").read())
src = open("G:/Game/Tools/setup_item_bps.py", encoding="utf-8").read()
exec(src.split("ut_changes = {}")[0])            # Helfer: make_bp, comps_of, own, set_rows, STAMP, eal, sds, sdl (und Play-Prüfung)
E = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects"
D = "/Game/Ash/Items/Arrow"


def mesh_cell(path):
    return f"/Script/Engine.StaticMesh'{path}.{path.split('/')[-1]}'"


proj, _ = make_bp(f"{D}/BP_AshArrowProjectile", f"{E}/Projectiles/Presets/BP_Projectile_Arrow")
item, _ = make_bp(f"{D}/BP_AshArrowItem", f"{E}/Items/BP_Item")
if not eal.does_asset_exist(f"{D}/BP_AshArrowBroken"):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.Actor)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshArrowBroken", D, None, f)
broken = unreal.load_asset(f"{D}/BP_AshArrowBroken")
comps = comps_of(broken)
if "AshMesh" not in comps:
    h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=sds.k2_gather_subobject_data_for_blueprint(broken)[0],
                                                                 new_class=unreal.StaticMeshComponent, blueprint_context=broken))
    sds.rename_subobject(h, unreal.Text("AshMesh"))
    comps = comps_of(broken)
m = own(broken, comps, "AshMesh")
m.set_editor_property("static_mesh", unreal.load_asset(ARROW["broken"][0]))
m.set_editor_property("relative_rotation", unreal.Rotator(**ARROW["rot"]))
m.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
cdo = unreal.get_default_object(broken.generated_class())
cdo.set_editor_property("replicates", True)
cdo.set_editor_property("initial_life_span", 30.0)
if NOCK:
    nb = unreal.load_asset(NOCK["bp"])
    own(nb, comps_of(nb), NOCK["component"]).set_editor_property("static_mesh", unreal.load_asset(ARROW["mesh"]))
    unreal.BlueprintEditorLibrary.compile_blueprint(nb)
    eal.save_loaded_asset(nb, only_if_is_dirty=False)
for bp in (proj, item, broken):
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {bp.get_name()} gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}")
q = ARROW["rot"]
set_rows("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Projectiles", {"Ammo_Bow_Arrow": {
    "ProjectileClass": f"/Script/Engine.BlueprintGeneratedClass'{D}/BP_AshArrowProjectile.BP_AshArrowProjectile_C'",
    "StaticMesh": mesh_cell(ARROW["mesh"]), "CollisionMesh": mesh_cell(ARROW["mesh"]),
    "RelativeRotation": f"(Pitch={q['pitch']:.6f},Yaw={q['yaw']:.6f},Roll={q['roll']:.6f})"}})
```

`NOCK["bp"]` muss ein Ash-BP sein (`BP_AshBow` oder `BP_AshPlayerCharacter`) – liegt das Bauteil nur im ESRPG-BP, im Kind ändern (`own` bricht sonst ab). Zeile in `ash_meshes.csv` (nur Modell am Boden, keine Hand):

```csv
Ammo_Arrow,<ARROW.mesh>,,,0 0 0,0 0 0,1,,Paket 7c Pfeil am Boden (Brushify); im Flug DT_Projectiles über setup_arrow.py,
```

Run: `… setup_arrow.py`, `… apply_meshes.py`, `… "render_icons.py Ammo_Arrow"`, `… apply_icons.py`
Expected: drei BPs gespeichert, `DT_Projectiles: 1 Zeilen gesetzt`, `Ammo_Arrow: ['StaticMeshes']`, Symbol importiert.

- [ ] **Step 4: Logik – `Tools/archiv-altes-ash/add_arrow.mjs` (MCP-DSL)**

Kopf, `rpc`/`call`/`compile` wie `Tools/archiv-altes-ash/add_bandit.mjs` Zeilen 1–60 übernehmen. Inhalt (Knotennamen vor dem Schreiben mit `search`/`find_nodes` bestätigen, Skill `unreal-mcp`, Gedächtnis „Unreal MCP how-to“: englische Editor-Oberfläche):

1. Variablen anlegen: `BP_AshArrowProjectile.BreakChanceWorld` (float 0.25), `BreakChanceCharacter` (float 0.5); `BP_AshArrowItem.AshStuck` (bool, Replicated mit RepNotify, Instance Editable, Expose on Spawn), `StuckLifetime` (float 600); `AC_AshWater` bekommt `DebugDropItem(Row: Name, Amount: int)` (nur Prüfungen; Server: ESRPG-Weg „aus dem Inventar fallen lassen“, Muster `DebugGiveItem` in `Tools/archiv-altes-ash/add_water.mjs`).
2. `BP_AshArrowProjectile.AshArrowLanded(Hit)`:

```lisp
(fn AshArrowLanded (Hit)
  (Networking|SwitchHasAuthority
    (:Authority
      (bind dir (Math|Vector|Normalize (Utilities|GetVelocity self)))
      (bind ch (Utilities|Casting|CastToCharacter (Collision|BreakHitResult :Hit Hit :HitActor)))
      (bind chance (select (Utilities|IsValid ch) BreakChanceCharacter BreakChanceWorld))
      (bind where (Math|Vector|vector-vector (Collision|BreakHitResult :Hit Hit :ImpactPoint) (Math|Vector|vector*float dir 25.0)))
      (bind rot (Math|Rotator|MakeRotFromX dir))
      (if (<= (Math|Random|RandomFloat) chance)
        (Game|SpawnActorBPAshArrowBroken (Math|Transform|MakeTransform where rot))
        (else
          (Game|SpawnActorBPAshArrowItem (Math|Transform|MakeTransform where rot) :AshStuck (not (Utilities|IsValid ch)))))
      (Utilities|DestroyActor self))))
```

Der neu erzeugte `BP_AshArrowItem` braucht die Gegenstands-Daten von `BP_Item` (Zeile `Ammo_Arrow`, Menge 1) – die „Expose on Spawn“-Pins laut Vorab-Test am Spawn-Knoten mitgeben. `25.0` = wie tief die Spitze steckt (ein Drittel von `ARROW.length` → Wert beim Bau aus der Werte-Datei einsetzen).
3. Einhängen nach `LANDING` aus dem Vorab-Test:
   - **A** (ESRPG erzeugt den Gegenstand in eigener Funktion `LANDING_FN`): diese Funktion im Kind überschreiben, Inhalt nur `(CallFunction|AshArrowLanded <Hit aus den Funktions-Parametern>)`.
   - **B** (ESRPG erzeugt nichts): die Aufprall-Funktion `LANDING_FN` im Kind überschreiben: zuerst `(Parent:<LANDING_FN> …)` (Schaden bleibt ESRPG), danach `AshArrowLanded`.
   - **C** (Schaden und Gegenstand in einer Funktion): ESRPG-Graph von `LANDING_FN` lesen (`read_graph_dsl`), ins Kind kopieren ohne den Gegenstand-Teil, am Ende `AshArrowLanded` (Muster „CheckBlocking (Override, ESRPG-Original + Freund)“ in `add_bandit.mjs`).
4. `BP_AshArrowItem`:

```lisp
(event EventBeginPlay
  (CallFunction|OnRep_AshStuck)
  (Networking|SwitchHasAuthority
    (:Authority
      (if AshStuck (Utilities|SetLifeSpan :self self :InLifespan StuckLifetime))))
  (Parent:EventBeginPlay))
(fn OnRep_AshStuck ()
  (if AshStuck
    (for c (Utilities|GetComponentsByClass :self self :ComponentClass "PrimitiveComponent")
      (Physics|SetSimulatePhysics :self c :bSimulate false))))
```

(ESRPG-`BeginPlay` des `BP_Item` bleibt über den Eltern-Aufruf erhalten; das Modell kommt wie bei jedem Gegenstand aus `DT_Items` „Drop“ = neues Pfeil-Modell.)
5. Alle drei kompilieren mit `warnings_as_errors: false`, Fehlerliste leer; speichern.

Run: `MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_arrow.mjs`
Expected: `kompiliert` für `BP_AshArrowProjectile`, `BP_AshArrowItem`, `BP_AshArrowBroken`, `AC_AshWater`, keine Fehler.

- [ ] **Step 5: Teil `pfeil` grün, Banditen-Pfeile unverändert**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_weapons.py pfeil" ASH-WEAPONCHECK`, dann `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_bandits.py pfeile" ASH-BANDITCHECK`, dann `… check_item_bps.py --table` (Bogen-Skelett-Regel).
Expected: `ASH-WEAPONCHECK PASSED Teil pfeil`, `ASH-BANDITCHECK PASSED`, `ASH-ITEMBPCHECK PASSED (nur Teil 1 + 3)`.

- [ ] **Step 6: Doku + Commit**

`docs/reference/esrpg-lehren.md`: „DT_Projectiles Ammo_Bow_Arrow: Klasse BP_AshArrowProjectile, Modell <Pfeil>“; „DT_Items Ammo_Arrow: Drop-Modell, Symbol“; ggf. Sehnen-Pfeil.

```bash
git add Tools/archiv-altes-ash/setup_arrow.py Tools/archiv-altes-ash/add_arrow.mjs Tools/archiv-altes-ash/check_weapons.py Tools/ash_tables/ash_meshes.csv docs/reference/esrpg-lehren.md \
  Ash/Content/Ash/Items/Arrow Ash/Content/Ash/Systems/Water/AC_AshWater.uasset Ash/Content/Ash/UI/Icons/T_AshIcon_Ammo_Arrow.uasset \
  Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_Projectiles.uasset Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_Items.uasset \
  Tools/ash_tables/backup/DT_Projectiles_ItemBPs_*.csv Tools/ash_tables/backup/DT_Items_Meshes_*.csv
git commit -m "Paket 7c Task 4: Pfeil steckt und lässt sich aufsammeln, 25 % brechen (BP_AshArrowProjectile/Item/Broken)"
```

(Pfad von `AC_AshWater` vorher mit `git status` bestätigen; Sehnen-BP mit aufnehmen, falls `NOCK` gesetzt.)

---

### Task 5: Herstellen, Haltbarkeit und Reparatur an der Werkbank

**Files:**
- Modify: `Tools/archiv-altes-ash/check_weapons.py` (Teil `werkbank`)
- Modify (nur falls rot und die Ursache in Daten liegt): `Tools/ash_tables/ash_recipe_info.csv`, `Tools/ash_tables/apply_crafting_lists.py`-Eingaben

**Interfaces:**
- Consumes: `AC_AshProfessions`-Prüfbefehle `DebugGiveToStation(Station, Zeile, Menge, Haltbarkeit)`, `DebugSetStation(Station)`, `DebugStationCount(Station, Zeile) -> (Menge, Haltbarkeit)`, `DebugStationCraft(Rezept, Menge)`, `LearnRecipe(Rezept)`, `RepairAtStation()`, `LastRepairCost` (alle aus Crafting Stufe 1, genutzt in `check_crafting.py`); Werkbank `/Game/Ash/Items/BP_AshWorkbench` auf `L_AshTests`.
- Produces: Teil `werkbank` (1 Spieler).

- [ ] **Step 1: Teil `werkbank` schreiben**

```python
# ---------------------------------------------------------------- Teil werkbank (1 Spieler)
# Herstellen an der Werkbank (gelernt): Schwert, Kampfaxt mit voller Haltbarkeit; Reparatur = Anteil fehlender Haltbarkeit × halbe
# Herstellkosten, aufgerundet (Crafting-Regel 05.10.): Schwert 57,5/115 → 1 Holz, 2 Eisenbarren; Kampfaxt 90/180 → 2 Holz, 3 Eisenbarren,
# 1 Leinen; Bogen 75/150 → 2 Holz, 3 Leinen; Pfeile (keine Haltbarkeit) → nichts verbraucht.
WORKBENCH = "/Game/Ash/Items/BP_AshWorkbench"


def bench():
    found = list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.load_asset(WORKBENCH).generated_class()))
    return found[0] if found else None


def crafting(actor):
    return next(c for c in actor.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("BP_CraftingComponent"))


def prof():
    return part(host_pawn(), "AshProfessions")


def scount(item):
    return prof().call_method("DebugStationCount", (crafting(bench()), item))


def wb_craft():
    p, cc = prof(), crafting(bench())
    host_pawn().set_actor_location(bench().get_actor_location() + unreal.Vector(-150.0, 0.0, 50.0), False, True)
    for rec in ("Workbench_Sword", "Weapon_Metal_Axe"):
        p.call_method("LearnRecipe", (rec,))
    for it, n in (("Component_Wood", 8), ("Component_IronIngot", 17), ("Ash_Linen", 4)):
        p.call_method("DebugGiveToStation", (cc, it, n, -1.0))
    p.call_method("DebugSetStation", (cc,))
    p.call_method("DebugStationCraft", ("Workbench_Sword", 1))
    p.call_method("DebugStationCraft", ("Weapon_Metal_Axe", 1))


def wb_craft_check():
    for it, full in (("Weapon_Sword", 115.0), ("Weapon_Metal_Axe", 180.0)):
        n, d = scount(it)
        print(f"{TAG} hergestellt {it}: {n} Stück, Haltbarkeit {d}")
        if n != 1 or abs(d - full) > 0.5:
            err(f"{it}: {n} Stück mit Haltbarkeit {d}, erwartet 1 mit {full}")


CASES = [  # (Gegenstand, Haltbarkeit vorher, voll, Material in der Werkbank, erwarteter Rest danach)
    ("Weapon_Sword", 57.5, 115.0, {"Component_Wood": 2, "Component_IronIngot": 3}, {"Component_Wood": 1, "Component_IronIngot": 1}),
    ("Weapon_Metal_Axe", 90.0, 180.0, {"Component_Wood": 2, "Component_IronIngot": 3, "Ash_Linen": 1}, {"Component_Wood": 0, "Component_IronIngot": 0, "Ash_Linen": 0}),
    ("Weapon_Bow", 75.0, 150.0, {"Component_Wood": 2, "Ash_Linen": 3}, {"Component_Wood": 0, "Ash_Linen": 0}),
    ("Ammo_Arrow", -1.0, 0.0, {"Component_Wood": 2}, {"Component_Wood": 2}),
]


def wb_rep(k):
    def a():
        item, d, _, mats, _ = CASES[k]
        p, cc = prof(), crafting(bench())
        for it in ("Weapon_Sword", "Weapon_Metal_Axe", "Weapon_Bow", "Ammo_Arrow", "Component_Wood", "Component_IronIngot", "Ash_Linen"):
            n = scount(it)[0]
            if n:
                p.call_method("DebugGiveToStation", (cc, it, -n, -1.0))   # Fach leeren (negative Menge = herausnehmen, Prüfbefehl)
        p.call_method("DebugGiveToStation", (cc, item, 1 if item != "Ammo_Arrow" else 10, d))
        for it, n in mats.items():
            p.call_method("DebugGiveToStation", (cc, it, n, -1.0))
        p.call_method("RepairAtStation")

    def b():
        item, _, full, _, rest = CASES[k]
        n, d = scount(item)
        left = {it: scount(it)[0] for it in rest}
        print(f"{TAG} Reparatur {item}: Haltbarkeit → {d}, Rest {left}, gemeldet '{prof().get_editor_property('LastRepairCost')}'")
        if item != "Ammo_Arrow" and abs(d - full) > 0.5:
            err(f"{item}: nach der Reparatur {d}, erwartet {full}")
        if left != rest:
            err(f"{item}: Material danach {left}, erwartet {rest}")
    return a, b
```

und

```python
WERKBANK = [(8.0, wb_craft), (22.0, wb_craft_check)]
t = 23.0
for k in range(len(CASES)):
    a, b = wb_rep(k)
    WERKBANK += [(t, a), (t + 1.5, b)]
    t += 2.0
WERKBANK += [(t, None)]
PARTS["werkbank"] = WERKBANK
```

Kann `DebugGiveToStation` keine negative Menge (Fach leeren): stattdessen je Fall eine frische Werkbank-Reihenfolge – das Fach vor jedem Fall über den Prüfbefehl `DebugClearStation` leeren, der in `Tools/archiv-altes-ash/add_crafting.mjs` Abschnitt Prüfbefehle angelegt wird (Server: `ClearContainer` des Werkbank-Fachs). Herstellzeiten: Schwert 6 s, Kampfaxt 12 s (`RequiredTime`) → 14 s Wartezeit reicht.

- [ ] **Step 2: Teil `werkbank` laufen lassen**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_weapons.py werkbank" ASH-WEAPONCHECK`
Expected: `PASSED Teil werkbank`. Rot ist hier kein Muss (Herstellen und Reparatur gibt es seit Crafting Stufe 1) – fällt ein Fall rot aus, ist das der eigentliche Befund dieses Tasks: Ursache in `docs/analysis/waffen-7c-vorabtest.md` (Abschnitt „Nachträge“) notieren und beheben (z. B. Rezept fehlt in der Reparatur-Suche, Kampfaxt-Rezept wird nicht gefunden, weil die Zeile `Weapon_Metal_Axe` heißt wie das Ergebnis). Erst grün weiter.

- [ ] **Step 3: Commit**

```bash
git add Tools/archiv-altes-ash/check_weapons.py
git commit -m "Paket 7c Task 5: Prüfung Herstellen und Reparatur der Waffen an der Werkbank"
```

(plus geänderte Daten/Assets, falls Step 2 eine Korrektur brauchte, mit Zeile in `docs/reference/esrpg-lehren.md`.)

---

### Task 6: Banditen-Beute

**Files:**
- Modify: `Tools/ash_tables/ash_loot_slice.csv` (3 Zeilen), `Tools/ash_tables/apply_loot.py` (optionale Haltbarkeit je Eintrag)
- Modify: `Tools/archiv-altes-ash/setup_bandits.py` (Beute-Zeile je Rolle)
- Modify (Assets): `BP_AshEnemy_Bandit_Melee/_Archer/_Leader` (`LootHandle`); ESRPG `BP_LootContainer` (nur wenn `SACK_MESH` gesetzt)
- Modify: `Tools/archiv-altes-ash/check_weapons.py` (Teil `beute`)

**Interfaces:**
- Consumes: `SACK_MESH`, `LOOT_COMPONENT`, `take_all` aus `weapons_7c_werte.py`; Testfiguren `Kampf_Bandit_A` (Nahkämpfer), `Kampf_Bandit_Bogen`, `Kampf_Bandit_Chef` auf `L_AshTests`; Helfer `hit` aus `check_bandits.py` (hier kopiert).
- Produces: `DT_LootLists`-Zeilen `Ash_Bandit_Melee`, `Ash_Bandit_Archer`, `Ash_Bandit_Leader`; Format in `ash_loot_slice.csv`: `Zeile:Chance:Min-Max[:HaltbarkeitMin-HaltbarkeitMax]`.

- [ ] **Step 1: Teil `beute` schreiben – muss scheitern**

```python
# ---------------------------------------------------------------- Teil beute (1 Spieler)
# Je Rolle einen Test-Banditen töten (Schaden über den ESRPG-Schadensweg) → Beutebehälter am Todesort; Inhalt nur aus der Beute-Liste
# der Rolle, Münzen immer dabei, Waffen beschädigt (Haltbarkeit im Bereich der Liste); Behälter zeigt kein ESRPG-Modell.
LOOT = {"Kampf_Bandit_A": ("Ash_Bandit_Melee", {"Resource_Coins", "Weapon_Sword", "Usable_CookedMeat", "Ash_Linen"}, {"Weapon_Sword": (23, 69)}),
        "Kampf_Bandit_Bogen": ("Ash_Bandit_Archer", {"Resource_Coins", "Ammo_Arrow", "Weapon_Bow", "Usable_CookedMeat"}, {"Weapon_Bow": (30, 90)}),
        "Kampf_Bandit_Chef": ("Ash_Bandit_Leader", {"Resource_Coins", "Weapon_Metal_Axe", "Weapon_Sword"}, {"Weapon_Metal_Axe": (36, 108), "Weapon_Sword": (23, 69)})}
DMG_LIB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary").generated_class()
MELEE_TYPE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee").generated_class()
LOOT_CLS = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer"


def bpl(name, *args):
    lib, w = unreal.get_default_object(DMG_LIB), worlds()[0]
    try:
        return lib.call_method(name, args + (w,))
    except TypeError:
        return lib.call_method(name, (w,) + args)


def kill(victim, causer):
    data = bpl("MakeCommonDamageData", 100000.0, MELEE_TYPE, False)
    data = data[-1] if isinstance(data, tuple) else data
    bpl("ApplyAdvancedPointDamage", victim, data, causer.get_actor_location(), unreal.HitResult(), causer.get_controller(), causer)


def bt_kill():
    st["m"]["where"] = {}
    for label in LOOT:
        b = labeled(worlds()[0], label)
        st["m"]["where"][label] = b.get_actor_location()
        kill(b, host_pawn())


def container_items(c):
    comp = next(x for x in c.get_components_by_class(unreal.ActorComponent) if "Container" in x.get_class().get_name())
    out = []
    for k in range(40):
        try:
            t = comp.call_method("GetItem", (k,)).export_text()
        except Exception:
            break
        m = re.search(r'RowName="([^"]*)"', t)
        if m and m.group(1) != "None":
            d = re.search(r'Durability=([-\d.]+)', t)
            out.append((m.group(1), float(d.group(1)) if d else None))
    return out


def bt_check():
    w = worlds()[0]
    boxes = list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_asset(LOOT_CLS).generated_class()))
    for label, (row, allowed, dur) in LOOT.items():
        near = [c for c in boxes if (c.get_actor_location() - st["m"]["where"][label]).length() < 300]
        if not near:
            err(f"{label}: kein Beutebehälter am Todesort ({row})"); continue
        items = container_items(near[0])
        print(f"{TAG} Beute {label}: {items}")
        rows = {r for r, _ in items}
        if "Resource_Coins" not in rows:
            err(f"{label}: keine Münzen")
        if rows - allowed:
            err(f"{label}: fremde Beute {rows - allowed} (Liste {row})")
        for r, d in items:
            if r in dur and not (dur[r][0] - 0.5 <= (d or 0) <= dur[r][1] + 0.5):
                err(f"{label}: {r} mit Haltbarkeit {d}, erwartet {dur[r][0]}–{dur[r][1]} (beschädigt)")
        ms = [m.static_mesh.get_path_name() for m in near[0].get_components_by_class(unreal.StaticMeshComponent) if m.static_mesh and m.is_visible()]
        if any("/EasySurvivalRPG/" in m for m in ms):
            err(f"{label}: Beutebehälter zeigt ESRPG-Modell {ms}")


PARTS["beute"] = [(8.0, bt_kill), (12.0, bt_check), (12.5, None)]
```

(Haltbarkeits-Bereiche = 20–60 % der vollen Haltbarkeit: Schwert 115 → 23–69, Bogen 150 → 30–90, Kampfaxt 180 → 36–108.)

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_weapons.py beute" ASH-WEAPONCHECK`
Expected: FEHLER „fremde Beute …“ oder „keine Münzen“ (heute ESRPG-Liste bzw. keine) – `FAILED Teil beute`.

- [ ] **Step 2: Beute-Listen**

`apply_loot.py` – optionales viertes Feld (absolute Haltbarkeit, wie ESRPG `MinDurability`/`MaxDurability`):

```python
        for part in r["items"].split(";"):
            bits = part.split(":")
            row, chance, amounts = bits[:3]
            dlo, dhi = (bits[3].split("-") if len(bits) > 3 else ("-1", "-1"))
            lo, hi = amounts.split("-")
            if row not in items:
                raise RuntimeError(f"ASH Beute {row} in {r['row']} fehlt in DT_Items")
            entries.append(f"(ItemHandle={handle(ITEMS_REF, row)},LootChance={float(chance):.6f},MinAmount={lo},MaxAmount={hi},"
                           f"MinCharges=-1,MaxCharges=-1,MinDurability={float(dlo):.6f},MaxDurability={float(dhi):.6f},MinDecay=-1.000000,MaxDecay=-1.000000)")
```

`ash_loot_slice.csv` anhängen:

```csv
Ash_Bandit_Melee,Resource_Coins:1:5-20;Weapon_Sword:0.3:1-1:23-69;Usable_CookedMeat:0.5:1-2;Ash_Linen:0.4:1-3
Ash_Bandit_Archer,Resource_Coins:1:5-15;Ammo_Arrow:1:4-10;Weapon_Bow:0.25:1-1:30-90;Usable_CookedMeat:0.4:1-1
Ash_Bandit_Leader,Resource_Coins:1:30-60;Weapon_Metal_Axe:0.6:1-1:36-108;Weapon_Sword:0.4:1-1:23-69
```

Run: `… Tools/ue_remote.py "G:/Game/Tools/ash_tables/apply_loot.py Ash_Bandit_Melee,Ash_Bandit_Archer,Ash_Bandit_Leader" --project Ash --timeout 300`
Expected: `ASH DT_LootLists: n -> n+3 Zeilen, neu [...], übrige unverändert, gespeichert`.

- [ ] **Step 3: Beute-Zeile je Rolle in `setup_bandits.py`**

In der Rollen-Tabelle `ROLES` je Rolle `"loot": "Ash_Bandit_Melee" | "Ash_Bandit_Archer" | "Ash_Bandit_Leader"` ergänzen und in der Rollen-Schleife:

```python
    ldt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
    rc.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=ldt, row_name=v["loot"]))
```

(`rc` = Klassen-Standardobjekt der Rolle wie bei `AshBanditMeshAsset`.) Die Testfiguren auf `L_AshTests` erben den Wert, solange die Karte ihn nicht überschreibt – `check_weapons.py beute` merkt es; dann die Überschreibung im Editor zurücksetzen lassen (S7even fragen, Karte nicht aus dem Skript speichern).

Run: `… Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/setup_bandits.py --project Ash --timeout 300`
Expected: Ausgabezeilen je Rolle wie bisher, keine Fehler.

- [ ] **Step 4: Beutebehälter-Modell (nur wenn `SACK_MESH` gesetzt)**

Sicherung `Ash/Saved/VendorBackup/waffen-7c/BP_LootContainer.uasset` (Datei kopieren, solange der Editor das Asset nicht verändert hat), dann im Editor:

```python
import unreal
exec(open("G:/Game/Tools/archiv-altes-ash/weapons_7c_werte.py", encoding="utf-8").read())
bp = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); sdl = unreal.SubobjectDataBlueprintFunctionLibrary
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    o = sdl.get_associated_object(d)
    if o is not None and o.get_name().replace("_GEN_VARIABLE", "") == LOOT_COMPONENT:
        sdl.get_object_for_blueprint(d, bp).set_editor_property("static_mesh", unreal.load_asset(SACK_MESH))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print("ASH-LOOTSACK", SACK_MESH)
```

Zeile in `docs/reference/esrpg-lehren.md` mit Sicherung und Rückweg.

- [ ] **Step 5: Teil `beute` grün**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_weapons.py beute" ASH-WEAPONCHECK`, danach `bash Tools/run_check.sh Tools/archiv-altes-ash/check_bandits.py ASH-BANDITCHECK` (die Banditen-Prüfung tötet ebenfalls Figuren – sie muss mit Beute weiter grün sein).
Expected: `ASH-WEAPONCHECK PASSED Teil beute`, `ASH-BANDITCHECK PASSED`.

- [ ] **Step 6: Doku + Commit**

`docs/reference/esrpg-lehren.md`: „DT_LootLists: Ash_Bandit_Melee/Archer/Leader (beschädigte Waffen) – apply_loot.py mit Haltbarkeit“; ggf. `BP_LootContainer`.

```bash
git add Tools/ash_tables/ash_loot_slice.csv Tools/ash_tables/apply_loot.py Tools/archiv-altes-ash/setup_bandits.py Tools/archiv-altes-ash/check_weapons.py docs/reference/esrpg-lehren.md \
  Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists.uasset Ash/Content/Ash/Characters/Enemies/BP_AshEnemy_Bandit_*.uasset
git commit -m "Paket 7c Task 6: Banditen-Beute je Rolle (Münzen, beschädigte Waffen, Pfeile)"
```

(`BP_LootContainer.uasset` mit aufnehmen, falls Step 4 lief.)

---

### Task 7: Koop-Prüfung, Gesamtprüfung, Handtest, Doku

**Files:**
- Modify: `Tools/archiv-altes-ash/check_weapons.py` (Teil `koop`, 2 Spieler)
- Modify: `docs/anleitungen/editor-einstellungen.md` (Abschnitt Waffen und Pfeil)
- Modify: `Tools/archiv-altes-ash/build_abnahme.py` (Block „Waffen 7c“ auf der Abnahme-Seite) bzw. deren Eingabedatei
- Modify: `Tools/ash_tables/ash_loot_slice.csv` (`Ash_Debug_Metall`: Kampfaxt dazu, für den Handtest)
- Create: `.superpowers/sdd/2026-10-10-paket-7c-waffen-pfeil/progress.md` (Ledger, wird ab Task 1 geführt)

**Interfaces:**
- Consumes: alles aus Task 1–6; `charge_client`, `release_client`, `pickup_client`, `take_all`.

- [ ] **Step 1: Teil `koop` schreiben**

```python
# ---------------------------------------------------------------- Teil koop (2 Spieler, nur zum Paket-Abschluss)
# Host schießt 3 Pfeile, Mitspieler schießt 3 Pfeile über seinen Client-Weg: alle Pfeile (steckend oder gebrochen) gibt es in beiden
# Welten an derselben Stelle (≤ 5 cm, Klasse statt Tags); der Mitspieler hebt einen vom Host geschossenen Pfeil auf (+1, weg in beiden
# Welten); der Mitspieler sieht das Bandit-Schwert als BP_AshSword ohne ESRPG-Modell; er nimmt die Beute eines getöteten Banditen.
def mate_pc():
    pcs = list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.PlayerController))
    return [p for p in pcs if p != host_pc()][0]


def mate_local_pawn():
    return unreal.GameplayStatics.get_player_controller(worlds()[1], 0).get_controlled_pawn()


def co_start():
    pf_start()
    mpc = mate_pc()
    mp = mpc.get_controlled_pawn()
    give(mp, "Weapon_Bow", 1)
    give(mp, "Ammo_Arrow", 5)
    equip(mpc, "Weapon_Bow")
    mp.set_actor_location(SPOT_PLAYER + unreal.Vector(150.0, 0.0, 0.0), False, True)
    mpc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(SPOT_PLAYER, SPOT_WALL))


def co_compare():
    sw, cw = worlds()[0], worlds()[1]
    for path in (ARROW_ITEM, ARROW_BROKEN):
        s = sorted((a.get_actor_location() for a in actors(sw, path)), key=lambda v: (v.x, v.y, v.z))
        c = sorted((a.get_actor_location() for a in actors(cw, path)), key=lambda v: (v.x, v.y, v.z))
        print(f"{TAG} {path.split('/')[-1]}: Server {len(s)}, Mitspieler {len(c)}")
        if len(s) != len(c) or any((a - b).length() > 5.0 for a, b in zip(s, c)):
            err(f"{path.split('/')[-1]}: Mitspieler sieht {len(c)} statt {len(s)} oder an anderer Stelle")
    if len(actors(sw, ARROW_ITEM)) + len(actors(sw, ARROW_BROKEN)) != 6:
        err("nicht alle 6 Pfeile (3 Host, 3 Mitspieler) sind gelandet")
    items = actors(sw, ARROW_ITEM)
    if items:
        st["m"]["co_pick"] = (items[0].get_name(), count(mate_pc().get_controlled_pawn(), "Ammo_Arrow"))
        local = [a for a in actors(cw, ARROW_ITEM) if (a.get_actor_location() - items[0].get_actor_location()).length() < 5.0]
        pickup_client(mate_local_pawn(), local[0])


def co_pick_check():
    name, c0 = st["m"]["co_pick"]
    c1 = count(mate_pc().get_controlled_pawn(), "Ammo_Arrow")
    if c1 != c0 + 1:
        err(f"Mitspieler hebt auf: Pfeile {c0} → {c1}, erwartet +1")
    if any(a.get_name() == name for a in actors(worlds()[0], ARROW_ITEM)):
        err("vom Mitspieler aufgehobener Pfeil liegt beim Server noch")


def co_bandit():
    cls = unreal.load_asset("/Game/Ash/Items/Sword/BP_AshSword").generated_class()
    held = [x for x in unreal.GameplayStatics.get_all_actors_of_class(worlds()[1], cls)]
    if not held:
        err("Mitspieler sieht kein BP_AshSword (Bandit)")
    for x in held:
        ms = [c.static_mesh.get_path_name() for c in x.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and c.is_visible()]
        if not ms or any("/EasySurvivalRPG/" in m for m in ms):
            err(f"Mitspieler: Bandit-Schwert zeigt {ms}")
    b = labeled(worlds()[0], "Kampf_Bandit_A")
    st["m"]["where"] = {"Kampf_Bandit_A": b.get_actor_location()}
    kill(b, host_pawn())


def co_loot():
    boxes = [c for c in unreal.GameplayStatics.get_all_actors_of_class(worlds()[1], unreal.load_asset(LOOT_CLS).generated_class())
             if (c.get_actor_location() - st["m"]["where"]["Kampf_Bandit_A"]).length() < 300]
    if not boxes:
        err("Mitspieler sieht keinen Beutebehälter"); return
    st["m"]["coins0"] = count(mate_pc().get_controlled_pawn(), "Resource_Coins")
    take_all(mate_local_pawn(), boxes[0])


def co_loot_check():
    c1 = count(mate_pc().get_controlled_pawn(), "Resource_Coins")
    if c1 <= st["m"]["coins0"]:
        err(f"Mitspieler hat nach „Alles nehmen“ keine Münzen dazu ({st['m']['coins0']} → {c1})")


PREPARE["koop"] = wall
KOOP = [(9.0, co_start)]
t = 10.0
for k in range(3):
    KOOP += [(t, pf_charge), (t + 1.3, pf_release), (t + 0.2, lambda: charge_client(mate_local_pawn())),
             (t + 1.5, lambda: release_client(mate_local_pawn()))]
    t += 2.4
KOOP = sorted(KOOP, key=lambda s: s[0])
KOOP += [(t + 2.0, co_compare), (t + 4.0, co_pick_check), (t + 4.5, co_bandit), (t + 8.5, co_loot), (t + 10.0, co_loot_check), (t + 10.5, None)]
PARTS["koop"] = KOOP
```

- [ ] **Step 2: Gesamtprüfung (höchstens 3 Zwei-Spieler-Läufe)**

Run nacheinander (Bildschirm an):
1. `… check_weapons.py tabelle` (ohne Play)
2. `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_weapons.py nahkampf" ASH-WEAPONCHECK`, `… pfeil`, `… werkbank`, `… beute` (je 1 Spieler)
3. `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_weapons.py koop" ASH-WEAPONCHECK` (**2 Spieler, Lauf 1**)
4. `bash Tools/run_check.sh Tools/archiv-altes-ash/check_item_bps.py ASH-ITEMBPCHECK` (**2 Spieler, Lauf 2**: 13 Hand-Gegenstände inkl. Schwert und Kampfaxt, je zweimal ausgerüstet, Server und Mitspieler)
5. `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_bandits.py pfeile" ASH-BANDITCHECK`, `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_crafting.py reparatur" ASH-CRAFTCHECK`, `bash Tools/run_check.sh Tools/archiv-altes-ash/check_combat.py ASH-COMBATCHECK`, `bash Tools/run_check.sh Tools/archiv-altes-ash/check_icons.py ASH-ICONCHECK`, `… apply_meshes.py --check`, `python Tools/archiv-altes-ash/check_recipe_info.py`
Expected: alle `PASSED`. Lauf 3 mit zwei Spielern bleibt als Reserve für eine Nachprüfung.

- [ ] **Step 3: Handtest-Seite**

Block „Waffen 7c“ auf der vorhandenen Abnahme-Seite (https://claude.ai/artifact/JymP8Q1RJRocW6vEQ9q8et, Bauer `Tools/archiv-altes-ash/build_abnahme.py`, Sammlung `punkte`; Muster Gegenstands-BPs Task 6). Punkte (je mit Urteils-Knöpfen):
1. Schwert in der Hand (Ich- und Schulter-Sicht), Griff und Größe ok? – Annahme 4
2. Kampfaxt in der Hand, Haltung (Polearm/Sword) ok, Modell ok? – Annahme 3
3. Kampfaxt am Baum: kein Fällen; Eisenbeil fällt weiter
4. Pfeil-Modell im Flug, am Boden, auf der Sehne – Annahmen 1 und 10
5. Pfeile stecken in Wand/Boden/Baum und lassen sich mit E aufheben; etwa jeder vierte bricht – Annahme 5
6. Pfeil in einen Banditen: fällt zu Boden oder bricht – Annahme 6
7. Banditen-Beute je Rolle passend, Waffen beschädigt, Behälter-Optik – Annahmen 7 und 8
8. Reparatur einer Beute-Waffe an der Werkbank (Kosten im Hinweis)
9. Speer: nur stechen ok? – Annahme 2
10. Mitspieler sieht steckende Pfeile und Bandit-Schwert genauso
11. Namen englisch bis zur Übersetzungs-Entscheidung ok? – Annahme 9
Handtest-Material: `Ash_Debug_Metall` in `ash_loot_slice.csv` um `Weapon_Metal_Axe:1:1-1` ergänzen (`apply_loot.py Ash_Debug_Metall`), Bogen/Pfeile/Speer liegen schon in `Ash_Debug_Steinwerkzeug`. Welche Test-Kiste auf `L_AshTests` diese Listen nutzt, steht im Vorab-Test; S7even nicht bitten, die Karte für den Test zu speichern.

- [ ] **Step 4: Anleitung**

`docs/anleitungen/editor-einstellungen.md` neuer Abschnitt „Waffen und Pfeil: wo stelle ich was ein?“:
- Modell und Griff von Schwert/Kampfaxt: im BP `/Game/Ash/Items/Sword/BP_AshSword` bzw. `/Game/Ash/Items/BattleAxe/BP_AshBattleAxe`, Bauteil `AshMesh`.
- Schaden, Holz-/Erzschaden, Haltbarkeit: `Tools/ash_tables/ash_weapons.csv` → `apply_weapons.py`, danach `apply_quality.py <Rezept>`, `apply_meshes.py`, `apply_icons.py`.
- Bruch-Wahrscheinlichkeit: `BP_AshArrowProjectile` → `BreakChanceWorld` / `BreakChanceCharacter`; wie lange steckende Pfeile bleiben: `BP_AshArrowItem` → `StuckLifetime`; Bruchstücke: `BP_AshArrowBroken` → Lebensdauer.
- Pfeil-Modell im Flug: `DT_Projectiles` Zeile `Ammo_Bow_Arrow` (über `setup_arrow.py`), am Boden: `ash_meshes.csv` Zeile `Ammo_Arrow`.
- Banditen-Beute: `ash_loot_slice.csv` (`Zeile:Chance:Min-Max[:Haltbarkeit von-bis]`) → `apply_loot.py`; welche Liste eine Rolle nutzt: `setup_bandits.py` (`ROLES[…]["loot"]`).
- Reparatur-Kosten: Regel aus Crafting Stufe 1 (Anteil fehlender Haltbarkeit × halbe Herstellkosten).

- [ ] **Step 5: Abschluss-Commit**

```bash
git add Tools/archiv-altes-ash/check_weapons.py Tools/archiv-altes-ash/build_abnahme.py docs/anleitungen/editor-einstellungen.md Tools/ash_tables/ash_loot_slice.csv \
  Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists.uasset .superpowers/sdd/2026-10-10-paket-7c-waffen-pfeil/progress.md
git commit -m "Paket 7c Task 7: Koop-Prüfung, Gesamtprüfung grün, Handtest-Block, Anleitung Waffen und Pfeil"
```

Danach: frischer Prüfer für den ganzen Zweig, Gedächtnis-Eintrag „Paket 7c“ (Kampfaxt = Zeile Weapon_Metal_Axe, Pfeil-Klassen, Beute-Format), Annahmen nach S7evens Handtest-Urteil in diesem Plan als entschieden markieren.
