"""Erzfels-Material (04.10., S7even: "Prüfe nochmal alle Ressourcen nach Optik ... sieht kacke aus"): statt den ganzen Fels
einzufärben (MI_Ash_Fels_Kupfer/Eisen: blassgelber bzw. knallroter Klumpen) behält der Fels seine echte Textur, darüber liegen
Erzadern aus einem Rauschen in Objekt-Koordinaten (wandern mit dem Fels mit, jeder Fels anders gedreht/skaliert = anders):
  Adern   = 1 - |Rauschen*2-1|, auf Breite "VeinWidth" geschärft, nur in Flecken (zweites, gröberes Rauschen)
  Farbe   = Fels-Textur entsättigt x OreColor (Detail bleibt), Fels sonst x RockTint
  Rauheit = Fels 0.85, Ader OreRoughness; Metallic = Ader x OreMetallic
Legt an: Ash/Items/Resources/Materials/M_Ash_Erzfels, MI_Ash_Erz_Kupfer (Malachit-Adern auf MAE-Großfels),
MI_Ash_Erz_Eisen (Rost-Streifen auf Brushify-Fels) und setzt sie auf SM_AshRock_Copper / SM_AshRock_Iron (Nanite an).
Außerdem Lehm: MI_Ash_Lehm_Erde (Brushify-Schlamm, nasse dunkle Flecken) auf SM_AshClay_Mound, DefaultMesh von BP_AshCollectable_Clay.
Aufruf: ue_remote.py "G:/Game/Tools/make_ore_material.py" --project Ash --timeout 600   (kein Play)"""
import unreal

TAG = "ASH-ERZ"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
D = "/Game/Ash/Items/Resources/Materials"
MP = unreal.MaterialProperty
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")

path = f"{D}/M_Ash_Erzfels"
if eal.does_asset_exist(path):
    mat = unreal.load_asset(path)
    mel.delete_all_material_expressions(mat)
else:
    mat = tools.create_asset("M_Ash_Erzfels", D, unreal.Material, unreal.MaterialFactoryNew())
X = [0]


def node(cls, x, y, **props):
    e = mel.create_material_expression(mat, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def link(a, b, out="", inp=""):
    if not mel.connect_material_expressions(a, out, b, inp):
        raise RuntimeError(f"{TAG}: Verbindung {a.get_name()}.{out} -> {b.get_name()}.{inp} fehlgeschlagen")


def scalar(name, val, x, y):
    return node(unreal.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=val)


def vector(name, col, x, y):
    return node(unreal.MaterialExpressionVectorParameter, x, y, parameter_name=name, default_value=unreal.LinearColor(*col))


bc = node(unreal.MaterialExpressionTextureSampleParameter2D, -1400, -300, parameter_name="BaseColor",
          texture=unreal.load_asset("/Game/Vendor/MAEOakForest/Textures/Environments/Rocks/T_Large_Rock_a_BaseColor"))
# Normal: Brushify liefert echte Normal-Maps (TC_Normalmap), MAE speichert sie als lineare Farbtextur (TC_Default, kein sRGB)
# -> zwei Eingänge, Umschalter "NormalIsLinear" (sonst bricht die Übersetzung ab: "Sampler type is Normal, should be Linear Color")
nmn = node(unreal.MaterialExpressionTextureSampleParameter2D, -1400, 250, parameter_name="NormalMap",
           sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,
           texture=unreal.load_asset("/Game/Vendor/Brushify/Meshes/Ground/Fantasy/Rocks/FantasyRock_02/T_FantasyRock_02_N"))
nml = node(unreal.MaterialExpressionTextureSampleParameter2D, -1400, 450, parameter_name="NormalLinear",
           sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,
           texture=unreal.load_asset("/Game/Vendor/MAEOakForest/Textures/Environments/Rocks/T_Large_Rock_a_Normal"))
un2 = node(unreal.MaterialExpressionConstant, -1200, 550, r=2.0)
unm = node(unreal.MaterialExpressionMultiply, -1100, 450)
un1 = node(unreal.MaterialExpressionConstant, -1100, 550, r=1.0)
uns = node(unreal.MaterialExpressionSubtract, -950, 450)
nm = node(unreal.MaterialExpressionStaticSwitchParameter, -800, 350, parameter_name="NormalIsLinear", default_value=False)
# Kachelung (für Lehm/Schlamm-Texturen auf gescannten Formen)
uv = node(unreal.MaterialExpressionTextureCoordinate, -1800, -100)
til = scalar("Tiling", 1.0, -1800, 0)
uvm = node(unreal.MaterialExpressionMultiply, -1600, -50)
link(uv, uvm, "", "A")
link(til, uvm, "", "B")
for smp in (bc, nmn, nml):
    link(uvm, smp, "", "UVs")
# Adern: Rauschen in Objekt-Koordinaten (cm)
pos = node(unreal.MaterialExpressionLocalPosition, -1800, 700)
vs = scalar("VeinScale", 0.012, -1800, 800)
pmul = node(unreal.MaterialExpressionMultiply, -1600, 700)
link(pos, pmul, "", "A")
link(vs, pmul, "", "B")
n1 = node(unreal.MaterialExpressionNoise, -1400, 700, scale=1.0, quality=2, levels=3, output_min=0.0, output_max=1.0,
          noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU, turbulence=False)
link(pmul, n1, "", "World Position")
two = node(unreal.MaterialExpressionConstant, -1400, 850, r=2.0)
m2 = node(unreal.MaterialExpressionMultiply, -1200, 700)
link(n1, m2, "", "A")
link(two, m2, "", "B")
one = node(unreal.MaterialExpressionConstant, -1200, 850, r=1.0)
s1 = node(unreal.MaterialExpressionSubtract, -1050, 700)
link(m2, s1, "", "A")
link(one, s1, "", "B")
ab = node(unreal.MaterialExpressionAbs, -900, 700)
link(s1, ab)
ridge = node(unreal.MaterialExpressionOneMinus, -750, 700)
link(ab, ridge)
vw = scalar("VeinWidth", 0.12, -750, 850)
inv = node(unreal.MaterialExpressionOneMinus, -600, 850)
link(vw, inv)
s2 = node(unreal.MaterialExpressionSubtract, -600, 700)
link(ridge, s2, "", "A")
link(inv, s2, "", "B")
dv = node(unreal.MaterialExpressionDivide, -450, 700)
link(s2, dv, "", "A")
link(vw, dv, "", "B")
veins = node(unreal.MaterialExpressionSaturate, -300, 700)
link(dv, veins)
# Flecken: gröberes Rauschen, nur dort gibt es Adern
ps = scalar("PatchScale", 0.004, -1800, 1000)
pmul2 = node(unreal.MaterialExpressionMultiply, -1600, 1000)
link(pos, pmul2, "", "A")
link(ps, pmul2, "", "B")
n2 = node(unreal.MaterialExpressionNoise, -1400, 1000, scale=1.0, quality=1, levels=2, output_min=0.0, output_max=1.0,
          noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU, turbulence=False)
link(pmul2, n2, "", "World Position")
pa = scalar("PatchAmount", 0.55, -1200, 1150)
padd = node(unreal.MaterialExpressionAdd, -1050, 1000)
link(n2, padd, "", "A")
link(pa, padd, "", "B")
pc = node(unreal.MaterialExpressionConstant, -1050, 1150, r=4.0)
pmul3 = node(unreal.MaterialExpressionMultiply, -900, 1000)
link(padd, pmul3, "", "A")
link(pc, pmul3, "", "B")
half = node(unreal.MaterialExpressionConstant, -900, 1150, r=3.0)
psub = node(unreal.MaterialExpressionSubtract, -750, 1000)
link(pmul3, psub, "", "A")
link(half, psub, "", "B")
patch = node(unreal.MaterialExpressionSaturate, -600, 1000)
link(psub, patch)
mask = node(unreal.MaterialExpressionMultiply, -150, 800)
link(veins, mask, "", "A")
link(patch, mask, "", "B")
# Farben
rt = vector("RockTint", (1, 1, 1, 1), -1100, -450)
rock = node(unreal.MaterialExpressionMultiply, -900, -350)
link(bc, rock, "RGB", "A")
link(rt, rock, "", "B")
des = node(unreal.MaterialExpressionDesaturation, -1100, -150)
link(bc, des, "RGB", "")
oc = vector("OreColor", (0.06, 0.42, 0.30, 1), -1100, 0)
ob = scalar("OreBrightness", 2.2, -1100, 120)
om1 = node(unreal.MaterialExpressionMultiply, -900, -100)
link(des, om1, "", "A")
link(oc, om1, "", "B")
om2 = node(unreal.MaterialExpressionMultiply, -750, -100)
link(om1, om2, "", "A")
link(ob, om2, "", "B")
lerp = node(unreal.MaterialExpressionLinearInterpolate, -400, -250)
link(rock, lerp, "", "A")
link(om2, lerp, "", "B")
link(mask, lerp, "", "Alpha")
mel.connect_material_property(lerp, "", MP.MP_BASE_COLOR)
rr = scalar("RockRoughness", 0.85, -700, 250)
orr = scalar("OreRoughness", 0.45, -700, 350)
rl = node(unreal.MaterialExpressionLinearInterpolate, -400, 250)
link(rr, rl, "", "A")
link(orr, rl, "", "B")
link(mask, rl, "", "Alpha")
mel.connect_material_property(rl, "", MP.MP_ROUGHNESS)
omt = scalar("OreMetallic", 0.15, -400, 450)
mm = node(unreal.MaterialExpressionMultiply, -250, 450)
link(mask, mm, "", "A")
link(omt, mm, "", "B")
mel.connect_material_property(mm, "", MP.MP_METALLIC)
link(nml, unm, "RGB", "A")
link(un2, unm, "", "B")
link(unm, uns, "", "A")
link(un1, uns, "", "B")
# MAE speichert nur X/Y sinnvoll (Blau-Kanal ist nicht Z -> Fels wurde schwarz) -> Z aus X/Y berechnen
rg = node(unreal.MaterialExpressionComponentMask, -950, 550, r=True, g=True, b=False, a=False)
link(uns, rg)
dz = node(unreal.MaterialExpressionDeriveNormalZ, -850, 550)
link(rg, dz, "", "InXY")
link(dz, nm, "", "True")
link(nmn, nm, "RGB", "False")
mel.connect_material_property(nm, "", MP.MP_NORMAL)
mat.set_editor_property("used_with_nanite", True)
mat.set_editor_property("used_with_instanced_static_meshes", True)
mel.recompile_material(mat)
eal.save_loaded_asset(mat, False)


def mi(name, bc_tex, n_tex, linear_normal, vecs, scalars):
    p = f"{D}/{name}"
    inst = unreal.load_asset(p) if eal.does_asset_exist(p) else tools.create_asset(name, D, unreal.MaterialInstanceConstant,
                                                                                    unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(inst, mat)
    mel.set_material_instance_texture_parameter_value(inst, "BaseColor", unreal.load_asset(bc_tex))
    mel.set_material_instance_texture_parameter_value(inst, "NormalLinear" if linear_normal else "NormalMap", unreal.load_asset(n_tex))
    mel.set_material_instance_static_switch_parameter_value(inst, "NormalIsLinear", linear_normal)
    for k, c in vecs.items():
        mel.set_material_instance_vector_parameter_value(inst, k, unreal.LinearColor(*c))
    for k, v in scalars.items():
        mel.set_material_instance_scalar_parameter_value(inst, k, v)
    mel.update_material_instance(inst)
    eal.save_loaded_asset(inst, False)
    return inst


MAE = "/Game/Vendor/MAEOakForest/Textures/Environments/Rocks/"
BR = "/Game/Vendor/Brushify/Meshes/Ground/Fantasy/Rocks/FantasyRock_02/"
cu = mi("MI_Ash_Erz_Kupfer", MAE + "T_Large_Rock_a_BaseColor", MAE + "T_Large_Rock_a_Normal", True,
        {"OreColor": (0.05, 0.40, 0.28, 1), "RockTint": (0.82, 0.82, 0.80, 1)},
        {"VeinWidth": 0.13, "PatchAmount": 0.55, "OreBrightness": 2.4, "OreRoughness": 0.4, "OreMetallic": 0.1})
fe = mi("MI_Ash_Erz_Eisen", BR + "T_FantasyRock_02_D", BR + "T_FantasyRock_02_N", False,
        {"OreColor": (0.30, 0.12, 0.05, 1), "RockTint": (0.62, 0.60, 0.58, 1)},
        {"VeinWidth": 0.38, "PatchAmount": 0.70, "OreBrightness": 1.7, "OreRoughness": 0.6, "OreMetallic": 0.25, "VeinScale": 0.009})
MUD = "/Game/Vendor/Brushify/Materials/Landscape/Textures/Mud/"
cl = mi("MI_Ash_Lehm_Erde", MUD + "T_Mud_D", MUD + "T_Mud_N", False,
        {"OreColor": (0.16, 0.10, 0.065, 1), "RockTint": (0.66, 0.48, 0.34, 1)},
        {"Tiling": 3.0, "VeinWidth": 0.7, "PatchAmount": 0.62, "OreBrightness": 1.4, "OreRoughness": 0.2, "OreMetallic": 0.0,
         "RockRoughness": 0.7, "VeinScale": 0.02})
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
# Lehmstelle: flacher Hügel (Form des Megascans-Moospolsters, 1,7 x 1,7 x 0,37 m) mit nassem Lehm statt 20-cm-Steinchen
mound = "/Game/Ash/Items/Resources/SM_AshClay_Mound"
if not eal.does_asset_exist(mound):
    eal.duplicate_asset("/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/IcelandicMossClusters/SM_IcelandicMossClusters_04", mound)
mm_ = unreal.load_asset(mound)
mm_.set_material(0, cl)
eal.save_loaded_asset(mm_, False)
clay_bp = unreal.load_asset("/Game/Ash/Items/Resources/BP_AshCollectable_Clay")
unreal.get_default_object(clay_bp.generated_class()).set_editor_property("DefaultMesh", mm_)
unreal.BlueprintEditorLibrary.compile_blueprint(clay_bp)
clay_bp.modify()
eal.save_loaded_asset(clay_bp, False)
for mesh_path, inst in (("/Game/Ash/Items/Resources/SM_AshRock_Copper", cu), ("/Game/Ash/Items/Resources/SM_AshRock_Iron", fe)):
    m = unreal.load_asset(mesh_path)
    for i in range(len(m.static_materials)):
        m.set_material(i, inst)
    ns = m.get_editor_property("nanite_settings")
    if not ns.enabled:
        ns.enabled = True
        smes.set_nanite_settings(m, ns, apply_changes=True)
    eal.save_loaded_asset(m, False)
print(f"{TAG} M_Ash_Erzfels mit {len(mel.get_material_expressions(mat)) if hasattr(mel, 'get_material_expressions') else '?'} Knoten; "
      f"Kupfer -> {cu.get_name()}, Eisen -> {fe.get_name()}")
