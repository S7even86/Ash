# Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md): Assets anlegen, die kein DSL brauchen.
# Teile (Argument):
#   sg        – Spielstand-Klasse SG_AshFigur (SaveGame) unter /Game/Ash/Characters/Player/Figur (Aufgabe 1)
#   speichern – alle Figur-Blueprints und die Spielfigur speichern (nach add_figur.mjs)
#   vorschau  – Vorschau-Aktor BP_AshFigurVorschau, Render-Ziel, Material (Aufgabe 5, kommt später)
# Mehrfach ausführbar (Vorhandenes bleibt). Aufruf: ue_remote.py "G:/Game/Tools/setup_figur.py sg" --timeout 120   (Editor offen, kein Play)
import sys

import unreal

TAG = "ASH-FIGURSETUP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
FOLDER = "/Game/Ash/Characters/Player/Figur"
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
PSTATE = "/Game/Ash/Core/BP_AshPlayerState"
TEIL = sys.argv[1] if len(sys.argv) > 1 else "sg"


def blueprint(path, parent):
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    folder, name = path.rsplit("/", 1)
    fac = unreal.BlueprintFactory()
    fac.set_editor_property("parent_class", parent)
    bp = tools.create_asset(name, folder, unreal.Blueprint, fac)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(f"{TAG} angelegt {path}")
    return bp


if TEIL == "sg":
    blueprint(f"{FOLDER}/SG_AshFigur", unreal.SaveGame)
    print(f"{TAG} sg fertig")
elif TEIL == "speichern":
    for p in (f"{FOLDER}/AC_AshFigur", f"{FOLDER}/SG_AshFigur", PLAYER, PSTATE):
        if eal.does_asset_exist(p):
            a = unreal.load_asset(p)
            unreal.BlueprintEditorLibrary.compile_blueprint(a)
            print(f"{TAG} gespeichert {p}:", eal.save_loaded_asset(a, only_if_is_dirty=False))
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {TEIL}")
