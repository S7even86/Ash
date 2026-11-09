# U5 u3 Schritt 6c Wimpern (Überwacher-Ja 09.11. 23:16): UMPS legt im Metahuman-Zweig nur Haar, Bart und Brauen an. Eigene Groom-Komponente
# „EyelashesComponent“ am Gesicht, Groom Eyelashes_S_Sparse (Kopf K1, ash_figur_grooms.csv „Wimpern“) mit passender Bindung (Bindung je Kopf in u6
# aus der CSV). Weg wie UMPS (Remove Old Component → Add Groom Component → Set Groom Asset → Set Binding Asset → an die FaceComponent), als eigene
# Funktion UpdateEyelashes in ThirdPersonCharacter, aufgerufen hinter UseUnbakedScalpSkin im Metahuman-Zweig von Update Customization (so ist sie
# bei jedem Spieler und nach jedem Sichtwechsel da). Räumt den verwaisten UseUnbakedScalpSkin-Knoten aus dem ersten 06-Lauf weg. Mehrfach ausführbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_06c_wimpern.py" --project Ash --timeout 180
import csv
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U3-06c"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
VAR = "EyelashesComponent"

# Groom + Material aus der Tabelle (Kopf_K1, Wimpern), Bindung: die, deren „groom“ auf dieses Asset zeigt und deren Ziel der K1-Kopf ist
zeile = next(r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")) if r["kopf"] == "Kopf_K1" and r["groom"] == "Wimpern")
GROOM = zeile["asset"]
MATS = [m for m in zeile["materialien"].split(";") if m]
kopf_k1 = next(r["asset"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8")) if r["row"] == "Kopf_K1")
kandidaten = ["/Game/Ash/Characters/MetaHumans/Grooms/Bindings/Eyelashes_S_Sparse_Kopf_K1", GROOM + "_Binding"]
BINDUNG = None
for k in kandidaten:
    if not eal.does_asset_exist(k):
        continue
    b = unreal.load_asset(k)
    g_, z_ = b.get_editor_property("groom"), b.get_editor_property("target_skeletal_mesh")
    print(f"{TAG} Bindung {k.rsplit('/', 1)[1]}: Groom {g_.get_path_name().split('.')[0] if g_ else None} | Ziel {z_.get_name() if z_ else None}")
    if g_ and g_.get_path_name().split(".")[0] == GROOM and z_ and z_.get_path_name().split(".")[0] == kopf_k1:
        BINDUNG = k
        break
if BINDUNG is None:
    raise RuntimeError(f"{TAG}: keine Bindung passt zu Groom {GROOM} und Kopf {kopf_k1} – nichts gebaut")
groom = unreal.load_asset(GROOM)
mats = [unreal.load_asset(m) for m in MATS if eal.does_asset_exist(m)]
if mats:
    gruppen = groom.get_editor_property("hair_groups_materials")
    neu = unreal.Array(unreal.HairGroupsMaterial)
    for g in gruppen:
        e = unreal.HairGroupsMaterial()
        e.set_editor_property("slot_name", g.get_editor_property("slot_name"))
        e.set_editor_property("material", mats[0])
        neu.append(e)
    if [x.get_editor_property("material") for x in gruppen] != [x.get_editor_property("material") for x in neu]:
        groom.modify()
        groom.set_editor_property("hair_groups_materials", neu)
        eal.save_loaded_asset(groom, only_if_is_dirty=False)
    print(f"{TAG} Groom {groom.get_name()} Materialien: {[x.get_editor_property('material').get_name() for x in groom.get_editor_property('hair_groups_materials')]}")


def ref(pfad):
    return f'"{pfad}.{pfad.rsplit("/", 1)[1]}"'


bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
graphen = {g.get_name(): g for g in BT.list_graphs(bp)}
# Variable
cdo = unreal.get_default_object(bp.generated_class())
try:
    cdo.get_editor_property(VAR)                      # get_variable_category liefert für fehlende Variablen nur "" (23:19)
    print(f"{TAG} Variable {VAR} vorhanden")
except Exception:
    ok = False
    print(f"{TAG} add_object_variable: {(BT.add_object_variable.__doc__ or '').strip()[:500]}")
    for args in ((bp, VAR, unreal.GroomComponent.static_class()), (bp, VAR, unreal.load_class(None, "/Script/HairStrandsCore.GroomComponent")),
                 (bp, VAR, unreal.SoftClassPath("/Script/HairStrandsCore.GroomComponent"))):   # Python-Typ geht nicht, UClass nötig (23:20)
        try:
            BT.add_object_variable(*args)
            ok = True
            break
        except Exception as e:  # noqa: BLE001
            print(f"{TAG} add_object_variable{args[1:]}: {str(e)[:120]}")
    if not ok:
        raise RuntimeError(f"{TAG}: Variable {VAR} nicht anlegbar")
    BT.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.get_editor_property(VAR)
    print(f"{TAG} Variable {VAR} (GroomComponent) angelegt")


def fn_text(aufruf):
    return ("(fn UpdateEyelashes ()\n"
            "  ; Wimpern (Ueberwacher-Ja 09.11.): UMPS kennt nur Haar, Bart, Brauen -> eigene Groom-Komponente am Gesicht, Bindung Kopf K1 (u6: je Kopf aus der CSV)\n"
            f"  ({aufruf}|RemoveOldComponent false (Variables|Default|Get{VAR}))\n"
            f"  (Variables|Default|Set{VAR} (Groom|AddGroomComponent true 0))\n"
            f"  (Groom|SetGroomAsset (Variables|Default|Get{VAR}) {ref(GROOM)})\n"
            f"  (Groom|SetBindingAsset (Variables|Default|Get{VAR}) {ref(BINDUNG)})\n"
            f"  (Transformation|AttachComponentToComponent (Variables|Default|Get{VAR}) (Variables|Default|GetFaceComponent) \"None\" \"SnapToTarget\" \"SnapToTarget\" \"SnapToTarget\" false))")


if "UpdateEyelashes" not in graphen:
    BT.add_function_graph(bp, "UpdateEyelashes")
    graphen = {g.get_name(): g for g in BT.list_graphs(bp)}
fn = graphen["UpdateEyelashes"]
if "SetBindingAsset" not in str(BT.read_graph_dsl(fn)):
    for aufruf in ("Default", "CallFunction"):
        ergebnis = BT.write_graph_dsl(fn, fn_text(aufruf))
        print(f"{TAG} write_graph_dsl ({aufruf}|RemoveOldComponent): {str(ergebnis)[:300]}")
        if "SetBindingAsset" in str(BT.read_graph_dsl(fn)):
            break
dsl_fn = str(BT.read_graph_dsl(fn))
print(dsl_fn)
for muss in ("RemoveOldComponent", "AddGroomComponent", "SetGroomAsset", "SetBindingAsset", "AttachComponentToComponent", "Eyelashes_S_Sparse"):
    if muss not in dsl_fn:
        raise RuntimeError(f"{TAG}: Funktion unvollständig ({muss} fehlt) – NICHT gespeichert, Editor ohne Speichern schließen")

# Aufruf hinter UseUnbakedScalpSkin; verwaisten Knoten (ohne Exec-Verbindung, erster 06-Lauf) löschen
g = graphen["Update Customization"]
scalp = BT.find_nodes(g, "UseUnbakedScalpSkin")
verbunden = []
for k in scalp:
    info = BT.get_node_infos([k])[0]
    exe = next((p for p in info.input_pins if str(p.name) in ("execute", "exec")), None)
    if exe is not None and len(list(exe.connected_pins)) == 0:
        BT.delete_node(k)
        print(f"{TAG} verwaisten Knoten {k.get_name()} gelöscht")
    else:
        verbunden.append(k)
if len(verbunden) != 1:
    raise RuntimeError(f"{TAG}: UseUnbakedScalpSkin-Aufruf nicht eindeutig ({len(verbunden)}) – nichts eingehängt")
if "UpdateEyelashes" in str(BT.read_graph_dsl(g)):
    print(f"{TAG} Aufruf UpdateEyelashes vorhanden")
else:
    info = BT.get_node_infos(verbunden)[0]
    then_pin = next(p for p in info.output_pins if str(p.name) == "then")
    ziele = list(then_pin.connected_pins)
    if len(ziele) != 1:
        raise RuntimeError(f"{TAG}: then-Pin von UseUnbakedScalpSkin hat {len(ziele)} Verbindungen")
    neu = BT.get_node_infos([BT.create_node(g, "CallFunction|UpdateEyelashes", unreal.IntPoint(2200, 800))])[0]
    exec_pin = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
    neu_then = next(p for p in neu.output_pins if str(p.name) == "then")
    BT.break_pins(then_pin.pin_id, ziele[0])
    BT.connect_pins(then_pin.pin_id, exec_pin.pin_id)
    BT.connect_pins(neu_then.pin_id, ziele[0])
    print(f"{TAG} Aufruf UpdateEyelashes zwischen UseUnbakedScalpSkin und Folgeknoten eingehängt")
dsl = str(BT.read_graph_dsl(g))
i = dsl.find("UpdateEyelashes")
print(dsl[max(0, i - 200):i + 300])
if i < 0 or "AttachComponentToComponent" not in dsl[i:i + 300] or dsl.count("UseUnbakedScalpSkin") != 1:
    raise RuntimeError(f"{TAG}: Aufruf-Kette unerwartet – NICHT gespeichert, Editor ohne Speichern schließen")
BT.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} ThirdPersonCharacter kompiliert und gespeichert; schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
