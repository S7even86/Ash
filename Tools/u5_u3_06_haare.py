# U5 u3 Schritt 6 (trocken vorbereitet 09.11.): Haare am MetaHuman in H:\ASH wie im alten Ash (Befunde 30.09.).
#  a) Groom-Assets K1–K4 (ash_figur_grooms.csv): Materialien am Asset auf die Creator-Materialien MI_WI_* setzen (Strähnen, Karten, Helm nach
#     Slot-Name). UMPS legt die Groom-Komponenten zur Laufzeit an (Update Customization), darum am Asset statt per Komponente.
#  b) ThirdPersonCharacter: Funktion UseUnbakedScalpSkin (Haut von head_LOD1 auf head_LOD3/head_LOD57 der FaceComponent, aus
#     add_unbaked_scalp_skin.mjs) und Aufruf hinter „Set Skeletal Mesh Asset“ (FaceComponent) im Metahuman-Zweig von Update Customization.
#  c) LODSync (Zuordnung 1,1,1,1) wird NICHT hier gebaut: die Komponente entsteht bei UMPS zur Laufzeit; erst nachrüsten, wenn die Haar-Prüfung
#     (Tools/u5_u3_check_haar.py) oder das Bild bei 3,3 m zeigt, dass Haare auf Entfernung verschwinden.
# Danach read_graph_dsl gegenlesen, kompilieren, speichern. Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_06_haare.py" --project Ash --timeout 180
import csv
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-06"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary

# a) Groom-Materialien
n_ok = n_fehlt = 0
for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")):
    groom = unreal.load_asset(r["asset"]) if eal.does_asset_exist(r["asset"]) else None
    mats = [unreal.load_asset(m) for m in r["materialien"].split(";") if m and eal.does_asset_exist(m)]
    if groom is None or not mats:
        n_fehlt += 1
        print(f"{TAG} a) fehlt: {r['asset']} ({len(mats)} Materialien)")
        continue
    gruppen = groom.get_editor_property("hair_groups_materials")
    geaendert = False
    for g in gruppen:
        slot = str(g.get_editor_property("slot_name")).lower()
        wahl = next((m for m in mats if "card" in slot and "Cards" in m.get_name()), None) or \
               next((m for m in mats if "helmet" in slot and "Helmet" in m.get_name()), None) or \
               next((m for m in mats if "Cards" not in m.get_name() and "Helmet" not in m.get_name()), mats[0])
        if g.get_editor_property("material") != wahl:
            g.set_editor_property("material", wahl)
            geaendert = True
    if geaendert:
        groom.set_editor_property("hair_groups_materials", gruppen)
        groom.modify()
        eal.save_loaded_asset(groom, only_if_is_dirty=False)
    n_ok += 1
print(f"{TAG} a) Grooms gesetzt {n_ok}, fehlend {n_fehlt}")

# b) Kopfhaut ohne aufgemalte Haare
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
SKIN0 = "(Rendering|Material|GetMaterial :self (Variables|Default|GetFaceComponent) :ElementIndex (Rendering|Material|GetMaterialIndex :self (Variables|Default|GetFaceComponent) :MaterialSlotName \"head_LOD1_shader_shader\"))"
FN = ("(fn UseUnbakedScalpSkin ()\n"
      "  ; Grobe Gesichts-Stufen (Original-LOD3, LOD5-7) haben die Frisur in die Kopfhaut gemalt (Epic, fuer Haar-Karten/Helm); wir zeigen echte Haare -> Haut der Stufe 0\n"
      f"  (Rendering|Material|SetMaterialbyName :self (Variables|Default|GetFaceComponent) :MaterialSlotName \"head_LOD3_shader_shader\" :Material {SKIN0})\n"
      f"  (Rendering|Material|SetMaterialbyName :self (Variables|Default|GetFaceComponent) :MaterialSlotName \"head_LOD57_shader_shader\" :Material {SKIN0}))")
graphen = {g.get_name(): g for g in BT.list_graphs(bp)}
if "UseUnbakedScalpSkin" not in graphen:
    BT.add_function_graph(bp, "UseUnbakedScalpSkin")
    graphen = {g.get_name(): g for g in BT.list_graphs(bp)}
fn = graphen["UseUnbakedScalpSkin"]
if "head_LOD57_shader_shader" not in str(BT.read_graph_dsl(fn)):
    BT.write_graph_dsl(fn, FN)
    print(f"{TAG} b) Funktion UseUnbakedScalpSkin geschrieben")
else:
    print(f"{TAG} b) Funktion vorhanden")
g = graphen["Update Customization"]
dsl = str(BT.read_graph_dsl(g))
if "UseUnbakedScalpSkin" in dsl:
    print(f"{TAG} b) Aufruf vorhanden")
else:
    knoten = BT.find_nodes(g, "Set Skeletal Mesh Asset")     # im Metahuman-Zweig genau einer (FaceComponent), u1-DSL
    if len(knoten) != 1:
        raise RuntimeError(f"{TAG}: „Set Skeletal Mesh Asset“ nicht eindeutig ({len(knoten)}); von Hand prüfen, nichts angehängt")
    info = BT.get_node_infos(knoten)[0]
    then_pin = next(p for p in info.output_pins if str(p.name) == "then")
    alte_ziele = [l for l in (getattr(then_pin, "linked_to", None) or [])]
    neu = BT.get_node_infos([BT.create_node(g, "CallFunction|UseUnbakedScalpSkin", unreal.IntPoint(2200, 600))])[0]
    exec_pin = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
    neu_then = next(p for p in neu.output_pins if str(p.name) == "then")
    if alte_ziele:                                            # zwischen den bisherigen Knoten einhängen, sonst nur anhängen
        BT.break_pins(then_pin.pin_id)
        BT.connect_pins(then_pin.pin_id, exec_pin.pin_id)
        BT.connect_pins(neu_then.pin_id, alte_ziele[0] if not hasattr(alte_ziele[0], "pin_id") else alte_ziele[0].pin_id)
        print(f"{TAG} b) Aufruf zwischen SetSkeletalMeshAsset(FaceComponent) und Folgeknoten eingehängt")
    else:
        BT.connect_pins(then_pin.pin_id, exec_pin.pin_id)
        print(f"{TAG} b) Aufruf hinter SetSkeletalMeshAsset(FaceComponent) angehängt (kein Folgeknoten gefunden – DSL prüfen!)")
print(BT.read_graph_dsl(fn))
dsl = str(BT.read_graph_dsl(g))
i = dsl.find("UseUnbakedScalpSkin")
print(dsl[max(0, i - 500):i + 300])
BT.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} fertig – Prüfung: Tools/u5_u3_check_haar.py, Bild u3_06_haar_3m.png (Haar gleich bei 3,3 m)")
