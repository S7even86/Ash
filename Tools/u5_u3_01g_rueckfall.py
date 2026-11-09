# U5 u3 Schritt 1g (Freigabe Überwacher 09.11.): BPC_PlayerComponent „Load Customization Data“ – ohne Spielstand gibt der else-Zweig statt einer
# Null-Struktur (Male) die Komponenten-Variable „Customization Data“ (Klassen-Vorgabe = K1-Standardsatz Metahuman) zurück; ein Pin.
# Dazu (Vorgabe 2): ABP_SPFP_Manny_FirstPerson ohne Graph-Änderung neu kompilieren und speichern (Log-Flut „TRASH_BPC_PlayerComponent“).
# Vorher/Nachher-DSL in H:/ASH/Saved/u5_u3/. Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_01g_rueckfall.py" --project Ash --timeout 120
import os
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-01g"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary

abp = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/UE5_Manny/ABP_SPFP_Manny_FirstPerson")
BT.compile_blueprint(abp)
eal.save_loaded_asset(abp, only_if_is_dirty=False)
print(f"{TAG} ABP_SPFP_Manny_FirstPerson neu kompiliert und gespeichert (keine Graph-Änderung)")

bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerComponent")
g = BT.get_graph(bp, "Load Customization Data")
vorher = str(BT.read_graph_dsl(g))
vdatei = "H:/ASH/Saved/u5_u3/BPC_PlayerComponent__Load_Customization_Data__vorher.dsl"
if not os.path.exists(vdatei):
    with open(vdatei, "w", encoding="utf-8") as h:
        h.write(vorher)
if "(return 0 false)" not in vorher:
    print(f"{TAG} else-Zweig schon geändert oder unerwartet:\n{vorher}")
else:
    # Ganzgraph-Schreiben wird hier still verworfen (gleichnamiger Getter am Spielstand) → Pin-Chirurgie:
    # else-Rückgabeknoten = der mit Wahrheitswert „false“; sein Struktur-Pin bekommt den eigenen Variablen-Getter.
    ziel_pin, kandidaten = None, 0
    for info in BT.get_node_infos(BT.find_nodes(g, "")):
        pins = list(info.input_pins)
        if any(str(p.value).lower() == "false" for p in pins) and len(pins) >= 3:
            kandidaten += 1
            ziel_pin = next((p for p in pins if str(p.name) not in ("execute", "exec") and str(p.value).lower() != "false"), None)
            print(f"{TAG} Kandidat else-Rückgabe: Pins {[ (str(p.name), str(p.value)[:30]) for p in pins]}")
    if kandidaten != 1 or ziel_pin is None:
        raise RuntimeError(f"{TAG}: else-Rückgabeknoten nicht eindeutig ({kandidaten}); nichts geändert")
    getter = BT.get_node_infos([BT.create_node(g, "Variables|Player|CustomizationSystem|GetCustomizationData", unreal.IntPoint(600, 400))])[0]
    ausgang = next((p for p in getter.output_pins if str(p.name) not in ("self",)), None)
    if ausgang is None or any(str(p.name) == "self" and str(getattr(p, "linked_to", "")) for p in getter.input_pins):
        raise RuntimeError(f"{TAG}: Getter-Knoten unerwartet: Eingänge {[str(p.name) for p in getter.input_pins]}, Ausgänge {[str(p.name) for p in getter.output_pins]}")
    BT.connect_pins(ausgang.pin_id, ziel_pin.pin_id)
    nachher = str(BT.read_graph_dsl(g))
    with open("H:/ASH/Saved/u5_u3/BPC_PlayerComponent__Load_Customization_Data__nachher.dsl", "w", encoding="utf-8") as h:
        h.write(nachher)
    if "(return 0 false)" in nachher or "GetCustomizationData" not in nachher.split("(else")[-1]:
        raise RuntimeError(f"{TAG}: Pin nicht verbunden:\n{nachher}")
    BT.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(f"{TAG} Load Customization Data: else-Zweig gibt die Komponenten-Variable zurück, kompiliert, gespeichert:\n{nachher}")
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
