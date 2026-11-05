"""Sichtbare Paket-Spuren raus (S7even 05.11. „Paketnamen und Wasserzeichen entfernen“). Im Editor H:/ASH, kein Play.
- BP_LobbyController, BP_PlayerController: CreateWidget W_Watermark + AddToViewport überbrückt und gelöscht.
- W_HUD: SetAdditionalWidget W_WelcomeInfo gelöscht.
- W_LobbyMenu, W_PauseMenu: Aufrufe von W_Credits gelöscht, Knöpfe Credits (und im Pausenmenü „Features & Documentation“
  mit leerer Web-Adresse) eingeklappt. W_Promo wurde vorher per UMG RemoveWidget aus beiden Menüs genommen.
Danach verweist nichts mehr auf W_Watermark, W_Promo, W_WelcomeInfo, W_Credits (Löschen nur mit Ja von S7even).
Aufruf: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/m0_paketspuren.py --timeout 300"""
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ASH-SPUREN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit("Play läuft")
ZIEL = ("W_Watermark", "W_Promo", "W_WelcomeInfo", "W_Credits")

def knoten(g):
    ns = BT.find_nodes(g) or []
    return list(zip(ns, BT.get_node_infos(ns) if ns else []))

def pin(i, name, aus=False):
    return next(p for p in (i.output_pins if aus else i.input_pins) if str(p.name) == name)

def nach_von(alle, i):
    """Knoten, deren Eingänge an einem Ausgang von i hängen."""
    ids = {str(c.node) for p in i.output_pins for c in p.connected_pins}
    return [(n, j) for n, j in alle if str(j.node) in ids]

def ueberbruecken(ein, aus):
    vor, nach = list(ein.connected_pins), list(aus.connected_pins)
    for v in vor:
        for z in nach: BT.connect_pins(v, z)
    return len(vor), len(nach)

def speichern(bp):
    BT.compile_blueprint(bp)
    ok = unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, bp.get_name(), "gespeichert", ok)

# 1) Wasserzeichen
for p in ("/Game/Ash/Core/BP_LobbyController", "/Game/Ash/Core/BP_PlayerController"):
    bp = unreal.load_asset(p)
    for g in BT.list_graphs(bp):
        alle = knoten(g)
        for n, i in [(n, i) for n, i in alle if "W_Watermark" in str(i) and "CreateWidget" in str(i.type_id)]:
            rv = pin(i, "ReturnValue", aus=True)
            folger = nach_von(alle, i)
            atv = [(n2, j) for n2, j in folger if "AddToViewport" in str(j.type_id)]
            assert len(atv) == 1 and len(rv.connected_pins) == 1, (p, len(atv), len(rv.connected_pins))
            n2, j = atv[0]
            assert str(pin(j, "execute").connected_pins[0].node) == str(i.node), "AddToViewport hängt nicht direkt dahinter"
            print(TAG, bp.get_name(), g.get_name(), "überbrückt (vor, nach)", ueberbruecken(pin(i, "execute"), pin(j, "then", aus=True)))
            BT.delete_node(n2); BT.delete_node(n)
    speichern(bp)

# 2) Willkommensfenster
bp = unreal.load_asset("/Game/Ash/UI/W_HUD")
for g in BT.list_graphs(bp):
    for n, i in [(n, i) for n, i in knoten(g) if "W_WelcomeInfo" in str(i)]:
        assert not pin(i, "ReturnValue", aus=True).connected_pins, "Rückgabe benutzt"
        print(TAG, "W_HUD überbrückt (vor, nach)", ueberbruecken(pin(i, "execute"), pin(i, "then", aus=True)))
        BT.delete_node(n)
speichern(bp)

# 3) Abspann und Feature-Knopf
for p, knoepfe in (("/Game/Ash/UI/Lobby/W_LobbyMenu", ["ButtonCredits"]),
                   ("/Game/Ash/UI/Mission/W_PauseMenu", ["W_Menu_Button_Credits", "W_Menu_Button_Featureslist"])):
    bp = unreal.load_asset(p)
    for g in BT.list_graphs(bp):
        alle = knoten(g)
        for n, i in [(n, i) for n, i in alle if "W_Credits" in str(i)]:
            kette, offen = [(n, i)], [(n, i)]
            while offen:  # Cast und OpenWindow hinter LoadClassAsset (nur Pausenmenü)
                for f in nach_von(alle, offen.pop()[1]):
                    if f[1].type_id not in [k[1].type_id for k in kette]: kette.append(f); offen.append(f)
            assert len(kette) <= 3, [str(k[1].type_id) for k in kette]
            letzter = next((k[1] for k in kette if "OpenWindow" in str(k[1].type_id) and "Async" not in str(k[1].type_id)), i)
            print(TAG, bp.get_name(), "gelöscht", [str(k[1].type_id) for k in kette],
                  "überbrückt", ueberbruecken(pin(i, "execute"), pin(letzter, "then", aus=True)))
            for k in reversed(kette): BT.delete_node(k[0])
    name = p.rsplit("/", 1)[-1]
    for k in knoepfe:
        w = unreal.load_object(None, f"{p}.{name}:WidgetTree.{k}")
        w.set_editor_property("visibility", unreal.SlateVisibility.COLLAPSED)
        print(TAG, name, k, "eingeklappt")
    bp.modify()
    speichern(bp)

# Prüfung
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for w, pk in (("W_Watermark", "/Game/Ash/UI/W_Watermark"), ("W_Promo", "/Game/Ash/UI/W_Promo"),
              ("W_WelcomeInfo", "/Game/Ash/UI/W_WelcomeInfo"), ("W_Credits", "/Game/Ash/UI/Lobby/W_Credits")):
    print(TAG, w, "Verweise", [str(x) for x in reg.get_referencers(pk, unreal.AssetRegistryDependencyOptions())])
print(TAG, "FERTIG")
