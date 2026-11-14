# ed73 Befund 32 (Einstellungen): Uebernehmen traegt den goldenen Hauptknopf, Zurueck ist schlicht (Stil/Text-Stil der beiden Knoepfe getauscht).
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshSettings"
bp = unreal.load_asset(P)
z, u = w_(P, "KnopfZurueck"), w_(P, "KnopfUebernehmen")
tz, tu = w_(P, "KnopfZurueckText"), w_(P, "KnopfUebernehmenText")
sz, su = z.get_editor_property("widget_style"), u.get_editor_property("widget_style")
if "AshKnopfGold" not in str(sz): raise RuntimeError("Zurueck ist nicht gold: schon umgebaut?")
z.set_editor_property("widget_style", su); u.set_editor_property("widget_style", sz)
for pr in ("color_and_opacity", "font"):
    a, b = tz.get_editor_property(pr), tu.get_editor_property(pr)
    tz.set_editor_property(pr, b); tu.set_editor_property(pr, a)
# Innenabstand der Huellen angleichen (gold: oben 6, schlicht: oben 7)
for n in ("Zurueck", "Uebernehmen"):
    ih = w_(P, f"Knopf{n}Inhalt")
    print(n, ih.slot.get_editor_property("padding"))
for n in ("Zurueck", "Uebernehmen"):
    t = w_(P, f"Knopf{n}Taste")
    print(n, "Taste", t.get_editor_property("visibility") if t else None)
print("is_enabled", u.get_editor_property("is_enabled"), u.get_editor_property("render_opacity"))
BT.compile_blueprint(bp) if False else None
