"""Vergleichs-Blend-Spaces für die Grundbewegung (Sichtung „wie Crimson Desert“, 13.10.).

Je Paket ein Blend Space mit gleichem Aufbau: Achse Richtung -180..180, Achse Tempo 0..650
(Stehen 0, Gehen 150, Joggen 300, Rennen 450, Sprinten 650). Fehlende Richtungen bleiben leer.
Lauf-Animationen mit Wurzelweg bekommen Force Root Lock (sonst läuft die Figur in der Vorschau weg).

Aufruf (Lager offen, kein Play): ue_remote.py "Tools/lager_bs_vergleich.py" --project AshLager
"""
import unreal

TAG = "[BSV]"
ZIEL = "/Game/Sichtung/Bewegung_Vergleich"
TEMPO = {"Idle": 0, "Walk": 150, "Jog": 300, "Run": 450, "Sprint": 650, "Crouch": 150}
GRAD = {"F": 0, "FL": -45, "FR": 45, "L": -90, "R": 90, "BL": -135, "BR": 135, "B": 180}

G = "/Game/Vendor/Animations"
M = "/Game/MovementAnimsetPro/Animations/InPlace"
O = "/Game/Vendor/OpenWorldLocomotion/Animations/UE4_Skeleton/Animations/Ground"
C = "/Game/MCO_Mocap_Basics"
A = "/Game/Vendor/OpenWorldAnimset/Animations"


def gasp(art):
    d = {"F": "F", "FL": "FL", "FR": "FR", "L": "LL", "R": "RR", "BL": "BL", "BR": "BR", "B": "B"}
    return {k: f"M_Neutral_{art}_Loop_{v}" for k, v in d.items()}


def owl(art):
    d = {"F": "F", "B": "B", "L": "LF", "R": "RF", "FL": "LF_DiagF", "FR": "RF_DiagF", "BL": "LB_DiagB", "BR": "RB_DiagB"}
    return {k: f"{O}/{art}/{art}_{v}_Anim" for k, v in d.items()}


# Werte = Asset-Name (wird im Paketordner gesucht) oder voller Pfad
PAKETE = {
    "GASP": {"Idle": {"F": "M_Neutral_Stand_Idle_Loop"}, "Walk": gasp("Walk"), "Run": gasp("Run")},
    "MovementAnimsetPro": {
        "Idle": {"F": f"{M}/Idle"},
        "Walk": {"F": f"{M}/WalkFwdLoop", "B": f"{M}/WalkBwdLoop", "L": f"{M}/StrafeLeftLoop", "R": f"{M}/StrafeRightLoop",
                 "FL": f"{M}/StrafeLeft45Loop", "FR": f"{M}/StrafeRight45Loop", "BL": f"{M}/StrafeLeft135Loop", "BR": f"{M}/StrafeRight135Loop"},
        "Run": {"F": f"{M}/RunFwdLoop", "B": f"{M}/RunBwdLoop", "L": f"{M}/RunLtLoop", "R": f"{M}/RunRtLoop",
                "FL": f"{M}/RunStrafeLeft45Loop", "FR": f"{M}/RunStrafeRight45Loop", "BL": f"{M}/RunStrafeLeft135Loop", "BR": f"{M}/RunStrafeRight135Loop"},
        "Sprint": {"F": f"{M}/SprintFwdLoop1"},
    },
    "OpenWorldLocomotion": {"Idle": {"F": f"{O}/IdleGround_Anim"}, "Walk": owl("Walk"), "Run": owl("Run"),
                            "Sprint": {"F": f"{O}/Run/Sprint_Anim"}},
    "MCO_Mocap_Basics": {"Idle": {"F": "MOB1_Stand_Relaxed_Idle_v2_IPC"}, "Walk": {"F": "MOB1_Walk_F_IPC"},
                         "Jog": {"F": "MOB1_Jog_F_IPC"}, "Run": {"F": "MOB1_Run_F_IPC"}},
    "OpenWorldAnimset": {"Idle": {"F": f"{A}/Idles/Anim_Idle"}, "Walk": {"F": f"{A}/Walk/Anim_WalkFwd"},
                         "Jog": {"F": f"{A}/Jog/Anim_Jog"}, "Sprint": {"F": f"{A}/Sprint/Anim_Sprint"}},
}
# Test-Blend-Spaces GASP (13.10.): Tempo je Gangart = gemessener Wurzelweg der Vorwärts-Animation
PAKETE["GASP_Bewegung"] = {"Idle": {"F": "M_Neutral_Stand_Idle_Loop"}, "Walk": gasp("Walk"), "Run": gasp("Run"),
                           "Sprint": {"F": "M_Neutral_Sprint_Loop_F", "FL": "M_Neutral_Sprint_Loop_FL", "FR": "M_Neutral_Sprint_Loop_FR"}}
PAKETE["GASP_Schleichen"] = {"Idle": {"F": "M_Neutral_Crouch_Idle_Loop"}, "Crouch": gasp("Crouch")}
MESSEN = {"GASP_Bewegung", "GASP_Schleichen"}
if len(__import__("sys").argv) > 1:
    PAKETE = {k: v for k, v in PAKETE.items() if k in __import__("sys").argv[1:]}
ORDNER = {"GASP": G, "GASP_Bewegung": G, "GASP_Schleichen": G, "MCO_Mocap_Basics": C}

ar = unreal.AssetRegistryHelpers.get_asset_registry()
eal = unreal.EditorAssetLibrary
aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)


def finde(name, ordner):
    if name.startswith("/Game/"):
        return unreal.load_asset(name)
    for d in ar.get_assets_by_path(ordner, recursive=True):
        if str(d.asset_name) == name and str(d.asset_class_path.asset_name) == "AnimSequence":
            return d.get_asset()
    return None


def tempo(seq):
    # cm/s aus dem Wurzelweg (Rohdaten, Force Root Lock wirkt hier nicht)
    return wurzelweg(seq) / unreal.AnimationLibrary.get_sequence_length(seq)


def wurzelweg(seq):
    t = unreal.AnimationLibrary.get_sequence_length(seq)
    a = unreal.AnimationLibrary.get_bone_pose_for_time(seq, "root", 0.0, False).translation
    b = unreal.AnimationLibrary.get_bone_pose_for_time(seq, "root", t, False).translation
    return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5


bericht = []
for paket, art in PAKETE.items():
    proben = []   # (seq, grad, tempo)
    tp = dict(TEMPO)
    if paket in MESSEN:
        for gang, richtungen in art.items():
            f = finde(richtungen["F"], ORDNER[paket]) if gang != "Idle" else None
            if f and tempo(f) > 20:   # sonst Nennwert behalten
                tp[gang] = round(tempo(f))
        bericht.append(f"{paket} Tempo {tp}")
    for gang, richtungen in art.items():
        for r, name in richtungen.items():
            s = finde(name, ORDNER.get(paket, "/Game"))
            if not s:
                bericht.append(f"{paket}: fehlt {name}")
                continue
            proben.append((s, GRAD[r], tp[gang]))
            if r == "B":
                proben.append((s, -180, tp[gang]))
    # Stehen über die ganze Richtungsbreite
    idle = [p for p in proben if p[2] == 0]
    if idle:
        proben = [p for p in proben if p[2] != 0] + [(idle[0][0], g, 0) for g in (-180, -90, 0, 90, 180)]
    proben = [p for p in proben if p[0]]
    if not proben:
        bericht.append(f"{paket}: keine Proben")
        continue

    gelockt = 0
    for s in {p[0].get_path_name(): p[0] for p in proben if p[2] > 0}.values():
        if wurzelweg(s) > 5 and not s.get_editor_property("force_root_lock"):
            s.set_editor_property("force_root_lock", True)
            eal.save_loaded_asset(s, only_if_is_dirty=False)
            gelockt += 1

    sk = proben[0][0].get_editor_property("skeleton")
    pfad = f"{ZIEL}/BS_Vergleich_{paket}"
    bs = unreal.load_asset(pfad)
    if not bs:
        f = unreal.BlendSpaceFactoryNew()
        f.set_editor_property("target_skeleton", sk)
        bs = unreal.AssetToolsHelpers.get_asset_tools().create_asset(f"BS_Vergleich_{paket}", ZIEL, unreal.BlendSpace, f)
    ps = list(bs.get_editor_property("blend_parameters"))
    hoch = float(max(650, max(p[2] for p in proben) + 50)) if paket not in MESSEN else float(-(-max(p[2] for p in proben) * 1.1 // 50) * 50)
    for i, (n, lo, hi, g) in enumerate((("Richtung", -180.0, 180.0, 8), ("Tempo", 0.0, hoch, int(hoch // 50)))):
        ps[i].set_editor_property("display_name", n)
        ps[i].set_editor_property("min", lo)
        ps[i].set_editor_property("max", hi)
        ps[i].set_editor_property("grid_num", g)
    bs.set_editor_property("blend_parameters", ps)
    smp = []
    for s, g, t in proben:
        b = unreal.BlendSample()
        b.set_editor_property("animation", s)
        b.set_editor_property("sample_value", unreal.Vector(g, t, 0.0))
        b.set_editor_property("rate_scale", 1.0)
        smp.append(b)
    bs.set_editor_property("sample_data", smp)
    bs.modify()
    # Raster-Tabelle rechnet nur der Blend-Space-Editor neu (Python-Falle 12.10.)
    aes.open_editor_for_assets([bs])
    eal.save_loaded_asset(bs, only_if_is_dirty=False)
    aes.close_all_editors_for_asset(bs)
    bericht.append(f"{paket}: {len(smp)} Proben, Skelett {sk.get_name()}, Root Lock neu {gelockt}")

unreal.log_warning(TAG + " " + " | ".join(bericht))
