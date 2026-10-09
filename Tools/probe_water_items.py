# Messsonde (nur lesen) für „Behälter lassen sich nicht füllen“: alle Gegenstände in Inventar und Schnellleiste der eigenen Figur
# mit Zeile, Schlucken und Maximum, dazu Wasser-Zustand. Aufruf: ue_remote.py G:/Game/Tools/probe_water_items.py --timeout 30
import unreal

TAG = "ASH-WPROBE"
WATER = unreal.load_asset("/Game/Ash/Systems/Water/AC_AshWater").generated_class()
for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    ch = pc.get_controlled_pawn() if pc else None
    if not ch:
        continue
    print(f"{TAG} Welt {w.get_name()} Figur {ch.get_name()} Ort {ch.get_actor_location()}")
    wc = ch.get_component_by_class(WATER)
    for k in ("ContainerIDs", "HoldToFill", "PressTime", "LastUseTime"):
        try:
            v = wc.get_editor_property(k)
            print(f"{TAG}   {k} = {list(v) if hasattr(v, '__iter__') and not isinstance(v, str) else v}")
        except Exception as ex:
            print(f"{TAG}   {k} ? {ex}")
    for cname in ("InventoryContainer", "HotbarContainer"):
        try:
            cont = ch.get_editor_property(cname)
        except Exception:
            cont = None
        if not cont:
            print(f"{TAG}   {cname} fehlt"); continue
        items = cont.get_editor_property("Items")
        for i, it in enumerate(items):
            txt = it.export_text()
            if 'RowName="' not in txt or 'RowName="None"' in txt:
                continue
            row = txt.split('RowName="')[1].split('"')[0]
            ch_ = [p for p in txt.split(",") if p.startswith("Charges")]
            print(f"{TAG}   {cname}[{i}] {row} {ch_}")
