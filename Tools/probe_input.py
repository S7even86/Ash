# Messsonde (nur lesen) für „Tastatur tot nach Laden“ (S7even 09.10.): im laufenden Play ausführen, während der Fehler besteht.
# Zeigt je Play-Welt alle Spielfiguren: Controller, lokal gesteuert, IsSleep, Eingabe aktiv, sowie Fokus/Eingabemodus.
# Aufruf: ue_remote.py G:/Game/Tools/probe_input.py --timeout 30
import unreal

TAG = "ASH-PROBE"
PL = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player").generated_class()
for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
    role = "Server" if unreal.GameplayStatics.get_game_mode(w) else "Mitspieler"
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    print(f"{TAG} {role}: Controller {pc.get_name() if pc else None}, steuert {pc.get_controlled_pawn().get_name() if pc and pc.get_controlled_pawn() else None}, "
          f"MoveIgnored {pc.is_move_input_ignored() if pc else None}, LookIgnored {pc.is_look_input_ignored() if pc else None}")
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, PL):
        ctrl = a.get_controller()
        vals = {}
        for k in ("IsSleep", "IsAlive", "IsInputBlocked"):
            try:
                vals[k] = a.get_editor_property(k)
            except Exception:
                pass
        ics = a.get_components_by_class(unreal.InputComponent)
        print(f"{TAG}   Figur {a.get_name()}: Controller {ctrl.get_name() if ctrl else None}, lokal {a.is_locally_controlled()}, "
              f"Eingabe-Bauteile {len(ics)}, {vals}")
    if pc:
        mc = [c for c in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in c.get_class().get_name()]
        if mc:
            st = {}
            for f in ("HUDIsOpen", "InventoryIsOpen", "SubMenuIsOpen", "DialogueIsOpen", "MapIsOpen", "JournalIsOpen"):
                try:
                    st[f] = mc[0].call_method(f)
                except Exception as ex:
                    st[f] = f"? {ex}"[:40]
            print(f"{TAG}   Fenster-Zustand {st}")
