# Handtest Bauteile Punkt 13 (03.11., S7even: nach Speichern und Laden zeigen alle Kisten denselben Inhalt). ESRPG BP_Container_Base speichert nur Klasse, Lage
# und LootWasAdded. Beim Laden erzeugt ESRPG jeden Actor mit SaveID >= 0 neu (alle Karten-Actors ohne Init des BP_LevelUpdater), die neue Kiste hat dann die
# Beuteliste des Klassen-Standards (Container_Crate_1). Jetzt kommt die Zeile der Beuteliste als „AshLootRow“ in die gespeicherten Werte und beim Laden zurück.
# Alte Spielstände ohne den Wert lassen die Liste, wie sie ist. Inhalt geöffneter Kisten speichert weiter das Inventar-Bauteil.
# Wiederholbar; speichert nur BP_Container_Base. Aufruf: ue_remote.py "G:/Game/Tools/setup_kiste_beuteliste.py" --project Ash --timeout 120   (Editor offen, kein Play, Oberfläche Englisch)
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from toolset_registry import tool_raising_exceptions

TAG = "ASH-KISTENLISTE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":
    unreal.InternationalizationLibrary.set_current_culture("en", False)
bp = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_Container_Base")
CODE = {
    "GetFormattedVariables_BPI": '''(fn GetFormattedVariables_BPI ()
  (bind (_tabelle _zeile) (Utilities|Struct|BreakDataTableRowHandle (Variables|Container|GetLootHandle)))
  (return (Utilities|Array|MakeArray (SaveLibrary|Conversions|Boolean|FormatBooleanVariableToString "LootWasAdded" (Variables|Container|GetLootWasAdded)))))''',
    "LoadData_BPI": '''(fn LoadData_BPI (SaveData)
  (bind _output_get (Variables|Default|SetLocalSaveData SaveData))
  (for _array_element (Actor|GetComponentsByClass "/Script/Engine.ActorComponent")
    (if (Utilities|DoesObjectImplementInterface _array_element "/Game/EasySurvivalRPG/Blueprints/Interfaces/BPI_SaveData.BPI_SaveData_C")
      (Interfaces|BPISaveData|LoadDataBPI(Message) _array_element (Variables|Default|GetLocalSaveData))))
  (bind (_gefunden _savedata) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) _output_get (Variables|Container|GetSaveID)))
  (bind (_klasse _lage _werte) (Utilities|Struct|BreakSTRSaveDataActor _savedata))
  (bind (_ok_wert _value) (SaveLibrary|Conversions|Boolean|GetFormattedVariableBooleanValue _werte "LootWasAdded"))
  (Variables|Container|SetLootWasAdded _value)
  (bind (_ok _zeile) (SaveLibrary|Conversions|Name|GetFormattedVariableNameValue _werte "AshLootRow"))
  (if _ok
    (bind (_tabelle _alt) (Utilities|Struct|BreakDataTableRowHandle (Variables|Container|GetLootHandle)))
    (Variables|Container|SetLootHandle (Utilities|Struct|MakeDataTableRowHandle _tabelle _zeile)))
  (return true))''',
}
with tool_raising_exceptions():
    for name, code in CODE.items():
        g = BT.get_graph(bp, name)
        for n in BT.find_nodes(g, ""):
            if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
                BT.delete_node(n)
        BT.write_graph_dsl(g, code)
        if name == "GetFormattedVariables_BPI":   # reine Funktion ohne Ablauf (Array|Add liefe nie): zweiter Eingang am MakeArray, die Blueprint-Sprache kennt nur einen
            infos = BT.get_node_infos(BT.find_nodes(g, ""))
            mk = next(i for i in infos if "MakeArray" in str(i.type_id))
            zerl = next(i for i in infos if "BreakDataTableRowHandle" in str(i.type_id))
            pin2 = BT.add_node_pin(mk.node)
            fmt = BT.get_node_infos([BT.create_node(g, "SaveLibrary|Conversions|Name|FormatNameVariabletoString", unreal.IntPoint(200, 300))])[0]
            BT.set_pin_value(next(p for p in fmt.input_pins if str(p.name) == "VariableName").pin_id, "AshLootRow")
            BT.connect_pins(next(p for p in zerl.output_pins if str(p.name) == "RowName").pin_id, next(p for p in fmt.input_pins if str(p.name) == "Value").pin_id)
            BT.connect_pins(next(p for p in fmt.output_pins if str(p.name) == "FormattedVariable").pin_id, pin2)
    BT.compile_blueprint(bp, True)
for name in CODE:
    t = str(BT.read_graph_dsl(BT.get_graph(bp, name)))
    print(TAG, name, ":", t.replace("\n", " ")[:900])
    if "AshLootRow" not in t:
        raise RuntimeError(f"{TAG} {name} ohne AshLootRow, nicht gespeichert")
bp.modify()
print(TAG, "BP_Container_Base gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
