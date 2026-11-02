# Testkarte V2: formt und bemalt die Brushify-Landschaft, die S7even am 28.10. von Hand angelegt hat (MI_Landscape_2041).
#  Höhe: flach auf 0, dazu der Badeteich als runde Mulde (Ufer flach auslaufend, Mitte 5,5 m tief); seit 29.10. Flussbett im
#  Südstreifen und Strand/Küste am Ostrand (Wasser-Plugins, Tools/wasser_plugins.py setzt Fluss, Meer und Schwimm-Volumen); seit 29.10.
#  nachmittags sanfte Hügel am West- und Nordrand und ein flacher Rücken südlich des Flusses (S7even „Rand und Horizont“, huegel_h),
#  Waldboden (Forest) unter dem Waldrand (Bäume: waldrand.py).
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
# 29.10. Wasser-Plugins (Chat „Wasser-Plugins“): Fluss im Südstreifen (Riverology) mündet in die Küste am Ostrand (Oceanology-Meer).
# Wasserspiegel überall −0,5 m wie der Teich. 1 m Höhe = 128 Stufen.
KUESTE_X0, KUESTE_X1, KUESTE_TIEF = 160, 200, -8.0       # Strand fällt von x 160 m bis 200 m weich auf −8 m
FLUSS_X0 = -170                                          # Fluss beginnt westlich hinter dem Landschaftsrand
def fluss_y(x): return 138 + 5 * math.sin(2 * math.pi * (x - FLUSS_X0) / 120)   # Mittellinie, leichte S-Kurve
def fluss_h(d):                                          # Höhe (m) im Abstand d (m) von der Mittellinie: Bett −3 m, Spiegel bei d 8 m, Ufer bis d 11 m
    if d <= 2: return -3.0                               # 02.11. Böschung ab d 2 statt d 5: vorher rund 52°, die Figur kam nicht an Land (check_ufer.py); jetzt rund 33°
    if d <= 8: return -3.0 + 2.5 * (1 - math.cos((d - 2) / 6 * math.pi)) / 2
    if d <= 11: return -0.5 + 0.5 * (1 - math.cos((d - 8) / 3 * math.pi)) / 2
    return 0.0
def kueste_h(x):
    t = min(max((x - KUESTE_X0) / (KUESTE_X1 - KUESTE_X0), 0.0), 1.0)
    return KUESTE_TIEF * (1 - math.cos(t * math.pi)) / 2
RAND_X0 = 144                                            # Westkante des Meeres (wasser_plugins.py); ab hier fallen Süd-/Nordrand ab
def rand_h(x, y, y_n, y_s):                              # Süd- und Nordrand im Meer: Landschaft fällt zum Kartenrand hin ab (sonst sichtbare Plattenkante)
    k = min(max((x - RAND_X0) / 16, 0.0), 1.0)
    t = max(min((y - 155) / 10, 1.0), min((y_n + 20 - y) / 20, 1.0), 0.0)
    return KUESTE_TIEF * (1 - math.cos(t * math.pi)) / 2 * (1 - math.cos(k * math.pi)) / 2
def kueste_bis(h):                                       # erstes x, an dem die Küste tiefer als h liegt (dort endet ein Fluss-Band)
    x = KUESTE_X0
    while x < KUESTE_X1 and kueste_h(x) > h: x += 0.5
    return x

# 29.10. Rand und Horizont: Hügel nur außerhalb der Schutzflächen (Dorf, Kampfstrecke, Wolfsfeld, Fluss, Küste), weich zum Rand ansteigend,
# mit langen Wellen, damit kein Wall entsteht. Absprache Chat „Wasser-Plugins“: im Norden nur westlich von x 144 m, Teich und Flussbett flach.
HUEGEL_SCHUTZ = [(-112, 112, -117, 114), (-71, 91, -155, -110), (-48, -8, -221, -150)]    # Rechtecke x0, x1, y0, y1 (m), dazu je 12 m Übergang
HUEGEL_HOCH = 7.0
def huegel_h(x, y, land):
    """Hügelhöhe (m) am Punkt; land = (x0, x1, y0, y1) der Landschaft."""
    x0, x1, y0, y1 = land
    weich = lambda t: (1 - math.cos(min(max(t, 0.0), 1.0) * math.pi)) / 2
    abstand = min(math.hypot(max(a0 - x, 0, x - a1), max(b0 - y, 0, y - b1)) for a0, a1, b0, b1 in HUEGEL_SCHUTZ)
    if abstand <= 0: return 0.0
    # Anstieg zum West-, Nord- und Südrand (Süden nur jenseits des Flusses), im Osten nichts (Küste)
    west = weich((x0 + 60 - x) / 50)
    nord = weich((y0 + 125 - y) / 90) * weich((144 - x) / 20)
    sued = weich((y - 152) / 10) * weich((140 - x) / 20) * 0.45
    welle = 0.75 + 0.25 * math.sin(x / 23.0) * math.cos(y / 31.0) + 0.12 * math.sin((x + y) / 11.0)
    fluss = weich((abs(y - fluss_y(x)) - 12) / 10)               # Flussbett mit Ufer (bis 11 m) flach, danach 10 m Übergang
    return HUEGEL_HOCH * max(west, nord, sued) * welle * weich(abstand / 12) * fluss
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
    def fluss_band(c, col_von_d, d_max, d_min=0):
        # Bänder von d_max bis d_min (m), je Band Vierecke entlang der Mittellinie (2-m-Schritte) bis zur Küste
        for d in range(d_max, d_min - 1, -1):
            x_end = kueste_bis(fluss_h(d))
            x = FLUSS_X0
            while x < x_end:
                x2 = min(x + 2, x_end)
                vieleck(c, [(x, fluss_y(x) - d - 0.5), (x2, fluss_y(x2) - d - 0.5), (x2, fluss_y(x2) + d + 0.5), (x, fluss_y(x) + d + 0.5)], col_von_d(d))
                x = x2

    # 1) Höhe: flach, Teich als Mulde aus Ringen von außen nach innen
    rt, c, ctx = tex(farbe(FLACH))
    schritte = 48
    for k in range(schritte + 1):
        r = TEICH_R - (TEICH_R - TEICH_INNEN) * k / schritte
        t = k / schritte; tiefe = (1 - math.cos(t * math.pi)) / 2      # weich auslaufendes Ufer
        kreis(c, tx, ty, r, farbe(FLACH - (FLACH - TIEF) * tiefe))
    # Küste: 1-m-Streifen quer über die ganze Karte; danach der Fluss in Bändern von außen (Ufer) nach innen (Bett), jedes
    # Band nur bis dorthin, wo die Küste schon tiefer liegt (sonst entstünde an der Mündung ein Damm)
    y_n, y_s = (o.y - e.y) / 100 - 5, (o.y + e.y) / 100 + 5
    for x in range(KUESTE_X0, int((o.x + e.x) / 100) + 3):
        rechteck(c, {"x": x + 0.5, "y": (y_n + y_s) / 2, "b": 1.2, "h": y_s - y_n}, farbe(FLACH + kueste_h(x + 0.5) * 128))
    for x in range(RAND_X0, int((o.x + e.x) / 100) + 3):          # Süd- und Nordrand im Meer, 1-m-Zellen, tiefster Wert zählt
        for y in list(range(155, int(y_s) + 1)) + list(range(int(y_n), int(y_n) + 27)):
            h = min(kueste_h(x + 0.5), rand_h(x + 0.5, y + 0.5, y_n + 5, y_s - 5))
            if h < -0.01: rechteck(c, {"x": x + 0.5, "y": y + 0.5, "b": 1.05, "h": 1.05}, farbe(FLACH + h * 128))
    fluss_band(c, lambda d: farbe(FLACH + fluss_h(d) * 128), 11)
    # Hügel: 1-m-Zellen in einem einzigen Zeichenaufruf (jede Zelle einfarbig, sonst mischt der Canvas die beiden Höhen-Bytes)
    land = ((o.x - e.x) / 100, (o.x + e.x) / 100, (o.y - e.y) / 100, (o.y + e.y) / 100)
    tris = []
    for gx in range(int(land[0]), int(land[1]) + 1):
        for gy in range(int(land[2]), int(land[3]) + 1):
            h = huegel_h(gx + 0.5, gy + 0.5, land)
            if h < 0.03: continue
            col = farbe(FLACH + h * 128)
            ecken = [px(gx, gy), px(gx + 1.02, gy), px(gx + 1.02, gy + 1.02), px(gx, gy + 1.02)]
            for a, b in ((1, 2), (2, 3)):
                t = unreal.CanvasUVTri()
                for k, pp in zip(("v0", "v1", "v2"), (ecken[0], ecken[a], ecken[b])):
                    setattr(t, f"{k}_pos", pp); setattr(t, f"{k}_color", col)
                tris.append(t)
    if tris: c.draw_triangles(None, tris)
    RL.end_draw_canvas_to_render_target(w, ctx)
    ok_h = ls.landscape_import_heightmap_from_render_target(rt, True)

    # 2) Schichten, in dieser Reihenfolge (spätere drängen frühere zurück)
    weiss, schwarz = unreal.LinearColor(1, 1, 1, 1), unreal.LinearColor(0, 0, 0, 1)
    def schicht(name, zeichnen, start=schwarz):
        rt, c, ctx = tex(start); zeichnen(c); RL.end_draw_canvas_to_render_target(w, ctx)
        return name, ls.landscape_import_weightmap_from_render_target(rt, name)
    bei = {b["info"]: b for b in G["beiwerk"]}
    ergebnis = [
        schicht("Grass", lambda c: gassen(c, schwarz, ("erde",)), weiss),    # 29.10.: kein Gras unter den Erdgassen, sonst nur halb Erde
        schicht("Desert", lambda c: (flaeche(c, R["kampf"], weiss), flaeche(c, bei["Schießbahn 30 m"], weiss),
                                     rechteck(c, {"x": (KUESTE_X0 - 6 + (o.x + e.x) / 100) / 2, "y": (o.y / 100), "b": (o.x + e.x) / 100 - KUESTE_X0 + 12, "h": e.y * 2 / 100 + 10}, weiss))),
        schicht("Forest", lambda c: (flaeche(c, R["rohstoffe"], weiss),
                                     # Waldboden unter dem Waldrand (waldrand.py): West- und Nordstreifen am Kartenrand
                                     rechteck(c, {"x": ((o.x - e.x) / 100 - 125) / 2, "y": ((o.y - e.y) / 100 + 120) / 2, "b": (o.x - e.x) / -100 - 125 + 4, "h": 120 - (o.y - e.y) / 100 + 4}, weiss),
                                     rechteck(c, {"x": ((o.x - e.x) / 100 + 135) / 2, "y": ((o.y - e.y) / 100 - 232) / 2, "b": 135 - (o.x - e.x) / 100 + 4, "h": -232 - (o.y - e.y) / 100 + 4}, weiss))),
        schicht("Mud", lambda c: (gassen(c, weiss), flaeche(c, R["essen"], weiss), kreis(c, tx, ty, TEICH_R + 2, weiss),
                                  c.draw_line(px(-60, -132), px(80, -132), 6, weiss), fluss_band(c, lambda d: weiss, 9))),
        schicht("RemoveProcedural", lambda c: ([flaeche(c, h, weiss, 1) for h in G.get("haeuser", [])], gassen(c, weiss),
                                               flaeche(c, R["mitte"], weiss, 1), flaeche(c, bei["Schmiede"], weiss, 1),
                                               flaeche(c, bei["Angelsteg"], weiss, 1), kreis(c, tx, ty, TEICH_R, weiss),
                                               fluss_band(c, lambda d: weiss, 8),     # kein Gras im Fluss und am Strand unter Wasser
                                               rechteck(c, {"x": (KUESTE_X0 + 6 + (o.x + e.x) / 100) / 2, "y": (o.y / 100), "b": (o.x + e.x) / 100 - KUESTE_X0, "h": e.y * 2 / 100 + 10}, weiss))),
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
