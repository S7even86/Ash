# Testkarte V2: Häuser aus den House-Forge-Fertighäusern (S7even 29.10.: „das Dorf aus dem House-Forge-Pack bauen, aber ohne Metall“).
# Liest die vermessenen Fertighäuser (Lager, Tools/archiv-altes-ash/lager_bauteile_masse.py → AshLager/Saved/bauteile_masse.json), ersetzt
# Metall-Beschläge (Reinforced) durch Holz, dreht jedes Haus so, dass die Tür zum Hoftor zeigt, setzt es mit der Rückseite an den
# Hofrand und schreibt die fertigen Weltlagen nach houseforge_haeuser.json (liest rohbau.py). Trägt die neuen Umrisse
# (x, y, b, h) in umzug.json › grundriss ein, damit landschaft.py dort das Gras wegnimmt.
# Aufruf: python Tools/testkarte_v2/houseforge_haeuser.py
import json, math, pathlib
HIER = pathlib.Path(__file__).parent
MASSE = json.loads(pathlib.Path("J:/Lager/AshLager_Environment/Saved/bauteile_masse.json").read_text(encoding="utf-8"))
UMZUG = HIER / "umzug.json"
gr = json.loads(UMZUG.read_text(encoding="utf-8")); G = gr["grundriss"]
# Haus → Fertighaus (Metall-Häuser nicht)
VORLAGE = {"Waffenkammer": "P_StoneHouse_02", "Werkstatt": "P_StoneHouse_01", "Schneiderhaus": "P_WoodHouse_03",
           "Bauernhaus": "P_WoodHouse_01", "Hütte": "P_PrimitiveHouse_01", "Schmiede": "P_PrimitiveHouse_02"}
# Haus an die West-Ecke des Hofs rücken, damit Schwerter-Tisch und Werkbank davor frei bleiben (rohbau.py pruefen)
WESTECKE = {"Waffenkammer", "Werkstatt"}
# Zusatzdrehung, wo der Haupteingang (Tür mit Außentreppe) nicht der äußerste Türrahmen ist (Kontrollbild 29.10.)
EXTRA = {"Bauernhaus": 180}
# Metall-Beschläge → Holz (gleiche Maße); None = weglassen (Bogenfenster ohne Holz-Gegenstück, die Öffnung bleibt frei)
OHNE_METALL = {"SM_Reinforced_Door": "SM_Wood_Door", "SM_Reinforced_Door_Arc": "SM_Wood_Door_Arc", "SM_Reinforced_Window": "SM_Wood_Window_L",
               "SM_Reinforced_Window_L_Arc": None, "SM_Reinforced_Window_R_Arc": None}
ORDNER = {"Primitive": "Primitive", "Wood": "Wood", "Stone": "Stone"}

def achsen(roll, pitch, yaw):
    """Achsen der Unreal-Drehung (FRotationMatrix)."""
    sr, cr, sp, cp, sy, cy = (f(math.radians(w)) for w in (roll, pitch, yaw) for f in (math.sin, math.cos))
    return ((cp * cy, cp * sy, sp), (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp), (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp))
def ecken(teil):
    name, loc, rot, sk = teil; b = MASSE["meshes"][name]; X, Y, Z = achsen(*rot)
    for px in (b["min"][0], b["max"][0]):
        for py in (b["min"][1], b["max"][1]):
            for pz in (b["min"][2], b["max"][2]):
                v = (px * sk[0], py * sk[1], pz * sk[2])
                yield tuple(loc[i] + X[i] * v[0] + Y[i] * v[1] + Z[i] * v[2] for i in range(3))
def hof(x, y):
    for f in G["raeume"].values():
        if f["form"] == "rect" and abs(x - f["x"]) <= f["b"] / 2 and abs(y - f["y"]) <= f["h"] / 2: return f

aus, meldung = {}, []
for f in G["haeuser"] + [b for b in G["beiwerk"] if b["info"] == "Schmiede"]:
    teile = []
    for t in MASSE["haeuser"][VORLAGE[f["info"]]]:
        n = OHNE_METALL.get(t[0], t[0]) if t[0].startswith("SM_Reinforced") else t[0]
        if n: teile.append([n] + t[1:])
    pk = [p for t in teile for p in ecken(t)]
    mx, my = (min(p[0] for p in pk) + max(p[0] for p in pk)) / 2, (min(p[1] for p in pk) + max(p[1] for p in pk)) / 2
    tuer = [t for t in teile if "Doorway" in t[0]]
    # Tür-Seite: der Türrahmen, der am weitesten von der Mitte liegt (Haupteingang), seine Hauptachse
    t = max(tuer, key=lambda t: math.hypot(t[1][0] - mx, t[1][1] - my)); dx, dy = t[1][0] - mx, t[1][1] - my
    w_tuer = 0 if abs(dx) > abs(dy) and dx > 0 else 180 if abs(dx) > abs(dy) else 90 if dy > 0 else -90
    h = hof(f["x"], f["y"]); w_ziel = 90 if h["tor"] == "s" else -90                  # Tür zum Hoftor
    gier = w_ziel - w_tuer + EXTRA.get(f["info"], 0); c, s = math.cos(math.radians(gier)), math.sin(math.radians(gier))
    rel = [((p[0] - mx) * c - (p[1] - my) * s, (p[0] - mx) * s + (p[1] - my) * c) for p in pk]
    b = (max(p[0] for p in rel) - min(p[0] for p in rel)) / 100; tief = (max(p[1] for p in rel) - min(p[1] for p in rel)) / 100
    x, y = f["x"], f["y"]
    if f in G["haeuser"]:                                                            # Rückseite 0,5 m vor dem Hofzaun
        rand = h["y"] + (h["h"] / 2 if w_ziel < 0 else -h["h"] / 2); y = rand + (-1 if w_ziel < 0 else 1) * (tief / 2 + .5)
        if f["info"] in WESTECKE: x = h["x"] - h["b"] / 2 + b / 2 + .5
    welt = []
    for n, loc, rot, sk in teile:
        lx, ly = loc[0] - mx, loc[1] - my
        welt.append([f"/Game/Vendor/HouseForge_01/Meshes/{ORDNER[MASSE['meshes'][n]['ordner']]}/{n}",
                     [round(x * 100 + lx * c - ly * s, 1), round(y * 100 + lx * s + ly * c, 1), loc[2]], [rot[0], rot[1], round(rot[2] + gier, 1)], sk])
    aus[f["info"]] = {"vorlage": VORLAGE[f["info"]], "teile": welt}
    f.update(x=round(x, 2), y=round(y, 2), b=round(b, 1), h=round(tief, 1), dreh=0, vorlage=VORLAGE[f["info"]])
    meldung.append(f"{f['info']}: {VORLAGE[f['info']]}, {len(welt)} Teile, {b:.1f} × {tief:.1f} m, Mitte ({x:.1f}, {y:.1f}), gedreht {gier}°")
(HIER / "houseforge_haeuser.json").write_text(json.dumps(aus, ensure_ascii=False, indent=1), encoding="utf-8")
UMZUG.write_text(json.dumps(gr, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("\n".join(meldung))
# Selbstprüfung: kein Metall, keine Überschneidung zweier Häuser
assert not any("Reinforced" in t[0] or "/Metal/" in t[0] for v in aus.values() for t in v["teile"])
hs = G["haeuser"] + [b for b in G["beiwerk"] if b["info"] == "Schmiede"]
for i, a in enumerate(hs):
    for o in hs[i + 1:]:
        assert abs(a["x"] - o["x"]) * 2 >= a["b"] + o["b"] or abs(a["y"] - o["y"]) * 2 >= a["h"] + o["h"], (a["info"], o["info"])
