# Handtest Bauteile Punkt 3 (S7even 02.11.: Ja zu eigenen Symbolen): T_AshIcon_Ash_Build_ZaunTor und _ZaunTor_Stein. Das Tor ist Pfosten plus Geländerfeld, render_icons.py rendert hier die Klasse statt eines Modells, mit halb offenem Feld, sonst sähe es aus wie der Zaun.
# Aufruf: ue_remote.py "G:/Game/Tools/render_weidetor_symbole.py" --project Ash --timeout 300   (Editor offen, kein Play). Danach die Spalte Icon in DT_Items, DT_Blueprints, DT_BuildingObjects.
import os
import sys

os.environ["ASH_ICON_NUR_MODELL"] = "1"   # L_AshTests_V2: der Himmel deckt sonst die ganze Aufnahme
os.environ["ASH_EXPOSURE"] = "13.5"   # Nachthimmel der Karte, sonst schwarz
os.environ["ASH_ICON_MITTIG"] = "1"   # Tor liegt nicht mittig in seinen Grenzen, sonst angeschnitten
sys.argv = ["render_icons.py", "Ash_Build_ZaunTor=/Game/Ash/Systems/Farming/BP_AshZaunTor,Ash_Build_ZaunTor_Stein=/Game/Ash/Systems/Farming/BP_AshZaunTorStein"]
src = open("G:/Game/Tools/render_icons.py", encoding="utf-8").read()
a = '''        failed.append((row, "spawn")); print(f"{TAG} {row}: Modell {mesh_path} nicht spawnbar"); continue
'''
assert src.count(a) == 1
src = src.replace(a, a + '''    for c in act.get_components_by_class(unreal.SceneComponent):
        if c.get_name().startswith("GateAxis"):
            c.add_local_rotation(unreal.Rotator(roll=0, pitch=0, yaw=-45), False, False)
''')
exec(compile(src, "render_icons.py", "exec"))
