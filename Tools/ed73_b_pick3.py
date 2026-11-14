exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"; C = "/Game/Ash/UI/Menus/WBP_AshCharacters"
frage = w_(P, "Frage"); rc = w_(C, "Rueckfrage")
for pr in ("background", "horizontal_alignment", "vertical_alignment", "padding", "brush_color"):
    try: frage.set_editor_property(pr, rc.get_editor_property(pr))
    except Exception as e: print("Frage", pr, str(e)[:80])
# Slot der Frage in der Wurzel wie bei Characters
fs, rs = frage.slot, rc.slot
for pr in ("horizontal_alignment", "vertical_alignment", "padding"):
    try: fs.set_editor_property(pr, rs.get_editor_property(pr))
    except Exception as e: print("slot", pr, str(e)[:80])
t, tc = w_(P, "FrageText"), w_(C, "FrageText")
for pr in ("font", "color_and_opacity", "justification", "auto_wrap_text", "text_transform_policy"):
    try: t.set_editor_property(pr, tc.get_editor_property(pr))
    except Exception as e: print("text", pr, str(e)[:80])
ks, kc = w_(P, "FrageKnoepfe").slot, w_(C, "FrageKnoepfe").slot
for pr in ("padding", "horizontal_alignment", "vertical_alignment"):
    try: ks.set_editor_property(pr, kc.get_editor_property(pr))
    except Exception as e: print("knoepfe", pr, str(e)[:80])
t.slot.set_editor_property("padding", unreal.Margin(0,0,0,0))
t.slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
# Reihenfolge: Weiter (gold) links, Verwerfen rechts (so lassen); Abstand zwischen Knoepfen wie Characters
print("ok", frage.get_editor_property("visibility"))
