"""Schwert in der Hand (Plan docs/superpowers/plans/2026-10-21-schwert.md, Aufgabe 3; Muster Tools/bogen_griff.py):
je Schwert ein eigener Hand-Sockel AshGrip_Sword_<Wood|Iron|Steel|Legend> am Körper (SKM_MH_Ash_M_BodyMesh, Knochen des heutigen
Schwert-Sockels). Der Sockel trägt die ganze Lage, das Bauteil AshMesh der Schwert-BPs steht auf 0 (nur der Maßstab bleibt) – dann
zeigt „Add Preview Asset“ am Sockel genau das Spiel. S7even richtet die Sockel nach den Animationen aus (Skill Schritt 11a).
Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/schwert_griff.py <Teil>"
  liste    heutiger Sockel der Schwert-Zeilen, Lage von AshMesh je BP, Parierstange je Modell
  anlegen  Sockel anlegen (Startlage = heutige Lage des Eisen-Schwerts; Holz/Stahl um die Parierstange verschoben), AshMesh auf 0,
           Schwert-Zeilen in DT_UsableItems an ihren Sockel (wiederholbar: vorhandene Sockel bleiben, wie S7even sie eingestellt hat)"""
import csv
import io
import sys
import unreal

TAG = "ASH-SCHWERTGRIFF"
PART = next((a for a in sys.argv[1:] if not a.endswith(".py") and not a.startswith("--")), "liste")
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
MM = unreal.MathLibrary
BODY = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
DT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems"
# Kürzel: (BP, Zeilen-Anfang in DT_UsableItems) – die Eisen-Zeile hat Güten, Holz/Stahl noch nicht (Aufgabe 5)
SCHWERTER = {"Iron": ("/Game/Ash/Items/Sword/BP_AshSword", "Ash_U_Weapon_Sword"),
             "Wood": ("/Game/Ash/Items/WoodSword/BP_AshWoodSword", "Ash_U_Weapon_Sword_Wood"),
             "Steel": ("/Game/Ash/Items/SteelSword/BP_AshSteelSword", "Ash_U_Weapon_Sword_Steel"),
             "Legend": ("/Game/Ash/Items/LegendSword/BP_AshLegendSword", "Ash_U_Weapon_Sword_Legend")}
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
skm = unreal.load_asset(BODY)
EINS = unreal.Vector(1.0, 1.0, 1.0)


def ash_mesh(bp):
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o and o.get_name().replace("_GEN_VARIABLE", "") == "AshMesh":
            return o
    raise RuntimeError(f"{TAG}: {bp.get_name()} ohne AshMesh")


def rel(c):
    return unreal.Transform(c.get_editor_property("relative_location"), c.get_editor_property("relative_rotation"), c.get_editor_property("relative_scale3d"))


def parierstange(sm):
    # Z der breitesten Stelle quer zur Klinge (Modelle stehen längs Z), aus den Kollisions-freien Rohdaten des LOD 0
    md = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, unreal.DynamicMesh(), unreal.GeometryScriptCopyMeshFromAssetOptions(),
                                                                      unreal.GeometryScriptMeshReadLOD())[0]
    MQ = unreal.GeometryScript_MeshQueries
    pts = [p for p, ok in (MQ.get_vertex_position(md, i) for i in range(MQ.get_vertex_count(md))) if ok]
    zs = [p.z for p in pts]
    lo, hi = min(zs), max(zs)
    n = 80
    breite = [0.0] * n
    for p in pts:
        i = min(n - 1, int((p.z - lo) / (hi - lo) * n))
        breite[i] = max(breite[i], abs(p.x))
    i = max(range(n), key=lambda k: breite[k])
    return lo + (i + 0.5) * (hi - lo) / n, lo, hi


def zeilen():
    dt = unreal.load_asset(DT)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    return dt, rows, rows[0].index("SocketName")


def kuerzel(row):
    for k in ("Wood", "Steel", "Legend"):
        if row.startswith(SCHWERTER[k][1]):
            return k
    return "Iron" if row.startswith(SCHWERTER["Iron"][1]) else None


dt, rows, sp = zeilen()
alt_sockel = next(r[sp] for r in rows[1:] if r[0] == SCHWERTER["Iron"][1])

if PART == "liste":
    for r in rows[1:]:
        if kuerzel(r[0]):
            print(TAG, "Zeile", r[0], "Sockel", r[sp])
    so = skm.find_socket(alt_sockel)
    print(TAG, "heutiger Sockel", alt_sockel, "Knochen", so.get_editor_property("bone_name") if so else "(nicht am Körper)",
          so.get_socket_local_transform() if so else "")
    for k, (bp, _) in SCHWERTER.items():
        m = ash_mesh(unreal.load_asset(bp))
        sm = m.get_editor_property("static_mesh")
        g, lo, hi = parierstange(sm)
        print(TAG, k, "AshMesh", rel(m), "| Modell", sm.get_name(), f"Z {lo:.1f}..{hi:.1f}, Parierstange {g:.1f}")
    for k in SCHWERTER:
        print(TAG, f"AshGrip_Sword_{k}", "vorhanden" if skm.find_socket(f"AshGrip_Sword_{k}") else "fehlt")

if PART == "anlegen":
    alt = skm.find_socket(alt_sockel)
    if not alt:
        raise RuntimeError(f"{TAG}: heutiger Schwert-Sockel {alt_sockel} nicht am Körper")
    knochen = str(alt.get_editor_property("bone_name"))
    sock_alt = alt.get_socket_local_transform()
    iron = ash_mesh(unreal.load_asset(SCHWERTER["Iron"][0]))
    iron_xf = rel(iron)
    g_iron = parierstange(iron.get_editor_property("static_mesh"))[0] * iron_xf.scale3d.z
    out = []
    for k, (bp_pfad, _) in SCHWERTER.items():
        bp = unreal.load_asset(bp_pfad)
        m = ash_mesh(bp)
        xf = rel(m)
        s = xf.scale3d
        name = f"AshGrip_Sword_{k}"
        if not skm.find_socket(name):
            # Lage im Knochen heute: AshMesh (ohne Maßstab) * alter Sockel. Holz/Stahl: Startlage des Eisen-Schwerts, um den Unterschied
            # der Parierstange längs Z verschoben, damit die Hand an derselben Stelle unter der Parierstange liegt
            basis = unreal.Transform(xf.translation, xf.rotation.rotator(), EINS) if k == "Iron" else unreal.Transform(iron_xf.translation, iron_xf.rotation.rotator(), EINS)
            if k != "Iron":
                g = parierstange(m.get_editor_property("static_mesh"))[0] * s.z
                basis = MM.compose_transforms(unreal.Transform(unreal.Vector(0, 0, g_iron - g), unreal.Rotator(0, 0, 0), EINS), basis)
            lage = MM.compose_transforms(basis, sock_alt)
            so = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
            so.set_socket_parent(skm, knochen)
            skm.add_socket(so, False)
            skm.rename_socket(so.get_editor_property("socket_name"), name)
            skm.find_socket(name).set_socket_local_transform(unreal.Transform(lage.translation, lage.rotation.rotator(), EINS))
            out.append(name)
        # AshMesh auf 0, Maßstab bleibt
        m.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
        m.set_editor_property("relative_rotation", unreal.Rotator(0, 0, 0))
        m.set_editor_property("relative_scale3d", s)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        bp.modify()
        print(TAG, bp.get_name(), "AshMesh -> 0 (Maßstab", round(s.x, 2), ")", eal.save_loaded_asset(bp, only_if_is_dirty=False))
    skm.modify()
    print(TAG, "Sockel neu", out, "Knochen", knochen, eal.save_loaded_asset(skm, only_if_is_dirty=False))
    um = []
    for r in rows[1:]:
        k = kuerzel(r[0])
        if k and r[sp] != f"AshGrip_Sword_{k}":
            um.append((r[0], r[sp], f"AshGrip_Sword_{k}"))
            r[sp] = f"AshGrip_Sword_{k}"
    if um:
        o = io.StringIO()
        csv.writer(o, lineterminator="\n").writerows(rows)
        unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, o.getvalue())
        eal.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "Tabelle", um)

# Banditen (ESRPG-Figur Jess) halten BP_AshSword über dieselbe Zeile Ash_U_Weapon_Sword: Sockel AshGrip_Sword_Iron auch am Jess-Hauptmodell,
# Lage = alter socket_weapon_r mal alte AshMesh-Drehung (Roll 180) – für die Banditen ändert sich nichts. Nur Eisen (Banditen tragen kein
# Holz-/Stahlschwert).
if PART == "bandit":
    jess = unreal.load_asset("/Game/EasySurvivalRPG/Characters/Jess/Meshes/SK_Jess_Accessory_001")
    if not jess.find_socket("AshGrip_Sword_Iron"):
        alt = jess.find_socket("socket_weapon_r")
        lage = MM.compose_transforms(unreal.Transform(unreal.Vector(0, 0, 0), unreal.Rotator(roll=180, pitch=0, yaw=0), EINS), alt.get_socket_local_transform())
        # am Modell, nicht am Skelett (rename_socket kennt nur Modell-Sockel); alle Banditen nutzen dieses Jess-Hauptmodell (create_bandits.py)
        so = unreal.new_object(unreal.SkeletalMeshSocket, outer=jess)
        so.set_socket_parent(jess, str(alt.get_editor_property("bone_name")))
        jess.add_socket(so, False)
        jess.rename_socket(so.get_editor_property("socket_name"), "AshGrip_Sword_Iron")
        jess.find_socket("AshGrip_Sword_Iron").set_socket_local_transform(unreal.Transform(lage.translation, lage.rotation.rotator(), EINS))
        jess.modify()
        print(TAG, "bandit: Sockel am Jess-Modell", alt.get_editor_property("bone_name"), eal.save_loaded_asset(jess, only_if_is_dirty=False))
    s = jess.find_socket("AshGrip_Sword_Iron")
    print(TAG, "bandit: AshGrip_Sword_Iron", s.get_outer().get_name(), s.get_socket_local_transform())

# Hüft-Halter (Aufgabe 4): Holz- und Stahlschwert hängen wie das Eisen-Schwert an der Hüfte (Art 1: zuletzt gezogene Waffe links).
# Nur anhängen, nichts neu berechnen: bewegung_setup halter_lage baut LageMesh neu auf (LageName der Bögen hängt am Index) und rechnet
# aus AshMesh, das seit Aufgabe 3 auf 0 steht. Sockel AshHalter_L_/R_<Name> = Sockel des Eisen-Schwerts (S7evens Einstellung), längs
# um den Unterschied der Parierstange verschoben; das Modell hängt ohne Versatz daran, LageXF trägt nur den Maßstab.
if PART == "halter":
    HOLSTER = "/Game/Ash/Systems/Combat/AC_AshHolster"
    hb = unreal.load_asset(HOLSTER)
    cdo = unreal.get_default_object(hb.generated_class())
    lm, lx, lr, ln = (list(cdo.get_editor_property(p)) for p in ("LageMesh", "LageXF", "LageXFR", "LageName"))
    an, aw = list(cdo.get_editor_property("ArtNamen")), list(cdo.get_editor_property("ArtWerte"))
    lr += lx[len(lr):]                                   # wie halter_item_sockel: fehlende rechte Lagen = linke
    ln = (ln + [""] * len(lm))[:len(lm)]
    iron =ash_mesh(unreal.load_asset(SCHWERTER["Iron"][0]))
    sm_iron = iron.get_editor_property("static_mesh")
    i_iron = lm.index(sm_iron)
    s_iron = lx[i_iron].scale3d.z
    g_iron = parierstange(sm_iron)[0] * s_iron
    out = []
    for k, n in (("Wood", "WoodSword"), ("Steel", "SteelSword"), ("Legend", "LegendSword")):
        bp = unreal.load_asset(SCHWERTER[k][0])
        m = ash_mesh(bp)
        sm = m.get_editor_property("static_mesh")
        s = m.get_editor_property("relative_scale3d")
        if f"{bp.get_name()}_C" not in [str(x) for x in an]:
            an.append(f"{bp.get_name()}_C")
            aw.append(1)
        if sm not in lm:
            lm.append(sm)
            lx.append(unreal.Transform(unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), s))
            lr.append(unreal.Transform(unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), s))
            ln.append(n)
        verschub = unreal.Transform(unreal.Vector(0, 0, g_iron - parierstange(sm)[0] * s.z), unreal.Rotator(0, 0, 0), EINS)
        for seite in ("L", "R"):
            sn = f"AshHalter_{seite}_{n}"
            if skm.find_socket(sn):
                continue
            vorlage = skm.find_socket(f"AshHalter_{seite}_{ln[i_iron]}")
            lage = MM.compose_transforms(verschub, vorlage.get_socket_local_transform())
            so = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
            so.set_socket_parent(skm, str(vorlage.get_editor_property("bone_name")))
            skm.add_socket(so, False)
            skm.rename_socket(so.get_editor_property("socket_name"), sn)
            skm.find_socket(sn).set_socket_local_transform(unreal.Transform(lage.translation, lage.rotation.rotator(), EINS))
            out.append(sn)
    for p, v in (("LageMesh", lm), ("LageXF", lx), ("LageXFR", lr), ("LageName", ln), ("ArtNamen", an), ("ArtWerte", aw)):
        cdo.set_editor_property(p, v)
    unreal.BlueprintEditorLibrary.compile_blueprint(hb)
    hb.modify()
    skm.modify()
    print(TAG, "halter: Sockel", out, "Vorlage", f"AshHalter_L_{ln[i_iron]}", "| Halterung", eal.save_loaded_asset(hb, only_if_is_dirty=False),
          "| Körper", eal.save_loaded_asset(skm, only_if_is_dirty=False), "| Einträge", len(lm), "Arten", len(an))
