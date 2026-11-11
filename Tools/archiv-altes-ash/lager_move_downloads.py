# AshLager: von S7even ausgewählte Download-Modelle (Sichtung 07.10., docs/reference/lager-lizenzen.md) aus /Game/Sketchfab/<Name>
# nach /Game/Vendor/Sketchfab/<Name> bzw. /Game/Vendor/CGTrader/<Name> verschieben (Entscheidung S7even 07.10.), damit sie
# danach 1:1 nach Ash/Content/Vendor kopiert werden können. Editor-Umbenennung (Verweise der Schau-Karte werden angepasst,
# Karte gespeichert), danach leere Umleitungen in den alten Ordnern löschen.
# Aufruf im offenen Lager: ue_remote.py "G:/Game/Tools/lager_move_downloads.py" --project AshLager --timeout 600
import unreal

TAG = "ASH-LAGERMOVE"
PICKS = {"bed_low": "Sketchfab", "blacksmith_free": "Sketchfab", "bow_and_arrows": "Sketchfab", "cool_bow": "Sketchfab",
         "flask": "Sketchfab", "gambeson": "Sketchfab", "leather_armor_mh": "Sketchfab", "medieval_clothing_free": "Sketchfab",
         "medieval_water_bag": "Sketchfab", "necromancer_staff": "Sketchfab", "old_bed": "Sketchfab", "palisade": "Sketchfab",
         "primal_hunter": "Sketchfab", "bow_arrow": "Sketchfab", "medieval_clothes": "CGTrader"}
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MAP = "/Game/Sketchfab/L_Sichtung_2026-10-07"
les.new_level("/Temp/Untitled_Move")   # Meshes der offenen Schau-Karte lassen sich nicht umbenennen (07.10.: blieben liegen)
data = []
for name, shop in PICKS.items():
    src, dst = f"/Game/Sketchfab/{name}", f"/Game/Vendor/{shop}/{name}"
    for p in eal.list_assets(src, True, False):
        a = unreal.load_asset(p)
        if a.get_class().get_name() == "ObjectRedirector":
            continue
        folder = p.rsplit("/", 1)[0].replace(src, dst, 1)
        data.append(unreal.AssetRenameData(a, folder, a.get_name()))
ok = unreal.AssetToolsHelpers.get_asset_tools().rename_assets(data)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
les.load_level(MAP)                    # Verweise über die Umleitungen auflösen und neu speichern
les.save_current_level()
left = {}
for name in PICKS:
    rest = eal.list_assets(f"/Game/Sketchfab/{name}", True, False)
    redirs = [p for p in rest if unreal.load_asset(p).get_class().get_name() == "ObjectRedirector"]
    for p in redirs:
        eal.delete_asset(p)
    rest = eal.list_assets(f"/Game/Sketchfab/{name}", True, False)
    if rest:
        left[name] = rest
    else:
        eal.delete_directory(f"/Game/Sketchfab/{name}")
print(f"{TAG} {len(data)} Assets verschoben ({ok}), Reste { {k: len(v) for k, v in left.items()} }")
