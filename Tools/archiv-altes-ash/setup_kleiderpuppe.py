# Kapitel 16 (31.10., S7even zur Abnahme: Kleiderpuppe Variante B „eigene Puppe mit MetaHuman-Körper“): die Puppe zeigt dieselben Kleidungsmodelle wie der Spieler.
#  1. M_AshPuppeHolz: Holz, Masked, Ausblend-Masken AshMask_Body/Legs/Feet/Hands wie M_AshSkinBaked, damit der Körper nicht durch die Kleidung sticht.
#  2. AC_AshPuppe: Bauteil nach dem Muster von AC_AshKleidung. Server liest alle 0,5 s den Ausrüstungs-Container der Puppe und repliziert die Zeilen,
#     jeder Rechner setzt bei Wechsel Modell, Material und Maske. Listen Zeilen/Modelle/Masken/Materialien sind eine Kopie aus AC_AshKleidung (auch Tools/ash_tables/apply_kleidung.py hält sie gleich).
#  3. BP_AshMannequin = Kind von ESRPG BP_Building_Mannequin (Fach, Fenster bleiben geerbt): Holzscheibe, Körper AshKoerper in Standpose, Teile AshCloth_*, ESRPG-Modelle aus.
#  4. DT_BuildingObjects Building_Mannequin: Klasse, Vorschau, keine ESRPG-Trümmer.
# Wiederholbar. Aufruf (Ash-Editor offen, kein Play, Oberfläche Englisch): ue_remote.py "G:/Game/Tools/setup_kleiderpuppe.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-PUPPE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":   # Blueprint-DSL braucht englische Knotennamen
    unreal.InternationalizationLibrary.set_current_culture("en", False)
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
mel = unreal.MaterialEditingLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
ORDNER = "/Game/Ash/Items/Mannequin"
MAT = ORDNER + "/M_AshPuppeHolz"
AC = "/Game/Ash/Items/AC_AshPuppe"
BP = "/Game/Ash/Items/BP_AshMannequin"
PARENT = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Mannequin"
KOERPER = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
POSE = "/Game/Ash/Characters/Animations/Bewegung/GASP_MH/M_Neutral_Stand_Idle_Loop_MH"
EQUIP = "/Game/EasySurvivalRPG/Blueprints/Components/BP_EquipmentComponent.BP_EquipmentComponent_C"
FI = "/Game/Vendor/FantasyInterior01/Textures/T_WoodPlanks_01_"
WEISS = "/Game/Ash/Characters/Player/Kleidung/T_AshClothMask_White"
SCHEIBE_Z = 6.0

# 1) Material
if not eal.does_asset_exist(MAT):
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_AshPuppeHolz", ORDNER, unreal.Material, unreal.MaterialFactoryNew())
m = unreal.load_asset(MAT)
if not [e for e in mel.get_material_expressions(m)] if hasattr(mel, "get_material_expressions") else not mel.get_texture_parameter_names(m):
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("used_with_skeletal_mesh", True)
    m.set_editor_property("opacity_mask_clip_value", 0.33)
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    uv.set_editor_property("u_tiling", 5.0)
    uv.set_editor_property("v_tiling", 5.0)
    for t, prop, y in (("A", unreal.MaterialProperty.MP_BASE_COLOR, 0), ("N", unreal.MaterialProperty.MP_NORMAL, 300)):
        e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, y)
        e.set_editor_property("texture", unreal.load_asset(FI + t))
        if t == "N":
            e.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        mel.connect_material_expressions(uv, "", e, "UVs")
        mel.connect_material_property(e, "RGB", prop)
    rau = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 600)
    rau.set_editor_property("r", 0.7)
    mel.connect_material_property(rau, "", unreal.MaterialProperty.MP_ROUGHNESS)
    letzte = None
    for i, slot in enumerate(("Body", "Legs", "Feet", "Hands")):
        e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, 800 + i * 260)
        e.set_editor_property("parameter_name", f"AshMask_{slot}")
        e.set_editor_property("texture", unreal.load_asset(WEISS))
        if letzte is None:
            letzte = (e, "R")
        else:
            mal = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -500, 800 + i * 260)
            mel.connect_material_expressions(letzte[0], letzte[1], mal, "A")
            mel.connect_material_expressions(e, "R", mal, "B")
            letzte = (mal, "")
    mel.connect_material_property(letzte[0], letzte[1], unreal.MaterialProperty.MP_OPACITY_MASK)
    mel.recompile_material(m)
    eal.save_loaded_asset(m, only_if_is_dirty=False)
print(f"{TAG} Material {MAT}")


# 2) Bauteil
def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


def liste(kl):
    return f'(PinCategory="object",PinSubCategoryObject="{kl}",ContainerType=Array)'


if not eal.does_asset_exist(AC):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.ActorComponent)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("AC_AshPuppe", "/Game/Ash/Items", None, f)
ac = unreal.load_asset(AC)
SK = '(PinCategory="object",PinSubCategoryObject="/Script/Engine.SkeletalMeshComponent")'
VARS = {"Zeilen": '(PinCategory="name",ContainerType=Array)', "Modelle": liste("/Script/Engine.SkeletalMesh"), "Masken": liste("/Script/Engine.Texture2D"),
        "Materialien": liste("/Script/Engine.MaterialInterface"), "Weiss": '(PinCategory="object",PinSubCategoryObject="/Script/Engine.Texture2D")',
        "KoerperMID": '(PinCategory="object",PinSubCategoryObject="/Script/Engine.MaterialInstanceDynamic")', "Bereit": '(PinCategory="bool")'}
TEILE = ("Body", "Legs", "Feet", "Hands", "Head")
for s in TEILE:
    VARS.update({f"Teil{s}": SK, f"Id{s}": '(PinCategory="name")', f"RepId{s}": '(PinCategory="name")'})
da = [str(x) for x in bel.list_member_variable_names(ac)]
for n, p in VARS.items():
    if n not in da:
        bel.add_member_variable(ac, n, pin(p))
for s in TEILE:
    BT.set_variable_replication(ac, f"RepId{s}", unreal.BlueprintVariableReplication.REPLICATED)
for fn in ("Finden", "Lesen", "Anziehen", "Aktualisieren"):
    if not bel.find_graph(ac, fn):
        g = BT.add_function_graph(ac, fn)
        if fn == "Anziehen":
            BT.add_object_function_param(g, "Teil", unreal.SkeletalMeshComponent.static_class(), True)
            BT.add_function_param(g, "Id", "name", True)
            BT.add_function_param(g, "Maske", "name", True)
ENUM = {"Head": None, "Body": "NewEnumerator1", "Legs": "NewEnumerator2", "Hands": "NewEnumerator3", "Feet": "NewEnumerator4"}


OK = lambda x: f'(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName {x}) "None")'
EIGNER = "(Components|GetOwner)"


def setze_teil(s):
    return f'''        (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName teil) "AshCloth_{s}")
          (Variables|Default|SetTeil{s} (Utilities|Casting|CastToSkeletalMeshComponent :Object teil)))'''


def rep(s):
    slot = ENUM[s] or "NewEnumerator0"
    return f'''          (Variables|Default|SetRepId{s} (ItemsLibrary|Property|GetItemID (Equipment|GetEquipmentItem :self _eq :EquipmentSlot "{slot}")))'''


def wechsel(s):
    return f'''  (bind id{s} (Variables|Default|GetRepId{s}))
  (if (!= id{s} (Variables|Default|GetId{s}))
    (Variables|Default|SetId{s} id{s})
    (CallFunction|Anziehen :Teil (Variables|Default|GetTeil{s}) :Id id{s} :Maske "AshMask_{s}"))'''


GRAPHEN = {
    "Finden": f'''(fn Finden ()
  (for teil (Actor|GetComponentsByClass :self {EIGNER} :ComponentClass "/Script/Engine.SkeletalMeshComponent")
{chr(10).join(setze_teil(s) for s in TEILE)}
    (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName teil) "AshKoerper")
      (bind _koerper (Utilities|Casting|CastToSkeletalMeshComponent :Object teil))
      (Variables|Default|SetKoerperMID (Rendering|Material|CreateDynamicMaterialInstance :self _koerper :ElementIndex 0))
      (for folger (Actor|GetComponentsByClass :self {EIGNER} :ComponentClass "/Script/Engine.SkeletalMeshComponent")
        (if (not (Utilities|String|EqualExactly(String) (Utilities|GetObjectName folger) "AshKoerper"))
          (Components|SkinnedMesh|SetLeaderPoseComponent :self (Utilities|Casting|CastToSkeletalMeshComponent :Object folger) :NewLeaderBoneComponent _koerper :bForceUpdate true :bInFollowerShouldTickPose false)))))
  (Variables|Default|SetBereit true))''',
    "Anziehen": f'''(fn Anziehen (Teil Id Maske)
  (bind i (Utilities|Array|FindItem (Variables|Default|GetZeilen) Id))
  (for k (range 6)
    (Rendering|Material|SetMaterial :self Teil :ElementIndex k))
  (if (>= i 0)
    (Components|SkeletalMesh|SetSkeletalMeshAsset :self Teil :NewMesh (Utilities|Array|Get(acopy) (Variables|Default|GetModelle) i))
    (bind mat (Utilities|Array|Get(acopy) (Variables|Default|GetMaterialien) i))
    (if {OK("mat")}
      (Rendering|Material|SetMaterial :self Teil :ElementIndex 0 :Material mat))
    (bind mk (Utilities|Array|Get(acopy) (Variables|Default|GetMasken) i))
    (Rendering|Material|SetTextureParameterValue :self (Variables|Default|GetKoerperMID) :ParameterName Maske :Value (select {OK("mk")} mk (Variables|Default|GetWeiss)))
    (else
      (Components|SkeletalMesh|SetSkeletalMeshAsset :self Teil)
      (Rendering|Material|SetTextureParameterValue :self (Variables|Default|GetKoerperMID) :ParameterName Maske :Value (Variables|Default|GetWeiss)))))''',
    "Lesen": f'''(fn Lesen ()
  (Utilities|Casting|CastToBP_EquipmentComponent :Object (Actor|GetComponentByClass :self {EIGNER} :ComponentClass "{EQUIP}")
    (:then
      (bind _eq (Utilities|Casting|CastToBP_EquipmentComponent :Object (Actor|GetComponentByClass :self {EIGNER} :ComponentClass "{EQUIP}")))
{chr(10).join(rep(s) for s in TEILE)})
    (:CastFailed)))''',
    "Aktualisieren": f'''(fn Aktualisieren ()
  (if (not (Variables|Default|GetBereit))
    (CallFunction|Finden))
  (if (Networking|HasAuthority :self {EIGNER})
    (CallFunction|Lesen))
{chr(10).join(wechsel(s) for s in TEILE)})''',
    "EventGraph": '''(event EventBeginPlay
  (Components|SetIsReplicated :ShouldReplicate true)
  (Utilities|Time|SetTimerbyFunctionName self "Aktualisieren" 0.5 :bLooping true))''',
}
with tool_raising_exceptions():
    for name, code in GRAPHEN.items():
        g = BT.get_graph(ac, name)
        for n in BT.find_nodes(g, ""):
            if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
                BT.delete_node(n)
        BT.write_graph_dsl(g, code)
    BT.compile_blueprint(ac, True)
k_cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/AC_AshKleidung").generated_class())
cdo = unreal.get_default_object(ac.generated_class())
for n in ("Zeilen", "Modelle", "Masken", "Materialien", "Weiss"):
    cdo.set_editor_property(n, k_cdo.get_editor_property(n))
ac.modify()
print(f"{TAG} AC_AshPuppe gespeichert {eal.save_loaded_asset(ac, only_if_is_dirty=False)}, {len(cdo.get_editor_property('Zeilen'))} Kleidungszeilen")

# 3) Blueprint
if not eal.does_asset_exist(BP):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(PARENT).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshMannequin", "/Game/Ash/Items", None, f)
bp = unreal.load_asset(BP)


def gather():
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), h)
    return out


comps = gather()


def tpl(n):
    o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(comps[n]), bp)
    if o.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG}: {n} gehört nicht dem Kind")
    return o


def anhaengen(name, klasse, eltern="DefaultSceneRoot"):
    global comps
    if name not in comps:
        hh, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=comps[eltern], new_class=klasse, blueprint_context=bp))
        if not fail.is_empty():
            raise RuntimeError(f"{TAG}: {name} nicht angehängt ({fail})")
        if not name.startswith("AC_"):
            sds.rename_subobject(hh, unreal.Text(name))
        comps = gather()
    return tpl(next(n for n in comps if n.startswith(name)))


for n in ("BodyMesh", "PantsMesh", "HandsMesh", "FeetMesh", "HeadMesh", "BackpackMesh"):   # ESRPG-Rüstung sitzt nicht auf dem MetaHuman
    tpl(n).set_editor_property("visible", False)
holz = unreal.load_asset("/Game/Vendor/Medieval_Warzone/Materials/Instances/MI_WoodProps")
sm = tpl("StaticMesh")
sm.set_editor_property("static_mesh", unreal.load_asset("/Engine/BasicShapes/Cylinder"))
sm.set_editor_property("relative_scale3d", unreal.Vector(1.1, 1.1, SCHEIBE_Z / 100))
sm.set_editor_property("relative_location", unreal.Vector(0, 0, SCHEIBE_Z / 2))
sm.set_material(0, holz)
kk = anhaengen("AshKoerper", unreal.SkeletalMeshComponent)
kk.set_editor_property("skeletal_mesh_asset", unreal.load_asset(KOERPER))
kk.set_editor_property("relative_location", unreal.Vector(0, 0, SCHEIBE_Z))
kk.set_material(0, m)
kk.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
kk.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=unreal.load_asset(POSE), saved_looping=False, saved_playing=False, saved_position=0.0))
kk.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE)
kk.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
for s in TEILE:
    t = anhaengen(f"AshCloth_{s}", unreal.SkeletalMeshComponent, "AshKoerper")
    t.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
kl = anhaengen("AshKlickkoerper", unreal.BoxComponent)   # der Körper hat keine Kollision: dieser Kasten fängt den Blick und den Spieler
kl.set_editor_property("box_extent", unreal.Vector(28, 18, 90))
kl.set_editor_property("relative_location", unreal.Vector(0, 0, 96))
kl.set_collision_profile_name("BlockAllDynamic")
col = tpl("BuildCollision")
col.set_editor_property("box_extent", unreal.Vector(45, 45, 90))
col.set_editor_property("relative_location", unreal.Vector(0, 0, 96))
for n, (sx, sy) in (("SupportChecker", (1, 1)), ("SupportChecker2", (1, -1)), ("SupportChecker3", (-1, -1)), ("SupportChecker4", (-1, 1))):
    if n in comps:
        tpl(n).set_editor_property("relative_location", unreal.Vector(sx * 30, sy * 30, 0))
pu = anhaengen("AC_AshPuppe", ac.generated_class())
pu.set_editor_property("replicates", True)
bel.compile_blueprint(bp)
print(f"{TAG} BP gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}")

# 4) Bauzeile
build = Table("DT_BuildingObjects")
row = dict(build.before["Building_Mannequin"])
row.update({"Class": f"/Script/Engine.BlueprintGeneratedClass'{BP}.BP_AshMannequin_C'", "StaticMesh": "/Script/Engine.StaticMesh'/Game/Ash/Items/Mannequin/SM_AshPuppe.SM_AshPuppe'", "DestructibleClass": "None", "Name": text("Building_Mannequin.Name", "Kleiderpuppe"), "Icon": icon("/Game/Ash/UI/Icons/T_AshIcon_Building_Mannequin")})
build.upsert("Building_Mannequin", row)
build.commit()
print(f"{TAG} fertig")
