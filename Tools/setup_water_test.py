"""Testbecken auf der Testkarte (Plan docs/superpowers/plans/2026-10-04-wasser.md, Task 1):
Wasser-Volume 12 x 12 x 4 m (Oberkante 3 m über dem Boden) + ESRPG-Wasserfläche + Flachzone (Wasser 0,5 m tief, zum Waten)
+ Marker in der Mitte des tiefen Teils. Sucht selbst eine freie Stelle auf dem Testboden (mind. 8 m zu allen anderen Objekten).
Mehrfach ausführbar (ersetzt alle AshWater_Test*-Actors, behält die einmal gewählte Stelle). Speichert die Karte.
Aufruf: ue_remote.py G:/Game/Tools/setup_water_test.py --project Ash   (Editor offen, kein Play, L_AshTests geladen)"""
import sys
import unreal

TAG = "ASH-WATERTEST"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
M = 100.0
SIZE, DEPTH_ABOVE, DEPTH_BELOW = 12.0, 3.0, 1.0     # m: Kantenlänge, Wasserspiegel über Boden, Volume unter Boden
SHALLOW_W, SHALLOW_DEPTH = 4.0, 0.5                 # m: Breite der Flachzone (an der -X-Kante), Wassertiefe dort
SWIM_SINK = 12.0                                    # cm: Schwimm-Volume endet so weit unter dem Spiegel (Figur liegt tiefer im Wasser)
FLUID_FRICTION = 12.0   # S7even 15.10. „Auftrieb sehr stark“: Reibung bremst das Aufsteigen (bewegung_setup.py wasser_reibung)
MARGIN = 8.0                                        # m Abstand zu anderen Objekten (Übungspuppen, P6)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")

acts = eas.get_all_level_actors()
old = [a for a in acts if a.get_actor_label().startswith("AshWater_Test")]
# S7even hat das Becken am 05.10. von Hand umgebaut (im Boden versenkt, Flachzone und Rampe versetzt). Ein Neuaufbau würde das
# zerstören: nur mit dem Zusatz "neu" ausführen (ue_remote.py "…/setup_water_test.py neu").
_floor = next((a for a in acts if a.get_actor_label() == "Ash_Test_Boden"), None)
_cur = next((a for a in old if a.get_actor_label() == "AshWater_Test"), None)
if _cur is not None and _floor is not None and "neu" not in sys.argv[1:]:
    _fo, _fe = _floor.get_actor_bounds(False)
    if abs(_cur.get_actor_location().z - (_fo.z + _fe.z + DEPTH_ABOVE * M)) > 5.0:
        raise RuntimeError(f"{TAG}: Becken wurde von Hand umgebaut (Spiegel z {_cur.get_actor_location().z:.0f}) – nicht neu aufgebaut. Mit Zusatz 'neu' erzwingen.")
keep = next((a.get_actor_location() for a in old if a.get_actor_label() == "AshWater_Test_Mitte"), None)
for a in old:
    eas.destroy_actor(a)
acts = [a for a in eas.get_all_level_actors()]

floor = next((a for a in acts if a.get_actor_label() == "Ash_Test_Boden"), None)
if floor is None:
    raise RuntimeError(f"{TAG}: Ash_Test_Boden nicht gefunden")
fo, fe = floor.get_actor_bounds(False)
gz = fo.z + fe.z
print(f"{TAG} Boden: x {(fo.x - fe.x) / M:.0f}..{(fo.x + fe.x) / M:.0f} m, y {(fo.y - fe.y) / M:.0f}..{(fo.y + fe.y) / M:.0f} m, Oberkante z {gz:.0f} cm")

IGNORE = (unreal.Light, unreal.SkyLight, unreal.SkyAtmosphere, unreal.ExponentialHeightFog, unreal.VolumetricCloud, unreal.PostProcessVolume,
          unreal.WorldSettings, unreal.Brush, unreal.Info, unreal.NavigationData)
boxes = []
for a in acts:
    if a == floor or isinstance(a, IGNORE) or "Sky" in a.get_class().get_name() or "DVS" in a.get_class().get_name():
        continue
    o, e = a.get_actor_bounds(False)
    if e.x > 20000 or e.y > 20000:          # Himmel, Wetter, riesige Hüllen
        continue
    boxes.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, a.get_actor_label()))


def free(cx, cy):
    half = (SIZE / 2 + MARGIN) * M
    for x0, x1, y0, y1, _ in boxes:
        if x0 < cx + half and x1 > cx - half and y0 < cy + half and y1 > cy - half:
            return False
    return True


if keep is not None:
    cx, cy = keep.x - SHALLOW_W / 2 * M, keep.y        # Marker sitzt in der Mitte des tiefen Teils
else:
    half = SIZE / 2 * M
    cands = []
    y = fo.y - fe.y + half + 100
    while y <= fo.y + fe.y - half - 100:
        x = fo.x - fe.x + half + 100
        while x <= fo.x + fe.x - half - 100:
            if free(x, y):
                cands.append((x, y))
            x += 200
        y += 200
    if cands:
        cx, cy = min(cands, key=lambda p: (p[1], p[0]))    # südlichste, dann westlichste
    else:
        # Testboden ist voll (04.10.: Kampfecke, Übungsplatz): eigene Bodenplatte westlich anbauen (hinter den Startpunkten)
        cx, cy = fo.x - fe.x - 1500.0, fo.y
        if not free(cx, cy):
            raise RuntimeError(f"{TAG}: auch westlich des Testbodens ist kein Platz frei")
        print(f"{TAG} Testboden voll – Becken bekommt eine eigene Bodenplatte westlich davon")
if not (fo.x - fe.x <= cx <= fo.x + fe.x):                # Becken liegt neben dem Testboden -> Platte darunter
    slab = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cube"), unreal.Vector(cx, cy, gz - 10.0), unreal.Rotator())
    slab.set_actor_label("AshWater_Test_Boden")
    slab.set_folder_path("Ash/Wasser")
    slab.set_actor_scale3d(unreal.Vector(30.0, 30.0, 0.2))
    slab.tags = ["IsLandscape"]                            # wie Ash_Test_Boden: ESRPG-Bauen möglich
    try:
        slab.static_mesh_component.set_material(0, floor.static_mesh_component.get_material(0))
    except Exception:
        pass
print(f"{TAG} Beckenmitte: x {cx / M:.1f} m, y {cy / M:.1f} m ({'wie zuvor' if keep is not None else 'neu gewählt'})")

surface = gz + DEPTH_ABOVE * M


def spawn(label, cls_or_obj, loc, rot=unreal.Rotator()):
    a = (eas.spawn_actor_from_class(cls_or_obj, loc, rot) if isinstance(cls_or_obj, type)
         else eas.spawn_actor_from_object(cls_or_obj, loc, rot))
    a.set_actor_label(label)
    a.set_folder_path("Ash/Wasser")
    return a


# Schwimm-Volume (Standard-Pinsel 200 cm)
height = (DEPTH_ABOVE + DEPTH_BELOW) * M
vol = spawn("AshWater_Test_PV", unreal.PhysicsVolume, unreal.Vector(cx, cy, surface - SWIM_SINK - height / 2))
vol.set_actor_scale3d(unreal.Vector(SIZE * M / 200, SIZE * M / 200, height / 200))
names = [n for n in dir(vol) if "water" in n.lower()]
print(f"{TAG} PhysicsVolume-Eigenschaften mit 'water': {names}")
vol.set_editor_property("water_volume", True)
vol.set_editor_property("fluid_friction", FLUID_FRICTION)
vol.set_editor_property("is_spatially_loaded", False)
vol.tags = ["AshWater"]

# Wasser-Blueprint auf Spiegelhöhe (eigene Fläche vom Objekttyp Water + Trinken); dazu die ESRPG-Fläche nur fürs Auge
water_bp = unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume")
plane = spawn("AshWater_Test", water_bp, unreal.Vector(cx, cy, surface))
po, pe = plane.get_actor_bounds(False)
if pe.x > 1.0 and pe.y > 1.0:
    plane.set_actor_scale3d(unreal.Vector(SIZE * M / 2 / pe.x, SIZE * M / 2 / pe.y, 1.0))
sys.path.insert(0, "G:/Game/Tools")
import water_presets
water_presets.apply(plane, "Teich")                    # Wassertyp + Unterwasser-Aussehen
plane.set_editor_property("WaterQuality", "Sauber")
look = spawn("AshWater_Test_Optik", unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/WaterSurfaceSystem/BP_WaterPlane"), unreal.Vector(cx, cy, surface))
lo, le = look.get_actor_bounds(False)
look.set_actor_scale3d(unreal.Vector(SIZE * M / 2 / le.x, SIZE * M / 2 / le.y, 1.0))

# Flachzone: Quader an der -X-Kante, Oberseite 0,5 m unter dem Spiegel
cube = unreal.load_asset("/Engine/BasicShapes/Cube")
top = surface - SHALLOW_DEPTH * M
sh = spawn("AshWater_Test_Flachzone", cube, unreal.Vector(cx - SIZE / 2 * M + SHALLOW_W / 2 * M, cy, (gz + top) / 2))
sh.set_actor_scale3d(unreal.Vector(SHALLOW_W, SIZE, (top - gz) / 100))
# Rampe hinauf: Keil-Ersatz aus schrägem Quader vor der Flachzone (damit man hineinlaufen kann)
ramp = spawn("AshWater_Test_Rampe", cube, unreal.Vector(cx - SIZE / 2 * M - 300, cy, gz + (top - gz) / 2 - 20), unreal.Rotator(roll=0.0, pitch=22.0, yaw=0.0))
ramp.set_actor_scale3d(unreal.Vector(7.0, SIZE, 0.3))       # so breit wie das Becken: überall am Ufer kommt man heraus (05.10., vorher 4 m)

# Die Kiste mit Krügen setzt Tools/adjust_water_test.py (neben die Kiste „Kleidung“).

# Marker: Mitte des tiefen Teils, auf Spiegelhöhe
mark = spawn("AshWater_Test_Mitte", unreal.TargetPoint, unreal.Vector(cx + SHALLOW_W / 2 * M, cy, surface))
mark.tags = ["AshWaterTestCenter"]
mark2 = spawn("AshWater_Test_Flach", unreal.TargetPoint, unreal.Vector(cx - SIZE / 2 * M + SHALLOW_W / 2 * M, cy, surface))
mark2.tags = ["AshWaterTestShallow"]

# Nachmessen
vo, ve = vol.get_actor_bounds(False)
po, pe = plane.get_actor_bounds(False)
print(f"{TAG} Volume: {ve.x * 2 / M:.1f} x {ve.y * 2 / M:.1f} x {ve.z * 2 / M:.1f} m, Oberkante {(vo.z + ve.z):.0f} cm (Spiegel {surface:.0f}), "
      f"water_volume={vol.get_editor_property('water_volume')}, spatially_loaded={vol.get_editor_property('is_spatially_loaded')}")
print(f"{TAG} Fläche: {pe.x * 2 / M:.1f} x {pe.y * 2 / M:.1f} m auf z {po.z:.0f} cm, Klasse {plane.get_class().get_name()}")
ok = abs(ve.x * 2 - SIZE * M) < 5 and abs(ve.z * 2 - height) < 5 and abs(vo.z + ve.z - (surface - SWIM_SINK)) < 2 and vol.get_editor_property("water_volume")
les.save_current_level()
print(f"{TAG} {'PASSED' if ok else 'FAILED'} Becken gesetzt und gespeichert")
