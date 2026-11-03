# Nachtest Pfosten 03.11. (S7even: „jede Länge muss im Symbol unterscheidbar sein“): Symbole der Balken 1 m und 2 m (Stroh, Holz, Stein) stehend im Maßstab des Pfeiler-Symbols
# (der Pfeiler füllt die Höhe, 2 m und 1 m kürzer und unten stehend). Modell und Stauchung aus Tools/hausteile_plan.py (MESH, KORREKTUR).
# Aufruf: ue_remote.py "G:/Game/Tools/render_balken_symbole.py" --project Ash --timeout 600   (Editor offen, kein Play). Pfad und Spalte Icon bleiben gleich.
import os
import sys

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
os.environ["ASH_ICON_NUR_MODELL"] = "1"   # L_AshTests_V2: der Himmel deckt sonst die ganze Aufnahme
os.environ["ASH_EXPOSURE"] = "13.5"   # Nachthimmel der Karte, sonst schwarz
# 03.11. spätabends (S7even): stehend wie der Pfeiler, im Maßstab des Pfeiler-Symbols (Kamera und Zoom wie für den Pfeiler der Stufe), unten stehend
os.environ["ASH_ICON_RADIUS"] = "118"   # Ausschnitt wie im Pfeiler-Symbol: 305 cm Pfeiler = rund 217 Bildpunkte hoch (gemessen an T_AshIcon_Ash_Build_Pillar)
sys.argv = ["render_icons.py", ",".join(f"{gegenstand(f, s)}={modell(f, s)}#sz={korrektur(f, s)[0][2]};rahmen={modell('pillar01', s)}" for f, s in teile() if f.startswith("beam"))]
exec(compile(open("G:/Game/Tools/render_icons.py", encoding="utf-8").read(), "render_icons.py", "exec"))
