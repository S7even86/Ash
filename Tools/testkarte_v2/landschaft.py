# Testkarte V2: formt und bemalt die Brushify-Landschaft, die S7even am 28.10. von Hand angelegt hat (MI_Landscape_2041).
#  Höhe: flach auf 0, dazu der Badeteich als runde Mulde (Ufer flach auslaufend, Mitte 5,5 m tief); seit 29.10. Flussbett im
#  Südstreifen und Strand/Küste am Ostrand (Wasser-Plugins, Tools/archiv-altes-ash/wasser_plugins.py setzt Fluss, Meer und Schwimm-Volumen); seit 29.10.
#  nachmittags sanfte Hügel am West- und Nordrand und ein flacher Rücken südlich des Flusses (S7even „Rand und Horizont“, huegel_h),
#  Waldboden (Forest) unter dem Waldrand (Bäume: waldrand.py).
#  Schichten: Grass überall, Desert für Arena und Schießbahn, Forest fürs Waldstück, Mud für Straßen und Gassen, Bauernhof,
#  Kampfstrecke und Teichufer, RemoveProcedural (kein Gras) unter Häusern, Pflaster, Marktplatz, Steg und im Teich.
# Weg: Masken werden in 8-Bit-Texturen gezeichnet und importiert (Höhe als Rot = oberes Byte, Grün = unteres Byte;
# flach = 128/0, am 28.10. per Export geprüft). Danach Tag IsLandscape und Überlappungen für ESRPG-Bauen.
# Räumt das 40-m-Becken (Wände, Grund, Rampen) ab und blendet alte Vorlagen-Böden aus, die sonst mit dem Boden flackern.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/landschaft.py   → Log ASH-LAND; speichert nicht, danach check_landschaft.py
import unreal, json, math, pathlib, struct, zlib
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
FLUSS_X0 = -170                                          # Bezugspunkt der S-Kurve
FLUSS_ANFANG = -262                                      # 02.11. Flussbett beginnt im Abfall des Westrands, Mündung ins Westmeer (wasser_plugins.py)
def fluss_y(x): return 138 + 5 * math.sin(2 * math.pi * (x - FLUSS_X0) / 120)   # Mittellinie, leichte S-Kurve
def fluss_h(d):                                          # Höhe (m) im Abstand d (m) von der Mittellinie: Bett −3 m, Spiegel bei d 8 m, Ufer bis d 11 m
    if d <= 2: return -3.0                               # 02.11. Böschung ab d 2 statt d 5: vorher rund 52°, die Figur kam nicht an Land (check_ufer.py); jetzt rund 33°
    if d <= 8: return -3.0 + 2.5 * (1 - math.cos((d - 2) / 6 * math.pi)) / 2
    if d <= 11: return -0.5 + 0.5 * (1 - math.cos((d - 8) / 3 * math.pi)) / 2
    return 0.0
def kueste_h(x):
    t = min(max((x - KUESTE_X0) / (KUESTE_X1 - KUESTE_X0), 0.0), 1.0)
    return KUESTE_TIEF * (1 - math.cos(t * math.pi)) / 2
# 02.11. Landschaft von S7even um 126 m je Seite vergrößert: West-, Nord- und Südrand fallen wie die Küste auf −8 m ab, davor ringsum Meer (wasser_plugins.py)
RAND_BREITE = 40
def rand_h(x, y, land):
    d = min(x - land[0], y - land[2], land[3] - y)
    t = min(max((RAND_BREITE - d) / RAND_BREITE, 0.0), 1.0)
    return KUESTE_TIEF * (1 - math.cos(t * math.pi)) / 2
def kueste_bis(h):                                       # erstes x, an dem die Küste tiefer als h liegt (dort endet ein Fluss-Band)
    x = KUESTE_X0
    while x < KUESTE_X1 and kueste_h(x) > h: x += 0.5
    return x

# 29.10. Rand und Horizont: Hügel nur außerhalb der Schutzflächen (Dorf, Kampfstrecke, Wolfsfeld, Fluss, Küste), weich zum Rand ansteigend,
# mit langen Wellen, damit kein Wall entsteht. Absprache Chat „Wasser-Plugins“: im Norden nur westlich von x 144 m, Teich und Flussbett flach.
HUEGEL_SCHUTZ = [(-112, 112, -117, 114), (-71, 91, -155, -110), (-48, -8, -221, -150)]    # Rechtecke x0, x1, y0, y1 (m), dazu je 12 m Übergang
STALL_BODEN = {"x": 129.5, "y": -0.8, "b": 10.6, "h": 16.2}    # Holzstall V2_Zucht innen (Wände per Strahl gemessen, zucht.py)
HUEGEL_HOCH = 7.0
HUEGEL_LAND = (-162.5, 215.5, -275.9, 165.1)              # Bezugsrechteck der Hügel: die Landschaft vor der Vergrößerung, damit die Hügel am alten Ort bleiben
def huegel_h(x, y):
    """Hügelhöhe (m) am Punkt; außerhalb des Bezugsrechtecks bleibt sie oben."""
    x0, x1, y0, y1 = HUEGEL_LAND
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
def land_h(x, y, land):
    """Höhe (m) außerhalb von Teich und Küstenmitte: Hügel, zum Rand hin abfallend; an der Westmündung liegt der Fluss darin."""
    r, h = rand_h(x, y, land), huegel_h(x, y)
    h = h * (1 - r / KUESTE_TIEF) + r
    d = abs(y - fluss_y(x))
    return min(h, fluss_h(d)) if d <= 11 and x < -200 else h
def land_von(ls):
    """(x0, x1, y0, y1) in m aus Actor-Ort und Bauteil-Raster; 1 m je Eckpunkt. Die Bounds taugen nicht, sie weichen um 20 cm ab (02.11. gemessen)."""
    p, k = ls.get_actor_location(), ls.get_components_by_class(unreal.LandscapeComponent)
    return (p.x / 100, p.x / 100 + max(c.get_editor_property("section_base_x") for c in k) + 63, p.y / 100, p.y / 100 + max(c.get_editor_property("section_base_y") for c in k) + 63)
def hoehe_soll(x, y, land):
    """Höhe (m) an jedem Punkt der Karte; prüft auch check_landschaft.py."""
    h = land_h(x, y, land)
    if x >= KUESTE_X0: h = min(h, kueste_h(x))
    d = abs(y - fluss_y(x))
    if d <= 11 and x >= FLUSS_ANFANG: h = min(h, fluss_h(d))
    r = math.hypot(x - R["wasser"]["x"], y - R["wasser"]["y"])
    if r < TEICH_R:
        t = min((TEICH_R - r) / (TEICH_R - TEICH_INNEN), 1.0)
        h = min(h, (TIEF - FLACH) / 128 * (1 - math.cos(t * math.pi)) / 2)
    return h
def farbe(h):
    h = int(round(h)); return unreal.LinearColor(h // 256 / 255, h % 256 / 255, 0, 1)
def bauen(w, ls):
    land = land_von(ls)
    o = unreal.Vector((land[0] + land[1]) * 50, (land[2] + land[3]) * 50, 0)
    e = unreal.Vector((land[1] - land[0]) * 50, (land[3] - land[2]) * 50, 0)
    n = (land[0] * 100, land[2] * 100)
    breite, hoehe_px = int(round(e.x * 2 / 100)) + 1, int(round(e.y * 2 / 100)) + 1
    px = lambda x, y: unreal.Vector2D(x - n[0] / 100, y - n[1] / 100)       # Plan-Meter → Pixel (1 Pixel = 1 m)
    def tex(start):
        rt = RL.create_render_target2d(w, breite, hoehe_px, unreal.TextureRenderTargetFormat.RTF_RGBA8)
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
            x = FLUSS_ANFANG
            while x < x_end:
                x2 = min(x + 2, x_end)
                vieleck(c, [(x, fluss_y(x) - d - 0.5), (x2, fluss_y(x2) - d - 0.5), (x2, fluss_y(x2) + d + 0.5), (x, fluss_y(x) + d + 0.5)], col_von_d(d))
                x = x2

    def rand_streifen(c, tief):                                             # Streifen am West-, Nord- und Südrand, `tief` m breit
        x0, x1, y0, y1 = (o.x - e.x) / 100, (o.x + e.x) / 100, (o.y - e.y) / 100, (o.y + e.y) / 100
        rechteck(c, {"x": x0 + tief / 2, "y": (y0 + y1) / 2, "b": tief, "h": y1 - y0}, weiss)
        for y in (y0 + tief / 2, y1 - tief / 2): rechteck(c, {"x": (x0 + x1) / 2, "y": y, "b": x1 - x0, "h": tief}, weiss)

    # 1) Höhe: 02.11. je Eckpunkt gerechnet und als Bild eingespielt.
    # Engine-Fehler: LandscapeImportHeightmapFromRenderTarget übergibt Width−1 statt MaxX, richtig nur bei Bauteilen ab Index 0 (Abbruch unten sonst). Der Lauf am 02.11. mit Index −126 zerstörte die Höhen.
    zeilen = []
    for j in range(hoehe_px):
        z = bytearray([0])
        for i in range(breite):
            v = int(round(FLACH + hoehe_soll(land[0] + i, land[2] + j, land) * 128))
            z += bytes((v // 256, v % 256, 0, 255))
        zeilen.append(bytes(z))
    pfad = "G:/Game/Ash/Saved/ash_v2_hoehe.png"
    def block(art, daten): return struct.pack(">I", len(daten)) + art + daten + struct.pack(">I", zlib.crc32(art + daten))
    with open(pfad, "wb") as f:
        f.write(bytes.fromhex("89504e470d0a1a0a") + block(b"IHDR", struct.pack(">IIBBBBB", breite, hoehe_px, 8, 6, 0, 0, 0)) + block(b"IDAT", zlib.compress(b"".join(zeilen), 1)) + block(b"IEND", b""))
    bild = RL.import_file_as_texture2d(w, pfad)
    bild.set_editor_property("srgb", False); bild.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
    rt = RL.create_render_target2d(w, breite, hoehe_px, unreal.TextureRenderTargetFormat.RTF_RGBA16F)
    c, _, ctx = RL.begin_draw_canvas_to_render_target(w, rt)
    c.draw_texture(bild, unreal.Vector2D(0, 0), unreal.Vector2D(breite, hoehe_px), unreal.Vector2D(0, 0), unreal.Vector2D(1, 1), unreal.LinearColor(1, 1, 1, 1), unreal.BlendMode.BLEND_OPAQUE)
    RL.end_draw_canvas_to_render_target(w, ctx)
    for i, j in ((5, 5), (breite // 2, hoehe_px // 2), (100, 300), (500, 100)):
        p = RL.read_render_target_raw_pixel(w, rt, i, j)
        v = int.from_bytes(zeilen[j][1 + i * 4:3 + i * 4], "big")
        ist = round(p.r * 255) * 256 + round(p.g * 255)
        log(f"Probe {i},{j}: soll {v}, Bild {ist}")
        if ist != v: raise RuntimeError(f"ASH-LAND Bild weicht ab bei {i},{j}, nichts eingespielt")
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
                                     rechteck(c, {"x": (KUESTE_X0 - 6 + (o.x + e.x) / 100) / 2, "y": (o.y / 100), "b": (o.x + e.x) / 100 - KUESTE_X0 + 12, "h": e.y * 2 / 100 + 10}, weiss), rand_streifen(c, RAND_BREITE - 4))),
        schicht("Forest", lambda c: (flaeche(c, R["rohstoffe"], weiss),
                                     # Waldboden unter dem Waldrand (waldrand.py): West- und Nordstreifen am Kartenrand
                                     rechteck(c, {"x": ((o.x - e.x) / 100 - 125) / 2, "y": ((o.y - e.y) / 100 + 120) / 2, "b": (o.x - e.x) / -100 - 125 + 4, "h": 120 - (o.y - e.y) / 100 + 4}, weiss),
                                     rechteck(c, {"x": ((o.x - e.x) / 100 + 135) / 2, "y": ((o.y - e.y) / 100 - 232) / 2, "b": 135 - (o.x - e.x) / 100 + 4, "h": -232 - (o.y - e.y) / 100 + 4}, weiss))),
        schicht("Mud", lambda c: (gassen(c, weiss), flaeche(c, R["essen"], weiss), rechteck(c, STALL_BODEN, weiss), kreis(c, tx, ty, TEICH_R + 2, weiss),
                                  c.draw_line(px(-60, -132), px(80, -132), 6, weiss), fluss_band(c, lambda d: weiss, 9))),
        schicht("RemoveProcedural", lambda c: ([flaeche(c, h, weiss, 1) for h in G.get("haeuser", [])], gassen(c, weiss),
                                               flaeche(c, R["mitte"], weiss, 1), flaeche(c, bei["Schmiede"], weiss, 1),
                                               flaeche(c, bei["Angelsteg"], weiss, 1), kreis(c, tx, ty, TEICH_R, weiss),
                                               rechteck(c, STALL_BODEN, weiss),    # 02.11. kein Gras im Holzstall
                                               fluss_band(c, lambda d: weiss, 8),     # kein Gras im Fluss und am Strand unter Wasser
                                               rechteck(c, {"x": (KUESTE_X0 + 6 + (o.x + e.x) / 100) / 2, "y": (o.y / 100), "b": (o.x + e.x) / 100 - KUESTE_X0, "h": e.y * 2 / 100 + 10}, weiss), rand_streifen(c, RAND_BREITE - 12))),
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
        k = ls.get_components_by_class(unreal.LandscapeComponent)
        xs, ys = [c.get_editor_property("section_base_x") for c in k], [c.get_editor_property("section_base_y") for c in k]
        if min(xs) != 0 or min(ys) != 0 or len(k) != len(set(xs)) * len(set(ys)):
            raise RuntimeError(f"ASH-LAND Abbruch, nichts geschrieben: Bauteile ab {min(xs)}, {min(ys)}, Anzahl {len(k)}. Der Höhen-Import der Engine braucht Index 0 und ein volles Rechteck")
        ok_h, schichten = bauen(w, ls)
        weg = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(("V2_Teich_Rampe_", "AshWater_Test_Rampe"))]
        for a in weg: eas.destroy_actor(a)
        aus = []
        for a in eas.get_all_level_actors():   # alte Vorlagen-Böden liegen genau auf Höhe 0 und würden flackern
            if a.get_actor_label().startswith(("Kampfecke_Weg", "Wolfsfeld_Weg", "Wolfsfeld_Boden", "Uebungsplatz_Boden", "Kampfecke_Plattform", "Wolfsrevier_Feld")):
                c = a.get_component_by_class(unreal.StaticMeshComponent)
                if c: c.set_visibility(False); aus.append(a.get_actor_label())
        # 02.11. speichert nicht mehr selbst: erst check_landschaft.py gegen Soll, dann speichern
        log(f"{'PASSED' if ok_h and all(s[1] for s in schichten) else 'FAILED'} Höhe={ok_h} Schichten={schichten} "
            f"{len(weg)} Rampen entfernt, ausgeblendet={aus}, NICHT gespeichert")
