# Nachtest Pfosten 03.11. (S7even: „jede Länge muss im Symbol unterscheidbar sein“): Symbole der Balken 1 m und 2 m (Stroh, Holz, Stein) liegend in festem Maßstab,
# der 2-m-Balken füllt das Bild, der 1-m-Balken ist halb so lang. Modell und Stauchung aus Tools/hausteile_plan.py (MESH, KORREKTUR).
# Aufruf: ue_remote.py "G:/Game/Tools/render_balken_symbole.py" --project Ash --timeout 600   (Editor offen, kein Play). Pfad und Spalte Icon bleiben gleich.
import os
import sys

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
os.environ["ASH_ICON_NUR_MODELL"] = "1"   # L_AshTests_V2: der Himmel deckt sonst die ganze Aufnahme
os.environ["ASH_EXPOSURE"] = "13.5"   # Nachthimmel der Karte, sonst schwarz
os.environ["ASH_ICON_RADIUS"] = "90"   # fester Ausschnitt: der 2-m-Balken füllt das Bild, 1 m halb so lang
sys.argv = ["render_icons.py", ",".join(f"{gegenstand(f, s)}={modell(f, s)}#sz={korrektur(f, s)[0][2]};pitch=90" for f, s in teile() if f.startswith("beam"))]
exec(compile(open("G:/Game/Tools/render_icons.py", encoding="utf-8").read(), "render_icons.py", "exec"))
