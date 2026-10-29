"""Kapitel 16 (29.10.): Probe-Aufstellung der Schneiderbank auf der Stations-Sichtungskarte (Lager), nur als Vorschaubild für S7even.
Kopien von Tisch 173, Lederbock 168, Hakengestell 170 und Fell 160 neben die Schneider-Reihe, ein HighResShot schneiderbank_probe.png,
danach die Kopien wieder weg. Karte wird nicht gespeichert.
Aufruf im offenen Lager (kein Play): python Tools/ue_remote.py "G:/Game/Tools/schneiderbank_probe.py" --project AshLager"""
import builtins
import math

import unreal

MAP = "/Game/Sichtung/L_Sichtung_16_Stationen"
TISCH = "/Game/Medieval_Armory/Meshes/Props/table_small"
BOCK = "/Game/Vendor/MV_MedievalVillage/MedievalVillageProps/MESHES/SM_WoodenRack_01"
GESTELL = "/Game/Medieval_Armory/Meshes/Props/rack_01"
FELL = "/Game/BlacksmithCollection/Props/SM_PeltMat/Meshes/FBX/SM_PeltMat_SM_PeltMat_UV"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()
if not world or not world.get_path_name().startswith(MAP):
    if not les.load_level(MAP):
        raise RuntimeError(f"ASH-PROBE {MAP} nicht geladen")
alt = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("PROBE_")]
for a in alt:
    eas.destroy_actor(a)
ref = next(a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("173"))
basis = ref.get_actor_location() + unreal.Vector(0, 900, 0)   # neben der Reihe, Blick wie die Sichtungsbilder von +y


def setze(pfad, name, ort, rot=unreal.Rotator()):
    a = eas.spawn_actor_from_object(unreal.load_asset(pfad), ort, rot)
    a.set_actor_label("PROBE_" + name)
    return a


def boden(a, z):   # Unterkante auf Höhe z
    c, e = a.get_actor_bounds(False)
    a.set_actor_location(a.get_actor_location() + unreal.Vector(0, 0, z - (c.z - e.z)), False, False)


tisch = setze(TISCH, "Tisch", basis)
boden(tisch, basis.z)
tc, te = tisch.get_actor_bounds(False)
bock = setze(BOCK, "Bock", basis, unreal.Rotator(yaw=90))
bc, be = bock.get_actor_bounds(False)
bock.set_actor_location(bock.get_actor_location() + unreal.Vector(tc.x - te.x - be.x - 40 - bc.x, tc.y - bc.y + 30, 0), False, False)
boden(bock, basis.z)
gestell = setze(GESTELL, "Gestell", basis)
gc, ge = gestell.get_actor_bounds(False)
gestell.set_actor_location(gestell.get_actor_location() + unreal.Vector(tc.x - gc.x + 40, tc.y - te.y - ge.y - 70 - gc.y, 0), False, False)
boden(gestell, basis.z)
# Fell flach legen: die Drehung mit der kleinsten Höhe nehmen
fell = setze(FELL, "Fell", basis)
beste = None
for r in (unreal.Rotator(), unreal.Rotator(pitch=90), unreal.Rotator(roll=90)):
    fell.set_actor_rotation(r, False)
    h = fell.get_actor_bounds(False)[1].z
    if beste is None or h < beste[0]:
        beste = (h, r)
fell.set_actor_rotation(unreal.Rotator(pitch=beste[1].pitch, yaw=25, roll=beste[1].roll), False)
fc, fe = fell.get_actor_bounds(False)
fell.set_actor_location(fell.get_actor_location() + unreal.Vector(tc.x + te.x * 0.25 - fc.x, tc.y - fc.y, 0), False, False)
boden(fell, tc.z + te.z)

# Kamera schräg von vorn-rechts auf die ganze Gruppe
teile = [tisch, bock, gestell, fell]
mitte = unreal.Vector(0, 0, 0)
for a in teile:
    mitte += a.get_actor_bounds(False)[0]
mitte = mitte / len(teile)
radius = max((a.get_actor_bounds(False)[0] - mitte).length() + a.get_actor_bounds(False)[1].length() for a in teile)
n, d = math.radians(22), math.radians(30)
dist = radius / math.sin(math.radians(29)) * 0.95
pos = mitte + unreal.Vector(dist * math.cos(n) * math.sin(d), dist * math.cos(n) * math.cos(d), dist * math.sin(n))
v = mitte - pos
rot = unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(v.z, math.hypot(v.x, v.y))), yaw=math.degrees(math.atan2(v.y, v.x)))

st = {"t": 0.0, "phase": "kamera"}
alt_cb = getattr(builtins, "_ash_probe", None)
if alt_cb:
    unreal.unregister_slate_post_tick_callback(alt_cb)


def takt(dt):
    st["t"] += dt
    if st["phase"] == "kamera":
        ues.set_level_viewport_camera_info(pos, rot)
        st["phase"], st["t"] = "bild", 0.0
    elif st["phase"] == "bild" and st["t"] > 3.0:   # Texturen streamen lassen
        unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "schneiderbank_probe.png")
        st["phase"], st["t"] = "fertig", 0.0
    elif st["phase"] == "fertig" and st["t"] > 2.0:
        unreal.unregister_slate_post_tick_callback(builtins._ash_probe)
        builtins._ash_probe = None
        unreal.log_warning("ASH-PROBE fertig")


builtins._ash_probe = unreal.register_slate_post_tick_callback(takt)
print("ASH-PROBE gestartet", mitte, radius)
