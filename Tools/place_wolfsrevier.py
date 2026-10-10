"""Wolfsrevier auf L_AshTests (Paket 7d, Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md): Wolfsfeld nördlich der
Kampfecke (Boden 40 x 44 m, Weg von der Kampfecke-Plattform, eigene Navigation), Prüfplatz Wolfsfeld_Start; ab Task 7 zwei
Reviere: Wolfsrevier_Feld (Rudel 2–3) und Wolfsrevier_Raum (ein Wolf, Raum „Später: Tiere“). Ordner „Wolfsrevier“, ersetzt
den Ordner bei jedem Lauf (nichts von Hand darin ändern). SPEICHERT NICHT – speichern nur nach Rücksprache mit S7even.
Aufruf: ue_remote.py "G:/Game/Tools/place_wolfsrevier.py" --project Ash --timeout 120   (L_AshTests offen, kein Play)"""
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
FOLDER = "Wolfsrevier"
TAG = "ASH-WOLFSREVIER"
FIELD_X, FIELD_Y, FIELD_SX, FIELD_SY = 165.0, 42.0, 40.0, 44.0   # m; Kampfecke-Plattform (165, 0) 30 x 30 m – laut V7 ggf. nach Norden
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: L_AshTests ist nicht offen")
for a in eas.get_all_level_actors():
    if str(a.get_folder_path()) == FOLDER:
        eas.destroy_actor(a)
floor = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "Kampfecke_Plattform")   # Vorlage (Ash_Test_Boden gibt es seit dem Raum-Umbau nicht mehr)
fmesh = floor.static_mesh_component.static_mesh
fb = fmesh.get_bounds()
fz = floor.get_actor_location().z
top = floor.get_actor_bounds(False)[0].z + floor.get_actor_bounds(False)[1].z


def slab(label, cx, cy, sx, sy):   # wie Tools/place_kampfecke.py
    a = eas.spawn_actor_from_object(fmesh, unreal.Vector(cx * 100, cy * 100, fz), unreal.Rotator(roll=0, pitch=0, yaw=0))
    a.set_actor_scale3d(unreal.Vector(sx * 100 / (fb.box_extent.x * 2), sy * 100 / (fb.box_extent.y * 2), floor.get_actor_scale3d().z))
    o, e = a.get_actor_bounds(False)
    a.set_actor_location(unreal.Vector(cx * 100 - (o.x - a.get_actor_location().x), cy * 100 - (o.y - a.get_actor_location().y), fz), False, False)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


y0 = FIELD_Y - FIELD_SY / 2                     # Südkante des Felds
slab("Wolfsfeld_Boden", FIELD_X, FIELD_Y, FIELD_SX, FIELD_SY)
slab("Wolfsfeld_Weg", FIELD_X, (15.0 + y0) / 2, 4.0, y0 - 15.0 + 1.0)   # Plattform-Nordkante y 15 m bis Feld
nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(FIELD_X * 100, (FIELD_Y - 4.0) * 100, top))
nav.set_actor_scale3d(unreal.Vector((FIELD_SX + 4) * 100 / 200, (FIELD_SY + 12) * 100 / 200, 1000 / 200))
nav.set_actor_label("Wolfsfeld_Navigation")
nav.set_folder_path(FOLDER)
tp = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(FIELD_X * 100, (y0 + 7.0) * 100, top + 100))
tp.set_actor_label("Wolfsfeld_Start")
tp.set_folder_path(FOLDER)
sp = eas.spawn_actor_from_class(unreal.load_asset("/Game/Ash/Dev/BP_AshDebugSpawner").generated_class(), unreal.Vector(FIELD_X * 100, y0 * 100, top + 300))
sp.set_actor_label("Wolfsfeld_Pruefhelfer")      # nur Prüfskripte (check_wolf.py spawn)
sp.set_folder_path(FOLDER)
print(f"{TAG} Wolfsfeld bei x {FIELD_X} m, y {y0:.0f}–{y0 + FIELD_SY:.0f} m, Prüfplatz y {y0 + 7:.0f} m")

# ---------- Reviere (ab Task 7, wenn BP_AshWolfDen existiert) ----------
DEN = unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshWolfDen")
if DEN:
    def den(label, x, y, save_id, values):
        d = eas.spawn_actor_from_class(DEN.generated_class(), unreal.Vector(x * 100, y * 100, top + 50))
        d.set_actor_label(label)
        d.set_folder_path(FOLDER)
        d.set_editor_property("SaveID", save_id)            # feste negative SaveID: gehört zur Karte (Muster Banditenlager)
        for k, val in values.items():
            d.set_editor_property(k, val)
        return d
    V = unreal.Vector
    den("Wolfsrevier_Feld", FIELD_X, y0 + FIELD_SY - 8.0, -920001, {   # Rudel 2–3 am Nordende, 29 m vom Prüfplatz
        "PackMin": 2, "PackMax": 3, "PackSpots": [V(300, 0, 0), V(-150, 260, 0), V(-150, -260, 0)],
        "DenRadius": 1200.0, "ActivateRadius": 4500.0, "DeactivateRadius": 8000.0, "HuntRadius": 2500.0})
    den("Wolfsrevier_Raum", 26.0, -26.0, -920002, {                     # Raum „Später: Tiere“ (x 20–32 m, y −39 bis −13 m)
        "PackMin": 1, "PackMax": 1, "PackSpots": [V(0, 0, 0)],
        "DenRadius": 1000.0, "ActivateRadius": 1500.0, "DeactivateRadius": 2500.0, "HuntRadius": 1200.0})
    print(f"{TAG} Reviere gesetzt: Wolfsrevier_Feld, Wolfsrevier_Raum")
print(f"{TAG} NICHT gespeichert – offene Karten: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]}")
