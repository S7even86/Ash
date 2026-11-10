# U5 u5.5/5.6 (10.11. nachts): Haut-Masken je Kleidungsstück. Funktion KleidungMasken(Chest Legs Feet Hands) in AC_AshKleidung:
#   je Platz die Zeile in Zeilen suchen → Maske aus Masken (leer = Weiss) auf den Körper (BodyMesh, MI_Body_Baked, Parameter AshMask_Body/Legs/
#   Feet/Hands per SetTextureParameterValueOnMaterials); Legs leer → BrucheMaske (Knie) statt Weiss (u5.6: die Bruche ist die Standard-Hose,
#   UMPS blendet sie beim Anlegen einer Hose über das Standard-Bottom ohnehin aus). Aufruf aus BPC_PlayerComponent hinter dem Ereignis
#   „ApplyArmor (PlayerArmor)“ (läuft lokal nach OnRep_Player Armor und auf dem Server): Owner → AshKleidung → KleidungMasken mit den IDs aus
#   S_PlayerArmor (Vest = Hands, Plan Frage 3). Kein Netzereignis. DSL-Regeln aus u6 (eindeutige Namen, benannte Pins, bind einmalig).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u5_03_masken.py" --project Ash --timeout 300
import sys
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)

TAG = "ASH-U5-03"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
ac = unreal.load_asset("/Game/Ash/Characters/Player/Kleidung/AC_AshKleidung")
AC_C = "/Game/Ash/Characters/Player/Kleidung/AC_AshKleidung.AC_AshKleidung_C"
L = lambda n: f"(Variables|Ash|Kleidung|Listen|Get{n})"
F = lambda n: f"(Variables|Ash|Kleidung|Get{n})"
OK = lambda x: f'(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName {x}) "None")'


def platz(name, param, leer):
    # Maske für einen Platz: Zeile gefunden und Maske gesetzt → Maske, sonst `leer`; gesetzt an der dynamischen Instanz des Körper-Slots 0
    return f"""
  (bind i{name} (Utilities|Array|FindItem {L("Zeilen")} {name}))
  (bind m{name} (select (>= i{name} 0) (Utilities|Array|Get(acopy) {L("Masken")} (Math|Integer|Max(Integer) i{name} 0)) {leer}))
  (bind t{name} (select {OK(f"m{name}")} m{name} {leer}))
  (Rendering|Material|SetTextureParameterValue (Variables|Default|GetMid) "{param}" (Utilities|Casting|CastToTexture t{name}))"""


MASKEN = f"""(fn KleidungMasken (Chest Legs Feet Hands)
  ; Haut-Masken am Körpermaterial je angelegtem Stück; ohne Stück weiß, ohne Hose die Bruche-Maske (Knie).
  ; Es gibt kein SetTextureParameterValueOnMaterials → dynamische Instanz von Slot 0 (MI_Body_Baked) einmal anlegen und merken
  (if {OK("(Variables|Default|GetBody)")}
    (bind m0 (Rendering|Material|GetMaterial (Variables|Default|GetBody) 0))
    (bind mid0 (Utilities|Casting|CastToMaterialInstanceDynamic :Object m0))
    (if {OK("mid0")}
      (Variables|Default|SetMid mid0)
      (else
        (Variables|Default|SetMid (Rendering|Material|CreateDynamicMaterialInstance (Variables|Default|GetBody) 0 m0))))
    {platz("Chest", "AshMask_Body", F("Weiss"))}
    {platz("Legs", "AshMask_Legs", F("BrucheMaske"))}
    {platz("Feet", "AshMask_Feet", F("Weiss"))}
    {platz("Hands", "AshMask_Hands", F("Weiss"))}))"""

VERBINDEN = """(fn KleidungVerbinden (Body)
  (Variables|Default|SetBody Body))"""

bt_dsl.ensure_vars(ac, [("Mid", unreal.MaterialInstanceDynamic.static_class(), {"category": "Default"})])
bt_dsl.write_fn(ac, "KleidungVerbinden", [("Body", unreal.SkeletalMeshComponent.static_class())], VERBINDEN, muss=("SetBody",))
bt_dsl.write_fn(ac, "KleidungMasken", [("Chest", "name"), ("Legs", "name"), ("Feet", "name"), ("Hands", "name")], MASKEN,
                muss=("AshMask_Body", "AshMask_Legs", "AshMask_Feet", "AshMask_Hands", "BrucheMaske"))
eal.save_loaded_asset(ac, only_if_is_dirty=False)
print(f"{TAG} AC_AshKleidung: KleidungVerbinden, KleidungMasken geschrieben und gespeichert")

# --- Anbindung in BPC_PlayerComponent: hinter dem Ereignis ApplyArmor (PlayerArmor) ---
pc = unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerComponent")
eg = BT.get_graph(pc, "EventGraph")
alle = BT.find_nodes(eg, "")
infos = BT.get_node_infos(alle)
schon = [k for k, i in zip(alle, infos) if "KleidungMasken" in str(getattr(i, "type_id", ""))]
if schon:
    print(f"{TAG} Aufruf KleidungMasken schon im EventGraph ({len(schon)})")
else:
    # eigene Hilfsfunktion in BPC_PlayerComponent: Kleidungs-Bauteil des Besitzers holen, verbinden, Masken setzen
    HILFE = f"""(fn AshKleidungMasken (PlayerArmor)
  (bind (Head Chest Legs Feet Backpack Vest Mask) (Utilities|Struct|BreakSPlayerArmor PlayerArmor))
  (bind ch (Utilities|Casting|CastToCharacter :Object (Components|GetOwner)))
  (if {OK("ch")}
    (bind kl (Utilities|Casting|CastToAC_AshKleidung :Object (Actor|GetComponentbyClass :self ch :ComponentClass "{AC_C}")))
    (if {OK("kl")}
      (Class|ACAshKleidung|KleidungVerbinden :self kl :Body (Utilities|Casting|CastToSkeletalMeshComponent :Object (Class|ThirdPersonCharacter|GetBodyMesh :self (Utilities|Casting|CastToThirdPersonCharacter :Object ch))))
      (Class|ACAshKleidung|KleidungMasken :self kl :Chest Chest :Legs Legs :Feet Feet :Hands Vest))))"""
    dsl = bt_dsl.write_fn(pc, "AshKleidungMasken", [("PlayerArmor", unreal.load_asset("/Game/Ash/Core/Structs/S_PlayerArmor"))], HILFE,
                          muss=("KleidungMasken", "KleidungVerbinden"))
    i = dsl.find("BreakSPlayerArmor")
    print(f"{TAG} Zerlegung: {dsl[max(0, i - 120):i + 40].replace(chr(10), ' ')}")
    # Aufruf hinter „Apply Armor Meshes“ (einziger Aufruf im Ereignis ApplyArmor; ein Ereignisknoten hat keinen execute-Eingang für hook_after)
    alle = BT.find_nodes(eg, "")
    infos = BT.get_node_infos(alle)
    meshes = [(k, i) for k, i in zip(alle, infos) if "ApplyArmorMeshes" in str(getattr(i, "type_id", ""))]
    if len(meshes) != 1:
        raise RuntimeError(f"{TAG}: ApplyArmorMeshes-Aufrufe: {len(meshes)}")
    quelle_pin = next(p for p in meshes[0][1].input_pins if "Armor" in str(p.name))
    quelle = list(quelle_pin.connected_pins)
    if len(quelle) != 1:
        raise RuntimeError(f"{TAG}: Struktur-Eingang von ApplyArmorMeshes hat {len(quelle)} Quellen")
    then = next(p for p in meshes[0][1].output_pins if str(p.name) == "then")
    typen = [str(x) for x in BT.find_node_types(eg, "AshKleidungMasken")]
    print(f"{TAG} Knotentypen für den Aufruf: {typen}")
    typ = next((t for t in typen if "AshKleidungMasken" in t), None)
    if typ is None:
        raise RuntimeError(f"{TAG}: kein Knotentyp für AshKleidungMasken (Blueprint kompiliert?)")
    if list(then.connected_pins):
        neu, _ = bt_dsl.hook_after(eg, "ApplyArmorMeshes", typ, (2600, 900))
    else:   # ApplyArmorMeshes ist der letzte Knoten der Kette → einfach anhängen
        neu = BT.get_node_infos([BT.create_node(eg, typ, unreal.IntPoint(2600, 900))])[0]
        BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) in ("execute", "exec")).pin_id)
    ziel = next(p for p in neu.input_pins if str(p.name) == "PlayerArmor")
    BT.connect_pins(quelle[0], ziel.pin_id)
    print(f"{TAG} Aufruf hinter ApplyArmorMeshes eingehängt, PlayerArmor von derselben Quelle ({quelle_pin.name})")
    # Reihenfolge der Struktur-Felder prüfen (Zerlegung ist positional: Head Chest Legs Feet Backpack Vest Mask erwartet)
    hg = BT.get_graph(pc, "AshKleidungMasken")
    for k, i in zip(BT.find_nodes(hg, ""), BT.get_node_infos(BT.find_nodes(hg, ""))):
        if "BreakSPlayerArmor" in str(getattr(i, "type_id", "")):
            print(f"{TAG} Break-Pins: {[str(p.name).split('_')[0] for p in i.output_pins]}")
    _, n0 = bt_dsl.compile_errors(pc.get_name())
    BT.compile_blueprint(pc)
    fehler, _ = bt_dsl.compile_errors(pc.get_name(), n0)
    if fehler:
        raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} – NICHT gespeichert")
    eal.save_loaded_asset(pc, only_if_is_dirty=False)
    print(f"{TAG} BPC_PlayerComponent gespeichert (danach ABP_SPFP_Manny_FirstPerson neu kompilieren, Lehre u3)")
print(f"{TAG} PASSED")
