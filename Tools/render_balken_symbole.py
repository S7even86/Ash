# Nachtest Pfosten 03.11. (S7even: „jede Länge muss im Symbol unterscheidbar sein“): Symbole der Balken 1 m und 2 m (Stroh, Holz, Stein) stehend im Maßstab des Pfeiler-Symbols
# (der Pfeiler füllt die Höhe, 2 m und 1 m kürzer und unten stehend). Modell und Stauchung aus Tools/hausteile_plan.py (MESH, KORREKTUR).
# Farbe (S7even: „farblich anders als das Icon des alten“): Licht der Testkarte ist bläulich; Belichtung 15,3 und je Stufe ein Kanalfaktor, gemessen als
# Mittelwert des alten Pfeiler-Symbols geteilt durch einen Pfeiler, der mit genau diesen Einstellungen gerendert wurde (03.11.).
# Aufruf: ue_remote.py "G:/Game/Tools/render_balken_symbole.py" --project Ash --timeout 600   (Editor offen, kein Play). Pfad und Spalte Icon bleiben gleich.
import os
import sys

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
os.environ.pop("ASH_ICON_KEIN_IMPORT", None)   # Schalter gelten im Editor für alle späteren Läufe
os.environ["ASH_ICON_NUR_MODELL"] = "1"   # L_AshTests_V2: der Himmel deckt sonst die ganze Aufnahme
os.environ["ASH_EXPOSURE"] = "15.3"   # Nachthimmel der Karte, sonst zu dunkel
# 03.11. spätabends (S7even): stehend wie der Pfeiler, im Maßstab des Pfeiler-Symbols (Kamera und Zoom wie für den Pfeiler der Stufe), unten stehend
os.environ["ASH_ICON_RADIUS"] = "118"   # Ausschnitt wie im Pfeiler-Symbol: 305 cm Pfeiler = rund 217 Bildpunkte hoch (gemessen an T_AshIcon_Ash_Build_Pillar)
FARBE = {"Prim": "0.74,0.53,0.28", "Holz": "0.64,0.46,0.24", "Stein": "0.57,0.47,0.31"}   # zweiter Schritt: Balken-Mittel ans Pfeiler-Mittel nachgezogen
QUELLE = open("G:/Game/Tools/render_icons.py", encoding="utf-8").read()
EINTRAEGE = {stufe: ",".join(f"{gegenstand(f, s)}={modell(f, s)}#sz={korrektur(f, s)[0][2]};rahmen={modell('pillar01', s)}"
                             for f, s in teile() if f.startswith("beam") and s == stufe) for stufe in STUFEN}   # vorher: render_icons überschreibt V (Modellordner)
for stufe in STUFEN:
    os.environ["ASH_ICON_FARBE"] = FARBE[stufe]
    sys.argv = ["render_icons.py", EINTRAEGE[stufe]]
    exec(compile(QUELLE, "render_icons.py", "exec"))
for k in ("ASH_ICON_FARBE", "ASH_ICON_RADIUS", "ASH_ICON_NUR_MODELL", "ASH_EXPOSURE"):
    os.environ.pop(k, None)
