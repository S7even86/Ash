# Kapitel 16 (29.10., S7even: „Topf mit Gestell als Upgrade über dem Feuer, am besten mit Snappoint am Lagerfeuer“):
#  1. BP_AshCampfire: Modell Warzone SM_CampFire (Paar A), Andockpunkt AshPotSocket1 (SceneComponent, Tags BuildComponent + AshPotSocket)
#     über der Feuermitte und Eintrag AshPotSocket in SnapSettings (Muster wie Tools/setup_hausteile.py, Struct nur über Text).
#  2. BP_AshCookingPot (legt Tools/setup_station_parts.py an): SocketName = AshPotSocket -> rastet beim Setzen auf dem Feuer ein;
#     IgnoredBuildingTypes = Bautyp des Lagerfeuers, sonst sperrt dessen Baukollision den Platz.
#  Die Stufe (Campfire -> Campfire2) schaltet AC_AshStationLevel am Lagerfeuer um, sobald der Topf im Umkreis steht (setup_station_level.py).
# Reihenfolge: setup_station_parts.py -> setup_station_level.py -> dieses Skript. Wiederholbar.
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_cookingpot.py" --timeout 300
import re
import unreal

TAG = "ASH-COOKPOT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
FEUER = "/Game/Ash/Items/BP_AshCampfire"
TOPF = "/Game/Ash/Items/CookingPot/BP_AshCookingPot"
FEUER_MODELL = "/Game/Vendor/Medieval_Warzone/Meshes/SM_CampFire"
DOCK = "AshPotSocket"
WALL = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Modular/BP_Building_Wall"   # Muster-Eintrag, falls das Feuer keine SnapSettings hat


def bauteile(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
    return out


def vorlage(bp, name):
    o = sdl.get_object_for_blueprint(bauteile(bp)[name][1], bp)
    if o.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG}: {name} gehört nicht {bp.get_name()} (geerbt)")
    return o


feuer = unreal.load_asset(FEUER)
bt = bauteile(feuer)
print(f"{TAG} Bauteile Lagerfeuer: {sorted(bt)}")
modell = unreal.load_asset(FEUER_MODELL)
if "StaticMesh" in bt and modell:
    sm = vorlage(feuer, "StaticMesh")
    b = modell.get_bounding_box()
    sm.set_editor_property("static_mesh", modell)
    sm.set_editor_property("relative_location", unreal.Vector(-(b.max.x + b.min.x) / 2, -(b.max.y + b.min.y) / 2, -b.min.z))
kn = f"{DOCK}1"
if kn not in bt:
    wurzel = bt.get("DefaultSceneRoot", next(iter(bt.values())))[0]
    h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel, new_class=unreal.SceneComponent, blueprint_context=feuer))
    if not fehler.is_empty():
        raise RuntimeError(f"{TAG}: Andockpunkt nicht angelegt ({fehler})")
    sds.rename_subobject(h, unreal.Text(kn))
ob = vorlage(feuer, kn)
ob.set_editor_property("component_tags", ["BuildComponent", DOCK])
ob.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
cdo = unreal.get_default_object(feuer.generated_class())
snap = cdo.get_editor_property("SnapSettings")
muster = next(iter(snap.values()), None) or next(iter(unreal.get_default_object(unreal.load_asset(WALL).generated_class()).get_editor_property("SnapSettings").values()))
v = muster.copy()
t = re.sub(r'(SocketName_[^=]*=)"[^"]*"', rf'\1"{DOCK}"', muster.export_text())
v.import_text(re.sub(r"(PrimitiveAmount_[^=]*=)\d+", r"\g<1>1", t))
snap = {k: x for k, x in snap.items() if str(k) != DOCK}
snap[unreal.Name(DOCK)] = v
cdo.set_editor_property("SnapSettings", snap)
unreal.BlueprintEditorLibrary.compile_blueprint(feuer)
print(f"{TAG} Lagerfeuer gespeichert {eal.save_loaded_asset(feuer, only_if_is_dirty=False)}, SnapSettings {[str(k) for k in snap]}")

topf = unreal.load_asset(TOPF)
tcdo = unreal.get_default_object(topf.generated_class())
tcdo.set_editor_property("SocketName", DOCK)
tcdo.set_editor_property("IgnoredBuildingTypes", [cdo.get_editor_property("BuildingType")])
unreal.BlueprintEditorLibrary.compile_blueprint(topf)
print(f"{TAG} Topf gespeichert {eal.save_loaded_asset(topf, only_if_is_dirty=False)}, SocketName {tcdo.get_editor_property('SocketName')}")
