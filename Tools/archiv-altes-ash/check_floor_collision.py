# Prüft den Kollisions-Befund aus Woche 2 (Holz fiel durch JapaneseShrineStoneFloor): für jede Platzierung dieser
# Böden in L_AshValley eine Kugel-Abfrage mit EINFACHER Kollision (wie Physik) von oben. Vor Tools/fix_vendor_collision.py
# ging sie durch (keine einfache Kollision), danach muss sie den Boden treffen. Karte wird nur gelesen.
import unreal

NAME = "JapaneseShrineStoneFloor"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if ues.get_game_world():
    raise RuntimeError("ASH-FLOOR: Spiel (PIE) läuft – erst beenden")
# Archiv-Tal (05.10.): Weltname ist L_AshValley_Alt, nicht L_AshValley; nie selbst laden (load_level verwirft
# ungespeicherte Änderungen der offenen Karte ohne Nachfrage)
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt."):
    raise RuntimeError(f"falsche Karte offen: {ues.get_editor_world().get_path_name()} – erst /Game/Ash/Dev/Maps/L_AshValley_Alt öffnen")
world = ues.get_editor_world()

# Böden können als StaticMeshActor oder als Foliage-Instanz stehen
spots = []
for comp in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
    for c in comp.get_components_by_class(unreal.StaticMeshComponent):
        mesh = c.static_mesh
        if not mesh or NAME not in mesh.get_name():
            continue
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            for i in range(min(c.get_instance_count(), 3)):
                t = c.get_instance_transform(i, True)
                spots.append((c, mesh, t.translation))
        else:
            spots.append((c, mesh, c.get_world_location()))

meshes = {m.get_path_name(): m for _, m, _ in spots}
for path, m in meshes.items():
    body = m.get_editor_property("body_setup")
    print("ASH-FLOOR Mesh", m.get_name(), "einfach:", unreal.EditorStaticMeshLibrary.get_simple_collision_count(m),
          "Modus:", body.get_editor_property("collision_trace_flag") if body else None)

hits = misses = 0
# Nur gegen die Boden-Komponente selbst testen (sonst trifft man Dächer/Pfosten darüber); trace_complex=False = einfache
# Kollision, so wie Physik sie nutzt
for comp, mesh, loc in spots[:20]:
    ext = mesh.get_bounds().box_extent
    start = unreal.Vector(loc.x, loc.y, loc.z + ext.z * 2 + 200.0)
    end = unreal.Vector(loc.x, loc.y, loc.z - ext.z * 2 - 200.0)
    got = comp.line_trace_component(start, end, False, False, False) is not None  # None = kein Treffer
    hits += bool(got)
    misses += not got
    if not got:
        print("ASH-FLOOR", mesh.get_name(), f"({loc.x:.0f},{loc.y:.0f},{loc.z:.0f})", "NICHT getroffen")
print(f"ASH-FLOOR Ergebnis: {hits} Treffer, {misses} ohne Treffer, {len(spots)} Platzierungen gefunden")
