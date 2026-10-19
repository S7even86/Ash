# Testgelände: Schießstand (S7even 19.10.: „baue eine Art Schießstand auf der Map, mit allen Bögen und den Pfeilen laut Rezeptbuch“;
# danach: „setze den Schießstand in Raum Schlafen und pack die Betten woanders hin – die Bögen und Pfeile liegen nicht sauber auf dem Tisch“).
# Raum Schlafen (x -1100..2000, y -3900..-1800; Betten usw. sind nach Später 3 umgezogen): drei normale Tische (S_TableWooden, 2 m x 75 cm)
# am Westende quer zur Schussrichtung (Osten), darauf echte ESRPG-Gegenstände (BP_Item, Physik aus): je Tisch zwei Bögen der Länge nach
# nebeneinander, auf dem dritten die vier Pfeilarten aus dem Rezeptbuch (je 50). Jeder Gegenstand wird nach seinen Modell-Grenzen mittig
# auf seinen Platz und mit der Unterkante auf die Platte gelegt (vorher lagen vier Bögen übereinander auf einem Tisch). Ziele: Scheiben aus
# Grundformen auf 10/20/27 m (Raum 31 m lang), Schilder. Wiederholbar (ersetzt alles mit LABEL-Präfix).
# Aufruf: ue_remote.py "G:/Game/Tools/place_schiessstand.py [--speichern]"  (L_AshTests geladen, kein Play)
import sys

import unreal

TAG = "ASH-SCHIESSSTAND"
TABLE = "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Geometry/Props/Furniture/Tables/S_TableWooden"
ITEM = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items"
LABEL = "Ash_Schiessstand"
POS, GIER = unreal.Vector(-800, -2850, 0), 0.0        # Mitte der Tischreihe, Schussrichtung Osten (+x)
ZIELE = (1000.0, 2000.0, 2700.0)                       # cm vor den Tischen
TISCH_ABSTAND = 210.0                                  # Tische 2 m lang, nebeneinander quer zur Schussrichtung
# je Tisch (Versatz der Tischmitte entlang der Reihe): [(DT_Items-Zeile, Menge, Versatz quer über die Tischtiefe in cm)]
TISCHE = [(-TISCH_ABSTAND, [("Weapon_Bow", 1, -17.0), ("Ash_Bow_Hunter", 1, 17.0)]),
          (0.0, [("Ash_Bow_Long", 1, -17.0), ("Ash_Bow_Legend", 1, 17.0)]),
          (TISCH_ABSTAND, [("Ammo_Arrow", 50, -27.0), ("Ammo_Arrow_Wood", 50, -9.0), ("Ammo_Arrow_Iron", 50, 9.0), ("Ammo_Arrow_Steel", 50, 27.0)])]

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith(LABEL):
        eas.destroy_actor(a)


def boden_hoehe(pos):
    # Muster build_bandit_camp.py: Sicht-Kanal, erster Vektor im Ergebnis = Trefferpunkt; kein Treffer -> None
    r = unreal.SystemLibrary.line_trace_single(unreal.EditorLevelLibrary.get_editor_world(), pos + unreal.Vector(0, 0, 2000), pos - unreal.Vector(0, 0, 3000),
                                               unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
    loc = next((v for v in r.to_tuple() if isinstance(v, unreal.Vector)), None) if r else None
    return loc.z if loc else None


boden = boden_hoehe(POS)
if boden is None:
    raise RuntimeError(f"{TAG}: kein Boden bei {POS}")
POS = unreal.Vector(POS.x, POS.y, boden)
dreh = unreal.Rotator(roll=0, pitch=0, yaw=GIER)
fwd, quer = unreal.MathLibrary.get_forward_vector(dreh), unreal.MathLibrary.get_right_vector(dreh)
mesh = unreal.load_asset(TABLE)
platte = mesh.get_bounding_box().max.z
dt = unreal.load_asset(DT)
cls = unreal.load_asset(ITEM).generated_class()
for ti, (versatz, belegung) in enumerate(TISCHE):
    mitte = POS + quer * versatz
    t = eas.spawn_actor_from_class(unreal.StaticMeshActor, mitte, unreal.Rotator(roll=0, pitch=0, yaw=GIER))   # Modell-Y (2 m) quer zur Schussrichtung
    t.static_mesh_component.set_static_mesh(mesh)
    t.set_actor_label(f"{LABEL}_Tisch_{ti + 1}")
    t.set_folder_path("Testgelaende/Schiessstand")
    for row, menge, tief in belegung:
        it = eas.spawn_actor_from_class(cls, mitte + unreal.Vector(0, 0, platte + 30), unreal.Rotator(roll=0, pitch=0, yaw=GIER + 90.0))   # der Länge nach
        h = unreal.DataTableRowHandle()
        h.data_table = dt
        h.row_name = row
        it.set_editor_property("ItemHandle", h)
        it.set_editor_property("Amount", menge)
        it.set_editor_property("SimulatePhysics", False)
        if hasattr(it, "rerun_construction_scripts"):
            it.rerun_construction_scripts()
        sm = [c for c in it.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]
        if sm:
            # Modell-Grenzen mittig auf den Platz (quer über die Tischtiefe) und Unterkante auf die Platte
            o, e, _r = unreal.SystemLibrary.get_component_bounds(sm[0])
            ziel = mitte + fwd * tief
            it.set_actor_location(it.get_actor_location() + unreal.Vector(ziel.x - o.x, ziel.y - o.y, (POS.z + platte) - (o.z - e.z)), False, False)
        it.set_actor_label(f"{LABEL}_{row}")
        it.set_folder_path("Testgelaende/Schiessstand")
        o, e, _r = unreal.SystemLibrary.get_component_bounds(sm[0]) if sm else (unreal.Vector(), unreal.Vector(), 0)
        print(f"{TAG} Tisch {ti + 1}: {row} x{menge} ({sm[0].static_mesh.get_name() if sm else '-'}), Mitte {[round(c) for c in (o.x, o.y)]}, "
              f"Länge {round(2 * max(e.x, e.y))} cm, Unterkante {o.z - e.z - POS.z:.1f} (Platte {platte:.1f})")
# Ziele: Scheibe (Zylinder, flach, zur Schussrichtung gedreht) auf Ständer (Würfel), Schild mit Entfernung
zyl, wuerfel = unreal.load_asset("/Engine/BasicShapes/Cylinder"), unreal.load_asset("/Engine/BasicShapes/Cube")
for d in ZIELE:
    ort = POS + fwd * d
    st_ = eas.spawn_actor_from_class(unreal.StaticMeshActor, ort + unreal.Vector(0, 0, 50), dreh)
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
print(f"{TAG} aufgebaut im Raum Schlafen bei {[round(v) for v in (POS.x, POS.y, POS.z)]}, Schussrichtung {GIER:.0f}°, Ziele {[int(z / 100) for z in ZIELE]} m")
if "--speichern" in sys.argv:
    print(f"{TAG} Karte gespeichert {les.save_current_level()}")
