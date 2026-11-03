# Testkarte V2 (S7even 01.11., „Map Upgrade, mehr Rohstoffe“): Rohstoffe auf dem freien Land außerhalb der Höfe, nach Gegend:
#  Stein und Erz am Hangfuß und auf den Feldern, Holzreste, Pilze, Moos und Beeren im Waldrand, Kräuter, Faserpflanzen und Büsche auf den
#  Wiesen, Lehm und Schilf am Fluss. Dazu im Rohstoffhof eine Musterreihe mit Schildern für alles, was dort noch fehlte.
# Fester Zufallswert (gleiches Ergebnis bei jedem Lauf). Höfe, Straßen, Kampfstrecke, Wolfsfeld und alle stehenden Objekte bleiben frei.
# Ersetzt beim erneuten Lauf nur seine eigenen Teile (Ordner V2/Neu/Rohstoffe). Bricht ab bei Play oder wenn nicht V2 offen ist.
# ponytail: Sammelpflanzen als einzelne Blueprints statt Foliage, reicht für rund 1000 Stück; im neuen Tal (größere Mengen) Foliage nehmen.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/rohstoffe_streuen.py   → Log ASH-NEU
import unreal, math, random
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
lsrc = open("G:/Game/Tools/testkarte_v2/landschaft.py", encoding="utf-8").read()
exec(lsrc[lsrc.index("FLACH, TIEF"):lsrc.index("def farbe(h):")])
ORDNER = "Rohstoffe"
MENGE = 2.5                                                # Faktor auf die Gruppenzahl der Tabelle
B = "/Game/Ash/Items/Resources/BP_Ash"
SPERRE = [(-48, -8, -221, -150), (-65, 85, -149, -115), (108, 151, -32, 32)]    # Wolfsfeld, Kampfstrecke, Zucht-Gehege (x0, x1, y0, y1 in m)
for f in R.values():
    r = f.get("r"); hb, hh = (r, r) if r else (f["b"] / 2, f["h"] / 2)
    SPERRE.append((f["x"] - hb - 2, f["x"] + hb + 2, f["y"] - hh - 2, f["y"] + hh + 2))
for f in u["grundriss"]["strassen"]:
    SPERRE.append((f["x"] - f["b"] / 2 - 2, f["x"] + f["b"] / 2 + 2, f["y"] - f["h"] / 2 - 2, f["y"] + f["h"] / 2 + 2))

zufall = random.Random(111)
wahl = lambda *rechtecke: (lambda r: (zufall.uniform(r[0], r[1]), zufall.uniform(r[2], r[3])))(zufall.choice(rechtecke))
def wald():   return wahl((-160, -127, -270, 160), (-160, 135, -272, -234), (-240, -165, -335, 235), (-160, 135, -335, -275))   # 02.11. dazu die neuen 126 m
def hang():   return wahl((-124, -106, -200, 120), (-120, 135, -232, -212))
def feld():   return wahl((-110, 140, -212, -155), (126, 155, -105, 120), (-110, 135, 112, 124), (-120, 150, 152, 163), (-120, 135, 168, 240))
def ufer(a, b):
    x = zufall.uniform(-155, 150)
    return x, fluss_y(x) + zufall.choice((-1, 1)) * zufall.uniform(a, b)

# (Blueprints, Gruppen, Stück je Gruppe, Gegend, Mindestabstand m, Skalierung, Absenken cm)
TABELLE = [
    (["Mine_Stone_01", "Mine_Stone_02"], 12, (2, 3), hang, 5, (.7, 1.1), 25),
    (["Mine_Stone_01", "Mine_Stone_02"], 12, (1, 1), feld, 6, (.7, 1.1), 25),
    (["Mine_Copper"], 8, (1, 1), hang, 8, (1, 1.4), 25),
    (["Mine_Iron"], 6, (1, 1), hang, 8, (1, 1.4), 25),
    (["Collectable_Clay"], 7, (2, 2), lambda: ufer(11, 14), 3, (1, 1), 5),
    ([f"Collectable_Reed_{k}" for k in "ABCDE"], 12, (3, 5), lambda: ufer(8.5, 11), 1, (.9, 1.15), 5),
    ([f"Collectable_Grass_{k}" for k in "ABC"], 12, (3, 4), feld, 1, (.9, 1.15), 5),
    ([f"Collectable_Bush_{k}" for k in "SML"], 12, (1, 2), feld, 2.5, (.9, 1.15), 5),
    (["Collectable_Bush_Dead"], 6, (1, 1), hang, 3, (.9, 1.15), 5),
    ([f"Collectable_Herb_{k}" for k in ("Yarrow", "Yarrow_B")], 6, (3, 4), feld, 1, (.9, 1.15), 5),
    ([f"Collectable_Herb_{k}" for k in ("Nettle", "Nettle_B")], 5, (3, 4), feld, 1, (.9, 1.15), 5),
    ([f"Collectable_Flax_{k}" for k in "AB"], 4, (3, 4), feld, 1, (.9, 1.15), 5),
    ([f"Collectable_Hemp_{k}" for k in ("A", "B", "C", "Starter")], 4, (3, 4), feld, 1, (.9, 1.15), 5),
    ([f"Collectable_Branch_{k}" for k in "ABC"], 15, (2, 3), wald, 1, (1, 1), 5),
    ([f"Deadwood_{k}" for k in ("FallenFir", "FallenPine", "CherryTrunk01", "CherryTrunk02")], 8, (1, 1), wald, 3, (1, 1), 5),
    ([f"Collectable_Herb_{k}" for k in ("Moss", "Moss_B")], 8, (3, 4), wald, 1, (.9, 1.15), 5),
    ([f"Collectable_Herb_{k}" for k in ("Aconite", "Aconite_B")], 3, (3, 3), wald, 1, (.9, 1.15), 5),
    (["Collectable_Mushroom_Porcini", "Collectable_Mushroom_Honey", "Collectable_Mushroom_FlyAgaric"], 6, (3, 4), wald, 1, (1, 1), 2),
    (["Collectable_Berry", "Collectable_Berry_Blueberry", "Collectable_Berry_Raspberry"], 11, (3, 4), wald, 1.5, (.9, 1.15), 5),
]
# Was im Rohstoffhof noch fehlte: (Blueprint, Schild)
MUSTER = [("Mine_Stone_01", "Stein 1"), ("Mine_Stone_02", "Stein 2"), ("Mine_Iron", "Eisen"), ("Collectable_Clay", "Lehm"),
          ("Collectable_Grass_A", "Gras A"), ("Collectable_Grass_B", "Gras B"), ("Collectable_Reed_A", "Schilf A"), ("Collectable_Reed_B", "Schilf B"),
          ("Collectable_Reed_C", "Schilf C"), ("Collectable_Bush_S", "Busch klein"), ("Collectable_Bush_M", "Busch mittel"), ("Collectable_Bush_L", "Busch groß")]

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}" or str(a.get_folder_path()).startswith(f"V2/Neu/{ORDNER}/")]   # nicht Rohstoffe_Wald
    for a in alt: eas.destroy_actor(a)
    belegt = []                                     # (x, y, Halbbreite x, Halbbreite y) in m
    for a in eas.get_all_level_actors():
        if isinstance(a, (unreal.Landscape, unreal.InstancedFoliageActor)): continue
        if "AshTree" in a.get_class().get_name():   # Baumkrone darf überhängen, nur der Stamm zählt
            p = a.get_actor_location(); belegt.append((p.x / 100, p.y / 100, 1.5, 1.5)); continue
        o, e = a.get_actor_bounds(True)
        if 0 < max(e.x, e.y) < 3000: belegt.append((o.x / 100, o.y / 100, e.x / 100, e.y / 100))
    def frei(x, y, abstand, gesperrt=SPERRE):
        return not any(a0 < x < a1 and b0 < y < b1 for a0, a1, b0, b1 in gesperrt) and \
               not any(abs(x - bx) < rx + abstand and abs(y - by) < ry + abstand for bx, by, rx, ry in belegt)
    def boden(x, y):
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x * 100, y * 100, 5000), unreal.Vector(x * 100, y * 100, -2000),
                                                     unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not hit: return None
        t = hit.to_tuple()
        if not isinstance(t[9], unreal.Landscape) or t[7].z < math.cos(math.radians(28)): return None
        return t[4].z
    klassen = {}
    def klasse(n): return klassen.setdefault(n, unreal.EditorAssetLibrary.load_blueprint_class(B + n))
    def setze(art, x, y, z, s, senken, ordner, n):
        a = eas.spawn_actor_from_class(klasse(art), unreal.Vector(x * 100, y * 100, z - senken), unreal.Rotator(roll=0, pitch=0, yaw=zufall.uniform(0, 360)))
        if not a: return False
        a.set_actor_scale3d(unreal.Vector(s, s, s))
        setzen(a, f"V2_Rohstoff_{n:03d}_{art}", ordner)
        belegt.append((x, y, .3, .3))
        return True
    n, zahl = 0, {}
    for arten, gruppen, stueck, gegend, abstand, skala, senken in TABELLE:
        for _ in range(round(gruppen * MENGE)):
            for versuch in range(200):
                cx, cy = gegend()
                if frei(cx, cy, abstand): break
            else: continue
            for _ in range(zufall.randint(*stueck)):
                for versuch in range(12):
                    x, y = cx + zufall.uniform(-4, 4), cy + zufall.uniform(-4, 4)
                    if not frei(x, y, abstand): continue
                    z = boden(x, y)
                    if z is None or z < -55: continue       # Wasserspiegel −0,5 m
                    art = zufall.choice(arten); n += 1
                    if setze(art, x, y, z, zufall.uniform(*skala), senken, ORDNER, n):
                        zahl[art] = zahl.get(art, 0) + 1
                    break
    # Musterreihe im Rohstoffhof: erste Zeile mit genug freien Plätzen (eigene Sperre ohne die Hoffläche)
    f = R["rohstoffe"]; reihe = None
    for ly in range(22, -15, -4):                   # von der Rückseite her, das Tor (Norden, mittig) bleibt frei
        plaetze = [lx for lx in range(-44, 45, 5) if frei(f["x"] + lx, f["y"] + ly, 2.2, [])]
        if len(plaetze) >= len(MUSTER): reihe = (ly, plaetze[:len(MUSTER)]); break
    if reihe:
        for (art, text), lx in zip(MUSTER, reihe[1]):
            p = welt("rohstoffe", lx, reihe[0]); n += 1
            z = boden(p.x / 100, p.y / 100)
            if setze(art, p.x / 100, p.y / 100, 0 if z is None else z, 1, 25 if art.startswith("Mine") else 5, f"{ORDNER}/Hof", n):
                schild("rohstoffe", lx, reihe[0] - 2.2 * (1 if vorn("rohstoffe") < 0 else -1), 90, text, f"V2_Rohstoff_Schild_{art}", f"{ORDNER}/Hof", 28)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok and reihe else 'FAILED'} Rohstoffe: {sum(zahl.values())} gestreut {zahl}; Hofreihe {reihe}; {len(alt)} alte ersetzt; gespeichert={ok}")
