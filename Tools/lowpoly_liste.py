"""Liste der noch sichtbaren ESRPG-Modelle (S7even: keine Low-Poly-ESRPG-Modelle, 03./04.10.). Ohne Play, im offenen Editor:
  ue_remote.py "G:/Game/Tools/lowpoly_liste.py" --project Ash
Durchsucht: Blueprints unter /Game/Ash (Bauteile mit Static-/Skeletal-Mesh aus /Game/EasySurvivalRPG), Tabellen DT_Items/DT_Buildings
(Modellfelder) und die gerade geladene Karte (Actors mit ESRPG-Modell). Schreibt docs/reference/esrpg-lowpoly-liste.md."""
import re
import unreal

TAG = "ASH-LOWPOLY"
ESRPG = "/Game/EasySurvivalRPG"
eal = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
treffer = {}   # (Quelle, Name) -> [Modelle]


def merk(quelle, name, modell):
    if modell and ESRPG in str(modell):
        treffer.setdefault((quelle, name), set()).add(str(modell).split("/")[-1].split(".")[0])


# 1) Blueprints unter /Game/Ash: Bauteil-Vorlagen und Class Defaults
for a in ar.get_assets_by_path("/Game/Ash", True):
    if str(a.asset_class_path.asset_name) != "Blueprint":
        continue
    bp = a.get_asset()
    try:
        scs = bp.get_editor_property("simple_construction_script")
        for n in scs.get_editor_property("all_nodes"):
            t = n.get_editor_property("component_template")
            if isinstance(t, unreal.StaticMeshComponent):
                merk("Blueprint", bp.get_name(), t.get_editor_property("static_mesh").get_path_name() if t.get_editor_property("static_mesh") else None)
            elif isinstance(t, unreal.SkeletalMeshComponent):
                merk("Blueprint", bp.get_name(), t.get_editor_property("skeletal_mesh_asset").get_path_name() if t.get_editor_property("skeletal_mesh_asset") else None)
    except Exception:
        pass
    try:
        cdo = unreal.get_default_object(bp.generated_class())
        for prop in ("AshMesh", "Mesh", "StaticMesh", "ItemMesh", "WorldMesh"):
            try:
                v = cdo.get_editor_property(prop)
                merk("Blueprint", bp.get_name(), v.get_path_name() if v else None)
            except Exception:
                pass
    except Exception:
        pass

# 2) Tabellen: alle Felder mit Modellpfad
for dt_path in ("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items", "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Buildings"):
    dt = unreal.load_asset(dt_path)
    if not dt:
        continue
    csv = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
    for line in csv.splitlines()[1:]:
        row = line.split(",")[0].strip('"')
        for m in re.findall(r"(StaticMesh|SkeletalMesh)'(/Game/EasySurvivalRPG[^']*)'", line):
            if row.startswith("Ash") or True:
                merk("Tabelle " + dt_path.split("/")[-1], row, m[1])

# 3) Karte: nur die geladene (ein Kartenwechsel würde ungespeicherte Änderungen anderer Chats anfassen)
w = unreal.EditorLevelLibrary.get_editor_world()
karte = w.get_path_name().split(".")[0].split("/")[-1]
for act in unreal.EditorLevelLibrary.get_all_level_actors():
    for c in act.get_components_by_class(unreal.StaticMeshComponent):
        sm = c.get_editor_property("static_mesh")
        merk("Karte " + karte, act.get_class().get_name().replace("_C", ""), sm.get_path_name() if sm else None)
    for c in act.get_components_by_class(unreal.SkeletalMeshComponent):
        sk = c.get_editor_property("skeletal_mesh_asset")
        merk("Karte " + karte, act.get_class().get_name().replace("_C", ""), sk.get_path_name() if sk else None)

zeilen = ["# Noch sichtbare ESRPG-Modelle (Low-Poly) – Stand 21.10.2026", "",
          "Erzeugt von `Tools/lowpoly_liste.py` (Editor, ohne Play). Vorgabe S7even 03./04.10.: keine ESRPG-Low-Poly-Modelle im Spiel; ESRPG nur für Systeme.",
          "Quelle = wo das Modell hängt (Blueprint-Bauteil, Tabellenzeile, Actor auf der Karte). Ersatz: Lager/Fab (`reference/mesh-quellen.md`), Herkunft in `lager-lizenzen.md`.", "",
          "| Quelle | Name | ESRPG-Modelle |", "|---|---|---|"]
for (q, n), ms in sorted(treffer.items()):
    zeilen.append(f"| {q} | {n} | {', '.join(sorted(ms))} |")
zeilen += ["", f"Gesamt: {len(treffer)} Stellen, {len({m for ms in treffer.values() for m in ms})} verschiedene Modelle."]
open("G:/Game/docs/reference/esrpg-lowpoly-liste.md", "w", encoding="utf-8").write("\n".join(zeilen) + "\n")
print(TAG, "Stellen", len(treffer), "Modelle", len({m for ms in treffer.values() for m in ms}))
