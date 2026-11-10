# U5 u4.2 (trocken vorbereitet 09.11. nachts, nicht gelaufen): Kamera der Ich-Sicht an die Augen des Ash-Körpers.
# UMPS (Set ViewMode, EventGraph ThirdPersonCharacter): hängt den CameraBoom in der Ich-Sicht an den Träger „Mesh“, Sockel „head“, Arm 0,
# Boom +6 cm, FollowCamera +3 cm. Ash: Sockel „AshEyes“ am Kopf des Körper-Meshes (Augenmitte, Werte aus add_first_person.mjs:
# x 6,7 / y 9,1 im Kopfknochen-Raum), Kamera dorthin, Versätze 0. EyeMaxForward (30 cm, Blick nach unten) erst nach der Prüfung, falls nötig.
# Schritte: a) Sockel an SKM_MH_Ash_M_BodyMesh (und _F) anlegen, b) Pin-Chirurgie am Attach-Knoten (Parent ← BodyMesh-Getter, Socket „AshEyes“),
# c) die beiden SetRelativeLocation-Literale (6,0,0 / 3,0,0) auf 0 setzen. Abbruch, wenn der Attach-Knoten mit Sockel „head“ nicht eindeutig ist.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_02_kamera_auge.py" --project Ash --timeout 120
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ASH-U4-02"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
AUGE = unreal.Vector(6.7, 9.1, 0.0)

# a) Sockel AshEyes
for pfad in ("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh", "/Game/MetaHumans/MH_Ash_F/Body/SKM_MH_Ash_F_BodyMesh"):
    if not eal.does_asset_exist(pfad):
        print(f"{TAG} fehlt: {pfad}")
        continue
    mesh = unreal.load_asset(pfad)
    if mesh.find_socket("AshEyes") is not None:                 # „sockets“ ist geschützt → find_socket/add_socket (10.11.)
        print(f"{TAG} {mesh.get_name()}: Sockel AshEyes vorhanden")
        continue
    s = unreal.SkeletalMeshSocket(outer=mesh)
    s.set_editor_property("socket_name", "AshEyes")
    s.set_editor_property("bone_name", "head")
    s.set_editor_property("relative_location", AUGE)
    mesh.modify()
    mesh.add_socket(s, False)
    eal.save_loaded_asset(mesh, only_if_is_dirty=False)
    if mesh.find_socket("AshEyes") is None:
        raise RuntimeError(f"{TAG}: Sockel AshEyes an {mesh.get_name()} nicht angelegt")
    print(f"{TAG} {mesh.get_name()}: Sockel AshEyes am Knochen head ({AUGE}) angelegt, gespeichert")

# b) Attach-Knoten im EventGraph: CameraBoom → Mesh "head"  ⇒  CameraBoom → BodyMesh "AshEyes"
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
g = {x.get_name(): x for x in BT.list_graphs(bp)}["EventGraph"]
kandidaten = []
alle = BT.find_nodes(g, "")                                  # find_nodes(Name) findet Engine-Funktionen nicht; über type_id der Knoten-Infos suchen (10.11.)
infos = BT.get_node_infos(alle)
for k, info in zip(alle, infos):
    if str(getattr(info, "type_id", "")) != "Transformation|AttachComponentToComponent":
        continue
    pins = {str(p.name): p for p in info.input_pins}
    if "SocketName" in pins and str(pins["SocketName"].value) in ("head", "AshEyes"):
        kandidaten.append((k, info, pins))
if len(kandidaten) != 1:
    raise RuntimeError(f"{TAG}: Attach-Knoten mit Sockel „head“ nicht eindeutig ({len(kandidaten)}); von Hand: Set ViewMode → Attach Component To Component (CameraBoom) Parent = BodyMesh, Socket = AshEyes")
k, info, pins = kandidaten[0]
if str(pins["SocketName"].value) != "AshEyes":
    parent = pins["Parent"]
    for c in list(parent.connected_pins):
        BT.break_pins(c, parent.pin_id)
    getter = BT.get_node_infos([BT.create_node(g, "Variables|Default|GetBodyMesh", unreal.IntPoint(-400, 0))])[0]
    BT.connect_pins(next(p for p in getter.output_pins if str(p.name) != "self").pin_id, parent.pin_id)
    BT.set_pin_value(pins["SocketName"].pin_id, "AshEyes")
    print(f"{TAG} Attach-Knoten: Parent ← BodyMesh, Socket ← AshEyes")

# c) Versätze 6/3 cm → 0 (nur die beiden Literale im Ich-Sicht-Zweig)
n = 0
for k, info in zip(alle, infos):
    if str(getattr(info, "type_id", "")) != "Transformation|SetRelativeLocation":
        continue
    pins = {str(p.name): p for p in info.input_pins}
    wert = str(pins["NewLocation"].value) if pins.get("NewLocation") else ""
    if wert.replace(" ", "").startswith(("6.000000,0.000000,0.0", "3.000000,0.000000,0.0")):
        BT.set_pin_value(pins["NewLocation"].pin_id, "0.000000,0.000000,0.000000")
        n += 1
print(f"{TAG} Versatz-Literale auf 0 gesetzt: {n} (erwartet 2)")
dsl = str(BT.read_graph_dsl(g))
i = dsl.find("AshEyes")
print(dsl[max(0, i - 300):i + 200])
if i < 0:
    raise RuntimeError(f"{TAG}: AshEyes nicht in der DSL – NICHT gespeichert")
BT.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} ThirdPersonCharacter kompiliert und gespeichert (danach ABP_SPFP_Manny_FirstPerson neu kompilieren – TRASH-Flut); schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
