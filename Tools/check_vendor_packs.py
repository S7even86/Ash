# Prüft die Fab-Pakete der Ladeliste Paket 5 nach dem Umzug nach /Game/Vendor/<Ordner>/ (30.09.):
# 1) Registry: erwartete Asset-Zahl unter dem neuen Pfad, nichts mehr unter dem alten Pfad.
# 2) Stichprobe laden: alle Blueprints + bis zu 12 Static Meshes je Paket (bzw. 12 Texturen beim Icon-Paket);
#    jedes Mesh muss in allen Material-Slots ein Material haben (interne Verweise laufen über [CoreRedirects]).
# Ausgabe endet mit "VENDOR CHECK PASSED" oder "VENDOR CHECK FAILED".
import unreal

PACKS = {
    "Weapon_Pack": 155,
    "MAEOakForest": 482,
    "PN_WildBerries": 153,
    "ModularLostRuinKit": 356,
    "Food_Pack_01": 347,  # 348 Dateien; Materials/T_Food_Veg_Corn_01 ist ein Hersteller-Redirector (529 Byte), kein Asset
    "CraftResourcesIcons": 432,
    "FantasyInterior01": 852,
    "BasicPickaxe": 7,
}
SAMPLE = 12
# Hersteller-Fehler, unabhängig vom Umzug: die vier Wind-Symbol-Meshes von MAE verweisen auf
# BP/Wind/GlobalFoliageActor/Materials/MA_UI_Element_Inst; die Datei liegt unter BP/Wind/Materials/ (nur Editor-Symbole).
KNOWN = ("/Game/Vendor/MAEOakForest/BP/Wind/Geometry/Icon_",)

AR = unreal.AssetRegistryHelpers.get_asset_registry()
ok = True
for pack, expected in PACKS.items():
    new_assets = AR.get_assets_by_path(f"/Game/Vendor/{pack}", recursive=True)
    old_assets = AR.get_assets_by_path(f"/Game/{pack}", recursive=True)
    by_class = {}
    for a in new_assets:
        by_class.setdefault(str(a.asset_class_path.asset_name), []).append(a)
    count_ok = len(new_assets) == expected and len(old_assets) == 0
    ok = ok and count_ok

    problems = []
    loaded = 0
    sample = list(by_class.get("Blueprint", []))
    sample += sorted(by_class.get("StaticMesh", []), key=lambda a: str(a.package_name))[:SAMPLE]
    if not by_class.get("StaticMesh"):
        sample += sorted(by_class.get("Texture2D", []), key=lambda a: str(a.package_name))[:SAMPLE]
    for a in sample:
        path = str(a.package_name)
        obj = unreal.EditorAssetLibrary.load_asset(path)
        if obj is None:
            problems.append(f"lädt nicht: {path}")
            continue
        loaded += 1
        if isinstance(obj, unreal.StaticMesh):
            for i, sm in enumerate(obj.static_materials):
                if sm.material_interface is None and not path.startswith(KNOWN):
                    problems.append(f"Material-Slot {i} leer: {path}")
        elif isinstance(obj, unreal.Blueprint):
            if obj.generated_class() is None:
                problems.append(f"Blueprint ohne Klasse: {path}")
    ok = ok and not problems
    classes = ", ".join(f"{k} {len(v)}" for k, v in sorted(by_class.items(), key=lambda kv: -len(kv[1]))[:5])
    print(f"ASH-VENDOR {pack}: {len(new_assets)}/{expected} neu, {len(old_assets)} alt, Stichprobe {loaded}/{len(sample)} geladen"
          f" {'OK' if count_ok and not problems else 'FEHLER'}  [{classes}]")
    for p in problems[:8]:
        print("ASH-VENDOR   ", p)

print("VENDOR CHECK PASSED" if ok else "VENDOR CHECK FAILED")
