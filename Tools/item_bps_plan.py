# Gegenstands-BPs (Spec docs/superpowers/specs/2026-10-08-eigene-gegenstands-bps-design.md). Liste der Gegenstände mit eigenem BP.
# Startwerte (Modell, Griff, Versatz) kommen nur beim ANLEGEN aus ash_meshes.csv / building_meshes_plan.py – danach ist der BP
# die Quelle (Modell, Griff, Flamme, Licht im BP ändern, nicht hier).
import csv
_U = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/UsableItems"
_csv = {r["row"]: r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_meshes.csv", encoding="utf-8")) if r.get("row")}
NEUTRAL_UT = "(Rotation=(X=0.000000,Y=-0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))"


def _hand(name, row, parent=None, quality=True):
    # parent None = Klasse der ESRPG-Vorlagezeile src_usable in DT_UsableItems (löst setup_item_bps.py auf)
    r = _csv[row]
    rows = [f"Ash_U_{row}"] + ([f"Ash_U_{row}_Gut", f"Ash_U_{row}_Meister"] if quality else [])
    s = float(r["scale"] or 1)
    return dict(bp=f"/Game/Ash/Items/{name}/BP_Ash{name}", parent=parent, src=f"Ash_U_{r['src_usable']}", rows=rows, mesh=r["usable"],
                loc=[float(v) for v in (r["offset"] or "0 0 0").split()],
                rot=[float(v) for v in (r["rot"] or "0 0 0").split()], scale=[s, s, s])


HAND = {
    "Torch": _hand("Torch", "Weapon_Torch", f"{_U}/Presets/Torch/BP_UsableItem_Torch", quality=False),
}
STATIONS = {}
PREVIEW_FROM_TABLE = False   # Vorab-Test (Task 1): Aufstell-Vorschau spawnt die Klasse, Modell-Spalte bleibt leer
