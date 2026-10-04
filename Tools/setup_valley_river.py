"""Fluss-Optik im neuen Tal (Spec 2026-10-04-neues-tal-design.md §2): WaterZone über die Karte + WaterBodyRiver entlang der Rinne
aus Tools/make_valley_heightmap.py (Punkte: Ash/Saved/Valley/river_points.json = [X m, Y m, Wasserspiegel m]).
Nur Optik; Schwimmen/Trinken kommen aus dem Wasser-Plan. Mehrfach ausführbar (ersetzt Ash_Fluss / Ash_WaterZone).
Aufruf: ue_remote.py "G:/Game/Tools/setup_valley_river.py [Karte]" --project Ash"""
import json
import sys
import unreal

TAG = "ASH-RIVER"
MAP = sys.argv[1] if len(sys.argv) > 1 else "/Game/Ash/World/Maps/L_AshValley_Neu2"
POINTS = "G:/Game/Ash/Saved/Valley/river_points.json"
WIDTH_M, DEPTH_M = 20.0, 2.4      # Rinne ist auf Wasserhöhe 15–18 m breit; Überstand liegt unter den Ufern
M = 100.0
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")

for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("Ash_Fluss", "Ash_WaterZone"):
        eas.destroy_actor(a)

zone = eas.spawn_actor_from_class(unreal.WaterZone, unreal.Vector(0, 0, 0))
zone.set_actor_label("Ash_WaterZone")
zone.set_folder_path("Ash/Wasser")
zone.set_editor_property("zone_extent", unreal.Vector2D(2100 * M, 2100 * M))

pts = json.load(open(POINTS))
river = eas.spawn_actor_from_class(unreal.WaterBodyRiver, unreal.Vector(0, 0, 0))
river.set_actor_label("Ash_Fluss")
river.set_folder_path("Ash/Wasser")
comp = river.get_water_body_component()
comp.set_editor_property("affects_landscape", False)      # Rinne ist schon in der Heightmap
spline = river.get_water_spline()
spline.clear_spline_points(False)
for x, y, z in pts:
    spline.add_spline_point(unreal.Vector(x * M, y * M, z * M), unreal.SplineCoordinateSpace.WORLD, False)
spline.update_spline()
print(f"{TAG} Spline-Punkte: {spline.get_number_of_spline_points()}")

# Breite/Tiefe: Die Engine-Vorgaben (Breite 20,5 m, Tiefe 1,5 m) stehen in den Spline-Defaults (nur am Klassen-Default
# "editierbar") und in den Kurven des Unterobjekts WaterSplineMetadata. Python liefert die Defaults als Verweis, import_text
# ändert sie direkt; die Tiefen-Kurve wird zusätzlich gesetzt. Danach synchronisieren und nachmessen (04.10. bestätigt,
# übersteht Speichern und Neuladen).
spline.get_editor_property("water_spline_defaults").import_text(
    f"(DefaultDepth={DEPTH_M * M:.6f},DefaultWidth={WIDTH_M * M:.6f},DefaultVelocity=100.000000,DefaultAudioIntensity=1.000000)")
meta = unreal.find_object(None, river.get_path_name() + ".WaterSplineMetadata")
n = spline.get_number_of_spline_points()
depth = unreal.InterpCurveFloat()
depth.import_text("(Points=(" + ",".join(f"(InVal={i}.000000,OutVal={DEPTH_M * M:.6f},InterpMode=CIM_CurveAuto)" for i in range(n)) + "))")
meta.modify()
meta.set_editor_property("depth", depth)
spline.k2_synchronize_and_broadcast_data_change()
widths = [comp.get_river_width_at_spline_input_key(k) / M for k in range(n)]
depths = [comp.get_river_depth_at_spline_input_key(k) / M for k in range(n)]
print(f"{TAG} Breite {min(widths):.1f}..{max(widths):.1f} m, Tiefe {min(depths):.1f}..{max(depths):.1f} m")
if abs(min(widths) - WIDTH_M) > 0.1 or abs(max(depths) - DEPTH_M) > 0.1:
    raise RuntimeError(f"{TAG} FAILED Breite/Tiefe nicht übernommen")

# Auffrischen (04.10., per Test-Flüssen eingegrenzt): Beim Anlegen baut die Engine das WaterInfoMesh des Flusses im Hintergrund.
# Die WaterZone überspringt Wasser mit unfertigem Netz und wird danach nicht erneut angestoßen -> Fluss unsichtbar.
# Ein späteres, einzelnes Setzen der Punkte (update_spline am letzten) + Synchronisieren baut ihn sichtbar. Deshalb ~3 s nach
# dem Skript per Tick-Callback auffrischen und speichern (Ausgabe dann nur im Editor-Log: "ASH-RIVER aufgefrischt").
state = {"t": 0.0, "handle": None}


def _refresh(delta):
    state["t"] += delta
    if state["t"] < 3.0:
        return
    unreal.unregister_slate_post_tick_callback(state["handle"])
    for i, (x, y, z) in enumerate(pts):
        spline.set_location_at_spline_point(i, unreal.Vector(x * M, y * M, z * M), unreal.SplineCoordinateSpace.WORLD, i == n - 1)
    spline.k2_synchronize_and_broadcast_data_change()
    unreal.log_warning(f"{TAG} aufgefrischt, gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)}")


state["handle"] = unreal.register_slate_post_tick_callback(_refresh)
print(f"{TAG} gespeichert {unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)} (Auffrischen folgt in ~3 s)")
print(f"{TAG} PASSED")
