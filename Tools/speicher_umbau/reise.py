"""Pruefung reise (Anschluss Aufgabe 1): BFL_AshReise.ReistMit/BleibtZurueck im Play (lauf1.sh)."""
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
ERG = {"ok": 0, "fehl": 0}
def pruef(name, ist, soll):
    ok = ist == soll
    ERG["ok" if ok else "fehl"] += 1
    print("PROBE", "OK " if ok else "FEHL", name, "ist", ist, "soll", soll)
def w0():
    return [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
def flach(r):
    if isinstance(r, (list, tuple)) and len(r) == 1 and isinstance(r[0], (list, tuple)): return r[0]
    return r
def baue(basis, slots, vorlage, n=24):
    inv = []
    for i in range(n):
        it = vorlage.copy(); iid, amt = slots.get(i, ("None", 0))
        it.set_editor_property("ID", iid); it.set_editor_property("Amount", amt); inv.append(it)
    ps = basis.copy(); ps.set_editor_property("Inventory", inv)
    return ps
def tests():
    w = w0()
    cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Libraries/BFL_AshReise.BFL_AshReise_C"))
    ds = unreal.GameplayStatics.load_game_from_slot("DefaultServerSave", 0)
    basis = [v for k, v in ds.get_editor_property("Players Save").items()][0]
    vorlage = list(basis.get_editor_property("Inventory"))[0]
    for iid, soll in (("Ash_Sword", True), ("Ash_Hatchet_Stone", True), ("Ash_Hammer_Iron", True), ("Ash_Wood", False), ("Ash_Torch", True), ("Molotov", False), ("Ash_GibtEsNicht", False)):
        pruef("ReistMit " + iid, cdo.call_method("ReistMit", (w, iid)), soll)
    rucksack = baue(basis, {0: ("Ash_Sword", 1), 1: ("Ash_Hatchet_Stone", 1), 2: ("Ash_Wood", 20), 3: ("Ash_Bread", 6)}, vorlage)
    for stufe in (0, 1, 2):
        r = cdo.call_method("BleibtZurueck", (w, rucksack, stufe))
        print("PROBE roh", stufe, r)
        pruef("BleibtZurueck Stufe %d" % stufe, [str(x) for x in flach(r)], [] if stufe != 1 else ["20 Wood", "6 Bread"])
    print("PROBE ERGEBNIS", ERG)
def takt(dt):
    try:
        st["t"] += dt
        if st["i"] == 0 and st["t"] > 20.0:
            tests(); les.editor_request_end_play(); st["i"] = 1
        elif st["i"] == 1 and not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
    except Exception as e:
        import traceback
        print("PROBE FEHLER", e, traceback.format_exc())
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
h = unreal.register_slate_post_tick_callback(takt)
les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
