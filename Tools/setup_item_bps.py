# Gegenstands-BPs anlegen (Plan 2026-10-08). Legt fehlende BPs aus item_bps_plan.py an (Kind der ESRPG-Klasse), übernimmt die
# Startwerte NUR beim Anlegen (oder mit --force), setzt die Tabellenzeilen (Klasse = Ash-BP, Modell leer, Versatz neutral).
# Vorab-Test (docs/analysis/2026-10-09-gegenstands-bps-vorabtest.md): leere Modell-Spalte → ESRPG nimmt DefaultStaticMesh des BPs,
# und die Tabellen-Lage landet immer auf StaticMeshComponent. Darum: DefaultStaticMesh leer, unser Modell im eigenen Bauteil AshMesh
# (Griff-Lage dort). Fackel: Feuer/Licht/Ton hängen bei ESRPG am StaticMeshComponent → an die Spitze unseres Modells gesetzt.
# Aufruf: ue_remote.py "G:/Game/Tools/setup_item_bps.py [Name …] [--force]" --timeout 300   (Editor offen, kein Play)
#   ohne --force: nur neue BPs bekommen Startwerte, Tabellenzeilen werden gesetzt. --force: Modell/Lage/Flamme vorhandener BPs aus
#   ash_meshes.csv bzw. building_meshes_plan.py zurücksetzen (überschreibt Handarbeit im BP!).
import csv, io, sys, time, unreal
TAG = "ASH-ITEMBPS"
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read())
args = [a for a in sys.argv[1:] if not a.startswith("--")]
FORCE = "--force" in sys.argv
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
STAMP = time.strftime("%Y%m%d_%H%M%S")


def comps_of(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
    return out


def own(bp, comps, name):
    o = sdl.get_object_for_blueprint(comps[name][1], bp)
    if o.get_outer().get_name() != bp.generated_class().get_name():
        raise RuntimeError(f"{TAG} {bp.get_name()}: Vorlage {name} gehört {o.get_outer().get_name()} – abgebrochen")
    return o


def make_bp(path, parent):
    folder, name = path.rsplit("/", 1)
    if eal.does_asset_exist(path):
        return unreal.load_asset(path), False
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(parent).generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, None, f)
    print(f"{TAG} {name} angelegt (Kind von {parent.split('/')[-1]})")
    return unreal.load_asset(path), True


def ash_mesh(bp, comps):
    if "AshMesh" not in comps:
        params = unreal.AddNewSubobjectParams(parent_handle=comps["DefaultSceneRoot"][0], new_class=unreal.StaticMeshComponent, blueprint_context=bp)
        h, fail = sds.add_new_subobject(params)
        if not fail.is_empty():
            raise RuntimeError(f"{TAG} {bp.get_name()}: AshMesh nicht angelegt ({fail})")
        sds.rename_subobject(h, unreal.Text("AshMesh"))
        comps["AshMesh"] = (h, sds.k2_find_subobject_data_from_handle(h))
    return own(bp, comps, "AshMesh")


def place(m, p):
    rr, pp, yy = p["rot"]
    m.set_editor_property("static_mesh", unreal.load_asset(p["mesh"]))
    m.set_editor_property("relative_location", unreal.Vector(*p["loc"]))
    m.set_editor_property("relative_rotation", unreal.Rotator(roll=rr, pitch=pp, yaw=yy))
    m.set_editor_property("relative_scale3d", unreal.Vector(*p["scale"]))


def tip_of(m):
    # oberes Ende des Modells (Mitte der Deckfläche) im Raum des Actors – AshMesh hängt am DefaultSceneRoot, StaticMeshComponent
    # liegt bei neutraler Tabellen-Lage auf dem Ursprung, also gilt derselbe Punkt für dessen Kinder
    b = m.static_mesh.get_bounding_box()
    top = unreal.Vector((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2, b.max.z)
    t = unreal.Transform(m.relative_location, m.relative_rotation, m.relative_scale3d)
    return unreal.MathLibrary.transform_location(t, top)


def set_rows(path, changes_by_row):
    dt = unreal.load_asset(path)
    s = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
    open(f"G:/Game/Tools/ash_tables/backup/{path.split('/')[-1]}_ItemBPs_{STAMP}.csv", "w", encoding="utf-8").write(s)
    rows = list(csv.reader(io.StringIO(s)))
    head, before = rows[0], {r[0]: list(r) for r in rows[1:]}
    missing = [k for k in changes_by_row if k not in before]
    if missing:   # neue Gegenstände brauchen erst ihre Ash_U_-Zeile (apply_meshes.py legt sie nur für Nicht-BP-Gegenstände an)
        raise RuntimeError(f"{TAG} {path}: Zeilen fehlen {missing} – nichts geändert")
    for r in rows[1:]:
        for k, v in changes_by_row.get(r[0], {}).items():
            r[head.index(k)] = v
    out = io.StringIO(); csv.writer(out, lineterminator="\n").writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    after = {r[0]: r for r in csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}
    for k, r in before.items():
        if k not in changes_by_row and after.get(k) != r:
            # Tabelle ungespeichert neu laden, damit ein späteres „Alles speichern“ die kaputte Fassung nicht schreibt
            unreal.EditorLoadingAndSavingUtils.reload_packages([unreal.load_package(path)], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
            raise RuntimeError(f"{TAG} {path}: fremde Zeile {k} verändert – Tabelle neu geladen, nichts gespeichert")
    eal.save_asset(path, only_if_is_dirty=False)
    print(f"{TAG} {path.split('/')[-1]}: {len(changes_by_row)} Zeilen gesetzt, Sicherung {STAMP}")


ut_changes = {}
for name, p in HAND.items():
    if args and name not in args:
        continue
    bp, new = make_bp(p["bp"], p["parent"])
    comps = comps_of(bp)
    if new or FORCE:
        m = ash_mesh(bp, comps)
        place(m, p)
        m.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        unreal.get_default_object(bp.generated_class()).set_editor_property("DefaultStaticMesh", None)
        # Mitspieler: das Bau-Skript läuft nur auf dem Server, der Mitspieler behält die Vorgabe im geerbten Bauteil (ESRPG-Fackel)
        own(bp, comps, "StaticMeshComponent").set_editor_property("static_mesh", None)
        if p.get("keep_skeleton"):
            # Bogen: Skelett der Vorlage aktiv lassen (Pfeil-Socket, Sehne), nur nicht zeichnen – nicht „hidden in game“
            sk = own(bp, comps, "SkeletalMeshComponent")
            sk.set_editor_property("hidden_in_game", False)
            sk.set_editor_property("render_in_main_pass", False)
            sk.set_editor_property("cast_shadow", False)
            sk.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        elif new and "SkeletalMeshComponent" in comps:
            own(bp, comps, "SkeletalMeshComponent").set_editor_property("skeletal_mesh_asset", None)
        tip = tip_of(m)
        for c, dz in (("ParticleSystem", 0.0), ("PointLight", 10.0)):
            if c in comps:
                own(bp, comps, c).set_editor_property("relative_location", unreal.Vector(tip.x, tip.y, tip.z + dz))
                print(f"{TAG} {name}: {c} an die Spitze ({tip.x:.1f}, {tip.y:.1f}, {tip.z + dz:.1f})")
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {name}: gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)} ({'neu' if new else 'vorhanden'})")
    cls = f"/Script/Engine.BlueprintGeneratedClass'{p['bp']}.{p['bp'].split('/')[-1]}_C'"
    for row in p["rows"]:
        ut_changes[row] = {"UsableItemClass": cls, "StaticMesh": "None", "RelativeTransform": NEUTRAL_UT}
if ut_changes:
    set_rows("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems", ut_changes)

# Stationen (Task 3): Modell und bisherigen CorrectMeshTransform der Tabelle als Lage des Bauteils StaticMesh in den BP, Skelett
# leer; Tabelle: Modell-Spalte leer (Vorschau spawnt die Klasse, Vorab-Test), CorrectMeshTransform neutral. ESRPG setzt Modell und
# Lage nur, wenn die Spalte ein Modell hat (UpdateBuildingVariables) – leer = BP-Werte bleiben, auf Server und Mitspieler.
bt_changes = {}
for row, p in STATIONS.items():
    if args and row not in args:
        continue
    bp = unreal.load_asset(p["bp"])
    comps = comps_of(bp)
    if FORCE:   # Modell/Lage im BP sind Handarbeit – nur auf ausdrücklichen Wunsch aus PLAN zurücksetzen
        place(own(bp, comps, "StaticMesh"), p)
        for n in ("SkeletalMesh", "SkeletalMeshComponent"):
            if n in comps:
                own(bp, comps, n).set_editor_property("skeletal_mesh_asset", None)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(f"{TAG} {row}: {bp.get_name()} gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}")
    bt_changes[row] = {"StaticMesh": "None", "CorrectMeshTransform": NEUTRAL_UT}
if bt_changes:
    set_rows("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects", bt_changes)
