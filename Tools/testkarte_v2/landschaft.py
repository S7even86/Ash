# Testkarte V2: formt und bemalt die Brushify-Landschaft, die S7even am 28.10. von Hand angelegt hat (MI_Landscape_2041).
#  Höhe: flach auf 0, dazu der Badeteich als runde Mulde (Ufer flach auslaufend, Mitte 5,5 m tief).
#  Schichten: Grass überall, Desert für Arena und Schießbahn, Forest fürs Waldstück, Mud für Straßen und Gassen, Bauernhof,
#  Kampfstrecke und Teichufer, RemoveProcedural (kein Gras) unter Häusern, Pflaster, Marktplatz, Steg und im Teich.
# Weg: Masken werden in 8-Bit-Texturen gezeichnet und importiert (Höhe als Rot = oberes Byte, Grün = unteres Byte;
# flach = 128/0, am 28.10. per Export geprüft). Danach Tag IsLandscape und Überlappungen für ESRPG-Bauen.
# Räumt das 40-m-Becken (Wände, Grund, Rampen) ab und blendet alte Vorlagen-Böden aus, die sonst mit dem Boden flackern.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/landschaft.py   → Log ASH-LAND
import unreal, json, math, pathlib
G = json.loads(pathlib.Path("G:/Game/Tools/testkarte_v2/umzug.json").read_text(encoding="utf-8"))["grundriss"]
R = G["raeume"]
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
RL = unreal.RenderingLibrary
log = lambda t: unreal.log(f"ASH-LAND {t}")
FLACH, TIEF = 32768, 32768 - 704          # 704 Stufen = 5,5 m bei Z-Skala 100
TEICH_R, TEICH_INNEN = 21, 9               # Ufer beginnt bei 21 m, ab 9 m volle Tiefe

def farbe(h):
    h = int(round(h)); return unreal.LinearColor(h // 256 / 255, h % 256 / 255, 0, 1)
def bauen(w, ls):
    n = (ls.get_actor_location().x, ls.get_actor_location().y)
    o, e = ls.get_actor_bounds(False)
    breite, hoehe = int(round(e.x * 2 / 100)) + 1, int(round(e.y * 2 / 100)) + 1
    px = lambda x, y: unreal.Vector2D(x - n[0] / 100, y - n[1] / 100)       # Plan-Meter → Pixel (1 Pixel = 1 m)
    def tex(start):
        rt = RL.create_render_target2d(w, breite, hoehe, unreal.TextureRenderTargetFormat.RTF_RGBA8)
        RL.clear_render_target2d(w, rt, start)
        c, _, ctx = RL.begin_draw_canvas_to_render_target(w, rt)
        return rt, c, ctx
    def kreis(c, x, y, r, col): c.draw_polygon(None, px(x, y), unreal.Vector2D(r, r), 64, col)
    def vieleck(c, punkte, col):
        tris = []
        for a, b in zip(punkte[1:], punkte[2:]):
            t = unreal.CanvasUVTri()
            for k, p in zip(("v0", "v1", "v2"), (punkte[0], a, b)):
                setattr(t, f"{k}_pos", px(*p)); setattr(t, f"{k}_color", col)
            tris.append(t)
        c.draw_triangles(None, tris)
    def rechteck(c, f, col, rand=0):
        d = math.radians(f.get("dreh", 0)); b, h = f["b"] / 2 + rand, f["h"] / 2 + rand
        vieleck(c, [(f["x"] + sx * b * math.cos(d) - sy * h * math.sin(d), f["y"] + sx * b * math.sin(d) + sy * h * math.cos(d))
                    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], col)
    def flaeche(c, f, col, rand=0):
        if f["form"] == "kreis": kreis(c, f["x"], f["y"], f["r"] + rand, col)
        elif f["form"] == "poly": vieleck(c, [tuple(p) for p in f["punkte"]], col)
        else: rechteck(c, f, col, rand)
    def gassen(c, col, art=("erde", "pflaster")):
        for t in G.get("strassen", []):
            if t["art"] in art: rechteck(c, dict(t, dreh=0), col)
    teich = R["wasser"]; tx, ty = teich["x"], teich["y"]

    # 1) Höhe: flach, Teich als Mulde aus Ringen von außen nach innen
    rt, c, ctx = tex(farbe(FLACH))
    schritte = 48
    for k in range(schritte + 1):
        r = TEICH_R - (TEICH_R - TEICH_INNEN) * k / schritte
        t = k / schritte; tiefe = (1 - math.cos(t * math.pi)) / 2      # weich auslaufendes Ufer
        kreis(c, tx, ty, r, farbe(FLACH - (FLACH - TIEF) * tiefe))
    RL.end_draw_canvas_to_render_target(w, ctx)
    ok_h = ls.landscape_import_heightmap_from_render_target(rt, True)

    # 2) Schichten, in dieser Reihenfolge (spätere drängen frühere zurück)
    weiss, schwarz = unreal.LinearColor(1, 1, 1, 1), unreal.LinearColor(0, 0, 0, 1)
    def schicht(name, zeichnen, start=schwarz):
        rt, c, ctx = tex(start); zeichnen(c); RL.end_draw_canvas_to_render_target(w, ctx)
        return name, ls.landscape_import_weightmap_from_render_target(rt, name)
    bei = {b["info"]: b for b in G["beiwerk"]}
    ergebnis = [
        schicht("Grass", lambda c: None, weiss),
        schicht("Desert", lambda c: (flaeche(c, R["kampf"], weiss), flaeche(c, bei["Schießbahn 30 m"], weiss))),
        schicht("Forest", lambda c: flaeche(c, R["rohstoffe"], weiss)),
        schicht("Mud", lambda c: (gassen(c, weiss), flaeche(c, R["essen"], weiss), kreis(c, tx, ty, TEICH_R + 2, weiss),
                                  c.draw_line(px(-60, -132), px(80, -132), 6, weiss))),
        schicht("RemoveProcedural", lambda c: ([flaeche(c, h, weiss, 1) for h in G.get("haeuser", [])], gassen(c, weiss, ("pflaster",)),
                                               flaeche(c, R["mitte"], weiss, 1), flaeche(c, bei["Schmiede"], weiss, 1),
                                               flaeche(c, bei["Angelsteg"], weiss, 1), kreis(c, tx, ty, TEICH_R, weiss))),
    ]
    # 3) ESRPG baut nur auf Landschaft mit Tag IsLandscape und Überlappungen
    ls.tags = [unreal.Name("IsLandscape")]
    for comp in ls.get_components_by_class(unreal.PrimitiveComponent): comp.set_editor_property("generate_overlap_events", True)
    return ok_h, ergebnis

w = ues.get_editor_world()
if ues.get_game_world() or not w or w.get_name() != "L_AshTests_V2": log("FAILED Play läuft oder V2 nicht offen")
else:
    ls = next((a for a in eas.get_all_level_actors() if isinstance(a, unreal.Landscape)), None)
    if not ls: log("FAILED keine Landschaft in V2")
    else:
        ok_h, schichten = bauen(w, ls)
        weg = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("V2_Teich_Rampe_", "AshWater_Test_Rampe"))]
        for a in weg: eas.destroy_actor(a)
        aus = []
        for a in eas.get_all_level_actors():   # alte Vorlagen-Böden liegen genau auf Höhe 0 und würden flackern
            if a.get_actor_label().startswith(("Kampfecke_Weg", "Wolfsfeld_Weg", "Wolfsfeld_Boden", "Uebungsplatz_Boden", "Kampfecke_Plattform", "Wolfsrevier_Feld")):
                c = a.get_component_by_class(unreal.StaticMeshComponent)
                if c: c.set_visibility(False); aus.append(a.get_actor_label())
        ok = les.save_current_level()
        log(f"{'PASSED' if ok_h and all(s[1] for s in schichten) and ok else 'FAILED'} Höhe={ok_h} Schichten={schichten} "
            f"{len(weg)} Rampen entfernt, ausgeblendet={aus}, gespeichert={ok}")
