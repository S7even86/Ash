"""Bogen in der Hand: ein Sockel an der Hand für alle Bögen (S7even 18.10.: „einen Sockel an der Hand, nicht so viele Sockel am
Skelett“; danach: „in der Animations-Übersicht am Skelett ausrichten“).
- Hand-Sockel AshGriff_Bogen am Körper (SKM_MH_Ash_M_BodyMesh, Knochen hand_l) trägt die ganze Lage des Bogens: der Nullpunkt des
  Bogen-Modells sitzt genau im Sockel, die Bogen-BPs haben keinen Versatz mehr (AshMesh/AshBogenSK auf 0, nur der Maßstab bleibt).
  Darum zeigt „Add Preview Asset“ am Sockel im Animations-Editor genau das, was das Spiel zeigt – dort am Skelett ausrichten.
- Alle Bogen-Zeilen in DT_UsableItems hängen den Bogen an AshGriff_Bogen (vorher direkt am Knochen hand_l).
- Hartholz- (Hunter) und legendärer Bogen haben dieselbe Lage zum Nullpunkt; der Grundbogen ist im BP auf 0,8 verkleinert (Vorschau zeigt
  ihn in voller Größe). Braucht ein Bogen später einen eigenen Griff: Nullpunkt seines Modells auf den Griff legen.
Aufruf (kein Play): ue_remote.py "G:/Game/Tools/bogen_griff.py <verlegen|ruecken|liste>"
  sehne     Finger-Sockel AshSehne_R, Ruhelage SehneRuhe an den Skelett-Bögen, Zuglänge, Biege-Logik als Nachbearbeitung (--neu: Finger-Sockel neu messen, --zug=<cm>: Zuglänge eintragen)
  wechsel   Marken „Bogen_Ruecken_aus_Hand_an“ / „Bogen_Hand_aus_Ruecken_an“ in Equip_Quick/Unequip_Quick; nach dem Verschieben: Zeiten → AC_AshHolster ZiehGriff
  je_bogen  je Bogen eigener Hand-Sockel AshGrip_Bow_<Hunter|Wood|Legend> + Rücken-Sockel AshHalter_Ruecken_Bow_<…>, Tabelle + Halterung (18.10. abends)
  zugweg    Sockel StringFull je Skelett-Bogen (Zugweg je Bogen, Werte aus check_bogen.py sehne_alle): zugweg Hunter=70.9 Wood=72.9 …
  englisch  einmalig: deutsche Sockel-Namen vom 18.10. auf englisch (AshGriff_Bogen_* -> AshGrip_Bow_*, AshSehne_R -> AshString_R, SehneRuhe -> StringRest)
  ruecken   (alt) ein Rücken-Sockel AshHalter_Ruecken_Bogen für alle Bögen (Lage wie bisher), die vier Einzel-Sockel weg
  verlegen  einmalig: Versatz der Bogen-BPs in den Hand-Sockel (im Spiel unverändert), BPs auf 0, Griff-Sockel an den Modellen weg,
            Tabelle auf AshGriff_Bogen. Wiederholbar (stehen die BPs schon auf 0, passiert nichts)
  liste     Hand-Sockel und Lagen je Bogen"""
import csv
import io
import sys
import unreal

TAG = "ASH-BOGENGRIFF"
PART = next((a for a in sys.argv[1:] if not a.endswith(".py") and not a.startswith("--")), "liste")
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
MM = unreal.MathLibrary
BODY = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
HAND, KNOCHEN = "AshGrip_Bow", "hand_l"   # 18.10. abends englisch (S7even: „Sockel nur englisch“); je Bogen AshGrip_Bow_<Kürzel>
BOEGEN = ("/Game/Ash/Items/HunterBow/BP_AshHunterBow", "/Game/Ash/Items/BP_AshBow", "/Game/Ash/Items/LegendBow/BP_AshLegendBow")   # Langbogen 19.10. gelöscht
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
skm = unreal.load_asset(BODY)
EINS = unreal.Vector(1.0, 1.0, 1.0)


def teile(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o and o.get_name().replace("_GEN_VARIABLE", "") in ("AshMesh", "AshBogenSK"):
            out[o.get_name().replace("_GEN_VARIABLE", "")] = o
    return out


def rel(c):
    return unreal.Transform(c.get_editor_property("relative_location"), c.get_editor_property("relative_rotation"), c.get_editor_property("relative_scale3d"))


def setze(c, xf):
    c.set_editor_property("relative_location", xf.translation)
    c.set_editor_property("relative_rotation", xf.rotation.rotator())
    c.set_editor_property("relative_scale3d", xf.scale3d)


def gleiche_lage(a, b):
    q = abs(a.rotation.x * b.rotation.x + a.rotation.y * b.rotation.y + a.rotation.z * b.rotation.z + a.rotation.w * b.rotation.w)
    return (a.translation - b.translation).length() < 0.01 and q > 0.99999


NULL = unreal.Transform()

if PART == "verlegen":
    sock = skm.find_socket(HAND)
    if not sock:
        sock = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
        sock.set_socket_parent(skm, KNOCHEN)
        skm.add_socket(sock, False)
        skm.rename_socket(sock.get_editor_property("socket_name"), HAND)
        sock = skm.find_socket(HAND)
        sock.set_socket_local_transform(NULL)
    jetzt = sock.get_socket_local_transform()
    # gemeinsamer Versatz = der des Jagdbogens (Lang-/legendärer/Grundbogen liegen gleich, nur der Grundbogen ist kleiner)
    bps = [unreal.load_asset(p) for p in BOEGEN]
    vers = rel(teile(bps[0])["AshMesh"])
    if gleiche_lage(vers, NULL):
        print(TAG, "verlegen: Bögen stehen schon auf 0 – nichts zu tun")
    else:
        for bp in bps[1:]:
            if not gleiche_lage(rel(teile(bp)["AshMesh"]), vers):
                raise RuntimeError(f"{TAG}: {bp.get_name()} liegt anders als der Jagdbogen – gemeinsamer Hand-Sockel passt nicht")
        # Sockel übernimmt den Versatz (Maßstab bleibt im BP): Bogen-Lage im Knochen = Versatz, danach heutiger Sockel
        neu_sock = MM.compose_transforms(unreal.Transform(vers.translation, vers.rotation.rotator(), EINS), jetzt)
        sock.set_socket_local_transform(neu_sock)
        skm.modify()
        print(TAG, "Hand-Sockel", HAND, "-> Lage", [round(v, 2) for v in (neu_sock.translation.x, neu_sock.translation.y, neu_sock.translation.z)],
              eal.save_loaded_asset(skm, only_if_is_dirty=False))
        for bp in bps:
            t = teile(bp)
            m, sk = t["AshMesh"], t.get("AshBogenSK")
            alt = rel(m)
            neu = unreal.Transform(unreal.Vector(0.0, 0.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), alt.scale3d)
            if sk:
                setze(sk, MM.compose_transforms(MM.compose_transforms(rel(sk), MM.invert_transform(alt)), neu))
            setze(m, neu)
            sm = m.get_editor_property("static_mesh")
            g = sm.find_socket("Griff")
            if g:
                sm.remove_socket(g)
                sm.modify()
                eal.save_loaded_asset(sm, only_if_is_dirty=False)
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
            bp.modify()
            print(TAG, bp.get_name(), "Versatz -> 0 (Maßstab", round(alt.scale3d.x, 2), ")", "Griff-Sockel entfernt" if g else "", eal.save_loaded_asset(bp, only_if_is_dirty=False))
    # Tabelle: Bogen-Zeilen an den Hand-Sockel (ESRPG-Zeile Weapon_Bow mit – die Ash-Zeilen sind Kopien davon, apply_meshes)
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems")
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    sp = rows[0].index("SocketName")
    um = [r[0] for r in rows[1:] if "bow" in r[1].lower() and "crossbow" not in r[1].lower() and r[sp] == KNOCHEN]
    for r in rows[1:]:
        if r[0] in um:
            r[sp] = HAND
    if um:
        out = io.StringIO()
        csv.writer(out, lineterminator="\n").writerows(rows)
        unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
        eal.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "Tabelle: auf", HAND, "umgestellt", um)

# Rücken: ein Sockel AshHalter_Ruecken_Bogen für alle Bögen statt AshHalter_Ruecken_<Bogen> (S7even 18.10.). Die Halterung sucht
# AshHalter_Ruecken_ + LageName -> die vier Bogen-Modelle heißen dort „Bogen“; der Maßstab (Grundbogen 0,8) kommt aus LageXF
# (add_holster.mjs TeilZeigen), nicht mehr aus dem Sockel
RUECKEN, RUECKEN_ALT = "AshHalter_Ruecken_Bogen", ("HunterBow", "Bow", "LegendBow")
if PART == "ruecken":
    hb = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshHolster")
    hcdo = unreal.get_default_object(hb.generated_class())
    lm, ln, lx = list(hcdo.get_editor_property("LageMesh")), list(hcdo.get_editor_property("LageName")), list(hcdo.get_editor_property("LageXF"))
    if not skm.find_socket(RUECKEN):
        vorlage = next(skm.find_socket(f"AshHalter_Ruecken_{n}") for n in RUECKEN_ALT if skm.find_socket(f"AshHalter_Ruecken_{n}"))
        xf = vorlage.get_socket_local_transform()
        s = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
        s.set_socket_parent(skm, str(vorlage.get_editor_property("bone_name")))
        skm.add_socket(s, False)
        skm.rename_socket(s.get_editor_property("socket_name"), RUECKEN)
        skm.find_socket(RUECKEN).set_socket_local_transform(unreal.Transform(xf.translation, xf.rotation.rotator(), EINS))
    neu = skm.find_socket(RUECKEN).get_socket_local_transform()
    vergleich = []
    for p in BOEGEN:
        sm = teile(unreal.load_asset(p))["AshMesh"].get_editor_property("static_mesh")
        i = lm.index(sm)
        alt = skm.find_socket(f"AshHalter_Ruecken_{ln[i]}")
        if alt and ln[i] != "Bogen":
            # Lage am Rücken vorher (eigener Sockel, Maßstab im Sockel) und nachher (gemeinsamer Sockel, Maßstab aus LageXF)
            a = alt.get_socket_local_transform()
            b = MM.compose_transforms(unreal.Transform(unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), lx[i].scale3d), neu)
            vergleich.append((sm.get_name(), round((a.translation - b.translation).length(), 4), round(abs(a.scale3d.x - b.scale3d.x), 4)))
        ln[i] = "Bogen"
    hcdo.set_editor_property("LageName", ln)
    weg = []
    for n in RUECKEN_ALT:
        if skm.find_socket(f"AshHalter_Ruecken_{n}"):
            skm.remove_socket(f"AshHalter_Ruecken_{n}")
            weg.append(f"AshHalter_Ruecken_{n}")
    skm.modify()
    unreal.BlueprintEditorLibrary.compile_blueprint(hb)
    hb.modify()
    print(TAG, "ruecken: Sockel", RUECKEN, "| Vergleich (Modell, Lage-Abweichung cm, Maßstab-Abweichung)", vergleich, "| entfernt", weg,
          eal.save_loaded_asset(skm, only_if_is_dirty=False), eal.save_loaded_asset(hb, only_if_is_dirty=False))

# Je Bogen ein eigener Hand- und Rücken-Sockel (S7even 18.10. abends: „wenn ich alle nacheinander anpasse, passt der vorherige nicht mehr so,
# wie ich ihn gesetzt habe“) – ersetzt die gemeinsamen Sockel AshGriff_Bogen / AshHalter_Ruecken_Bogen. Jeder Bogen lässt sich im Animations-
# Editor unabhängig einstellen (Vorschau = Spiel). Der Finger-Sockel AshSehne_R bleibt einer für alle (die Finger greifen jede Sehne gleich).
# Kürzel: (Klasse in DT_UsableItems, Rücken-Modell in AC_AshHolster LageMesh)
JE_BOGEN = {"Hunter": ("BP_AshHunterBow", "SM_AshHunterBow"),   # Langbogen 19.10. abends gelöscht (S7even: Leiter Wood 0 / Hunter 1 / Legend 3)
            "Legend": ("BP_AshLegendBow", "SM_AshLegendBow"), "Wood": ("BP_AshBow.", "SM_xiwkeab_tier_1")}
# Startlagen 18.10.: Jagd-, Grund- und legendärer Bogen = Stand Commit 90a4d2ad1 (A1/A2 „passt“), Langbogen = Lage, die S7even am gemeinsamen
# Sockel mit dem Langbogen eingestellt hat (beim Umbau noch im Speicher); Finger-Sockel zurück auf den Stand, mit dem A1 passte
GRIFF_JAGD = unreal.Transform(unreal.Vector(1.18, -9.47, -0.99), unreal.Rotator(pitch=63.704692, yaw=138.550413, roll=-174.938299), EINS)
SEHNE_JAGD = unreal.Vector(-8.77, 3.54, 0.15)
if PART == "je_bogen":
    def sockel(name, knochen, xf):
        so = skm.find_socket(name)
        if not so:
            so = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
            so.set_socket_parent(skm, knochen)
            skm.add_socket(so, False)
            skm.rename_socket(so.get_editor_property("socket_name"), name)
            so = skm.find_socket(name)
        so.set_socket_local_transform(unreal.Transform(xf.translation, xf.rotation.rotator(), EINS))
    alt_hand, alt_ruecken = skm.find_socket(HAND), skm.find_socket("AshHalter_Ruecken_Bogen")
    if alt_hand and alt_ruecken:
        lang = alt_hand.get_socket_local_transform()
        ruecken = alt_ruecken.get_socket_local_transform()
        r_knochen = str(alt_ruecken.get_editor_property("bone_name"))
        for k in JE_BOGEN:
            sockel(f"{HAND}_{k}", KNOCHEN, lang if k == "Long" else GRIFF_JAGD)
            sockel(f"AshHalter_Ruecken_Bow_{k}", r_knochen, ruecken)
        sehne_vorher = skm.find_socket("AshString_R").get_socket_local_transform().translation
        skm.find_socket("AshString_R").set_socket_local_transform(unreal.Transform(SEHNE_JAGD, unreal.Rotator(0.0, 0.0, 0.0), EINS))
        skm.remove_socket(HAND)
        skm.remove_socket("AshHalter_Ruecken_Bogen")
        skm.modify()
        print(TAG, "je_bogen: Sockel angelegt, Langbogen", [round(v, 2) for v in (lang.translation.x, lang.translation.y, lang.translation.z)],
              "| AshSehne_R zurück von", [round(v, 2) for v in (sehne_vorher.x, sehne_vorher.y, sehne_vorher.z)], eal.save_loaded_asset(skm, only_if_is_dirty=False))
    # Tabelle: jede Bogen-Zeile an den Sockel ihres Bogens (ESRPG-Zeile Weapon_Bow wie der Grundbogen)
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems")
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    sp = rows[0].index("SocketName")
    um = []
    for r in rows[1:]:
        if r[sp] == HAND or r[sp].startswith(HAND + "_"):
            k = next((k for k, (kl, _) in JE_BOGEN.items() if kl in r[1]), "Wood")
            if r[sp] != f"{HAND}_{k}":
                r[sp] = f"{HAND}_{k}"
                um.append((r[0], k))
    if um:
        out = io.StringIO()
        csv.writer(out, lineterminator="\n").writerows(rows)
        unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
        eal.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "je_bogen: Tabelle", um)
    # Rücken: Halterung sucht AshHalter_Ruecken_ + LageName
    hb = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshHolster")
    hcdo = unreal.get_default_object(hb.generated_class())
    lm, ln = list(hcdo.get_editor_property("LageMesh")), list(hcdo.get_editor_property("LageName"))
    for k, (_, sm_name) in JE_BOGEN.items():
        i = next(i for i, m in enumerate(lm) if m and m.get_name() == sm_name)
        ln[i] = f"Bow_{k}"
    hcdo.set_editor_property("LageName", ln)
    hb.modify()
    print(TAG, "je_bogen: Halterung", [(m.get_name(), str(n)) for m, n in zip(lm, ln) if str(n).startswith("Bow")], eal.save_loaded_asset(hb, only_if_is_dirty=False))

# Englische Namen (S7even 18.10. abends: „außerdem hast du die Sockel wieder deutsch benannt. ich sagte dir Sockel nur englisch“) – einmalig
# umbenennen: Körper, Skelett-Bögen, DT_UsableItems, AC_AshHolster LageName. Die Halterung legt den Präfix AshHalter_Ruecken_ fest.
UMBENENNEN = {"AshGriff_Bogen_Jagd": "AshGrip_Bow_Hunter", "AshGriff_Bogen_Holz": "AshGrip_Bow_Wood",               "AshGriff_Bogen_Legende": "AshGrip_Bow_Legend", "AshHalter_Ruecken_Bogen_Jagd": "AshHalter_Ruecken_Bow_Hunter",
              "AshHalter_Ruecken_Bogen_Holz": "AshHalter_Ruecken_Bow_Wood",
              "AshHalter_Ruecken_Bogen_Legende": "AshHalter_Ruecken_Bow_Legend", "AshSehne_R": "AshString_R"}
if PART == "englisch":
    um = [(a, n) for a, n in UMBENENNEN.items() if skm.find_socket(a) and not skm.find_socket(n)]
    for a, n in um:
        skm.rename_socket(a, n)
    skm.modify()
    print(TAG, "englisch: Körper", um, eal.save_loaded_asset(skm, only_if_is_dirty=False))
    for pfad in ("/Game/Ash/Items/HunterBow/SK_AshBow_Hunter", "/Game/Ash/Items/SK_AshBow_Wood", "/Game/Ash/Items/LegendBow/SK_AshBow_Legend"):
        b = unreal.load_asset(pfad)
        if b.find_socket("SehneRuhe") and not b.find_socket("StringRest"):
            b.rename_socket("SehneRuhe", "StringRest")
            b.modify()
            print(TAG, "englisch:", b.get_name(), "SehneRuhe -> StringRest", eal.save_loaded_asset(b, only_if_is_dirty=False))
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems")
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    sp = rows[0].index("SocketName")
    n_dt = 0
    for r in rows[1:]:
        if r[sp] in UMBENENNEN:
            r[sp] = UMBENENNEN[r[sp]]
            n_dt += 1
    if n_dt:
        out = io.StringIO()
        csv.writer(out, lineterminator="\n").writerows(rows)
        unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
        eal.save_loaded_asset(dt, only_if_is_dirty=False)
    hb = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshHolster")
    hcdo = unreal.get_default_object(hb.generated_class())
    lage ={"Bogen_Jagd": "Bow_Hunter", "Bogen_Holz": "Bow_Wood", "Bogen_Legende": "Bow_Legend"}
    ln = [lage.get(str(n), str(n)) for n in hcdo.get_editor_property("LageName")]
    hcdo.set_editor_property("LageName", ln)
    hb.modify()
    print(TAG, "englisch: Tabelle", n_dt, "Zeilen, Halterung", [n for n in ln if n.startswith("Bow")], eal.save_loaded_asset(hb, only_if_is_dirty=False))

# Sehne an der rechten Hand (S7even 18.10.: „wie sich die Sehne spannt, auch in der Animations-Übersicht; rechte Hand an die Sehne“):
# - Sockel AshSehne_R an hand_r = wo die Finger die Sehne halten (Start: Mitte Zeige-/Mittelfinger in der vollen Spannhaltung)
# - Sockel SehneRuhe an jedem Skelett-Bogen (Knochen griff) = Ruhelage der Sehne (wandert nicht mit der Sehne)
# - ABP_AshBogenBiegen: Sehne folgt AshSehne_R, Biegung = Zugweg / ZugLaenge (hier aus der vollen Spannhaltung gemessen); als
#   Nachbearbeitung an den Skelett-Bögen, damit sie auch in der Animations-Vorschau läuft (Bogen per „Add Preview Asset“ am Sockel)
SEHNE, SEHNE_RUHE = "AshString_R", "StringRest"   # 18.10. abends englisch (vorher AshSehne_R / SehneRuhe)
SK_BOEGEN = ("/Game/Ash/Items/HunterBow/SK_AshBow_Hunter", "/Game/Ash/Items/SK_AshBow_Wood", "/Game/Ash/Items/LegendBow/SK_AshBow_Legend")
SPANN_ANIM, SPANN_VOLL = "/Game/Ash/Characters/Animations/Bewegung/MH/Archer/A_Ash_BowMove_IP_Aim_Pull", 1.45
BIEGEN = "/Game/Ash/Items/ABP_AshBogenBiegen"
if PART == "sehne":
    AL = unreal.AnimationLibrary
    seq = unreal.load_asset(SPANN_ANIM)

    def cs(bone, t):
        xf = unreal.Transform()
        for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
            xf = MM.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
        return xf
    hand_r = cs("hand_r", SPANN_VOLL)
    # 1) Finger-Sockel an der rechten Hand
    if not skm.find_socket(SEHNE) or "--neu" in sys.argv:
        finger = (cs("index_02_r", SPANN_VOLL).translation + cs("middle_02_r", SPANN_VOLL).translation) * 0.5
        lokal = MM.inverse_transform_location(hand_r, finger)
        sk_s = skm.find_socket(SEHNE)
        if not sk_s:
            sk_s = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
            sk_s.set_socket_parent(skm, "hand_r")
            skm.add_socket(sk_s, False)
            skm.rename_socket(sk_s.get_editor_property("socket_name"), SEHNE)
            sk_s = skm.find_socket(SEHNE)
        sk_s.set_socket_local_transform(unreal.Transform(lokal, unreal.Rotator(0.0, 0.0, 0.0), EINS))
        skm.modify()
        print(TAG, "sehne: Sockel", SEHNE, "an hand_r", [round(v, 2) for v in (lokal.x, lokal.y, lokal.z)], eal.save_loaded_asset(skm, only_if_is_dirty=False))
    # 2) Ruhelage der Sehne an jedem Skelett-Bogen
    mod = unreal.SkeletonModifier()
    for pfad in SK_BOEGEN:
        b = unreal.load_asset(pfad)
        mod.set_skeletal_mesh(b)
        g, r = mod.get_bone_transform("griff", True), mod.get_bone_transform("sehne", True)
        lokal = MM.inverse_transform_location(g, r.translation)
        so = b.find_socket(SEHNE_RUHE)
        if not so:
            so = unreal.new_object(unreal.SkeletalMeshSocket, outer=b)
            so.set_socket_parent(b, "griff")
            b.add_socket(so, False)
            b.rename_socket(so.get_editor_property("socket_name"), SEHNE_RUHE)
            so = b.find_socket(SEHNE_RUHE)
        so.set_socket_local_transform(unreal.Transform(lokal, unreal.Rotator(0.0, 0.0, 0.0), EINS))
        # 3) Biege-Logik als Nachbearbeitung (Vorschau ohne Spieler)
        b.set_editor_property("post_process_anim_blueprint", unreal.load_asset(BIEGEN).generated_class())
        b.modify()
        print(TAG, "sehne:", b.get_name(), "Ruhe", [round(v, 2) for v in (lokal.x, lokal.y, lokal.z)], "Nachbearbeitung ABP_AshBogenBiegen", eal.save_loaded_asset(b, only_if_is_dirty=False))
    # 4) Zuglänge (cm, Finger–Ruhelage der Sehne bei voller Spannung): live gemessen von check_bogen.py sehne_vorschau, hier nur eintragen
    #    (--zug=57.6). Die Offline-Rechnung aus den Animations-Spuren lag 20 cm daneben (ohne Retarget-Proportionen des Körpers, 18.10.)
    zug = next((float(a.split("=")[1]) for a in sys.argv if a.startswith("--zug=")), None)
    abp = unreal.load_asset(BIEGEN)
    cdo = unreal.get_default_object(abp.generated_class())
    if zug:
        cdo.set_editor_property("ZugLaenge", round(zug, 1))
        abp.modify()
        print(TAG, "sehne: Zuglänge", round(zug, 1), "cm", eal.save_loaded_asset(abp, only_if_is_dirty=False))
    else:
        print(TAG, "sehne: Zuglänge bleibt", cdo.get_editor_property("ZugLaenge"), "cm (messen: check_bogen.py sehne_vorschau, eintragen: --zug=)")

# Wechsel-Moment beim Ziehen/Wegstecken (S7even 18.10.: „bei der Equip- und Unequip-Anim das mit sichtbar und ausgeblendet vorsehen“):
# eine Marke je Animation auf eigener Spur (der Spur-Name sagt, was passiert), im Animations-Editor sichtbar und verschiebbar.
# Erster Lauf: Marken an den heutigen Griff-Moment (AC_AshHolster → ZiehGriff, Plätze 8–11). Danach: Marken-Zeiten → ZiehGriff.
WECHSEL = (("/Game/Ash/Characters/Animations/Bewegung/MH/Archer/A_Ash_BowMove_IP_Equip_Quick", "Bogen_Ruecken_aus_Hand_an", (8, 10)),
           ("/Game/Ash/Characters/Animations/Bewegung/MH/Archer/A_Ash_BowMove_IP_Unequip_Quick", "Bogen_Hand_aus_Ruecken_an", (9, 11)))
if PART == "wechsel":
    AL = unreal.AnimationLibrary
    hbp = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshHolster")
    cdo = unreal.get_default_object(hbp.generated_class())
    griff = list(cdo.get_editor_property("ZiehGriff"))
    for pfad, spur, plaetze in WECHSEL:
        seq = unreal.load_asset(pfad)
        if spur not in [str(t) for t in AL.get_animation_notify_track_names(seq)]:
            AL.add_animation_notify_track(seq, spur)
            AL.add_animation_notify_event(seq, spur, griff[plaetze[0]], unreal.AnimNotify_PlayParticleEffect)   # ohne Effekt, nur Marke
            print(TAG, "wechsel: Marke", spur, round(griff[plaetze[0]], 3), "s gesetzt", eal.save_loaded_asset(seq, only_if_is_dirty=False))
        else:
            t = AL.get_anim_notify_event_trigger_time(AL.get_animation_notify_events_for_track(seq, spur)[0])
            for i in plaetze:
                griff[i] = t
            print(TAG, "wechsel:", spur, "Marke bei", round(t, 3), "s")
    cdo.set_editor_property("ZiehGriff", griff)
    hbp.modify()
    print(TAG, "wechsel: ZiehGriff 8–11", [round(griff[i], 3) for i in range(8, 12)], eal.save_loaded_asset(hbp, only_if_is_dirty=False))

# Zugweg je Bogen (S7even 18.10. abends: „gib jedem Bogen seinen eigenen Zugweg“): Sockel StringFull am Skelett-Bogen = Lage der Sehne bei
# voller Spannung, auf der Zuglinie (Griff -> StringRest) um den gemessenen Zugweg hinter StringRest. ABP_AshBogenBiegen liest den Abstand
# StringRest -> StringFull. Zugwege live messen: check_bogen.py sehne_alle (volle Spannhaltung, Maßstab 1 wie im Animationsfenster).
# Aufruf: bogen_griff.py zugweg Hunter=70.9 Wood=72.9 Legend=73.3
SK_KURZ = {"Hunter": "/Game/Ash/Items/HunterBow/SK_AshBow_Hunter", "Wood": "/Game/Ash/Items/SK_AshBow_Wood",
           "Legend": "/Game/Ash/Items/LegendBow/SK_AshBow_Legend"}
if PART == "zugweg":
    werte = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[1:] if "=" in a and a.split("=")[0] in SK_KURZ}
    mod = unreal.SkeletonModifier()
    for k, cm in werte.items():
        b = unreal.load_asset(SK_KURZ[k])
        mod.set_skeletal_mesh(b)
        g, r = mod.get_bone_transform("griff", True), mod.get_bone_transform("sehne", True).translation
        voll = r + r.normal() * cm   # Bogen-Nullpunkt = Griffpunkt (Sockel-Ursprung), Zuglinie durch die Ruhelage der Sehne
        lokal = MM.inverse_transform_location(g, voll)
        so = b.find_socket("StringFull")
        if not so:
            so = unreal.new_object(unreal.SkeletalMeshSocket, outer=b)
            so.set_socket_parent(b, "griff")
            b.add_socket(so, False)
            b.rename_socket(so.get_editor_property("socket_name"), "StringFull")
            so = b.find_socket("StringFull")
        so.set_socket_local_transform(unreal.Transform(lokal, unreal.Rotator(0.0, 0.0, 0.0), EINS))
        b.modify()
        print(TAG, "zugweg:", b.get_name(), cm, "cm", eal.save_loaded_asset(b, only_if_is_dirty=False))

if PART == "liste":
    h = skm.find_socket(HAND)
    print(TAG, "Hand-Sockel", HAND, h.get_socket_local_transform() if h else "FEHLT")
    for p in BOEGEN:
        bp = unreal.load_asset(p)
        m = teile(bp)["AshMesh"]
        print(TAG, bp.get_name(), "Modell", m.get_editor_property("static_mesh").get_name(), "AshMesh", rel(m))


# S7even 19.10. abends (Bild beim Zielen): „Finger nicht an der Sehne und am Pfeilende“ – AshString_R lag fest an hand_r (Archer-Haltung
# 18.10.), in der Essential-Haltung 11,5 cm von den Fingergelenken weg (check_bogen.py finger_mass). Jetzt am Mittelfinger-Knochen
# middle_02_r, Versatz = Mitte zwischen index_02_r und middle_02_r (gemessen im Spiel) – folgt der Fingerkrümmung in jeder Haltung.
# Danach: check_bogen.py zuglinie_essential (Griff-Sockel auf die neue Zuglinie), speichern_koerper, sehne_essential -> zugweg.
if PART == "finger":
    b = unreal.load_asset(BODY)
    so = b.find_socket("AshString_R")
    so.set_socket_parent(b, "middle_02_r")
    so.set_socket_local_transform(unreal.Transform(unreal.Vector(0.2, 0.3, 1.2), unreal.Rotator(0.0, 0.0, 0.0), EINS))
    b.modify()
    print(TAG, "finger: AshString_R an middle_02_r (0.2, 0.3, 1.2)", eal.save_loaded_asset(b, only_if_is_dirty=False))


# S7even 19.10. abends (Bild): „die Spitze soll immer über die Hand bzw. den Finger gehen“ – Auflage-Sockel AshArrowRest_L am Zeigefinger der
# Bogenhand (index_01_l): Pfeilachse läuft von AshString_R durch diesen Punkt (bewegung_abp.mjs AshBogenPfeil). Startlage = Mitte der
# Zeigefinger-Gelenke index_01/02 + 2 cm längs der Bogen-Hochachse (check_bogen.py rest_mass). Danach im Körper-Modell von Hand verschiebbar.
if PART == "auflage":
    b = unreal.load_asset(BODY)
    so = b.find_socket("AshArrowRest_L")
    if not so:
        so = unreal.new_object(unreal.SkeletalMeshSocket, outer=b)
        so.set_socket_parent(b, "index_01_l")
        b.add_socket(so, False)
        b.rename_socket(so.get_editor_property("socket_name"), "AshArrowRest_L")
        so = b.find_socket("AshArrowRest_L")
    if "--neu" in sys.argv or not any(a.startswith("--behalten") for a in sys.argv):
        # Seitlicher Abstand zum Holz kommt je Bogen aus AC_AshBogen.PfeilSeite (ash_boegen.csv, nach rechts) – der Sockel bleibt mittig
        so.set_socket_local_transform(unreal.Transform(unreal.Vector(2.25, -0.17, -1.99), unreal.Rotator(0.0, 0.0, 0.0), EINS))
    b.modify()
    print(TAG, "auflage: AshArrowRest_L an index_01_l", so.get_socket_local_transform().translation, eal.save_loaded_asset(b, only_if_is_dirty=False))


if PART == "speichern_koerper":
    # nach check_bogen.py zuglinie_* (Sockel im Spiel gedreht): Körper-Modell speichern
    b = unreal.load_asset(BODY)
    b.modify()
    print(TAG, "speichern_koerper:", eal.save_loaded_asset(b, only_if_is_dirty=False),
          {k: [round(v, 1) for v in (lambda r: (r.roll, r.pitch, r.yaw))(b.find_socket(f"AshGrip_Bow_{k}").get_socket_local_transform().rotation.rotator())] for k in ("Hunter", "Wood", "Legend")})


# 20.10. spät (S7even, Ich-Sicht gespannt: „die Bögen sitzen nicht richtig in der linken Hand“): Griff-Sockel im eigenen Sockel-Raum verschieben, Drehung bleibt.
# Werte aus check_bogen.py faust_mass (Faustmitte gegen Bogenachse). Aufruf: bogen_griff.py faust Hunter=0,0.6,1.4 Wood=0,1.7,5.3
if PART == "faust":
    werte = {a.split("=")[0]: [float(v) for v in a.split("=")[1].split(",")] for a in sys.argv[1:] if "=" in a and a.split("=")[0] in ("Hunter", "Wood", "Legend")}
    for k, v in werte.items():
        so = skm.find_socket(f"AshGrip_Bow_{k}")
        xf = so.get_socket_local_transform()
        d = xf.rotation.rotate_vector(unreal.Vector(*v))
        so.set_socket_local_transform(unreal.Transform(xf.translation + d, xf.rotation.rotator(), EINS))
        print(TAG, "faust:", k, "um", v, "(Sockelraum) =", [round(x, 2) for x in (d.x, d.y, d.z)], "(Knochenraum) verschoben")
    skm.modify()
    print(TAG, "faust gespeichert", eal.save_loaded_asset(skm, only_if_is_dirty=False))

# 01.11.: Banditen (ESRPG-Figur Jess) halten den Bogen über dieselbe Zeile: ohne Sockel AshGrip_Bow_Wood am Jess-Hauptmodell hing er an den
# Füßen, der Pfeil startete im Boden. Lage wie am Spieler-Körper; Knochen hand_l wie vor dem Griff-Umbau vom 18.10.
if PART == "bandit":
    jess = unreal.load_asset("/Game/EasySurvivalRPG/Characters/Jess/Meshes/SK_Jess_Accessory_001")
    if not jess.find_socket("AshGrip_Bow_Wood"):
        lage = skm.find_socket("AshGrip_Bow_Wood").get_socket_local_transform()
        so = unreal.new_object(unreal.SkeletalMeshSocket, outer=jess)
        so.set_socket_parent(jess, KNOCHEN)
        jess.add_socket(so, False)
        jess.rename_socket(so.get_editor_property("socket_name"), "AshGrip_Bow_Wood")
        jess.find_socket("AshGrip_Bow_Wood").set_socket_local_transform(unreal.Transform(lage.translation, lage.rotation.rotator(), EINS))
        jess.modify()
        print(TAG, "bandit: Sockel am Jess-Modell", eal.save_loaded_asset(jess, only_if_is_dirty=False))
    s = jess.find_socket("AshGrip_Bow_Wood")
    print(TAG, "bandit: AshGrip_Bow_Wood", s.get_outer().get_name(), s.get_editor_property("bone_name"), s.get_socket_local_transform())
