# ed73: Stil-Tausch aus ed73_a_frage/ed73_d_set war ein Alias (beide Knoepfe gleich). Jetzt Stile aus eindeutigen Quellen kopieren.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
C = "/Game/Ash/UI/Menus/WBP_AshCharacters"; S = "/Game/Ash/UI/Menus/WBP_AshSettings"
def stil(dst, dtxt, src, stxt):
    dst.set_editor_property("widget_style", src.get_editor_property("widget_style"))
    for pr in ("color_and_opacity", "font"):
        dtxt.set_editor_property(pr, stxt.get_editor_property(pr))
def gold(w): return "AshKnopfGold" in str(w.get_editor_property("widget_style"))
# Characters: Nein = gold (Abbrechen), Ja = schlicht (Loeschen)
stil(w_(C, "FrageJa"), w_(C, "FrageJaText"), w_(C, "KnopfZurueck"), w_(C, "KnopfZurueckText"))
stil(w_(C, "FrageNein"), w_(C, "FrageNeinText"), w_(C, "KnopfWaehlen"), w_(C, "KnopfWaehlenText"))
print("Characters Nein gold", gold(w_(C, "FrageNein")), "Ja gold", gold(w_(C, "FrageJa")))
# Settings: Uebernehmen gold, Zurueck schlicht
stil(w_(S, "KnopfUebernehmen"), w_(S, "KnopfUebernehmenText"), w_(C, "KnopfWaehlen"), w_(C, "KnopfWaehlenText"))
stil(w_(S, "KnopfZurueck"), w_(S, "KnopfZurueckText"), w_(S, "KnopfStandard"), w_(S, "KnopfStandardText"))
print("Settings Uebernehmen gold", gold(w_(S, "KnopfUebernehmen")), "Zurueck gold", gold(w_(S, "KnopfZurueck")), "Standard gold", gold(w_(S, "KnopfStandard")))
