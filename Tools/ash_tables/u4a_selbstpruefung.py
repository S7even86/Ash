# U4a Selbstprüfung im Play (u4a_shot.py-Schritte, STEP vor exec setzen; Ausgabe „U4AT OK|FEHLER …“). Braucht t_common.py und t_pick.py aus dem Prüf-Ordner.
import re
exec(open(r"C:/Users/s7eve/AppData/Local/Temp/claude/611a1e650b1f4753/0b7580d2-2a06-4206-8878-2c460b2585d0/scratchpad/t_common.py", encoding="utf-8").read())
wc = wi.get_editor_property("W_Crafting")
CH = unreal.load_class(None, "/Game/Ash/Core/Components/BPC_ChestInventoryComponent.BPC_ChestInventoryComponent_C")


def ok(name, cond, info=""):
    print("U4AT", "OK" if cond else "FEHLER", name, str(info)[:300])


def ids():
    return {int(x.split(":")[0]): re.sub(r"x\d+$", "", x.split(":")[1]) for x in items()}


def actor(label):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == label][0]


def offen():
    return hud.get_editor_property("InteractableWidgets").is_visible()


def bench_ids(bc):
    out = {}
    for i, s in enumerate(bc.get_editor_property("Inventory")):
        m = re.search(r'ID_[^=]*="?([^",]*)"?,Amount_[^=]*=(\d+)', s.export_text())
        if m and m.group(1) not in ("None", "") and int(m.group(2)) > 0:
            out[i] = m.group(1)
    return out


if STEP == "start":
    ok("Start: Inventar zu", not offen())
    ok("Start: nur Fackel auf F", ids() == {9: "Ash_Torch"}, ids())
    ok("Inventar hat 24 Plätze", len(inv.get_editor_property("Inventory")) == 24)
elif STEP == "pick":
    exec(open(r"C:/Users/s7eve/AppData/Local/Temp/claude/611a1e650b1f4753/0b7580d2-2a06-4206-8878-2c460b2585d0/scratchpad/t_pick.py", encoding="utf-8").read())
elif STEP == "pick2":
    d = ids()
    ok("Aufheben: nichts auf 1–9", not any(k < 9 for k in d), d)
    ok("Aufheben: Rucksack ab Platz 11", all(k >= 9 for k in d) and 10 in d, d)
    ok("Aufheben: Schmuckplätze leer", not any(21 <= k <= 23 for k in d), d)
    hud.call_method("Toggle Inventory HUD", (True, 0))
elif STEP == "inv":
    ok("Fenster offen", offen())
    g = grid
    ok("Raster: Plätze 1–10 eingeklappt", all(not g.get_child_at(i).is_visible() for i in range(10)))
    ok("Raster: Schmuck 22–24 eingeklappt", all(not g.get_child_at(i).is_visible() for i in (21, 22, 23)))
    ok("Fokus beim Spieler", wih.has_user_focus(pc))
    ok("Schnellleiste F zeigt Fackel", "Ash_Torch" in wi.get_editor_property("AshHI9").get_editor_property("Item Data").export_text())
    ok("Schnellleiste Nummer 9 sichtbar", str(wi.get_editor_property("AshHI8").get_editor_property("SlotNumber").get_text()) == "9" and wi.get_editor_property("AshHI8").get_editor_property("SlotNumber").is_visible())
    inv.call_method("SERVER Swap Items", (10, inv, 0, inv))
    inv.call_method("SERVER Swap Items", (11, inv, 21, inv))
elif STEP == "inv2":
    d = ids()
    ok("Ziehen auf Schnellleiste (Platz 1)", d.get(0) == "Ash_Stone", d)
    ok("Sperre: Beil nicht auf Ring-Platz", 21 not in d and d.get(11) == "Ash_Hatchet_Stone", d)
    ok("Fenster-Schnellleiste Platz 1 zeigt Stein", "Ash_Stone" in wi.get_editor_property("AshHI0").get_editor_property("Item Data").export_text())
    wi.call_method("AshHover", (grid.get_child_at(11),))
    wi.call_method("AshKey", ("Delete", False))
elif STEP == "del":
    ok("Zerstören: Rückfrage sichtbar", wi.get_editor_property("AshConfirmBox").is_visible())
    wi.call_method("AshKey", ("Enter", False))
elif STEP == "del2":
    ok("Zerstören: Beil weg", "Ash_Hatchet_Stone" not in ids().values(), ids())
    for i, n in (("Ash_Apple", 3), ("Ash_Knife", 1), ("Ash_Plank", 5), ("Ash_Cloth_Linen_Body", 1), ("Ash_Stick", 4)):
        inv.call_method("Add Item or Drop", (i, n, unreal.Vector(0, 0, 0)))
    wi.call_method("AshKey", ("F", False))
elif STEP == "sort":
    d = ids()
    order = [d[k] for k in sorted(d) if 10 <= k <= 20]
    cats = [wi.call_method("AshCatOfID", (unreal.Name(x),))[0] for x in order]
    ok("Sortieren nach Art", cats == sorted(cats), list(zip(order, cats)))
    ok("Sortieren: Schnellleiste bleibt", d.get(0) == "Ash_Stone" and d.get(9) == "Ash_Torch", d)
    wi.call_method("AshKey", ("G", True))
elif STEP == "dropall":
    wi.call_method("AshKey", ("Enter", False))
elif STEP == "dropall2":
    d = ids()
    ok("Alles fallenlassen: Rucksack leer", not any(10 <= k <= 20 for k in d), d)
    ok("Alles fallenlassen: Schnellleiste bleibt", d.get(0) == "Ash_Stone" and d.get(9) == "Ash_Torch", d)
    wi.call_method("AshKey", ("T", False))
elif STEP == "loot":
    ok("Nearby: T nimmt wieder auf", any(10 <= k <= 20 for k in ids()), ids())
    wih.call_method("AshTabStep", (1,))
elif STEP == "craft":
    ok("Q/E: Reiter Crafting", wih.get_editor_property("AshTab") == 1, wih.get_editor_property("AshTab"))
    cl = wc.get_editor_property("CraftingList")
    first = cl.get_child_at(0).get_class().get_name() if cl.get_children_count() else ""
    ok("Rezeptliste: Gruppenüberschrift oben", "AshCraftHeader" in first, first)
    names = [str(cl.get_child_at(i).get_editor_property("Item ID")) for i in range(cl.get_children_count()) if "Listing" in cl.get_child_at(i).get_class().get_name()]
    ok("Rezeptliste: keine doppelten", len(names) == len(set(names)), len(names) - len(set(names)))
    st = [str(cl.get_child_at(i).get_editor_property("AshLStatus").get_text()) for i in range(cl.get_children_count()) if "Listing" in cl.get_child_at(i).get_class().get_name()]
    ok("Statuszeile gefüllt", all(s for s in st) and any("missing" in s or s == "All parts" for s in st), st[:4])
    wc.call_method("AshCSetFilter", (1,))
elif STEP == "craft2":
    cl = wc.get_editor_property("CraftingList")
    vis = [str(cl.get_child_at(i).get_editor_property("Item ID")) for i in range(cl.get_children_count()) if "Listing" in cl.get_child_at(i).get_class().get_name() and cl.get_child_at(i).is_visible()]
    cats = {wi.call_method("AshCatOfID", (unreal.Name(x),))[0] for x in vis}
    ok("Filter Tools: nur Werkzeuge", cats == {1}, (cats, vis[:5]))
    wc.call_method("AshCSetFilter", (0,))
    inv.call_method("Add Item or Drop", ("Ash_Stick", 20, unreal.Vector(0, 0, 0)))
    inv.call_method("Add Item or Drop", ("Ash_Stone", 30, unreal.Vector(0, 0, 0)))
elif STEP == "craft3":
    wc.call_method("AshAllClick")
    ok("All: größte machbare Menge > 1", wc.get_editor_property("Amount") > 1, wc.get_editor_property("Amount"))
    ok("Dauer angezeigt", str(wc.get_editor_property("AshRDur").get_text()).startswith("Time "), wc.get_editor_property("AshRDur").get_text())
    ok("Werte: Weight", str(wc.get_editor_property("AshRS1_L").get_text()) == "Weight", wc.get_editor_property("AshRS1_V").get_text())
    ok("Zutaten grün umrandet", any(grid.get_child_at(i).get_editor_property("AshIngr").is_visible() for i in range(10, 21)))
    wi.call_method("AshKey", ("F", False))
    wc.call_method("Craft")
    wc.call_method("Craft")
elif STEP == "craft4":
    ps = hud.get_editor_property("W_PlayerStats")
    ok("Anheften: Rezept im HUD", str(ps.get_editor_property("AshPinID")) not in ("None", ""), ps.get_editor_property("AshPinID"))
    q = wc.get_editor_property("CraftingQueue")
    ok("Warteschlange: 2 Kacheln", q.get_children_count() == 2, q.get_children_count())
    ok("Kopf: n running", "2 running" in str(wc.get_editor_property("AshCQueueHead_R").get_text()), wc.get_editor_property("AshCQueueHead_R").get_text())
    wc.call_method("AshCQClearAll")
elif STEP == "craft5":
    ok("Clear: Warteschlange leer", wc.get_editor_property("CraftingQueue").get_children_count() == 0)
    wi.call_method("AshKey", ("F", False))
    hud.call_method("Toggle Inventory HUD", (False, 0))
elif STEP == "bench":
    wb = actor("AshT_8_Werkbank")
    pawn.set_actor_location(wb.get_actor_location() + unreal.Vector(150, 0, 100), False, True)
    wb.call_method("BPI_Interaction_Interact", (pc, 0))
elif STEP == "bench2":
    bc = actor("AshT_8_Werkbank").get_component_by_class(CH)
    ok("Werkbank: Kasten sichtbar", wi.get_editor_property("AshBenchBox").is_visible() and wi.get_editor_property("AshBenchOn"))
    ok("Werkbank: richtige Werkbank", wi.get_editor_property("AshBench") == bc)
    k = min(x for x in ids() if 10 <= x <= 20)
    inv.call_method("SERVER Swap Items", (k, inv, 0, bc))
elif STEP == "bench3":
    bc = actor("AshT_8_Werkbank").get_component_by_class(CH)
    ok("Werkbank: Gegenstand im Lager", 0 in bench_ids(bc), bench_ids(bc))
    ok("Werkbank: Fach zeigt ihn", bench_ids(bc).get(0, "x") in wi.get_editor_property("AshBS0").get_editor_property("Item Data").export_text())
    wi.call_method("AshKey", ("T", False))
elif STEP == "bench4":
    bc = actor("AshT_8_Werkbank").get_component_by_class(CH)
    ok("Werkbank: T holt alles", bench_ids(bc) == {}, bench_ids(bc))
    inv.call_method("Add Item or Drop", ("Ash_Hatchet_Stone", 1, unreal.Vector(0, 0, 0)))
    for i, n in (("Ash_Wood", 6), ("Ash_SharpStone", 2), ("Ash_Linen", 2)):
        inv.call_method("Add Item or Drop", (i, n, unreal.Vector(0, 0, 0)))
elif STEP == "repair":
    arr = inv.get_editor_property("Inventory")
    k = [i for i, v in ids().items() if v == "Ash_Hatchet_Stone"][0]
    inv.call_method("Decerase Durability", (k, 0.7))
    dur = float(re.search(r"Durability_\d+_[0-9A-F]+=([0-9.]+)", inv.get_editor_property("Inventory")[k].export_text()).group(1))
    ok("Reparatur-Test: Beil beschädigt", dur < 0.5, dur)
    wi.call_method("AshHover", (grid.get_child_at(k),))
    wi.call_method("AshKey", ("R", False))
elif STEP == "repair2":
    ok("Reparieren: Auftrag in der Warteschlange", wc.get_editor_property("CraftingQueue").get_children_count() >= 1, wc.get_editor_property("CraftingQueue").get_children_count())
elif STEP == "repair3":
    arr = inv.get_editor_property("Inventory")
    k = [i for i, v in ids().items() if v == "Ash_Hatchet_Stone"][0]
    dur = float(re.search(r"Durability_\d+_[0-9A-F]+=([0-9.]+)", arr[k].export_text()).group(1))
    ok("Reparieren: Haltbarkeit wieder voll", dur >= 0.99, dur)
    hud.call_method("Toggle Inventory HUD", (False, 0))
elif STEP == "chest":
    ch = actor("AshT_9_Truhe_Leer")
    pawn.set_actor_location(ch.get_actor_location() + unreal.Vector(150, 0, 100), False, True)
    ch.call_method("BPI_Interaction_Interact", (pc, 0))
elif STEP == "chest2":
    ok("Kiste: Fenster im Kisten-Modus", wi.get_editor_property("AshLayoutState") == 2, wi.get_editor_property("AshLayoutState"))
    wi.call_method("AshKey", ("G", False))
elif STEP == "chest3":
    bc = actor("AshT_9_Truhe_Leer").get_component_by_class(CH)
    ok("Kiste: G lagert ein", len(bench_ids(bc)) > 0, bench_ids(bc))
    ok("Kiste: Schnellleiste bleibt", ids().get(0) == "Ash_Stone" and ids().get(9) == "Ash_Torch", ids())
    wi.call_method("AshKey", ("T", False))
elif STEP == "chest4":
    bc = actor("AshT_9_Truhe_Leer").get_component_by_class(CH)
    ok("Kiste: T nimmt alles", bench_ids(bc) == {}, bench_ids(bc))
    hud.call_method("Toggle Inventory HUD", (False, 0))
elif STEP == "fire":
    f = actor("AshT_11_Lagerfeuer")
    pawn.set_actor_location(f.get_actor_location() + unreal.Vector(150, 0, 100), False, True)
    f.call_method("BPI_Interaction_Interact", (pc, 0))
elif STEP == "fire2":
    ok("Lagerfeuer: Feuer-Ansicht", wi.get_editor_property("AshLayoutState") == 3 and wi.get_editor_property("AshRefineryBox").is_visible(), wi.get_editor_property("AshLayoutState"))
    hud.call_method("Toggle Inventory HUD", (False, 0))
