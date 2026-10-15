"""Blutlache unter Gegnern (S7even 15.10.: „langsam eine Blutlache, nicht immer gleich“; Tod + schwer verletzt).

Baut in /Game/Ash/Systems/Combat/Blut:
- M_AshBlutlache: Kopie von BloodDecals M_BloodDecal_Master + Ausschnitt (UVStart/UVGroesse – die Pack-Textur hat neben der Lache
  Fußspuren), runder weicher Rand (RandHaerte) und Decal-Ein-/Ausblenden (DecalLifetimeOpacity).
- MI_AshBlutlache (Lache aus T_Blood_PoolFootprints) und MI_AshBluttropfen (dichter Fleck aus T_Blood_Splatter).
Die Logik (Wachsen, Zufall, Tropfen) baut `node Tools/add_kampf.mjs blut`.
Aufruf (kein Play): ue_remote.py G:/Game/Tools/blutlache_setup.py
"""
import unreal

TAG = "ASH-BLUT"
D = "/Game/Ash/Systems/Combat/Blut"
M = f"{D}/M_AshBlutlache"
ML = unreal.MaterialEditingLibrary
BD = "/Game/Vendor/BloodDecals/Textures"
# Ausschnitte (UV 0..1 der Pack-Texturen, von Hand am Bild abgelesen 15.10.)
MIS = {
    "MI_AshBlutlache": (f"{BD}/PoolFootprints/T_Blood_PoolFootprints", (0.08, 0.42), (0.44, 0.44)),
    "MI_AshBluttropfen": (f"{BD}/Splatter/T_Blood_Splatter", (0.14, 0.55), (0.26, 0.26)),
}

if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft – erst beenden")
if not unreal.EditorAssetLibrary.does_asset_exist(M):
    unreal.EditorAssetLibrary.duplicate_asset("/Game/Vendor/BloodDecals/Materials/M_BloodDecal_Master", M)
m = unreal.load_asset(M)

if "UVStart" not in [str(n) for n in ML.get_vector_parameter_names(m)]:
    E = lambda cls, x, y: ML.create_material_expression(m, cls, x, y)
    # UV' = UVStart.rg + TexCoord * UVGroesse.rg -> in alle drei Textur-Knoten
    tc = E(unreal.MaterialExpressionTextureCoordinate, -1400, 0)
    start = E(unreal.MaterialExpressionVectorParameter, -1400, 150)
    start.set_editor_property("parameter_name", "UVStart")
    start.set_editor_property("default_value", unreal.LinearColor(0, 0, 0, 0))
    groesse = E(unreal.MaterialExpressionVectorParameter, -1400, 350)
    groesse.set_editor_property("parameter_name", "UVGroesse")
    groesse.set_editor_property("default_value", unreal.LinearColor(1, 1, 0, 0))
    rg = []
    for v, y in ((start, 150), (groesse, 350)):
        k = E(unreal.MaterialExpressionComponentMask, -1150, y)
        k.set_editor_property("r", True); k.set_editor_property("g", True)
        k.set_editor_property("b", False); k.set_editor_property("a", False)
        ML.connect_material_expressions(v, "", k, "")
        rg.append(k)
    mul = E(unreal.MaterialExpressionMultiply, -950, 50)
    ML.connect_material_expressions(tc, "", mul, "A")
    ML.connect_material_expressions(rg[1], "", mul, "B")
    uv = E(unreal.MaterialExpressionAdd, -800, 50)
    ML.connect_material_expressions(rg[0], "", uv, "A")
    ML.connect_material_expressions(mul, "", uv, "B")
    proben = [o for o in (unreal.find_object(None, f"{M}.M_AshBlutlache:MaterialExpressionTextureSampleParameter2D_{i}") for i in range(3)) if o]
    for p in proben:
        ML.connect_material_expressions(uv, "", p, "UVs")
    # runder Rand: saturate((0.5 - Abstand(TexCoord, Mitte)) * RandHaerte)
    mitte = E(unreal.MaterialExpressionConstant2Vector, -950, 600)
    mitte.set_editor_property("r", 0.5); mitte.set_editor_property("g", 0.5)
    ab = E(unreal.MaterialExpressionDistance, -800, 550)
    ML.connect_material_expressions(tc, "", ab, "A")
    ML.connect_material_expressions(mitte, "", ab, "B")
    halb = E(unreal.MaterialExpressionConstant, -800, 700)
    halb.set_editor_property("r", 0.5)
    rest = E(unreal.MaterialExpressionSubtract, -650, 600)
    ML.connect_material_expressions(halb, "", rest, "A")
    ML.connect_material_expressions(ab, "", rest, "B")
    haerte = E(unreal.MaterialExpressionScalarParameter, -650, 750)
    haerte.set_editor_property("parameter_name", "RandHaerte")
    haerte.set_editor_property("default_value", 5.0)
    rm = E(unreal.MaterialExpressionMultiply, -500, 650)
    ML.connect_material_expressions(rest, "", rm, "A")
    ML.connect_material_expressions(haerte, "", rm, "B")
    sat = E(unreal.MaterialExpressionSaturate, -380, 650)
    ML.connect_material_expressions(rm, "", sat, "")
    # Deckkraft = bisher (Alpha × Opacity_Mul) × Rand × Decal-Lebenszeit (SetFadeIn/SetFadeOut)
    alt = ML.get_material_property_input_node(m, unreal.MaterialProperty.MP_OPACITY)
    leben = E(unreal.MaterialExpressionDecalLifetimeOpacity, -380, 800)
    a1 = E(unreal.MaterialExpressionMultiply, -250, 600)
    ML.connect_material_expressions(alt, "", a1, "A")
    ML.connect_material_expressions(sat, "", a1, "B")
    a2 = E(unreal.MaterialExpressionMultiply, -120, 650)
    ML.connect_material_expressions(a1, "", a2, "A")
    ML.connect_material_expressions(leben, "", a2, "B")
    ML.connect_material_property(a2, "", unreal.MaterialProperty.MP_OPACITY)
    ML.recompile_material(m)
    print(TAG, "Material umgebaut, Textur-Knoten", len(proben))

if "SteilAb" not in [str(n) for n in ML.get_scalar_parameter_names(m)]:
    # 15.10. Kontrollbild: Lache lief an der Wand hoch -> nur auf flachem Boden zeigen. Flächen-Normale aus der Bildschirm-Ableitung
    # der Welt-Position (bei Decals gibt es keine Mesh-Normale): n = normalize(cross(ddx(P), ddy(P))); Deckkraft × saturate((|n.z| - SteilAb) × 6)
    E = lambda cls, x, y: ML.create_material_expression(m, cls, x, y)
    wp = E(unreal.MaterialExpressionWorldPosition, -1400, 1000)
    dx = E(unreal.MaterialExpressionDDX, -1200, 950)
    dy = E(unreal.MaterialExpressionDDY, -1200, 1050)
    ML.connect_material_expressions(wp, "", dx, "")
    ML.connect_material_expressions(wp, "", dy, "")
    kr = E(unreal.MaterialExpressionCrossProduct, -1050, 1000)
    ML.connect_material_expressions(dx, "", kr, "A")
    ML.connect_material_expressions(dy, "", kr, "B")
    nz = E(unreal.MaterialExpressionNormalize, -900, 1000)
    ML.connect_material_expressions(kr, "", nz, "")
    bz = E(unreal.MaterialExpressionComponentMask, -780, 1000)
    for k, v in (("r", False), ("g", False), ("b", True), ("a", False)):
        bz.set_editor_property(k, v)
    ML.connect_material_expressions(nz, "", bz, "")
    ab_ = E(unreal.MaterialExpressionAbs, -660, 1000)
    ML.connect_material_expressions(bz, "", ab_, "")
    steil = E(unreal.MaterialExpressionScalarParameter, -660, 1120)
    steil.set_editor_property("parameter_name", "SteilAb")
    steil.set_editor_property("default_value", 0.7)
    sub = E(unreal.MaterialExpressionSubtract, -520, 1050)
    ML.connect_material_expressions(ab_, "", sub, "A")
    ML.connect_material_expressions(steil, "", sub, "B")
    sechs = E(unreal.MaterialExpressionConstant, -520, 1180)
    sechs.set_editor_property("r", 6.0)
    mu = E(unreal.MaterialExpressionMultiply, -400, 1080)
    ML.connect_material_expressions(sub, "", mu, "A")
    ML.connect_material_expressions(sechs, "", mu, "B")
    sa = E(unreal.MaterialExpressionSaturate, -280, 1080)
    ML.connect_material_expressions(mu, "", sa, "")
    alt = ML.get_material_property_input_node(m, unreal.MaterialProperty.MP_OPACITY)
    a3 = E(unreal.MaterialExpressionMultiply, 0, 900)
    ML.connect_material_expressions(alt, "", a3, "A")
    ML.connect_material_expressions(sa, "", a3, "B")
    ML.connect_material_property(a3, "", unreal.MaterialProperty.MP_OPACITY)
    ML.recompile_material(m)
    print(TAG, "Steil-Ausblendung eingebaut")

for name, (tex, st, gr) in MIS.items():
    pfad = f"{D}/{name}"
    mi = unreal.load_asset(pfad) if unreal.EditorAssetLibrary.does_asset_exist(pfad) else \
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, m)
    for p, s in (("BaseColor", "_BaseColor"), ("Normal", "_Normal"), ("Roughness", "_Roughness")):
        ML.set_material_instance_texture_parameter_value(mi, p, unreal.load_asset(tex + s))
    ML.set_material_instance_vector_parameter_value(mi, "UVStart", unreal.LinearColor(st[0], st[1], 0, 0))
    ML.set_material_instance_vector_parameter_value(mi, "UVGroesse", unreal.LinearColor(gr[0], gr[1], 0, 0))
    ML.set_material_instance_scalar_parameter_value(mi, "Roughness_Mul", 2.5)   # wie Testraum-Decals: nicht speckig glänzen
    ML.update_material_instance(mi)
    print(TAG, name, unreal.EditorAssetLibrary.save_loaded_asset(mi, False))
print(TAG, "M_AshBlutlache", unreal.EditorAssetLibrary.save_loaded_asset(m, False))
