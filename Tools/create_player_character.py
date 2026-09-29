# Paket 2 Schritt 6: /Game/Ash/Characters/Player/BP_AshPlayerCharacter – ESRPG-Spielfigur (Kind von
# BP_Character_Player_Survivor) mit MetaHuman-Körper. Übernimmt Gesicht, Kleidung und Haare aus Epics BP_MH_Ash_M.
#   Mesh (CharacterMesh0) = MetaHuman-Körper + ABP_Jess_MH (umgerechnete ESRPG-Animationen)
#   MH_Face / MH_Outfit am Körper, Haar-Komponenten am Gesicht (wie in BP_MH_Ash_M)
#   Jess-Teile und Jess-Anpassungslisten leer, EquipmentCharacterID "MetaHuman" (ESRPG-Ausrüstung hat nur Jess-Meshes)
#   alle Animations-Tabellenverweise → DT_AshAnimations_Player
# Mehrfach ausführbar: vorhandene Bauteile werden nur aktualisiert. Folgen der Kleidung (Leader Pose): SetupMetaHuman (DSL).
import unreal

PATH, NAME = "/Game/Ash/Characters/Player", "BP_AshPlayerCharacter"
MH_BP = "/Game/MetaHumans/MH_Ash_M/BP_MH_Ash_M"
OLD_DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Animations_Player"
NEW_DT = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary

bp = unreal.load_asset(f"{PATH}/{NAME}")
if not bp:
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Characters/Players/BP_Character_Player_Survivor").generated_class())
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, PATH, unreal.Blueprint, f)


def components(blueprint):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(blueprint):
        o = lib.get_object(lib.get_data(h))
        if o and isinstance(o, unreal.ActorComponent):
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, o))
    return out


def add(parent_handle, cls, name):
    existing = components(bp)
    if name in existing:
        return existing[name][1]
    params = unreal.AddNewSubobjectParams(parent_handle=parent_handle, new_class=cls, blueprint_context=bp)
    handle, fail = sds.add_new_subobject(params)
    if not lib.is_handle_valid(handle):
        raise RuntimeError(f"ASH-PLAYER: {name} nicht angelegt: {fail}")
    sds.rename_subobject(handle, unreal.Text(name))
    return lib.get_object(lib.get_data(handle))


mh = components(unreal.load_asset(MH_BP))
own = components(bp)
body_handle = own["CharacterMesh0"][0]

# Gesicht und Kleidung am Körper
face = add(body_handle, unreal.SkeletalMeshComponent, "MH_Face")
face.set_skeletal_mesh_asset(mh["Face"][1].get_skeletal_mesh_asset())
face.set_editor_property("anim_class", mh["Face"][1].get_editor_property("anim_class"))
outfit_src = mh["SkeletalMesh"][1]
outfit = add(body_handle, unreal.SkeletalMeshComponent, "MH_Outfit")
outfit.set_skeletal_mesh_asset(outfit_src.get_skeletal_mesh_asset())

# Haare am Gesicht (Groom + Bindung wie im MetaHuman-Blueprint)
face_handle = components(bp)["MH_Face"][0]
grooms = []
for key in ("Hair", "Eyebrows", "Eyelashes", "Beard", "Mustache", "Fuzz"):
    src = mh.get(key, (None, None))[1]
    if not src or not src.get_editor_property("groom_asset"):
        continue
    g = add(face_handle, unreal.GroomComponent, f"MH_{key}")
    g.set_editor_property("groom_asset", src.get_editor_property("groom_asset"))
    g.set_editor_property("binding_asset", src.get_editor_property("binding_asset"))
    grooms.append(key)

# Klassen-Standardwerte
cdo = unreal.get_default_object(bp.generated_class())
body = cdo.get_editor_property("mesh")
body.set_skeletal_mesh_asset(mh["Body"][1].get_skeletal_mesh_asset())
body.set_editor_property("anim_class", unreal.load_asset("/Game/Ash/Characters/Animations/Retargeted/ABP_Jess_MH").generated_class())
for prop in ("DefaultHeadMesh", "DefaultBodyMesh", "DefaultPantsMesh", "DefaultHandsMesh", "DefaultFeetMesh"):
    cdo.set_editor_property(prop, None)
cdo.set_editor_property("CustomizedHeadMeshes", [None])
cdo.set_editor_property("CustomizedPantsMeshes", [None])
cdo.set_editor_property("EquipmentCharacterID", unreal.Name("MetaHuman"))


def repoint(value):
    """DataTableRowHandle (auch in Listen/Maps) von DT_Animations_Player auf DT_AshAnimations_Player."""
    if isinstance(value, unreal.DataTableRowHandle):
        dt = value.get_editor_property("data_table")
        if dt and dt.get_path_name().startswith(OLD_DT):
            return unreal.DataTableRowHandle(data_table=NEW_DT, row_name=value.get_editor_property("row_name")), 1
        return value, 0
    if isinstance(value, unreal.Map):  # an Ort und Stelle ändern (Kopie aus get_editor_property)
        n = 0
        for k in list(value.keys()):
            nv, c = repoint(value[k])
            value[k] = nv
            n += c
        return value, n
    if isinstance(value, unreal.Array):
        n = 0
        for i in range(len(value)):
            nv, c = repoint(value[i])
            value[i] = nv
            n += c
        return value, n
    return value, 0


ANIM_VARS = ["FirstAttackAnims", "ShootAnims", "ShootAimingAnims", "ReloadAnims", "ReloadAimingAnims", "ChargeStartAnims",
             "ChargeReleaseAnims", "ThrowAnims", "ThrowAimingAnims", "ToolAnims", "ToolHitAnims", "ShovelAnim", "ShovelMissAnim",
             "StartFishingAnim", "CatchFishAnim", "UseAnims", "UseMagicAnims", "DefaultJumpAnim", "LandingAnim", "JumpAnims",
             "DefaultHitReactionAnim", "HitReactionAnims", "BlockHitReactionAnims", "DeathDefaultAnim", "DeathSwimmingAnim",
             "LoginAnim", "LogoutAnim", "DialogueAnim", "GreetingsAnim", "EmoteAnims"]
total = 0
for prop in ANIM_VARS:
    new, n = repoint(cdo.get_editor_property(prop))
    if n:
        cdo.set_editor_property(prop, new)
        total += n

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
cdo = unreal.get_default_object(bp.generated_class())
left = [p for p in ANIM_VARS if OLD_DT in (lambda v: v.export_text() if hasattr(v, "export_text") else str(v))(cdo.get_editor_property(p))]
print("ASH-PLAYER Bauteile:", sorted(k for k in components(bp) if k.startswith("MH_")), "| Haare:", grooms)
print("ASH-PLAYER Körper:", cdo.get_editor_property("mesh").get_skeletal_mesh_asset().get_name(), cdo.get_editor_property("mesh").get_editor_property("anim_class").get_name())
print("ASH-PLAYER Animationsverweise umgestellt:", total, "| noch alt:", left, "| Ausrüstungs-ID:", cdo.get_editor_property("EquipmentCharacterID"))
