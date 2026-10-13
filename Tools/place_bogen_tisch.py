# Testgelände: Bogen-Tisch (13.10., Muster place_test_tisch.py) im Ausrüstungsraum von L_AshTests – ein normaler Tisch (S_TableWooden) mit echten ESRPG-
# Gegenständen (BP_Item) darauf, Physik aus: sie liegen einfach da, wie im alten Projekt (S7even 09.10.). Aufgehobenes ist weg
# bis zum nächsten Play-Start (jeder Start setzt die Karte zurück). Weitere Tische: Tisch hinstellen, BP_Item aus
# EasySurvivalRPG/Blueprints/InteractionObjects/Items daraufziehen, im Detail-Fenster ItemHandle (Zeile aus DT_Items) und
# Amount setzen, „Simulate Physics“ aus. Wiederholbar (ersetzt den Beispieltisch).
# Aufruf: ue_remote.py G:/Game/Tools/place_test_tisch.py --timeout 120   (Editor offen, L_AshTests geladen, kein Play)
import unreal

TAG = "ASH-TESTTISCH"
TABLE = "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Geometry/Props/Furniture/Tables/S_TableWooden"
ITEM = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items"
ROWS = ["Weapon_Bow", "Ash_Bow_Hunter", "Ash_Bow_Long", "Ash_Bow_Legend", "Ammo_Arrow"]   # alle Ash-Bögen + Pfeile (S7even 13.10.)
POS, YAW, SPACING = unreal.Vector(300, 2400, 0), 90.0, 55.0
LABEL = "Ash_Test_Tisch_Boegen"
AMOUNT = {"Ammo_Arrow": 50}
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
cls = unreal.load_asset(ITEM).generated_class()
for a in eas.get_all_level_actors():
    near_item = a.get_class() == cls and (a.get_actor_location() - POS).length() < 300
    if a.get_actor_label() == LABEL or a.get_actor_label().startswith(LABEL + "_") or near_item:
        eas.destroy_actor(a)
mesh = unreal.load_asset(TABLE)
top = mesh.get_bounding_box().max.z
t = eas.spawn_actor_from_class(unreal.StaticMeshActor, POS, unreal.Rotator(roll=0, pitch=0, yaw=YAW))
t.static_mesh_component.set_static_mesh(mesh)
t.set_actor_label(LABEL)
t.set_folder_path("Testgelaende")
dt = unreal.load_asset(DT)
fwd = t.get_actor_right_vector()            # Längsachse des Tisches (Modell-Y)
for i, row in enumerate(ROWS):
    p = POS + fwd * ((i - (len(ROWS) - 1) / 2) * SPACING) + unreal.Vector(0, 0, top + 30)
    it = eas.spawn_actor_from_class(cls, p, unreal.Rotator(roll=0, pitch=0, yaw=YAW))
    h = unreal.DataTableRowHandle(); h.data_table = dt; h.row_name = row
    it.set_editor_property("ItemHandle", h)
    it.set_editor_property("Amount", AMOUNT.get(row, 1))
    it.set_editor_property("SimulatePhysics", False)
    # Unterkante des Modells auf die Platte (nicht Actor-Grenzen: die Interaktionskugel von BP_Item ist ~1,3 m groß)
    sm = [c for c in it.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh][0]
    o, e, _r = unreal.SystemLibrary.get_component_bounds(sm)
    it.set_actor_location(p - unreal.Vector(0, 0, (o.z - e.z) - (POS.z + top)), False, False)
    it.set_actor_label(f"{LABEL}_{row}")
    it.set_folder_path("Testgelaende")
    o, e, _r = unreal.SystemLibrary.get_component_bounds(sm)
    print(f"{TAG} {row}: Unterkante {o.z - e.z - POS.z:.1f} cm (Platte {top:.1f}), Modell "
          f"{[c.static_mesh.get_name() for c in it.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]}")
print(f"{TAG} Karte gespeichert {les.save_current_level()}")
