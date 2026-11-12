# Probe: Ruestung wie in hm_play.vorbereiten setzen, in Testdatei CHAR_ZZ_Probe schreiben, neu laden, Felder ausgeben, Testdatei loeschen.
import os, re, unreal
ps = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C")).get_editor_property("PlayerData")
a = ps.get_editor_property("armor")
for k, w in {"ChestArmor": "Ash_Cloth_Linen_Body", "LegsArmor": "Ash_Cloth_Linen_Legs"}.items():
    a.set_editor_property(re.sub(r"(?<=[a-z])(?=[A-Z])", " ", k), w)
ps.set_editor_property("armor", a)
ac = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
ac.call_method("TestDateiSchreiben", ("CHAR_ZZ_Probe", "ZZ", "Probe", ps))
g = unreal.GameplayStatics.load_game_from_slot("CHAR_ZZ_Probe", 0)
print("RPROBE geladen", g)
b = g.get_editor_property("PlayerData").get_editor_property("armor")
print("RPROBE", b.get_editor_property("Chest Armor"), b.get_editor_property("Legs Armor"))
f = "H:/ASH/Saved/SaveGames/CHAR_ZZ_Probe.sav"
if os.path.exists(f): os.remove(f)
