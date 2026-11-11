# Wetter auf dem Boden (01.10.2026): fügt die Nässe-/Schnee-Funktion von Dynamic Volumetric Sky (MF_SnowandRain:
# Nässe mit Pfützen, Regenringen und Rinnspuren über MPC_SnowandRain.RainAmount, Schnee auf allem, was nach oben zeigt,
# über SnowAmount) in die Grund-Materialien von Boden, Wegen, Dächern und Bauteilen ein. Die Stärke stellt
# BP_AshSkyDriver zur Laufzeit (Nässe baut sich auf und trocknet, Schnee bleibt liegen und schmilzt).
# Zwei Arten Material:
#   - mit Material-Attributen (Landschaft, Felsen): Funktion zwischen den Attribut-Ausgang und das Material.
#   - mit Einzel-Ausgängen: Grundfarbe/Metall/Glanz/Rauheit/Normale/Umgebungsverdeckung → Attribute bündeln →
#     Funktion → wieder aufteilen → zurück an dieselben Ausgänge.
# 16.10.: repariert zuerst MF_Snow/MF_SnowandRain selbst (Attribute wurden nicht durchgereicht, s. repariere_durchreichen).
# Hersteller-Materialien unter Content/Vendor/ sind nicht in git – nach einer Neuinstallation dieses Skript erneut
# ausführen. Sicherung vor Änderungen an Hersteller-Dateien: Ash/Saved/VendorBackup/<Datum>/. ESRPG-Materialien sind in git (Eintrag in docs/esrpg-changes.md). Mehrfach ausführbar: ist die Funktion
# schon eingesetzt, passiert nichts.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_weather_ground.py --timeout 30   (Editor offen, kein Play)
# Ausgabe: "ASH-GROUND <Material>: eingesetzt | schon drin | FEHLT ..." und am Ende "ASH-GROUND fertig".
import unreal

MF = "/Game/Vendor/DynamicVolumetricSky/Materials/MaterialFunctions/MF_SnowandRain"
MGE = "/Game/Vendor/MedievalGameEnvironment/Materials/"
MATERIALS = [
    MGE + "Landscape/M_Landscape_Master",   # Tal-Landschaft
    MGE + "Masters/M_BlendMaster",          # Gelände-Felsen (Megascans)
    MGE + "Masters/M_BlendMaster_Paint",    # Wege (Spline-Straßen)
    MGE + "Masters/M_RoofMaster",           # Dächer
    MGE + "Masters/M_StandardMaster",       # Zäune, Kisten, Kleinkram
    MGE + "Masters/M_GlobalRGB_Blend",      # Balken, Hauswände
    MGE + "Masters/M_FoliageCustomWind",    # Gras und Pflanzen (01.10.)
    MGE + "Masters/M_StrawMaster",          # Stroh-Dächer
    "/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/Materials/MasterMaterials/MA_Summer",  # Fichten
    # nicht: MA_Imposter (Fichten-Fernansicht) – Normalen in Weltkoordinaten, die Funktion erwartet Tangenten-Normalen
    "/Game/EasySurvivalRPG/Materials/Masters/MM_Base",   # ESRPG-Bauteile und Gegenstände
    "/Game/EasySurvivalRPG/Materials/Masters/MM_Rocks",  # ESRPG-Felsen
    "/Game/Vendor/Brushify/Materials/Landscape/M_Landscape",   # neues Tal (04.10.): Brushify-Landschaft
    # Bäume im neuen Tal (04.10. mittags): MAE-Eichen, Brushify-Kiefern/-Fichten, Quixel-Buchen (Impostor-Masters nicht, s. o.)
    "/Game/Vendor/MAEOakForest/Materials/Environments/MA_MAEFoliage",
    "/Game/Vendor/Brushify/Materials/M_Foliage_Master",
    "/Game/Vendor/MSPresets/MS_Foliage_Material/MasterMaterials/MA_Foliage",
    # nicht: Brushify M_Grass_Master – nach dem Einsetzen kompilierten MI_Grass/MI_ShortGrass/MI_GrassDry nicht mehr (04.10., zurückgespielt)
]
# Einzel-Ausgang → Name des Attributs (MakeMaterialAttributes-Eingang = BreakMaterialAttributes-Ausgang)
PINS = [("MP_BASE_COLOR", "BaseColor"), ("MP_METALLIC", "Metallic"), ("MP_SPECULAR", "Specular"),
        ("MP_ROUGHNESS", "Roughness"), ("MP_NORMAL", "Normal"), ("MP_AMBIENT_OCCLUSION", "AmbientOcclusion")]
mel = unreal.MaterialEditingLibrary
P = unreal.MaterialProperty
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-GROUND: Play läuft – erst beenden")
mf = unreal.load_asset(MF)
if not mf:
    raise RuntimeError(f"ASH-GROUND: {MF} fehlt (Dynamic Volumetric Sky nicht unter Vendor/)")


def is_ours(node):
    return isinstance(node, unreal.MaterialExpressionMaterialFunctionCall) and node.get_editor_property("material_function") == mf


def xy(node):
    return node.get_editor_property("material_expression_editor_x"), node.get_editor_property("material_expression_editor_y")


def insert_attributes(mat):
    prop = P.MP_MATERIAL_ATTRIBUTES
    src = mel.get_material_property_input_node(mat, prop)
    if is_ours(src):
        return "schon drin"
    if src is None:
        return "FEHLT – Ausgang Material Attributes ist leer"
    out = mel.get_material_property_input_node_output_name(mat, prop)
    x, y = xy(src)
    call = mel.create_material_expression(mat, unreal.MaterialExpressionMaterialFunctionCall, x + 300, y)
    call.set_editor_property("material_function", mf)
    if not (mel.connect_material_expressions(src, out, call, "MaterialAttribute") and mel.connect_material_property(call, "Result", prop)):
        raise RuntimeError(f"ASH-GROUND {mat.get_path_name()}: Verbinden fehlgeschlagen")
    return f"eingesetzt (Attribute hinter {type(src).__name__})"


SCALARS = ("Metallic", "Specular", "Roughness", "AmbientOcclusion")


def empty_reroute(mat, node):
    # Umleitungs-Knoten ohne Eingang (MGE M_StandardMaster: Glanz): am Material-Ausgang galt das als "nicht verbunden",
    # im Bündel ist es ein Fehler → solche Ausgänge gar nicht ins Bündel nehmen (Attribut bleibt Standard)
    return isinstance(node, unreal.MaterialExpressionReroute) and not any(mel.get_inputs_for_material_expression(mat, node))


def mask_scalars(mat, make):
    # Einzelwert-Attribute nehmen nur einen Kanal – manche Materialien führen einen Vektor an Glanz/Metall (am
    # Material-Ausgang still gekürzt, im Bündel ein Fehler "Error on property Specular") → R-Kanal davor
    names = list(mel.get_material_expression_input_names(make))
    ins = mel.get_inputs_for_material_expression(mat, make)
    fixed = []
    for attr in SCALARS:
        node = ins[names.index(attr)]
        if node is None or isinstance(node, unreal.MaterialExpressionComponentMask) or empty_reroute(mat, node):
            continue
        out = mel.get_input_node_output_name_for_material_expression(make, node) or ""
        x, y = xy(make)
        mask = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, x - 200, y + 60 * len(fixed) + 80)
        mask.set_editor_property("r", True)
        for c in ("g", "b", "a"):
            mask.set_editor_property(c, False)
        if not (mel.connect_material_expressions(node, out, mask, "") and mel.connect_material_expressions(mask, "", make, attr)):
            raise RuntimeError(f"ASH-GROUND {mat.get_path_name()}: Kanal-Maske für {attr} fehlgeschlagen")
        fixed.append(attr)
    return fixed


def insert_split(mat):
    base = mel.get_material_property_input_node(mat, P.MP_BASE_COLOR)
    if isinstance(base, unreal.MaterialExpressionBreakMaterialAttributes):
        feeding = mel.get_inputs_for_material_expression(mat, base)
        if any(is_ours(n) for n in feeding):
            make = mel.get_inputs_for_material_expression(mat, feeding[0])[0]
            fixed = mask_scalars(mat, make)
            return ("eingesetzt (nachgebessert: Kanal-Maske " + ", ".join(fixed) + ")") if fixed else "schon drin"
    sources = []
    for prop_name, attr in PINS:
        prop = getattr(P, prop_name)
        node = mel.get_material_property_input_node(mat, prop)
        if node and not empty_reroute(mat, node):
            sources.append((prop, attr, node, mel.get_material_property_input_node_output_name(mat, prop)))
    if not sources:
        return "FEHLT – keine Ausgänge verbunden"
    x = max(xy(n)[0] for _, _, n, _ in sources) + 350
    y = min(xy(n)[1] for _, _, n, _ in sources)
    make = mel.create_material_expression(mat, unreal.MaterialExpressionMakeMaterialAttributes, x, y)
    call = mel.create_material_expression(mat, unreal.MaterialExpressionMaterialFunctionCall, x + 300, y)
    call.set_editor_property("material_function", mf)
    brk = mel.create_material_expression(mat, unreal.MaterialExpressionBreakMaterialAttributes, x + 600, y)
    for prop, attr, node, out in sources:
        if not mel.connect_material_expressions(node, out, make, attr):
            raise RuntimeError(f"ASH-GROUND {mat.get_path_name()}: {attr} nicht ins Bündel")
    mask_scalars(mat, make)
    if not mel.connect_material_expressions(make, "", call, "MaterialAttribute"):
        raise RuntimeError(f"ASH-GROUND {mat.get_path_name()}: Bündel nicht in die Funktion")
    if not any(mel.connect_material_expressions(call, "Result", brk, n) for n in ("Attr", "MaterialAttributes", "")):
        raise RuntimeError(f"ASH-GROUND {mat.get_path_name()}: Funktion nicht ins Aufteilen")
    for prop, attr, node, out in sources:
        if not mel.connect_material_property(brk, attr, prop):
            raise RuntimeError(f"ASH-GROUND {mat.get_path_name()}: {attr} nicht zurück an den Ausgang")
    return "eingesetzt (" + ", ".join(a for _, a, _, _ in sources) + ")"


def repariere_durchreichen(pfad):
    # 16.10.: In MF_SnowandRain und MF_Snow (Hersteller-Zustand) hing am Knoten "Set Material Attributes" nichts am Eingang
    # "MaterialAttributes" -> die Funktion gab NEUE Standard-Attribute aus, nur Grundfarbe/Glanz/Rauheit/Normale gesetzt.
    # Bei Attribut-Materialien gingen so Opazitätsmaske (Laub = volle undurchsichtige Karten, "Glasscherben"), Wind (WPO),
    # Shading-Modell (Blatt-Durchleuchtung) und AO verloren. Fix: Funktions-Eingang an diesen Eingang hängen. Mehrfach ausführbar.
    f = unreal.load_asset(pfad)
    ex = mel.get_material_function_expressions(f)
    inp = [e for e in ex if isinstance(e, unreal.MaterialExpressionFunctionInput)]
    st = [e for e in ex if isinstance(e, unreal.MaterialExpressionSetMaterialAttributes)]
    if len(inp) != 1 or len(st) != 1:
        raise RuntimeError(f"ASH-GROUND {pfad}: erwartet 1 Eingang + 1 Set-Knoten, gefunden {len(inp)} + {len(st)}")
    if mel.get_inputs_for_material_function_expression(f, st[0])[0]:
        return "schon durchgereicht"
    if not mel.connect_material_expressions(inp[0], "", st[0], "MaterialAttributes"):
        raise RuntimeError(f"ASH-GROUND {pfad}: Durchreichen nicht verbunden")
    mel.update_material_function(f, None)
    unreal.EditorAssetLibrary.save_loaded_asset(f, only_if_is_dirty=False)
    return "repariert (Attribute werden jetzt durchgereicht)"


for fpfad in (MF.rsplit("/", 1)[0] + "/MF_Snow", MF):
    print(f"ASH-GROUND {fpfad}: {repariere_durchreichen(fpfad)}")

for path in MATERIALS:
    mat = unreal.load_asset(path)
    if not mat:
        print(f"ASH-GROUND {path}: FEHLT")
        continue
    result = insert_attributes(mat) if mat.get_editor_property("use_material_attributes") else insert_split(mat)
    if result.startswith("eingesetzt"):
        mel.recompile_material(mat)
        unreal.EditorAssetLibrary.save_loaded_asset(mat, only_if_is_dirty=False)
    print(f"ASH-GROUND {path}: {result}")
print("ASH-GROUND fertig")
