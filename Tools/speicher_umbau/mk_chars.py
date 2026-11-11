"""Legt Test-Charakter-Dateien an (Editor, ohne Play) ueber die Test-Hilfsfunktionen am AC_AshCharakterClient.
Host 4 Gegenstaende (Id TESTH), Gast 8 (Id TESTG, oder TESTH wenn GAST_GLEICH). Optionen: aktueller Charakter TESTH."""
import unreal
GAST_GLEICH = False
def items(ps):
    return sum(1 for it in ps.get_editor_property("Inventory") if str(it.get_editor_property("ID")) not in ("None", ""))
def entry(slot, key="demo"):
    s = unreal.GameplayStatics.load_game_from_slot(slot, 0)
    for k, v in s.get_editor_property("Players Save").items():
        if str(k) == key: return v
ac = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
h = entry("DefaultServerSave"); g = entry("SAVE_C59170234291977E014B118C63B275EB")
print("PROBE items", items(h), items(g))
ac.call_method("TestDateiSchreiben", ("CHAR_TESTH_Host", "TESTH", "Host", h))
ac.call_method("TestDateiSchreiben", ("CHAR_TESTH_Gast", "TESTH" if GAST_GLEICH else "TESTG", "Gast", g))
ac.call_method("TestOptionenSetzen", ("TESTH",))
print("PROBE mk fertig")
