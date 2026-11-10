# U5 u6.1/u6.2d (10.11. nachts, Nachtentscheidung Überwacher 01:42): AshFigurCode bleibt eigene replizierte Variable in AC_AshFigur und bekommt
# RepNotify → OnRep_AshFigurCode ruft FigurAnwenden mit dem neuen Code (Mitspieler sehen die Wahl, sobald die Variable repliziert ist).
# Die UMPS-Struktur S_PlayerCustomization bleibt unberührt. Wiederholbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_02d_repnotify.py" --project Ash --timeout 120
import sys
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)
TAG = "ASH-U6-02d"
bp = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
BT.set_variable_replication(bp, "AshFigurCode", unreal.BlueprintVariableReplication.REP_NOTIFY)
BT.compile_blueprint(bp)
gs = bt_dsl.graphs(bp)
onrep = next((n for n in gs if n.lower().startswith("onrep") and "ashfigurcode" in n.lower()), None)
print(f"{TAG} Replikation: {BT.get_variable_replication(bp, 'AshFigurCode')} | OnRep-Graph: {onrep}")
if onrep is None:
    onrep = "OnRep_AshFigurCode"
    bt_dsl.ensure_fn(bp, onrep, [])
bt_dsl.ensure_vars(bp, [("InOnRep", "bool", {"category": "Ash|Figur|Intern"})])
bt_dsl.write_fn(bp, onrep, [], f"""(fn {onrep} ()
  ; Code kam über das Netz → anwenden. Merker gegen Rekursion: FigurAnwenden setzt AshFigurCode, und das Setzen einer RepNotify-Variablen
  ; ruft OnRep im Blueprint sofort wieder auf (02:51 Endlosrekursion, Engine trennte die Verbindung)
  (if (not (Variables|Ash|Figur|Intern|GetInOnRep))
    (Variables|Ash|Figur|Intern|SetInOnRep true)
    (CallFunction|FigurAnwenden :Code (Variables|Ash|Figur|GetAshFigurCode))
    (Variables|Ash|Figur|Intern|SetInOnRep false)))""", muss=("FigurAnwenden", "InonRep"))   # Rücklesen schreibt den Variablennamen klein: InonRep
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} PASSED {onrep} geschrieben, gespeichert")
