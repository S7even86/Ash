# AshLager: Schau-Karte /Game/Sketchfab/L_Sichtung_<Datum> für die Download-Modelle aus Tools/lager_import_files.py.
# Je Modell eine Platte in einer Reihe (5 m Abstand), alle Meshes des Modells zusammen auf die Zielgröße TARGET (größte
# Kante, cm) skaliert – Sketchfab-Dateien kommen in beliebigem Maßstab –, Schild mit Nummer und Namen. Licht: Sonne,
# Himmelslicht, Atmosphäre. Wiederholbar (Karte wird neu angelegt).
# Aufruf (Lager geschlossen): UnrealEditor-Cmd.exe <AshLager.uproject> -run=pythonscript
#   -script="G:/Game/Tools/lager_build_sichtung.py 2026-10-07" -unattended -nullrhi
import sys
import unreal

ARGS = [a for a in sys.argv[1:] if not a.endswith(".py")]
DATE = ARGS[0] if ARGS else "2026-10-07"
ONLY = ARGS[1].split(",") if len(ARGS) > 1 else None   # nur diese Ordner
MAP = f"/Game/Sketchfab/L_Sichtung_{DATE}"
# Name: (Zielgröße größte Kante in cm, Anzeigename)
TARGET = {
    "arm_guard": (30, "Armschiene (Arm Guard)"), "arm_piece_armor": (30, "Armteil-Rüstung (Arm Piece)"),
    "bed_low": (200, "Bett niedrig (Bed Low)"), "blacksmith_free": (180, "Schmied-Kleidung (BlackSmith Free)"),
    "bow_and_arrows": (150, "Bogen + Pfeile (Bow and arrows)"), "cool_bow": (150, "Bogen (Cool Bow)"),
    "flask": (25, "Flasche (Flask)"), "gambeson": (180, "Gambeson"), "leather_armor_mh": (180, "Lederrüstung MetaHuman (4 Teile)"),
    "medieval_clothing_free": (170, "Mittelalter-Kleidung (Medieval clothing)"), "medieval_water_bag": (40, "Wasserschlauch (Water Bag)"),
    "necromancer_staff": (190, "Nekromant + Stab (KI-Modell)"), "old_bed": (200, "Altes Bett (Old Bed)"),
    "palisade": (300, "Palisade"), "primal_hunter": (160, "Steinzeit-Bogen + Speere (Primal hunter)"),
    "simple_helmet": (28, "Einfacher Helm (Simple Medieval Helmet)"), "winter_coat": (170, "Wintermantel (Winter Coat)"),
    "hooded_cloak": (170, "Kapuzenumhang (CGTrader)"), "medieval_clothes": (170, "Mittelalter-Kleidung (CGTrader)"),
    "bow_arrow": (150, "Bogen + Pfeil (Bow& Arrow)"), "wolf": (150, "Wolf mit Skelett (CGTrader, .blend)"),
}
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if ONLY:   # nur ergänzen: Karte muss offen sein, übrige Plätze bleiben
    if MAP not in unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name():
        les.load_level(MAP)
else:
    if eal.does_asset_exist(MAP):
        eal.delete_asset(MAP)
    les.new_level(MAP)
V, R = unreal.Vector, unreal.Rotator
if ONLY:   # Boden auf die längere Reihe ziehen
    floor = [x for x in eas.get_all_level_actors() if isinstance(x, unreal.StaticMeshActor) and x.static_mesh_component.static_mesh
             and x.static_mesh_component.static_mesh.get_name() == "Plane"][0]
else:
    floor = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(0, 0, 0))
    floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 1000), R(roll=0, pitch=-40, yaw=-60))
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    eas.spawn_actor_from_class(unreal.SkyAtmosphere, V(0, 0, 0))
    sky = eas.spawn_actor_from_class(unreal.SkyLight, V(0, 0, 300))
    sky.light_component.set_editor_property("real_time_capture", True)
    eas.spawn_actor_from_class(unreal.ExponentialHeightFog, V(0, 0, 0))
floor.set_actor_location(V(len(TARGET) * 250, 0, -5), False, False)
floor.set_actor_scale3d(V(len(TARGET) * 5 + 10, 20, 1))
done = []
for i, (name, (size, label)) in enumerate(TARGET.items()):
    if ONLY and name not in ONLY:
        continue
    folder = f"/Game/Sketchfab/{name}"
    meshes = [unreal.load_asset(p) for p in eal.list_assets(folder, True, False)]
    meshes = [m for m in meshes if isinstance(m, (unreal.StaticMesh, unreal.SkeletalMesh))]
    if not meshes:
        continue
    lo, hi = V(1e9, 1e9, 1e9), V(-1e9, -1e9, -1e9)
    for m in meshes:
        if isinstance(m, unreal.StaticMesh):
            b = m.get_bounding_box(); mn, mx = b.min, b.max
        else:
            b = m.get_bounds(); mn, mx = b.origin - b.box_extent, b.origin + b.box_extent
        lo = V(min(lo.x, mn.x), min(lo.y, mn.y), min(lo.z, mn.z)); hi = V(max(hi.x, mx.x), max(hi.y, mx.y), max(hi.z, mx.z))
    s = size / max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z, 0.01)
    base = V(i * 500, 0, 0)
    center = V((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)
    for m in meshes:
        cls = unreal.StaticMeshActor if isinstance(m, unreal.StaticMesh) else unreal.SkeletalMeshActor
        a = eas.spawn_actor_from_class(cls, base - center * s)
        if isinstance(m, unreal.StaticMesh):
            a.static_mesh_component.set_static_mesh(m)
        else:
            a.skeletal_mesh_component.set_skinned_asset_and_update(m)
        a.set_actor_scale3d(V(s, s, s))
        a.set_actor_label(f"{i + 1:02d}_{name}_{m.get_name()}")
        a.set_folder_path(f"{i + 1:02d}_{name}")
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, base + V(0, -150, 5), R(roll=0, pitch=90, yaw=90))
    t.text_render.set_text(f"{i + 1}  {label}")
    t.text_render.set_editor_property("world_size", 18)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    t.text_render.set_editor_property("text_render_color", unreal.Color(20, 20, 20, 255))
    t.set_folder_path(f"{i + 1:02d}_{name}")
    done.append(f"{i + 1} {name} ×{s:.3f}")
les.save_current_level()
unreal.log_warning(f"ASH-SICHTUNG {MAP}: {done}")
