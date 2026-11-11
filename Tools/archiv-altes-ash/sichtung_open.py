"""Sichtung (Animations-Kapitel): öffnet die aktuellen Ash-Animationen eines oder mehrerer Plätze im Animations-Editor
(Vorschau am MetaHuman). Plätze aus Ash/Saved/anim_inventory/sichtung.json; Auswahl über Teil der Platz-ID.
Aufruf: ue_remote.py "G:/Game/Tools/sichtung_open.py <platz-id-teil> [zu]" --project Ash
  offen = die Animations-Editoren der vorigen Sichtung offen lassen (Standard: schließen)"""
import json
import sys
import unreal

TAG = "ASH-SICHTUNG"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft")
key = sys.argv[1].lower()
data = json.load(open("G:/Game/Ash/Saved/anim_inventory/sichtung.json", encoding="utf-8"))
places = [p for p in data["places"] if key in p["id"]]
if not places:   # direkt ein Animationsname
    places = [{"cur": [sys.argv[1]]}]
aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
LAST = unreal.Paths.project_saved_dir() + "sichtung_offen.json"   # zuletzt geöffnete, zum Schließen
if len(sys.argv) < 3 or sys.argv[2] != "offen":
    # nur Animations-Editoren der letzten Sichtung schließen, andere offene Fenster von S7even bleiben
    try:
        for path in json.load(open(LAST, encoding="utf-8")):
            a = unreal.find_object(None, path)
            if a:
                aes.close_all_editors_for_asset(a)
    except (OSError, ValueError):
        pass
assets, names = [], []
for p in places[:1]:
    for n in p["cur"][:1]:
        a = unreal.load_asset(f"/Game/Ash/Characters/Animations/Retargeted/{n}")
        if a and n not in names:
            assets.append(a)
            names.append(n)
if assets:
    aes.open_editor_for_assets(assets)
json.dump([a.get_path_name() for a in assets], open(LAST, "w", encoding="utf-8"))
print(f"{TAG} {len(places)} Platz/Plätze, geöffnet: {names}")
