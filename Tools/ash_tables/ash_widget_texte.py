"""Nachtrag 2 der Schrittliste Ladebilder/Funk: UMPS-Namen als Text in Widgets leeren (Text auf "", nichts gelöscht).
Python kommt nicht an widget_tree heran. Darum: Namen der Text-Widgets aus der .uasset-Namensliste lesen und die Objekte
<Widget>.<Widget>:WidgetTree.<Name> direkt suchen.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/ash_widget_texte.py [--trocken]" --timeout 300"""
import re, sys, unreal
TAG = "ASH-WTXT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit("Play läuft")
TROCKEN = "--trocken" in sys.argv
MUSTER = re.compile(r"(?i)umse|umsp|dreamrise|ultimate multiplayer")
WIDGETS = ["/Game/Ash/UI/W_Minimap", "/Game/Ash/UI/W_PlayerStats", "/Game/Ash/UI/Lobby/W_LobbyMenu", "/Game/Ash/UI/W_Watermark",
           "/Game/Ash/UI/W_Promo", "/Game/Ash/UI/W_WelcomeInfo", "/Game/Ash/UI/Lobby/W_Credits"]
for p in WIDGETS:
    bp = unreal.load_asset(p)
    if not bp: print(TAG, "fehlt", p); continue
    datei = "H:/ASH/Content/" + p[len("/Game/"):] + ".uasset"
    namen = sorted({m.decode() for m in re.findall(rb"[A-Za-z_][A-Za-z0-9_]{2,80}", open(datei, "rb").read())})
    name = p.split("/")[-1]
    geaendert = []
    for n in namen:
        o = unreal.find_object(None, f"{p}.{name}:WidgetTree.{n}")
        if not o: continue
        for feld in ("text",):
            try: v = o.get_editor_property(feld)
            except Exception: continue
            if MUSTER.search(str(v)):
                geaendert.append(f"{n}: {str(v)[:70]}")
                if not TROCKEN:
                    o.modify(); o.set_editor_property(feld, unreal.Text(""))
    if geaendert and not TROCKEN:
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, name, "(trocken)" if TROCKEN else "", geaendert or "nichts gefunden")
print(TAG, "FERTIG")
