# 28.10. Essen-Umzug Fortsetzung A1 (docs/superpowers/plans/2026-10-27-essen-umzug.md): zu große Bodenmodelle auf echte Größe.
# Kopie nach /Game/Ash/Items/Food/<Ordner>/ (eigene Modelle werden selbst verkleinert), Eckpunkte so skaliert, dass die längste Seite
# ZIEL cm misst (wiederholbar: ein zweiter Lauf verkleinert nicht weiter), danach einfache Kiste als Kollision (wie die Pilze 17.10.).
# Größen sind Vorschläge (STAND.md). Danach: ash_meshes.csv/ash_items_slice.csv zeigen auf die Kopien, apply_meshes/apply_items, Symbole.
# Aufruf: ue_remote.py "G:/Game/Tools/essen_verkleinern.py [--dry]" --project Ash   (kein Play)
import sys
import unreal

TAG = "ASH-KLEIN"
F = "/Game/Ash/Items/Food/"
UF = "/Game/Vendor/UltimateFarming/Meshes/"
# Mais und Rübe verloren hier die Farbe (Neuaufbau aus der Modellbeschreibung). Sie laufen über Blender: UF-Modell als FBX nach
# G:/AshLager/Quellen/Klein/, Tools/blender_skalieren.py (Mais 22, Rübe 18 cm; Bau-Skalierung der Modelle muss 1 sein – ein Rest 0,42/0,56 vom
# Versuch 28.10. früh ließ beide im Spiel auf 9 bzw. 10 cm schrumpfen, get_bounding_box zeigt das nicht), Import als SM_AshCorn_002/SM_AshTurnip_002 mit
# import_uniform_scale 100 und dem UF-Material. Die alten _001-Kopien sind unbenutzt (Löschen nur mit Ja von S7even).
PLAN = [   # (Quelle, Ziel, längste Seite in cm)
    (UF + "SM_Pumpkin", F + "Pumpkin/SM_AshPumpkin_001", 35.0),
    ("/Game/Vendor/Dungeon/Medieval_Tavern_Props/Meshes/SM_Egg", F + "Egg/SM_AshEggCooked_001", 13.0),
    (F + "ShreddedCorn/SM_AshShreddedCorn_001", F + "ShreddedCorn/SM_AshShreddedCorn_001", 40.0),
    ("/Game/Vendor/Modular_MedievalTown_WI/Meshes/Props/SM_BurlapBag_Dirty", "/Game/Ash/Items/Farming/Fertilizer/SM_AshFertilizer_001", 45.0),   # A4 Dünger (Ordner Farming seit 28.10.)
]
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
dry = "--dry" in sys.argv
eal = unreal.EditorAssetLibrary
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for src, dst, ziel in PLAN:
    if not eal.does_asset_exist(dst) and not dry:
        eal.duplicate_asset(src, dst)
    m = unreal.load_asset(dst if eal.does_asset_exist(dst) else src)
    b = m.get_bounding_box()
    laenge = max(b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)
    f = ziel / laenge
    print(f"{TAG} {dst.split('/')[-1]}: {laenge:.0f} cm -> {ziel:.0f} cm (Faktor {f:.2f})")
    if dry or abs(f - 1.0) < 0.02:
        continue
    d = m.get_static_mesh_description(0)
    for i in range(d.get_vertex_count()):
        v = unreal.VertexID(i)
        d.set_vertex_position(v, d.get_vertex_position(v) * f)
    m.build_from_static_mesh_descriptions([d], False)
    sme.remove_collisions(m)
    sme.add_simple_collisions(m, unreal.ScriptCollisionShapeType.BOX)
    eal.save_asset(m.get_path_name(), only_if_is_dirty=False)
    b = m.get_bounding_box()
    print(f"{TAG}   jetzt {b.max.x - b.min.x:.0f} x {b.max.y - b.min.y:.0f} x {b.max.z - b.min.z:.0f} cm, gespeichert")
