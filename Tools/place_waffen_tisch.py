# Testgelände: Waffen-Tische (13.10., Muster place_bogen_tisch.py) im Ausrüstungsraum von L_AshTests – alle Hand-Gegenstände nach
# Halterungs-Art sortiert (Liste ART in bewegung_setup.py): ein Tisch „Hüfte“, ein Tisch „Rücken“, je Gruppe ein Schild.
# Gegenstände liegen quer, Physik aus; Tischlänge/-tiefe passt sich an. Wiederholbar (ersetzt beide Tische).
# Aufruf: ue_remote.py G:/Game/Tools/place_waffen_tisch.py --timeout 120   (Editor offen, L_AshTests geladen, kein Play)
import unreal

TAG = "ASH-WAFFENTISCH"
TABLE = "/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Geometry/Props/Furniture/Tables/S_TableWooden"
ITEM = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items"
LABEL = "Ash_Test_Tisch_Waffen"
TISCHE = [   # (Name, Mitte, Gruppen)
    ("Hüfte", unreal.Vector(1000, 2050, 0), [
        ("Schwert", ["Weapon_Sword"]),
        ("Messer", ["Ash_Knife", "Ash_Knife_Copper", "Ash_Knife_Iron", "Ash_Knife_Steel", "Tool_SharpStone"]),
        ("Beile", ["Tool_StoneHatchet", "Tool_MetalHatchet", "Tool_CopperHatchet", "Tool_SteelHatchet"]),
        ("Spitzhacken", ["Tool_StonePickaxe", "Tool_MetalPickaxe", "Tool_CopperPickaxe", "Tool_SteelPickaxe"]),
        ("Hämmer", ["Tool_Mallet", "Tool_CopperHammer", "Tool_IronHammer", "Tool_SteelHammer"]),
        ("Fackel (nie am Körper)", ["Weapon_Torch"])]),
    ("Rücken", unreal.Vector(1000, 2700, 0), [
        ("Bögen", ["Weapon_Bow", "Ash_Bow_Hunter", "Ash_Bow_Long", "Ash_Bow_Legend"]),
        ("Speer", ["Weapon_WoodenSpear"]),
        ("Kampfaxt", ["Weapon_Metal_Axe"]),
        ("Schaufeln", ["Tool_StoneShovel", "Tool_Shovel", "Tool_SteelShovel"]),
        ("Feldhacken", ["Tool_CopperHoe", "Tool_IronHoe", "Tool_SteelHoe"])]),
]
GAP, GROUP_GAP, RAND = 10.0, 45.0, 20.0   # Stellknöpfe, cm

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
schild = None
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith(LABEL):
        eas.destroy_actor(a)
    elif a.get_actor_label() == "Ash_Test_Schild_Raum_Ausruestung":
        schild = a
cls = unreal.load_asset(ITEM).generated_class()
dt = unreal.load_asset(DT)
mesh = unreal.load_asset(TABLE)
bb = mesh.get_bounding_box()
top, len0, dep0 = bb.max.z, bb.max.y - bb.min.y, bb.max.x - bb.min.x
# Schrift wie das Raumschild; Drehung +90° gegen das Raumschild = lesbar von −Y (Kontrollbild 13.10.: −90° war spiegelverkehrt)
src = schild.text_render if schild else None
text_yaw = (schild.get_actor_rotation().yaw if schild else 0.0) + 90.0


def masse(it):
    sm = [c for c in it.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]
    if not sm:
        return None, None
    o, e, _r = unreal.SystemLibrary.get_component_bounds(sm[0])
    return o, e


def schild_setzen(text, pos, groesse):
    s = eas.spawn_actor_from_class(unreal.TextRenderActor, pos, unreal.Rotator(roll=0, pitch=0, yaw=text_yaw))
    c = s.text_render
    if src:
        for p in ("text_render_color", "text_material", "font"):
            c.set_editor_property(p, src.get_editor_property(p))
    c.set_editor_property("text", text)
    c.set_editor_property("world_size", groesse)
    c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    s.set_actor_label(f"{LABEL}_Schild_{text}")
    s.set_folder_path("Testgelaende")


for name, mitte, gruppen in TISCHE:
    # 1) Gegenstände erzeugen, flach legen (längste Seite waagerecht) und quer zum Tisch (längste Seite entlang Y) drehen
    stuecke = []
    for g, rows in gruppen:
        for row in rows:
            it = eas.spawn_actor_from_class(cls, mitte + unreal.Vector(0, 0, 500), unreal.Rotator())
            h = unreal.DataTableRowHandle(); h.data_table = dt; h.row_name = row
            it.set_editor_property("ItemHandle", h)
            it.set_editor_property("Amount", 1)
            it.set_editor_property("SimulatePhysics", False)
            it.set_actor_label(f"{LABEL}_{row}")
            it.set_folder_path("Testgelaende")
            o, e = masse(it)
            if o is None:
                print(f"{TAG} FEHLT Modell: {row}")
                continue
            if e.z > max(e.x, e.y):   # steht aufrecht -> hinlegen
                it.add_actor_world_rotation(unreal.Rotator(roll=0, pitch=90, yaw=0), False, False)
                o, e = masse(it)
            if e.x > e.y:             # liegt längs -> quer drehen
                it.add_actor_world_rotation(unreal.Rotator(roll=0, pitch=0, yaw=90), False, False)
                o, e = masse(it)
            stuecke.append((g, row, it, e))
    # 2) Länge: Breiten (X) + Abstände; Tiefe: längstes Stück (Y)
    laenge = sum(2 * e.x for _g, _r, _i, e in stuecke) + GAP * len(stuecke) + GROUP_GAP * (len(gruppen) - 1) + 2 * RAND
    tiefe = max(2 * e.y for _g, _r, _i, e in stuecke) + 2 * RAND
    t = eas.spawn_actor_from_class(unreal.StaticMeshActor, mitte, unreal.Rotator(roll=0, pitch=0, yaw=90))
    t.static_mesh_component.set_static_mesh(mesh)
    t.set_actor_scale3d(unreal.Vector(max(1.0, tiefe / dep0), laenge / len0, 1.0))   # Modell-Y = Länge (Welt-X nach Drehung)
    t.set_actor_label(f"{LABEL}_{name}")
    t.set_folder_path("Testgelaende")
    tiefe = max(tiefe, dep0)
    # 3) der Reihe nach von links (−X) auflegen, Unterkante auf die Platte
    x = mitte.x - laenge / 2 + RAND
    gruppe_start, letzte = {}, None
    for g, row, it, e in stuecke:
        if letzte is not None and g != letzte:
            x += GROUP_GAP
        gruppe_start.setdefault(g, [x, x])
        o, _e = masse(it)
        ziel = unreal.Vector(x + e.x, mitte.y, mitte.z + top + e.z)
        it.set_actor_location(it.get_actor_location() + (ziel - o), False, False)
        x += 2 * e.x + GAP
        gruppe_start[g][1] = x - GAP
        letzte = g
        print(f"{TAG} {name}/{g}: {row} {2 * e.x:.0f}x{2 * e.y:.0f} cm")
    # 4) Schilder: Tischname über der Hinterkante, Gruppen vorn an der Tischkante unter ihrer Mitte (lesbar von vorn = −Y)
    schild_setzen(name.upper(), unreal.Vector(mitte.x, mitte.y + tiefe / 2, top + 60), 26.0)
    for g, (a, b) in gruppe_start.items():
        schild_setzen(g, unreal.Vector((a + b) / 2, mitte.y - tiefe / 2 - 3, top - 4), 9.0)
    print(f"{TAG} Tisch {name}: {laenge:.0f} x {tiefe:.0f} cm, {len(stuecke)} Gegenstände")
print(f"{TAG} Karte gespeichert {les.save_current_level()}")
