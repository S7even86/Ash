"""Bogen in der Hand: ein Sockel an der Hand für alle Bögen (S7even 18.10.: „einen Sockel an der Hand, nicht so viele Sockel am
Skelett“; danach: „in der Animations-Übersicht am Skelett ausrichten“).
- Hand-Sockel AshGriff_Bogen am Körper (SKM_MH_Ash_M_BodyMesh, Knochen hand_l) trägt die ganze Lage des Bogens: der Nullpunkt des
  Bogen-Modells sitzt genau im Sockel, die Bogen-BPs haben keinen Versatz mehr (AshMesh/AshBogenSK auf 0, nur der Maßstab bleibt).
  Darum zeigt „Add Preview Asset“ am Sockel im Animations-Editor genau das, was das Spiel zeigt – dort am Skelett ausrichten.
- Alle Bogen-Zeilen in DT_UsableItems hängen den Bogen an AshGriff_Bogen (vorher direkt am Knochen hand_l).
- Jagd-, Lang- und legendärer Bogen haben dieselbe Lage zum Nullpunkt; der Grundbogen ist im BP auf 0,8 verkleinert (Vorschau zeigt
  ihn in voller Größe). Braucht ein Bogen später einen eigenen Griff: Nullpunkt seines Modells auf den Griff legen.
Aufruf (kein Play): ue_remote.py "G:/Game/Tools/bogen_griff.py <verlegen|ruecken|liste>"
  ruecken   ein Rücken-Sockel AshHalter_Ruecken_Bogen für alle Bögen (Lage wie bisher), die vier Einzel-Sockel weg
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
HAND, KNOCHEN = "AshGriff_Bogen", "hand_l"
BOEGEN = ("/Game/Ash/Items/HunterBow/BP_AshHunterBow", "/Game/Ash/Items/BP_AshBow", "/Game/Ash/Items/Longbow/BP_AshLongbow",
          "/Game/Ash/Items/LegendBow/BP_AshLegendBow")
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
RUECKEN, RUECKEN_ALT = "AshHalter_Ruecken_Bogen", ("HunterBow", "Bow", "Longbow", "LegendBow")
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

if PART == "liste":
    h = skm.find_socket(HAND)
    print(TAG, "Hand-Sockel", HAND, h.get_socket_local_transform() if h else "FEHLT")
    for p in BOEGEN:
        bp = unreal.load_asset(p)
        m = teile(bp)["AshMesh"]
        print(TAG, bp.get_name(), "Modell", m.get_editor_property("static_mesh").get_name(), "AshMesh", rel(m))
