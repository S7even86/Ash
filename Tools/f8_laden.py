import sys
sys.path.insert(0, "G:/Game/Tools")
import ed57_spiel as S
S.SZENEN["laden"] = ([("P", "unreal.InternationalizationLibrary.set_current_culture('de', False)"), ("K", "P"), ("W", 1.0), ("P", "p = alle('/Game/Ash/UI/Menus/WBP_AshPauseMenu')[0]; [p.call_method('Schritt', (1,)) for _ in range(5)]; p.call_method('Bestaetigen')"), ("W", 1.5)],
              [("P", "for x in alle('/Game/Ash/UI/Menus/WBP_AshSaveWindow'): x.remove_from_parent()"), ("K", "P")])
S.main()
