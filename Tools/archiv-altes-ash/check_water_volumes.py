"""Prüfung der Wasser-Paare ohne Play (Plan docs/superpowers/plans/2026-10-04-wasser.md, Spec §8.1).
Zu jedem BP_AshWaterVolume `AshWater_<X>` gehört genau ein Physics Volume `AshWater_<X>_PV` (Tag AshWater, Water Volume an,
nicht räumlich geladen, gleiche Priority, gleiche Lage und Grundfläche). Am Fluss zusätzlich: keine Lücke entlang der
sichtbaren Spline, Oberkante = Wasserspiegel, nicht breiter als das sichtbare Wasser.
Aufruf: ue_remote.py "G:/Game/Tools/check_water_volumes.py [Karte] [von_m bis_m]" --project Ash   (Karte muss offen sein)"""
import sys
import unreal

# Das Physics Volume endet 12 cm unter dem Spiegel (Schwimmlage, 05.10.; kurz auch 20 cm); vorher gebaute Gewässer enden am Spiegel.
SINKS = (0.0, 12.0, 20.0)

TAG = "ASH-WATERVOL"
MAP = sys.argv[1] if len(sys.argv) > 1 else "/Game/Ash/Dev/Maps/L_AshTests_V2"
RANGE = (float(sys.argv[2]) * 100.0, float(sys.argv[3]) * 100.0) if len(sys.argv) > 3 else None
MAX_WIDTH = 2000.0
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte offen: {world.get_path_name()}")
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
errs = []


def err(text):
    errs.append(text)
    print(f"{TAG} FEHLER {text}")


bps = [a for a in acts if a.get_class().get_name() == "BP_AshWaterVolume_C"]
all_pvs = [a for a in acts if isinstance(a, unreal.PhysicsVolume) and a.actor_has_tag("AshWater")]
pvs = {a.get_actor_label(): a for a in all_pvs}
print(f"{TAG} {MAP.split('/')[-1]}: {len(bps)} BP_AshWaterVolume, {len(all_pvs)} Physics Volumes mit Tag AshWater")
if not bps and not all_pvs:
    err("kein Wasser auf der Karte")
for b in bps:
    label = b.get_actor_label()
    pv = pvs.pop(label + "_PV", None)
    if pv is None:
        err(f"{label}: kein Physics Volume {label}_PV")
        continue
    bo, be = b.get_actor_bounds(False)
    po, pe = pv.get_actor_bounds(False)
    top = po.z + pe.z
    pitch = abs(pv.get_actor_rotation().pitch)
    if pitch > 5.0:
        # stark geneigter Abschnitt (Stromschnelle, Brushify-Tal 05.10.): Welt-Bounds von flacher Fläche und dickem Quader
        # unterscheiden sich um Tiefe * sin(Neigung) -> stattdessen: Fläche sitzt auf der Mitte der Volume-Oberseite (+ Absenkung)
        up = unreal.MathLibrary.get_up_vector(pv.get_actor_rotation())
        c = pv.get_actor_location() + up * (100.0 * pv.get_actor_scale3d().z)
        off = min((b.get_actor_location() - (c + up * k)).length() for k in SINKS)
        if off > 30.0:
            err(f"{label}: Fläche liegt {off:.0f} cm neben der Mitte der Volume-Oberseite (geneigt {pitch:.0f} Grad)")
    elif abs(bo.x - po.x) > 30.0 or abs(bo.y - po.y) > 30.0 or abs(be.x - pe.x) > 30.0 or abs(be.y - pe.y) > 30.0:
        err(f"{label}: Blueprint und Volume liegen auseinander (Mitte {abs(bo.x - po.x):.0f}/{abs(bo.y - po.y):.0f} cm, "
            f"Größe {abs(be.x - pe.x) * 2:.0f}/{abs(be.y - pe.y) * 2:.0f} cm)")
    if b.get_actor_rotation().pitch == 0.0 and min(abs(b.get_actor_location().z - top - k) for k in SINKS) > 5.0:
        err(f"{label}: Fläche {b.get_actor_location().z - top:+.0f} cm zur Oberkante des Volumes (erlaubt {SINKS})")
for rest in sorted(pvs):
    err(f"{rest}: Physics Volume ohne Blueprint")
# Teich: das Wasser-Blueprint liegt auf der Höhe der sichtbaren Teichfläche (Ash_Teich, Actor-Höhe = Fläche)
pond_vis = next((a for a in acts if a.get_actor_label() == "Ash_Teich"), None)
pond_bp = next((b for b in bps if b.get_actor_label() == "AshWater_Teich"), None)
if pond_vis is not None:
    if pond_bp is None:
        err("Ash_Teich ohne AshWater_Teich")
    elif abs(pond_bp.get_actor_location().z - pond_vis.get_actor_location().z) > 2.0:
        err(f"AshWater_Teich liegt {pond_bp.get_actor_location().z - pond_vis.get_actor_location().z:+.0f} cm zur sichtbaren Teichfläche")
not_loaded = []
_descs = {}


def unloaded_pp():
    if "l" not in _descs:
        try:
            _descs["l"] = {str(d.get_editor_property("label")) for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs()}
        except Exception as e:
            print(f"{TAG} World-Partition-Einträge nicht lesbar: {e}")
            _descs["l"] = set()
    return _descs["l"]


# Unterwasser-Optik: im Tal hat jedes Paar ein PostProcessVolume <Label>_PP an derselben Stelle (Testbecken: ohne)
pps = {a.get_actor_label(): a for a in acts if isinstance(a, unreal.PostProcessVolume) and a.get_actor_label().startswith("AshWater_")}
if pps:      # nur alte Gewässer haben noch _PP-Volumes (seit 05.10. hängt das Unterwasser-Bild an der Kamera)
    for pv in all_pvs:
        pp = pps.pop(pv.get_actor_label()[:-3] + "_PP", None)
        if pp is None:
            # die _PP-Volumes sind räumlich geladen: liegt die Zelle im Editor nicht geladen vor, zählt der Eintrag der World Partition
            if pv.get_actor_label()[:-3] + "_PP" in unloaded_pp():
                not_loaded.append(pv.get_actor_label()[:-3])
            else:
                err(f"{pv.get_actor_label()[:-3]}: kein PostProcessVolume _PP")
        elif (pp.get_actor_location() - pv.get_actor_location()).length() > 5.0 or (pp.get_actor_scale3d() - pv.get_actor_scale3d()).length() > 0.01:
            err(f"{pp.get_actor_label()}: liegt nicht deckungsgleich auf dem Physics Volume")
    if not_loaded:
        print(f"{TAG} {len(not_loaded)} PostProcessVolumes nicht geladen (Zelle im Editor entladen), aber in der Karte vorhanden – Lage ungeprüft: {sorted(not_loaded)[0]} … {sorted(not_loaded)[-1]}")
    for rest in sorted(pps):
        err(f"{rest}: PostProcessVolume ohne Physics Volume")
for pv in all_pvs:
    if not pv.get_editor_property("water_volume"):
        err(f"{pv.get_actor_label()}: Water Volume aus")
    if pv.get_editor_property("is_spatially_loaded"):
        err(f"{pv.get_actor_label()}: räumlich geladen (muss immer geladen sein)")
prios = sorted({pv.get_editor_property("priority") for pv in all_pvs})
if len(prios) > 1:
    err(f"unterschiedliche Priority {prios}")


# ---------------------------------------------------------------- Fluss: Lücken, Oberkante, Breite
def top_z_at(pv, p):
    """Höhe der Oberseite des (evtl. geneigten) Quaders senkrecht über/unter dem Punkt p."""
    t = pv.get_actor_transform()
    up = unreal.MathLibrary.get_up_vector(pv.get_actor_rotation())
    half_h = 100.0 * pv.get_actor_scale3d().z                    # Pinsel 200 cm hoch
    c = pv.get_actor_location() + up * half_h                    # Mittelpunkt der Oberseite
    if abs(up.z) < 1e-4:
        return c.z
    return c.z - (up.x * (p.x - c.x) + up.y * (p.y - c.y)) / up.z


def inside(pv, p):
    """Punkt im (gedrehten, skalierten) Quader? Pinsel = Würfel 200 cm um den Ursprung."""
    l = unreal.MathLibrary.inverse_transform_location(pv.get_actor_transform(), p)
    return abs(l.x) <= 100.0 and abs(l.y) <= 100.0 and abs(l.z) <= 100.0


river_pvs = [pv for pv in all_pvs if pv.get_actor_label().startswith("AshWater_Fluss_")]
river = next((a for a in acts if a.get_actor_label() == "Ash_Fluss"), None)
if river_pvs and river is None:
    err("Fluss-Volumes vorhanden, aber kein Ash_Fluss")
if river_pvs and river is not None:
    sp = river.get_water_spline()
    length = sp.get_spline_length()
    s0, s1 = RANGE if RANGE else (0.0, length)
    s, gaps, tops = s0, 0, 0
    while s <= min(s1, length):
        p = sp.get_location_at_distance_along_spline(s, unreal.SplineCoordinateSpace.WORLD)
        probe = unreal.Vector(p.x, p.y, p.z - 50.0)
        hits = [pv for pv in river_pvs if inside(pv, probe)]
        if not hits:
            gaps += 1
            if gaps <= 8:
                err(f"Lücke bei {s / 100:.0f} m der Flusslinie")
        else:
            top = max(top_z_at(pv, p) for pv in hits)
            # an Stromschnellen (Gefälle > 15 % bzw. > 5 %, Brushify-Tal 05.10.) folgt ein gerader Quader dem gekrümmten Spiegel nur auf ~20 bzw. 8 cm
            dz = sp.get_direction_at_distance_along_spline(s, unreal.SplineCoordinateSpace.WORLD).z
            tol = 20.0 if abs(dz) > 0.15 else 8.0 if abs(dz) > 0.05 else 2.0
            if min(abs(top + k - p.z) for k in SINKS) > tol:
                tops += 1
                if tops <= 8:
                    err(f"Oberkante {top - p.z:+.1f} cm zum Wasserspiegel bei {s / 100:.0f} m")
        s += 200.0
    if gaps > 8 or tops > 8:
        err(f"insgesamt {gaps} Lücken, {tops} Abweichungen der Oberkante")
    for pv in river_pvs:
        w = 200.0 * pv.get_actor_scale3d().y
        if w > MAX_WIDTH + 1.0:
            err(f"{pv.get_actor_label()}: {w / 100:.1f} m breit (höchstens {MAX_WIDTH / 100:.0f} m)")
    print(f"{TAG} Fluss: {len(river_pvs)} Volumes, geprüft {s0 / 100:.0f}..{min(s1, length) / 100:.0f} m von {length / 100:.0f} m")

print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
