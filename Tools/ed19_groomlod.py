# ed19: Versuch - Groom-Asset (nur im Speicher, nicht gespeichert) auf ein einziges LOD (Straehnen) kuerzen / zuruecksetzen. Aufruf: ... ed19_groomlod.py kurz|zurueck
import sys, unreal
M = sys.argv[1]
P = "/Game/Ash/Characters/MetaHumans/Grooms/K1/"
for n in ("Hair_S_BrushCut_K1", "Beard_S_Curly_K1", "Eyebrows_M_FlatThick_K1"):
    a = unreal.load_asset(P + n)
    g = list(a.get_editor_property("hair_groups_lod"))
    t = g[0].get_editor_property("lo_ds")
    print("ED19", n, "lods", len(t))
    if M == "kurz":
        open(f"C:/Users/s7eve/AppData/Local/Temp/groomlod_{n}.txt", "w").write(g[0].export_text())
        g[0].set_editor_property("lo_ds", t[:1])
        a.set_editor_property("hair_groups_lod", g)
        print("ED19", n, "jetzt", len(a.get_editor_property("hair_groups_lod")[0].get_editor_property("lo_ds")))
if M == "zurueck":   # LOD-Liste aus der vor dem Versuch gesicherten Textform wiederherstellen (nichts speichern)
    for n in ("Hair_S_BrushCut_K1", "Beard_S_Curly_K1", "Eyebrows_M_FlatThick_K1"):
        a = unreal.load_asset(P + n)
        g = list(a.get_editor_property("hair_groups_lod"))
        txt = open(f"C:/Users/s7eve/AppData/Local/Temp/groomlod_{n}.txt").read()
        neu = unreal.HairGroupsLOD()
        print("ED19", n, "import", neu.import_text(txt) if hasattr(neu, "import_text") else "kein import_text")
        g[0] = neu
        a.set_editor_property("hair_groups_lod", g)
        print("ED19", n, "lods", len(a.get_editor_property("hair_groups_lod")[0].get_editor_property("lo_ds")), "gleich", a.get_editor_property("hair_groups_lod")[0].export_text() == txt)
