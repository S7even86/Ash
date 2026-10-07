"""Baut die Karte /Game/Ash/Dev/Maps/L_AshKandidaten: je Thema eine Reihe (seit 07.10. Spec Tools/kandidaten_spec.json mit status/folder/scale),
links das heutige ESRPG-Modell (rote Platte), daneben die Kandidaten (blaue Platte), Nummern wie auf den
Kontaktbögen docs/reference/galerie-basics/kandidaten_*.jpg. Jederzeit neu ausführbar (Karte wird neu aufgebaut).
Aufruf (Ash-Editor offen, kein Play):
  <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/build_candidate_map.py <spec.json> [<index.json>]" --project Ash --timeout 600
spec.json wie bei capture_candidates.py; index.json (optional) = kandidaten_index.json aus galerie-basics (Gruppe, Nr, Label, Ort),
damit die Nummern auf den Schildern zu den Bögen passen. Lager-Kandidaten (Ort „Lager“) bekommen nur ein Schild."""
import json
import os
import sys
import unreal

spec_path = sys.argv[1]
index_path = sys.argv[2] if len(sys.argv) > 2 else ""
spec = json.load(open(spec_path, encoding="utf-8"))
index = json.load(open(index_path, encoding="utf-8")) if index_path and os.path.exists(index_path) else []

LVL = "/Game/Ash/Dev/Maps/L_AshKandidaten"
MAT_DIR = "/Game/Ash/Dev/Materials/Zoo"
GAP = 200.0
MIN_CELL = 220.0
ROW_GAP = 900.0

eal = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

NAMES = {"01_Messer": "Messer", "02_Fackel": "Fackel", "03_Speer": "Holzspeer", "04_Lagerfeuer": "Lagerfeuer",
         "05_Werkbank_Tisch": "Werkbank-Tisch", "06_Truhe": "Truhe", "07_Bett": "Bett", "08_Tuer": "Tuer",
         "09_Fenster": "Fenster", "10_Flagge": "Flagge", "11_Bogen": "Bogen und Koecher", "12_Tonkrug": "Tonkrug",
         "13_Axt_Spaten": "Axt, Hacke, Spaten"}
PLATE = {"alt": unreal.LinearColor(0.85, 0.12, 0.10, 1), "kandidat": unreal.LinearColor(0.15, 0.45, 0.95, 1),
         "spiel": unreal.LinearColor(0.15, 0.75, 0.20, 1), "download": unreal.LinearColor(0.55, 0.20, 0.85, 1),
         "boden": unreal.LinearColor(0.16, 0.16, 0.17, 1)}
STATUS_TEXT = {"alt": "ESRPG (frueher)", "kandidat": "Kandidat", "spiel": "IM SPIEL", "download": "Download 07.10."}

# ---------------------------------------------------------------- Modelle finden (wie capture_candidates.py)
lookup = {}
flt = unreal.ARFilter(package_paths=["/Game"], recursive_paths=True, class_names=["StaticMesh", "SkeletalMesh", "Blueprint"])
for a in ar.get_assets(flt):
    lookup.setdefault(str(a.asset_name), []).append(str(a.package_name))

def resolve(e):
    if e.get("path"):
        return e["path"] if eal.does_asset_exist(e["path"]) else None
    c = lookup.get(e["name"], [])
    if e.get("pack"):
        c = [x for x in c if x.startswith(e["pack"])]
    return sorted(c, key=len)[0] if c else None

# ---------------------------------------------------------------- Plattenmaterialien (gleiche wie im Zoo, fehlende werden angelegt)
base_mat = unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial")
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
plate_mats = {}
for key, col in PLATE.items():
    p = f"{MAT_DIR}/MI_Zoo_{key}"
    if not eal.does_asset_exist(p):
        mi = at.create_asset(f"MI_Zoo_{key}", MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, base_mat)
        mel.set_material_instance_vector_parameter_value(mi, "Color", col)
        eal.save_asset(p)
    plate_mats[key] = unreal.load_asset(p)

# ---------------------------------------------------------------- Karte
if eal.does_asset_exist(LVL):
    les.load_level(LVL)
    for a in eas.get_all_level_actors():
        eas.destroy_actor(a)
else:
    les.new_level(LVL)

def spawn_cls(cls, loc, rot=unreal.Rotator(0, 0, 0)):
    return eas.spawn_actor_from_class(cls, loc, rot)

sun = spawn_cls(unreal.DirectionalLight, unreal.Vector(0, 0, 5000))
sun.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=-50.0, yaw=40.0), False)
sun.light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
sun.light_component.set_editor_property("intensity", 8.0)
sun.light_component.set_editor_property("atmosphere_sun_light", True)
spawn_cls(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
sky = spawn_cls(unreal.SkyLight, unreal.Vector(0, 0, 1000))
sky.light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
sky.light_component.set_editor_property("real_time_capture", True)
spawn_cls(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0)).set_actor_label("_Fog")
ppv = spawn_cls(unreal.PostProcessVolume, unreal.Vector(0, 0, 0)); ppv.set_editor_property("unbound", True)
spawn_cls(unreal.PlayerStart, unreal.Vector(-900, -600, 120))

plane = unreal.load_asset("/Engine/BasicShapes/Plane")

def text(loc, txt, size=40.0, color=unreal.Color(255, 255, 255, 255), yaw=-90.0, folder="_Schilder", label=None, center=True):
    tr = spawn_cls(unreal.TextRenderActor, loc, unreal.Rotator(0, yaw, 0))
    tc = tr.text_render
    tc.set_editor_property("text", txt)
    tc.set_editor_property("world_size", size)
    tc.set_editor_property("text_render_color", color)
    if center:
        tc.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    tr.set_folder_path(folder)
    if label:
        tr.set_actor_label(label)
    return tr

def number_of(group, label, fallback):
    for g, n, lab, ort in index:
        if g == group and lab.replace(" ", "_") == label.replace(" ", "_"):
            return n
    return fallback

placed, missing = [], []
y = 0.0
for gi, group in enumerate(sorted(spec)):
    entries = spec[group]
    title = NAMES.get(group, group[3:].replace("_", " "))
    text(unreal.Vector(-500, y + 200, 160), f"{group[:2]}  {title}", size=140, color=unreal.Color(255, 220, 120, 255), yaw=90, label=f"_Reihe_{group}")
    x = 0.0
    row_depth = 0.0
    for k, e in enumerate(entries):
        nr = e.get("nr") or (number_of(group, e["label"], k + 1) if index else k + 1)
        # „folder“ = Modell aus mehreren Teilen (alle Meshes des Ordners), „scale“ = Größenkorrektur (Sketchfab-Maßstab)
        if e.get("folder"):
            objs = [unreal.load_asset(p) for p in eal.list_assets(e["folder"], True, False)]
            objs = [o for o in objs if isinstance(o, (unreal.StaticMesh, unreal.SkeletalMesh))]
            path = e["folder"]
        else:
            path = resolve(e)
            objs = [unreal.load_asset(path)] if path else []
        acts = []
        for obj in objs:
            try:
                acts.append(eas.spawn_actor_from_object(obj, unreal.Vector(0, -300000, 0), unreal.Rotator(0, 0, 0)))
            except Exception:
                pass
        acts = [a for a in acts if a]
        if not acts:
            missing.append((group, e["label"], e.get("name") or e.get("path") or e.get("folder")))
            continue
        sc = float(e.get("scale", 1.0))
        lo = hi = None
        for a in acts:
            a.set_actor_scale3d(unreal.Vector(sc, sc, sc))
            a.set_actor_location(unreal.Vector(0, -300000, 0) * 1.0, False, False)
            o_, x_ = a.get_actor_bounds(False)
            mn, mx = o_ - x_, o_ + x_
            lo = mn if lo is None else unreal.Vector(min(lo.x, mn.x), min(lo.y, mn.y), min(lo.z, mn.z))
            hi = mx if hi is None else unreal.Vector(max(hi.x, mx.x), max(hi.y, mx.y), max(hi.z, mx.z))
        o = (lo + hi) * 0.5; ext = (hi - lo) * 0.5
        w = max(ext.x * 2, MIN_CELL); d = max(ext.y * 2, MIN_CELL)
        shift = unreal.Vector(x + w / 2 - o.x, y + d / 2 - o.y, -lo.z)
        status = e.get("status") or ("alt" if e["label"].startswith("ESRPG") else "kandidat")
        for i, a in enumerate(acts):
            a.set_actor_location(a.get_actor_location() + shift, False, False)
            a.set_folder_path(group)
            a.set_actor_label(f"{group} {nr}. {e['label']}" + (f" ({i + 1})" if len(acts) > 1 else ""))
        act = acts[0]
        pl = eas.spawn_actor_from_object(plane, unreal.Vector(x + w / 2, y + d / 2, -1), unreal.Rotator(0, 0, 0))
        pl.set_actor_scale3d(unreal.Vector(w / 100, d / 100, 1))
        pl.static_mesh_component.set_material(0, plate_mats[status])
        pl.set_folder_path("_Platten"); pl.set_actor_label(f"Platte {group} {nr}")
        lines = [f"{nr}. {e['label']}", path.split('/')[-1], STATUS_TEXT[status], f"{max(ext.x, ext.y, ext.z) * 2 / 100:.1f} m"]
        text(unreal.Vector(x + w / 2, y - 40, max(ext.z * 2, 120) + 50), "\n".join(lines), size=22,
             color=unreal.Color(170, 170, 170, 255) if status == "alt" else unreal.Color(120, 255, 120, 255) if status == "spiel" else unreal.Color(255, 255, 255, 255))
        placed.append(dict(group=group, nr=nr, label=e["label"], path=path, x=round(x + w / 2), y=round(y + d / 2)))
        x += w + GAP
        row_depth = max(row_depth, d)
    y += row_depth + ROW_GAP
    print(f"KAND-MAP {group}: {len(entries)} Eintraege")

floor = eas.spawn_actor_from_object(plane, unreal.Vector(6000, y / 2 - 600, -4), unreal.Rotator(0, 0, 0))
floor.set_actor_scale3d(unreal.Vector(160, y / 100 + 40, 1))
floor.static_mesh_component.set_material(0, plate_mats["boden"])
floor.set_folder_path("_Platten"); floor.set_actor_label("_Boden")

legend = ["ASH ASSET-UEBERSICHT  (Tools/build_candidate_map.py Tools/kandidaten_spec.json)", "",
          "Reihen nach Thema: Werkzeug, Waffe, Licht, Bau, Behaelter, Kleidung, Magie",
          "gruene Platte = heute im Spiel", "rote Platte  = altes ESRPG-Modell",
          "blaue Platte = Kandidat aus vorhandenen Paketen", "lila Platte  = Download 07.10. (Sketchfab/CGTrader)"]
text(unreal.Vector(-1200, -900, 50), "\n".join(legend), size=60, label="_Legende", center=False)

les.save_current_level()
json.dump({"placed": placed, "missing": missing}, open("G:/Game/Ash/Saved/kandidaten_map.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"KAND-MAP DONE {len(placed)} Objekte, fehlend {len(missing)}: {missing[:10]}")
