# Paket 7d – Wolf – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Nachts kommen Wölfe im Rudel zu zwei bis drei, kreisen ihr Ziel ein (Spieler, Banditen, andere Tiere), fliehen verletzt und werden nach dem Tod zu einem Kadaver, den man mit dem Messer zerlegt (Fleisch, Fell, Knochen, Sehne). Ein Rudel gehört zu einem Wolfsrevier, entsteht nur nahe einem Spieler und kommt 2 Spieltage nach seinem Tod neu.

**Architecture:** Der Wolf ist ein Ash-Kind der ESRPG-Grundfigur `BP_Character_Base` (Rezept aus dem offiziellen ESRPG-Tier-Video, `esrpg-community-wissen.md` §1.6): ESRPG liefert Leben, Schadensweg, Fraktion, Wahrnehmung, Verfolgen und Tod. Angriff, Einkreisen, Flucht und Kadaver steckt in einem eigenen Bauteil `AC_AshWolf` (Muster `AC_AshBandit`, aber eigenständig – der Banditen-Baustein castet überall auf die Banditen-Figur). Bewegung und Animation laufen über ein eigenes `ABP_AshWolf`, das Biss, Treffer und Tod aus **replizierten Zeitwerten** der Figur selbst liest (Netz-Regel, Muster `SleepFadeStart`). Ein Revier-Verwalter `BP_AshWolfDen` (Muster `BP_AshBanditCamp`: Nähe-Aktivierung, Schlafen, Leerstand-Tag, Speichern) setzt die Rudel nachts und schickt sie auf den nächsten Spieler.

**Tech Stack:** UE 5.8, ESRPG V5, Editor-Python über `Tools/ue_remote.py`, Unreal MCP (Blueprint-DSL, AnimGraph-Knoten per `create_node`), Git Bash.

**Spec:** `docs/superpowers/specs/2026-09-28-ash-slice-v2-design.md` §4.2 (Fragerunde Kampf: Wölfe nachts im Rudel 2–3, kreisen ein, fliehen verletzt) und §4.4; Plan Teil 1 `docs/archiv/vor-umps/superpowers/plans/2026-09-28-ash-slice-v2-teil1.md` Task 7 „7d“; Entwurf `docs/archiv/vor-umps/analysis/2026-10-09-kern-schleife-entwuerfe.md` „Paket 7d“; Antworten S7even `docs/archiv/vor-umps/analysis/2026-10-10-fragerunde-kernschleife-antworten.md` (bindend). Vorbilder: `Tools/archiv-altes-ash/add_bandit.mjs`, `Tools/archiv-altes-ash/add_bandit_camp.mjs`, `Tools/archiv-altes-ash/check_bandits.py`, `Tools/archiv-altes-ash/check_bandit_camp.py`, `Tools/archiv-altes-ash/setup_carcass.py`.

**Ausführung und Umfang:** ein Bauer (superpowers:executing-plans) mit frischem Prüfer am Ende, oder subagent-driven; 8 Tasks, geschätzt **13–17 Stunden** in drei bis vier Sitzungen (Entwurf schätzte 8–12 h; mehr, weil Wölfe nun auch Banditen und Tiere angreifen und zwei Reviere aufs Testgelände kommen). Start nach Abschluss von 7c (Reihenfolge S7even 10.10.). Ledger: `.superpowers/sdd/2026-10-10-paket-7d-wolf/progress.md`.

**Annahmen (Bestätigung durch S7even offen)** – so eingeplant, Änderung kostet je höchstens eine Tabellen-/Variablenzeile:
1. Eigene Fraktion **„Wolf“** (neuer `E_Faction`-Wert) statt „Wildtiere“ – sonst wären spätere Hirsche Freunde der Wölfe.
2. Banditen und Dorfbewohner (`Human`) bekämpfen Wölfe auf Sicht (Wolf als Feind in ihren Zeilen); Hühner/Schweine fliehen (ESRPG-Standard).
3. Nacht = 21–5 Uhr. Bei Tagesanbruch verschwinden Wölfe, die gerade nicht kämpfen; Überlebende kommen in der nächsten Nacht wieder.
4. Rudelgröße zufällig 2–3 je neuem Rudel. „Neu nach 2 Spieltagen“ gilt erst, wenn das ganze Rudel tot ist (Überlebende bleiben).
5. Nachts jagt ein waches Rudel den nächsten Spieler im Umkreis `HuntRadius` (Testgelände 25 m, im Tal später größer); Banditen und Tiere greifen Wölfe nur auf Sicht (ESRPG 10 m) an.
6. Werte: Leben 80, Biss 20 (Plan Teil 1), je Wolf höchstens alle 3 s ein Biss, im Rudel höchstens ein Biss je 0,8 s (fordernd-fair, Lehre aus dem Banditen-Handtest 04.10.); Tempo Gehen 200, Rennen 500.
7. Kein Sprungbiss, kein Heulen, kein Taumeln nach Parieren beim Wolf (Biss ist kein ESRPG-Schlag); Block und Ausweichrolle wirken über den ESRPG-Schadensweg. Kommt mit dem Animations-Kapitel.
8. Kadaver-Beute: Fleisch 2–3, Fell 1–2, Knochen 2–3, Sehne 1–2; zerlegen nur mit Messer (Paket-5-Regel), Kadaver verwest nach 30 min.
9. Kadaver-Modell = der tote Wolf (letztes Bild von `ANIM_Wolf_Death`), der ESRPG-Sack ist unsichtbar.
10. „Andere Tiere“ prüft das Skript mit dem ESRPG-Schwein – das ESRPG-Modell erscheint nur während der Prüfung, nie auf der Karte.
11. Testgelände: neues **Wolfsfeld** nördlich der Kampfecke (Rudel) und ein Ein-Wolf-Revier im Raum „Später: Tiere“. `L_AshTests` wird nur nach Rücksprache gespeichert.
12. Speichern/Laden des Reviers (Leerstand-Tag, Überlebende) ist erst mit Paket 8 prüfbar (Testgelände startet heute nicht über das Hauptmenü); die Speicher-Funktionen werden gebaut, der Test steht in Paket 8.

## Bestätigt (Annahmen-Seite https://claude.ai/artifact/KDWFV5hb3XQEuc5naqMkmw (S7even 10.10.))

- Alle Annahmen der Seite wie vorgeschlagen bestätigt: Banditen/Dorfbewohner wehren sich, Hühner/Schweine fliehen; nachts 21–5 Uhr,
  morgens verschwinden Wölfe außerhalb des Kampfs; neues Rudel 2 Spieltage nachdem alle tot sind; 80 Leben, Biss 20 alle 3 s, im
  Rudel höchstens ein Biss je 0,8 s; der tote Wolf bleibt liegen (Fleisch 2–3, Fell 1–2, Knochen 2–3, Sehne 1–2); Wolfsfeld nördlich
  der Kampfecke + Einzelwolf im Raum „Später: Tiere“. S7even 10.10.: voller Umfang (keine Schlank-Fassung).

## Global Constraints

- Gebaut und getestet wird **nur auf `L_AshTests`**; das Tal wird nicht angefasst. Feste Orte (Wolfsrevier) sind verschiebbare Bausteine (`BP_AshWolfDen`).
- **Keine neuen Animationen:** nur die Sequenzen aus `/Game/Vendor/AnimalVarietyPack/Wolf/Animations/` (Abspielen als dynamische Montage ist erlaubt, Vendor-Dateien bleiben unverändert). Nichts Neues an der ESRPG-Figur Jess.
- **Höchstens 3 Play-Läufe mit 2 Spielern je Sitzung**, Lumen aus. Prüfteile mit einem Spieler; zwei Spieler nur im Abschluss (Task 8, Teil `koop`).
- **Netz-Regeln** (`.superpowers/sdd/2026-10-07-ash-interface-paket13/final-review.md` Befunde 1, 2, 4): Actor-Tags kommen beim Mitspieler nicht an (nie Tags für Wölfe/Kadaver nutzen, immer Klassen); was der Server auslöst (Biss, Treffer, Tod), läuft als **replizierter Wert mit Serverzeit**, den das ABP selbst liest – kein Multicast, kein Funktionsaufruf auf einem Rechner.
- Vorhandene Widgets unter `/Game/Ash/UI/Windows/` nur anbinden, nicht neu bauen (7d braucht keins; Kadaver nutzt das vorhandene Behälter-Fenster).
- **Keine sichtbaren ESRPG-Modelle:** Wolf ohne Jess-Teile, Kadaver ohne ESRPG-Sack.
- **Gegner nur nahe Spielern** (Projektregel 05.10.): Wölfe entstehen nur, wenn ein Spieler näher als `ActivateRadius` ist, und werden entfernt, wenn alle weiter als `DeactivateRadius` weg sind; der Zustand liegt im Revier.
- Editor offen, **kein Play** bei Einricht-Skripten und beim Kompilieren; vor **jedem** Skript `is_in_play_in_editor()` prüfen (Absturz 09.10.). Nie `set_editor_property` auf Play-Actors (im Play nur lesen oder BP-Funktionen per `call_method`). Keine Play-Ketten bei ausgeschaltetem Bildschirm (Bluescreen 10.10.).
- Skripte: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/<skript> [Args]" --project Ash --timeout 300` (in den Befehlen unten kurz `"$PY"`; je Git-Bash-Sitzung einmal `PY="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"` setzen); Prüfungen: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py <teil>" ASH-WOLFCHECK`. MCP-Skripte: `MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_wolf.mjs <abschnitt>`; nach jedem `write_graph_dsl` den Graphen mit `.superpowers/sdd/2026-10-08-eigene-gegenstands-bps/dump_graphs.mjs` abziehen und lesen (Lehre 7b: der DSL nimmt bei mehrdeutigen Namen die falsche Klasse).
- `unreal.Rotator` immer mit Schlüsselwörtern; Pfade in Python mit Vorwärts-Schrägstrichen; lange Python-Dateien mit dem Write-Werkzeug, nicht per Heredoc.
- Geerbte Bauteile nur über `SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(data, child_bp)` ändern, Outer muss die Kindklasse (bzw. deren Standardobjekt) sein – nie die ESRPG-Vorlage.
- ESRPG-Eingriffe (`E_Faction`, `DT_Relationships`, `DT_LootLists`) vorher nach `Ash/Saved/VendorBackup/<JJJJ-MM-TT>/` sichern und als Zeile in `docs/reference/esrpg-lehren.md` protokollieren. Tabellen nie über MCP-`DataTableTools`.
- Neue Assets nur in den vereinbarten Ordnern: `/Game/Ash/Characters/Enemies/` (Figur, ABP), `/Game/Ash/Systems/Combat/` (Bauteil, Revier), `/Game/Ash/Items/` (Kadaver, neben `BP_AshCarcass`).
- `L_AshTests` **nie ohne Rücksprache speichern** (S7even baut dort von Hand); Prüfungen laufen auch mit ungespeichertem Editor-Stand (Play kopiert ihn).
- Vor Task 1: `git fetch`, Reflog ansehen (andere Sitzungen schieben in `G:\Game`), Tag `vor-7d`, Zweig `paket-7d-wolf`. Commits auf Deutsch, je Task einer.

## Review Focus

1. **Mitspieler sieht etwas anderes als der Host** (Biss-, Treffer-, Todesbewegung, Kadaver-Modell) – Teil `koop` (Task 8) vergleicht die replizierten Zeitwerte in beiden Welten und liest im Client-ABP, dass es sie verarbeitet hat; Teil `kadaver` prüft das Kadaver-Modell.
2. **Rudel zerfleischt sich selbst oder hört nach dem Tod seines Ziels auf** – Teil `ziele` (Task 4): zwei Wölfe nebeneinander nehmen sich nie gegenseitig ins Ziel; stirbt der Bandit, wendet sich der Wolf dem nächsten Ziel zu.
3. **Biss nach dem Tod / doppelter Kadaver** – Wolf stirbt genau im Biss: Teil `kadaver` (Task 6) tötet den Wolf im Ausholen und prüft „kein Schaden danach, genau ein Kadaver“.
4. **Tagesanbruch mitten im Kampf** – Wölfe verschwinden nicht unter dem Schwert: Teil `revier` (Task 7) stellt 7 Uhr ein, während das Rudel jagt.
5. **Revier springt bei Zeit-Sprüngen** (Schlafen, `SkipToMorning`) oder nach Neuerzeugung durch ESRPG doppelt – Teil `revier` springt Tage per `SkipToMorning` und zählt, dass nie mehr als `PackMax` Wölfe am Revier leben.

---

### Task 1: Vorab-Prüfung (nur lesen)

**Files:**
- Create: `Tools/archiv-altes-ash/probe_wolf.py` (bleibt als Nachschlage-Werkzeug, ändert nichts)
- Create: `docs/archiv/vor-umps/analysis/2026-10-10-paket-7d-wolf-vorabpruefung.md`

**Interfaces:**
- Produces: die Analyse-Datei mit den Abschnitten V1–V7 unten. Tasks 2–7 lesen sie; jede Stelle im Plan, die „laut V…“ sagt, nimmt den Wert von dort. Weicht ein Name ab, wird er im jeweiligen Skript ersetzt und im Ledger notiert.

- [ ] **Step 1: Probe-Skript schreiben**

```python
# Paket 7d Task 1 (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md): Vorab-Prüfung Wolf, NUR LESEN – ändert und
# speichert nichts. Gibt V1 (Wolf-Modell/Animationen), V2 (Bauteile der ESRPG-Grundfigur), V3 (Kadaver), V6 (Fraktionen),
# V7 (Testgelände) aus; V2-Variablen/Graphen, V4 und V5 kommen per MCP (Step 2).
# Aufruf: ue_remote.py "G:/Game/Tools/archiv-altes-ash/probe_wolf.py" --project Ash --timeout 120   (Editor offen, kein Play)
import json
import unreal

TAG = "ASH-WOLFPROBE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
W = "/Game/Vendor/AnimalVarietyPack/Wolf/"

# V1 Wolf-Modell: Maße (Kapsel), Längsachse, Kopf-Richtung, Animationslängen, Root Motion
sk = unreal.load_asset(W + "Meshes/SK_Wolf")
b = sk.get_bounds()
print(TAG, "V1 Grenzen Mitte", b.origin, "halbe Ausdehnung", b.box_extent)
pose = unreal.AnimPoseExtensions.get_reference_pose(sk.skeleton)
names = [str(n) for n in unreal.AnimPoseExtensions.get_bone_names(pose)]
print(TAG, "V1 Knochen", len(names), names[:60])
for n in names:
    if any(k in n.lower() for k in ("head", "tail", "root", "pelvis", "spine")):
        t = unreal.AnimPoseExtensions.get_bone_pose(pose, n, unreal.AnimPoseSpaces.WORLD)
        print(TAG, "V1 Knochen-Ort", n, t.translation)
for a in sorted(unreal.EditorAssetLibrary.list_assets(W + "Animations", recursive=False)):
    anim = unreal.load_asset(a)
    print(TAG, "V1 Anim", anim.get_name(), f"{unreal.AnimationLibrary.get_sequence_length(anim):.2f} s",
          "RootMotion", anim.get_editor_property("enable_root_motion"))
print(TAG, "V1 Slots des Skeletts", [str(s) for s in sk.skeleton.get_editor_property("slot_groups")] if hasattr(sk.skeleton, "get_editor_property") else "?")

# V2 Bauteile der ESRPG-Grundfigur (Namen, Klassen, Netz-Name) und Standardwerte, die der Wolf ändert
base = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Base")
cdo = unreal.get_default_object(base.generated_class())
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
for hd in sds.k2_gather_subobject_data_for_blueprint(base):
    o = sdl.get_object(sdl.get_data(hd))
    if o:
        extra = o.skeletal_mesh_asset.get_name() if isinstance(o, unreal.SkeletalMeshComponent) and o.skeletal_mesh_asset else ""
        print(TAG, "V2 Bauteil", o.get_name(), o.get_class().get_name(), extra)
for k in ("Faction", "RelationshipsHandle", "LootHandle", "MeleeDistance", "ThreatDistance", "AggressionDistance", "ChasingDistance",
          "AlarmRadius", "WalkSpeed", "RunSpeed", "DestroyCharacterTimer", "RandomizeMeshes", "RandomizeEquipment",
          "DropEquipmentItemsOnDeath", "UseEquipmentAttributes", "FirstAttackAnims", "HitReactionAnims", "IsAlive"):
    try:
        print(TAG, "V2 Wert", k, cdo.get_editor_property(k))
    except Exception as e:  # Name stimmt nicht -> in der Analyse den richtigen Namen aus list_variables (Step 2) notieren
        print(TAG, "V2 FEHLT", k, e)
print(TAG, "V2 KI-Controller", cdo.get_editor_property("ai_controller_class"), "AutoPossess", cdo.get_editor_property("auto_possess_ai"))
bb = unreal.get_default_object(unreal.load_asset("/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base").generated_class())
print(TAG, "V2 Banditen AshHitReactNone", bb.get_editor_property("AshHitReactNone").export_text())

# V3 Kadaver: Bauteile von BP_AshCarcass (Sack-Modell, Interaktions-Kugel), Werte
carc = unreal.load_asset("/Game/Ash/Items/BP_AshCarcass")
for hd in sds.k2_gather_subobject_data_for_blueprint(carc):
    o = sdl.get_object(sdl.get_data(hd))
    if o:
        extra = o.static_mesh.get_name() if isinstance(o, unreal.StaticMeshComponent) and o.static_mesh else ""
        print(TAG, "V3 Bauteil", o.get_name(), o.get_class().get_name(), extra)
ccdo = unreal.get_default_object(carc.generated_class())
for k in ("RequiredToolTag", "ContainerName", "DestroyTime", "InitialLootHandle"):
    print(TAG, "V3 Wert", k, ccdo.get_editor_property(k))

# V6 Fraktionen
fcls = type(cdo.get_editor_property("Faction"))
print(TAG, "V6 E_Faction", [m.name for m in fcls] if hasattr(fcls, "__iter__") else fcls)
rel = json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(
    unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Relationships")))
print(TAG, "V6 DT_Relationships", json.dumps(rel, ensure_ascii=False))

# V7 Testgelände: Kampfecke, Testboden, Navigation, Raum „Später: Tiere“, Sichtweite der Banditen-KI
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith(("Kampfecke_", "Ash_Test_Boden")) or isinstance(a, unreal.NavMeshBoundsVolume):
        o, e = a.get_actor_bounds(False)
        print(TAG, "V7", lab, a.get_class().get_name(), "Mitte", o, "halbe Ausdehnung", e)
for path in ("/Game/EasySurvivalRPG/Blueprints/AI/Controllers/BP_AIController_Detour",
             "/Game/EasySurvivalRPG/Blueprints/AI/Controllers/BP_AIController_Base"):
    ccdo2 = unreal.get_default_object(unreal.load_asset(path).generated_class())
    for p in ccdo2.get_components_by_class(unreal.AIPerceptionComponent):
        for s in p.get_editor_property("senses_config"):
            print(TAG, "V7 Wahrnehmung", path.split("/")[-1], s.get_class().get_name(),
                  {k: s.get_editor_property(k) for k in ("sight_radius", "lose_sight_radius", "hearing_range") if hasattr(s, k)})
print(TAG, "fertig")
```

- [ ] **Step 2: MCP lesen (nur lesen)**

Skill `unreal-engine-skills-for-claude-code:unreal-mcp` laden. Mit `BlueprintTools` (nur `list_*`, `read_graph_dsl`, `find_nodes`, `find_node_types`, `get_node_infos`):
- **V2:** `list_variables` und `list_graphs` von `BP_Character_Base`; Graphen lesen: `UserConstructionScript` (setzt es das Hauptmodell `Mesh`?), `Death`, `SpawnDeathLoot` (passiert bei leerem `LootHandle` etwas? fällt ein Beutel?), `TryAttack_BPI` bzw. die Angriffs-Funktion (was passiert mit leerer `FirstAttackAnims`? kein Schlag, kein Fehler?), `UpdateTargetActor`, `AddAggressiveActor`/`AddAggressiveActors_BPI`, `SetAlarmTarget_BPI` (genaue Namen und Eingänge), `BeginPlay` (setzt es Modelle zur Laufzeit?), Ereignisverteiler `OnDeath`. Ist `IsAlive` repliziert? Name des Graphen „Construction Script“ im Kind (`list_graphs` an `BP_AshEnemy_Bandit_Base`).
- **V4 (AnimGraph-Knoten):** an `/Game/Ash/Characters/Enemies/ABP_AshBandit_Retarget:AnimGraph` `find_node_types` mit „Sequence Player“, „Blend“, „Slot“, „Blend Poses by bool“ – genaue `type_id` notieren. In `…:EventGraph` „Blueprint Update Animation“, „Blueprint Initialize Animation“, „Try Get Pawn Owner“, „Play Slot Animation as Dynamic Montage“.
- **V5 (DSL-Kennungen):** an `/Game/Ash/Systems/Combat/AC_AshBandit:FleeTick` `find_node_types` für: „Dot Product“, „Normalize 2D“, „Get Actor Forward Vector“, „Get Actor Right Vector“, „Random Integer in Range“, „Make Transform“, „Get World Location“, „Get World Rotation“, „Get Mesh“, „Set Visibility“, „FClamp“, und an `BP_AshBanditCamp:CampTick` „Get Time Of Day“ (Wettermanager). Die im Plan benutzten Kennungen (`Math|Vector|Dot`, `Math|Vector|Normalize2D`, `Transformation|GetActorForwardVector`, `Transformation|GetActorRightVector`, `Math|Random|RandomIntegerinRange`, `Math|Transform|MakeTransform`, `Transformation|GetWorldLocation`, `Transformation|GetWorldRotation`, `Class|Character|GetMesh`, `Rendering|SetVisibility`, `Math|Float|FClamp`, `Class|BPAshWeatherManager|GetTimeOfDay`, `Animation|TryGetPawnOwner`, `Animation|PlaySlotAnimationasDynamicMontage`) bestätigen oder die richtige notieren.

- [ ] **Step 3: Probe laufen lassen**

Run: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/probe_wolf.py" --project Ash --timeout 120`
Expected: Zeilen `ASH-WOLFPROBE V1 …` bis `V7 …`, am Ende `ASH-WOLFPROBE fertig`; `git status` zeigt keine geänderten `.uasset`/`.umap` durch das Skript.

- [ ] **Step 4: Ergebnis aufschreiben**

`docs/archiv/vor-umps/analysis/2026-10-10-paket-7d-wolf-vorabpruefung.md` mit je einem Abschnitt und daraus der **Festlegung**:
- **V1:** Kapsel (Radius = halbe Breite, halbe Höhe = halbe Höhe der Grenzen, auf 5 cm gerundet), Modell-Versatz z = −halbe Höhe, Modell-Drehung (Kopf zeigt nach +X → yaw 0; nach +Y → yaw −90; nach −Y → yaw 90), Länge `ANIM_Wolf_Death` → `CarcassDelay` (Länge + 0,1 s), Root Motion der benutzten Sequenzen (Bite, GetHit*, Death, IdleBreathe, Walk, Run) – muss **aus** sein, sonst die `_RM`-freien Fassungen nehmen und vermerken.
- **V2:** echte Namen für `WalkSpeed`/`RunSpeed`/`MeleeDistance`/`AlarmRadius`/`DestroyCharacterTimer`/`FirstAttackAnims` usw. (Tabelle „Plan-Name → ESRPG-Name“); Liste der Jess-Bauteile (Skelett- und Static-Mesh-Bauteile außer `CharacterMesh0`); ob das Construction Script `Mesh` setzt (→ Task 3 leert es im Kind); Verhalten von `TryAttack` bei leerer `FirstAttackAnims` (erwartet: kein Schlag; sonst Task 3 Step 6 Rückfall); `LootHandle` leer → kein Beutel (sonst Task 6 setzt `DropWeaponItemOnDeath`/`SpawnDeathLoot`-Schalter laut Graph); genaue Namen der Ziel-Funktionen für `Hunt` (Task 7); `IsAlive` repliziert ja/nein (nur Info – der Wolf nutzt eigene Zeitwerte).
- **V3:** Name des Sack-Bauteils von `BP_AshCarcass` (wird im Kind unsichtbar), Interaktions-Kugel.
- **V4/V5:** Tabelle der Knoten- und DSL-Kennungen (Plan-Kennung → echte Kennung).
- **V6:** heutige `E_Faction`-Werte und Beziehungen (Bandit ist Index 6).
- **V7:** Lage der Kampfecke-Plattform; Sichtweite der Banditen-KI. Ist sie größer als 15 m, wird `FIELD_Y` in `place_wolfsrevier.py` (Task 3) um die Differenz nach Norden geschoben, damit Kampfecke-Banditen das Wolfsfeld nicht sehen.

- [ ] **Step 5: Commit**

```bash
git add Tools/archiv-altes-ash/probe_wolf.py docs/archiv/vor-umps/analysis/2026-10-10-paket-7d-wolf-vorabpruefung.md
git commit -m "Paket 7d Task 1: Vorab-Prüfung Wolf (Modell, ESRPG-Grundfigur, Kadaver, Knoten-Kennungen, Testgelände)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 2: Fraktion „Wolf“, Werte, Kadaver-Beute (Tabellen)

**Files:**
- Create: `Tools/archiv-altes-ash/setup_wolf_data.py`
- Create: `Tools/archiv-altes-ash/check_wolf.py` (Gerüst + Teil `daten`; wächst mit den Tasks)
- Modify: `Tools/archiv-altes-ash/setup_bandits.py` (Zeile `Ash_Wolf` in `ROWS`)
- Modify: `Tools/ash_tables/ash_loot_slice.csv` (Zeile `Ash_Wolf_Carcass`)
- Modify (Editor): `E_Faction` (+ Wert `Wolf`), `DT_Relationships`, `/Game/Ash/Characters/Enemies/DT_AshEnemyAttributes`, `DT_LootLists`
- Modify: `docs/reference/esrpg-lehren.md`

**Interfaces:**
- Produces: `E_Faction` Wert `Wolf` (Python-Name `WOLF`); `DT_Relationships` Zeile `Wolf` (Freund Wolf; Feind Player, Human, Bandit, SmallAnimals, Chickens, Pigs) und `Wolf` als Feind in `Player`, `Human`, `Bandit`; `DT_AshEnemyAttributes` Zeile `Ash_Wolf` (MaxHealth 80, Damage 0); `DT_LootLists` Zeile `Ash_Wolf_Carcass`. `check_wolf.py` mit `PARTS`-Verzeichnis und Hilfsfunktionen, die Task 3–8 benutzen (siehe Code).

- [ ] **Step 1: Prüfgerüst mit Teil `daten` schreiben**

`Tools/archiv-altes-ash/check_wolf.py`:

```python
"""Prüfung Paket 7d Wolf (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md). Ein Teil je Aufruf; Play-Teile laufen je in
einer eigenen Play-Sitzung (Muster check_bandits.py, Sammellauf Tools/archiv-altes-ash/check_wolf_all.sh). Prüf-Uhr = Spielzeit des Servers.
  daten      ohne Play: Fraktion, Beziehungen, Leben, Kadaver-Beute                                         (Task 2)
  aussehen   Wolf-Modell, ABP, keine Jess-Teile, Leben 80, läuft                                             (Task 3)
  ziele      greift Bandit, Schwein, Spieler an, nie Rudel-Mitglieder; Bandit wehrt sich; Ziel tot -> nächstes (Task 4)
  biss       Bissschaden, Abstand der Bisse, Treffer-Richtung und -Abklingzeit                                (Task 4)
  einkreisen 3 Wölfe verteilen sich ums Ziel, beißen abwechselnd                                              (Task 5)
  flucht     verletzter Wolf flieht und beißt nicht mehr                                                      (Task 5)
  kadaver    Tod im Biss -> kein Nachschaden; Todes-Pose; genau ein Kadaver mit Wolf-Modell und Beute-Zeile     (Task 6)
  revier     Nacht, Nähe, Rudelgröße, Schlafen, Überlebende, 2-Tage-Regel, Morgen, Jagd, Morgen im Kampf       (Task 7)
  koop       zwei Spieler: Mitspieler wird gejagt und sieht Biss, Treffer, Tod, Kadaver                       (Task 8)
Aufruf: Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py <teil>" ASH-WOLFCHECK   (L_AshTests offen, kein Play; koop: Play auf 2 Spieler)
        daten ohne Play: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_wolf.py daten" --project Ash --timeout 120"""
import csv
import io
import json
import math
import sys
import unreal

TAG = "ASH-WOLFCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "aussehen"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
EN = "/Game/Ash/Characters/Enemies"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
st = {"t": 0.0, "i": 0, "errs": [], "watch": []}
h = None


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def v(r):
    """Rückgabe von call_method: einzelner Wert oder Tupel (letzter Ausgang)."""
    return r[-1] if isinstance(r, tuple) else r


def cls(path):
    a = unreal.load_asset(path)
    if not a:
        raise RuntimeError(f"Asset fehlt: {path}")
    return a.generated_class()


def rows_json(path):
    return {r["Name"]: r for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(unreal.load_asset(path)))}


# ---------- Teil daten (ohne Play) ----------
def part_daten():
    base = unreal.get_default_object(cls("/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Base"))
    fcls = type(base.get_editor_property("Faction"))
    names = [m.name for m in fcls] if hasattr(fcls, "__iter__") else []   # nicht jede Fassung lässt das Enum aufzählen
    if names and "WOLF" not in names:
        err(f"E_Faction ohne Wert Wolf ({names})")
    # Beweis ohne Aufzählung: die Zeile „Wolf“ lässt sich nur füllen, wenn der Enum-Wert existiert (setup_wolf_data.py prüft das)
    rel = rows_json(DT + "DT_Relationships")
    w = rel.get("Wolf")
    if not w:
        err("DT_Relationships: Zeile Wolf fehlt")
    else:
        if w["FriendlyFactions"] != ["Wolf"]:
            err(f"Wolf: Freunde {w['FriendlyFactions']} statt [Wolf]")
        for f in ("Player", "Human", "Bandit", "SmallAnimals", "Chickens", "Pigs"):
            if f not in w["EnemyFactions"]:
                err(f"Wolf: Feind {f} fehlt")
    for row in ("Player", "Human", "Bandit"):
        if "Wolf" not in rel[row]["EnemyFactions"]:
            err(f"{row}: Feind Wolf fehlt")
    att = rows_json(f"{EN}/DT_AshEnemyAttributes").get("Ash_Wolf")
    if not att or att["InitialAttributesMapped"]["MaxHealth"]["Value"] != 80:
        err(f"DT_AshEnemyAttributes Ash_Wolf: {att and att['InitialAttributesMapped']['MaxHealth']}")
    loot = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(unreal.load_asset(DT + "DT_LootLists"))
    line = next((l for l in loot.splitlines() if l.startswith("Ash_Wolf_Carcass,")), "")
    for item in ("Usable_RawMeat", "Ash_Fur", "Ash_Bone", "Ash_Sinew"):
        if item not in line:
            err(f"Beute Ash_Wolf_Carcass ohne {item}")
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")


# ---------- Play-Hilfen (ab Task 3) ----------
def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def actors(c, wi=0):
    return list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[wi], c))


def alive(c, wi=0):
    return [a for a in actors(c, wi) if a.get_editor_property("IsAlive")]


def host():
    return [p for p in actors(C["PC"]) if p.is_locally_controlled()][0]


def guest():
    """Server-Kopie der Figur des Mitspielers (Teil koop)."""
    return [p for p in actors(C["PC"]) if not p.is_locally_controlled()][0]


def ground(x, y):
    hit = unreal.SystemLibrary.line_trace_single(worlds()[0], unreal.Vector(x, y, 60000), unreal.Vector(x, y, -60000),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z


def put(a, p):
    a.set_actor_location(unreal.Vector(p.x, p.y, ground(p.x, p.y) + 100), False, True)


def lib(path, name, *args):
    o = unreal.get_default_object(cls(path))
    try:
        return o.call_method(name, args + (worlds()[0],))
    except TypeError:
        return o.call_method(name, (worlds()[0],) + args)


def spawn(which, p):
    """0 Wolf, 1 Banditen-Nahkämpfer, 2 ESRPG-Schwein – BFL_AshWorld.DebugSpawn (Task 3), mit KI-Controller."""
    return v(lib("/Game/Ash/Core/BFL_AshWorld", "DebugSpawn", which, unreal.Vector(p.x, p.y, ground(p.x, p.y) + 100)))


def hit(victim, causer, dmg=10.0):
    dl = "/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary"
    data = v(lib(dl, "MakeCommonDamageData", dmg, cls("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee"), False))
    lib(dl, "ApplyAdvancedPointDamage", victim, data, causer.get_actor_location(), unreal.HitResult(), causer.get_controller(), causer)


def hp(a):
    return v(a.call_method("GetHealth"))


def maxhp(a):
    return v(a.call_method("GetMaxHealth"))


def heal(a):
    a.call_method("ChangeHealth", (100000.0, False, None))


def kill(a):
    a.call_method("ChangeHealth", (-100000.0, False, None))


def target(a):
    return a.get_editor_property("TargetActor")


def hour(hh):
    actors(C["MANAGER"])[0].call_method("SetTimeOfDay", (float(hh),))


def spot():
    """Prüfplatz im Wolfsfeld (TargetPoint Wolfsfeld_Start, Tools/place_wolfsrevier.py) – außer Reichweite des Reviers."""
    return [a for a in actors(unreal.TargetPoint) if a.get_actor_label() == "Wolfsfeld_Start"][0].get_actor_location()


def off(p, dx, dy):
    return unreal.Vector(p.x + dx, p.y + dy, p.z)


C = {}
PARTS = {}   # Teil -> Liste (Spielzeit s, Funktion|None); None = Play beenden


def tick(dt):
    # Fehler im Takt nie stehen lassen: ein hängender Callback beendet sonst jedes spätere Play (05.10.)
    try:
        _tick(dt)
    except Exception as e:
        unreal.unregister_slate_post_tick_callback(h)
        print(f"{TAG} FAILED Ausnahme {e!r}")
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def _tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: Editor im Hintergrund läuft mit 3–15 Bildern/s); vor dem Play Slate-Zeit
    pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if pw:
        gt = unreal.GameplayStatics.get_time_seconds(pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or gt < st.get("_gt_prev", gt):
            st["_gt0"] = gt - (st["t"] - dt)
        st["t"] = gt - st["_gt0"]
        st["_gt_last"] = st["t"]
        st["_gt_prev"] = gt
        for f in st["watch"]:
            f()
    steps = PARTS[PART]
    if st["i"] >= len(steps):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = steps[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    fn() if fn else les.editor_request_end_play()


# ---------- Teile (Task 3–8 tragen hier ihre Schritte ein) ----------


if PART == "daten":
    part_daten()
else:
    if not ues.get_editor_world().get_path_name().startswith(MAP):
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
            raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen")
        les.load_level(MAP)
    C.update(WOLF=cls(f"{EN}/BP_AshEnemy_Wolf"), PC=cls("/Game/Ash/Characters/Player/BP_AshPlayerCharacter"),
             MANAGER=cls("/Game/Ash/Systems/Weather/BP_AshWeatherManager"))
    if PART not in PARTS:
        raise RuntimeError(f"{TAG}: Teil {PART} unbekannt ({sorted(PARTS)})")
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} gestartet ({PART})")
```

- [ ] **Step 2: Teil `daten` laufen lassen – muss scheitern**

Run: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_wolf.py daten" --project Ash --timeout 120`
Expected: `ASH-WOLFCHECK FEHLER DT_Relationships: Zeile Wolf fehlt`, `… Ash_Wolf …`, `… Beute Ash_Wolf_Carcass ohne …` (dazu `E_Faction ohne Wert Wolf`, falls das Enum aufzählbar ist), am Ende `ASH-WOLFCHECK FAILED`.

- [ ] **Step 3: Sichern, Enum-Wert anlegen**

```bash
d=$(date +%Y-%m-%d); mkdir -p "Ash/Saved/VendorBackup/$d"
cp Ash/Content/EasySurvivalRPG/Blueprints/Enumerations/E_Faction.uasset Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_Relationships.uasset Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists.uasset "Ash/Saved/VendorBackup/$d/"
```
`E_Faction` um den Anzeigenamen **`Wolf`** erweitern – Python kann User-Enums nicht ändern. Weg wie 03.10. (Ledger 7b Task 2): Editor-Oberfläche per SlateInspector-Werkzeug (Muster `Tools/ash_rpc.mjs`: Asset öffnen, Knopf „Add Enumerator“, Anzeigename tippen, speichern). Scheitert das, S7even bitten: `E_Faction` öffnen → „Add Enumerator“ → „Wolf“ → Speichern. Der Wert wird **angehängt** (Index 7), bestehende Werte bleiben.

- [ ] **Step 4: Einricht-Skript schreiben**

`Tools/archiv-altes-ash/setup_wolf_data.py`:

```python
# Paket 7d Task 2 (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md): Fraktion Wolf in DT_Relationships.
# Voraussetzung: E_Faction hat den Wert „Wolf“ (Editor-Oberfläche, Step 3). Zeile Wolf: Freund Wolf; Feind Spieler, Menschen,
# Banditen, Kleintiere, Hühner, Schweine (S7even 10.10.: „alle drei – Spieler, Banditen und andere Tiere“). Wolf zusätzlich
# als Feind bei Player, Human, Bandit (Annahme 2: Banditen/Dorfbewohner wehren sich auf Sicht). ESRPG-Eingriff ->
# docs/reference/esrpg-lehren.md, Sicherung Ash/Saved/VendorBackup/<Datum>. Mehrfach ausführbar.
# Aufruf: ue_remote.py "G:/Game/Tools/archiv-altes-ash/setup_wolf_data.py" --project Ash --timeout 120   (kein Play)
import json
import unreal

TAG = "ASH-WOLFDATA"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
enum = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Enumerations/E_Faction")
enum.modify()
print(TAG, "E_Faction gespeichert", eal.save_loaded_asset(enum, only_if_is_dirty=False))

dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Relationships")
lib = unreal.DataTableFunctionLibrary
rows = json.loads(lib.export_data_table_to_json_string(dt))
before = {r["Name"]: json.dumps(r, sort_keys=True) for r in rows}
by = {r["Name"]: r for r in rows}
by["Wolf"] = {"Name": "Wolf", "FriendlyFactions": ["Wolf"],
              "EnemyFactions": ["Player", "Human", "Bandit", "SmallAnimals", "Chickens", "Pigs"]}
for n in ("Player", "Human", "Bandit"):
    if "Wolf" not in by[n]["EnemyFactions"]:
        by[n]["EnemyFactions"].append("Wolf")
ok = lib.fill_data_table_from_json_string(dt, json.dumps(list(by.values())))
back = {r["Name"]: r for r in json.loads(lib.export_data_table_to_json_string(dt))}
if back.get("Wolf", {}).get("FriendlyFactions") != ["Wolf"]:
    raise RuntimeError(f"{TAG}: Zeile Wolf nicht übernommen (Enum-Wert „Wolf“ fehlt?) – Tabelle NICHT gespeichert")
for n, txt in before.items():   # fremde Zeilen dürfen sich nur um den Feind Wolf ändern
    r = dict(back[n]); r["EnemyFactions"] = [f for f in r["EnemyFactions"] if f != "Wolf"]
    if json.dumps(r, sort_keys=True) != txt:
        raise RuntimeError(f"{TAG}: Zeile {n} unerwartet verändert – Sicherung einspielen")
dt.modify()
print(TAG, "DT_Relationships gefüllt", ok, "gespeichert", eal.save_loaded_asset(dt, only_if_is_dirty=False))
print(TAG, "Wolf", back["Wolf"], "Bandit-Feinde", back["Bandit"]["EnemyFactions"])
```

- [ ] **Step 5: Werte- und Beutezeile eintragen**

In `Tools/archiv-altes-ash/setup_bandits.py` im Dict `ROWS` (Zeile mit `"Ash_BanditTraining"`) **eine** Zeile ergänzen, damit ein späterer Lauf die Wolfszeile nicht löscht (das Skript füllt die Tabelle immer komplett):

```python
        "Ash_BanditTraining": {"MaxHealth": 5000, "Damage": -14},
        # Paket 7d (Plan 2026-10-10): Wolf 80 Leben (Plan Teil 1 Task 7); Biss-Schaden kommt aus AC_AshWolf.BiteDamage, nicht von hier
        "Ash_Wolf": {"MaxHealth": 80, "Damage": 0}}
```
(die schließende Klammer der alten letzten Zeile entsprechend versetzen).

In `Tools/ash_tables/ash_loot_slice.csv` am Ende anhängen:

```
Ash_Wolf_Carcass,Usable_RawMeat:1:2-3;Ash_Fur:1:1-2;Ash_Bone:1:2-3;Ash_Sinew:1:1-2
```

- [ ] **Step 6: Ausführen**

```bash
PY="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/setup_wolf_data.py" --project Ash --timeout 120
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/setup_bandits.py" --project Ash --timeout 300
"$PY" Tools/ue_remote.py "G:/Game/Tools/ash_tables/apply_loot.py Ash_Wolf_Carcass" --project Ash --timeout 120
```
Expected: `ASH-WOLFDATA … Wolf {… 'FriendlyFactions': ['Wolf'] …}`, `ASH-BANDITSETUP Tabelle gefüllt True [… 'Ash_Wolf']`, `apply_loot` meldet eine geänderte Zeile und keine fremde.

- [ ] **Step 7: Teil `daten` – muss bestehen**

Run: wie Step 2. Expected: `ASH-WOLFCHECK PASSED (0 Fehler)`.
Danach kurz `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_bandits.py werte" ASH-BANDITCHECK` (ein Spieler): Banditen-Werte unverändert → `PASSED`.

- [ ] **Step 8: Protokoll und Commit**

In `docs/reference/esrpg-lehren.md` eine Zeile:

```
| <Datum> | E_Faction, DT_Relationships, DT_LootLists | `E_Faction` + Wert `Wolf` (angehängt, Index 7; Editor-Oberfläche). `DT_Relationships` + Zeile `Wolf` (Freund Wolf, Feind Player/Human/Bandit/SmallAnimals/Chickens/Pigs); `Player`, `Human`, `Bandit` + Feind `Wolf`. `DT_LootLists` + `Ash_Wolf_Carcass` (Quelle `ash_loot_slice.csv`). `Tools/archiv-altes-ash/setup_wolf_data.py`, `apply_loot.py` | Paket 7d Task 2: Wölfe greifen Spieler, Banditen und Tiere an; Kadaver-Beute. Sicherung `Ash/Saved/VendorBackup/<Datum>` |
```
Folgespeicherungen (wie 03.10.: `BP_Character_Base`, `STR_SpawnSettings` … nur neu gespeichert) ebenfalls als Zeile, falls der Editor sie anbietet.

```bash
git add Tools/archiv-altes-ash/check_wolf.py Tools/archiv-altes-ash/setup_wolf_data.py Tools/archiv-altes-ash/setup_bandits.py Tools/ash_tables/ash_loot_slice.csv docs/reference/esrpg-lehren.md Ash/Content/EasySurvivalRPG/Blueprints/Enumerations/E_Faction.uasset Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_Relationships.uasset Ash/Content/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists.uasset Ash/Content/Ash/Characters/Enemies/DT_AshEnemyAttributes.uasset
git commit -m "Paket 7d Task 2: Fraktion Wolf (Feind von Spieler, Banditen, Tieren), Wolf 80 Leben, Kadaver-Beute Fleisch/Fell/Knochen/Sehne; check_wolf daten PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```
(Weitere vom Editor neu gespeicherte ESRPG-Dateien nur nach Blick in `git status` dazunehmen und protokollieren.)

---

### Task 3: Wolf-Figur, Animations-Blueprint, Wolfsfeld

**Files:**
- Create: `Tools/archiv-altes-ash/create_wolf.py`
- Create: `Tools/archiv-altes-ash/add_wolf.mjs` (Abschnitt `figur`; wächst mit Task 4–7)
- Create: `Tools/archiv-altes-ash/setup_wolf_anim.py`
- Create: `Tools/place_wolfsrevier.py`
- Create (Editor): `/Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf`, `/Game/Ash/Characters/Enemies/ABP_AshWolf`, `/Game/Ash/Systems/Combat/AC_AshWolf`
- Modify (Editor): `/Game/Ash/Core/BFL_AshWorld` (+ `DebugSpawn`), Karte `L_AshTests` (Ordner `Wolfsrevier`, ungespeichert bis zur Rücksprache)
- Modify: `Tools/archiv-altes-ash/check_wolf.py` (Teil `aussehen`)

**Interfaces:**
- Consumes: Task 1 V1/V2/V4/V5 (Namen, Maße), Task 2 (`Wolf`, `Ash_Wolf`).
- Produces:
  - `BP_AshEnemy_Wolf` (Kind von `BP_Character_Base`), Variablen Kategorie `Ash|Wolf`: `AshAttributesRow` (DataTableRowHandle = `DT_AshEnemyAttributes:Ash_Wolf`), `AshHitReactNone` (DataTableRowHandle, Wert wie bei den Banditen), **repliziert**: `AshBiteStart` (float), `AshHitStart` (float), `AshHitDir` (int: 0 vorn, 1 links, 2 rechts), `AshDeathStart` (float) – alle Serverzeit (`GetGameTimeinSeconds`), 0 = nie. Bauteil-Variable `AshWolf` (`AC_AshWolf`).
  - `AC_AshWolf` (Bauteil): Funktionen `HideHumanParts()`, `ApplyStats()`; Kategorie `Ash|Wolf`.
  - `ABP_AshWolf` (Skelett `SK_Wolf_Skeleton`): Variablen `WalkAlpha`, `RunAlpha` (float), `Dead` (bool), `LastBiteSeen`, `LastHitSeen` (float); spielt bei Änderung von `AshBiteStart`/`AshHitStart` die Biss-/Treffer-Sequenz als dynamische Montage im `DefaultSlot`, bei `AshDeathStart > 0` die Todes-Pose.
  - `BFL_AshWorld.DebugSpawn(Which: int, Location: Vector) -> Spawned: Actor` (0 Wolf, 1 `BP_AshEnemy_Bandit_Melee`, 2 ESRPG `BP_Character_Pig`), mit KI-Controller – **nur für Prüfskripte**.
  - Testgelände-Ordner `Wolfsrevier`: `Wolfsfeld_Boden`, `Wolfsfeld_Weg`, `Wolfsfeld_Navigation`, TargetPoint `Wolfsfeld_Start` (Prüfplatz `spot()`).

- [ ] **Step 1: Teil `aussehen` in `check_wolf.py` eintragen**

Unter `# ---------- Teile …`:

```python
# Teil aussehen (Task 3): Wolf-Modell statt Jess, ABP, Leben 80, Laufen bewegt die Beine (WalkAlpha/RunAlpha im ABP)
def a_spawn():
    hour(12)
    put(host(), off(spot(), 0, -1800))          # 18 m daneben, außer Sicht (ESRPG 10 m)
    st["w"] = spawn(0, spot())
    st["alpha"] = 0.0


def a_check():
    w = st["w"]
    m = w.get_editor_property("mesh")
    if not m.skeletal_mesh_asset or m.skeletal_mesh_asset.get_name() != "SK_Wolf":
        err(f"Hauptmodell {m.skeletal_mesh_asset and m.skeletal_mesh_asset.get_name()} statt SK_Wolf")
    extra = [c.get_name() for c in w.get_components_by_class(unreal.SkeletalMeshComponent)
             if c != m and c.skeletal_mesh_asset and c.is_visible()]
    if extra:
        err(f"sichtbare Zusatz-Modelle (Jess?) {extra}")
    ai = m.get_anim_instance()
    if not ai or not ai.get_class().get_name().startswith("ABP_AshWolf"):
        err(f"Animations-Blueprint {ai and ai.get_class().get_name()} statt ABP_AshWolf")
    if abs(maxhp(w) - 80.0) > 0.5 or abs(hp(w) - 80.0) > 0.5:
        err(f"Leben {hp(w)}/{maxhp(w)} statt 80/80")
    unreal.AIBlueprintHelperLibrary.simple_move_to_location(w.get_controller(), off(spot(), 0, 1500))

    def watch():
        a = m.get_anim_instance()
        if a:
            st["alpha"] = max(st["alpha"], a.get_editor_property("WalkAlpha") + a.get_editor_property("RunAlpha"))
    st["watch"].append(watch)


def a_walk():
    if st["alpha"] < 0.3:
        err(f"Wolf läuft nicht sichtbar (WalkAlpha+RunAlpha höchstens {st['alpha']:.2f})")
    print(f"{TAG} aussehen: Laufen-Anteil bis {st['alpha']:.2f}, Kapsel {st['w'].capsule_component.get_scaled_capsule_half_height():.0f} cm")


PARTS["aussehen"] = [(6.0, a_spawn), (7.0, a_check), (11.0, a_walk), (11.5, None)]
```

- [ ] **Step 2: Teil `aussehen` laufen lassen – muss scheitern**

Run: `"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_wolf.py aussehen" --project Ash --timeout 60` (direkt, nicht über `run_check.sh` – der Abbruch kommt vor dem Play, run_check würde 5 Minuten auf ein Urteil warten)
Expected: `RuntimeError: Asset fehlt: /Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf` – das erwartete Rot.

- [ ] **Step 3: Assets anlegen – `Tools/archiv-altes-ash/create_wolf.py`**

Die Namen in `BASE_VALUES`, `JESS_PARTS`, `CAPSULE`, `MESH_Z`, `MESH_YAW` laut Vorab-Prüfung V1/V2 eintragen (die Werte unten sind die Vorgaben, falls V1/V2 sie bestätigen).

```python
# Paket 7d Task 3 (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md): Wolf-Figur und Animations-Blueprint.
#   /Game/Ash/Systems/Combat/AC_AshWolf               Bauteil (Logik: Tools/archiv-altes-ash/add_wolf.mjs)
#   /Game/Ash/Characters/Enemies/ABP_AshWolf         Animations-Blueprint auf SK_Wolf_Skeleton (Graph: add_wolf.mjs figur,
#                                                     Sequenzen: setup_wolf_anim.py)
#   /Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf    Kind von ESRPG BP_Character_Base (Rezept ESRPG-Tier-Video,
#     esrpg-community-wissen §1.6): Hauptmodell SK_Wolf + ABP_AshWolf, Jess-Teile leer, Fraktion Wolf, KI Detour-Controller,
#     Werte laut Vorab-Prüfung V2 (docs/archiv/vor-umps/analysis/2026-10-10-paket-7d-wolf-vorabpruefung.md).
# Mehrfach ausführbar (setzt Werte jedes Mal neu). Aufruf: ue_remote.py "G:/Game/Tools/archiv-altes-ash/create_wolf.py" --project Ash --timeout 300
import unreal

TAG = "ASH-WOLF"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
EN = "/Game/Ash/Characters/Enemies"
WOLF = f"{EN}/BP_AshEnemy_Wolf"
ABP = f"{EN}/ABP_AshWolf"
COMP = "/Game/Ash/Systems/Combat/AC_AshWolf"
SK = "/Game/Vendor/AnimalVarietyPack/Wolf/Meshes/SK_Wolf"
CAPSULE = (45.0, 55.0)       # Radius, halbe Höhe (cm) – laut V1
MESH_Z, MESH_YAW = -55.0, -90.0   # laut V1 (Füße auf Kapselboden, Kopf nach +X der Figur)
JESS_PARTS = ["Head", "Body", "Pants", "Hands", "Feet"]   # laut V2: alle Skelett-Bauteile außer CharacterMesh0
BASE_VALUES = {   # Plan-Name: Wert – Namen laut V2-Tabelle ersetzen
    "MeleeDistance": 200.0, "ThreatDistance": 300.0, "AggressionDistance": 3000.0, "ChasingDistance": 4000.0,
    "AlarmRadius": 2000.0,          # Rudel-Alarm: ein angegriffener Wolf ruft die Rudelmitglieder im Umkreis 20 m
    "WalkSpeed": 200.0, "RunSpeed": 500.0, "DestroyCharacterTimer": 30.0,
    "RandomizeMeshes": False, "RandomizeEquipment": False, "DropEquipmentItemsOnDeath": False, "UseEquipmentAttributes": False}


def bp_asset(path, parent_cls, factory=None):
    a = unreal.load_asset(path)
    if not a:
        f = factory or unreal.BlueprintFactory()
        if not factory:
            f.set_editor_property("parent_class", parent_cls)
        folder, name = path.rsplit("/", 1)
        a = tools.create_asset(name, folder, unreal.AnimBlueprint if factory else None, f)
        print(TAG, "angelegt", path)
    return a


def comps(bp):
    out = {}
    for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sdl.get_data(hd)
        o = sdl.get_object(d)
        if o:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (hd, d))
    return out


def own(bp, name):
    """Vorlage des Bauteils, die dem Wolf gehört (nie die ESRPG-Vorlage)."""
    o = sdl.get_object_for_blueprint(comps(bp)[name][1], bp)
    gen = bp.generated_class().get_name()
    if o.get_outer().get_name() not in (gen, f"Default__{gen}"):
        raise RuntimeError(f"{TAG}: Vorlage {name} gehört {o.get_outer().get_name()} – abgebrochen")
    return o


comp = bp_asset(COMP, unreal.ActorComponent)
unreal.BlueprintEditorLibrary.compile_blueprint(comp)
eal.save_loaded_asset(comp, only_if_is_dirty=False)

sk = unreal.load_asset(SK)
af = unreal.AnimBlueprintFactory()
af.set_editor_property("target_skeleton", sk.skeleton)
af.set_editor_property("parent_class", unreal.AnimInstance)
abp = bp_asset(ABP, None, af)
eal.save_loaded_asset(abp, only_if_is_dirty=False)

wolf = bp_asset(WOLF, unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Base").generated_class())
if "AshWolf" not in comps(wolf):
    hd, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=sds.k2_gather_subobject_data_for_blueprint(wolf)[0], new_class=comp.generated_class(), blueprint_context=wolf))
    if not sdl.is_handle_valid(hd):
        raise RuntimeError(f"{TAG}: AshWolf nicht angelegt: {fail}")
    sds.rename_subobject(hd, unreal.Text("AshWolf"))
unreal.BlueprintEditorLibrary.compile_blueprint(wolf)

mesh = own(wolf, "CharacterMesh0")
mesh.set_skeletal_mesh_asset(sk)
mesh.set_editor_property("anim_class", abp.generated_class())
mesh.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, MESH_Z))
mesh.set_editor_property("relative_rotation", unreal.Rotator(roll=0.0, pitch=0.0, yaw=MESH_YAW))
own(wolf, "CollisionCylinder").set_capsule_size(*CAPSULE)
for n in JESS_PARTS:
    p = own(wolf, n)
    p.set_skeletal_mesh_asset(None)
    p.set_editor_property("visible", False)
if "StateWidget" in comps(wolf):   # Lebensbalken (ESRPG) über dem Wolf statt in Menschenhöhe
    own(wolf, "StateWidget").set_editor_property("relative_location", unreal.Vector(0.0, 0.0, CAPSULE[1] + 40.0))

cdo = unreal.get_default_object(wolf.generated_class())
for k, val in BASE_VALUES.items():
    cdo.set_editor_property(k, val)
fcls = type(cdo.get_editor_property("Faction"))
members = {m.name: m for m in fcls} if hasattr(fcls, "__iter__") else {}
cdo.set_editor_property("Faction", members.get("WOLF") or fcls.cast(7))   # Wolf = 8. Wert (Index 7, Task 2)
cdo.set_editor_property("RelationshipsHandle", unreal.DataTableRowHandle(
    data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Relationships"), row_name="Wolf"))
cdo.set_editor_property("LootHandle", unreal.DataTableRowHandle())      # Beute kommt aus dem Kadaver (Task 6)
cdo.set_editor_property("FirstAttackAnims", {})                        # ESRPG-Schlag aus: der Biss kommt aus AC_AshWolf
cdo.set_editor_property("ai_controller_class", unreal.load_asset(
    "/Game/EasySurvivalRPG/Blueprints/AI/Controllers/BP_AIController_Detour").generated_class())   # Ausweichen im Rudel
cdo.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
unreal.BlueprintEditorLibrary.compile_blueprint(wolf)
wolf.modify()
print(TAG, "Wolf gespeichert", eal.save_loaded_asset(wolf, only_if_is_dirty=False))
cdo = unreal.get_default_object(wolf.generated_class())
print(TAG, "Fraktion", cdo.get_editor_property("Faction"), "Beziehungen", cdo.get_editor_property("RelationshipsHandle").row_name,
      "Bauteile", sorted(comps(wolf)))
```

Hinweis: Die Variablen `AshAttributesRow`/`AshHitReactNone` legt `add_wolf.mjs figur` an; ihre Werte setzt der zweite Lauf von `create_wolf.py` in Step 7 (Block unten ans Ende der Datei anfügen):

```python
# Werte der Ash-Variablen (gibt es erst nach add_wolf.mjs figur – beim ersten Lauf fehlen sie, das ist erwartet)
try:
    cdo.set_editor_property("AshAttributesRow", unreal.DataTableRowHandle(
        data_table=unreal.load_asset(f"{EN}/DT_AshEnemyAttributes"), row_name="Ash_Wolf"))
    bb = unreal.get_default_object(unreal.load_asset(f"{EN}/BP_AshEnemy_Bandit_Base").generated_class())
    cdo.set_editor_property("AshHitReactNone", bb.get_editor_property("AshHitReactNone"))
    wolf.modify()
    print(TAG, "Ash-Werte gesetzt, gespeichert", eal.save_loaded_asset(wolf, only_if_is_dirty=False))
except Exception as e:
    print(TAG, "Ash-Variablen noch nicht da (erst add_wolf.mjs figur):", e)
```

- [ ] **Step 4: Logik und Graphen – `Tools/archiv-altes-ash/add_wolf.mjs` (Abschnitt `figur`)**

Kopf: die Zeilen 28–89 aus `Tools/archiv-altes-ash/add_bandit.mjs` wörtlich übernehmen (`url`, `BT`, `rpc`, Sitzungsaufbau, `call`, `graphNames`, `short`, `writeFn`, `compile`, `ensureVars`, `ensureFn`), im Text `ASH-BANDIT` durch `ASH-WOLF` ersetzen; dazu die Zeilen 38–41 aus `Tools/archiv-altes-ash/add_fp_holdpose.mjs` (`info`, `pin`, `idx`, `link`). Darunter:

```js
// Paket 7d (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md): Logik des Wolfs. Abschnitte (Argument):
//   figur   (Task 3) Variablen der Figur, Construction Script leer, AC_AshWolf HideHumanParts/ApplyStats, ABP (Ereignisse +
//           AnimGraph), BFL_AshWorld.DebugSpawn
//   kampf   (Task 4) Biss, Treffer-Richtung, Ziel nachtragen          rudel   (Task 5) Einkreisen, Flucht
//   kadaver (Task 6) Tod -> Kadaver                                    revier  (Task 7) BP_AshWolfDen
// Netz: Biss/Treffer/Tod setzt der Server als replizierte Serverzeit an der Figur; ABP_AshWolf liest sie auf jedem Rechner selbst.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_wolf.mjs <abschnitt|alle>   (Editor offen, kein Play)
const EN = "/Game/Ash/Characters/Enemies";
const WOLF = `${EN}/BP_AshEnemy_Wolf.BP_AshEnemy_Wolf`;
const WOLF_C = `${EN}/BP_AshEnemy_Wolf.BP_AshEnemy_Wolf_C`;
const ABP = `${EN}/ABP_AshWolf.ABP_AshWolf`;
const AW = "/Game/Ash/Systems/Combat/AC_AshWolf.AC_AshWolf";
const BFL = "/Game/Ash/Core/BFL_AshWorld.BFL_AshWorld";
const ANIM = n => `/Game/Vendor/AnimalVarietyPack/Wolf/Animations/${n}.${n}`;
const wolfCat = { category: "Ash|Wolf" };
const ROW = { refPath: "/Script/Engine.DataTableRowHandle" };
const VEC = { refPath: "/Script/CoreUObject.Vector" };
const W = n => `(Variables|Ash|Wolf|Get${n})`;       // eigene Variable der Kategorie Ash|Wolf
const D = n => `(Variables|Default|Get${n})`;         // eigene Variable ohne Kategorie
// Knoten-Kennungen im AnimGraph – laut Vorab-Prüfung V4 (Plan Task 1) ersetzen, falls abweichend
const T = { seq: "Animation|SequencePlayer", blend: "Animation|Blends|Blend", slot: "Animation|Montage|Slot'DefaultSlot'",
  bool: "Animation|Blends|BlendPosesbybool" };

async function figur() {
  // --- Figur: replizierte Zeitwerte (Serverzeit, 0 = nie) und Ash-Werte
  await ensureVars(WOLF, [["AshAttributesRow", ROW, wolfCat], ["AshHitReactNone", ROW, wolfCat],
    ["AshBiteStart", "float", { ...wolfCat, rep: "Replicated" }], ["AshHitStart", "float", { ...wolfCat, rep: "Replicated" }],
    ["AshHitDir", "int", { ...wolfCat, rep: "Replicated" }], ["AshDeathStart", "float", { ...wolfCat, rep: "Replicated" }]]);
  await call("compile_blueprint", { blueprint: { refPath: WOLF }, warnings_as_errors: false });
  // Construction Script der ESRPG-Grundfigur im Kind ohne Parent-Aufruf (Tutorial-Regel 7b): sonst setzt es das Jess-Modell
  const ucs = { refPath: `${WOLF}:UserConstructionScript` };   // Graph-Name laut V2
  for (const n of await call("find_nodes", { graph: ucs, title: "" })) if (!/FunctionEntry/.test(n.refPath)) await call("delete_node", { node: n });

  // --- AC_AshWolf: Jess-Teile aus (jeder Rechner), Werte (Server)
  await writeFn(AW, "HideHumanParts", [], `(fn HideHumanParts ()
  ; jeder Rechner, BeginPlay: alle Skelett-Modelle der ESRPG-Grundfigur außer dem Hauptmodell (SK_Wolf) unsichtbar – die
  ; Vorlage ist schon leer (create_wolf.py), das hier fängt Laufzeit-Setzungen von ESRPG ab
  (Utilities|Casting|CastToCharacter :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToCharacter :Object (Components|GetOwner)))
      (for c (Actor|GetComponentsByClass :self ch :ComponentClass "/Script/Engine.SkeletalMeshComponent")
        (if (!= c (Class|Character|GetMesh :self ch))
          (Rendering|SetVisibility :self c :bNewVisibility false :bPropagateToChildren false))))
    (:CastFailed)))`);
  await writeFn(AW, "ApplyStats", [], `(fn ApplyStats ()
  ; Server, 0,1 s nach BeginPlay (nach dem ESRPG-Attribut-Bauteil): Vorlage Ash_Wolf (80 Leben), neu einlesen, Leben voll.
  ; Bauteil über die Klasse holen (Getter GetAttributesComponent ist mehrdeutig – Lehre 7b)
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind wolf (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (Networking|HasAuthority :self wolf)
        (Utilities|Casting|CastToBP_AttributesComponent :Object (Actor|GetComponentByClass :self wolf :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_AttributesComponent.BP_AttributesComponent_C")
          (:then
            (bind attrs (Utilities|Casting|CastToBP_AttributesComponent :Object (Actor|GetComponentByClass :self wolf :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_AttributesComponent.BP_AttributesComponent_C")))
            (Class|BPAttributesComponent|SetAttributesPreset :self attrs :AttributesPreset (Class|BPAshEnemyWolf|GetAshAttributesRow :self wolf))
            (Class|BPAttributesComponent|InitComponent :self attrs)
            (State|ChangeHealth :self wolf :Value 100000.0 :Percent false))
          (:CastFailed))))
    (:CastFailed)))`);

  // --- ABP_AshWolf: Variablen, Ereignisse
  await ensureVars(ABP, [["WalkAlpha", "float"], ["RunAlpha", "float"], ["Dead", "bool"], ["LastBiteSeen", "float"], ["LastHitSeen", "float"]]);
  await call("compile_blueprint", { blueprint: { refPath: ABP }, warnings_as_errors: false });
  const OWNER = "(Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Animation|TryGetPawnOwner))";
  const MONT = a => `(bind m (Animation|PlaySlotAnimationasDynamicMontage :self self :Asset "${ANIM(a)}" :SlotNodeName "DefaultSlot" :BlendInTime 0.1 :BlendOutTime 0.2 :InPlayRate 1.0))`;
  {
    const graph = { refPath: `${ABP}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBlueprintInitializeAnimation
  ; spät beigetretener Mitspieler: alte Bisse/Treffer nicht nachspielen
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Animation|TryGetPawnOwner)
    (:then
      (bind w ${OWNER})
      (Variables|Default|SetLastBiteSeen (Class|BPAshEnemyWolf|GetAshBiteStart :self w))
      (Variables|Default|SetLastHitSeen (Class|BPAshEnemyWolf|GetAshHitStart :self w)))
    (:CastFailed)))
(event EventBlueprintUpdateAnimation (DeltaTimeX)
  ; jeder Rechner: Tempo -> Mischung Stehen/Gehen/Rennen; replizierte Serverzeiten der Figur -> Biss/Treffer einmal abspielen
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Animation|TryGetPawnOwner)
    (:then
      (bind w ${OWNER})
      (bind speed (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self w)))
      (Variables|Default|SetWalkAlpha (Math|Float|FClamp (/ speed 200.0) 0.0 1.0))
      (Variables|Default|SetRunAlpha (Math|Float|FClamp (/ (- speed 200.0) 300.0) 0.0 1.0))
      (Variables|Default|SetDead (> (Class|BPAshEnemyWolf|GetAshDeathStart :self w) 0.0))
      (if (and (not ${D("Dead")}) (> (Class|BPAshEnemyWolf|GetAshBiteStart :self w) ${D("LastBiteSeen")}))
        (Variables|Default|SetLastBiteSeen (Class|BPAshEnemyWolf|GetAshBiteStart :self w))
        ${MONT("ANIM_Wolf_Bite")})
      (if (and (not ${D("Dead")}) (> (Class|BPAshEnemyWolf|GetAshHitStart :self w) ${D("LastHitSeen")}))
        (Variables|Default|SetLastHitSeen (Class|BPAshEnemyWolf|GetAshHitStart :self w))
        (if (== (Class|BPAshEnemyWolf|GetAshHitDir :self w) 1)
          ${MONT("ANIM_Wolf_GetHitLeft")}
          (else
            (if (== (Class|BPAshEnemyWolf|GetAshHitDir :self w) 2)
              ${MONT("ANIM_Wolf_GetHitRight")}
              (else
                ${MONT("ANIM_Wolf_GetHitFront")}))))))
    (:CastFailed)))` });
  }
  // --- AnimGraph: Stehen -Blend(WalkAlpha)- Gehen -Blend(RunAlpha)- Rennen -> Slot DefaultSlot -> Tod? (Todes-Pose) -> Ausgang
  {
    const graph = { refPath: `${ABP}:AnimGraph` };
    const nodes = await call("find_nodes", { graph, title: "" });
    if (nodes.length > 1) console.log("ASH-WOLF AnimGraph schon gebaut –", nodes.length, "Knoten");
    else {
      const root = nodes[0];
      const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
      // Reihenfolge der Sequenz-Knoten nach Höhe (y) – setup_wolf_anim.py ordnet ihnen so die Sequenzen zu
      const idle = await make(T.seq, -1600, 0), walk = await make(T.seq, -1600, 200), run = await make(T.seq, -1600, 400), death = await make(T.seq, -1600, 600);
      const b1 = await make(T.blend, -1200, 100), b2 = await make(T.blend, -900, 250), slot = await make(T.slot, -600, 250), pick = await make(T.bool, -300, 300);
      const gW = await make("Variables|Default|GetWalkAlpha", -1400, 320), gR = await make("Variables|Default|GetRunAlpha", -1100, 420), gD = await make("Variables|Default|GetDead", -500, 520);
      const [ri, ii, wi, rui, di, b1i, b2i, si, pi, gWi, gRi, gDi] = await Promise.all([root, idle, walk, run, death, b1, b2, slot, pick, gW, gR, gD].map(info));
      const out = n => n.output_pins[0].name;
      await link(idle, ii, out(ii), b1, b1i, "A"); await link(walk, wi, out(wi), b1, b1i, "B"); await link(gW, gWi, out(gWi), b1, b1i, "Alpha");
      await link(b1, b1i, out(b1i), b2, b2i, "A"); await link(run, rui, out(rui), b2, b2i, "B"); await link(gR, gRi, out(gRi), b2, b2i, "Alpha");
      await link(b2, b2i, out(b2i), slot, si, "Source");
      await link(slot, si, out(si), pick, pi, "False Pose"); await link(death, di, out(di), pick, pi, "True Pose");
      await link(gD, gDi, out(gDi), pick, pi, "bActiveValue");
      await link(pick, pi, out(pi), root, ri, "Result");
      console.log("ASH-WOLF AnimGraph gebaut");
    }
  }
  await call("compile_blueprint", { blueprint: { refPath: ABP }, warnings_as_errors: false });

  // --- BFL_AshWorld.DebugSpawn (nur Prüfskripte)
  await writeFn(BFL, "DebugSpawn", [["Which", "int"], ["Location", VEC], ["Spawned", { class: "/Script/Engine.Actor" }, "out"]], `(fn DebugSpawn (Which Location)
  ; NUR für Prüfskripte (Tools/archiv-altes-ash/check_wolf.py): Wolf (0), Banditen-Nahkämpfer (1) oder ESRPG-Schwein (2) im laufenden Spiel
  ; erzeugen, mit KI-Controller. Im Spiel ruft das niemand auf.
  (bind tf (Math|Transform|MakeTransform :Location Location))
  (if (== Which 1)
    (bind b (Game|SpawnActorfromClass :Class "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Melee.BP_AshEnemy_Bandit_Melee_C" :SpawnTransform tf :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
    (Pawn|SpawnDefaultController :self b)
    (return b)
    (else
      (if (== Which 2)
        (bind p (Game|SpawnActorfromClass :Class "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Pig.BP_Character_Pig_C" :SpawnTransform tf :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
        (Pawn|SpawnDefaultController :self p)
        (return p)
        (else
          (bind w (Game|SpawnActorfromClass :Class "${WOLF_C}" :SpawnTransform tf :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
          (Pawn|SpawnDefaultController :self w)
          (return w))))))`);
  await compile(BFL);
}

// BeginPlay von AC_AshWolf: Takte für alle Funktionen, die es schon gibt (die Abschnitte kommen nacheinander, Task 3–6)
const TIMERS = [["ApplyStats", 0.1, false], ["RefreshTarget", 0.3, false], ["BiteTick", 0.1, true], ["RingTick", 0.25, true],
  ["FleeTick", 0.25, true], ["DeathTick", 0.2, true]];
async function beginPlay() {
  const have = await graphNames(AW);
  const graph = { refPath: `${AW}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  const lines = TIMERS.filter(([f]) => have.includes(f))
    .map(([f, t, loop]) => `  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "${f}" :Time ${t} :bLooping ${loop})`);
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (CallFunction|HideHumanParts)
${lines.join("\n")})` });
  await compile(AW);
  await compile(WOLF);
}

const SECTIONS = { figur };
const which = process.argv[2] ?? "alle";
for (const [name, fn] of Object.entries(SECTIONS)) if (which === "alle" || which === name) await fn();
await beginPlay();
console.log("ASH-WOLF fertig");
```

- [ ] **Step 5: Sequenzen ins AnimGraph – `Tools/archiv-altes-ash/setup_wolf_anim.py`**

```python
# Paket 7d Task 3: Sequenzen und Einstellungen der Knoten im AnimGraph von ABP_AshWolf (Knoten legt add_wolf.mjs figur an).
# Sequenz-Knoten nach Höhe sortiert: Stehen, Gehen, Rennen (Schleife), Tod (keine Schleife, hält das letzte Bild).
# „Blend Poses by bool“ startet den Tod beim Umschalten von vorn. Mehrfach ausführbar.
# Aufruf: ue_remote.py "G:/Game/Tools/archiv-altes-ash/setup_wolf_anim.py" --project Ash --timeout 120   (kein Play)
import unreal

TAG = "ASH-WOLFANIM"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
ABP = "/Game/Ash/Characters/Enemies/ABP_AshWolf"
A = "/Game/Vendor/AnimalVarietyPack/Wolf/Animations/"
WANT = [("ANIM_Wolf_IdleBreathe", True), ("ANIM_Wolf_Walk", True), ("ANIM_Wolf_Run", True), ("ANIM_Wolf_Death", False)]
abp = unreal.load_asset(ABP)


def mine(c):
    return sorted([n for n in unreal.ObjectIterator(c) if n.get_outermost() == abp.get_outermost()],
                  key=lambda n: n.get_editor_property("node_pos_y"))


seqs = mine(unreal.AnimGraphNode_SequencePlayer)
if len(seqs) != 4:
    raise RuntimeError(f"{TAG}: {len(seqs)} Sequenz-Knoten statt 4 – erst add_wolf.mjs figur")
for n, (name, loop) in zip(seqs, WANT):
    node = n.get_editor_property("node")
    node.set_editor_property("sequence", unreal.load_asset(A + name))
    node.set_editor_property("loop_animation", loop)
    n.set_editor_property("node", node)
    print(TAG, "Sequenz", name, "Schleife", loop)
for n in mine(unreal.AnimGraphNode_BlendListByBool):
    node = n.get_editor_property("node")
    node.set_editor_property("reset_child_on_activation", True)
    n.set_editor_property("node", node)
unreal.BlueprintEditorLibrary.compile_blueprint(abp)
abp.modify()
print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(abp, only_if_is_dirty=False))
```
Rückfall, falls `set_editor_property("sequence", …)` scheitert (Eigenschaft in 5.8 „gefaltet“): im AnimGraph per `find_node_types` nach „ANIM_Wolf_IdleBreathe“ suchen – der Editor bietet je Sequenz einen fertigen Abspiel-Knoten an; in `add_wolf.mjs` dann statt `T.seq` diese vier Kennungen nehmen (AnimGraph vorher leeren) und hier nur noch Schleife/Reset setzen. Im Ledger vermerken.

- [ ] **Step 6: Wolfsfeld bauen – `Tools/place_wolfsrevier.py`**

```python
"""Wolfsrevier auf L_AshTests (Paket 7d, Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md): Wolfsfeld nördlich der
Kampfecke (Boden 40 x 44 m, Weg von der Kampfecke-Plattform, eigene Navigation), Prüfplatz Wolfsfeld_Start; ab Task 7 zwei
Reviere: Wolfsrevier_Feld (Rudel 2–3) und Wolfsrevier_Raum (ein Wolf, Raum „Später: Tiere“). Ordner „Wolfsrevier“, ersetzt
den Ordner bei jedem Lauf (nichts von Hand darin ändern). SPEICHERT NICHT – speichern nur nach Rücksprache mit S7even.
Aufruf: ue_remote.py "G:/Game/Tools/place_wolfsrevier.py" --project Ash --timeout 120   (L_AshTests offen, kein Play)"""
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
FOLDER = "Wolfsrevier"
TAG = "ASH-WOLFSREVIER"
FIELD_X, FIELD_Y, FIELD_SX, FIELD_SY = 165.0, 42.0, 40.0, 44.0   # m; Kampfecke-Plattform (165, 0) 30 x 30 m – laut V7 ggf. nach Norden
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: L_AshTests ist nicht offen")
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)
floor = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "Ash_Test_Boden")
fmesh = floor.static_mesh_component.static_mesh
fb = fmesh.get_bounds()
fz = floor.get_actor_location().z
top = floor.get_actor_bounds(False)[0].z + floor.get_actor_bounds(False)[1].z


def slab(label, cx, cy, sx, sy):   # wie Tools/place_kampfecke.py
    a = eas.spawn_actor_from_object(fmesh, unreal.Vector(cx * 100, cy * 100, fz), unreal.Rotator(roll=0, pitch=0, yaw=0))
    a.set_actor_scale3d(unreal.Vector(sx * 100 / (fb.box_extent.x * 2), sy * 100 / (fb.box_extent.y * 2), floor.get_actor_scale3d().z))
    o, e = a.get_actor_bounds(False)
    a.set_actor_location(unreal.Vector(cx * 100 - (o.x - a.get_actor_location().x), cy * 100 - (o.y - a.get_actor_location().y), fz), False, False)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


y0 = FIELD_Y - FIELD_SY / 2                     # Südkante des Felds
slab("Wolfsfeld_Boden", FIELD_X, FIELD_Y, FIELD_SX, FIELD_SY)
slab("Wolfsfeld_Weg", FIELD_X, (15.0 + y0) / 2, 4.0, y0 - 15.0 + 1.0)   # Plattform-Nordkante y 15 m bis Feld
nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(FIELD_X * 100, (FIELD_Y - 4.0) * 100, top))
nav.set_actor_scale3d(unreal.Vector((FIELD_SX + 4) * 100 / 200, (FIELD_SY + 12) * 100 / 200, 1000 / 200))
nav.set_actor_label("Wolfsfeld_Navigation")
nav.set_folder_path(FOLDER)
tp = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(FIELD_X * 100, (y0 + 7.0) * 100, top + 100))
tp.set_actor_label("Wolfsfeld_Start")
tp.set_folder_path(FOLDER)
print(f"{TAG} Wolfsfeld bei x {FIELD_X} m, y {y0:.0f}–{y0 + FIELD_SY:.0f} m, Prüfplatz y {y0 + 7:.0f} m")

# ---------- Reviere (ab Task 7, wenn BP_AshWolfDen existiert) ----------
DEN = unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshWolfDen")
if DEN:
    def den(label, x, y, save_id, values):
        d = eas.spawn_actor_from_class(DEN.generated_class(), unreal.Vector(x * 100, y * 100, top + 50))
        d.set_actor_label(label)
        d.set_folder_path(FOLDER)
        d.set_editor_property("SaveID", save_id)            # feste negative SaveID: gehört zur Karte (Muster Banditenlager)
        for k, val in values.items():
            d.set_editor_property(k, val)
        return d
    V = unreal.Vector
    den("Wolfsrevier_Feld", FIELD_X, y0 + FIELD_SY - 8.0, -920001, {   # Rudel 2–3 am Nordende, 29 m vom Prüfplatz
        "PackMin": 2, "PackMax": 3, "PackSpots": [V(300, 0, 0), V(-150, 260, 0), V(-150, -260, 0)],
        "DenRadius": 1200.0, "ActivateRadius": 4500.0, "DeactivateRadius": 8000.0, "HuntRadius": 2500.0})
    den("Wolfsrevier_Raum", 26.0, -26.0, -920002, {                     # Raum „Später: Tiere“ (x 20–32 m, y −39 bis −13 m)
        "PackMin": 1, "PackMax": 1, "PackSpots": [V(0, 0, 0)],
        "DenRadius": 1000.0, "ActivateRadius": 1500.0, "DeactivateRadius": 2500.0, "HuntRadius": 1200.0})
    print(f"{TAG} Reviere gesetzt: Wolfsrevier_Feld, Wolfsrevier_Raum")
print(f"{TAG} NICHT gespeichert – offene Karten: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]}")
```

- [ ] **Step 7: Ausführen (Reihenfolge)**

```bash
PY="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/create_wolf.py" --project Ash --timeout 300
MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_wolf.mjs figur
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/create_wolf.py" --project Ash --timeout 300     # zweiter Lauf: Ash-Werte
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/setup_wolf_anim.py" --project Ash --timeout 120
"$PY" Tools/ue_remote.py "G:/Game/Tools/place_wolfsrevier.py" --project Ash --timeout 120
node .superpowers/sdd/2026-10-08-eigene-gegenstands-bps/dump_graphs.mjs   # Abzüge von AC_AshWolf, ABP_AshWolf, BFL_AshWorld lesen
```
Expected: `ASH-WOLF Wolf gespeichert True`, `ASH-WOLF AnimGraph gebaut`, `ASH-WOLF fertig`, `ASH-WOLFANIM gespeichert True`, `ASH-WOLFSREVIER Wolfsfeld …`. Im Abzug: `ApplyStats` nutzt `BPAshEnemyWolf|GetAshAttributesRow` (nicht eine Banditen-Klasse).

Rückfall (V2: `TryAttack` schlägt trotz leerer `FirstAttackAnims`): in `add_wolf.mjs figur` eine leere Überschreibung anlegen – `add_function_graph` mit dem Namen der ESRPG-Angriffsfunktion laut V2 an `WOLF`, Körper `(return false)`; im Ledger vermerken.

- [ ] **Step 8: Rücksprache Karte**

S7even fragen: „Das Wolfsfeld (Ordner Wolfsrevier, nördlich der Kampfecke) steht im Editor. Darf ich `L_AshTests` speichern? Dabei werden auch deine offenen Änderungen gespeichert.“ Bei Ja: Editor Strg+S. Bei Nein: weiter ohne Speichern (Prüfungen nehmen den Editor-Stand); vor Editor-Neustart erneut fragen bzw. `place_wolfsrevier.py` neu laufen lassen.

- [ ] **Step 9: Teil `aussehen` – muss bestehen**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py aussehen" ASH-WOLFCHECK` (Play auf 1 Spieler)
Expected: `ASH-WOLFCHECK aussehen: Laufen-Anteil bis …` (≥ 0,3) und `ASH-WOLFCHECK PASSED (0 Fehler)`. Ein Kontrollbild (`HighResShot 1` im Play) vom Wolf auf dem Feld in den Ledger: steht er auf dem Boden, Kopf in Laufrichtung?

- [ ] **Step 10: Commit**

```bash
git add Tools/archiv-altes-ash/create_wolf.py Tools/archiv-altes-ash/add_wolf.mjs Tools/archiv-altes-ash/setup_wolf_anim.py Tools/place_wolfsrevier.py Tools/archiv-altes-ash/check_wolf.py Ash/Content/Ash/Characters/Enemies/BP_AshEnemy_Wolf.uasset Ash/Content/Ash/Characters/Enemies/ABP_AshWolf.uasset Ash/Content/Ash/Systems/Combat/AC_AshWolf.uasset Ash/Content/Ash/Core/BFL_AshWorld.uasset
git commit -m "Paket 7d Task 3: Wolf-Figur (SK_Wolf, ABP mit Gehen/Rennen/Tod, ohne Jess), Leben 80, Wolfsfeld auf dem Testgelände, DebugSpawn für Prüfungen; check_wolf aussehen PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```
(`L_AshTests.umap` nur, wenn S7even in Step 8 Ja gesagt hat.)

---

### Task 4: Ziele, Biss, Treffer-Reaktion

**Files:**
- Modify: `Tools/archiv-altes-ash/add_wolf.mjs` (Abschnitt `kampf`)
- Modify: `Tools/archiv-altes-ash/check_wolf.py` (Teile `ziele`, `biss`)

**Interfaces:**
- Consumes: Task 3 (`BP_AshEnemy_Wolf`, Zeitwerte, `AC_AshWolf`, `DebugSpawn`), Task 2 (Fraktion).
- Produces: `AC_AshWolf` Variablen (Kategorie `Ash|Wolf`, Standardwerte): `BiteRange` 190, `BiteMinDot` 0,82 (cos 35°), `BiteCooldown` 3,0, `BiteHitDelay` 0,35, `BiteDamage` 20, `PackBiteGap` 0,8, `HitReactCooldown` 1,5; intern `BiteTarget` (Actor), `PackBlocked` (bool), `LastHitReact` (float), `Fleeing` (bool – wird in Task 5 gesetzt). Funktionen `RefreshTarget()`, `AllowHitReaction() -> Allowed: bool`, `BiteTick()`, `BiteHit()`. `BP_AshEnemy_Wolf.MarkBite()` (Server: `AshBiteStart` = jetzt), Überschreibung `CheckBlocking(DamageData, InstigatedBy, DamageCauser, HitInfo) -> bool`.

- [ ] **Step 1: Teile `ziele` und `biss` eintragen**

```python
# Teil ziele (Task 4): Wolf greift Bandit an, Bandit wehrt sich; Bandit tot -> Wolf lässt ab; Schwein wird angegriffen;
# zwei Wölfe nehmen sich nie gegenseitig; Spieler in 5 m wird Ziel
def z_start():
    hour(12)
    put(host(), off(spot(), 0, -1800))
    st["A"] = spawn(0, spot())
    st["B"] = spawn(1, off(spot(), 600, 0))


def z_bandit():
    A, B = st["A"], st["B"]
    if target(A) != B:
        err(f"Wolf greift den Banditen nicht an (Ziel {target(A) and target(A).get_name()})")
    if target(B) != A:
        err(f"Bandit wehrt sich nicht (Ziel {target(B) and target(B).get_name()})")


def z_bandit_hurt():
    A, B = st["A"], st["B"]
    if hp(B) >= maxhp(B):
        err(f"Bandit nicht gebissen ({hp(B)}/{maxhp(B)})")
    print(f"{TAG} ziele: Bandit {hp(B):.0f}/{maxhp(B):.0f}, Wolf {hp(A):.0f}/{maxhp(A):.0f}")
    heal(A)
    kill(B)


def z_next():
    A = st["A"]
    if not A.get_editor_property("IsAlive"):
        err("Wolf ist im Kampf gegen den Banditen gestorben – Prüfung ungültig")
    if target(A) == st["B"]:
        err("Wolf hält am toten Banditen fest")
    st["P"] = spawn(2, off(spot(), 600, 0))
    st["C"] = spawn(0, off(spot(), -300, 0))


def z_pig():
    A, C, P = st["A"], st["C"], st["P"]
    if st["P"] not in (target(A), target(C)) and P.get_editor_property("IsAlive"):
        err("kein Wolf greift das Schwein an")
    if P.get_editor_property("IsAlive") and hp(P) >= maxhp(P):
        err("Schwein nicht gebissen")
    if target(A) == C or target(C) == A:
        err("Wölfe greifen sich gegenseitig an")
    if P.get_editor_property("IsAlive"):
        kill(P)
    a, f = st["A"], st["A"].get_actor_forward_vector()      # Spieler 5 m VOR Wolf A (Sichtkegel), nicht seitlich
    put(host(), off(a.get_actor_location(), f.x * 500, f.y * 500))


def z_player():
    A, C = st["A"], st["C"]
    if host() not in (target(A), target(C)):
        err("Spieler in 5 m ist kein Ziel")
    if target(A) == C or target(C) == A:
        err("Wölfe greifen sich gegenseitig an")


PARTS["ziele"] = [(6.0, z_start), (14.0, z_bandit), (22.0, z_bandit_hurt), (28.0, z_next), (38.0, z_pig), (46.0, z_player), (46.5, None)]


# Teil biss (Task 4): Bisse 12–28 Schaden, mindestens 2,7 s Abstand; Treffer von links/rechts -> AshHitDir 1/2, Abklingzeit 1,5 s
def b_start():
    hour(12)
    p = host()
    put(p, spot())
    heal(p)
    st["w"] = spawn(0, off(spot(), -400, 0))      # Wolf schaut nach +X (Drehung 0) -> Spieler 4 m vor ihm im Sichtkegel
    st["hp"], st["bites"] = hp(p), []

    def watch():
        now, cur = st["t"], hp(host())
        if cur < st["hp"] - 0.5:
            st["bites"].append((now, st["hp"] - cur))
        st["hp"] = cur
        if cur < 40:
            heal(host())
            st["hp"] = hp(host())
    st["watch"].append(watch)


def b_check():
    st["watch"].clear()
    b = st["bites"]
    print(f"{TAG} biss: {[(round(t, 1), round(d, 1)) for t, d in b]}")
    if len(b) < 3:
        err(f"nur {len(b)} Bisse in 14 s (erwartet ≥ 3)")
    for t, d in b:
        if not 12.0 <= d <= 28.0:
            err(f"Biss {d:.1f} Schaden (erwartet 12–28)")
    gaps = [b[i + 1][0] - b[i][0] for i in range(len(b) - 1)]
    if gaps and min(gaps) < 2.7:
        err(f"Bisse zu dicht ({min(gaps):.2f} s, erwartet ≥ 2,7)")
    if st["w"].get_editor_property("AshBiteStart") <= 0.0:
        err("AshBiteStart nie gesetzt (Mitspieler sähe keinen Biss)")


def side(sign):
    """Spieler 2 m links (sign −1) bzw. rechts (+1) neben den Wolf stellen, dann treffen."""
    def f():
        w = st["w"]
        r = w.get_actor_right_vector()
        loc = w.get_actor_location()
        put(host(), unreal.Vector(loc.x + r.x * 200 * sign, loc.y + r.y * 200 * sign, loc.z))
        hit(w, host(), 10.0)
    return f


def hit_check(want_dir, changed):
    def f():
        w = st["w"]
        hs, hd = w.get_editor_property("AshHitStart"), w.get_editor_property("AshHitDir")
        if changed and hs <= st.get("hs", 0.0):
            err(f"Treffer-Reaktion fehlt (AshHitStart {hs})")
        if not changed and hs != st.get("hs", 0.0):
            err("zweite Treffer-Reaktion innerhalb der Abklingzeit")
        if changed and hd != want_dir:
            err(f"Treffer-Richtung {hd} statt {want_dir}")
        st["hs"] = hs
    return f


PARTS["biss"] = [(6.0, b_start), (20.0, b_check), (20.5, side(-1)), (21.0, hit_check(1, True)), (21.2, side(-1)),
                 (21.6, hit_check(1, False)), (23.0, side(1)), (23.5, hit_check(2, True)), (24.0, None)]
```

- [ ] **Step 2: Laufen lassen – müssen scheitern**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py ziele" ASH-WOLFCHECK` und `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py biss" ASH-WOLFCHECK`
Expected: `ziele` – `FEHLER Bandit nicht gebissen`; `biss` – `FEHLER nur 0 Bisse in 14 s`, `AshBiteStart nie gesetzt`, `Treffer-Reaktion fehlt`; beide `FAILED`.

- [ ] **Step 3: Abschnitt `kampf` in `add_wolf.mjs`**

Vor `const SECTIONS` einfügen und `SECTIONS` zu `{ figur, kampf }` erweitern:

```js
async function kampf() {
  await ensureVars(AW, [["BiteRange", "float", wolfCat], ["BiteMinDot", "float", wolfCat], ["BiteCooldown", "float", wolfCat],
    ["BiteHitDelay", "float", wolfCat], ["BiteDamage", "float", wolfCat], ["PackBiteGap", "float", wolfCat],
    ["HitReactCooldown", "float", wolfCat], ["BiteTarget", { class: "/Script/Engine.Actor" }], ["PackBlocked", "bool"],
    ["LastHitReact", "float"], ["Fleeing", "bool"]]);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  await writeFn(WOLF, "MarkBite", [], `(fn MarkBite ()
  ; Server: Biss beginnt jetzt – repliziert, ABP_AshWolf spielt ANIM_Wolf_Bite auf jedem Rechner
  (Variables|Ash|Wolf|SetAshBiteStart (Utilities|Time|GetGameTimeinSeconds)))`);
  await compile(WOLF);
  await writeFn(AW, "RefreshTarget", [], `(fn RefreshTarget ()
  ; Server, 0,3 s nach BeginPlay (ESRPG-Rennen, Review 7b 06.10.): ein Ziel aus den ersten 0,1 s steht nur an der Figur, nicht im
  ; Blackboard -> nachtragen (Threat + Target), sonst läuft der Wolf mit, greift aber nie an
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (if (and (Networking|HasAuthority :self ch) (Class|BPCharacterBase|GetIsAlive :self ch))
        (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self ch)
          (:"Is Valid"
            (bind bb (AI|GetBlackboard :Target ch))
            (Utilities|IsValid (AI|Components|Blackboard|GetValueasObject :self bb :KeyName (Utilities|Name|MakeLiteralName "TargetActor"))
              (:"Is Not Valid"
                (AI|Components|Blackboard|SetValueasObject :self bb :KeyName (Utilities|Name|MakeLiteralName "ThreatActor") :ObjectValue (Class|BPCharacterBase|GetTargetActor :self ch))
                (AI|Components|Blackboard|SetValueasObject :self bb :KeyName (Utilities|Name|MakeLiteralName "TargetActor") :ObjectValue (Class|BPCharacterBase|GetTargetActor :self ch))))))))
    (:CastFailed)))`);
  await writeFn(AW, "AllowHitReaction", [["Allowed", "bool", "out"]], `(fn AllowHitReaction ()
  ; Server, bei jedem Treffer: Reaktion nur, wenn die letzte mindestens HitReactCooldown s her ist (kein Dauer-Zucken)
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (>= (- now ${D("LastHitReact")}) ${W("HitReactCooldown")})
    (Variables|Default|SetLastHitReact now)
    (return true)
    (else
      (return false))))`);
  await writeFn(AW, "BiteTick", [], `(fn BiteTick ()
  ; Server, alle 0,1 s: lebt, flieht nicht, Abklingzeit vorbei, Ziel lebt, in BiteRange und vor dem Maul (BiteMinDot) und im
  ; Rudel hat in den letzten PackBiteGap s niemand dasselbe Ziel gebissen -> Biss beginnt (Zeitwert für die Animation),
  ; Schaden folgt nach BiteHitDelay (BiteHit), damit Block und Rolle eine Chance haben
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (bind now (Utilities|Time|GetGameTimeinSeconds))
      (if (and (and (Networking|HasAuthority :self w) (Class|BPCharacterBase|GetIsAlive :self w))
               (and (not ${D("Fleeing")}) (>= (- now (Class|BPAshEnemyWolf|GetAshBiteStart :self w)) ${W("BiteCooldown")})))
        (Utilities|Casting|CastToBP_Character_Base :Object (Class|BPCharacterBase|GetTargetActor :self w)
          (:then
            (bind tgt (Utilities|Casting|CastToBP_Character_Base :Object (Class|BPCharacterBase|GetTargetActor :self w)))
            (bind to (- (Transformation|GetActorLocation :self tgt) (Transformation|GetActorLocation :self w)))
            (bind facing (Math|Vector|Dot (Math|Vector|Normalize2D to) (Transformation|GetActorForwardVector :self w)))
            (if (and (and (Class|BPCharacterBase|GetIsAlive :self tgt) (<= (Math|Vector|VectorLengthXY to) ${W("BiteRange")}))
                     (>= facing ${W("BiteMinDot")}))
              ; Rudel: hat ein anderer Wolf dasselbe Ziel gerade gebissen?
              (Variables|Default|SetPackBlocked false)
              (for b (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
                (if (and (!= b w) (== (Class|BPCharacterBase|GetTargetActor :self b) tgt))
                  (if (< (- now (Class|BPAshEnemyWolf|GetAshBiteStart :self b)) ${W("PackBiteGap")})
                    (Variables|Default|SetPackBlocked true))))
              (if (not ${D("PackBlocked")})
                (Variables|Default|SetBiteTarget tgt)
                (Class|BPAshEnemyWolf|MarkBite :self w)
                (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "BiteHit" :Time ${W("BiteHitDelay")} :bLooping false))))
          (:CastFailed))))
    (:CastFailed)))`);
  await writeFn(AW, "BiteHit", [], `(fn BiteHit ()
  ; Server, BiteHitDelay s nach Biss-Beginn: lebt der Wolf noch, flieht nicht, und ist das Ziel noch nah (BiteRange + 60 cm)
  ; und grob vorn -> Schaden über den ESRPG-Schadensweg (Block, Rolle, Rüstung wirken wie bei jedem Treffer)
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (and (Class|BPCharacterBase|GetIsAlive :self w) (not ${D("Fleeing")}))
        (Utilities|IsValid ${D("BiteTarget")}
          (:"Is Valid"
            (bind to (- (Transformation|GetActorLocation :self ${D("BiteTarget")}) (Transformation|GetActorLocation :self w)))
            (if (and (<= (Math|Vector|VectorLengthXY to) (+ ${W("BiteRange")} 60.0))
                     (>= (Math|Vector|Dot (Math|Vector|Normalize2D to) (Transformation|GetActorForwardVector :self w)) 0.5))
              (DamageSystemLibrary|ApplyDamage|ApplyAdvancedPointDamage :DamagedActor ${D("BiteTarget")}
                :DamageData (DamageSystemLibrary|MakeDamageData|MakeCommonDamageData :Damage ${W("BiteDamage")} :DamageTypeClass "/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee.BP_DamageType_Melee_C")
                :HitFromDirection (Transformation|GetActorLocation :self w) :EventInstigator (Pawn|GetController :self w) :DamageCauser w))))))
    (:CastFailed)))`);
  // Treffer am Wolf: nie ESRPG-Block, Freunde zählen nicht, Reaktion nach Richtung über AshHitStart/AshHitDir (ABP spielt sie)
  if (!(await graphNames(WOLF)).includes("CheckBlocking")) await call("add_function_graph", { blueprint: { refPath: WOLF }, graph_name: "CheckBlocking" });
  await writeFn(WOLF, "CheckBlocking", [], `(fn CheckBlocking (DamageData InstigatedBy DamageCauser HitInfo)
  ; ESRPG-Treffer-Animation (Jess) leer lassen – die Wolfs-Reaktion spielt ABP_AshWolf aus AshHitStart/AshHitDir
  (Utilities|Map|Add (Variables|Settings|Anims|GetHitReactionAnims) (Variables|State|Interactions|GetStance) (Variables|Ash|Wolf|GetAshHitReactNone))
  (if (AI|TargetIsFriendly DamageCauser)
    (return true)
    (else
      ; erst prüfen, ob der Treffer überhaupt unterbricht, dann die Abklingzeit fragen (sie merkt sich die Zeit – Review 7b 06.10.)
      (if (DamageSystemLibrary|DamageProperties|DoesDamageInterruptAnimations DamageData)
        (bind allowed (Class|ACAshWolf|AllowHitReaction :self (Variables|Default|GetAshWolf)))
        (if allowed
          (Utilities|IsValid DamageCauser
            (:"Is Valid"
              ; Richtung des Angreifers: vorn (Kegel ±45°), sonst links/rechts nach Seite; erst Richtung, dann Zeit (ABP liest beide)
              (bind to (Math|Vector|Normalize2D (- (Transformation|GetActorLocation :self DamageCauser) (Transformation|GetActorLocation))))
              (bind f (Math|Vector|Dot to (Transformation|GetActorForwardVector)))
              (bind r (Math|Vector|Dot to (Transformation|GetActorRightVector)))
              (Variables|Ash|Wolf|SetAshHitDir (select (>= f 0.7) 0 (select (< r 0.0) 1 2)))
              (Variables|Ash|Wolf|SetAshHitStart (Utilities|Time|GetGameTimeinSeconds))
              (return false))
            (:"Is Not Valid"
              (Variables|Ash|Wolf|SetAshHitDir 0)
              (Variables|Ash|Wolf|SetAshHitStart (Utilities|Time|GetGameTimeinSeconds))
              (return false)))
          (else
            (return false)))
        (else
          (return false))))))`);
  await compile(WOLF);
}
```

Standardwerte setzen: in `Tools/archiv-altes-ash/create_wolf.py` am Ende anfügen (läuft bei jedem Lauf, überspringt fehlende Variablen):

```python
# AC_AshWolf-Werte (Task 4–6; fehlende Variablen gibt es erst nach dem jeweiligen add_wolf.mjs-Abschnitt)
AW_VALUES = {"BiteRange": 190.0, "BiteMinDot": 0.82, "BiteCooldown": 3.0, "BiteHitDelay": 0.35, "BiteDamage": 20.0,
             "PackBiteGap": 0.8, "HitReactCooldown": 1.5, "RingRadius": 170.0, "RingSpin": 12.0,
             "FleeBelowHealth": 0.25, "FleeDistance": 3000.0, "CarcassDelay": 1.6}   # CarcassDelay = Länge ANIM_Wolf_Death + 0,1 (V1)
acdo = unreal.get_default_object(unreal.load_asset(COMP).generated_class())
for k, val in AW_VALUES.items():
    try:
        acdo.set_editor_property(k, val)
    except Exception:
        print(TAG, "AC_AshWolf ohne", k, "(Abschnitt noch nicht gebaut)")
unreal.EditorAssetLibrary.save_loaded_asset(unreal.load_asset(COMP), only_if_is_dirty=False)
```

- [ ] **Step 4: Ausführen**

```bash
MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_wolf.mjs kampf
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/create_wolf.py" --project Ash --timeout 300
node .superpowers/sdd/2026-10-08-eigene-gegenstands-bps/dump_graphs.mjs
```
Expected: `ASH-WOLF fertig`; im Abzug von `AC_AshWolf:EventGraph` Takte `ApplyStats`, `RefreshTarget`, `BiteTick`; `CheckBlocking` ruft `ACAshWolf|AllowHitReaction` (nicht `ACAshBandit`).

- [ ] **Step 5: Teile `ziele` und `biss` – müssen bestehen**

Run: wie Step 2. Expected: beide `ASH-WOLFCHECK PASSED (0 Fehler)`; `biss` zeigt 3–5 Bisse à 12–28.
Danach Banditen-Gegenprobe (Fraktion geändert): `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_bandits.py alarm" ASH-BANDITCHECK` → `PASSED`.

- [ ] **Step 6: Commit**

```bash
git add Tools/archiv-altes-ash/add_wolf.mjs Tools/archiv-altes-ash/create_wolf.py Tools/archiv-altes-ash/check_wolf.py Ash/Content/Ash/Characters/Enemies/BP_AshEnemy_Wolf.uasset Ash/Content/Ash/Systems/Combat/AC_AshWolf.uasset
git commit -m "Paket 7d Task 4: Wolf beißt Spieler, Banditen und Tiere (20 Schaden, 3 s je Wolf, 0,8 s im Rudel), Treffer-Reaktion nach Richtung, repliziert über Serverzeit; check_wolf ziele/biss PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 5: Einkreisen und Flucht

**Files:**
- Modify: `Tools/archiv-altes-ash/add_wolf.mjs` (Abschnitt `rudel`)
- Modify: `Tools/archiv-altes-ash/check_wolf.py` (Teile `einkreisen`, `flucht`)

**Interfaces:**
- Consumes: Task 4 (`BiteTick`, `Fleeing`, `AshBiteStart`).
- Produces: `AC_AshWolf` Variablen `RingRadius` 170, `RingSpin` 12 (°/s), `FleeBelowHealth` 0,25, `FleeDistance` 3000; intern `SlotIndex`, `SlotCount` (int), `Repositioning` (bool), `RepoStart`, `RepoEnd` (float), `RepoGoal` (Vector), `FleeFrom` (Actor). Funktionen `RingTick()`, `FleeTick()`.

- [ ] **Step 1: Teile eintragen**

```python
# Teil einkreisen (Task 5): drei Wölfe um den stehenden Spieler – Nachbarn ≥ 50° auseinander, mindestens 2 verschiedene beißen,
# zwei Bisse des Rudels nie dichter als 0,7 s
def e_start():
    hour(12)
    p = host()
    put(p, spot())
    st["ws"] = [spawn(0, off(spot(), -500, 0)), spawn(0, off(spot(), -250, 430)), spawn(0, off(spot(), -250, -430))]   # alle westlich, Blick +X zum Spieler
    st["last"] = {w.get_name(): 0.0 for w in st["ws"]}
    st["bites"] = []
    st["next_heal"] = 0.0

    def watch():
        for w in st["ws"]:
            b = w.get_editor_property("AshBiteStart")
            if b > st["last"][w.get_name()]:
                st["last"][w.get_name()] = b
                st["bites"].append((b, w.get_name()))
        if st["t"] >= st["next_heal"]:
            heal(host())
            st["next_heal"] = st["t"] + 1.0
    st["watch"].append(watch)


def e_check():
    st["watch"].clear()
    p = host().get_actor_location()
    near = [w for w in st["ws"] if w.get_editor_property("IsAlive") and w.get_distance_to(host()) < 400]
    ang = sorted(math.degrees(math.atan2(w.get_actor_location().y - p.y, w.get_actor_location().x - p.x)) % 360 for w in near)
    gaps = [(ang[(i + 1) % len(ang)] - ang[i]) % 360 for i in range(len(ang))] if len(ang) > 1 else []
    bites = sorted(st["bites"])
    pack_gaps = [bites[i + 1][0] - bites[i][0] for i in range(len(bites) - 1)]
    print(f"{TAG} einkreisen: Winkel {[round(a) for a in ang]}, Abstände {[round(g) for g in gaps]}, Bisse {[(round(t, 1), n[-4:]) for t, n in bites]}")
    if len(near) < 3:
        err(f"nur {len(near)} Wölfe näher als 4 m am Spieler")
    if gaps and min(gaps) < 50:
        err(f"Wölfe stehen zu dicht nebeneinander ({min(gaps):.0f}°, erwartet ≥ 50°)")
    if len({n for _, n in bites}) < 2:
        err("weniger als zwei Wölfe haben gebissen")
    if pack_gaps and min(pack_gaps) < 0.7:
        err(f"zwei Rudel-Bisse in {min(pack_gaps):.2f} s (erwartet ≥ 0,7)")
    if any(target(a) == b for a in st["ws"] for b in st["ws"]):
        err("Wölfe greifen sich gegenseitig an")


PARTS["einkreisen"] = [(6.0, e_start), (22.0, e_check), (22.5, None)]


# Teil flucht (Task 5): Wolf unter 25 % Leben flieht (≥ 8 m mehr Abstand in 6 s) und beißt nicht mehr
def f_start():
    hour(12)
    p = host()
    put(p, spot())
    heal(p)
    st["w"] = spawn(0, off(spot(), -400, 0))      # Wolf schaut nach +X (Drehung 0) -> Spieler 4 m vor ihm im Sichtkegel


def f_wound():
    w = st["w"]
    if target(w) != host():
        err("Wolf hat den Spieler vor der Verwundung nicht als Ziel")
    w.call_method("ChangeHealth", (-65.0, False, None))      # 80 -> 15 (< 25 %)
    st["d0"], st["b0"] = w.get_distance_to(host()), w.get_editor_property("AshBiteStart")


def f_check():
    w = st["w"]
    d = w.get_distance_to(host())
    print(f"{TAG} flucht: Abstand {st['d0'] / 100:.1f} -> {d / 100:.1f} m, flieht {w.get_editor_property('AshWolf').get_editor_property('Fleeing')}")
    if not w.get_editor_property("AshWolf").get_editor_property("Fleeing"):
        err("Wolf flieht nicht")
    if d - st["d0"] < 800:
        err(f"Abstand nur um {(d - st['d0']) / 100:.1f} m gewachsen (erwartet ≥ 8 m)")
    if w.get_editor_property("AshBiteStart") > st["b0"] + 0.5:
        err("Wolf beißt nach Fluchtbeginn")


PARTS["flucht"] = [(6.0, f_start), (10.0, f_wound), (16.0, f_check), (16.5, None)]
```

- [ ] **Step 2: Laufen lassen – müssen scheitern**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py einkreisen" ASH-WOLFCHECK`, `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py flucht" ASH-WOLFCHECK`
Expected: `einkreisen` – `Wölfe stehen zu dicht nebeneinander` (ESRPG-Nahkampf läuft alle auf einen Punkt) oder `zwei Rudel-Bisse …` fehlt nicht, aber Winkel rot; `flucht` – `Wolf flieht nicht`. Beide `FAILED`.

- [ ] **Step 3: Abschnitt `rudel` in `add_wolf.mjs`**

Vor `const SECTIONS` einfügen, `SECTIONS` zu `{ figur, kampf, rudel }` erweitern:

```js
async function rudel() {
  await ensureVars(AW, [["RingRadius", "float", wolfCat], ["RingSpin", "float", wolfCat], ["FleeBelowHealth", "float", wolfCat],
    ["FleeDistance", "float", wolfCat], ["SlotIndex", "int"], ["SlotCount", "int"], ["Repositioning", "bool"], ["RepoStart", "float"],
    ["RepoEnd", "float"], ["RepoGoal", VEC], ["FleeFrom", { class: "/Script/Engine.Actor" }]]);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  // Muster AC_AshBandit.SpreadTick (7b, geprüft): Plätze im Ring um das Ziel, Baum pausieren statt KI aus. Unterschied: der Ring
  // dreht sich langsam (RingSpin °/s) -> das Rudel umkreist das Ziel; gebissen wird aus dem Ring (BiteTick).
  // ponytail: Ring-Logik doppelt zu AC_AshBandit.SpreadTick – zusammenlegen, wenn eine dritte Gegnerart sie braucht.
  await writeFn(AW, "RingTick", [], `(fn RingTick ()
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (bind now (Utilities|Time|GetGameTimeinSeconds))
      (if ${D("Repositioning")}
        ; unterwegs zum Platz: angekommen (< 0,6 m waagrecht), 2 s um, Flucht oder tot -> Baum wieder an
        (if (or (< (Math|Vector|VectorLengthXY (- (Transformation|GetActorLocation :self ch) ${D("RepoGoal")})) 60.0)
                (or (> (- now ${D("RepoStart")}) 2.0) (or ${D("Fleeing")} (not (Class|BPCharacterBase|GetIsAlive :self ch)))))
          (Variables|Default|SetRepositioning false)
          (Variables|Default|SetRepoEnd now)
          (AI|ClearFocus :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)))
          (if (and (Class|BPCharacterBase|GetIsAlive :self ch) (not ${D("Fleeing")}))
            (AI|EnableAI :self ch)))
        (else
          (if (and (and (Networking|HasAuthority :self ch) (Class|BPCharacterBase|GetIsAlive :self ch))
                   (and (Class|BPCharacterBase|GetIsEnabledAI :self ch) (not ${D("Fleeing")})))
            (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self ch)
              (:"Is Valid"
                (bind tgt (Class|BPCharacterBase|GetTargetActor :self ch))
                ; Plätze: alle lebenden Wölfe mit demselben Ziel (KI an), Reihenfolge der Welt
                (Variables|Default|SetSlotIndex -1)
                (Variables|Default|SetSlotCount 0)
                (for b (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
                  (if (and (Class|BPCharacterBase|GetIsAlive :self b)
                           (and (== (Class|BPCharacterBase|GetTargetActor :self b) tgt) (or (Class|BPCharacterBase|GetIsEnabledAI :self b) (== b ch))))
                    (if (== b ch)
                      (Variables|Default|SetSlotIndex ${D("SlotCount")}))
                    (Variables|Default|SetSlotCount (+ ${D("SlotCount")} 1))))
                (bind dist (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self ch) (Transformation|GetActorLocation :self tgt)))
                ; nur nah am Ziel (≤ 4 m), nicht im Biss (0,8 s nach Biss-Beginn), höchstens alle 2 s neu
                (if (and (and (<= dist 400.0) (and (>= ${D("SlotCount")} 2) (>= ${D("SlotIndex")} 0)))
                         (and (> (- now (Class|BPAshEnemyWolf|GetAshBiteStart :self ch)) 0.8) (> (- now ${D("RepoEnd")}) 2.0)))
                  (bind yaw (+ (/ (* 360.0 ${D("SlotIndex")}) ${D("SlotCount")}) (* now ${W("RingSpin")})))
                  (bind (slot onnav) (AI|Navigation|ProjectPointtoNavigation
                    :Point (+ (Transformation|GetActorLocation :self tgt) (Math|Vector|RotateVectorAroundAxis :InVect (Math|Vector|MakeVector :X ${W("RingRadius")} :Y 0.0 :Z 0.0) :AngleDeg yaw :Axis (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 1.0)))
                    :QueryExtent (Math|Vector|MakeVector :X 100.0 :Y 100.0 :Z 200.0)))
                  (if (and onnav (> (Math|Vector|VectorLengthXY (- (Transformation|GetActorLocation :self ch) slot)) 90.0))
                    (bind bb (AI|GetBlackboard :Target ch))
                    (if (Utilities|IsValidClass (Utilities|GetClass bb))
                      (Variables|Default|SetRepoGoal slot)
                      (Variables|Default|SetRepoStart now)
                      (Variables|Default|SetRepositioning true)
                      ; Baum pausieren (Merkzettel IsEnabledAI), Blick aufs Ziel -> seitlich laufen, nicht wegdrehen
                      (AI|Components|Blackboard|SetValueasBool :self bb :KeyName (Utilities|Name|MakeLiteralName "IsEnabledAI") :BoolValue false)
                      (AI|SetFocus :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)) :NewFocus tgt)
                      (AI|Navigation|SimpleMovetoLocation :Controller (Pawn|GetController :self ch) :Goal slot)))))))))))
    (:CastFailed)))`);
  // Muster AC_AshBandit.FleeTick (7b, geprüft, Handtest 06.10.): KI und Wahrnehmung aus, Ziel löschen, in 8-m-Etappen weg,
  // Blick in Laufrichtung; kein Zurück in den Kampf. ponytail: doppelt zu AC_AshBandit.FleeTick – zusammenlegen wie oben.
  await writeFn(AW, "FleeTick", [], `(fn FleeTick ()
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (if (and (Networking|HasAuthority :self ch) (Class|BPCharacterBase|GetIsAlive :self ch))
        (if (and (not ${D("Fleeing")})
                 (< (Class|BPCharacterBase|GetHealth :self ch) (* (Class|BPCharacterBase|GetMaxHealth :self ch) ${W("FleeBelowHealth")})))
          (Variables|Default|SetFleeing true)
          (AI|DisableAI :self ch)
          (Animation|StopAnimMontage :self ch)
          (Class|BPCharacterBase|SetShouldRun :self ch :ShouldRun true)
          (Class|BPCharacterBase|SetIsEnabledPerception :self ch :IsEnabledPerception false)
          (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self ch)
            (:"Is Valid"
              (Variables|Default|SetFleeFrom (Class|BPCharacterBase|GetTargetActor :self ch))
              (AI|ClearTargetActor :self ch)
              (AI|ClearThreatActor :self ch))
            (:"Is Not Valid"
              (Variables|Default|SetFleeFrom (Game|GetPlayerPawn :PlayerIndex 0))
              (AI|ClearThreatActor :self ch)))
          (else
            (if ${D("Fleeing")}
              (if (Class|BPCharacterBase|GetIsEnabledAI :self ch)
                (AI|DisableAI :self ch))
              (AI|ClearTargetActor :self ch)
              (Utilities|IsValid ${D("FleeFrom")}
                (:"Is Valid"
                  (bind away (- (Transformation|GetActorLocation :self ch) (Transformation|GetActorLocation :self ${D("FleeFrom")})))
                  (bind (navpoint onnav) (AI|Navigation|ProjectPointtoNavigation
                    :Point (+ (Transformation|GetActorLocation :self ch) (* (Math|Vector|Normalize away) 800.0))
                    :QueryExtent (Math|Vector|MakeVector :X 600.0 :Y 600.0 :Z 300.0)))
                  (if (and onnav (< (Math|Vector|VectorLength away) ${W("FleeDistance")}))
                    (AI|Navigation|SimpleMovetoLocation :Controller (Pawn|GetController :self ch) :Goal navpoint)
                    (AI|SetFocalPoint :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)) :FP navpoint)))))))))
    (:CastFailed)))`);
}
```

- [ ] **Step 4: Ausführen**

```bash
MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_wolf.mjs rudel
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/create_wolf.py" --project Ash --timeout 300
node .superpowers/sdd/2026-10-08-eigene-gegenstands-bps/dump_graphs.mjs
```
Expected: `ASH-WOLF fertig`; im BeginPlay-Abzug zusätzlich `RingTick`, `FleeTick`.

- [ ] **Step 5: Teile `einkreisen`, `flucht` und Gegenprobe `biss` – müssen bestehen**

Run: wie Step 2, dazu `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py biss" ASH-WOLFCHECK`.
Expected: alle drei `PASSED`. Schwankt `einkreisen` an der 50°-Grenze (wie 7b „verteilen“), zwei weitere Läufe; 2 von 3 grün → Ruling im Ledger mit den Messwerten, Handtest-Punkt w7d-2 entscheidet.

- [ ] **Step 6: Commit**

```bash
git add Tools/archiv-altes-ash/add_wolf.mjs Tools/archiv-altes-ash/create_wolf.py Tools/archiv-altes-ash/check_wolf.py Ash/Content/Ash/Systems/Combat/AC_AshWolf.uasset
git commit -m "Paket 7d Task 5: Rudel kreist das Ziel ein (Ring 1,7 m, dreht langsam), Bisse abwechselnd; Flucht unter 25 % Leben; check_wolf einkreisen/flucht/biss PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 6: Tod und Kadaver

**Files:**
- Create (Editor): `/Game/Ash/Items/BP_AshCarcass_Wolf`
- Create: `Tools/archiv-altes-ash/create_wolf_carcass.py`
- Modify: `Tools/archiv-altes-ash/add_wolf.mjs` (Abschnitt `kadaver`)
- Modify: `Tools/archiv-altes-ash/check_wolf.py` (Teil `kadaver`)

**Interfaces:**
- Consumes: Task 2 (`Ash_Wolf_Carcass`), Task 3 (`AshDeathStart`, ABP-Todespose), Task 1 V3 (Name des Sack-Bauteils).
- Produces: `BP_AshCarcass_Wolf` (Kind von `BP_AshCarcass`): Bauteil `AshWolfBody` (SkeletalMesh `SK_Wolf`, Einzel-Animation `ANIM_Wolf_Death` am letzten Bild), Sack unsichtbar, `InitialLootHandle` = `DT_LootLists:Ash_Wolf_Carcass`, `ContainerName` „Wolf“; erbt Messer-Pflicht und 30 min Verwesung. `AC_AshWolf`: `CarcassDelay` (float), `DeathTick()`, `SpawnCarcass()`; `BP_AshEnemy_Wolf.MarkDeath()`.

- [ ] **Step 1: Teil `kadaver` eintragen**

```python
# Teil kadaver (Task 6): Wolf stirbt mitten im Biss -> kein Schaden danach; Todes-Pose (AshDeathStart, ABP Dead); danach genau
# ein Kadaver mit Wolf-Modell, ohne sichtbaren Sack, Beute-Zeile Ash_Wolf_Carcass; der Wolf ist weg
def kd_start():
    hour(12)
    p = host()
    put(p, spot())
    heal(p)
    st["w"] = spawn(0, off(spot(), -400, 0))      # Wolf schaut nach +X (Drehung 0) -> Spieler 4 m vor ihm im Sichtkegel
    st["b0"], st["killed"] = 0.0, None

    def watch():
        w = st["w"]
        if st["killed"] is None and w.get_editor_property("AshBiteStart") > st["b0"]:
            st["killed"] = (st["t"], w.get_actor_location(), hp(host()))
            kill(w)                                   # im Ausholen (vor BiteHitDelay 0,35 s)
        elif st["killed"] and "dead_pose" not in st and st["t"] > st["killed"][0] + 0.3:
            st["dead_pose"] = (w.get_editor_property("AshDeathStart") > 0.0,
                               bool(w.get_editor_property("mesh").get_anim_instance().get_editor_property("Dead")))
    st["watch"].append(watch)


def kd_check1():
    if not st["killed"]:
        err("Wolf hat in 8 s nicht gebissen – Prüfung ungültig")
        return
    if hp(host()) < st["killed"][2] - 0.5:
        err(f"Biss-Schaden nach dem Tod ({st['killed'][2]:.0f} -> {hp(host()):.0f})")
    if st.get("dead_pose") != (True, True):
        err(f"keine Todes-Pose (AshDeathStart gesetzt, ABP Dead) = {st.get('dead_pose')}")


def kd_check2():
    st["watch"].clear()
    carc = cls("/Game/Ash/Items/BP_AshCarcass_Wolf")
    if any(True for _ in actors(C["WOLF"])):
        err("toter Wolf ist noch da")
    loc = st["killed"][1]
    cs = [c for c in actors(carc) if (c.get_actor_location() - loc).length() < 300]
    if len(cs) != 1:
        err(f"{len(cs)} Kadaver statt 1 am Todesort")
        return
    c = cs[0]
    body = [m for m in c.get_components_by_class(unreal.SkeletalMeshComponent) if m.get_name().startswith("AshWolfBody")]
    if not body or not body[0].skeletal_mesh_asset or body[0].skeletal_mesh_asset.get_name() != "SK_Wolf" or not body[0].is_visible():
        err("Kadaver zeigt keinen Wolf")
    sack = [m.get_name() for m in c.get_components_by_class(unreal.StaticMeshComponent) if m.static_mesh and m.is_visible() and not m.get_editor_property("hidden_in_game")]
    if sack:
        err(f"ESRPG-Modell am Kadaver sichtbar: {sack}")
    if str(c.get_editor_property("InitialLootHandle").row_name) != "Ash_Wolf_Carcass":
        err(f"Beute-Zeile {c.get_editor_property('InitialLootHandle').row_name}")


PARTS["kadaver"] = [(6.0, kd_start), (14.0, kd_check1), (17.0, kd_check2), (17.5, None)]
```

- [ ] **Step 2: Laufen lassen – muss scheitern**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py kadaver" ASH-WOLFCHECK`
Expected: `FAILED Ausnahme … Asset fehlt: /Game/Ash/Items/BP_AshCarcass_Wolf` bzw. `FEHLER keine Todes-Pose`, `toter Wolf ist noch da`.

- [ ] **Step 3: Kadaver-BP – `Tools/archiv-altes-ash/create_wolf_carcass.py`**

```python
# Paket 7d Task 6: /Game/Ash/Items/BP_AshCarcass_Wolf (Kind von BP_AshCarcass, Paket 5): toter Wolf statt ESRPG-Sack.
#   AshWolfBody: SK_Wolf, Einzel-Animation ANIM_Wolf_Death auf dem letzten Bild (jeder Rechner zeigt dieselbe Pose, ohne Logik);
#   Sack-Bauteil (Name laut Vorab-Prüfung V3) unsichtbar; Beute Ash_Wolf_Carcass. Messer-Pflicht, Zerlegen, 30 min erbt er.
# Mehrfach ausführbar. Aufruf: ue_remote.py "G:/Game/Tools/archiv-altes-ash/create_wolf_carcass.py" --project Ash --timeout 120   (kein Play)
import unreal

TAG = "ASH-WOLFCARC"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
PATH = "/Game/Ash/Items/BP_AshCarcass_Wolf"
SACK = "StaticMesh"          # laut V3
MESH_YAW = -90.0             # wie create_wolf.py (V1) – der Kadaver steht auf der Welt-Lage des Wolf-Modells
death = unreal.load_asset("/Game/Vendor/AnimalVarietyPack/Wolf/Animations/ANIM_Wolf_Death")

bp = unreal.load_asset(PATH)
if not bp:
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset("/Game/Ash/Items/BP_AshCarcass").generated_class())
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshCarcass_Wolf", "/Game/Ash/Items", None, f)


def comps():
    out = {}
    for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sdl.get_data(hd)
        o = sdl.get_object(d)
        if o:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (hd, d))
    return out


def own(name):
    o = sdl.get_object_for_blueprint(comps()[name][1], bp)
    gen = bp.generated_class().get_name()
    if o.get_outer().get_name() not in (gen, f"Default__{gen}"):
        raise RuntimeError(f"{TAG}: Vorlage {name} gehört {o.get_outer().get_name()} – abgebrochen")
    return o


if "AshWolfBody" not in comps():
    hd, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=sds.k2_gather_subobject_data_for_blueprint(bp)[0], new_class=unreal.SkeletalMeshComponent, blueprint_context=bp))
    if not sdl.is_handle_valid(hd):
        raise RuntimeError(f"{TAG}: AshWolfBody nicht angelegt: {fail}")
    sds.rename_subobject(hd, unreal.Text("AshWolfBody"))
body = own("AshWolfBody")
body.set_skeletal_mesh_asset(unreal.load_asset("/Game/Vendor/AnimalVarietyPack/Wolf/Meshes/SK_Wolf"))
body.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
body.set_editor_property("animation_data", unreal.SingleAnimationPlayData(
    anim_to_play=death, saved_looping=False, saved_playing=False,
    saved_position=unreal.AnimationLibrary.get_sequence_length(death) - 0.01, saved_play_rate=0.0))
body.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
own(SACK).set_editor_property("hidden_in_game", True)
own(SACK).set_editor_property("visible", False)
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("InitialLootHandle", unreal.DataTableRowHandle(
    data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists"), row_name="Ash_Wolf_Carcass"))
cdo.set_editor_property("ContainerName", unreal.Text("Wolf"))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
print(TAG, "gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False), "Bauteile", sorted(comps()))
```
Hinweis: Der Kadaver wird an Ort **und Drehung des Wolf-Modells** gesetzt (Task 6 Step 4); `AshWolfBody` bleibt darum ohne eigene Drehung – `MESH_YAW` ist nur dokumentiert, nicht gesetzt.

- [ ] **Step 4: Abschnitt `kadaver` in `add_wolf.mjs`**

Vor `const SECTIONS`, dann `SECTIONS` zu `{ figur, kampf, rudel, kadaver }`:

```js
async function kadaver() {
  await ensureVars(AW, [["CarcassDelay", "float", wolfCat]]);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  await writeFn(WOLF, "MarkDeath", [], `(fn MarkDeath ()
  ; Server: Tod jetzt – repliziert, ABP_AshWolf blendet auf jedem Rechner in die Todes-Pose
  (Variables|Ash|Wolf|SetAshDeathStart (Utilities|Time|GetGameTimeinSeconds)))`);
  await compile(WOLF);
  await writeFn(AW, "DeathTick", [], `(fn DeathTick ()
  ; Server, alle 0,2 s: ESRPG hat den Wolf getötet (IsAlive aus) und der Tod ist noch nicht vermerkt -> Zeitwert setzen, nach
  ; CarcassDelay (Länge der Todes-Animation) Kadaver. Abfragen statt Ereignisverteiler: ein einziger, sicherer Weg.
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (and (Networking|HasAuthority :self w)
               (and (not (Class|BPCharacterBase|GetIsAlive :self w)) (<= (Class|BPAshEnemyWolf|GetAshDeathStart :self w) 0.0)))
        (Class|BPAshEnemyWolf|MarkDeath :self w)
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "SpawnCarcass" :Time ${W("CarcassDelay")} :bLooping false)))
    (:CastFailed)))`);
  await writeFn(AW, "SpawnCarcass", [], `(fn SpawnCarcass ()
  ; Server: Kadaver genau an Ort und Drehung des Wolf-Modells (Pose = letztes Bild der Todes-Animation), dann Wolf und
  ; KI-Controller entfernen. Läuft je Wolf genau einmal (DeathTick setzt AshDeathStart vorher).
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (Networking|HasAuthority :self w)
        (bind m (Class|Character|GetMesh :self w))
        (bind c (Game|SpawnActorfromClass :Class "/Game/Ash/Items/BP_AshCarcass_Wolf.BP_AshCarcass_Wolf_C"
          :SpawnTransform (Math|Transform|MakeTransform :Location (Transformation|GetWorldLocation :self m) :Rotation (Transformation|GetWorldRotation :self m))
          :CollisionHandlingOverride "AlwaysSpawn"))
        (bind ctl (Pawn|GetController :self w))
        (Utilities|IsValid ctl
          (:"Is Valid" (Actor|DestroyActor :self ctl) (Actor|DestroyActor :self w))
          (:"Is Not Valid" (Actor|DestroyActor :self w)))))
    (:CastFailed)))`);
}
```

- [ ] **Step 5: Ausführen**

```bash
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/create_wolf_carcass.py" --project Ash --timeout 120
MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_wolf.mjs kadaver
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/create_wolf.py" --project Ash --timeout 300     # CarcassDelay setzen
node .superpowers/sdd/2026-10-08-eigene-gegenstands-bps/dump_graphs.mjs
```
Expected: `ASH-WOLFCARC gespeichert True Bauteile [… 'AshWolfBody' …]`, `ASH-WOLF fertig`; BeginPlay-Abzug enthält `DeathTick`.

- [ ] **Step 6: Teil `kadaver` – muss bestehen; Gegenprobe**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py kadaver" ASH-WOLFCHECK` → `PASSED`. Dazu `ziele` erneut (tote Banditen/Schweine dürfen keinen Wolfs-Kadaver erzeugen; der Wolf-Kadaver entsteht nur am Wolf) → `PASSED`. Ein Kontrollbild des Kadavers (`HighResShot 1`) in den Ledger: liegt der Wolf auf dem Boden, keine Sack-Reste?

- [ ] **Step 7: Commit**

```bash
git add Tools/archiv-altes-ash/create_wolf_carcass.py Tools/archiv-altes-ash/add_wolf.mjs Tools/archiv-altes-ash/create_wolf.py Tools/archiv-altes-ash/check_wolf.py Ash/Content/Ash/Items/BP_AshCarcass_Wolf.uasset Ash/Content/Ash/Characters/Enemies/BP_AshEnemy_Wolf.uasset Ash/Content/Ash/Systems/Combat/AC_AshWolf.uasset
git commit -m "Paket 7d Task 6: Wolf stirbt mit Todes-Animation und wird zum Kadaver (toter Wolf statt Sack, Fleisch/Fell/Knochen/Sehne, Messer nötig); kein Biss nach dem Tod; check_wolf kadaver PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 7: Wolfsrevier – Nacht, Nähe, Rudel, Jagd, Neubesetzung

**Files:**
- Create (Editor): `/Game/Ash/Systems/Combat/BP_AshWolfDen`
- Modify: `Tools/archiv-altes-ash/create_wolf.py` (Revier-Asset und Standardwerte)
- Modify: `Tools/archiv-altes-ash/add_wolf.mjs` (Abschnitt `revier`)
- Modify: `Tools/archiv-altes-ash/check_wolf.py` (Teil `revier`)
- Modify (Editor): `L_AshTests` (Reviere über `place_wolfsrevier.py`, Speichern nur nach Rücksprache)

**Interfaces:**
- Consumes: Task 3–6 (Wolf, Kadaver), Wettermanager (`BFL_AshWorld.GetWeatherManager`, `BP_AshWeatherManager.GetDayCount`, `GetTimeOfDay`, `SetTimeOfDay`, `SkipToMorning`), Task 1 V2 (Namen der Ziel-Funktionen).
- Produces: `BP_AshWolfDen` (Kind von `/Game/Ash/Core/BP_AshSaveActor`), instanz-editierbar (Kategorie `Ash|Wolf`): `PackMin` 2, `PackMax` 3, `PackSpots` (Array Vector), `DenRadius` 1200, `RespawnDays` 2, `ActiveFromHour` 21,0, `ActiveToHour` 5,0, `ActivateRadius` 4500, `DeactivateRadius` 8000, `HuntRadius` 2500, `CheckInterval` 2,0, `EmptySinceDay` −1, `DormantAlive` −1 (−1 = noch kein Rudel), `Active` false; intern `Spawned` (Array Wolf), `SaveVars`, `AliveCount`, `FightingCount`, `SpawnLeft` (int), `MinPlayerDist` (float), `NearestPlayer` (Actor). Funktionen `IsNight(Hour) -> Night`, `CountAlive() -> Alive`, `PlayerDistance() -> Dist`, `SpawnWolves(Count)`, `SleepDen()`, `Hunt()`, `DenTick()`, `StartDen()`, `GetFormattedVariables_BPI`, `LoadData_BPI`. Gespeichert: `EmptySinceDay`, `DormantAlive`.

- [ ] **Step 1: Teil `revier` eintragen**

```python
# Teil revier (Task 7, Wolfsrevier_Feld): Tag -> kein Rudel; Nacht + Spieler nah -> 2–3 Wölfe; Spieler fern -> weg (Überlebende
# gemerkt); zurück -> dieselben; alle tot -> Leerstand-Tag; +1 Tag -> leer; +2 Tage -> neues Rudel; Morgen ohne Kampf -> weg;
# Nacht + Spieler in HuntRadius -> Jagd; Morgen MITTEN im Kampf -> bleiben; Spieler fern -> weg. Nie mehr als PackMax am Revier.
def den():
    return [d for d in actors(cls("/Game/Ash/Systems/Combat/BP_AshWolfDen")) if d.get_actor_label() == "Wolfsrevier_Feld"][0]


def at_den(dy):
    return off(den().get_actor_location(), 0, dy)


def pack():
    d = den()
    return [w for w in alive(C["WOLF"]) if w.get_distance_to(d) < 6000]


def r_state(name):
    d, m = den(), actors(C["MANAGER"])[0]
    print(f"{TAG} {name}: Wölfe {len(pack())} (Karte {len(alive(C['WOLF']))}), aktiv {d.get_editor_property('Active')}, "
          f"ruhend {d.get_editor_property('DormantAlive')}, leer seit {d.get_editor_property('EmptySinceDay')}, Tag {m.get_editor_property('DayCount')}")


def r_start():
    st["home"] = host().get_actor_location()
    hour(12)
    r_state("Start, Spieler fern, Tag")
    if alive(C["WOLF"]) or den().get_editor_property("Active"):
        err("Wölfe/Revier wach, obwohl Tag und kein Spieler nah")
    put(host(), at_den(-3300))                                   # 33 m: nah (< 45), außer Jagd (> 25)
    st["max"] = 0

    def watch():
        st["max"] = max(st["max"], len(pack()))
        if hp(host()) < 50:
            heal(host())
    st["watch"].append(watch)


def r_day_near():
    r_state("Tag, Spieler nah")
    if pack():
        err("Rudel am Tag")
    hour(22)


def r_night():
    r_state("Nacht, Spieler nah")
    n = len(pack())
    st["n"] = n
    if not 2 <= n <= 3:
        err(f"{n} Wölfe statt 2–3")
    if not den().get_editor_property("Active"):
        err("Revier nicht aktiv")
    put(host(), st["home"])


def r_far():
    r_state("Spieler fern")
    if alive(C["WOLF"]):
        err(f"{len(alive(C['WOLF']))} Wölfe noch auf der Karte")
    if den().get_editor_property("DormantAlive") != st["n"]:
        err(f"Revier merkt {den().get_editor_property('DormantAlive')} statt {st['n']} Überlebende")
    put(host(), at_den(-3300))


def r_back():
    r_state("Spieler zurück")
    if len(pack()) != st["n"]:
        err(f"{len(pack())} statt {st['n']} Wölfe zurück")
    for w in pack():
        kill(w)


def r_empty():
    r_state("alle tot")
    if den().get_editor_property("EmptySinceDay") != actors(C["MANAGER"])[0].get_editor_property("DayCount"):
        err("Revier hat den Tag des Leerwerdens nicht gemerkt")


def skip_night(days):
    def f():
        m = actors(C["MANAGER"])[0]
        for _ in range(days):      # SkipToMorning zählt den Tag nur weiter, wenn es schon nach dem Morgen ist (Muster check_bandit_camp)
            m.call_method("SetTimeOfDay", (12.0,))
            m.call_method("SkipToMorning")
        hour(22)
    return f


def r_one_day():
    r_state("1 Tag später, Nacht")
    if pack():
        err("Rudel vor Ablauf von RespawnDays neu")


def r_two_days():
    r_state("2 Tage später, Nacht")
    n = len(pack())
    st["n2"] = n
    if not 2 <= n <= 3:
        err(f"{n} Wölfe statt 2–3 nach 2 Tagen")
    hour(7)


def r_morning():
    r_state("Morgen, kein Kampf")
    if pack():
        err("Wölfe bleiben am Morgen, obwohl sie nicht kämpfen")
    if den().get_editor_property("DormantAlive") != st["n2"]:
        err(f"Revier merkt {den().get_editor_property('DormantAlive')} statt {st['n2']}")
    hour(22)
    put(host(), at_den(-1500))                                   # 15 m: Jagd


def r_hunt():
    r_state("Nacht, Spieler in Jagdweite")
    if len(pack()) != st["n2"]:
        err(f"{len(pack())} statt {st['n2']} Wölfe in der Nacht danach")
    if not any(target(w) == host() for w in pack()):
        err("Rudel jagt den Spieler nicht")
    hour(7)


def r_dawn_fight():
    r_state("Morgen mitten im Kampf")
    if not pack():
        err("Wölfe verschwinden mitten im Kampf")
    put(host(), st["home"])


def r_end():
    r_state("Spieler fern, Morgen")
    if alive(C["WOLF"]):
        err("Wölfe bleiben, obwohl alle Spieler fern sind")
    if st["max"] > 3:
        err(f"bis zu {st['max']} Wölfe gleichzeitig am Revier (PackMax 3)")


PARTS["revier"] = [(6.0, r_start), (12.0, r_day_near), (17.0, r_night), (24.0, r_far), (30.0, r_back), (36.0, r_empty),
                   (36.5, skip_night(1)), (42.0, r_one_day), (42.5, skip_night(1)), (48.0, r_two_days), (54.0, r_morning),
                   (62.0, r_hunt), (67.0, r_dawn_fight), (74.0, r_end), (74.5, None)]
```

- [ ] **Step 2: Laufen lassen – muss scheitern**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py revier" ASH-WOLFCHECK`
Expected: `FAILED Ausnahme … Asset fehlt: /Game/Ash/Systems/Combat/BP_AshWolfDen`.

- [ ] **Step 3: Revier-Asset – in `Tools/archiv-altes-ash/create_wolf.py` ergänzen**

Am Ende anfügen:

```python
# Wolfsrevier (Task 7): Kind von BP_AshSaveActor, Logik add_wolf.mjs revier, Werte je Revier setzt place_wolfsrevier.py
den_bp = bp_asset("/Game/Ash/Systems/Combat/BP_AshWolfDen", unreal.load_asset("/Game/Ash/Core/BP_AshSaveActor").generated_class())
unreal.BlueprintEditorLibrary.compile_blueprint(den_bp)
dcdo = unreal.get_default_object(den_bp.generated_class())
DEN_VALUES = {"PackMin": 2, "PackMax": 3, "DenRadius": 1200.0, "RespawnDays": 2, "ActiveFromHour": 21.0, "ActiveToHour": 5.0,
              "ActivateRadius": 4500.0, "DeactivateRadius": 8000.0, "HuntRadius": 2500.0, "CheckInterval": 2.0,
              "EmptySinceDay": -1, "DormantAlive": -1, "Active": False}
for k, val in DEN_VALUES.items():
    try:
        dcdo.set_editor_property(k, val)
    except Exception:
        print(TAG, "Revier ohne", k, "(erst add_wolf.mjs revier)")
eal.save_loaded_asset(den_bp, only_if_is_dirty=False)
```

- [ ] **Step 4: Abschnitt `revier` in `add_wolf.mjs`**

Vor `const SECTIONS`, dann `SECTIONS` zu `{ figur, kampf, rudel, kadaver, revier }`. Die Namen `AI|AddAggressiveActor`/`AI|UpdateTargetActor` und ihre Eingänge laut Vorab-Prüfung V2 ersetzen.

```js
const DEN = "/Game/Ash/Systems/Combat/BP_AshWolfDen.BP_AshWolfDen";
const PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter_C";
async function revier() {
  const ed = { ...wolfCat };
  await ensureVars(DEN, [["PackMin", "int", ed], ["PackMax", "int", ed], ["PackSpots", VEC, { ...ed, container: "ARRAY" }],
    ["DenRadius", "float", ed], ["RespawnDays", "int", ed], ["ActiveFromHour", "float", ed], ["ActiveToHour", "float", ed],
    ["ActivateRadius", "float", ed], ["DeactivateRadius", "float", ed], ["HuntRadius", "float", ed], ["CheckInterval", "float", ed],
    ["EmptySinceDay", "int", ed], ["DormantAlive", "int", ed], ["Active", "bool", ed],
    ["Spawned", { class: WOLF_C }, { container: "ARRAY" }], ["SaveVars", "string", { container: "ARRAY" }], ["AliveCount", "int"],
    ["FightingCount", "int"], ["SpawnLeft", "int"], ["MinPlayerDist", "float"], ["NearestPlayer", { class: "/Script/Engine.Actor" }]]);
  for (const n of ["PackMin", "PackMax", "PackSpots", "DenRadius", "RespawnDays", "ActiveFromHour", "ActiveToHour", "ActivateRadius",
    "DeactivateRadius", "HuntRadius", "EmptySinceDay", "DormantAlive"])
    await call("set_variable_instance_editable", { blueprint: { refPath: DEN }, variable_name: n, instance_editable: true });
  await call("compile_blueprint", { blueprint: { refPath: DEN }, warnings_as_errors: false });
  const OWNED = a => `(or (Utilities|Array|ContainsItem ${D("Spawned")} ${a})
                 (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self ${a}) (Transformation|GetActorLocation)) ${W("DenRadius")}))`;

  await writeFn(DEN, "IsNight", [["Hour", "float"], ["Night", "bool", "out"]], `(fn IsNight (Hour)
  ; Nacht = ActiveFromHour bis ActiveToHour (21–5 geht über Mitternacht)
  (if (> ${W("ActiveFromHour")} ${W("ActiveToHour")})
    (return (or (>= Hour ${W("ActiveFromHour")}) (< Hour ${W("ActiveToHour")})))
    (else
      (return (and (>= Hour ${W("ActiveFromHour")}) (< Hour ${W("ActiveToHour")}))))))`);
  await writeFn(DEN, "CountAlive", [["Alive", "int", "out"]], `(fn CountAlive ()
  ; lebende Wölfe des Reviers: selbst gesetzte (auch weit gelaufene) und alle im DenRadius (auch von ESRPG beim Laden neu
  ; erzeugte, die das Revier nicht kennt); FightingCount = davon mit Ziel
  (Variables|Default|SetAliveCount 0)
  (Variables|Default|SetFightingCount 0)
  (for a (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
    (if (and (Class|BPCharacterBase|GetIsAlive :self a) ${OWNED("a")})
      (Variables|Default|SetAliveCount (+ ${D("AliveCount")} 1))
      ; IsValid als letzte Anweisung (danach ist im DSL kein Code mehr erreichbar)
      (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self a)
        (:"Is Valid" (Variables|Default|SetFightingCount (+ ${D("FightingCount")} 1))))))
  (return ${D("AliveCount")}))`);
  await writeFn(DEN, "PlayerDistance", [["Dist", "float", "out"]], `(fn PlayerDistance ()
  ; Abstand des nächsten lebenden, gesteuerten Spielers (sehr groß, wenn keiner da ist); merkt ihn in NearestPlayer
  (Variables|Default|SetMinPlayerDist 1000000000.0)
  (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
    (bind d (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation)))
    (if (and (and (Class|BPCharacterBase|GetIsAlive :self p) (Pawn|IsPlayerControlled :self p)) (< d ${D("MinPlayerDist")}))
      (Variables|Default|SetMinPlayerDist d)
      (Variables|Default|SetNearestPlayer p)))
  (return ${D("MinPlayerDist")}))`);
  await writeFn(DEN, "SpawnWolves", [["Count", "int"]], `(fn SpawnWolves (Count)
  ; Server: Count Wölfe auf die ersten Plätze PackSpots (relativ zum Revier, aufs Navigationsnetz gelegt), mit KI-Controller
  (Variables|Default|SetSpawnLeft Count)
  (for o ${W("PackSpots")}
    (if (> ${D("SpawnLeft")} 0)
      (bind (p onnav) (AI|Navigation|ProjectPointtoNavigation :Point (+ (Transformation|GetActorLocation) o)
        :QueryExtent (Math|Vector|MakeVector :X 300.0 :Y 300.0 :Z 500.0)))
      (bind w (Game|SpawnActorfromClass :Class "${WOLF_C}"
        :SpawnTransform (Math|Transform|MakeTransform :Location (+ (select onnav p (+ (Transformation|GetActorLocation) o)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 80.0)))
        :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
      (Pawn|SpawnDefaultController :self w)
      (Utilities|Array|AddUnique ${D("Spawned")} w)
      (Variables|Default|SetSpawnLeft (- ${D("SpawnLeft")} 1)))))`);
  await writeFn(DEN, "SleepDen", [], `(fn SleepDen ()
  ; Server: lebende Wölfe des Reviers samt KI-Controller entfernen (Kadaver bleiben liegen)
  (for a (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
    (if (and (Class|BPCharacterBase|GetIsAlive :self a) ${OWNED("a")})
      (bind c (Pawn|GetController :self a))
      (Utilities|IsValid c
        (:"Is Valid" (Actor|DestroyActor :self c) (Actor|DestroyActor :self a))
        (:"Is Not Valid" (Actor|DestroyActor :self a)))))
  (Utilities|Array|Clear ${D("Spawned")}))`);
  await writeFn(DEN, "Hunt", [], `(fn Hunt ()
  ; Server, nachts und wach: Wölfe ohne Ziel (nicht fliehend) nehmen den nächsten Spieler im HuntRadius ins Ziel
  ; (ESRPG: aggressiv gegen ihn + Ziel setzen; Namen laut Vorab-Prüfung V2)
  (Utilities|IsValid ${D("NearestPlayer")}
    (:"Is Valid"
      (if (<= ${D("MinPlayerDist")} ${W("HuntRadius")})
        (for a (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
          (if (and (and (Class|BPCharacterBase|GetIsAlive :self a) (Utilities|Array|ContainsItem ${D("Spawned")} a))
                   (not (Class|ACAshWolf|GetFleeing :self (Class|BPAshEnemyWolf|GetAshWolf :self a))))
            (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self a)
              (:"Is Not Valid"
                (AI|AddAggressiveActor :self a :Actor ${D("NearestPlayer")})
                (AI|UpdateTargetActor :self a :NewTarget ${D("NearestPlayer")})))))))))`);
  await writeFn(DEN, "DenTick", [], `(fn DenTick ()
  ; Server, alle CheckInterval s. Wach: alle Spieler fern ODER Tag ohne Kampf -> schlafen legen (Lebende zählen, entfernen);
  ; sonst Leerstand merken, nachts jagen. Ruhend: von ESRPG beim Laden erzeugte Wölfe wieder schlafen legen; Nacht und ein
  ; Spieler näher als ActivateRadius -> neues Rudel (PackMin–PackMax), Überlebende oder nach RespawnDays wieder ein Rudel.
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind day (Class|BPAshWeatherManager|GetDayCount :self manager))
      (bind night (CallFunction|IsNight :Hour (Class|BPAshWeatherManager|GetTimeOfDay :self manager)))
      (bind dist (CallFunction|PlayerDistance))
      (bind alive (CallFunction|CountAlive))
      (if ${W("Active")}
        (if (or (> dist ${W("DeactivateRadius")}) (and (not night) (== ${D("FightingCount")} 0)))
          (Variables|Ash|Wolf|SetDormantAlive alive)
          (if (and (== alive 0) (< ${W("EmptySinceDay")} 0))
            (Variables|Ash|Wolf|SetEmptySinceDay day))
          (CallFunction|SleepDen)
          (Variables|Ash|Wolf|SetActive false)
          (else
            ; wach geblieben (Spieler nah): leer geworden -> Tag merken; leer seit RespawnDays und Nacht -> neues Rudel
            ; (Muster Banditenlager: auch ein waches Revier besetzt neu, sonst bliebe es bei einem Spieler daneben für immer leer)
            (if (< ${W("EmptySinceDay")} 0)
              (if (== alive 0)
                (Variables|Ash|Wolf|SetEmptySinceDay day))
              (else
                (if (and night (>= (- day ${W("EmptySinceDay")}) ${W("RespawnDays")}))
                  (Variables|Ash|Wolf|SetEmptySinceDay -1)
                  (CallFunction|SpawnWolves :Count (Math|Random|RandomIntegerinRange :Min ${W("PackMin")} :Max ${W("PackMax")})))))
            (if night
              (CallFunction|Hunt))))
        (else
          (if (> alive 0)
            (Variables|Ash|Wolf|SetDormantAlive (+ (Math|Integer|Max(Integer) ${W("DormantAlive")} 0) alive))
            (CallFunction|SleepDen))
          (if (and night (< dist ${W("ActivateRadius")}))
            (if (< ${W("EmptySinceDay")} 0)
              (if (< ${W("DormantAlive")} 0)
                (CallFunction|SpawnWolves :Count (Math|Random|RandomIntegerinRange :Min ${W("PackMin")} :Max ${W("PackMax")}))
                (Variables|Ash|Wolf|SetDormantAlive 0)
                (Variables|Ash|Wolf|SetActive true)
                (else
                  (if (> ${W("DormantAlive")} 0)
                    (CallFunction|SpawnWolves :Count ${W("DormantAlive")})
                    (Variables|Ash|Wolf|SetDormantAlive 0)
                    (Variables|Ash|Wolf|SetActive true))))
              (else
                (if (>= (- day ${W("EmptySinceDay")}) ${W("RespawnDays")})
                  (Variables|Ash|Wolf|SetEmptySinceDay -1)
                  (CallFunction|SpawnWolves :Count (Math|Random|RandomIntegerinRange :Min ${W("PackMin")} :Max ${W("PackMax")}))
                  (Variables|Ash|Wolf|SetDormantAlive 0)
                  (Variables|Ash|Wolf|SetActive true))))))))
    (:"Is Not Valid")))`);
  await writeFn(DEN, "StartDen", [], `(fn StartDen ()
  (if (Networking|HasAuthority)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "DenTick" :Time ${W("CheckInterval")} :bLooping true)))`);
  // Speichern wie BP_AshBanditCamp (Weg 1 der ESRPG-Doku: formatierte Variablen); geladen = ruhend
  await writeFn(DEN, "GetFormattedVariables_BPI", [], `(fn GetFormattedVariables_BPI ()
  (Utilities|Array|Clear ${D("SaveVars")})
  (Utilities|Array|Add ${D("SaveVars")} (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "EmptySinceDay" ${W("EmptySinceDay")}))
  (Utilities|Array|Add ${D("SaveVars")} (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "DormantAlive" ${W("DormantAlive")}))
  (return ${D("SaveVars")}))`);
  await writeFn(DEN, "LoadData_BPI", [], `(fn LoadData_BPI (SaveData)
  ; fehlt der Eintrag (neues Spiel), bleibt alles; immer true (ESRPG meldet false als Fehler)
  (bind (found data) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) SaveData (Variables|SaveSystem|GetSaveID)))
  (if found
    (bind (cls transform vars) (Utilities|Struct|BreakSTRSaveDataActor data))
    (bind (okEmpty empty) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "EmptySinceDay"))
    (Variables|Ash|Wolf|SetEmptySinceDay (select okEmpty empty ${W("EmptySinceDay")}))
    (bind (okDorm dorm) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "DormantAlive"))
    (Variables|Ash|Wolf|SetDormantAlive (select okDorm dorm ${W("DormantAlive")}))
    (Variables|Ash|Wolf|SetActive false)
    (Utilities|Array|Clear ${D("Spawned")})
    (return true)
    (else
      (return true))))`);
  {
    const graph = { refPath: `${DEN}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (CallFunction|StartDen))` });
  }
  await compile(DEN);
}
```

- [ ] **Step 5: Ausführen und Reviere setzen**

```bash
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/create_wolf.py" --project Ash --timeout 300       # legt BP_AshWolfDen an
MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/add_wolf.mjs revier
"$PY" Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/create_wolf.py" --project Ash --timeout 300       # Standardwerte des Reviers
"$PY" Tools/ue_remote.py "G:/Game/Tools/place_wolfsrevier.py" --project Ash --timeout 120  # Feld + zwei Reviere
node .superpowers/sdd/2026-10-08-eigene-gegenstands-bps/dump_graphs.mjs
```
Expected: `ASH-WOLFSREVIER Reviere gesetzt: Wolfsrevier_Feld, Wolfsrevier_Raum`, `… NICHT gespeichert`. Rücksprache Karte wie Task 3 Step 8.

- [ ] **Step 6: Teil `revier` – muss bestehen; Gegenproben**

Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py revier" ASH-WOLFCHECK` → `PASSED`, Zustandszeilen im Ledger.
Gegenproben: `biss` und `kadaver` erneut (Revier ist tagsüber ruhend und darf Prüf-Wölfe außerhalb `DenRadius` nicht anfassen) → `PASSED`.

- [ ] **Step 7: Commit**

```bash
git add Tools/archiv-altes-ash/add_wolf.mjs Tools/archiv-altes-ash/create_wolf.py Tools/archiv-altes-ash/check_wolf.py Tools/place_wolfsrevier.py Ash/Content/Ash/Systems/Combat/BP_AshWolfDen.uasset
git commit -m "Paket 7d Task 7: Wolfsrevier – Rudel 2–3 nur nachts und nur nahe Spielern, jagt den nächsten Spieler, schläft fern/am Morgen (nicht mitten im Kampf), neu nach 2 Spieltagen; check_wolf revier PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```
(`L_AshTests.umap` nur nach Ja von S7even.)

---

### Task 8: Koop-Abschluss, Sammellauf, Handtest

**Files:**
- Create: `Tools/archiv-altes-ash/check_wolf_all.sh`
- Modify: `Tools/archiv-altes-ash/check_wolf.py` (Teil `koop`)
- Modify: `docs/archiv/vor-umps/tests/2026-10-09-abnahme-punkte.json` (Gruppe „Wolf (7d)“), `docs/archiv/vor-umps/tests/seiten/ash-abnahme.html`, `docs/archiv/vor-umps/tests/2026-10-09-abnahme.md` (erzeugt)
- Modify: `docs/analysis/2026-10-08-gesamtueberblick-roadmap.md` (Zeile 7d), Ledger

**Interfaces:**
- Consumes: alles aus Task 2–7.
- Produces: grüner Sammellauf, ein grüner Zwei-Spieler-Lauf, Handtest-Punkte `w7d-1` … `w7d-10` auf der Abnahme-Seite.

- [ ] **Step 1: Teil `koop` eintragen**

```python
# Teil koop (Task 8, Play auf 2 Spieler): Mitspieler wird nachts gejagt und gebissen; in SEINER Welt kommen Biss, Treffer, Tod
# und Kadaver an (replizierte Zeitwerte gleich, sein ABP hat sie verarbeitet, Kadaver zeigt den Wolf)
def k_start():
    if len(worlds()) < 2:
        err("Play läuft nicht mit 2 Spielern (Editor > Play > Number of Players = 2)")
        return
    den_loc = [d for d in actors(cls("/Game/Ash/Systems/Combat/BP_AshWolfDen")) if d.get_actor_label() == "Wolfsrevier_Feld"][0].get_actor_location()
    hour(22)
    put(host(), off(den_loc, 0, -3300))        # Host nah, außer Jagdweite
    put(guest(), off(den_loc, 0, -1500))       # Mitspieler in Jagdweite -> nächster Spieler
    st["gbites"] = 0
    st["gb"] = {}

    def watch():
        for w in alive(C["WOLF"]):
            b = w.get_editor_property("AshBiteStart")
            if b > st["gb"].get(w.get_name(), 0.0) and target(w) == guest():
                st["gbites"] += 1
            st["gb"][w.get_name()] = b
        for p in (host(), guest()):
            if hp(p) < 50:
                heal(p)
    st["watch"].append(watch)


def client_wolves():
    return list(actors(C["WOLF"], 1))


def k_hunt():
    if not any(target(w) == guest() for w in alive(C["WOLF"])):
        err("Rudel jagt den Mitspieler nicht")


def k_bite():
    if st["gbites"] < 1:
        err("Mitspieler nicht gebissen")
    sw = {w.get_name(): w for w in alive(C["WOLF"])}
    cw = client_wolves()
    if len(cw) != len(sw):
        err(f"Mitspieler sieht {len(cw)} Wölfe, Server hat {len(sw)}")
    seen = 0
    for w in cw:
        m = w.get_editor_property("mesh")
        if not m.skeletal_mesh_asset or m.skeletal_mesh_asset.get_name() != "SK_Wolf":
            err("Wolf beim Mitspieler ohne Wolf-Modell")
        b = w.get_editor_property("AshBiteStart")
        if b > 0 and abs(m.get_anim_instance().get_editor_property("LastBiteSeen") - b) < 0.01:
            seen += 1
    if seen < 1:
        err("kein Biss im ABP des Mitspielers angekommen")
    st["victim"] = alive(C["WOLF"])[0]
    put(host(), off(st["victim"].get_actor_location(), -200, 0))
    hit(st["victim"], host(), 10.0)


def k_hit():
    v_ = st["victim"]
    hs = v_.get_editor_property("AshHitStart")
    # Client-Kopie = nächster Wolf in der Client-Welt (Abstand über beide Welten, nur Zahlen; Laufen + Netz-Verzug < 2 m)
    cw = sorted(client_wolves(), key=lambda w: w.get_distance_to(v_))
    if not cw or cw[0].get_distance_to(v_) > 200:
        err("getroffener Wolf beim Mitspieler nicht gefunden")
        return
    c = cw[0]
    if abs(c.get_editor_property("AshHitStart") - hs) > 0.01 or hs <= 0:
        err(f"Treffer-Zeit beim Mitspieler {c.get_editor_property('AshHitStart')} statt {hs}")
    if abs(c.get_editor_property("mesh").get_anim_instance().get_editor_property("LastHitSeen") - hs) > 0.01:
        err("Treffer im ABP des Mitspielers nicht verarbeitet")
    st["vloc"] = v_.get_actor_location()
    kill(v_)


def k_dead():
    st["watch"].clear()
    carc = cls("/Game/Ash/Items/BP_AshCarcass_Wolf")
    cs = [c for c in actors(carc, 1) if (c.get_actor_location() - st["vloc"]).length() < 300]
    if len(cs) != 1:
        err(f"Mitspieler sieht {len(cs)} Kadaver statt 1")
        return
    body = [m for m in cs[0].get_components_by_class(unreal.SkeletalMeshComponent) if m.get_name().startswith("AshWolfBody")]
    if not body or not body[0].skeletal_mesh_asset or not body[0].is_visible():
        err("Kadaver beim Mitspieler ohne Wolf-Modell")
    if len(client_wolves()) != len(alive(C["WOLF"])):
        err(f"Mitspieler sieht {len(client_wolves())} Wölfe, Server hat {len(alive(C['WOLF']))} lebende (toter Wolf noch da?)")


PARTS["koop"] = [(6.0, k_start), (16.0, k_hunt), (26.0, k_bite), (27.0, k_hit), (31.0, k_dead), (31.5, None)]
```

- [ ] **Step 2: Sammellauf-Skript `Tools/archiv-altes-ash/check_wolf_all.sh`**

```bash
#!/usr/bin/env bash
# Paket 7d: alle Ein-Spieler-Teile von Tools/archiv-altes-ash/check_wolf.py, jeder in eigener Play-Sitzung (frischer Zustand), dazu `daten` ohne Play.
# Teil koop läuft getrennt mit 2 Spielern:  Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py koop" ASH-WOLFCHECK
# Aufruf (Git Bash, Repo-Wurzel): Tools/archiv-altes-ash/check_wolf_all.sh   – Exit 0 nur, wenn alle Teile PASSED
ini="G:/Game/Ash/Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini"
if grep -q "^PlayNumberOfClients=2" "$ini"; then
  echo "ASH-WOLFCHECK ABBRUCH: Play steht auf 2 Spieler – für den Sammellauf auf 1 stellen (Editor > Play > Number of Players)"; exit 2
fi
py="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
fail=0
out=$("$py" G:/Game/Tools/ue_remote.py "G:/Game/Tools/archiv-altes-ash/check_wolf.py daten" --project Ash --timeout 120 2>&1 | grep -a "ASH-WOLFCHECK")
echo "== daten: $(echo "$out" | tail -1)"
echo "$out" | grep -q "ASH-WOLFCHECK PASSED" || fail=1
for part in aussehen ziele biss einkreisen flucht kadaver revier; do
  out=$(Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py $part" ASH-WOLFCHECK "FEHLER" 2>&1 | tail -6)
  verdict=$(echo "$out" | grep -a "ASH-WOLFCHECK \(PASSED\|FAILED\)" | tail -1)
  echo "== $part: ${verdict:-KEIN URTEIL}"
  echo "$out" | grep -a "FEHLER" | sed 's/^/   /'
  echo "$verdict" | grep -q PASSED || fail=1
done
[ $fail -eq 0 ] && echo "ASH-WOLFCHECK ALLE TEILE PASSED" || echo "ASH-WOLFCHECK MINDESTENS EIN TEIL FAILED"
exit $fail
```

- [ ] **Step 3: Sammellauf und Gegenproben (1 Spieler)**

Run: `bash Tools/archiv-altes-ash/check_wolf_all.sh`
Expected: `ASH-WOLFCHECK ALLE TEILE PASSED`.
Gegenproben Banditen (Fraktions-Änderung) mit 1 Spieler: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_bandits.py ki" ASH-BANDITCHECK`, `… werte …`, `… alarm …` → je `PASSED`.

- [ ] **Step 4: Zwei-Spieler-Lauf (zählt gegen die 3 je Sitzung)**

S7even bitten, Play auf 2 Spieler zu stellen (oder Einstellung per Editor-Oberfläche), dann:
Run: `bash Tools/run_check.sh "Tools/archiv-altes-ash/check_wolf.py koop" ASH-WOLFCHECK`
Expected: `ASH-WOLFCHECK PASSED (0 Fehler)`. Bei Rot: Ursache im Ledger, Fix, höchstens noch ein Lauf in dieser Sitzung.

- [ ] **Step 5: Handtest-Punkte auf die Abnahme-Seite**

An `docs/archiv/vor-umps/tests/2026-10-09-abnahme-punkte.json` (Liste) anhängen, je Eintrag `{"gruppe": "Wolf (7d)", "id": …, "text": …, "erwartet": …, "status": "offen", "notiz": "", "raum": …, "quelle": "Paket 7d <Datum>"}`:

| id | raum | text | erwartet |
|---|---|---|---|
| w7d-1 | Später: Tiere | Einzelner Wolf bei Nacht | `ke * SetTimeOfDay 22`, in den Raum gehen: ein Wolf erscheint, sieht wie ein Wolf aus, läuft weich, greift an. |
| w7d-2 | Wolfsfeld (nördlich Kampfecke) | Rudel kreist ein | Nacht, aufs Wolfsfeld: 2–3 Wölfe kommen, stellen sich rund um dich und beißen abwechselnd, nie alle gleichzeitig. |
| w7d-3 | Wolfsfeld | Verletzter Wolf flieht | Einen Wolf auf wenig Leben bringen: er dreht ab, rennt weg (Kopf voraus), beißt nicht mehr. |
| w7d-4 | Wolfsfeld | Zerlegen | Toter Wolf liegt als Kadaver (kein Sack). Ohne Messer: „Messer nötig“. Mit Messer: Fleisch, Fell, Knochen, Sehne. |
| w7d-5 | Kampfecke | Wölfe gegen Banditen | Rudel zur Kampfecke locken: Wölfe und Banditen kämpfen gegeneinander. |
| w7d-6 | Wolfsfeld | Morgen | Während keiner kämpft `ke * SetTimeOfDay 6`: Wölfe verschwinden; nächste Nacht kommen die Überlebenden. |
| w7d-7 | Wolfsfeld | Koop | Zu zweit: der Mitspieler sieht Laufen, Biss, Treffer-Zucken, Tod und Kadaver genauso. |
| w7d-8 | Wolfsfeld | Fordernd, aber fair? | Rudel aus 3 Wölfen allein ohne Rüstung: schaffbar mit Ausweichen/Blocken? Leben 80 und Biss 20 passend? |
| w7d-9 | Wolfsfeld | Lock-on und Lebensbalken | Mittlere Maustaste schaltet auf den Wolf; Lebensbalken sitzt über dem Wolf, nicht in der Luft. |
| w7d-10 | Wolfsfeld | Block und Rolle gegen Biss | Biss blocken (vorn) und durchrollen: kein bzw. weniger Schaden. |

Dann:
```bash
python Tools/archiv-altes-ash/build_abnahme.py docs/archiv/vor-umps/tests/2026-10-09-abnahme-punkte.json
```
und die Seite per Artifact-Werkzeug auf dieselbe Adresse neu veröffentlichen (`https://claude.ai/artifact/JymP8Q1RJRocW6vEQ9q8et`, vorher `action: "read"`, damit vorhandene Stände erhalten bleiben). S7even den Link mit dem Hinweis „Gruppe Wolf (7d), Testgelände Wolfsfeld nördlich der Kampfecke“ geben.

- [ ] **Step 6: Roadmap, Ledger, Commit**

Roadmap `docs/analysis/2026-10-08-gesamtueberblick-roadmap.md` §1: Zeile „Paket 7c/7d/7e“ → 7d „gebaut, Handtest offen“. Ledger mit allen Rulings und Messwerten.

```bash
git add Tools/archiv-altes-ash/check_wolf.py Tools/archiv-altes-ash/check_wolf_all.sh docs/archiv/vor-umps/tests/2026-10-09-abnahme-punkte.json docs/archiv/vor-umps/tests/seiten/ash-abnahme.html docs/archiv/vor-umps/tests/2026-10-09-abnahme.md docs/analysis/2026-10-08-gesamtueberblick-roadmap.md .superpowers/sdd/2026-10-10-paket-7d-wolf/progress.md
git commit -m "Paket 7d Task 8: Koop-Prüfung Wolf (Mitspieler gejagt, Biss/Treffer/Tod/Kadaver kommen an), Sammellauf check_wolf_all, Handtest-Punkte w7d-1..10 auf der Abnahme-Seite

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```
Danach frischer Prüfer über den ganzen Zweig (superpowers:requesting-code-review), Befunde einarbeiten, Tag `week-7d` erst nach S7evens Handtest.

---

## Self-Review (beim Schreiben erledigt)

- **Spec-Abdeckung:** Rudel 2–3 → Task 7 (`PackMin/PackMax`, Teil `revier`); nur nachts 21–5 → Task 7 (`IsNight`); einkreisen → Task 5 (`RingTick`); verletzt fliehen → Task 5 (`FleeTick`); Tod → Kadaver mit Messer → Task 6; Fleisch/Fell/Knochen/Sehne → Task 2 (`Ash_Wolf_Carcass`); Ziele Spieler/Banditen/Tiere → Task 2 (Fraktion) + Task 4 (`ziele`); ein Rudel pro Ort, neu nach 2 Spieltagen → Task 7 (`RespawnDays`); nur nahe Spielern/verschwinden fern → Task 7 (`ActivateRadius`/`DeactivateRadius`); Animal Variety Pack ohne neue Animationen → Task 3 (ABP, dynamische Montagen); Wolf 80/20 → Task 2/4; Koop/Netz-Regeln → Task 3 (Zeitwerte) + Task 8 (`koop`). Nicht im Umfang (Annahme 7): Sprungbiss, Heulen, Parier-Taumeln; Speichern/Laden-Test → Paket 8 (Annahme 12).
- **Platzhalter:** keine „TBD“. Werte, die nur der Editor kennt, sind als Vorgabe eingetragen und an die Vorab-Prüfung (Task 1, V1–V7) gebunden; jede solche Stelle nennt ihren V-Abschnitt.
- **Namens-Konsistenz:** `AshBiteStart`/`AshHitStart`/`AshHitDir`/`AshDeathStart` (Figur, Task 3) werden in Task 4–6 und im ABP gleich benutzt; `MarkBite`/`MarkDeath` an der Figur; `AC_AshWolf`-Variable heißt an der Figur `AshWolf`; `Fleeing` wird in Task 4 angelegt (BiteTick liest es) und in Task 5 gesetzt; `CarcassDelay`, `RingRadius`, `RingSpin`, `FleeBelowHealth`, `FleeDistance` stehen in `AW_VALUES` (create_wolf.py) und in den Abschnitten; Revier-Werte in `DEN_VALUES` und `place_wolfsrevier.py` mit denselben Namen; Prüfplatz `Wolfsfeld_Start` und Revier `Wolfsrevier_Feld` in Skript und Prüfung gleich.
- **Review Focus:** jeder der fünf Punkte hat seinen Prüfteil (koop, ziele, kadaver, revier ×2).
