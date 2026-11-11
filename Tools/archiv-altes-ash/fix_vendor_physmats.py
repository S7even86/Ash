"""Physik-Materialien der Hersteller-Materialien, die seit der Asset-Leiter Stufe 1 (Block A/B, 07.10.) im Spiel sichtbar sind.
ESRPG wählt Treffer-, Schritt- und Fallgeräusche nach dem Oberflächentyp (Grass, Sand, Rock, Wood, Flesh); die Materialien aus
Artisan Tools, Medieval Campfire, Garden Potting Bench, Fantasy Bundle und Medieval Houses hatten keins -> "Default" (stumm/falsch).
Zuordnung nach Namen (ESRPG hat nur Rock/Wood/Grass/Sand/Flesh): Stein, Erz, Barren, Eisen, Lagerfeuer -> PM_Rock;
Holz, Bank, Tür, Fackel-Holz, Flaggenstoff -> PM_Wood. Vendor-Änderung: nach einem Neu-Import des Pakets erneut laufen lassen
(wie Tools/fix_valley_physmats.py); Hinweis in docs/reference/vendor-migrationen.md.
Aufruf: ue_remote.py "G:/Game/Tools/fix_vendor_physmats.py [--check]"   (Editor offen, kein Play)
  --check: nur prüfen, ASH-VENDORPHYS PASSED/FAILED."""
import sys
import unreal

TAG = "ASH-VENDORPHYS"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
PM = "/Game/EasySurvivalRPG/Blueprints/PhysicalMaterials/"
V = "/Game/Vendor/"
MAPPING = {
    V + "Medieval_Campfire/Campfire_Mat": "PM_Rock",
    V + "Garden_Potting_Bench/Material_002": "PM_Wood",
    V + "FantasyBundle/Materials/MI_WoodMetalsTiles": "PM_Wood",          # Fackel Torch01/02, Flaggenstange
    V + "FantasyBundle/Materials/M_FabricAnimated": "PM_Wood",            # Flaggenstoff (kein Stoff-Typ in ESRPG)
    V + "Medieval_Environment/Medieval_Houses_Vol2/Materials/MI_MH_02_Atlas_03": "PM_Wood",   # Tür
    "/Game/Ash/Items/Shared/Materials/MI_Ash_Holz_Dunkel": "PM_Wood",
}
A = V + "ArtisanToolsPack/Materials/"
for name in ("StoneCarvingKnife", "StoneAxe", "StonePickAxe", "StoneShovel", "StoneOre", "IronAxe", "IronPickaxe", "IronShovel",
             "IronOre", "CopperOre", "IronIngot"):
    MAPPING[A + name + "_Material"] = "PM_Rock"
MAPPING[A + "WoodenMallet_Material"] = "PM_Wood"
check = "--check" in sys.argv
errs, changed = [], []
for path, pm_name in MAPPING.items():
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        errs.append(f"{path.split('/')[-1]}: Material fehlt"); continue
    mat = unreal.load_asset(path)
    want = unreal.load_asset(PM + pm_name)
    have = mat.get_editor_property("phys_material")
    if have == want:
        continue
    if check:
        errs.append(f"{path.split('/')[-1]}: {have.get_name() if have else None} statt {pm_name}"); continue
    mat.set_editor_property("phys_material", want)
    if isinstance(mat, unreal.MaterialInstance):
        unreal.MaterialEditingLibrary.update_material_instance(mat)
    else:
        unreal.MaterialEditingLibrary.recompile_material(mat)
    mat.modify()
    unreal.EditorAssetLibrary.save_loaded_asset(mat, only_if_is_dirty=False)
    changed.append((path.split("/")[-1], pm_name))
for e in errs:
    print(f"{TAG} FEHLER {e}")
if check:
    print(f"{TAG} {'FAILED' if errs else 'PASSED'} ({len(errs)} Fehler, {len(MAPPING)} Materialien)")
else:
    print(f"{TAG} gesetzt: {changed}; Fehler: {errs}")
