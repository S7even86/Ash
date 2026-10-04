"""Spielwasser am Fluss (Plan docs/superpowers/plans/2026-10-04-wasser.md, Spec §6): setzt entlang der sichtbaren Fluss-Spline
(Ash_Fluss, Water-Plugin) Paare aus Physics Volume (Water Volume) und BP_AshWaterVolume (unsichtbare ESRPG-Wasserfläche).
Abschnitt 20 m, Überlappung 3 m, Breite = sichtbare Wasserbreite (höchstens 20 m), Oberkante = Wasserspiegel (Spline-Z),
Quader ums Gefälle geneigt. Liest die Spline nur – Fluss, Schilf und Teich bleiben unberührt.
Mehrfach ausführbar: entfernt vorher alle Actors mit Label AshWater_Fluss_*. Speichert die Karte.
Aufruf: ue_remote.py "G:/Game/Tools/build_water_volumes.py [Karte] [von_m bis_m]" --project Ash   (Editor offen, kein Play)
Ändert Mapbau den Fluss: neu ausführen, danach Tools/check_water_volumes.py."""
import math
import sys
import unreal

TAG = "ASH-WATERBUILD"
MAP = sys.argv[1] if len(sys.argv) > 1 else "/Game/Ash/World/Maps/L_AshValley"
RANGE = (float(sys.argv[2]) * 100.0, float(sys.argv[3]) * 100.0) if len(sys.argv) > 3 else None
SEG, OVER, MAX_WIDTH, EXTRA_DEPTH = 2000.0, 300.0, 2000.0, 50.0     # cm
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
old = [a for a in acts if a.get_actor_label().startswith("AshWater_Fluss_")]
for a in old:
    eas.destroy_actor(a)
sp = river.get_water_spline()
comp = river.get_water_body_component()
length = sp.get_spline_length()
s0, s1 = RANGE if RANGE else (0.0, length)
s1 = min(s1, length)
water_cls = unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume")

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
    up = unreal.MathLibrary.get_up_vector(rot)
    mid = (a + b) * 0.5                                           # Mitte der Oberseite, auf der Linie a–b

    pv = eas.spawn_actor_from_class(unreal.PhysicsVolume, mid - up * (depth / 2), rot)
    pv.set_actor_scale3d(unreal.Vector(seg_len / 200, width / 200, depth / 200))
    pv.set_editor_property("water_volume", True)
    pv.set_editor_property("is_spatially_loaded", False)
    pv.tags = ["AshWater"]
    pv.set_actor_label(f"AshWater_Fluss_{i:03d}_PV")
    pv.set_folder_path("Ash/Wasser/Fluss")

    bp = eas.spawn_actor_from_object(water_cls, mid, rot)
    bo, be = bp.get_actor_bounds(False)
    local = max(bp.get_actor_scale3d().x, 1e-3)
    unit = unreal.Vector(1, 1, 1)
    bp.set_actor_rotation(unreal.Rotator(), False)
    bp.set_actor_scale3d(unit)
    bo, be = bp.get_actor_bounds(False)                           # Größe der Fläche bei Maßstab 1, ohne Drehung
    bp.set_actor_scale3d(unreal.Vector(seg_len / 2 / max(be.x, 1.0), width / 2 / max(be.y, 1.0), 1.0))
    bp.set_actor_rotation(rot, False)
    bp.set_editor_property("WaterType", "Fluss")
    bp.set_editor_property("WaterQuality", "Sauber")
    bp.set_editor_property("is_spatially_loaded", False)
    for c in bp.get_components_by_class(unreal.PrimitiveComponent):
        c.set_editor_property("visible", False)                  # sichtbar ist das Fluss-Wasser von Mapbau; Kollision bleibt
    bp.set_actor_label(f"AshWater_Fluss_{i:03d}")
    bp.set_folder_path("Ash/Wasser/Fluss")
    n += 1
    s += SEG
    i += 1

les.save_current_level()
print(f"{TAG} {n} Paare gesetzt ({s0 / 100:.0f}..{s1 / 100:.0f} m von {length / 100:.0f} m), {len(old)} alte Actors entfernt, gespeichert")
