"""Frau zeigen ohne Bildschirm (26.10.): Körper- und Gesichts-Mesh aus Koepfe/Unpacked/MH_Ash_F_K1 als Probe-Actors auf die Figur-Bühne
von L_AshMainMenu stellen, Play, „Neues Spiel“ öffnen (Kamera CamFigur, Kulisse), die ESRPG-Vorschau-Figur (Mann) verstecken,
Shot showui (ganz), Gesichtskamera, Shot showui, Play beenden, Probe-Actors wieder löschen (Karte bleibt wie vorher).
Aufruf: bash Tools/run_check.sh Tools/figur_frau_bild.py ASH-FRAUBILD   (Editor offen, kein Play)"""
import unreal
TAG = "ASH-FRAUBILD"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
KARTE = "/Game/Ash/World/Maps/L_AshMainMenu"; before = ED.get_editor_world().get_path_name().split(".")[0]
UNPACKED = "/Game/Ash/Characters/MetaHumans/Koepfe/Unpacked/MH_Ash_F_K1"
MAIN = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshMainMenu").generated_class()
if ED.get_editor_world().get_path_name().split(".")[0] != KARTE: les.load_level(KARTE)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
meshes = {}
for a in ar.get_assets_by_path(UNPACKED, True):
    if str(a.asset_class_path.asset_name) == "SkeletalMesh":
        n = str(a.asset_name)
        if "Body" in n: meshes["Body"] = a
        elif "Face" in n: meshes["Face"] = a
print(TAG, "Meshes:", {k: str(v.asset_name) for k, v in meshes.items()})
if "Body" not in meshes: raise RuntimeError(f"{TAG}: kein Körper-Mesh unter {UNPACKED}")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
probes = []
for k, a in meshes.items():
    act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, -97), unreal.Rotator(roll=0, pitch=0, yaw=90))   # Mesh schaut nach +Y; 90 = zur Kamera (-X)
    act.set_actor_label(f"FrauProbe_{k}")
    act.get_editor_property("skeletal_mesh_component").set_editor_property("skeletal_mesh_asset", a.get_asset())
    probes.append(act)
st = {"t": 0.0, "i": 0}
def world(): return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]
def main(): return [w for w in unreal.WidgetLibrary.get_all_widgets_of_class(world(), MAIN, False) if w.is_in_viewport()][0]
def s_culture(): unreal.SystemLibrary.execute_console_command(world(), "culture=de")
def s_open(): main().call_method("MenuChosen", (unreal.Name("New"),)); print(TAG, "offen")
def s_hide():
    ch = main().get_editor_property("CharacterReference")
    if ch: ch.set_actor_hidden_in_game(True); print(TAG, "Vorschau-Mann versteckt")
def s_shot(): unreal.SystemLibrary.execute_console_command(world(), "Shot showui"); print(TAG, "Bild ganz")
def s_face(): main().get_editor_property("Pick").call_method("FigurGesicht", (True,))
def s_shot2(): unreal.SystemLibrary.execute_console_command(world(), "Shot showui"); print(TAG, "Bild Gesicht")
def s_end(): les.editor_request_end_play()
STEPS = [(7.0, s_culture), (8.5, s_open), (11.0, s_hide), (12.5, s_shot), (13.0, s_face), (15.0, s_shot2), (15.5, s_end)]
def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0: return
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            for p in probes: eas.destroy_actor(p)
            if ED.get_editor_world().get_path_name().split(".")[0] != before: les.load_level(before)
            print(TAG, "PASSED (Probe-Actors entfernt, Bilder in Ash/Saved/Screenshots/WindowsEditor)")
        return
    tt, fn = STEPS[st["i"]]
    if st["t"] < tt: return
    st["i"] += 1
    try: fn()
    except Exception as e: print(TAG, "fehler", e)
les.editor_request_begin_play(); h = unreal.register_slate_post_tick_callback(tick); print(TAG, "gestartet")
