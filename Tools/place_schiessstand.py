# Testgelände: Schießstand (S7even 19.10.: „baue eine Art Schießstand auf der Map, mit allen Bögen und den Pfeilen laut Rezeptbuch“)
# Muster place_bogen_tisch.py: normaler Tisch (S_TableWooden) mit echten ESRPG-Gegenständen (BP_Item, Physik aus) – alle vier Bögen und
# die vier Pfeilarten aus dem Rezeptbuch (DT_Blueprints: Feuerstein-, Holz-, Eisen-, Stahlpfeil), je 50. Modelle kommen aus DT_Items
# (Bögen SM_AshHunterBow/SM_AshLongbow/SM_AshLegendBow/Quixel-Grundbogen, Pfeile SM_AshArrow*). Ziele: Scheiben aus Grundformen
# (Zylinder als Scheibe, Würfel als Ständer – keine neuen Dateien) auf 10/20/30 m in Schussrichtung, dazu Schilder.
# Der Platz wird aus KANDIDATEN gewählt: erster, in dessen Rechteck (Tisch bis 32 m) kein Actor steht (Boden/Himmel/Licht ausgenommen).
# Wiederholbar (ersetzt alles mit LABEL-Präfix). Aufruf: ue_remote.py "G:/Game/Tools/place_schiessstand.py [--speichern]" (L_AshTests, kein Play)
import sys

import unreal

TAG = "ASH-SCHIESSSTAND"
TABLE = "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Geometry/Props/Furniture/Tables/S_TableWooden"
ITEM = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items"
ROWS = ["Weapon_Bow", "Ash_Bow_Hunter", "Ash_Bow_Long", "Ash_Bow_Legend", "Ammo_Arrow", "Ammo_Arrow_Wood", "Ammo_Arrow_Iron", "Ammo_Arrow_Steel"]
AMOUNT = {"Ammo_Arrow": 50, "Ammo_Arrow_Wood": 50, "Ammo_Arrow_Iron": 50, "Ammo_Arrow_Steel": 50}
SPACING = 40.0
ZIELE = (1000.0, 2000.0, 3000.0)        # cm vor dem Tisch
LABEL = "Ash_Schiessstand"
# Kandidaten (Tisch-Mitte, Schussrichtung als Gier): südlich der Räume (y < -3900), östlich (x > 7000), nördlich (y > 3900)
# Boden außerhalb der Räume (19.10. im 10-m-Raster abgetastet): Landschaft im Westen (mit Wald), Wolfsfeld (x 7000–10000, y 2000–6000) und
# der Weg von der Klima-Tür (x 5950, y 0) nach Osten zur Kampfecke (ab x 11000) -> Stand auf diesem Weg, Schussrichtung Osten (+x)
KANDIDATEN = [(unreal.Vector(6900, 0, 0), 0.0), (unreal.Vector(6900, 300, 0), 0.0), (unreal.Vector(6900, -300, 0), 0.0)]
AUSNAHMEN = ("Landscape", "SkyAtmosphere", "SkyLight", "DirectionalLight", "ExponentialHeightFog", "VolumetricCloud", "PostProcessVolume",
             "WorldDataLayers", "WorldPartitionMiniMap", "NavMeshBoundsVolume", "RecastNavMesh", "AbstractNavData", "Brush", "WorldSettings",
             "InstancedFoliageActor")

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
alle = eas.get_all_level_actors()
for a in alle:
    if a.get_actor_label().startswith(LABEL):
        eas.destroy_actor(a)
alle = [a for a in eas.get_all_level_actors() if not a.get_actor_label().startswith(LABEL)]


def rechteck(pos, gier):
    # Schussrichtungen sind achsengerade: Rechteck in Welt-Koordinaten (400 cm hinter dem Tisch bis 300 cm hinter dem letzten Ziel, 5 m breit)
    fwd = unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0, pitch=0, yaw=gier))
    a, b = pos - fwd * 400, pos + fwd * (ZIELE[-1] + 300)
    quer = unreal.Vector(abs(fwd.y), abs(fwd.x), 0) * 500
    return (min(a.x, b.x) - quer.x, max(a.x, b.x) + quer.x, min(a.y, b.y) - quer.y, max(a.y, b.y) + quer.y)


def boden_hoehe(pos):
    # Muster build_bandit_camp.py: Sicht-Kanal, erster Vektor im Ergebnis = Trefferpunkt; kein Treffer -> None
    r = unreal.SystemLibrary.line_trace_single(unreal.EditorLevelLibrary.get_editor_world(), pos + unreal.Vector(0, 0, 2000), pos - unreal.Vector(0, 0, 3000),
                                               unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
    loc = next((v for v in r.to_tuple() if isinstance(v, unreal.Vector)), None) if r else None
    return loc.z if loc else None


def frei(pos, gier):
    x0, x1, y0, y1 = rechteck(pos, gier)
    stoerer = []
    for a in alle:
        n = a.get_class().get_name()
        if any(k in n for k in AUSNAHMEN):
            continue
        o, e = a.get_actor_bounds(False)
        if e.x > 20000 or e.y > 20000 or e.z < 40:      # Boden-Platten, Wege, Volumen über die ganze Karte
            continue
        if o.x + e.x > x0 and o.x - e.x < x1 and o.y + e.y > y0 and o.y - e.y < y1 and o.z - e.z < 600:
            stoerer.append(a.get_actor_label())
    for ende in (unreal.Vector(x0, y0, 0), unreal.Vector(x1, y1, 0), pos):
        if boden_hoehe(unreal.Vector(ende.x, ende.y, pos.z)) is None:
            stoerer.append("kein Boden")
            break
    return stoerer


wahl = None
for pos, gier in KANDIDATEN:
    s = frei(pos, gier)
    print(f"{TAG} Kandidat {[round(v) for v in (pos.x, pos.y)]} Richtung {gier:.0f}°: {'frei' if not s else 'belegt: ' + ', '.join(s[:6])}")
    if not s and wahl is None:
        wahl = (pos, gier)
if not wahl:
    raise RuntimeError(f"{TAG}: kein freier Platz – KANDIDATEN anpassen")
POS, GIER = wahl
POS = unreal.Vector(POS.x, POS.y, boden_hoehe(POS))
fwd = unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0, pitch=0, yaw=GIER))
# Tisch quer zur Schussrichtung, Gegenstände nebeneinander
mesh = unreal.load_asset(TABLE)
top = mesh.get_bounding_box().max.z
t = eas.spawn_actor_from_class(unreal.StaticMeshActor, POS, unreal.Rotator(roll=0, pitch=0, yaw=GIER))
t.static_mesh_component.set_static_mesh(mesh)
t.set_actor_label(LABEL + "_Tisch")
t.set_folder_path("Testgelaende/Schiessstand")
laengs = t.get_actor_right_vector()
if abs(laengs.dot(fwd)) > 0.5:          # Längsachse des Tisches soll quer zur Schussrichtung liegen
    t.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=GIER + 90.0), False)
    laengs = t.get_actor_right_vector()
dt = unreal.load_asset(DT)
cls = unreal.load_asset(ITEM).generated_class()
for i, row in enumerate(ROWS):
    p = POS + laengs * ((i - (len(ROWS) - 1) / 2) * SPACING) + unreal.Vector(0, 0, top + 30)
    it = eas.spawn_actor_from_class(cls, p, unreal.Rotator(roll=0, pitch=0, yaw=GIER + 90.0))
    h = unreal.DataTableRowHandle()
    h.data_table = dt
    h.row_name = row
    it.set_editor_property("ItemHandle", h)
    it.set_editor_property("Amount", AMOUNT.get(row, 1))
    it.set_editor_property("SimulatePhysics", False)
    it.rerun_construction_scripts() if hasattr(it, "rerun_construction_scripts") else None
    sm = [c for c in it.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]
    if sm:
        o, e, _r = unreal.SystemLibrary.get_component_bounds(sm[0])
        it.set_actor_location(p - unreal.Vector(0, 0, (o.z - e.z) - (POS.z + top)), False, False)
    it.set_actor_label(f"{LABEL}_{row}")
    it.set_folder_path("Testgelaende/Schiessstand")
    print(f"{TAG} {row} x{AMOUNT.get(row, 1)}: Modell {[c.static_mesh.get_name() for c in sm]}")
# Ziele: Scheibe (Zylinder, flach, zur Schussrichtung gedreht) auf Ständer (Würfel), Schild mit Entfernung
zyl, wuerfel = unreal.load_asset("/Engine/BasicShapes/Cylinder"), unreal.load_asset("/Engine/BasicShapes/Cube")
for d in ZIELE:
    ort = POS + fwd * d
    st_ = eas.spawn_actor_from_class(unreal.StaticMeshActor, ort + unreal.Vector(0, 0, 50), unreal.Rotator(roll=0, pitch=0, yaw=GIER))
    st_.static_mesh_component.set_static_mesh(wuerfel)
    st_.set_actor_scale3d(unreal.Vector(0.2, 0.2, 1.0))
    st_.set_actor_label(f"{LABEL}_Staender_{int(d / 100)}m")
    st_.set_folder_path("Testgelaende/Schiessstand")
    sch = eas.spawn_actor_from_class(unreal.StaticMeshActor, ort + unreal.Vector(0, 0, 150), unreal.Rotator(roll=0, pitch=90.0, yaw=GIER))
    sch.static_mesh_component.set_static_mesh(zyl)
    sch.set_actor_scale3d(unreal.Vector(1.2, 1.2, 0.15))     # 120 cm Durchmesser, 15 cm dick
    sch.set_actor_label(f"{LABEL}_Scheibe_{int(d / 100)}m")
    sch.set_folder_path("Testgelaende/Schiessstand")
    txt = eas.spawn_actor_from_class(unreal.TextRenderActor, ort + unreal.Vector(0, 0, 240) - fwd * 10, unreal.Rotator(roll=0, pitch=0, yaw=GIER + 180.0))
    txt.text_render.set_editor_property("text", f"{int(d / 100)} m")
    txt.text_render.set_editor_property("world_size", 60.0)
    txt.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    txt.set_actor_label(f"{LABEL}_Schild_{int(d / 100)}m")
    txt.set_folder_path("Testgelaende/Schiessstand")
print(f"{TAG} aufgebaut bei {[round(v) for v in (POS.x, POS.y, POS.z)]}, Schussrichtung {GIER:.0f}°, Ziele {[int(z / 100) for z in ZIELE]} m")
if "--speichern" in sys.argv:
    print(f"{TAG} Karte gespeichert {les.save_current_level()}")
