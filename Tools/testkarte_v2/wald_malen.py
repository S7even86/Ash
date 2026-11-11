# Testkarte V2 (S7even 01.11., „Wald malen“; Handtest Bäume fällen 6.1 und 6.6): kleiner Mischwald als fällbare Foliage im Hof „rohstoffe“,
# auf der freien L-Fläche westlich der Baumreihe. Eiche und Buche im 10-m-Raster, Fichten im 5-m-Raster dazwischen, dazu Äste und Totholz
# als Foliage (Muster: teil_wald in Tools/archiv-altes-ash/holzteile_setup.py). Schild und Prüfpunkt am Nordrand. Fester Zufallswert.
# Schild und Punkt ersetzt ein neuer Lauf (Ordner V2/Neu/Rohstoffe_Wald); bei der Foliage füllt er nur Lücken (Äste und Totholz nur beim ersten Mal).
# ponytail: Instanzen werden nicht per Skript entfernt (Foliage-Verwaltung bliebe sonst ungleich); ändern von Hand im Foliage-Modus.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/wald_malen.py   → Log ASH-NEU
import unreal, random
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ORDNER = "Rohstoffe_Wald"
RES = "/Game/Ash/Items/Resources"
FLAECHE = [(1200, 5700, 7300, 8100), (3700, 5700, 8100, 9150)]     # L-Form (x0, x1, y0, y1 in cm), Belegung am 01.11. gemessen

def innen(x, y): return any(a <= x <= b and c <= y <= d for a, b, c, d in FLAECHE)

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()).startswith(f"V2/Neu/{ORDNER}")]
    for a in alt: eas.destroy_actor(a)
    fts = sorted(a.split(".")[0] for a in unreal.EditorAssetLibrary.list_assets(RES, recursive=False)
                 if a.split("/")[-1].split(".")[0].startswith(("FT_AshTree_Spruce", "FT_AshTree_Oak", "FT_AshTree_Beech", "FT_AshCollectable_Branch_", "FT_AshDeadwood_"))
                 and "SpruceValley" not in a)
    klassen = [unreal.load_asset(p).get_editor_property("component_class") for p in fts]
    def instanzen():
        o = []
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
            for k in set(klassen):
                for c in a.get_components_by_class(k):
                    for i in range(c.get_instance_count()):
                        l = c.get_instance_transform(i, True).translation
                        if innen(l.x, l.y): o.append((l.x, l.y))
        return o
    def boden(x, y):                                           # Kronen fangen den Strahl ab, darum Foliage und Bäume übergehen
        weg = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.InstancedFoliageActor) or "AshTree" in a.get_class().get_name()]
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 5000), unreal.Vector(x, y, -2000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, weg, unreal.DrawDebugTrace.NONE, True)
        if not hit: return None
        t = hit.to_tuple()
        return t[4].z if isinstance(t[9], unreal.Landscape) else None
    staemme, zahl = instanzen(), {}
    schon = len(staemme)
    art = lambda pre: [p for p in fts if p.split("/")[-1].startswith(pre)]
    def frei(x, y, abstand): return innen(x, y) and all((x - a) ** 2 + (y - b) ** 2 > abstand ** 2 for a, b in staemme)
    def setze(ft, x, y, rnd):
        z = boden(x, y)
        if z is None: zahl["kein Boden"] = zahl.get("kein Boden", 0) + 1; return False
        t = unreal.Transform(location=unreal.Vector(x, y, z), rotation=unreal.Rotator(roll=0, pitch=0, yaw=rnd.uniform(0, 360)))
        unreal.InstancedFoliageActor.add_instances(w, unreal.load_asset(ft), [t])
        k = ft.split("/")[-1].split("_")[2 if "Tree" in ft else 1]
        zahl[k] = zahl.get(k, 0) + 1
        staemme.append((x, y))
        return True
    for gx in range(1200, 5700, 1000):                         # Eiche und Buche abwechselnd
        for gy in range(7700, 9150, 1000):
            rnd = random.Random(f"{gx}/{gy}")                  # je Zelle fest: ein neuer Lauf plant dasselbe und überspringt, was schon steht
            x, y = gx + 500 + rnd.uniform(-150, 150), gy + rnd.uniform(-150, 150)
            if frei(x, y, 300): setze(rnd.choice(art("FT_AshTree_Oak") if ((gx - 1200) // 1000 + (gy - 7700) // 1000) % 2 else art("FT_AshTree_Beech")), x, y, rnd)
    for gx in range(1450, 5700, 500):                          # Fichten dazwischen, mit 3 m Abstand
        for gy in range(7450, 9150, 500):
            rnd = random.Random(f"{gx}/{gy}")
            x, y = gx + rnd.uniform(-120, 120), gy + rnd.uniform(-120, 120)
            if rnd.random() < .75 and frei(x, y, 300): setze(rnd.choice(art("FT_AshTree_Spruce")), x, y, rnd)
    if not schon:
        rnd = random.Random(25)
        for ft in art("FT_AshCollectable_Branch_") * 2 + art("FT_AshDeadwood_"):   # Äste und Totholz im Waldkern, nicht am Stamm
            for versuch in range(50):
                x, y = rnd.uniform(4000, 5400), rnd.uniform(7600, 8900)
                if frei(x, y, 200) and setze(ft, x, y, rnd): break
    schild("rohstoffe", -11, -11, 220, "Gemalter Mischwald (Foliage)", "V2_Schild_Wald", ORDNER, 45)
    p = welt("rohstoffe", -8, -11.5); p.z = 60
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "V2_rohstoffe_Wald_P", ORDNER)
    jetzt = len(instanzen())
    ok = jetzt > 0 and les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Wald: {jetzt} Instanzen in der Fläche, neu gesetzt {zahl}; gespeichert={ok}")
