# ed33: Beleg-Bilder der Kleidungskiste (Schild von aussen, geoeffneter Inhalt) -> H:/ASH/Saved/qa/hm/ed33_*.png
# Nutzt Ablauf und Aufraeumen von ash_fenster_pruefung.py mit eigenen Schritten. Aufruf: python Tools/ed33_beleg.py (L_AshTests offen, kein Play)
import subprocess, sys, time
sys.path.insert(0, "G:/Game/Tools")
import ash_fenster_pruefung as F
QA = "H:/ASH/Saved/qa/hm"
orig = F.editor
def editor(code):
    if "#SHOT:" in code:
        n = code.split("#SHOT:")[1].strip()
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_bild.ps1", f"{QA}/{n}.png", "NetMode"], timeout=60)
        return ""
    return orig(code)
F.editor = editor
F.PRE_ORIG = F.PRE
F.STEPS = [
    ("P", 'goto("AshT_4_Kleidung_Kiste", 520, 0)'), ("C", "Kiste steht im Hof", 'actor("AshT_4_Kleidung_Kiste") is not None'),
    ("P", "#SHOT:ed33_kiste_schild"),
    ("P", 'goto("AshT_4_Kleidung_Kiste", 100, -35)'), ("K", "E"),
    ("C", "Kleidungskiste oeffnet mit E", "offen() and lay() == 2"),
    ("P", "#SHOT:ed33_kiste_offen"),
    ("K", "Tab"),
]
if __name__ == "__main__":
    import os
    open(F.LOCK, "w").write(f"ed33_beleg {os.getpid()}\n")
    try: sys.exit(F.main())
    finally: os.remove(F.LOCK) if os.path.exists(F.LOCK) else None
