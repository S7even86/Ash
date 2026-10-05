"""Spielwasser am Fluss (Plan docs/superpowers/plans/2026-10-04-wasser.md, Spec §6): setzt entlang der sichtbaren Fluss-Spline
(Ash_Fluss, Water-Plugin) Paare aus Physics Volume (Water Volume) und BP_AshWaterVolume (Fläche vom Objekttyp Water für Luft/Platscher/Trinken; sichtbar ist das Wasser von Mapbau).
Abschnitt 20 m, Überlappung 3 m, Breite = sichtbare Wasserbreite (höchstens 20 m), Oberkante = Wasserspiegel (Spline-Z),
Quader ums Gefälle geneigt. Liest die Spline nur – Fluss, Schilf und Teich bleiben unberührt.
Je Paar zusätzlich ein PostProcessVolume <Label>_PP (Unterwasser-Optik nach ESRPG-Demo: PI_LocalFog_UnderWater).
Ohne Strecke (ganzer Fluss) wird auch der Teich gesetzt: Paar AshWater_Teich über der Fläche Ash_Teich (bleibt unberührt).
Mehrfach ausführbar: entfernt vorher alle Actors mit Label AshWater_Fluss_* (und AshWater_Teich*). Speichert die Karte.
Mit Strecke werden nur deren Abschnitte ersetzt. Liegen alte Wasser-Actors in entladenen Zellen, bricht der Lauf ab (erst alles laden).
Aufruf: ue_remote.py "G:/Game/Tools/build_water_volumes.py [Karte] [von_m bis_m] [--dry]" --project Ash   (Editor offen, kein Play; --dry = nur melden)
Ändert Mapbau den Fluss: neu ausführen, danach Tools/check_water_volumes.py."""
import math
import sys
import unreal

TAG = "ASH-WATERBUILD"
DRY = "--dry" in sys.argv                                           # nur melden, was entfernt und gesetzt würde
ARGS = [a for a in sys.argv[1:] if a != "--dry"]
MAP = ARGS[0] if ARGS else "/Game/Ash/Dev/Maps/L_AshValley_Alt"
RANGE = (float(ARGS[1]) * 100.0, float(ARGS[2]) * 100.0) if len(ARGS) > 2 else None
SEG, OVER, MAX_WIDTH, EXTRA_DEPTH = 2000.0, 300.0, 2000.0, 50.0     # cm
SWIM_SINK = 20.0     # cm: Physics Volume endet so weit unter dem Spiegel -> Figur liegt beim Schwimmen tiefer im Wasser (05.10.)
W = unreal.SplineCoordinateSpace.WORLD
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")

acts = eas.get_all_level_actors()
river = next((a for a in acts if a.get_actor_label() == "Ash_Fluss"), None)
if river is None:
    raise RuntimeError(f"{TAG}: Ash_Fluss nicht gefunden")
sp = river.get_water_spline()
comp = river.get_water_body_component()
length = sp.get_spline_length()
s0, s1 = RANGE if RANGE else (0.0, length)
s1 = min(s1, length)


def mine(label):
    """Gehört der Actor zu dem, was dieser Lauf neu setzt? Mit Strecke nur deren Abschnitte, sonst ganzer Fluss + Teich."""
    if label.startswith("AshWater_Teich"):
        return RANGE is None
    if not label.startswith("AshWater_Fluss_"):
        return False
    if RANGE is None:
        return True
    num = label[len("AshWater_Fluss_"):][:3]
    return num.isdigit() and int(s0 // SEG) <= int(num) < int(s0 // SEG) + math.ceil((s1 - s0) / SEG)


old = [a for a in acts if mine(a.get_actor_label())]
# Actors in entladenen Zellen sieht der Editor nicht: sie blieben stehen und bekämen Doppelgänger -> vorher alles laden
loaded = {a.get_actor_label() for a in acts}
try:
    hidden = sorted(l for l in (str(d.get_editor_property("label")) for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()) if mine(l) and l not in loaded)
except Exception as e:
    print(f"{TAG} World-Partition-Einträge nicht lesbar: {e}")
    hidden = []
if hidden:
    msg = f"{len(hidden)} alte Wasser-Actors liegen in entladenen Zellen ({hidden[0]} … {hidden[-1]}) – erst die ganze Karte laden (World Partition: alles markieren, Load Region)"
    if not DRY:
        raise RuntimeError(f"{TAG}: {msg}")
    print(f"{TAG} würde abbrechen: {msg}")
if DRY:
    print(f"{TAG} Probelauf: würde {len(old)} alte Actors entfernen und {math.ceil((s1 - s0) / SEG)} Paare setzen ({s0 / 100:.0f}..{s1 / 100:.0f} m), auf der Karte sind {sum(1 for l in loaded if l.startswith('AshWater_'))} Wasser-Actors geladen")
    raise SystemExit(0)
for a in old:
    eas.destroy_actor(a)
water_cls = unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume")
UNDERWATER = unreal.load_asset("/Game/EasySurvivalRPG/Materials/PostProcess/PI_LocalFog_UnderWater")


def pair(label, mid, rot, size_x, size_y, depth, water_type, quality, folder):
    """Physics Volume + Wasser-Blueprint + Unterwasser-PostProcess; mid = Mitte der Oberseite (Wasserspiegel)."""
    up = unreal.MathLibrary.get_up_vector(rot)
    scale = unreal.Vector(size_x / 200, size_y / 200, depth / 200)
    pv = eas.spawn_actor_from_class(unreal.PhysicsVolume, mid - up * (SWIM_SINK + depth / 2), rot)
    pv.set_actor_scale3d(scale)
    pv.set_editor_property("water_volume", True)
    pv.set_editor_property("is_spatially_loaded", False)
    pv.tags = ["AshWater"]
    pv.set_actor_label(label + "_PV")
    pv.set_folder_path(folder)

    bp = eas.spawn_actor_from_object(water_cls, mid, unreal.Rotator())
    bo, be = bp.get_actor_bounds(False)                           # Größe der Fläche bei Maßstab 1, ohne Drehung
    bp.set_actor_scale3d(unreal.Vector(size_x / 2 / max(be.x, 1.0), size_y / 2 / max(be.y, 1.0), 1.0))
    bp.set_actor_rotation(rot, False)
    bp.set_editor_property("WaterType", water_type)
    bp.set_editor_property("WaterQuality", quality)
    bp.set_editor_property("is_spatially_loaded", False)
    bp.set_actor_label(label)
    bp.set_folder_path(folder)

    pp = eas.spawn_actor_from_class(unreal.PostProcessVolume, mid - up * (depth / 2), rot)
    pp.set_actor_scale3d(scale)
    st = pp.get_editor_property("settings")
    st.set_editor_property("weighted_blendables", unreal.WeightedBlendables(array=[unreal.WeightedBlendable(weight=1.0, object=UNDERWATER)]))
    pp.set_editor_property("settings", st)
    pp.set_editor_property("is_spatially_loaded", False)          # immer geladen: ein neuer Lauf findet und entfernt es sicher
    pp.set_actor_label(label + "_PP")
    pp.set_folder_path(folder)
    return pv, bp, pp

n = 0
s = s0
i = int(s0 // SEG)
while s < s1:
    e = min(s + SEG, s1)
    a = sp.get_location_at_distance_along_spline(max(s - OVER / 2, 0.0), W)
    b = sp.get_location_at_distance_along_spline(min(e + OVER / 2, length), W)
    key = sp.get_input_key_value_at_distance_along_spline((s + e) / 2)
    width = min(comp.get_river_width_at_spline_input_key(key), MAX_WIDTH)
    depth = comp.get_river_depth_at_spline_input_key(key) + EXTRA_DEPTH
    d = b - a
    seg_len = d.length()
    yaw = math.degrees(math.atan2(d.y, d.x))
    pitch = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    rot = unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)
    pair(f"AshWater_Fluss_{i:03d}", (a + b) * 0.5, rot, seg_len, width, depth, "Fluss", "Sauber", "Ash/Wasser/Fluss")
    n += 1
    s += SEG
    i += 1

# ---------------------------------------------------------------- Teich (nur beim ganzen Fluss)
if RANGE is None:
    pond = next((x for x in acts if x.get_actor_label() == "Ash_Teich"), None)
    if pond is None:
        print(f"{TAG} kein Ash_Teich auf der Karte – Teich übersprungen")
    else:
        po, pe = pond.get_actor_bounds(False)
        surface = pond.get_actor_location().z                    # Fläche liegt auf Actor-Höhe (Bounds enthalten das Editor-Symbol)
        deepest = surface
        x = po.x - pe.x
        while x <= po.x + pe.x:                                   # tiefster Punkt der Mulde im 2-m-Raster
            y = po.y - pe.y
            while y <= po.y + pe.y:
                hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, surface + 100.0), unreal.Vector(x, y, surface - 3000.0),
                                                             unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
                if hit:
                    deepest = min(deepest, hit.to_tuple()[4].z)
                y += 200.0
            x += 200.0
        depth = max(surface - deepest + 50.0, 150.0)
        pair("AshWater_Teich", unreal.Vector(po.x, po.y, surface), unreal.Rotator(), pe.x * 2, pe.y * 2, depth, "Teich", "Stehend", "Ash/Wasser")
        print(f"{TAG} Teich: {pe.x * 2 / 100:.1f} x {pe.y * 2 / 100:.1f} m, Spiegel z {surface / 100:.2f} m, tiefste Stelle {(surface - deepest) / 100:.2f} m")

les.save_current_level()
print(f"{TAG} {n} Paare gesetzt ({s0 / 100:.0f}..{s1 / 100:.0f} m von {length / 100:.0f} m), {len(old)} alte Actors entfernt, gespeichert")
