# Eschen-Baum: Play mit 1 Spieler. Baum V2_Esche_1 fällen und zerlegen (HitTree wie ein Axthieb), am Boden muss Ash_Wood_Ash liegen. Dazu Tabellen: Rezept Ash_Recipe_HandleAsh braucht Ash_Wood_Ash und steht in einer Herstell-Liste, Stahl-Rezepte brauchen Ash_Handle_Ash. Speichert nichts.
# Aufruf: Tools/run_check.sh Tools/check_esche.py ASH-ESCHECHECK   (Editor offen mit L_AshTests_V2, kein Play)
import csv, json
import unreal

TAG = "ASH-ESCHECHECK"
GS = unreal.GameplayStatics
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
LIB = unreal.DataTableFunctionLibrary
ITEM = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item").generated_class()
st = {"t": 0.0, "s": 0, "f": []}


def soll(ok, text):
    print(f"{TAG} {'ok' if ok else 'FEHLER'} {text}")
    if not ok:
        st["f"].append(text)


def zeilen(name):
    return {r["Name"]: json.dumps(r, ensure_ascii=False) for r in json.loads(LIB.export_data_table_to_json_string(unreal.load_asset(DT + name)))}


def tabellen():
    bp = zeilen("DT_Blueprints")
    soll("Ash_Wood_Ash" in bp.get("Ash_Recipe_HandleAsh", ""), "Rezept Eschenstiel braucht Eschenholz")
    stahl = [k for k, v in bp.items() if "Ash_Handle_Ash" in v and k != "Ash_Recipe_HandleAsh"]
    soll(len(stahl) >= 12, f"Rezepte mit Eschenstiel: {len(stahl)} {stahl}")
    # DT_CraftingLists enthält nur Start-Rezepte; Eschenstiel kommt mit Beruf Holz Stufe 3 (ash_recipe_info.csv)
    info = next(r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_recipe_info.csv", encoding="utf-8")) if r["Row"] == "Ash_Recipe_HandleAsh")
    soll(info["Unlock"] == "Beruf" and "Workbench" in info["List"], f"Eschenstiel freigeschaltet über {info['Unlock']} {info['Profession']} {info['ProfessionLevel']}, {info['List']}")
    for k in ("FullDestruct", "Stueck"):
        soll("Ash_Wood_Ash" in zeilen("DT_LootLists").get(f"Ash_Tree_Ash_{k}", ""), f"Beute {k} enthält Eschenholz")


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def baum():
    return next(a for a in GS.get_all_actors_of_class(welt(), unreal.Actor) if a.get_actor_label() == "V2_Esche_1")


def hieb(n):
    b = baum()
    pc = GS.get_player_controller(welt(), 0)
    for _ in range(n):
        b.call_method("HitTree", (b.get_actor_location() + unreal.Vector(0, 0, 100), 200.0, pc))


def boden():
    p = baum().get_actor_location(); z = {}
    for a in GS.get_all_actors_of_class(welt(), ITEM):
        if (a.get_actor_location() - p).length() < 2500:
            t = str(a.get_editor_property("ItemHandle").row_name)
            z[t] = z.get(t, 0) + 1
    return z


def tick(dt):
    if les.is_in_play_in_editor() and unreal.EditorLevelLibrary.get_pie_worlds(False):
        st["t"] += dt
        t = st["t"]
        try:
            if st["s"] == 0 and t > 8:
                b = baum()
                GS.get_player_pawn(welt(), 0).set_actor_location(b.get_actor_location() + unreal.Vector(-600, 0, 150), False, False)
                print(TAG, "Baum", b.get_class().get_name(), "Leben", b.get_editor_property("Durability"), "Stücke", b.get_editor_property("Stuecke"), "Modell", b.get_editor_property("DefaultMesh").get_name())
                st["s"] = 1
            elif st["s"] == 1 and t > 10:
                hieb(3); st["s"] = 2
            elif st["s"] == 2 and t > 17:
                b = baum()
                soll(b.get_editor_property("Destructed"), "Baum ist gefallen")
                st["n"] = b.get_editor_property("Stuecke")
                hieb(1); st["s"] = 3; st["w"] = t
            elif st["s"] == 3 and t > st["w"] + 0.7:
                st["n"] -= 1; st["w"] = t
                if st["n"] > 0:
                    hieb(1)
                else:
                    st["s"] = 4
            elif st["s"] == 4 and t > st["w"] + 2:
                z = boden()
                soll(z.get("Ash_Wood_Ash", 0) > 0, f"Am Boden: {z}")
                st["s"] = 5; les.editor_request_end_play()
        except Exception as e:
            soll(False, str(e)[:200]); st["s"] = 5; les.editor_request_end_play()
    elif st["t"] > 0 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
        print(f"{TAG} {'PASSED' if not st['f'] else 'FAILED'} {st['f']}")


tabellen()
CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "PlayNetMode": "PIE_Standalone"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
