"""Bogen-Haltung im laufenden Spiel festhalten, damit S7even Hand-Sockel (AshGriff_Bogen_<Jagd|Holz|Lang|Legende>) und Griffpunkte live einstellen kann
(S7even 18.10.). Die Figur bleibt im Zielen/Spannen, auch wenn die Maus frei ist (Shift+F1) und im Editor gearbeitet wird.
Aufruf im Editor während Play: Output Log -> unten links „Cmd“ -> eingeben:  py G:/Game/Tools/bogen_vorschau.py zielen
  zielen   Bogen heben und zielend halten
  spannen  zielen und spannen (hält ~9 s, dann lässt die Figur von selbst ab – Befehl wiederholen)
  aus      Spannen und Zielen beenden (kein Pfeil)"""
import sys
import unreal

TAG = "ASH-VORSCHAU"
BEFEHL = next((a for a in sys.argv[1:] if not a.endswith(".py")), "zielen")
welten = unreal.EditorLevelLibrary.get_pie_worlds(False)
if not welten:
    raise RuntimeError(f"{TAG}: Play läuft nicht – erst Play starten und den Bogen in die Hand nehmen")
welt = sorted(welten, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]
pc = unreal.GameplayStatics.get_player_controller(welt, 0)
figur = pc.get_controlled_pawn()
man = next(c for c in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in c.get_class().get_name())
hotbar = man.get_editor_property("PlayerHotbar")
platz = man.get_editor_property("SelectedHotbarSlot")
bogen = next((c for c in figur.get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshBogen"), None)
if not bogen or bogen.get_editor_property("Zustand") < 1:
    raise RuntimeError(f"{TAG}: kein Bogen in der Hand")
if BEFEHL in ("zielen", "spannen"):
    man.call_method("TryHotbarSlotSubInteraction_Server", (False, platz))
if BEFEHL == "spannen":
    figur.call_method("ItemMainInteraction", (False, hotbar, platz))
if BEFEHL == "aus":
    # Spannen ohne Schuss abbrechen (wie Ausweichen beim Spannen), dann Zielen lösen
    if bogen.get_editor_property("Zustand") >= 3:
        bogen.call_method("BgAbbrechen")
    man.call_method("TryHotbarSlotSubInteraction_Server", (True, platz))
print(TAG, BEFEHL, "– Platz", platz, "Zustand", bogen.get_editor_property("Zustand"))
