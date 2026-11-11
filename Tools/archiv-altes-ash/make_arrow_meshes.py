# Paket 7c Task 4: Pfeil-Modelle in Flugrichtung. Die Brushify-Pfeile liegen in der Datei längs Z (Pfeil) bzw. Y (Bruchstücke);
# ESRPG legt den Pfeil-Gegenstand mit der Drehung des Geschosses ab (Flugrichtung = +X) – mit dem Original stünde ein steckender Pfeil
# senkrecht an der Wand. Darum gedrehte Kopien unter /Game/Ash/Items/Arrow (Geometry Script), Spitze nach +X, Länge 87 cm
# (ESRPG-Pfeil 79 cm), Mitte am Ursprung; Materialien wie im Original. Spitze = schmaleres Ende (Federn sind breiter).
# Aufruf: ue_remote.py "G:/Game/Tools/make_arrow_meshes.py [--force]" --project Ash --timeout 300   (Editor offen, kein Play)
import sys
import unreal

TAG = "ASH-ARROWMESH"
FORCE = "--force" in sys.argv     # vorhandene Kopien neu berechnen (überschreibt sie an Ort und Stelle, Verweise bleiben)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
B = "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/Arrow/"
D = "/Game/Ash/Items/Arrow/"
AU, NA, MT = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_NewAssetUtils, unreal.GeometryScript_MeshTransforms
JOBS = [("S_Arrow_Arrow", "SM_AshArrow", "Z", 87.0), ("S_ArrowBroken_01", "SM_AshArrowBroken_01", "Y", None),
        ("S_ArrowBroken_02", "SM_AshArrowBroken_02", "Y", None)]


def verts(dm):
    out = []
    n = unreal.GeometryScript_MeshQueries.get_vertex_count(dm)
    for i in range(n):
        p, ok = unreal.GeometryScript_MeshQueries.get_vertex_position(dm, i)
        if ok:
            out.append(p)
    return out


def width_at(vs, axis, lo, hi):
    other = [a for a in "XYZ" if a != axis]
    sel = [v for v in vs if lo <= getattr(v, axis.lower()) <= hi]
    if not sel:
        return 0.0
    return max(max(getattr(v, o.lower()) for v in sel) - min(getattr(v, o.lower()) for v in sel) for o in other)


for src, dst, axis, length in JOBS:
    if unreal.EditorAssetLibrary.does_asset_exist(D + dst) and not FORCE:
        print(f"{TAG} {dst} vorhanden – übersprungen (--force erzeugt neu)")
        continue
    sm = unreal.load_asset(B + src)
    dm = unreal.DynamicMesh()
    AU.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    vs = verts(dm)
    a = axis.lower()
    mn, mx = min(getattr(v, a) for v in vs), max(getattr(v, a) for v in vs)
    span = mx - mn
    w_lo, w_hi = width_at(vs, axis, mn, mn + span * 0.12), width_at(vs, axis, mx - span * 0.12, mx)
    tip_plus = w_hi < w_lo          # schmaleres Ende = Spitze
    # Längsachse auf +X, Spitze nach +X
    if axis == "Z":
        rot = unreal.Rotator(roll=0.0, pitch=-90.0 if tip_plus else 90.0, yaw=0.0)
    else:
        rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0 if tip_plus else 90.0)
    s = (length / span) if length else 1.0
    MT.translate_mesh(dm, unreal.Vector(*[-(mn + mx) / 2.0 if c == a else 0.0 for c in "xyz"]))
    MT.transform_mesh(dm, unreal.Transform(location=unreal.Vector(0, 0, 0), rotation=rot, scale=unreal.Vector(s, s, s)))
    if unreal.EditorAssetLibrary.does_asset_exist(D + dst):
        # an Ort und Stelle überschreiben (Review 7c): Löschen würde DT_Items/DT_Projectiles/Bogen/Bruchstück leeren
        new = unreal.load_asset(D + dst)
        _, outcome = AU.copy_mesh_to_static_mesh(dm, new, unreal.GeometryScriptCopyMeshToAssetOptions(), unreal.GeometryScriptMeshWriteLOD())
    else:
        new, outcome = NA.create_new_static_mesh_asset_from_mesh(dm, D + dst, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
    if not new or outcome != unreal.GeometryScriptOutcomePins.SUCCESS:
        raise RuntimeError(f"{TAG} {dst}: Modell nicht geschrieben ({outcome}) – nichts weiter geändert")
    mats = sm.get_editor_property("static_materials")
    new.set_editor_property("static_materials", mats)
    # einfache Kastenkollision: Aufheben (Interaktions-Strahl) und Geschoss-Kollision brauchen sie
    sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    sme.remove_collisions(new)
    sme.add_simple_collisions(new, unreal.ScriptCollisionShapeType.BOX)
    unreal.EditorAssetLibrary.save_loaded_asset(new, only_if_is_dirty=False)
    b = new.get_bounding_box()
    print(f"{TAG} {dst}: Spitze bei {'+' if tip_plus else '-'}{axis} (Breite Enden {w_lo:.1f}/{w_hi:.1f}), Maßstab {s:.2f}, "
          f"Größe X {b.max.x - b.min.x:.1f} Y {b.max.y - b.min.y:.1f} Z {b.max.z - b.min.z:.1f}, {outcome}")
