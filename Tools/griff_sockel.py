"""Griff der Werkzeuge selbst einstellen (S7even 16.10.: „Positionen selbst justieren, jede Animation nacheinander“).
Griff-Sockel AshGrip_* (Namen englisch seit 16.10.) am Körper (SKM_MH_Ash_M_BodyMesh, Knochen hand_r) = heutige Griff-Lage
(socket_weapon_r ∘ AshMesh des Gegenstands-BPs). S7even hängt im Animations-Editor das Werkzeug als Preview Asset an den Sockel,
spielt die Werkzeug-Animationen ab und verschiebt/dreht den Sockel; danach schreibt `uebernehmen` die Sockel-Lage zurück ins AshMesh.
Aufruf (kein Play): ue_remote.py "G:/Game/Tools/griff_sockel.py <anlegen|liste|uebernehmen> [Name,Name] [--neu]" --project Ash
  anlegen      Sockel anlegen, wo sie fehlen (--neu: auf die BP-Lage zurücksetzen); danach gehören die Sockel S7even
  zusammenlegen  Beile/Spitzhacken: Stein-Sockel -> AshGrip_Hatchet/_Pickaxe (+ _Hold), Einzel-Sockel weg (gleich lange Stiele);
                 Kupfer-/Eisen-/Stahlmesser: AshGriff_CopperKnife -> AshGrip_Knife
  liste        Sockel, Modell (für Add Preview Asset) und Animationen je Werkzeug
  uebernehmen  Sockel-Lage -> AshMesh-Lage im BP (Maßstab bleibt), BP kompilieren + speichern; Halten-Sockel -> AC_AshWerkzeug
               (GriffMeshes/GriffNormal/GriffHalten: beim Halten schaltet das Bauteil das Modell auf die Halten-Lage, S7even 16.10.)
Beile und Spitzhacken haben zusätzlich AshGrip_Hatchet_Hold / AshGrip_Pickaxe_Hold für die beidhändigen Halten-Animationen (Wood-Chopping, Mining).
  haeuten_anlegen  Sockel AshGrip_Skinning (Häute-Messer, Start = Steinmesser-Griff); uebernehmen schreibt AC_AshWerkzeug.MesserLage
  links_stiel  [Hacke|Hacke_Halten|Beil_Halten] AshLeftHand-Sockel an den Stiel legen (Projektion, Abstand wie rechte Hand)
  links        linke Hand am Stiel (S7even 16.10.): Sockel AshLeftHand_Pickaxe/_Pickaxe_Hold/_Hatchet_Hold an hand_r anlegen, wo sie fehlen
               (--neu: zurücksetzen); Startlage = mittlere Lage der linken Hand zur rechten in der Zweihand-Animation. Der Sockel markiert,
               wohin das Handgelenk (hand_l) im Spiel gezogen wird; uebernehmen schreibt ihn nach AC_AshWerkzeug (LinksNormal/LinksHalten)."""
import sys
import unreal

TAG = "ASH-GRIFF"
ARGS = [a for a in sys.argv[1:] if not a.endswith(".py")]
PART = ARGS[0] if ARGS else "liste"
NUR = ARGS[1].split(",") if len(ARGS) > 1 and not ARGS[1].startswith("--") else None
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
MM = unreal.MathLibrary
BODY = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
WZ = "/Game/Ash/Characters/Animations/Werkzeug"
GRUPPEN = {
    "Beil": ["StoneHatchet", "CopperHatchet", "MetalHatchet", "SteelHatchet"],
    "Hacke": ["StonePickaxe", "CopperPickaxe", "MetalPickaxe", "SteelPickaxe"],
    "Messer": ["Knife", "CopperKnife", "IronKnife", "SteelKnife"],
}
ANIMS = {   # Reihenfolge zum Durchgehen: Tragen/Greifen, dann Hiebe, Schleifen
    "Beil": ["Bewegung/MH/AS_1H_Idle_Seq_MH", "Bewegung/MH/AS_Equip_BH-To-1H_Seq_MH", "Werkzeug/AS_1H_Attack_01_Seq_Beil_MH", "Werkzeug/AS_1H_Attack_02_Seq_Beil_MH",
             "Werkzeug/AS_1H_Attack_03_Seq_Beil_MH", "Werkzeug/AS_1H_Crouch_Attack_01_Seq_Beil_MH", "Werkzeug/AS_BH_Wood-Chopping_Start_Seq_Beil_MH",
             "Werkzeug/AS_BH_Wood-Chopping_Loop_Seq_Beil_MH", "Werkzeug/AS_BH_Wood-Chopping_End_Seq_Beil_MH"],
    "Hacke": ["Bewegung/MH/AS_1H_Idle_Seq_MH", "Bewegung/MH/AS_Equip_BH-To-1H_Seq_MH", "Bewegung/MH/AS_2H_Idle_Seq_MH", "Werkzeug/AS_2H_Attack_01_Seq_Hacke_MH",
              "Werkzeug/AS_2H_Attack_02_Seq_Hacke_MH", "Werkzeug/AS_2H_Attack_03_Seq_Hacke_MH", "Werkzeug/AS_2H_Crouch_Attack_Seq_Hacke_MH",
              "Werkzeug/AS_BH_Mining_Loop_Seq_Hacke_MH", "Werkzeug/AS_BH_Mining_Idle_Seq_Hacke_MH"],
    "Messer": ["Bewegung/MH/AS_1H_Idle_Seq_MH", "Werkzeug/AS_1H_Attack_01_Seq_Messer_MH", "Werkzeug/AS_1H_Crouch_Attack_01_Seq_Messer_MH",
               "Werkzeug/AS_BH_Skinning_Seq_Haeuten_MH", "Werkzeug/AS_BH_Crouch_Skinning_Seq_Haeuten_MH"],
}
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary


def ash_mesh(name):
    bp = unreal.load_asset(f"/Game/Ash/Items/{name}/BP_Ash{name}")
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o and o.get_name().replace("_GEN_VARIABLE", "") == "AshMesh":
            return bp, o
    raise RuntimeError(f"{TAG} {name}: kein Bauteil AshMesh")


def werkzeuge():
    return [(g, n) for g, ns in GRUPPEN.items() for n in ns if not NUR or n in NUR]


skm = unreal.load_asset(BODY)
hand = skm.find_socket("socket_weapon_r").get_socket_local_transform()   # Hand-Sockel (zu hand_r), an dem ESRPG den Gegenstand anhängt

HALTEN = ("Beil", "Hacke")   # Gruppen mit eigenem Halten-Griff
# Seit den gleich langen Stielen (werkzeug_stiele.py, 16.10.) ein Sockel je Gruppe: AshGrip_Hatchet/_Pickaxe (+ _Hold); Messer AshGrip_Knife bzw. AshGrip_StoneKnife
GEMEINSAM = {"Beil": "AshGrip_Hatchet", "Hacke": "AshGrip_Pickaxe"}   # englische Namen seit 16.10. (S7even)
# Kupfer-, Eisen- und Stahlmesser: gleiche Form + gleich dünner Griff (werkzeug_stiele.py messer_griff, 16.10.) -> ein Sockel; Steinmesser eigener
MESSER_GEMEINSAM = ("CopperKnife", "IronKnife", "SteelKnife")


def sockel_name(g, n, halten=False):
    if n in MESSER_GEMEINSAM:
        return "AshGrip_Knife"
    if n == "Knife":
        return "AshGrip_StoneKnife"
    return (GEMEINSAM.get(g) or f"AshGrip_{n}") + ("_Hold" if halten else "")


LINKS = {("Hacke", False): ("AshLeftHand_Pickaxe", "Bewegung/MH/AS_2H_Idle_Seq_MH"),
         ("Hacke", True): ("AshLeftHand_Pickaxe_Hold", "Werkzeug/AS_BH_Mining_Loop_Seq_Hacke_MH"),
         ("Beil", True): ("AshLeftHand_Hatchet_Hold", "Werkzeug/AS_BH_Wood-Chopping_Loop_Seq_Beil_MH")}   # Beil normal: einhändig, keine


def cs_xf(seq, bone, t):
    xf = unreal.Transform()
    for b in [b for b in reversed(list(unreal.AnimationLibrary.find_bone_path_to_root(seq, bone))) if str(b) != "root"]:
        xf = MM.compose_transforms(unreal.AnimationLibrary.get_bone_pose_for_time(seq, b, t, False), xf)
    return xf


def sockel_neu(sn, xf):
    s = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
    s.set_socket_parent(skm, "hand_r")
    s.set_socket_local_transform(xf)
    skm.add_socket(s, False)
    skm.rename_socket(s.get_editor_property("socket_name"), sn)


if PART == "anlegen":
    out = []
    for g, n in werkzeuge():
        if g in GEMEINSAM or n in MESSER_GEMEINSAM:
            continue   # gemeinsamer Sockel (zusammenlegen)
        sn = sockel_name(g, n)
        if skm.find_socket(sn) and "--neu" not in sys.argv:
            out.append((sn, "schon da"))
            continue
        if skm.find_socket(sn):
            skm.remove_socket(sn)
        bp, m = ash_mesh(n)
        rel = unreal.Transform(m.get_editor_property("relative_location"), m.get_editor_property("relative_rotation"), m.get_editor_property("relative_scale3d"))
        welt = MM.compose_transforms(rel, hand)   # AshMesh relativ zum Hand-Sockel, Hand-Sockel relativ zu hand_r
        sockel_neu(sn, welt)
        out.append((sn, [round(v, 1) for v in (welt.translation.x, welt.translation.y, welt.translation.z)]))
    # Halten-Sockel: Startlage = der (evtl. schon eingestellte) normale Griff-Sockel
    for g, n in werkzeuge():
        if g not in HALTEN or g in GEMEINSAM:
            continue
        hn = f"AshGriff_{n}_Halten"
        if skm.find_socket(hn) and "--neu" not in sys.argv:
            out.append((hn, "schon da"))
            continue
        if skm.find_socket(hn):
            skm.remove_socket(hn)
        sockel_neu(hn, skm.find_socket(f"AshGriff_{n}").get_socket_local_transform())
        out.append((hn, "neu (= normaler Griff)"))
    skm.modify()
    print(TAG, "anlegen", out, eal.save_loaded_asset(skm, only_if_is_dirty=False))

if PART == "haeuten_anlegen":
    # S7even 16.10.: eigener Griff fürs Häuten (AS_BH_Skinning*, Messer = Steinmesser-Modell, AC_AshWerkzeug.MesserMesh); Start = Steinmesser-Griff
    if not skm.find_socket("AshGrip_Skinning"):
        sockel_neu("AshGrip_Skinning", skm.find_socket("AshGrip_StoneKnife").get_socket_local_transform())
        skm.modify()
    print(TAG, "haeuten_anlegen", eal.save_loaded_asset(skm, only_if_is_dirty=False))

if PART == "zusammenlegen":
    # Stein-Sockel (von S7even eingestellt) werden zu den Gruppen-Sockeln, die übrigen Einzel-Sockel der Gruppe fallen weg
    out = []
    for g, ziel in GEMEINSAM.items():
        vorlage = GRUPPEN[g][0]
        for z, zn in (("", ""), ("_Halten", "_Hold")):
            if skm.find_socket(ziel + zn):
                out.append((ziel + zn, "schon da"))
            else:
                skm.rename_socket(f"AshGriff_{vorlage}{z}", ziel + zn)
                out.append((f"AshGriff_{vorlage}{z}", "->", ziel + zn))
            for n in GRUPPEN[g]:
                if skm.find_socket(f"AshGriff_{n}{z}"):
                    skm.remove_socket(f"AshGriff_{n}{z}")
    if not skm.find_socket("AshGrip_Knife"):
        skm.rename_socket("AshGriff_CopperKnife", "AshGrip_Knife")   # Kupfermesser von S7even eingestellt
        out.append(("AshGriff_CopperKnife", "->", "AshGrip_Knife"))
    for n in MESSER_GEMEINSAM:
        if skm.find_socket(f"AshGriff_{n}"):
            skm.remove_socket(f"AshGriff_{n}")
    skm.modify()
    print(TAG, "zusammenlegen", out, eal.save_loaded_asset(skm, only_if_is_dirty=False))

if PART == "links":
    out = []
    for (g, h), (sn, anim) in LINKS.items():
        if skm.find_socket(sn) and "--neu" not in sys.argv:
            out.append((sn, "schon da"))
            continue
        if skm.find_socket(sn):
            skm.remove_socket(sn)
        seq = unreal.load_asset(f"/Game/Ash/Characters/Animations/{anim}")
        L, n = seq.get_play_length(), 30
        rel = [MM.make_relative_transform(cs_xf(seq, "hand_l", L * i / n), cs_xf(seq, "hand_r", L * i / n)).translation for i in range(n)]
        mitte = unreal.Vector(sum(v.x for v in rel) / n, sum(v.y for v in rel) / n, sum(v.z for v in rel) / n)
        streu = max((v - mitte).length() for v in rel)
        sockel_neu(sn, unreal.Transform(mitte, unreal.Rotator(), unreal.Vector(1, 1, 1)))
        out.append((sn, [round(x, 1) for x in (mitte.x, mitte.y, mitte.z)], f"Streuung {streu:.1f} cm"))
    skm.modify()
    print(TAG, "links", out, eal.save_loaded_asset(skm, only_if_is_dirty=False))

if PART == "links_stiel":
    # S7even 16.10. (Bild: linke Hand schwebt neben der Spitzhacke): AshLeftHand-Sockel an den Stiel legen. Stielachse aus dem Modell
    # (Mitte der unteren 30 %, Längsachse Z) in den Raum von hand_r; linkes Handgelenk auf die Achse projizieren und in seiner Richtung
    # so weit wie das rechte Handgelenk von der Achse weg setzen. Aufruf: links_stiel [Hacke|Hacke_Halten|Beil_Halten] (Standard Hacke)
    AU, MQ = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshQueries
    wahl = ARGS[1] if len(ARGS) > 1 else "Hacke"
    g, h = wahl.split("_")[0], wahl.endswith("_Halten")
    sn = LINKS[(g, h)][0]
    vorlage = GRUPPEN[g][0]
    bp, m = ash_mesh(vorlage)
    dm = unreal.DynamicMesh()
    AU.copy_mesh_from_static_mesh(m.get_editor_property("static_mesh"), dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    vs = [MQ.get_vertex_position(dm, i)[0] for i in range(MQ.get_vertex_count(dm))]
    z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
    unten = [v for v in vs if v.z < z0 + 0.3 * (z1 - z0)]
    ax, ay = sum(v.x for v in unten) / len(unten), sum(v.y for v in unten) / len(unten)
    gs = skm.find_socket(sockel_name(g, vorlage, h)).get_socket_local_transform()
    M = unreal.Transform(gs.translation, gs.rotation.rotator(), m.get_editor_property("relative_scale3d"))
    A = MM.transform_location(M, unreal.Vector(ax, ay, z0))
    d = MM.normal(MM.transform_location(M, unreal.Vector(ax, ay, z1)) - A)
    def lot(p):
        return A + d * (p - A).dot(d)
    # Handfläche statt Handgelenk (16.10.: Handgelenk lag schon 1,5 cm an der Achse, die Hand schwebte daneben): rechte Handfläche = Lot vom
    # rechten Handgelenk auf die Achse; links gespiegelt (Grundhaltung, Seitenachse X), Drehung der linken Hand aus der Animation
    PE = unreal.AnimPoseExtensions
    ref = PE.get_reference_pose(skm.skeleton)
    rr = PE.get_bone_pose(ref, "hand_r", unreal.AnimPoseSpaces.WORLD)
    rl = PE.get_bone_pose(ref, "hand_l", unreal.AnimPoseSpaces.WORLD)
    v_r = lot(unreal.Vector(0, 0, 0))
    c = MM.transform_direction(rr, v_r)
    pl = MM.inverse_transform_direction(rl, unreal.Vector(-c.x, c.y, c.z))
    seq = unreal.load_asset(f"/Game/Ash/Characters/Animations/{LINKS[(g, h)][1]}")
    rel = MM.make_relative_transform(cs_xf(seq, "hand_l", 0.0), cs_xf(seq, "hand_r", 0.0))
    off = MM.transform_direction(unreal.Transform(unreal.Vector(0, 0, 0), rel.rotation.rotator(), unreal.Vector(1, 1, 1)), pl)
    ls = skm.find_socket(sn)
    P = ls.get_socket_local_transform().translation
    Q = lot(P + off)
    neu = Q - off
    ls.set_socket_local_transform(unreal.Transform(neu, ls.get_socket_local_transform().rotation.rotator(), unreal.Vector(1, 1, 1)))
    skm.modify()
    print(TAG, "links_stiel", sn, "alt", [round(x, 1) for x in (P.x, P.y, P.z)], f"Handfläche zur Achse {(P + off - Q).length():.1f} cm -> 0, Handfläche {v_r.length():.1f} cm vom Gelenk",
          "neu", [round(x, 1) for x in (neu.x, neu.y, neu.z)], eal.save_loaded_asset(skm, only_if_is_dirty=False))

if PART == "liste":
    for g, n in werkzeuge():
        bp, m = ash_mesh(n)
        s = skm.find_socket(sockel_name(g, n))
        print(TAG, g, n, "Sockel", sockel_name(g, n) if s else "FEHLT", "Halten", (sockel_name(g, n, True) if skm.find_socket(sockel_name(g, n, True)) else "FEHLT") if g in HALTEN else "-",
              "Modell", m.get_editor_property("static_mesh").get_name())
    for g, a in ANIMS.items():
        print(TAG, g, "Animationen", [x.split("/")[-1] for x in a])

if PART == "uebernehmen":
    # Strg+S im Animations-Editor speichert nur die Animation – das Körper-Modell mit den Sockeln hier mitspeichern (16.10.)
    eal.save_loaded_asset(skm, only_if_is_dirty=False)
    out = []
    for g, n in werkzeuge():
        s = skm.find_socket(sockel_name(g, n))
        if not s:
            out.append((n, "kein Sockel"))
            continue
        bp, m = ash_mesh(n)
        welt = s.get_socket_local_transform()
        rel = MM.compose_transforms(welt, MM.invert_transform(hand))   # zurück: relativ zum Hand-Sockel
        alt = m.get_editor_property("relative_location")
        m.set_editor_property("relative_location", rel.translation)
        m.set_editor_property("relative_rotation", rel.rotation.rotator())
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        bp.modify()
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
        out.append((n, [round(v, 1) for v in (alt.x, alt.y, alt.z)], "->", [round(v, 1) for v in (rel.translation.x, rel.translation.y, rel.translation.z)]))
    # Halten-Griffe ins Bauteil: je Modell normale und Halten-Lage relativ zum Hand-Sockel (alle Beile/Spitzhacken, unabhängig von NUR)
    meshes, normal, halten, lnormal, lhalten = [], [], [], [], []
    def links(g, h):
        s = skm.find_socket(LINKS[(g, h)][0]) if (g, h) in LINKS else None
        return s.get_socket_local_transform().translation if s else unreal.Vector(0, 0, 0)   # 0 = keine linke Hand
    for g, ns in GRUPPEN.items():
        if g not in HALTEN:
            continue
        for n in ns:
            bp, m = ash_mesh(n)
            nrel = unreal.Transform(m.get_editor_property("relative_location"), m.get_editor_property("relative_rotation"), m.get_editor_property("relative_scale3d"))
            hs = skm.find_socket(sockel_name(g, n, True))
            hrel = MM.compose_transforms(hs.get_socket_local_transform(), MM.invert_transform(hand)) if hs else nrel
            hrel = unreal.Transform(hrel.translation, hrel.rotation.rotator(), nrel.scale3d)   # Maßstab wie das Modell
            meshes.append(m.get_editor_property("static_mesh"))
            normal.append(nrel)
            halten.append(hrel)
            lnormal.append(links(g, False))
            lhalten.append(links(g, True))
    wz = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshWerkzeug")
    cdo = unreal.get_default_object(wz.generated_class())
    cdo.set_editor_property("GriffMeshes", meshes)
    cdo.set_editor_property("GriffNormal", normal)
    cdo.set_editor_property("GriffHalten", halten)
    cdo.set_editor_property("LinksNormal", lnormal)
    cdo.set_editor_property("LinksHalten", lhalten)
    hs = skm.find_socket("AshGrip_Skinning")   # Häute-Messer: an socket_weapon_r, Lage relativ dazu, Maßstab wie bisher
    if hs:
        alt = cdo.get_editor_property("MesserLage")
        r = MM.compose_transforms(hs.get_socket_local_transform(), MM.invert_transform(hand))
        cdo.set_editor_property("MesserLage", unreal.Transform(r.translation, r.rotation.rotator(), alt.scale3d))
    unreal.BlueprintEditorLibrary.compile_blueprint(wz)
    wz.modify()
    print(TAG, "uebernehmen", out, "Halten-Griffe", len(meshes), eal.save_loaded_asset(wz, only_if_is_dirty=False))
