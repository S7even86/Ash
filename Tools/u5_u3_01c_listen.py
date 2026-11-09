# U5 u3 Schritt 1 b/c (Freigabe S7even 21:45, Weg 2): In BFL_Ash liefern die Vorgabe- und Listen-Funktionen den Eintrag „Metahuman“ über
# feste Knoten (Switch bzw. Map Add), Male/Female-Verhalten von UMPS unverändert (lokale Variablen bleiben). Werte aus
# Tools/ash_tables/ash_figur_teile.csv (Köpfe K1–K4), ash_figur_grooms.csv und ash_figur_bindungen.csv (K1-Grooms, erster Eintrag = Standard).
# Je Funktion: Vorher-DSL liegt in H:/ASH/Saved/u5_u3/, DSL schreiben, zurücklesen, kompilieren, speichern; Abbruch beim ersten Fehler.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_01c_listen.py" --project Ash --timeout 180
import csv
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-01c"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
BRUCHE = "/Game/Ash/Characters/Player/Kleidung/SK_AshBruche_Knie_MH"
KOPF = "Kopf_K1"


def ref(pfad):
    return f"{pfad}.{pfad.rsplit('/', 1)[1]}"


teile = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8")))
grooms = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")))
bind = {(r["kopf"], r["groom"]): r["binding"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_bindungen.csv", encoding="utf-8"))}
koepfe = [(r["name_en"], r["asset"]) for r in teile if r["art"] == "Kopf" and r["geschlecht"] == "M"]
for _, a in koepfe:
    if not eal.does_asset_exist(a):
        raise RuntimeError(f"{TAG}: Kopf fehlt {a}")


def groom_items(praefix):
    out = []
    for r in grooms:
        if r["kopf"] == KOPF and r["groom"].startswith(praefix):
            b = bind.get((KOPF, r["groom"]), "")
            if not eal.does_asset_exist(r["asset"]) or (b and not eal.does_asset_exist(b)):
                raise RuntimeError(f"{TAG}: Groom oder Bindung fehlt: {r['asset']} / {b}")
            out.append((r["groom"].split("_", 1)[1], r["asset"], b))
    return out


def item(name, mesh, binding=""):
    # Pins positional (Probe 09.11.: benannte Pins werden still verworfen): ItemName, ItemColor, ItemMesh, BindingAsset
    b = f'"{ref(binding)}"' if binding else "0"
    return f'(Utilities|Struct|MakeSCustomizationItem "{name}" 0 "{ref(mesh)}" {b})'


def liste_fn(fn_name, var_name, items):
    # Der DSL-Schreiber füllt „Make Array“ nur mit einem Element (Probe 09.11.); weitere Einträge hängt array_ergaenzen() per Pin an.
    eintraege = item(*items[0])
    return (f"(fn {fn_name} ()\n"
            f"  (bind _karte (Variables|Default|Get{var_name}))\n"
            f"  (Utilities|Map|Add _karte \"NewEnumerator3\" (Utilities|Struct|MakeSCustomizationList (Utilities|Array|MakeArray {eintraege})))\n"
            f"  (return _karte))")


def vorgabe_fn(fn_name, var_name, metahuman_wert):
    find = f"(Utilities|Map|Find (Variables|Default|Get{var_name}) Gender)"
    return (f"(fn {fn_name} (Gender)\n"
            f"  (switch Utilities|FlowControl|Switch|SwitchonE_Gender Gender\n"
            f"    (:NewEnumerator0 (return {find}))\n"
            f"    (:NewEnumerator1 (return {find}))\n"
            f"    (:NewEnumerator3 (return \"{metahuman_wert}\"))))")


def array_ergaenzen(g, items):
    """Hängt die Einträge 2..n als eigene Make-Struct-Knoten an das Make-Array-Element."""
    arr = BT.find_nodes(g, "Make Array")
    if len(arr) != 1:
        raise RuntimeError(f"{TAG}: Make Array nicht eindeutig ({len(arr)})")
    for i, (name, mesh, binding) in enumerate(items[1:], start=1):
        ziel_pin = BT.add_node_pin(arr[0])
        knoten = BT.create_node(g, "Utilities|Struct|MakeSCustomizationItem", unreal.IntPoint(-700, 250 * i))
        info = BT.get_node_infos([knoten])[0]
        gesetzt = 0
        for p in info.input_pins:
            pn = str(p.name)
            if pn.startswith("ItemName"):
                BT.set_pin_value(p.pin_id, name); gesetzt += 1
            elif pn.startswith("ItemMesh"):
                BT.set_pin_value(p.pin_id, ref(mesh)); gesetzt += 1
            elif pn.startswith("BindingAsset") and binding:
                BT.set_pin_value(p.pin_id, ref(binding)); gesetzt += 1
        if gesetzt < 2:
            raise RuntimeError(f"{TAG}: Pins des Make-Struct-Knotens unerwartet: {[str(p.name) for p in info.input_pins]}")
        BT.connect_pins(info.output_pins[0].pin_id, ziel_pin)


AENDERUNGEN = [
    ("Get Default Torso Mesh", vorgabe_fn("GetDefaultTorsoMesh", "DefaultTorso", ""), "NewEnumerator3"),
    ("Get Default Bottom Mesh", vorgabe_fn("GetDefaultBottomMesh", "DefaultBottom", ref(BRUCHE)), "SK_AshBruche_Knie_MH"),
    ("Get Default Boots Mesh", vorgabe_fn("GetDefaultBootsMesh", "DefaultBottom", ""), "NewEnumerator3"),   # UMPS liest hier die Bottom-Map (Fund), bleibt so
    ("Get Face Customization", liste_fn("GetFaceCustomization", "FaceItems", [(n, a, "") for n, a in koepfe]), "SKM_MH_Ash_M_K1_FaceMesh"),
    ("Get Hair Customization", liste_fn("GetHairCustomization", "HairItems", groom_items("Haar_")), "Hair_S_BuzzCut"),
    ("Get Beard Customization", liste_fn("GetBeardCustomization", "BeardItems", groom_items("Bart_")), "Beard_M_Stubble_K1"),
    ("Get Eyebrows Customization", liste_fn("GetEyebrowsCustomization", "EyebrowsItems", groom_items("Brauen_")), "Eyebrows_M_FlatThick_K1"),
]
bp = unreal.load_asset("/Game/Ash/Core/Libraries/BFL_Ash")
for name, dsl, pruefwort in AENDERUNGEN:
    g = BT.get_graph(bp, name)
    vorher = str(BT.read_graph_dsl(g))
    vdatei = f"H:/ASH/Saved/u5_u3/BFL_Ash__{name.replace(' ', '_')}__vorher.dsl"
    if not __import__("os").path.exists(vdatei):   # Vorher-Stand nur einmal sichern (Wiederholungslauf)
        with open(vdatei, "w", encoding="utf-8") as h:
            h.write(vorher)
    m = __import__("re").search(r"Variables\|Default\|Get(\w+)\)", vorher)   # Name der lokalen Variable aus dem Vorher-Graphen, nicht raten
    if m and f"Get{m.group(1)}" not in dsl:
        dsl = __import__("re").sub(r"Variables\|Default\|Get\w+", f"Variables|Default|Get{m.group(1)}", dsl)
        print(f"{TAG} {name}: lokale Variable heißt {m.group(1)}")
    BT.write_graph_dsl(g, dsl)
    items = {"Get Face Customization": [(n, a, "") for n, a in koepfe], "Get Hair Customization": groom_items("Haar_"),
             "Get Beard Customization": groom_items("Bart_"), "Get Eyebrows Customization": groom_items("Brauen_")}.get(name)
    if items and len(items) > 1:
        array_ergaenzen(g, items)
    nachher = str(BT.read_graph_dsl(g))
    if items and any(n not in nachher for n, _, _ in items):
        raise RuntimeError(f"{TAG}: {name}: nicht alle Einträge im Graphen: fehlen {[n for n, _, _ in items if n not in nachher]}\n{nachher}")
    with open(f"H:/ASH/Saved/u5_u3/BFL_Ash__{name.replace(' ', '_')}__nachher.dsl", "w", encoding="utf-8") as h:
        h.write(nachher)
    if pruefwort not in nachher or ("Variables|Default|Get" not in nachher):
        raise RuntimeError(f"{TAG}: {name} nach dem Schreiben unerwartet (Prüfwort {pruefwort}):\n{nachher}")
    BT.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(f"{TAG} {name}: geschrieben, gegengelesen ({len(nachher)} Zeichen), kompiliert, gespeichert")
print(f"{TAG} Köpfe {len(koepfe)}, Haare {len(groom_items('Haar_'))}, Bärte {len(groom_items('Bart_'))}, Brauen {len(groom_items('Brauen_'))}")
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
