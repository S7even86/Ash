# Paket 7d Task 3 (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md): Wolf-Figur und Animations-Blueprint.
#   /Game/Ash/Systems/Combat/AC_AshWolf               Bauteil (Logik: Tools/add_wolf.mjs)
#   /Game/Ash/Characters/Enemies/ABP_AshWolf         Animations-Blueprint auf SK_Wolf_Skeleton (Graph: add_wolf.mjs figur,
#                                                     Sequenzen: setup_wolf_anim.py)
#   /Game/Ash/Characters/Enemies/BP_AshEnemy_Wolf    Kind von ESRPG BP_Character_Base (Rezept ESRPG-Tier-Video,
#     esrpg-community-wissen §1.6): Hauptmodell SK_Wolf + ABP_AshWolf, Jess-Teile leer, Fraktion Wolf, KI Detour-Controller,
#     Werte laut Vorab-Prüfung V2 (docs/analysis/2026-10-10-paket-7d-wolf-vorabpruefung.md).
# Mehrfach ausführbar (setzt Werte jedes Mal neu). Aufruf: ue_remote.py "G:/Game/Tools/create_wolf.py" --project Ash --timeout 300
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
CAPSULE = (20.0, 50.0)       # Radius, halbe Höhe (cm) – Vorab V1
MESH_Z, MESH_YAW = -50.0, -90.0   # Vorab V1 (Füße auf Kapselboden, Kopf +Y im Modell -> +X der Figur)
JESS_PARTS = []   # Vorab V2: die Grundfigur hat keine Jess-Teile (die gehören erst zu BP_Character_Human)
BASE_VALUES = {   # Namen laut Vorab V2 (Grundfigur); die vier Ausrüstungs-Werte gibt es nur an BP_Character_Human
    "MeleeDistance": 200.0, "ThreatDistance": 300.0, "AggressionDistance": 3000.0, "ChasingDistance": 4000.0,
    "AlarmRadius": 2000.0,          # Rudel-Alarm: ein angegriffener Wolf ruft die Rudelmitglieder im Umkreis 20 m
    "WalkSpeed": 200.0, "RunSpeed": 500.0, "DestroyCharacterTimer": 30.0,
    "CanAttack": True,
    "CharacterName": unreal.Text("Wolf")}   # Handtest S7even 10.10.: Lebensbalken/Lock-on zeigten keinen Namen („Character“)   # Grundfigur: aus -> ESRPG macht nie ein Ziel (UpdatePerceptionTarget verlangt CanAttack)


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


# Prüf-Helfer: erzeugt im Play Wolf/Bandit/Schwein (Funktion DebugSpawn aus add_wolf.mjs figur), steht im Ordner Wolfsrevier
spawner = bp_asset("/Game/Ash/Dev/BP_AshDebugSpawner", unreal.Actor)
eal.save_loaded_asset(spawner, only_if_is_dirty=False)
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
cdo.set_editor_property("ai_controller_class", unreal.load_asset(
    "/Game/EasySurvivalRPG/Blueprints/AI/Controllers/BP_AIController_Detour").generated_class())   # Ausweichen im Rudel
cdo.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
unreal.BlueprintEditorLibrary.compile_blueprint(wolf)
wolf.modify()
print(TAG, "Wolf gespeichert", eal.save_loaded_asset(wolf, only_if_is_dirty=False))
cdo = unreal.get_default_object(wolf.generated_class())
print(TAG, "Fraktion", cdo.get_editor_property("Faction"), "Beziehungen", cdo.get_editor_property("RelationshipsHandle").row_name,
      "Bauteile", sorted(comps(wolf)))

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

exec(open("G:/Game/Tools/ash_tables/schaden_csv.py", encoding="utf-8").read())   # Kapitel 8: Zahlen aus ash_schaden.csv
# AC_AshWolf-Werte (Task 4–6; fehlende Variablen gibt es erst nach dem jeweiligen add_wolf.mjs-Abschnitt)
AW_VALUES = {"BiteRange": 190.0, "BiteMinDot": 0.82, "BiteCooldown": 3.0, "BiteHitDelay": 0.35, "BiteDamage": schaden("AC_AshWolf", "BiteDamage"),
             "PackBiteGap": 0.8, "HitReactCooldown": 1.5, "RingRadius": 170.0, "RingSpin": 12.0,
             "FleeBelowHealth": schaden("AC_AshWolf", "FleeBelowHealth"), "FleeDistance": 3000.0, "CarcassDelay": 2.17}   # CarcassDelay = Länge ANIM_Wolf_Death (2,07 s) + 0,1 (Vorab V1)
acdo = unreal.get_default_object(unreal.load_asset(COMP).generated_class())
for k, val in AW_VALUES.items():
    try:
        acdo.set_editor_property(k, val)
    except Exception:
        print(TAG, "AC_AshWolf ohne", k, "(Abschnitt noch nicht gebaut)")
unreal.EditorAssetLibrary.save_loaded_asset(unreal.load_asset(COMP), only_if_is_dirty=False)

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
