"""Hautton-Probe im Figur-Fenster ohne Bildschirm (26.10.): Play in L_AshMainMenu, „Neues Spiel“, dann je Kopf (Zeile 0 ‹) die Materialien
von Gesicht und Körper der Vorschau-Figur samt „Basecolor Global Multiply Post-Bake“ ausgeben. Findet, ob der Hautton am Gesicht greift.
Aufruf: bash Tools/run_check.sh Tools/figur_hautprobe.py ASH-HAUTPROBE"""
import unreal
TAG = "ASH-HAUTPROBE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
KARTE = "/Game/Ash/World/Maps/L_AshMainMenu"; before = ED.get_editor_world().get_path_name().split(".")[0]
MAIN = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshMainMenu").generated_class()
st = {"t": 0.0, "i": 0}
def world(): return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]
def main():
    return [w for w in unreal.WidgetLibrary.get_all_widgets_of_class(world(), MAIN, False) if w.is_in_viewport()][0]
def s_open(): main().call_method("MenuChosen", (unreal.Name("New"),)); print(TAG, "offen")
def dump():
    m = main(); p = m.get_editor_property("Pick"); ch = m.get_editor_property("CharacterReference")
    print(TAG, "Wahl", [str(x) for x in p.get_editor_property("FigurWahl")][:2])
    for name in ("MH_Face", "MH_Body", "Mesh"):
        c = next((x for x in ch.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name() == name), None)
        if not c: print(TAG, name, "fehlt"); continue
        for i in range(c.get_num_materials()):
            mat = c.get_material(i)
            if mat is None: continue
            slot = str(c.get_material_slot_names()[i]) if i < len(c.get_material_slot_names()) else "?"
            tint = "-"
            if isinstance(mat, unreal.MaterialInstanceDynamic):
                try: v = mat.get_vector_parameter_value("Basecolor Global Multiply Post-Bake"); tint = f"({v.r:.2f},{v.g:.2f},{v.b:.2f})"
                except Exception as e: tint = f"? {e}"
            if "head" in slot.lower() or "body" in slot.lower() or name == "Mesh" and i < 2:
                print(TAG, name, i, slot, mat.get_class().get_name(), mat.get_name(), "Eltern", mat.get_editor_property("parent").get_name() if hasattr(mat, "parent") or isinstance(mat, unreal.MaterialInstance) else "-", "Tint", tint)
def s_dump1(): dump()
def s_prev(): main().get_editor_property("Pick").call_method("FigurWechsel", (0, -1))
def s_dump2(): dump()
def s_end(): les.editor_request_end_play()
STEPS = [(8.0, s_open), (11.0, s_dump1), (11.5, s_prev), (13.5, s_dump2), (14.0, s_end)]
def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0: return
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            if ED.get_editor_world().get_path_name().split(".")[0] != before: les.load_level(before)
            print(TAG, "PASSED (Probe, kein Urteil)")
        return
    tt, fn = STEPS[st["i"]]
    if st["t"] < tt: return
    st["i"] += 1
    try: fn()
    except Exception as e: print(TAG, "fehler", e)
if ED.get_editor_world().get_path_name().split(".")[0] != KARTE: les.load_level(KARTE)
les.editor_request_begin_play(); h = unreal.register_slate_post_tick_callback(tick); print(TAG, "gestartet")
