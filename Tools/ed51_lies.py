import unreal, sys
for s in ["SAVE_BED8FF2340B8DEB78449C1B7F8D210A2", "SAVE_A699D3F348D45DAE1F2585A48544925F"]:
    o = unreal.GameplayStatics.load_game_from_slot(s, 0)
    print("ED51-LIES", s[:13], "AshSpielzeit", o.get_editor_property("AshSpielzeit"), "AshZuletzt", o.get_editor_property("AshZuletzt"))
