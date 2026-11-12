# ed23: Pruef-Code als Standardwert von SAV_Customization.AshFigurCode (nur im Speicher, nie speichern). Aufruf: ed23_cdo.py setzen|zurueck
import sys
import unreal
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Save/SAV_Customization.SAV_Customization_C"))
CODE = [0, 0, 2, 4, 1, 4, 0, 3]
modus = sys.argv[1]
cdo.set_editor_property("AshFigurCode", CODE if modus == "setzen" else [])
print("ED23 CDO AshFigurCode =", list(cdo.get_editor_property("AshFigurCode")))
