# Lager-Mangel A (11.11., S7even): (1) jede belegte Figur im Lager zeigt den ganzen Koerper (Standard-Kleidung, wenn keine Spielerdaten), (2) sie dreht sich selbst zur Lager-Kamera.
# Ursache (1): Der Koerper kommt im Paket-Pod nur aus ApplyArmor (LoadPlayerData); ohne Spielerdaten bleibt nur das Gesicht (SK_M_Face).
# Loesung ohne Eingriff in Paket-Graphen: neue Funktion AC_AshFigur.KoerperSichern, im Tick hinter FigurAugenBegrenzen eingehaengt (an anderen Besitzern als BP_LobbyPod tut sie nichts).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/hm_lagerfigur.py bauen" --project Ash --timeout 200      (Abschnitte: bauen | pruefen)
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "HM-LAGERFIGUR"
AC = "/Game/Ash/Characters/Player/Figur/AC_AshFigur"
YAW_OFFSET = "180.0"      # Netto-Gier der Figur gegenueber der Blickrichtung zur Kamera (falls das Modell nicht nach +X schaut)
ABSCHNITT = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")

# Ohne Spielerdaten setzt der Paket-Pod die Leader-Pose der Koerperteile nicht (nur ueber LoadPlayerData): sie bleiben in der Referenzpose (abgespreizte Arme, 12.11.).
# Hier: je Teil ohne Leader-Pose die Leader-Pose auf CharacterMesh (die animierte Figur) setzen.
POSE = chr(10).join(
    f"""        (if (not (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Class|SkinnedMeshComponent|GetLeaderPoseComponent :self (Class|BPLobbyPod|Get{t} :self _asbp_lobby_pod))) "None"))
          (Components|SkinnedMesh|SetLeaderPoseComponent :self (Class|BPLobbyPod|Get{t} :self _asbp_lobby_pod) :NewLeaderBoneComponent (Class|BPLobbyPod|GetCharacterMesh :self _asbp_lobby_pod)))"""
    for t in ("Torso", "Bottom", "Feet", "Head", "Backpack", "Vest", "Mask"))

KS = f"""(fn KoerperSichern ()
  ; nur am Lager-Platz: belegt -> ganzer Koerper (ohne Rumpf: ApplyArmor mit leerer Ruestung = Standard-Kleidung) und Blick zur Kamera (nur Gier)
  (Utilities|Casting|CastToBP_LobbyPod :Object (Components|GetOwner)
    (:then
      (if (Class|BPLobbyPod|GetIsOccupied :self _asbp_lobby_pod)
        (if (not (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Components|SkeletalMesh|GetSkeletalMeshAsset (Class|BPLobbyPod|GetTorso :self _asbp_lobby_pod))) "None"))
          (Class|BPLobbyPod|ApplyArmor :self _asbp_lobby_pod :Armor (Utilities|Struct|MakeSPlayerArmor))
          ; ohne Spielerdaten steht im Anim-Blueprint Is Male auf Standard (falsche Haltung, Kopf eingezogen): Standard-Figur ist maennlich
          (Utilities|Casting|CastToABP_LobbyCharacter :Object (Components|SkeletalMesh|GetAnimInstance :self (Class|BPLobbyPod|GetCharacterMesh :self _asbp_lobby_pod))
            (:then (Class|ABPLobbyCharacter|SetIsMale true _asabp_lobby_character))
            (:CastFailed)))
{POSE}
        (bind ziel (Math|Rotator|FindLookatRotation (Transformation|GetActorLocation :self _asbp_lobby_pod) (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))))
        (Transformation|SetActorRotation :self _asbp_lobby_pod :NewRotation (Math|Rotator|MakeRotator 0.0 0.0 (+ (.yaw ziel) {YAW_OFFSET})))
        ; Schild: Charaktername statt Steam-Name (BFL_AshMenuDaten.AnzeigeName; Schalter aus = unveraendert), nur einmal je Name
        (bind pn (Utilities|String|ToString(Text) (Class|BPLobbyPod|GetPlayerName :self _asbp_lobby_pod)))
        (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Class|BPLobbyPod|GetPlayerOwner :self _asbp_lobby_pod)) "None")
          (Utilities|Casting|CastToPlayerController :Object (Pawn|GetController (Class|BPLobbyPod|GetPlayerOwner :self _asbp_lobby_pod))
            (:then
              (bind an (Class|BFLAshMenuDaten|AnzeigeName pn _asplayer_controller))
              (if (and (not (Utilities|String|EqualExactly(String) an pn)) (not (Utilities|String|EqualExactly(String) an (Variables|Default|GetNameGesetzt))))
                (Variables|Default|SetNameGesetzt an)
                (Class|BPLobbyPod|LoadPlayerWidgetInformation _asbp_lobby_pod (Utilities|Text|ToText(String) an) (Class|BPLobbyPod|GetPlayerUniqueID :self _asbp_lobby_pod))))
            (:CastFailed)))))))"""


def eg_hat_haken(b):
    return "KoerperSichern" in str(BT.read_graph_dsl(bt_dsl.graphs(b)["EventGraph"]))


if ABSCHNITT == "bauen":
    b = unreal.load_asset(AC)
    bt_dsl.ensure_vars(b, [("NameGesetzt", "string", {})])
    muss = ("MakeSPlayerArmor", "FindLookAtRotation", "SetActorRotation", "ApplyArmor", "SetLeaderPoseComponent", "SetIsMale")
    dsl = bt_dsl.write_fn(b, "KoerperSichern", [], KS, muss=muss)
    print(TAG, "Funktion geschrieben", len(dsl))
    if not eg_hat_haken(b):
        eg = bt_dsl.graphs(b)["EventGraph"]
        alle = BT.find_nodes(eg, "")      # Tick-Aufruf FigurAugenBegrenzen ist der letzte im Ablauf (then leer): neuen Aufruf dahinter anhaengen
        kn = [k for k, i in zip(alle, BT.get_node_infos(alle)) if "FigurAugenBegrenzen" in str(getattr(i, "type_id", "")) + k.get_name()]
        if len(kn) != 1:
            raise RuntimeError(f"{TAG}: Knoten FigurAugenBegrenzen {len(kn)}x")
        alt = BT.get_node_infos(kn)[0]
        then = next(p for p in alt.output_pins if str(p.name) == "then")
        if len(list(then.connected_pins)) != 0:
            raise RuntimeError(f"{TAG}: then nicht leer")
        neu = BT.get_node_infos([BT.create_node(eg, "CallFunction|KoerperSichern", unreal.IntPoint(1400, 300))])[0]
        exe = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
        BT.connect_pins(then.pin_id, exe.pin_id)
    _, n0 = bt_dsl.compile_errors(b.get_name())
    BT.compile_blueprint(b, True)
    fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
    if fehler or not eg_hat_haken(b):
        raise RuntimeError(f"{TAG}: Fehler {fehler} Haken {eg_hat_haken(b)} - NICHT gespeichert")
    unreal.EditorAssetLibrary.save_loaded_asset(b, only_if_is_dirty=False)
    print(TAG, "PASSED AC_AshFigur gespeichert")
if ABSCHNITT == "pruefen":
    b = unreal.load_asset(AC)
    print(TAG, "Haken", eg_hat_haken(b), "Funktion", "KoerperSichern" in bt_dsl.graphs(b))
