# Werkzeug-Leiter Task 1 (Plan docs/superpowers/plans/2026-10-11-werkzeug-leiter.md): eigene Modelle für Stahl, Stiele und Pfeile.
#  - Vorlage /Game/Ash/Items/Shared/Materials/M_AshTierTint: Artisan-Texturen (BaseColor, Normal, PBR = AO/Rauheit/Metall in R/G/B),
#    Metall-Stellen (PBR.B) entsättigt/aufgehellt/glatter (Stahl), Holz-Stellen mit WoodTint eingefärbt (Stiele).
#  - Stahl: Kopien der Artisan-Eisen-Modelle mit MI_AshSteel_<Teil> unter /Game/Ash/Items/Steel/.
#  - Stiele: Kopien von WoodenWoodenBranch_Mesh mit Holz-MI (Holz/Eiche/Esche) unter /Game/Ash/Items/Handles/.
#  - Pfeile unter /Game/Ash/Items/Arrow/: Holzpfeil (Primal hunter, Spitze = Holz-Material), Eisenpfeil (MGE), Stahlpfeil (MGE, kühler/metallischer);
#    längs +X, Spitze vorn, Mitte im Ursprung, 87 cm wie SM_AshArrow (Muster Tools/make_arrow_meshes.py).
# Vorhandene Modelle werden an Ort und Stelle überschrieben (Verweise bleiben). Wiederholbar.
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/make_tier_meshes.py" --timeout 600
import unreal

TAG = "ASH-TIERMESH"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal, mel, tools = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools()
AU, NA, MT = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_NewAssetUtils, unreal.GeometryScript_MeshTransforms
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
ART = "/Game/Vendor/ArtisanToolsPack"
MASTER = "/Game/Ash/Items/Shared/Materials/M_AshTierTint"
STEEL = dict(MetalTint=(0.82, 0.86, 0.92), MetalAmount=0.85, MetalBright=1.7, RoughMul=0.45)
WOOD = {"Wood": (1.0, 1.0, 1.0), "Oak": (0.42, 0.28, 0.17), "Ash": (1.3, 1.28, 1.2)}


def master():
    if eal.does_asset_exist(MASTER):
        return unreal.load_asset(MASTER)
    folder, name = MASTER.rsplit("/", 1)
    m = tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    E = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)

    def tex(name, sampler, y):
        t = E(unreal.MaterialExpressionTextureSampleParameter2D, -1400, y)
        t.set_editor_property("parameter_name", name)
        t.set_editor_property("sampler_type", sampler)
        t.set_editor_property("texture", unreal.load_asset(f"{ART}/Textures/IronAxe_" + {"BaseColor": "BaseColor", "Normal": "Normal", "PBR": "PBR"}[name]))
        return t

    def param(cls, name, value, x, y):
        p = E(cls, x, y)
        p.set_editor_property("parameter_name", name)
        p.set_editor_property("default_value", value)
        return p

    base = tex("BaseColor", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -300)
    nrm = tex("Normal", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, 300)
    pbr = tex("PBR", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, 0)
    wood_tint = param(unreal.MaterialExpressionVectorParameter, "WoodTint", unreal.LinearColor(1, 1, 1, 1), -1100, -500)
    metal_tint = param(unreal.MaterialExpressionVectorParameter, "MetalTint", unreal.LinearColor(1, 1, 1, 1), -1100, -650)
    amount = param(unreal.MaterialExpressionScalarParameter, "MetalAmount", 0.0, -1100, -800)
    bright = param(unreal.MaterialExpressionScalarParameter, "MetalBright", 1.0, -800, -800)
    rough_mul = param(unreal.MaterialExpressionScalarParameter, "RoughMul", 1.0, -800, 150)
    wood = E(unreal.MaterialExpressionMultiply, -800, -500)
    mel.connect_material_expressions(base, "RGB", wood, "A"); mel.connect_material_expressions(wood_tint, "", wood, "B")
    desat = E(unreal.MaterialExpressionDesaturation, -1000, -650)
    mel.connect_material_expressions(base, "RGB", desat, "")
    tinted = E(unreal.MaterialExpressionMultiply, -800, -650)
    mel.connect_material_expressions(desat, "", tinted, "A"); mel.connect_material_expressions(metal_tint, "", tinted, "B")
    metal_col = E(unreal.MaterialExpressionLinearInterpolate, -600, -650)
    mel.connect_material_expressions(base, "RGB", metal_col, "A"); mel.connect_material_expressions(tinted, "", metal_col, "B")
    mel.connect_material_expressions(amount, "", metal_col, "Alpha")
    metal_b = E(unreal.MaterialExpressionMultiply, -450, -650)
    mel.connect_material_expressions(metal_col, "", metal_b, "A"); mel.connect_material_expressions(bright, "", metal_b, "B")
    final = E(unreal.MaterialExpressionLinearInterpolate, -250, -500)
    mel.connect_material_expressions(wood, "", final, "A"); mel.connect_material_expressions(metal_b, "", final, "B")
    mel.connect_material_expressions(pbr, "B", final, "Alpha")
    rmix = E(unreal.MaterialExpressionLinearInterpolate, -600, 150)   # Rauheit: Holz 1, Metall RoughMul
    one = E(unreal.MaterialExpressionConstant, -800, 250)
    one.set_editor_property("r", 1.0)
    mel.connect_material_expressions(one, "", rmix, "A"); mel.connect_material_expressions(rough_mul, "", rmix, "B")
    mel.connect_material_expressions(pbr, "B", rmix, "Alpha")
    rough = E(unreal.MaterialExpressionMultiply, -400, 100)
    mel.connect_material_expressions(pbr, "G", rough, "A"); mel.connect_material_expressions(rmix, "", rough, "B")
    MP = unreal.MaterialProperty
    mel.connect_material_property(final, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(pbr, "B", MP.MP_METALLIC)
    mel.connect_material_property(rough, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(pbr, "R", MP.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(nrm, "RGB", MP.MP_NORMAL)
    mel.recompile_material(m)
    eal.save_loaded_asset(m, only_if_is_dirty=False)
    return m


def mi(path, textures, vectors=None, scalars=None, parent=None):
    folder, name = path.rsplit("/", 1)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else tools.create_asset(name, folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(m, parent or master())
    for k, t in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(m, k, unreal.load_asset(t))
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(*v, 1.0))
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(m, k, v)
    mel.update_material_instance(m)
    eal.save_loaded_asset(m, only_if_is_dirty=False)
    return m


def copy_mesh(src, dst, mats, transform=None):
    """src kopieren (oder dst an Ort und Stelle überschreiben), Materialien setzen, einfache Kollision."""
    s = unreal.load_asset(src)
    if s is None:
        raise RuntimeError(f"{TAG}: {src} fehlt")
    dm = unreal.DynamicMesh()
    AU.copy_mesh_from_static_mesh(s, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    if transform:
        transform(dm)
    if eal.does_asset_exist(dst):
        new = unreal.load_asset(dst)
        _, outcome = AU.copy_mesh_to_static_mesh(dm, new, unreal.GeometryScriptCopyMeshToAssetOptions(), unreal.GeometryScriptMeshWriteLOD())
    else:
        new, outcome = NA.create_new_static_mesh_asset_from_mesh(dm, dst, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
    if not new or outcome != unreal.GeometryScriptOutcomePins.SUCCESS:
        raise RuntimeError(f"{TAG} {dst}: nicht geschrieben ({outcome})")
    new.set_editor_property("static_materials", s.get_editor_property("static_materials"))   # Slots wie das Original
    for i, m in enumerate(mats):   # set_material: Ändern der Slot-Structs in Python wirkt nicht (Kopien)
        if m:
            new.set_material(i, m)
    sme.remove_collisions(new)
    sme.add_simple_collisions(new, unreal.ScriptCollisionShapeType.BOX)
    eal.save_loaded_asset(new, only_if_is_dirty=False)
    b = new.get_bounding_box()
    return [round(getattr(b.max, c) - getattr(b.min, c), 1) for c in "xyz"]


def arrow_transform(length):
    """längste Achse auf +X, Spitze (schmaleres Ende) nach vorn, Mitte im Ursprung, Länge length cm"""
    def f(dm):
        n = unreal.GeometryScript_MeshQueries.get_vertex_count(dm)
        vs = [p for p, ok in (unreal.GeometryScript_MeshQueries.get_vertex_position(dm, i) for i in range(n)) if ok]
        ax = max("xyz", key=lambda a: max(getattr(v, a) for v in vs) - min(getattr(v, a) for v in vs))
        mn, mx = min(getattr(v, ax) for v in vs), max(getattr(v, ax) for v in vs)
        span = mx - mn
        wid = lambda lo, hi: max((max(getattr(v, o) for v in sel) - min(getattr(v, o) for v in sel))
                                 for o in "xyz" if o != ax for sel in [[v for v in vs if lo <= getattr(v, ax) <= hi] or vs])
        tip_plus = wid(mx - span * 0.12, mx) < wid(mn, mn + span * 0.12)
        rot = {"z": unreal.Rotator(roll=0.0, pitch=-90.0 if tip_plus else 90.0, yaw=0.0),
               "y": unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0 if tip_plus else 90.0),
               "x": unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0 if tip_plus else 180.0)}[ax]
        MT.translate_mesh(dm, unreal.Vector(*[-(mn + mx) / 2.0 if c == ax else 0.0 for c in "xyz"]))
        MT.transform_mesh(dm, unreal.Transform(location=unreal.Vector(0, 0, 0), rotation=rot, scale=unreal.Vector(*[length / span] * 3)))
    return f


out = []
# ---- Stahl
for part, src in (("Axe", "IronAxe"), ("PickAxe", "IronPickAxe"), ("Knife", "IronCarvingKnife"), ("Shovel", "IronShovel"),
                  ("Hoe", "IronHoe"), ("Hammer", "IronHammer"), ("Lump", "IronLump"), ("Ingot", "IronIngot")):
    tx = src.replace("IronCarvingKnife", "IronCarvingKnife")
    m = mi(f"/Game/Ash/Items/Steel/MI_AshSteel_{part}", {k: f"{ART}/Textures/{tx}_{k}" for k in ("BaseColor", "Normal", "PBR")},
           {"MetalTint": STEEL["MetalTint"]}, {k: v for k, v in STEEL.items() if k != "MetalTint"})
    out.append((f"SM_AshSteel{part}", copy_mesh(f"{ART}/Meshes/{src}_Mesh", f"/Game/Ash/Items/Steel/SM_AshSteel{part}", [m])))
# ---- Stiele
for wood, tint in WOOD.items():
    m = mi(f"/Game/Ash/Items/Handles/MI_AshHandle_{wood}", {k: f"{ART}/Textures/WoodenBranch_{k}" for k in ("BaseColor", "Normal", "PBR")},
           {"WoodTint": tint})
    out.append((f"SM_AshHandle_{wood}", copy_mesh(f"{ART}/Meshes/WoodenWoodenBranch_Mesh", f"/Game/Ash/Items/Handles/SM_AshHandle_{wood}", [m])))
# ---- Pfeile (87 cm wie SM_AshArrow)
PH = "/Game/Vendor/Sketchfab/primal_hunter/Arrow_LOD0"
ph_mats = [s.get_editor_property("material_interface") for s in unreal.load_asset(PH).get_editor_property("static_materials")]
out.append(("SM_AshArrow_Wood", copy_mesh(PH, "/Game/Ash/Items/Arrow/SM_AshArrow_Wood", [ph_mats[0], ph_mats[0]] + ph_mats[2:], arrow_transform(87.0))))
MGE = "/Game/Vendor/MedievalGameEnvironment/Meshes/Arrow/SM_Arrow"
mge_mi = unreal.load_asset(MGE).get_editor_property("static_materials")[0].get_editor_property("material_interface")
out.append(("SM_AshArrow_Iron", copy_mesh(MGE, "/Game/Ash/Items/Arrow/SM_AshArrow_Iron", [mge_mi], arrow_transform(87.0))))
steel_arrow = mi("/Game/Ash/Items/Arrow/MI_AshArrow_Steel", None, {"ALBEDO_Color_Overlay": (0.8, 0.86, 0.95)},
                 {"ALBEDO_Overlay_Strength": 0.35, "ALBEDO_Desaturation": 0.5, "ALBEDO_Intensity": 1.3, "METALLIC_Strength": 1.0}, parent=mge_mi)
out.append(("SM_AshArrow_Steel", copy_mesh(MGE, "/Game/Ash/Items/Arrow/SM_AshArrow_Steel", [steel_arrow], arrow_transform(87.0))))
for name, size in out:
    print(f"{TAG} {name}: {size} cm")
print(f"{TAG} {len(out)} Modelle")
