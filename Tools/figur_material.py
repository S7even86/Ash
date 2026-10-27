# Charakter-Erstellung Teil 2 (Plan Aufgabe 1): Gesichtsmaterial mit Ash-Schicht und Instanzen je Kopf; Schmutz-Schicht am Körper.
# Teile (Argument):
#   gesicht  – M_AshFaceBaked = Kopie von Epics M_skin_unified_baked unter /Game/Ash/Characters/Player/Figur/Material, Attribute aufbrechen,
#              Ash-Schicht (Masken AshFreckles/AshTattoo/AshScar/AshDirt, Stärken, AshTattooColor, AshAge) auf BaseColor/Roughness, neu bündeln
#   koepfe   – je Kopf MI_AshFace_K<n>: Kopie von <Kopf>/Face/Materials/MI_Face_Skin_Baked_LOD1 mit Elternmaterial M_AshFaceBaked
#   koerper  – M_AshSkinBaked (Kleidung) bekommt die Schmutz-Schicht (AshDirt, AshDirtStrength) zwischen Break und Make
#   alter    – Alter voll an Gesicht und Körper: fahler, Altersflecken (AshAgeSpots), matter (27.10.; nach gesicht/koerper)
#   tattoo_koerper – Körper bekommt die Tattoo-Schicht (Arm-Motive, 27.10.; nach alter)
#   tattoo3  – Tattoo-Schichten 2 und 3 (Maske, Stärke, Farbe) in Gesicht und Körper (27.10.; nach tattoo_koerper)
#   check    – Parameter vorhanden, Instanzen kompiliert -> ASH-FIGURMAT PASSED | FAILED
# Mehrfach ausführbar (Vorhandenes bleibt). Aufruf: ue_remote.py "G:/Game/Tools/figur_material.py gesicht" --timeout 300  (Editor offen, kein Play)
# Muster: Tools/kleidung_setup.py Teil material (Break/Make, weil das Epic-Material gebündelte Materialattribute nutzt).
import sys

import unreal

TAG = "ASH-FIGURMAT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
TEIL = sys.argv[1] if len(sys.argv) > 1 else "check"
FIGUR = "/Game/Ash/Characters/Player/Figur"
MATDIR = f"{FIGUR}/Material"
MASKEN = f"{FIGUR}/Masken"
SRC_M = "/Game/MetaHumans/Common/Lookdev_UHM/Skin/Materials/M_skin_unified_baked"
KOERPER_M = "/Game/Ash/Characters/Player/Kleidung/M_AshSkinBaked"
KOEPFE = "/Game/Ash/Characters/MetaHumans/Koepfe"
SCHWARZ = f"{MASKEN}/T_AshMask_Black"
GRUPPE = "AshFigur"
# Schicht: (Parametername Maske, Stärke, Farbe/Faktor auf BaseColor, Ziel-Rauheit oder None)
SCHICHTEN = [
    ("AshFreckles", "AshFrecklesStrength", (0.55, 0.45, 0.40), None),
    ("AshTattoo", "AshTattooStrength", None, None),            # Farbe aus AshTattooColor (Vektorparameter)
    ("AshScar", "AshScarStrength", (1.35, 0.70, 0.66), 0.80),
    ("AshDirt", "AshDirtStrength", (0.42, 0.33, 0.24), 0.95),
]
PINS = ["BaseColor", "Metallic", "Specular", "Roughness", "Anisotropy", "EmissiveColor", "Opacity", "OpacityMask", "Normal", "Tangent",
        "WorldPositionOffset", "SubsurfaceColor", "ClearCoat", "ClearCoatRoughness", "AmbientOcclusion", "Refraction", "PixelDepthOffset",
        "ShadingModel", "Displacement"] + [f"CustomizedUV{i}" for i in range(8)]


def expr(m, cls, x, y, **props):
    e = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def vorhandene(m):
    out = {}
    for e in mel.get_material_expressions(m) if hasattr(mel, "get_material_expressions") else []:
        try:
            n = str(e.get_editor_property("parameter_name"))
            if n.startswith("Ash"):
                out[n] = e
        except Exception:
            pass
        try:
            if e.get_editor_property("desc") == GRUPPE:
                out["__make"] = e
        except Exception:
            pass
    return out


def schicht_bauen(m, brk, mk, schichten, mit_alter):
    """Verbindet brk -> (Schicht) -> mk für BaseColor und Roughness; alle anderen Pins direkt. Gibt die neuen Parameterknoten zurück."""
    schwarz = unreal.load_asset(SCHWARZ)
    knoten = {}
    bc_src, bc_pin = brk, "BaseColor"
    rg_src, rg_pin = brk, "Roughness"
    y = -1400
    for i, (maske, staerke, farbe, rauheit) in enumerate(schichten):
        tex = expr(m, unreal.MaterialExpressionTextureSampleParameter2D, -2000, y, parameter_name=maske, group=GRUPPE,
                   sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, texture=schwarz)
        st = expr(m, unreal.MaterialExpressionScalarParameter, -2000, y + 180, parameter_name=staerke, group=GRUPPE, default_value=0.0)
        a = expr(m, unreal.MaterialExpressionMultiply, -1700, y + 60)           # Alpha = Maske.R * Stärke
        mel.connect_material_expressions(tex, "R", a, "A"); mel.connect_material_expressions(st, "", a, "B")
        if farbe is None:
            col = expr(m, unreal.MaterialExpressionVectorParameter, -1700, y - 160, parameter_name="AshTattooColor", group=GRUPPE,
                       default_value=unreal.LinearColor(0.03, 0.04, 0.08, 1.0))
            knoten["AshTattooColor"] = col
            ziel = col; ziel_pin = ""
        else:
            k3 = expr(m, unreal.MaterialExpressionConstant3Vector, -1700, y - 160, constant=unreal.LinearColor(*farbe, 1.0))
            mult = expr(m, unreal.MaterialExpressionMultiply, -1450, y - 100)   # BaseColor * Farbfaktor
            mel.connect_material_expressions(bc_src, bc_pin, mult, "A"); mel.connect_material_expressions(k3, "", mult, "B")
            ziel = mult; ziel_pin = ""
        lerp = expr(m, unreal.MaterialExpressionLinearInterpolate, -1200, y)
        mel.connect_material_expressions(bc_src, bc_pin, lerp, "A"); mel.connect_material_expressions(ziel, ziel_pin, lerp, "B")
        mel.connect_material_expressions(a, "", lerp, "Alpha")
        bc_src, bc_pin = lerp, ""
        if rauheit is not None:
            kr = expr(m, unreal.MaterialExpressionConstant, -1450, y + 240, r=rauheit)
            lr = expr(m, unreal.MaterialExpressionLinearInterpolate, -1200, y + 220)
            mel.connect_material_expressions(rg_src, rg_pin, lr, "A"); mel.connect_material_expressions(kr, "", lr, "B")
            mel.connect_material_expressions(a, "", lr, "Alpha")
            rg_src, rg_pin = lr, ""
        knoten[maske] = tex; knoten[staerke] = st
        y += 420
    if mit_alter:
        # Alter: Haut leicht entsättigt und dunkler, Stärke AshAge (0–1); Falten über "Micro Skin Normal Strength" zur Laufzeit
        age = expr(m, unreal.MaterialExpressionScalarParameter, -2000, y, parameter_name="AshAge", group=GRUPPE, default_value=0.0)
        des = expr(m, unreal.MaterialExpressionDesaturation, -1700, y - 60)
        mel.connect_material_expressions(bc_src, bc_pin, des, "")
        kf = expr(m, unreal.MaterialExpressionConstant, -2000, y - 120, r=0.6)      # nur teilweise entsättigen, sonst Leichenblässe
        mel.connect_material_expressions(kf, "", des, "Fraction")
        dunkel = expr(m, unreal.MaterialExpressionMultiply, -1450, y - 60)
        k = expr(m, unreal.MaterialExpressionConstant, -1700, y + 120, r=0.88)
        mel.connect_material_expressions(des, "", dunkel, "A"); mel.connect_material_expressions(k, "", dunkel, "B")
        halb = expr(m, unreal.MaterialExpressionMultiply, -1700, y + 220)
        kh = expr(m, unreal.MaterialExpressionConstant, -2000, y + 240, r=0.35)
        mel.connect_material_expressions(age, "", halb, "A"); mel.connect_material_expressions(kh, "", halb, "B")
        lerp = expr(m, unreal.MaterialExpressionLinearInterpolate, -1200, y)
        mel.connect_material_expressions(bc_src, bc_pin, lerp, "A"); mel.connect_material_expressions(dunkel, "", lerp, "B")
        mel.connect_material_expressions(halb, "", lerp, "Alpha")
        bc_src, bc_pin = lerp, ""
        knoten["AshAge"] = age
    fehl = []
    for pn in PINS:
        if pn == "BaseColor":
            ok = mel.connect_material_expressions(bc_src, bc_pin, mk, pn)
        elif pn == "Roughness":
            ok = mel.connect_material_expressions(rg_src, rg_pin, mk, pn)
        else:
            ok = mel.connect_material_expressions(brk, pn, mk, pn)
        if not ok:
            fehl.append(pn)
    return knoten, fehl


if TEIL == "gesicht":
    ziel = f"{MATDIR}/M_AshFaceBaked"
    if not eal.does_asset_exist(ziel):
        if not eal.duplicate_asset(SRC_M, ziel):
            raise RuntimeError(f"{TAG}: Kopie {SRC_M} -> {ziel} fehlgeschlagen")
        print(TAG, "Kopie angelegt", ziel)
    m = unreal.load_asset(ziel)
    vorh = vorhandene(m)
    if "__make" in vorh:
        print(TAG, "Ash-Schicht schon vorhanden:", sorted(k for k in vorh if k != "__make"))
    else:
        ma_in = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
        if ma_in is None:
            raise RuntimeError(f"{TAG}: kein Material-Attribute-Eingang gefunden")
        brk = expr(m, unreal.MaterialExpressionBreakMaterialAttributes, -2300, -300)
        mk = expr(m, unreal.MaterialExpressionMakeMaterialAttributes, -600, -300, desc=GRUPPE)
        mel.connect_material_expressions(ma_in, "", brk, "Attr")
        knoten, fehl = schicht_bauen(m, brk, mk, SCHICHTEN, True)
        ok_out = mel.connect_material_property(mk, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
        print(TAG, "Schicht gebaut:", sorted(knoten), "| nicht verbundene Pins:", fehl or "keine", "| Ausgang", ok_out)
    mel.recompile_material(m)
    print(TAG, "gespeichert", eal.save_loaded_asset(m, only_if_is_dirty=False))
elif TEIL == "koepfe":
    m = unreal.load_asset(f"{MATDIR}/M_AshFaceBaked")
    for n in (1, 2, 3, 4):
        src = f"{KOEPFE}/Unpacked/MH_Ash_M_K{n}/Face/Materials/MI_Face_Skin_Baked_LOD1"
        ziel = f"{MATDIR}/MI_AshFace_K{n}"
        if not eal.does_asset_exist(ziel):
            if not eal.duplicate_asset(src, ziel):
                print(TAG, "Kopie fehlgeschlagen", src); continue
        mi = unreal.load_asset(ziel)
        if mi.get_editor_property("parent") != m:
            mel.set_material_instance_parent(mi, m)
        # Schalter der Epic-Quelle übernehmen (26.10., „Kopf hat andere Farbe als Körper“): die Quelle erbt „Use Baked Material“, „Use Animated
        # Maps“, „Use Delta Maps“ von MI_Head_Baked_LOD0; nach dem Umhängen auf unser Material standen sie auf den Material-Standards (aus),
        # die Haut lief ungebacken und blass, die Tönung „Post-Bake“ griff nicht.
        quelle = unreal.load_asset(src)
        geaendert = []
        for name in mel.get_static_switch_parameter_names(quelle):
            soll = mel.get_material_instance_static_switch_parameter_value(quelle, name)
            if mel.get_material_instance_static_switch_parameter_value(mi, name) != soll:
                mel.set_material_instance_static_switch_parameter_value(mi, name, soll); geaendert.append(f"{name}={soll}")
        if geaendert:
            print(TAG, f"MI_AshFace_K{n} Schalter gesetzt:", geaendert)
        mel.update_material_instance(mi)
        print(TAG, f"MI_AshFace_K{n}", "eltern", mi.get_editor_property("parent").get_name(), "gespeichert", eal.save_loaded_asset(mi, only_if_is_dirty=False))
elif TEIL == "koerper":
    m = unreal.load_asset(KOERPER_M)
    vorh = vorhandene(m)
    if "AshDirt" in vorh:
        print(TAG, "Körper: Schmutz-Schicht schon vorhanden")
    else:
        # Kette aus dem Kleidungs-Kapitel: ... -> Break (AshKleidung) -> Make (desc AshKleidung) -> Ausgang. Wir hängen die Schicht dazwischen.
        mk = next((e for e in mel.get_material_expressions(m) if isinstance(e, unreal.MaterialExpressionMakeMaterialAttributes)), None)
        brk = next((e for e in mel.get_material_expressions(m) if isinstance(e, unreal.MaterialExpressionBreakMaterialAttributes)), None)
        if mk is None or brk is None:
            raise RuntimeError(f"{TAG}: Körper ohne Break/Make (Kleidungs-Kapitel zuerst)")
        # Opacity-Mask-Verbindung merken (die Schicht verbindet alle anderen Pins direkt neu)
        schwarz = unreal.load_asset(SCHWARZ)
        tex = expr(m, unreal.MaterialExpressionTextureSampleParameter2D, -2000, -1400, parameter_name="AshDirt", group=GRUPPE,
                   sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, texture=schwarz)
        st = expr(m, unreal.MaterialExpressionScalarParameter, -2000, -1220, parameter_name="AshDirtStrength", group=GRUPPE, default_value=0.0)
        a = expr(m, unreal.MaterialExpressionMultiply, -1700, -1340)
        mel.connect_material_expressions(tex, "R", a, "A"); mel.connect_material_expressions(st, "", a, "B")
        k3 = expr(m, unreal.MaterialExpressionConstant3Vector, -1700, -1560, constant=unreal.LinearColor(0.42, 0.33, 0.24, 1.0))
        mult = expr(m, unreal.MaterialExpressionMultiply, -1450, -1500)
        mel.connect_material_expressions(brk, "BaseColor", mult, "A"); mel.connect_material_expressions(k3, "", mult, "B")
        lerp = expr(m, unreal.MaterialExpressionLinearInterpolate, -1200, -1400)
        mel.connect_material_expressions(brk, "BaseColor", lerp, "A"); mel.connect_material_expressions(mult, "", lerp, "B")
        mel.connect_material_expressions(a, "", lerp, "Alpha")
        kr = expr(m, unreal.MaterialExpressionConstant, -1450, -1160, r=0.95)
        lr = expr(m, unreal.MaterialExpressionLinearInterpolate, -1200, -1180)
        mel.connect_material_expressions(brk, "Roughness", lr, "A"); mel.connect_material_expressions(kr, "", lr, "B")
        mel.connect_material_expressions(a, "", lr, "Alpha")
        ok1 = mel.connect_material_expressions(lerp, "", mk, "BaseColor"); ok2 = mel.connect_material_expressions(lr, "", mk, "Roughness")
        print(TAG, "Körper: Schmutz-Schicht gebaut", ok1, ok2)
    mel.recompile_material(m)
    print(TAG, "Körper gespeichert", eal.save_loaded_asset(m, only_if_is_dirty=False))
    for p in ("/Game/Ash/Characters/Player/Kleidung/MI_AshBody_Base", "/Game/MetaHumans/MH_Ash_M/Body/Materials/MI_Body_Baked"):
        mi = unreal.load_asset(p)
        if mi:
            mel.update_material_instance(mi); eal.save_loaded_asset(mi, only_if_is_dirty=False)
elif TEIL == "alter":
    # 27.10. (S7even „beim alter ändert sich nur die haarfarbe“): Alter wirkte nur mit 35 % und nur im Gesicht. Jetzt voll (Alt = 1),
    # an Gesicht UND Körper: Haut fahler, Altersflecken (Masken T_AshAgeSpots_*, Stärke AshAge²), Haut matter. Hängt sich hinter die
    # vorhandenen Schichten (Knoten über ihre feste Lage aus den Teilen gesicht/koerper gefunden). Mehrfach ausführbar.
    def bei(m, cls, x, y):
        for e in mel.get_material_expressions(m):
            if isinstance(e, cls) and e.get_editor_property("material_expression_editor_x") == x \
                    and e.get_editor_property("material_expression_editor_y") == y:
                return e
        raise RuntimeError(f"{TAG}: kein {cls.__name__} bei {x},{y} in {m.get_name()}")

    def alter_kette(m, mk, bc, rg, age, flecken, mit_haut, y):
        if mit_haut:
            des = expr(m, unreal.MaterialExpressionDesaturation, -1000, y)
            mel.connect_material_expressions(bc, "", des, "")
            mel.connect_material_expressions(expr(m, unreal.MaterialExpressionConstant, -1200, y - 120, r=0.3), "", des, "Fraction")
            hell = expr(m, unreal.MaterialExpressionMultiply, -850, y)
            mel.connect_material_expressions(des, "", hell, "A")
            mel.connect_material_expressions(expr(m, unreal.MaterialExpressionConstant, -1000, y + 120, r=0.95), "", hell, "B")
            l0 = expr(m, unreal.MaterialExpressionLinearInterpolate, -700, y)
            mel.connect_material_expressions(bc, "", l0, "A"); mel.connect_material_expressions(hell, "", l0, "B")
            mel.connect_material_expressions(age, "", l0, "Alpha")
            bc = l0
        tex = expr(m, unreal.MaterialExpressionTextureSampleParameter2D, -1000, y + 260, parameter_name="AshAgeSpots", group=GRUPPE,
                   sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, texture=unreal.load_asset(f"{MASKEN}/{flecken}"))
        a2 = expr(m, unreal.MaterialExpressionMultiply, -850, y + 400)          # AshAge², Flecken erst ab Reif deutlich
        mel.connect_material_expressions(age, "", a2, "A"); mel.connect_material_expressions(age, "", a2, "B")
        a = expr(m, unreal.MaterialExpressionMultiply, -700, y + 300)
        mel.connect_material_expressions(tex, "R", a, "A"); mel.connect_material_expressions(a2, "", a, "B")
        braun = expr(m, unreal.MaterialExpressionMultiply, -700, y + 160)
        mel.connect_material_expressions(bc, "", braun, "A")
        mel.connect_material_expressions(expr(m, unreal.MaterialExpressionConstant3Vector, -850, y + 160,
                                              constant=unreal.LinearColor(0.62, 0.48, 0.36, 1.0)), "", braun, "B")
        l1 = expr(m, unreal.MaterialExpressionLinearInterpolate, -550, y)
        mel.connect_material_expressions(bc, "", l1, "A"); mel.connect_material_expressions(braun, "", l1, "B")
        mel.connect_material_expressions(a, "", l1, "Alpha")
        ah = expr(m, unreal.MaterialExpressionMultiply, -700, y + 560)
        mel.connect_material_expressions(age, "", ah, "A")
        mel.connect_material_expressions(expr(m, unreal.MaterialExpressionConstant, -850, y + 600, r=0.5), "", ah, "B")
        lr = expr(m, unreal.MaterialExpressionLinearInterpolate, -550, y + 500)
        mel.connect_material_expressions(rg, "", lr, "A")
        mel.connect_material_expressions(expr(m, unreal.MaterialExpressionConstant, -700, y + 680, r=0.85), "", lr, "B")
        mel.connect_material_expressions(ah, "", lr, "Alpha")
        return mel.connect_material_expressions(l1, "", mk, "BaseColor"), mel.connect_material_expressions(lr, "", mk, "Roughness")

    # Gesicht: vorhandene Alters-Schicht auf volle Stärke, dann Flecken + Rauheit dahinter
    m = unreal.load_asset(f"{MATDIR}/M_AshFaceBaked")
    vorh = vorhandene(m)
    if "AshAgeSpots" in vorh:
        print(TAG, "Gesicht: Alter schon verstärkt")
    else:
        ya = vorh["AshAge"].get_editor_property("material_expression_editor_y")
        yd = vorh["AshDirt"].get_editor_property("material_expression_editor_y")
        for (x, y, alt, neu) in ((-2000, ya - 120, 0.6, 0.3), (-1700, ya + 120, 0.88, 0.95), (-2000, ya + 240, 0.35, 1.0)):
            k = bei(m, unreal.MaterialExpressionConstant, x, y)
            assert abs(k.get_editor_property("r") - alt) < 1e-3, (x, y, k.get_editor_property("r"))
            k.set_editor_property("r", neu)
        ok = alter_kette(m, vorh["__make"], bei(m, unreal.MaterialExpressionLinearInterpolate, -1200, ya),
                         bei(m, unreal.MaterialExpressionLinearInterpolate, -1200, yd + 220), vorh["AshAge"], "T_AshAgeSpots_Face", False, ya)
        print(TAG, "Gesicht: Alter verstärkt", ok)
    mel.recompile_material(m)
    print(TAG, "Gesicht gespeichert", eal.save_loaded_asset(m, only_if_is_dirty=False))
    for n in (1, 2, 3, 4):
        mi = unreal.load_asset(f"{MATDIR}/MI_AshFace_K{n}")
        if mi:
            mel.update_material_instance(mi); eal.save_loaded_asset(mi, only_if_is_dirty=False)
    # Körper: neue Schicht hinter Schmutz (Lagen aus Teil koerper)
    m = unreal.load_asset(KOERPER_M)
    vorh = vorhandene(m)
    if "AshAgeSpots" in vorh:
        print(TAG, "Körper: Alter schon vorhanden")
    else:
        mk = next(e for e in mel.get_material_expressions(m) if isinstance(e, unreal.MaterialExpressionMakeMaterialAttributes))
        age = expr(m, unreal.MaterialExpressionScalarParameter, -1200, -700, parameter_name="AshAge", group=GRUPPE, default_value=0.0)
        ok = alter_kette(m, mk, bei(m, unreal.MaterialExpressionLinearInterpolate, -1200, -1400),
                         bei(m, unreal.MaterialExpressionLinearInterpolate, -1200, -1180), age, "T_AshAgeSpots_Body", True, -1400)
        print(TAG, "Körper: Alter gebaut", ok)
    mel.recompile_material(m)
    print(TAG, "Körper gespeichert", eal.save_loaded_asset(m, only_if_is_dirty=False))
    for p in ("/Game/Ash/Characters/Player/Kleidung/MI_AshBody_Base", "/Game/MetaHumans/MH_Ash_M/Body/Materials/MI_Body_Baked"):
        mi = unreal.load_asset(p)
        if mi:
            mel.update_material_instance(mi); eal.save_loaded_asset(mi, only_if_is_dirty=False)
elif TEIL == "tattoo_koerper":
    # 27.10. Arm-Tätowierungen: Körper bekommt AshTattoo/AshTattooStrength/AshTattooColor hinter der Alters-Schicht (Teil alter, Lerp -550,-1400)
    m = unreal.load_asset(KOERPER_M)
    vorh = vorhandene(m)
    if "AshTattoo" in vorh:
        print(TAG, "Körper: Tattoo-Schicht schon vorhanden")
    else:
        mk = next(e for e in mel.get_material_expressions(m) if isinstance(e, unreal.MaterialExpressionMakeMaterialAttributes))
        bc = next(e for e in mel.get_material_expressions(m) if isinstance(e, unreal.MaterialExpressionLinearInterpolate)
                  and e.get_editor_property("material_expression_editor_x") == -550 and e.get_editor_property("material_expression_editor_y") == -1400)
        tex = expr(m, unreal.MaterialExpressionTextureSampleParameter2D, -550, -2000, parameter_name="AshTattoo", group=GRUPPE,
                   sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, texture=unreal.load_asset(SCHWARZ))
        st = expr(m, unreal.MaterialExpressionScalarParameter, -550, -1800, parameter_name="AshTattooStrength", group=GRUPPE, default_value=0.0)
        col = expr(m, unreal.MaterialExpressionVectorParameter, -300, -1800, parameter_name="AshTattooColor", group=GRUPPE,
                   default_value=unreal.LinearColor(0.03, 0.04, 0.08, 1.0))
        a = expr(m, unreal.MaterialExpressionMultiply, -300, -1950)
        mel.connect_material_expressions(tex, "R", a, "A"); mel.connect_material_expressions(st, "", a, "B")
        l = expr(m, unreal.MaterialExpressionLinearInterpolate, -150, -1400)
        mel.connect_material_expressions(bc, "", l, "A"); mel.connect_material_expressions(col, "", l, "B")
        mel.connect_material_expressions(a, "", l, "Alpha")
        print(TAG, "Körper: Tattoo-Schicht gebaut", mel.connect_material_expressions(l, "", mk, "BaseColor"))
    mel.recompile_material(m)
    print(TAG, "Körper gespeichert", eal.save_loaded_asset(m, only_if_is_dirty=False))
    for p in ("/Game/Ash/Characters/Player/Kleidung/MI_AshBody_Base", "/Game/MetaHumans/MH_Ash_M/Body/Materials/MI_Body_Baked"):
        mi = unreal.load_asset(p)
        if mi:
            mel.update_material_instance(mi); eal.save_loaded_asset(mi, only_if_is_dirty=False)
elif TEIL == "tattoo3":
    # 27.10. (S7even: drei Tattoos zum Mischen, jedes einzeln färbbar): Tattoo-Schichten 2 und 3 in Gesicht und Körper, je Maske, Stärke, Farbe.
    # Gesicht: direkt hinter Schicht 1 (unter Narbe/Schmutz) – Narben-Knoten hängen danach an Schicht 3. Körper: hinter Schicht 1 (Teil tattoo_koerper).
    def knoten_bei(m, cls, x, y):
        for e in mel.get_material_expressions(m):
            if isinstance(e, cls) and e.get_editor_property("material_expression_editor_x") == x \
                    and e.get_editor_property("material_expression_editor_y") == y:
                return e
        raise RuntimeError(f"{TAG}: kein {cls.__name__} bei {x},{y} in {m.get_name()}")

    def tattoo_schicht(m, src, n, x, y):
        tex = expr(m, unreal.MaterialExpressionTextureSampleParameter2D, x - 700, y, parameter_name=f"AshTattoo{n}", group=GRUPPE,
                   sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, texture=unreal.load_asset(SCHWARZ))
        st = expr(m, unreal.MaterialExpressionScalarParameter, x - 700, y + 180, parameter_name=f"AshTattooStrength{n}", group=GRUPPE, default_value=0.0)
        col = expr(m, unreal.MaterialExpressionVectorParameter, x - 450, y - 160, parameter_name=f"AshTattooColor{n}", group=GRUPPE,
                   default_value=unreal.LinearColor(0.03, 0.04, 0.08, 1.0))
        a = expr(m, unreal.MaterialExpressionMultiply, x - 450, y + 60)
        mel.connect_material_expressions(tex, "R", a, "A"); mel.connect_material_expressions(st, "", a, "B")
        l = expr(m, unreal.MaterialExpressionLinearInterpolate, x, y)
        mel.connect_material_expressions(src, "", l, "A"); mel.connect_material_expressions(col, "", l, "B")
        mel.connect_material_expressions(a, "", l, "Alpha")
        return l

    m = unreal.load_asset(f"{MATDIR}/M_AshFaceBaked")
    vorh = vorhandene(m)
    if "AshTattoo2" in vorh:
        print(TAG, "Gesicht: Tattoo 2/3 schon vorhanden")
    else:
        yt = vorh["AshTattoo"].get_editor_property("material_expression_editor_y")
        ys = vorh["AshScar"].get_editor_property("material_expression_editor_y")
        t1 = knoten_bei(m, unreal.MaterialExpressionLinearInterpolate, -1200, yt)
        narbe_mult = knoten_bei(m, unreal.MaterialExpressionMultiply, -1450, ys - 100)
        narbe_lerp = knoten_bei(m, unreal.MaterialExpressionLinearInterpolate, -1200, ys)
        t2 = tattoo_schicht(m, t1, "2", -3200, yt)
        t3 = tattoo_schicht(m, t2, "3", -3200, yt + 260)
        ok = (mel.connect_material_expressions(t3, "", narbe_mult, "A"), mel.connect_material_expressions(t3, "", narbe_lerp, "A"))
        print(TAG, "Gesicht: Tattoo 2/3 gebaut, Narbe umgehängt", ok)
    mel.recompile_material(m)
    print(TAG, "Gesicht gespeichert", eal.save_loaded_asset(m, only_if_is_dirty=False))
    for n in (1, 2, 3, 4):
        mi = unreal.load_asset(f"{MATDIR}/MI_AshFace_K{n}")
        if mi:
            mel.update_material_instance(mi); eal.save_loaded_asset(mi, only_if_is_dirty=False)
    m = unreal.load_asset(KOERPER_M)
    vorh = vorhandene(m)
    if "AshTattoo2" in vorh:
        print(TAG, "Körper: Tattoo 2/3 schon vorhanden")
    else:
        mk = next(e for e in mel.get_material_expressions(m) if isinstance(e, unreal.MaterialExpressionMakeMaterialAttributes))
        t1 = knoten_bei(m, unreal.MaterialExpressionLinearInterpolate, -150, -1400)
        t2 = tattoo_schicht(m, t1, "2", 400, -1400)
        t3 = tattoo_schicht(m, t2, "3", 950, -1400)
        print(TAG, "Körper: Tattoo 2/3 gebaut", mel.connect_material_expressions(t3, "", mk, "BaseColor"))
    mel.recompile_material(m)
    print(TAG, "Körper gespeichert", eal.save_loaded_asset(m, only_if_is_dirty=False))
    for p in ("/Game/Ash/Characters/Player/Kleidung/MI_AshBody_Base", "/Game/MetaHumans/MH_Ash_M/Body/Materials/MI_Body_Baked"):
        mi = unreal.load_asset(p)
        if mi:
            mel.update_material_instance(mi); eal.save_loaded_asset(mi, only_if_is_dirty=False)
elif TEIL == "check":
    fehler = []
    m = unreal.load_asset(f"{MATDIR}/M_AshFaceBaked")
    if m is None:
        fehler.append("M_AshFaceBaked fehlt")
    else:
        sc = [str(n) for n in mel.get_scalar_parameter_names(m)]; te = [str(n) for n in mel.get_texture_parameter_names(m)]; ve = [str(n) for n in mel.get_vector_parameter_names(m)]
        for n in ("AshFrecklesStrength", "AshTattooStrength", "AshScarStrength", "AshDirtStrength", "AshAge"):
            if n not in sc: fehler.append(f"Skalar {n} fehlt")
        for n in ("AshFreckles", "AshTattoo", "AshScar", "AshDirt"):
            if n not in te: fehler.append(f"Textur {n} fehlt")
        if "AshTattooColor" not in ve: fehler.append("Vektor AshTattooColor fehlt")
    for n in (1, 2, 3, 4):
        mi = unreal.load_asset(f"{MATDIR}/MI_AshFace_K{n}")
        if mi is None or mi.get_editor_property("parent").get_name() != "M_AshFaceBaked":
            fehler.append(f"MI_AshFace_K{n} fehlt oder falsches Elternmaterial")
    k = unreal.load_asset(KOERPER_M)
    if k is None or "AshDirt" not in [str(n) for n in mel.get_texture_parameter_names(k)]:
        fehler.append("Körper ohne AshDirt")
    # 27.10.: drei Tattoo-Schichten mit Farbe in Gesicht und Körper
    for mat in (m, k):
        if mat is None: continue
        sc = [str(n) for n in mel.get_scalar_parameter_names(mat)]; te = [str(n) for n in mel.get_texture_parameter_names(mat)]; ve = [str(n) for n in mel.get_vector_parameter_names(mat)]
        for n in ("", "2", "3"):
            if f"AshTattoo{n}" not in te or f"AshTattooStrength{n}" not in sc or f"AshTattooColor{n}" not in ve:
                fehler.append(f"{mat.get_name()}: Tattoo-Schicht {n or '1'} unvollständig")
    for n in ("T_AshMask_Black", "T_AshDirt_Face", "T_AshDirt_Body", "T_AshScar_Braue", "T_AshTattoo_Stirn"):
        if not eal.does_asset_exist(f"{MASKEN}/{n}"): fehler.append(f"Maske {n} fehlt")
    for f in fehler: print(TAG, "FEHLER", f)
    print(TAG, "PASSED" if not fehler else f"FAILED ({len(fehler)} Fehler)")
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {TEIL}")
