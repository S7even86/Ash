"""Stiele angleichen (S7even 16.10.: „alles auf 83“): alle Beile wie das Steinbeil, alle Spitzhacken 83 cm Gesamtlänge; nur der Stiel wird
gestreckt/gekürzt, der Kopf bleibt. Kopien je Werkzeug /Game/Ash/Items/<Werkzeug>/SM_Ash<Werkzeug>_Handle (Vendor-Originale bleiben).
Jede Kopie wird so gelegt, dass Stielende und Kopf-Richtung wie bei der Vorlage liegen (Beile: Steinbeil, Spitzhacken: Steinspitzhacke) –
dann gilt der Griff der Vorlage für alle (Sockel kopieren: Teil sockel, danach griff_sockel.py uebernehmen).
Aufruf (kein Play): ue_remote.py "G:/Game/Tools/werkzeug_stiele.py <messen|bauen|sockel|messer_griff>" --project Ash
  messen  nur messen: Kopf-/Stiel-Grenze, Längen je Modell
  bauen   Kopien schreiben, AshMesh der Gegenstands-BPs auf die Kopie umstellen
  sockel  Griff-Sockel (normal + Halten) der Vorlage auf alle Werkzeuge der Gruppe kopieren"""
import math
import sys
import unreal

TAG = "ASH-STIEL"
PART = [a for a in sys.argv[1:] if not a.endswith(".py")][0] if len(sys.argv) > 1 else "messen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read().split("exec(open(")[0])   # HAND
AU, NA, MT, MQ = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_NewAssetUtils, unreal.GeometryScript_MeshTransforms, unreal.GeometryScript_MeshQueries
ME = unreal.GeometryScript_MeshEdits
eal = unreal.EditorAssetLibrary
ZIEL = {"Beil": 83.2, "Hacke": 88.2}   # cm Gesamtlänge; Beil = Steinbeil (Vorlage bleibt), Spitzhacken +5 (S7even 16.10.)
DICKE = {"Beil": 1.0, "Hacke": 1.25}   # Stiel-Querschnitt × (S7even 16.10.: Spitzhacken etwas dicker)
NUR = [a for a in sys.argv[1:] if a in ("Beil", "Hacke")]   # bauen Hacke: nur diese Gruppe
GRUPPEN = {"Beil": ("StoneHatchet", ["CopperHatchet", "MetalHatchet", "SteelHatchet"]),
           "Hacke": ("StonePickaxe", ["StonePickaxe", "CopperPickaxe", "MetalPickaxe", "SteelPickaxe"])}   # Vorlage, umzubauende
KOPF_FAKTOR = 1.6   # Kopf beginnt, wo der Querschnitt breiter als 1,6 × Stielbreite wird


def lade(name):
    sm = unreal.load_asset(HAND[name]["mesh"])
    dm = unreal.DynamicMesh()
    AU.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    vs = [MQ.get_vertex_position(dm, i)[0] for i in range(MQ.get_vertex_count(dm))]
    return sm, dm, vs


def profil(vs):
    # Längsachse Z: Kopf-Ende (breiteres Ende), Stielende, Kopf-Grenze, Stielmitte am Ende, Kopf-Richtung (Winkel in XY)
    zmin, zmax = min(v.z for v in vs), max(v.z for v in vs)
    n = max(int(zmax - zmin), 10)
    bins = [[] for _ in range(n + 1)]
    for v in vs:
        bins[min(int((v.z - zmin) / (zmax - zmin) * n), n)].append(v)
    breite = [(max(max(abs(p.x) for p in b), max(abs(p.y) for p in b)) * 2 if b else 0.0) for b in bins]
    oben = sum(breite[-max(n // 7, 1):]) > sum(breite[:max(n // 7, 1)])   # Kopf oben?
    reihe = breite if oben else breite[::-1]
    stiel_b = sorted(x for x in reihe[: n // 2] if x > 0)[len([x for x in reihe[: n // 2] if x > 0]) // 2]
    k = next((i for i in range(n // 3, n + 1) if reihe[i] > KOPF_FAKTOR * stiel_b), n)   # von unten: erste breite Scheibe
    grenze_z = zmin + (k - 1) / n * (zmax - zmin) if oben else zmax - (k - 1) / n * (zmax - zmin)
    ende_z = zmin if oben else zmax
    kopf = [v for v in vs if (v.z > grenze_z if oben else v.z < grenze_z)]
    stiel_ende = [v for v in vs if abs(v.z - ende_z) < 2.0]
    ex, ey = sum(v.x for v in stiel_ende) / len(stiel_ende), sum(v.y for v in stiel_ende) / len(stiel_ende)
    kx, ky = sum(v.x for v in kopf) / len(kopf) - ex, sum(v.y for v in kopf) / len(kopf) - ey
    return dict(oben=oben, zmin=zmin, zmax=zmax, grenze=grenze_z, ende=ende_z, stiel_b=stiel_b, ex=ex, ey=ey,
                richtung=math.degrees(math.atan2(ky, kx)), kopf_l=abs((zmax if oben else zmin) - grenze_z))


if PART == "messen":
    for g, (vorlage, liste) in GRUPPEN.items():
        for n in [vorlage] + [x for x in liste if x != vorlage]:
            sm, dm, vs = lade(n)
            p = profil(vs)
            print(TAG, g, n, sm.get_name(), f"Länge {p['zmax'] - p['zmin']:.1f}, Kopf {'oben' if p['oben'] else 'unten'} {p['kopf_l']:.1f} cm, "
                  f"Stiel {abs(p['grenze'] - p['ende']):.1f} cm (Breite {p['stiel_b']:.1f}), Kopf-Richtung {p['richtung']:.0f}°, Stielende ({p['ex']:.1f}, {p['ey']:.1f}, {p['ende']:.1f})")

if PART == "bauen":
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    out = []
    for g, (vorlage, liste) in GRUPPEN.items():
        if NUR and g not in NUR:
            continue
        _, _, rv = lade(vorlage)
        ref = profil(rv)
        for n in liste:
            sm, dm, vs = lade(n)
            p = profil(vs)
            if not p["oben"] or not ref["oben"]:
                raise RuntimeError(f"{TAG} {n}: Kopf unten – Fall nicht vorgesehen, nichts geschrieben")
            stiel_alt, stiel_neu = p["grenze"] - p["ende"], ZIEL[g] - p["kopf_l"]
            if stiel_neu <= 5:
                raise RuntimeError(f"{TAG} {n}: Kopf {p['kopf_l']:.1f} cm länger als das Ziel")
            k = stiel_neu / stiel_alt
            # Stiel strecken (Kopf bleibt), dann um die Längsachse drehen (Kopf-Richtung wie Vorlage), Stielende auf das der Vorlage
            # Stielmitte an der Kopfgrenze (Stiel kann schräg stehen): Dicke um die Linie Stielende -> Grenze
            oben_r = [v for v in vs if p["ende"] + 0.5 * (p["grenze"] - p["ende"]) < v.z < p["grenze"]] or [unreal.Vector(p["ex"], p["ey"], p["grenze"])]
            gx, gy = sum(v.x for v in oben_r) / len(oben_r), sum(v.y for v in oben_r) / len(oben_r)
            gz = max(sum(v.z for v in oben_r) / len(oben_r), p["ende"] + 1.0)
            d = DICKE[g]
            for i, v in enumerate(vs):
                if v.z < p["grenze"]:
                    t = (v.z - p["ende"]) / (gz - p["ende"])
                    cx, cy = p["ex"] + (gx - p["ex"]) * t, p["ey"] + (gy - p["ey"]) * t
                    ME.set_vertex_position(dm, i, unreal.Vector(cx + (v.x - cx) * d, cy + (v.y - cy) * d, p["grenze"] - (p["grenze"] - v.z) * k), True)
            # Kopf-Richtung NICHT angleichen (16.10.): beim Steinbeil verschiebt die Kopfform den Schwerpunkt um ~18°, die Schneiden zeigen
            # im Pack bei allen gleich – eine Drehung verdrehte die anderen
            dreh = 0.0
            MT.translate_mesh(dm, unreal.Vector(-p["ex"], -p["ey"], 0.0))
            MT.transform_mesh(dm, unreal.Transform(location=unreal.Vector(0, 0, 0), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=dreh), scale=unreal.Vector(1, 1, 1)))
            neu_ende = p["grenze"] - stiel_neu
            MT.translate_mesh(dm, unreal.Vector(ref["ex"], ref["ey"], ref["ende"] - neu_ende))
            ziel = f"/Game/Ash/Items/{n}/SM_Ash{n}_Handle"
            if eal.does_asset_exist(ziel):
                new = unreal.load_asset(ziel)
                _, oc = AU.copy_mesh_to_static_mesh(dm, new, unreal.GeometryScriptCopyMeshToAssetOptions(), unreal.GeometryScriptMeshWriteLOD())
            else:
                new, oc = NA.create_new_static_mesh_asset_from_mesh(dm, ziel, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
            if not new or oc != unreal.GeometryScriptOutcomePins.SUCCESS:
                raise RuntimeError(f"{TAG} {n}: Modell nicht geschrieben ({oc})")
            new.set_editor_property("static_materials", sm.get_editor_property("static_materials"))
            sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
            sme.remove_collisions(new)
            sme.add_simple_collisions(new, unreal.ScriptCollisionShapeType.BOX)
            eal.save_loaded_asset(new, only_if_is_dirty=False)
            # Gegenstands-BP: AshMesh auf die Kopie
            bp = unreal.load_asset(f"/Game/Ash/Items/{n}/BP_Ash{n}")
            for h in sds.k2_gather_subobject_data_for_blueprint(bp):
                o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
                if o and o.get_name().replace("_GEN_VARIABLE", "") == "AshMesh":
                    o.set_editor_property("static_mesh", new)
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
            bp.modify()
            eal.save_loaded_asset(bp, only_if_is_dirty=False)
            b = new.get_bounding_box()
            out.append((n, f"Stiel ×{k:.2f}", f"Dicke ×{d:.2f}", f"Länge {b.max.z - b.min.z:.1f}"))
    print(TAG, "bauen", out)

if PART == "sockel":
    # überholt seit 16.10.: Beile/Spitzhacken haben gemeinsame Sockel AshGrip_Hatchet/_Hacke (griff_sockel.py zusammenlegen)
    raise RuntimeError(f"{TAG}: Teil sockel überholt – gemeinsame Sockel AshGrip_Hatchet/_Hacke, siehe griff_sockel.py")
    skm = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    out = []
    for g, (vorlage, liste) in GRUPPEN.items():
        for zusatz in ("", "_Halten"):
            q = skm.find_socket(f"AshGriff_{vorlage}{zusatz}").get_socket_local_transform()
            for n in liste:
                if n == vorlage:
                    continue
                skm.find_socket(f"AshGriff_{n}{zusatz}").set_socket_local_transform(q)
                out.append(f"AshGriff_{n}{zusatz}")
    skm.modify()
    print(TAG, "sockel", out, eal.save_loaded_asset(skm, only_if_is_dirty=False))

if PART == "messer_griff":
    # S7even 16.10.: Kupfermesser-Griff viel dünner (6,4 cm gegenüber 4 cm beim Steinmesser). Griff = unten (z < Klingenansatz), Querschnitt ×
    # DUENN um die Griffmitte, zum Klingenansatz hin weich auf ×1; Kopie /Game/Ash/Items/<Name>/SM_Ash<Name>_Handle, AshMesh des BP darauf
    DUENN = {"CopperKnife": 0.6, "IronKnife": 0.6, "SteelKnife": 0.6}   # alle drei gleiche Form (Messung 16.10.)
    out = []
    for n, d in DUENN.items():
        sm, dm, vs = lade(n)
        z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
        ansatz = z0 + (z1 - z0) * 8 / 12   # Klinge beginnt (Messung 16.10.: darüber 0,5 cm dick)
        weich = ansatz - (z1 - z0) / 12
        griff = [v for v in vs if v.z < weich]
        cx, cy = sum(v.x for v in griff) / len(griff), sum(v.y for v in griff) / len(griff)
        for i, v in enumerate(vs):
            if v.z < ansatz:
                f = d if v.z <= weich else d + (1 - d) * (v.z - weich) / (ansatz - weich)
                ME.set_vertex_position(dm, i, unreal.Vector(cx + (v.x - cx) * f, cy + (v.y - cy) * f, v.z), True)
        ziel = f"/Game/Ash/Items/{n}/SM_Ash{n}_Handle"
        if eal.does_asset_exist(ziel):
            new = unreal.load_asset(ziel)
            _, oc = AU.copy_mesh_to_static_mesh(dm, new, unreal.GeometryScriptCopyMeshToAssetOptions(), unreal.GeometryScriptMeshWriteLOD())
        else:
            new, oc = NA.create_new_static_mesh_asset_from_mesh(dm, ziel, unreal.GeometryScriptCreateNewStaticMeshAssetOptions())
        if not new or oc != unreal.GeometryScriptOutcomePins.SUCCESS:
            raise RuntimeError(f"{TAG} {n}: Modell nicht geschrieben ({oc})")
        new.set_editor_property("static_materials", sm.get_editor_property("static_materials"))
        sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        sme.remove_collisions(new)
        sme.add_simple_collisions(new, unreal.ScriptCollisionShapeType.BOX)
        eal.save_loaded_asset(new, only_if_is_dirty=False)
        sds, sdl = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem), unreal.SubobjectDataBlueprintFunctionLibrary
        bp = unreal.load_asset(f"/Game/Ash/Items/{n}/BP_Ash{n}")
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
            if o and o.get_name().replace("_GEN_VARIABLE", "") == "AshMesh":
                o.set_editor_property("static_mesh", new)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        bp.modify()
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
        out.append((n, f"Griff ×{d}", f"Mitte ({cx:.1f}, {cy:.1f})", f"Ansatz z {ansatz:.1f}"))
    print(TAG, "messer_griff", out)
