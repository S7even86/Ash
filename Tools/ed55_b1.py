# ED55 Punkt 2: SaveGame-Knoten auf BFL_AshSicher umstellen (Paket-Name als Argument). Play darf nicht laufen. Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
exec(open("G:/Game/Tools/ed55_lib.py", encoding="utf-8").read())
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
# Paket -> (Graphen ausgeschlossen, nur diese Graphen oder None)
CFG = {
 "/Game/Ash/Core/Components/BPC_ServerSaveSystem": ((), None),
 "/Game/Ash/Core/Components/BPC_AshWeltDaten": ((), None),
 "/Game/Ash/Core/Components/AC_AshCharakterClient": (("TestDateiSchreiben",), None),
 "/Game/Ash/Core/Components/BPC_AshCharakterServer": ((), None),
 "/Game/Ash/Core/Components/BPC_LobbyComponent": ((), ("Get Player Data",)),
 "/Game/Ash/UI/Lobby/WBP_AshCharacterPick": ((), ("HmNameAendern",)),
 "/Game/Ash/UI/Menus/WBP_AshCharacters": ((), ("HmLoeschen",)),
 "/Game/Ash/UI/Menus/WBP_AshNewWorld": ((), ("HmHinein",)),
 "/Game/Ash/UI/Menus/WBP_AshMainMenu": ((), ("NeuesSpiel",)),
 "/Game/Ash/UI/Menus/WBP_AshSaveWindow": ((), ("Loeschen",)),
 "/Game/Ash/UI/W_SaveSelector": ((), ("EventGraph",)),
}
P = sys.argv[1]; skip, only = CFG[P]
b = unreal.load_asset(P); out = []
for gn, g in bt_dsl.graphs(b).items():
    if gn in skip or (only is not None and gn not in only): continue
    ks = kandidaten(g)
    if not any(k[5] for k in ks): continue
    out += umstellen(g, False)
BT.compile_blueprint(b, True)
fehler, _ = bt_dsl.compile_errors(b.get_name())
open("H:/ASH/Saved/qa/hm/ed55_b1_%s.txt" % b.get_name(), "w", encoding="utf-8").write("\n".join(out))
print("ED55-B1", b.get_name(), "Knoten", len([z for z in out if "-> UM" in z]), "Kompilierfehler", fehler[-3:] if fehler else 0)
