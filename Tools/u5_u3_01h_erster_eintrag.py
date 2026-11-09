# U5 u3 Schritt 1h (Befund 09.11. 23:10): In den vier Listen-Funktionen von BFL_Ash (Get Face/Hair/Beard/Eyebrows Customization) ist der ERSTE
# Metahuman-Eintrag verschoben: Die DSL-Fassung „(MakeSCustomizationItem Name 0 Mesh Bindung)“ aus 01c landete positional auf
# ItemName, ItemMesh(=0 → leer), BindingAsset(=Mesh), ItemColor(=Bindung, verworfen). Folge: UMPS „Find Binding Asset“ findet für die K1-Vorgaben
# (BuzzCut, Stoppeln, FlatThick) keinen Eintrag → Grooms ohne Bindung. Hier: ItemMesh = bisheriger BindingAsset-Wert, BindingAsset = Bindung
# Kopf_K1 aus ash_figur_bindungen.csv (Gesicht: leer). Nur die betroffenen Knoten, danach kompilieren, speichern, Pin-Werte gegenlesen.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_01h_erster_eintrag.py" --project Ash --timeout 120
import csv
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-01h"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
bind = {(r["kopf"], r["groom"]): r["binding"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_bindungen.csv", encoding="utf-8"))}
grooms = {r["asset"].rsplit("/", 1)[1]: r["groom"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")) if r["kopf"] == "Kopf_K1"}


def ref(pfad):
    return f"{pfad}.{pfad.rsplit('/', 1)[1]}" if pfad else ""


bfl = unreal.load_asset("/Game/Ash/Core/Libraries/BFL_Ash")
geaendert = 0
for fn in ("Get Face Customization", "Get Hair Customization", "Get Beard Customization", "Get Eyebrows Customization"):
    g = BT.get_graph(bfl, fn)
    for k in BT.find_nodes(g, ""):
        if "MakeStruct" not in k.get_name():
            continue
        info = BT.get_node_infos([k])[0]
        pins = {str(p.name).split("_")[0]: p for p in info.input_pins}
        if "ItemMesh" not in pins or "BindingAsset" not in pins:
            continue
        mesh, bindung = str(pins["ItemMesh"].value), str(pins["BindingAsset"].value)
        if mesh not in ("", "None") or not bindung or "/Bindings/" in bindung:
            continue                                  # in Ordnung (oder kein verschobener Eintrag)
        name = bindung.split(".")[-1]
        neu_bindung = ""
        if fn != "Get Face Customization":
            groom = grooms.get(name)
            if groom is None or ("Kopf_K1", groom) not in bind:
                raise RuntimeError(f"{TAG}: keine Bindung für {name} in der Tabelle")
            neu_bindung = ref(bind[("Kopf_K1", groom)])
        BT.set_pin_value(pins["ItemMesh"].pin_id, bindung)
        BT.set_pin_value(pins["BindingAsset"].pin_id, neu_bindung if neu_bindung else "None")
        geaendert += 1
        print(f"{TAG} {fn} / {k.get_name()} ({str(pins['ItemName'].value) if 'ItemName' in pins else '?'}): ItemMesh ← {name}, BindingAsset ← {neu_bindung.split('.')[-1] if neu_bindung else 'leer'}")
if geaendert:
    BT.compile_blueprint(bfl)
    unreal.EditorAssetLibrary.save_loaded_asset(bfl, only_if_is_dirty=False)
print(f"{TAG} geändert: {geaendert} Einträge{', kompiliert und gespeichert' if geaendert else ''}")
# Gegenlesen: kein Eintrag mehr mit leerem ItemMesh
for fn in ("Get Face Customization", "Get Hair Customization", "Get Beard Customization", "Get Eyebrows Customization"):
    g = BT.get_graph(bfl, fn)
    for k in BT.find_nodes(g, ""):
        if "MakeStruct" not in k.get_name():
            continue
        info = BT.get_node_infos([k])[0]
        pins = {str(p.name).split("_")[0]: p for p in info.input_pins}
        if "ItemMesh" in pins and str(pins["ItemMesh"].value) in ("", "None"):
            raise RuntimeError(f"{TAG}: {fn}/{k.get_name()} hat weiter leeres ItemMesh")
        if "ItemMesh" in pins:
            print(f"{TAG} {fn}: {str(pins.get('ItemName').value) if pins.get('ItemName') else '?'} → {str(pins['ItemMesh'].value).split('.')[-1]} | {str(pins['BindingAsset'].value).split('.')[-1] or 'leer'}")
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
