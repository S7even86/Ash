# Prüfung Kapitel 15 Farming Teil 1 (Plan docs/superpowers/plans/2026-10-28-farming.md): Tabellen und Klassen im Editor, dann im Play
# (1 Spieler, offene Karte) Beet, Mais, Rübe und Komposter per Konsole `summon`, Werte über die Testhilfe BFL_AshFarmTest
# (Tools/add_farming.mjs testhilfe). Geprüft:
#   tabelle   Bau-Zeilen zeigen auf BP_Ash*, Gießkanne 20 Ladungen, Rezept an der Werkbank, Kanne in AC_AshWater.ContainerIDs
#   klassen   Standardwerte (Beet ½ Tag Wasser, Dünger 2× für 1 Tag, Mais 1,5 / Rübe 1 Tag, Netz 1×/s)
#   giessen   ein ESRPG-Treffer (+30 s) füllt ¼ Beet; trocken wächst nichts, nass 1 s/s
#   duenger   ein Sack wird entnommen, gedüngt wächst die Pflanze doppelt so schnell
#   nachwachsen  Ernte (CollectPlant) beim Mais -> sofort wieder 51 %, nicht reif; Rübe verschwindet
#   kompost   3 verdorbenes Fleisch bzw. 10 Fasern -> 1 Dünger; 2 Fleisch + 5 Fasern -> nichts
# Aufruf: Tools/run_check.sh Tools/check_farming.py ASH-FARMCHECK   (Editor offen, kein Play)
import unreal

TAG = "ASH-FARMCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
DIR = "/Game/Ash/Systems/Farming"
TAGS = 3600.0
errs, st, A = [], {"t": 0.0, "i": 0}, {}
cls = {n: unreal.load_asset(f"{DIR}/{n}").generated_class() for n in ("BP_AshCropPlot_Small", "BP_AshPlant_Corn", "BP_AshPlant_Beet", "BP_AshCompostBin")}
BFL = unreal.get_default_object(unreal.load_asset("/Game/Ash/Dev/Farming/BFL_AshFarmTest").generated_class())


def pruef(ok, text):
    print(f"{TAG} {'ok ' if ok else 'FEHLER'} {text}")
    if not ok:
        errs.append(text)


# ---------- ohne Play: Tabellen und Klassen ----------
LIB = unreal.DataTableFunctionLibrary
P = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
bo = LIB.export_data_table_to_json_string(unreal.load_asset(P + "DT_BuildingObjects"))
for z, k in [("Building_Farming_CropPlot_Small", "BP_AshCropPlot_Small"), ("Building_Farming_CropPlot_Large", "BP_AshCropPlot_Large"),
             ("Building_Farming_Plant_Corn", "BP_AshPlant_Corn"), ("Building_Farming_Plant_Pumpkin", "BP_AshPlant_Pumpkin"),
             ("Building_CompostBin", "BP_AshCompostBin")]:
    i = bo.find(f'"Name": "{z}"')
    pruef(i >= 0 and f"{k}.{k}_C" in bo[i:i + 1500], f"tabelle {z} -> {k}")
it = LIB.export_data_table_to_json_string(unreal.load_asset(P + "DT_Items"))
i = it.find('"Name": "Usable_WateringCan"')
pruef(i >= 0 and '"MaxCharges": 20' in it[i:i + 4000], "tabelle Gießkanne MaxCharges 20")
cl = LIB.export_data_table_to_json_string(unreal.load_asset(P + "DT_CraftingLists"))
i = cl.find('"Name": "Workbench"')
pruef(i >= 0 and "Ash_Recipe_WateringCan" in cl[i:cl.find('"Name"', i + 10)], "tabelle Rezept Gießkanne in der Werkbank-Liste")
wcdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/Systems/Water/AC_AshWater").generated_class())
pruef("Usable_WateringCan" in [str(x) for x in wcdo.get_editor_property("ContainerIDs")], "tabelle Gießkanne in AC_AshWater.ContainerIDs")
cp = unreal.get_default_object(cls["BP_AshCropPlot_Small"])
pruef(abs(cp.get_editor_property("MaxWateredTime") - TAGS / 2) < 1 and abs(cp.get_editor_property("FertilizedTime") - TAGS) < 1
      and abs(cp.get_editor_property("FertilizedMultiplier") - 2) < 0.01, "klassen Beet: Wasser ½ Tag, Dünger 2× für 1 Tag")
pruef(abs(unreal.get_default_object(cls["BP_AshPlant_Corn"]).get_editor_property("MaxGrowthTime") - 1.5 * TAGS) < 1
      and unreal.get_default_object(cls["BP_AshPlant_Corn"]).get_editor_property("CanRespawn"), "klassen Mais 1,5 Tage, wächst nach")
pruef(abs(unreal.get_default_object(cls["BP_AshPlant_Beet"]).get_editor_property("MaxGrowthTime") - TAGS) < 1
      and not unreal.get_default_object(cls["BP_AshPlant_Beet"]).get_editor_property("CanRespawn"), "klassen Rübe 1 Tag, wächst nicht nach")
pruef(cp.get_editor_property("net_update_frequency") <= 1.01, "klassen Netz 1× je Sekunde")


# ---------- im Play ----------
def welt():
    w = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
    return w, unreal.GameplayStatics.get_player_controller(w, 0)


def g(name, prop):
    return A[name].get_editor_property(prop)


def bfl(fn, *args):
    # der Welt-Bezug steht je nach Ladeweg der Bibliothek hinten (frisch von der Platte) oder vorn (eben erst angelegt)
    try:
        return BFL.call_method(fn, args + (welt()[0],))
    except Exception:
        return BFL.call_method(fn, (welt()[0],) + args)


def s_summon():
    w, pc = welt()
    for n in cls:
        unreal.SystemLibrary.execute_console_command(w, f"summon {DIR}/{n}.{n}_C", pc)


def s_finden():
    w, pc = welt()
    for key, n in [("plot", "BP_AshCropPlot_Small"), ("corn", "BP_AshPlant_Corn"), ("beet", "BP_AshPlant_Beet"), ("comp", "BP_AshCompostBin")]:
        found = unreal.GameplayStatics.get_all_actors_of_class(w, cls[n])
        if not found:
            raise RuntimeError(f"summon {n} hat nichts erzeugt (Cheats aus?)")
        A[key] = found[-1]
        bfl("FertigBauen", A[key], pc)
        for c in A[key].get_components_by_class(unreal.ActorComponent):
            if c.get_name() == "ContainerComponent":   # ESRPG richtet den Behälter nur im BeginPlay fertiger Objekte ein
                try:
                    c.call_method("InitComponent")
                except Exception as ex:
                    print(f"{TAG} Probe InitComponent {key}: {ex}")
    for p in ("corn", "beet"):
        bfl("SetPlant", A[p], A["plot"], 0.0, False)
    bfl("SetWater", A["plot"], 0.0)
    ok = bfl("AddItem", A["comp"], unreal.Name("Usable_SpoiledMeat"), 3)
    n = bfl("ItemCount", A["comp"], unreal.Name("Usable_SpoiledMeat"))
    print(f"{TAG} Probe Komposter: hinzugefügt {ok}, Fleisch {n}, Bauteile {[c.get_name() for c in A['comp'].get_components_by_class(unreal.ActorComponent)]}")
    bfl("SetCompostRest", A["comp"], 2.0)


def s_treffer():
    st["g0"] = g("corn", "GrowthTime")
    pruef(st["g0"] < 0.05, f"giessen trocken wächst nichts (Wachstum {st['g0']:.2f})")
    bfl("SetWater", A["plot"], 30.0)   # wie ein ESRPG-Wasser-Treffer auf ein leeres Beet


def s_treffer_pruef():
    w = g("plot", "WateredTime")
    pruef(430 <= w <= 452, f"giessen ein Treffer füllt ¼ Beet (Nässe {w:.0f}, erwartet ~450)")
    st["g1"], st["t1"] = g("corn", "GrowthTime"), st["t"]


def s_duenger():
    gr = (g("corn", "GrowthTime") - st["g1"]) / (st["t"] - st["t1"])
    pruef(0.8 <= gr <= 1.2, f"giessen nass wächst 1 s je s ({gr:.2f})")
    k = bfl("ItemCount", A["comp"], unreal.Name("Component_Fertilizer"))
    pruef(k == 1, f"kompost 3 verdorbenes Fleisch -> 1 Dünger ({k})")
    pruef(bfl("ItemCount", A["comp"], unreal.Name("Usable_SpoiledMeat")) <= 0, "kompost Fleisch verbraucht")
    bfl("AddItem", A["comp"], unreal.Name("Component_Fiber"), 10)
    bfl("SetCompostRest", A["comp"], 2.0)
    bfl("SetWater", A["plot"], 1800.0)
    bfl("AddItem", A["plot"], unreal.Name("Component_Fertilizer"), 1)


def s_duenger_an():
    pruef(bool(g("plot", "IsFertilized")), "duenger Beet gedüngt")
    pruef(bfl("ItemCount", A["plot"], unreal.Name("Component_Fertilizer")) <= 0, "duenger Sack entnommen")
    st["g2"], st["t2"] = g("corn", "GrowthTime"), st["t"]


def s_duenger_pruef():
    gr = (g("corn", "GrowthTime") - st["g2"]) / (st["t"] - st["t2"])
    pruef(1.7 <= gr <= 2.3, f"duenger gedüngt wächst doppelt ({gr:.2f})")
    k = bfl("ItemCount", A["comp"], unreal.Name("Component_Fertilizer"))
    pruef(k == 2 and bfl("ItemCount", A["comp"], unreal.Name("Component_Fiber")) <= 0, f"kompost 10 Fasern -> 1 Dünger (Dünger {k})")
    bfl("AddItem", A["comp"], unreal.Name("Usable_SpoiledMeat"), 2)
    bfl("AddItem", A["comp"], unreal.Name("Component_Fiber"), 5)
    bfl("SetCompostRest", A["comp"], 2.0)
    for p, mx in (("corn", 1.5 * TAGS), ("beet", TAGS)):
        bfl("SetPlant", A[p], A["plot"], mx, False)


def s_ernte():
    pruef(int(g("corn", "GrowthStage")) == 2, f"nachwachsen Mais reif (Stufe {g('corn', 'GrowthStage')})")
    w, pc = welt()
    bfl("Harvest", A["corn"], pc)
    bfl("Harvest", A["beet"], pc)


def s_ernte_pruef():
    gt, mx = g("corn", "GrowthTime"), 1.5 * TAGS
    pruef(not g("corn", "IsCollected") and 0.5 * mx <= gt <= 0.53 * mx, f"nachwachsen Mais nach der Ernte auf 51 % ({gt / mx:.1%}), nicht abgeerntet")
    pruef(int(g("corn", "GrowthStage")) == 1, f"nachwachsen Mais Stufe 1 ({g('corn', 'GrowthStage')})")
    try:
        weg = not unreal.SystemLibrary.is_valid(A["beet"]) or A["beet"].is_actor_being_destroyed()
    except Exception:
        weg = True
    pruef(weg, "nachwachsen Rübe nach der Ernte verschwunden")
    k = bfl("ItemCount", A["comp"], unreal.Name("Component_Fertilizer"))
    pruef(k == 2, f"kompost 2 Fleisch + 5 Fasern -> kein Dünger (Dünger {k})")


STEPS = [(10.0, s_summon), (12.0, s_finden), (13.0, s_treffer), (13.6, s_treffer_pruef), (16.0, s_duenger),
         (17.0, s_duenger_an), (20.0, s_duenger_pruef), (21.0, s_ernte), (24.5, s_ernte_pruef), (25.0, None)]


def tick(dt_):
    st["t"] += dt_
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            for x in errs:
                print(f"{TAG} FEHLER {x}")
            print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as ex:
        errs.append(f"Ausnahme in {fn.__name__ if fn else 'Ende'}: {ex}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
