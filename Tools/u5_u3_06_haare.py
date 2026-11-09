# U5 u3 Schritt 6 (09.11.): Haare am MetaHuman in H:\ASH wie im alten Ash (Befunde 30.09.).
#  a) Groom-Assets K1–K4 (ash_figur_grooms.csv): Materialien am Asset auf die Creator-Materialien MI_WI_* setzen. Ist-Zustand 09.11.: alle Grooms
#     tragen UMPS „MI_Hair“ bzw. „HairDefaultMaterial“. Zuordnung nach Gruppen-Reihenfolge (CSV-Spalte = Gruppen), bei abweichender Zahl nach
#     Slot-Name (Cards/Helmet). UMPS legt die Groom-Komponenten zur Laufzeit an (Update Customization), darum am Asset statt per Komponente.
#  b) ThirdPersonCharacter: Funktion UseUnbakedScalpSkin (Haut von head_LOD1 auf head_LOD3/head_LOD57 der FaceComponent, aus
#     add_unbaked_scalp_skin.mjs) und Aufruf zwischen „Set Skeletal Mesh Asset“(FaceComponent) und „Attach Component To Component“ im
#     Metahuman-Zweig von Update Customization (Pin-Chirurgie über connected_pins; Knoten über find_nodes("SetSkeletalMeshAsset"), genau einer).
#  c) BodyMesh-Vorlage nicht in der Strahlverfolgung (koerper_rt, alter Befund 25.10.: Lumen-HWRT verschattet durch die per Maske ausgeblendete Haut).
#  d) LODSync (Zuordnung 1,1,1,1) wird NICHT hier gebaut: die Komponente entsteht bei UMPS zur Laufzeit; erst nachrüsten, wenn die Haar-Prüfung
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
    neu = unreal.Array(unreal.HairGroupsMaterial)       # Struktur-Elemente aus dem Array sind Kopien → Array neu aufbauen und zurückschreiben
    basis = groom.get_name()
    for k, g in enumerate(gruppen):
        # Zuordnung nach Slot-Name: Slot „MI_Hair“ → …_Hair, „MI_Facial_Hair“ → …_Facial_Hair, „MI_Hair_Cards“ → …_Hair_Cards, „MI_Hair_Helmet“,
        # „MI_PeachFuzz“; Rest des Materialnamens nach MI_WI_<Groom>_ und vor _K<n>. (09.11.: Reihenfolge der CSV ≠ Gruppen; Facial-Hair-Material
        # auf dem Strähnen-Slot ergab HairDefaultMaterial.) Ohne Treffer: das Strähnen-Material (…_Hair).
        slot = str(g.get_editor_property("slot_name")).lower().replace("mi_", "")
        def rest(m):
            n = m.get_name()
            n = n[len("MI_WI_"):] if n.startswith("MI_WI_") else n
            for praefix in (basis + "_", basis.rsplit("_K", 1)[0] + "_"):
                if n.startswith(praefix):
                    n = n[len(praefix):]
                    break
            return n.rsplit("_K", 1)[0].lower() if "_K" in n else n.lower()
        # „Facial_Hair“ (M_Facial_Hair, Translucent) lehnt der Groom im Play ab → HairDefaultMaterial (Prüfung 09.11. 23:05, auch im UMPS-Urzustand);
        # darum bekommt dieser Slot das Strähnen-Material (…_Hair) des Grooms.
        wahl = (next((m for m in mats if rest(m) == slot), None) if slot != "facial_hair" else None) or \
               next((m for m in mats if rest(m) == "hair"), None) or mats[0]
        if g.get_editor_property("material") != wahl:
            geaendert = True
        e = unreal.HairGroupsMaterial()
        e.set_editor_property("slot_name", g.get_editor_property("slot_name"))
        e.set_editor_property("material", wahl)
        neu.append(e)
    if geaendert:
        groom.modify()
        groom.set_editor_property("hair_groups_materials", neu)
        eal.save_loaded_asset(groom, only_if_is_dirty=False)
        nach = [x.get_editor_property("material").get_name() if x.get_editor_property("material") else None for x in groom.get_editor_property("hair_groups_materials")]
        if nach != [x.get_editor_property("material").get_name() for x in neu]:
            raise RuntimeError(f"{TAG}: {groom.get_name()} Materialien nicht übernommen: {nach}")
    n_ok += 1
    print(f"{TAG} a) {groom.get_name()}: {[(str(x.get_editor_property('slot_name')), x.get_editor_property('material').get_name() if x.get_editor_property('material') else None) for x in groom.get_editor_property('hair_groups_materials')]}{' (geändert)' if geaendert else ''}")
print(f"{TAG} a) Grooms gesetzt {n_ok}, fehlend {n_fehlt}")

# b) Kopfhaut ohne aufgemalte Haare
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
FACE = "(Variables|Default|GetFaceComponent)"
SKIN0 = f'(Rendering|Material|GetMaterial {FACE} (Rendering|Material|GetMaterialIndex {FACE} "head_LOD1_shader_shader"))'
FN = ("(fn UseUnbakedScalpSkin ()\n"
      "  ; Grobe Gesichts-Stufen (Original-LOD3, LOD5-7) haben die Frisur in die Kopfhaut gemalt (Epic, fuer Haar-Karten/Helm); wir zeigen echte Haare -> Haut der Stufe 0\n"
      f'  (Rendering|Material|SetMaterialbyName {FACE} "head_LOD3_shader_shader" {SKIN0})\n'
      f'  (Rendering|Material|SetMaterialbyName {FACE} "head_LOD57_shader_shader" {SKIN0}))')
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
fn_dsl = str(BT.read_graph_dsl(fn))
print(fn_dsl)
if fn_dsl.count("head_LOD") < 4 or "SetMaterial" not in fn_dsl:
    raise RuntimeError(f"{TAG}: Funktion UseUnbakedScalpSkin unvollständig geschrieben – nichts weiter geändert, nicht gespeichert")
g = graphen["Update Customization"]
dsl = str(BT.read_graph_dsl(g))
if "UseUnbakedScalpSkin" in dsl:
    print(f"{TAG} b) Aufruf vorhanden")
else:
    knoten = BT.find_nodes(g, "SetSkeletalMeshAsset")     # im Metahuman-Zweig genau einer (FaceComponent), u1-DSL
    if len(knoten) != 1:
        raise RuntimeError(f"{TAG}: „SetSkeletalMeshAsset“ nicht eindeutig ({len(knoten)}); von Hand prüfen, nichts angehängt")
    info = BT.get_node_infos(knoten)[0]
    then_pin = next(p for p in info.output_pins if str(p.name) == "then")
    alte_ziele = list(then_pin.connected_pins)
    if len(alte_ziele) != 1:
        raise RuntimeError(f"{TAG}: then-Pin von SetSkeletalMeshAsset hat {len(alte_ziele)} Verbindungen (erwartet 1: Attach Component To Component); nichts geändert")
    neu = BT.get_node_infos([BT.create_node(g, "CallFunction|UseUnbakedScalpSkin", unreal.IntPoint(2200, 600))])[0]
    exec_pin = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
    neu_then = next(p for p in neu.output_pins if str(p.name) == "then")
    BT.break_pins(then_pin.pin_id, alte_ziele[0])        # break_pins(Ausgang, Eingang) – beide Pins nötig (09.11.)
    BT.connect_pins(then_pin.pin_id, exec_pin.pin_id)
    BT.connect_pins(neu_then.pin_id, alte_ziele[0])
    print(f"{TAG} b) Aufruf zwischen SetSkeletalMeshAsset(FaceComponent) und Folgeknoten eingehängt")
dsl = str(BT.read_graph_dsl(g))
i = dsl.find("UseUnbakedScalpSkin")
print(dsl[max(0, i - 400):i + 400])
if i < 0 or "AttachComponentToComponent" not in dsl[i:i + 400]:
    raise RuntimeError(f"{TAG}: Aufruf-Kette unerwartet (UseUnbakedScalpSkin gefolgt von AttachComponentToComponent erwartet) – NICHT gespeichert, Editor-Neustart ohne Speichern")

# c) BodyMesh-Vorlage nicht in der Strahlverfolgung
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    if str(lib.get_variable_name(d)) == "BodyMesh":
        o = lib.get_object(d)
        print(f"{TAG} c) BodyMesh visible_in_ray_tracing {o.get_editor_property('visible_in_ray_tracing')} → False")
        o.set_editor_property("visible_in_ray_tracing", False)

BT.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
print(f"{TAG} fertig – Prüfung: Tools/u5_u3_check_haar.py, Bilder u3_06_haar_3m/vorn/seite.png")
