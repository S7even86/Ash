# Testkarte V2 (S7even 29.10., „Karte schöner“, Punkt 5 „Rand und Horizont“): Waldrand auf den Hügeln am West- und Nordrand
# (Hügel und Waldboden: landschaft.py, huegel_h). Nur fällbare Bäume (Regel „alle Bäume fällbar“: BP_AshTree_*), im Norden mehr
# Nadelbäume, im Westen Laub- und Nadelwald gemischt. Lockeres Raster (10 m) mit Zufallsversatz, fester Zufallswert (gleiches Ergebnis
# bei jedem Lauf), Höhe aus huegel_h. Ersetzt beim erneuten Lauf nur seine eigenen Bäume (Ordner V2/Neu/Waldrand).
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/waldrand.py   → Log ASH-NEU
import unreal, math, random
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
lsrc = open("G:/Game/Tools/testkarte_v2/landschaft.py", encoding="utf-8").read()
exec(lsrc[lsrc.index("FLACH, TIEF"):lsrc.index("def farbe(h):")])
ORDNER = "Waldrand"
B = "/Game/Ash/Items/Resources/BP_AshTree_"
LAUB = ["Beech_01", "Beech_02", "Beech_03", "Beech_04", "Oak", "Oak_b", "Oak_c", "Oak_d", "Oak_e", "Oak_f"]
NADEL = ["Spruce", "Spruce_02", "Spruce_03", "Fir_01", "Fir_02", "Fir_03", "Pine_01", "Pine_02", "Pine_03"]
RASTER = 10.0
DICHTE_AUSSEN = 0.4       # 02.11. auf den neuen 126 m lockerer, Stückzahl begrenzt

w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    ls = next(a for a in eas.get_all_level_actors() if isinstance(a, unreal.Landscape))
    land = land_von(ls)
    klassen = {n: unreal.EditorAssetLibrary.load_blueprint_class(B + n) for n in LAUB + NADEL}
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt: eas.destroy_actor(a)
    zufall = random.Random(2910)
    n, arten = 0, {}
    gx = land[0] + 3
    while gx < land[1] - 3:
        gy = land[2] + 3
        while gy < land[3] - 3:
            x, y = gx + zufall.uniform(-2.8, 2.8), gy + zufall.uniform(-2.8, 2.8)
            west, nord = x < -125, y < -232 and x < 135
            h = land_h(x, y, land)
            aussen = not (HUEGEL_LAND[0] < x and HUEGEL_LAND[2] < y)
            if (west or nord) and h > 1.0 and (not aussen or zufall.random() < DICHTE_AUSSEN):
                art = zufall.choice(NADEL if nord and not west or zufall.random() < 0.45 else LAUB)
                a = eas.spawn_actor_from_class(klassen[art], unreal.Vector(x * 100, y * 100, h * 100 - 15), unreal.Rotator(roll=0, pitch=0, yaw=zufall.uniform(0, 360)))
                s = zufall.uniform(0.85, 1.2); a.set_actor_scale3d(unreal.Vector(s, s, s))
                setzen(a, f"V2_Wald_{n + 1:03d}_{art}", ORDNER); n += 1; arten[art] = arten.get(art, 0) + 1
            gy += RASTER
        gx += RASTER
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Waldrand: {n} Bäume {arten}; {len(alt)} alte ersetzt; gespeichert={ok}")
