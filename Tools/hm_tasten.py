# Hauptmenue Aufgabe 10 (E, 11.11.): Tasten-Kaestchen aus WBP_AshSettings (Ring-Hinweise E/Q) einklappen; WBP_AshPauseMenu hat seine Kaestchen schon eingeklappt
# (TasteEsc, TasteE, RueckNeinTaste, RueckJaTaste, KnopfEinladenTaste: Sichtbarkeit COLLAPSED, geprueft). Tastatur bleibt bedienbar (Ereignisse unberuehrt).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/hm_tasten.py" --project Ash --timeout 120
import unreal

TAG = "HM-TASTEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")


def wid(pfad, n):
    name = pfad.rsplit("/", 1)[1]
    wt = unreal.find_object(None, f"{pfad}.{name}:WidgetTree")
    for w in unreal.ObjectIterator(unreal.Widget):
        if w.get_outer() == wt and w.get_name() == n:
            return w


S = "/Game/Ash/UI/Menus/WBP_AshSettings"
b = unreal.load_asset(S)
for n in ("RingE", "RingQ"):
    w = wid(S, n)
    w.modify()
    w.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
unreal.BlueprintEditorLibrary.compile_blueprint(b)
st = str(b.get_editor_property("status"))
if "UP_TO_DATE" not in st:
    raise RuntimeError(f"{TAG}: Kompilieren {st} - nicht gespeichert")
unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False)
print(TAG, "PASSED", st, [str(wid(S, n).get_editor_property("visibility")) for n in ("RingE", "RingQ")])
