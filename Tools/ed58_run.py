"""ed58: Wrapper um ed57_lobby/ed57_spiel: Ausgabe nach ui58, acht Groessen. Aufruf: python Tools/ed58_run.py lobby|spiel|bogen <szenen> [--groessen ..] [--de]"""
import sys
sys.path.insert(0, "G:/Game/Tools")
import ed57_lib as L
L.Q = "H:/ASH/Saved/qa/ui58"
L.GROESSEN = ["1024x768", "1280x800", "1920x1200", "1920x1080", "2560x1080", "3440x1440"]
art = sys.argv.pop(1)
if art == "bogen":
    import ed57_bogen as B
    B.Q = L.Q
    B.bogen(); B.befunde()
else:
    import importlib
    M = importlib.import_module("ed57_" + art)
    M.Q = L.Q if hasattr(M, "Q") else None
    M.main()
