# Einmal-Korrektur 09.10. (Abnahme hu4): Die ComponentMask-Knoten in M_AshBar und M_AshRing hatten R und G an (Standard eines neuen
# Knotens) – der „v“-Kanal lieferte so u: Glanzstreifen der Leisten links über 30 % statt oben, Füllung der Statuskreise von der
# Seite. Setzt je Knoten genau einen Kanal (nach Lage wie in setup_ui_style.py), kompiliert und speichert die beiden Materialien.
# Aufruf: ue_remote.py G:/Game/Tools/fix_ui_masks.py --timeout 60   (Editor offen, kein Play)
import unreal

TAG = "ASH-MASKFIX"
mel = unreal.MaterialEditingLibrary
WANT = {"M_AshBar": {-60: "r", 80: "g"}, "M_AshRing": {0: "g"}}
for name, by_y in WANT.items():
    m = unreal.load_asset(f"/Game/Ash/UI/Style/{name}")
    done = []
    for e in unreal.MaterialEditingLibrary.get_material_expressions(m) if hasattr(mel, "get_material_expressions") else []:
        if not isinstance(e, unreal.MaterialExpressionComponentMask):
            continue
        ch = by_y.get(e.get_editor_property("material_expression_editor_y"))
        if ch is None:
            raise RuntimeError(f"{name}: unbekannter Maskenknoten bei y={e.get_editor_property('material_expression_editor_y')}")
        for c in ("r", "g", "b", "a"):
            e.set_editor_property(c, c == ch)
        done.append(ch)
    if sorted(done) != sorted(by_y.values()):
        raise RuntimeError(f"{name}: erwartet {sorted(by_y.values())}, gefunden {done}")
    mel.recompile_material(m)
    print(f"{TAG} {name}: {done} gesetzt, gespeichert {unreal.EditorAssetLibrary.save_loaded_asset(m, False)}")
