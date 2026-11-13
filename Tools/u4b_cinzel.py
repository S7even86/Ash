# U4b: Titelschrift Cinzel (S7even 08.11.) nach /Game/Ash/UI/Style, Muster wie Oswald in setup_ui_style.py.
# Quelle J:/Lager/_Sicherung/AshLager_alt/Fonts/Cinzel (feste Schnitte aus google/fonts ofl/cinzel, OFL 1.1). Speichert nur die eigenen Assets.
# Aufruf: ue_remote.py G:/Game/Tools/u4b_cinzel.py --project Ash --timeout 300   (kein Play)
import unreal

TAG = "Ash cinzel:"
STYLE = "/Game/Ash/UI/Style"
LAGER = "J:/Lager/_Sicherung/AshLager_alt/Fonts/Cinzel"
FACES = {"FF_AshCinzel_400": "Cinzel-Regular.ttf", "FF_AshCinzel_500": "Cinzel-Medium.ttf", "FF_AshCinzel_600": "Cinzel-SemiBold.ttf"}
FONT = "F_AshCinzel"
EINTRAEGE = [("Regular", "FF_AshCinzel_400"), ("Medium", "FF_AshCinzel_500"), ("SemiBold", "FF_AshCinzel_600")]

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
meine = []
for name, datei in FACES.items():
    if not eal.does_asset_exist(f"{STYLE}/{name}"):
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", f"{LAGER}/{datei}")
        t.set_editor_property("destination_path", STYLE)
        t.set_editor_property("destination_name", name)
        t.set_editor_property("automated", True)
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("save", False)
        tools.import_asset_tasks([t])
        print(TAG, "importiert", name)
    face = unreal.load_asset(f"{STYLE}/{name}")
    face.set_editor_property("hinting", unreal.FontHinting.AUTO)
    face.set_editor_property("loading_policy", unreal.FontLoadingPolicy.LAZY_LOAD)
    meine.append(f"{STYLE}/{name}")

if eal.does_asset_exist(f"{STYLE}/{FONT}"):
    font = unreal.load_asset(f"{STYLE}/{FONT}")
else:
    font = tools.create_asset(FONT, STYLE, unreal.Font, unreal.FontFactory())
font.set_editor_property("font_cache_type", unreal.FontCacheType.RUNTIME)
teile = ",".join(f'(Name="{tf}",Font=(FontFaceAsset="/Script/Engine.FontFace\'{STYLE}/{ff}.{ff}\'",Hinting=Auto,LoadingPolicy=LazyLoad))'
                 for tf, ff in EINTRAEGE)
cf = unreal.CompositeFont()
cf.import_text(f"(DefaultTypeface=(Fonts=({teile})))")
font.set_editor_property("composite_font", cf)
meine.append(f"{STYLE}/{FONT}")
print(TAG, "Schnitte:", font.get_editor_property("composite_font").export_text()[:300])
for p in meine:
    print(TAG, "gespeichert" if eal.save_asset(p, only_if_is_dirty=False) else "NICHT gespeichert", p)
