# Testkarte V2: Materialien der umgezogenen Böden angleichen (Kontrollbild 28.10.).
# Alte Vorlagen-Böden mit Schachbrett (SM_Template_Map_Floor, DefaultMaterial) bekommen Wiese, Gasse oder Kies,
# die Teich-Ausstiege Stein. Verändert nur Materialien, keine Lage. Wiederholbar.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/nachbessern.py   → Log ASH-NACH
import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
M = lambda n: unreal.load_asset(f"/Game/Ash/Dev/Maps/V2_Material/{n}")
FELS = unreal.load_asset("/Game/Vendor/Brushify/DesignPacks/Medieval/Buildings/Materials/Stone/MI_Stone_Wall_UVless")
ZUORDNUNG = [("Kampfecke_Weg", M("MI_V2_Gasse")), ("Wolfsfeld_Weg", M("MI_V2_Gasse")), ("Uebungsplatz_Boden", M("MI_V2_Sand")),
             ("Kampfecke_Plattform", M("MI_V2_Sand")), ("Wolfsfeld_Boden", M("MI_V2_Wiese")), ("Wolfsrevier_Feld", M("MI_V2_Wiese")),
             ("AshWater_Test_Rampe", FELS), ("V2_Teich_Rampe_", FELS), ("V2_Pflaster_", FELS)]
w = ues.get_editor_world()
if ues.get_game_world() or not w or w.get_name() != "L_AshTests_V2": unreal.log("ASH-NACH FAILED Play läuft oder V2 nicht offen")
else:
    n = []
    for a in eas.get_all_level_actors():
        l = a.get_actor_label()
        mat = next((m for k, m in ZUORDNUNG if l.startswith(k)), None)
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if mat and c:
            for i in range(c.get_num_materials()): c.set_material(i, mat)
            n.append(l)
    ok = les.save_current_level()
    unreal.log(f"ASH-NACH {'PASSED' if ok else 'FAILED'} {len(n)} Böden: {n}")
