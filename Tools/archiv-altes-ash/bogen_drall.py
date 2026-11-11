"""Unterarm-Drall der Archer-Animationen ins Handgelenk umverteilen (S7even 18./19.10.: Unterarm „total verdreht“, Ellbogen steht ab;
„Block D machst du alleine – nicht bei allen Anims ist der Arm verdreht“).

Ursache (gemessen 18.10.): schon das Original-Archer-Paket dreht lowerarm_r beim Zielen ~120° um die eigene Achse (MetaHuman-Fassung ~104°);
der Umrechner überträgt das getreu. Fix in den Daten: je Bild wandert die Drehung von lowerarm_r um seine Längsachse ins Handgelenk
(hand_r), die Hand bleibt in Lage und Richtung (Kette: lowerarm' = lowerarm * T(-m), hand' = T(m) * hand, Lage der Hand mitgedreht).
Die MetaHuman-Nachbearbeitung (ABP_Body_PostProcess) verteilt den Handgelenk-Drall dann auf die Unterarm-Drehknochen.
Nur wo verdreht: m = w * a, a = Drall des Unterarms gegen die Ruhelage, w weich von 0 (|a| <= AB) bis 1 (|a| >= VOLL) -> bis 20° bleibt
alles gleich, ab 50° wird ganz auf 0 umverteilt (Versuch 18.10.: Varianten 0/15/30° Restdrall, S7even nahm 0°).
Knochen-Falle (gelöst 18.10.): geschriebene Lagen bekommen beim Abspielen einen festen Versatz je Knochen dazu -> erst schreiben, Versatz
messen, Lage minus Versatz schreiben; danach Lage/Richtung von Hand und Fingern gegen vorher prüfen (Abweichung > 0,1 cm/0,2° -> Fehler,
Animation wird NICHT gespeichert).
Ausgelassen: Zusatz-Animationen (additive, z. B. Ziel-Posen), ungespeicherte (fremde Änderungen), Animationen ohne Drall über AB.
Danach den alten Laufzeit-Knopf (ABP_AshFigur AshDrallArmRot/AshDrallHandRot, 60°) auf 0 – sonst doppelt.

Aufruf (Editor offen, kein Play):
  ue_remote.py "G:/Game/Tools/bogen_drall.py liste"            Drall je Animation (größter Wert), was korrigiert würde
  ue_remote.py "G:/Game/Tools/bogen_drall.py anwenden <Name …>"  nur diese Animationen (Name ohne Pfad)
  ue_remote.py "G:/Game/Tools/bogen_drall.py anwenden alle"      alle aus ORDNER mit Drall über AB
  ue_remote.py "G:/Game/Tools/bogen_drall.py knopf_aus"          Laufzeit-Knopf in ABP_AshFigur auf 0
"""
import math
import sys

import unreal

TAG = "ASH-DRALL"
ORDNER = ("/Game/Ash/Characters/Animations/Bewegung/MH/Archer", "/Game/Ash/Characters/Animations/Bewegung/MH/Bogen")
KOERPER = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
AB, VOLL = 20.0, 50.0
PRUEF = ("lowerarm_r", "hand_r", "index_03_r", "middle_03_r", "thumb_03_r", "upperarm_r", "hand_l", "head")
AL, eal, MM = unreal.AnimationLibrary, unreal.EditorAssetLibrary, unreal.MathLibrary
PART = next((a for a in sys.argv[1:] if not a.endswith(".py")), "liste")
NAMEN = [a for a in sys.argv[1:] if not a.endswith(".py") and a not in (PART,)]
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")


def mul(a, b):
    return (a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
            a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2])


def inv(a):
    return (-a[0], -a[1], -a[2], a[3])


def q(t):
    r = t.rotation
    return (r.x, r.y, r.z, r.w)


def achs_quat(u, grad):
    h = math.radians(grad) / 2
    return (u.x * math.sin(h), u.y * math.sin(h), u.z * math.sin(h), math.cos(h))


def dreh_vec(qq, v):
    r = mul(mul(qq, (v.x, v.y, v.z, 0.0)), inv(qq))
    return unreal.Vector(r[0], r[1], r[2])


def drall(d, u):
    w = math.degrees(2 * math.atan2(d[0] * u.x + d[1] * u.y + d[2] * u.z, d[3]))
    return (w + 180) % 360 - 180


def gewicht(a):
    t = max(0.0, min(1.0, (abs(a) - AB) / (VOLL - AB)))
    return t * t * (3 - 2 * t)


mod = unreal.SkeletonModifier()
mod.set_skeletal_mesh(unreal.load_asset(KOERPER))
REF_LO = q(mod.get_bone_transform("lowerarm_r", False))
U = mod.get_bone_transform("hand_r", False).translation
U = U * (1.0 / U.length())
UNGESPEICHERT = {p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()}


def animationen():
    out = []
    for o in ORDNER:
        for a in sorted(eal.list_assets(o, False, False)):
            pfad = a.split(".")[0]
            ad = eal.find_asset_data(pfad)
            if str(ad.asset_class_path.asset_name) != "AnimSequence":
                continue
            out.append(pfad)
    return out


def messen(seq):
    nf = AL.get_num_frames(seq)
    lo = [AL.get_bone_pose_for_frame(seq, "lowerarm_r", f, False) for f in range(nf + 1)]
    return nf, lo, [drall(mul(inv(REF_LO), q(k)), U) for k in lo]


def cs(seq, bone, f):
    xf = unreal.Transform()
    for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
        xf = MM.compose_transforms(AL.get_bone_pose_for_frame(seq, b, f, False), xf)
    return xf


def anwenden(pfad):
    seq = unreal.load_asset(pfad)
    name = pfad.split("/")[-1]
    if pfad in UNGESPEICHERT:
        return f"{name}: ausgelassen (ungespeichert, fremde Änderung?)"
    if seq.get_editor_property("additive_anim_type") != unreal.AdditiveAnimationType.AAT_NONE:
        return f"{name}: ausgelassen (Zusatz-Animation)"
    nf, lo, dr = messen(seq)
    if max(abs(a) for a in dr) <= AB:
        return f"{name}: nichts zu tun (größter Drall {max(abs(a) for a in dr):.0f}°)"
    ha = [AL.get_bone_pose_for_frame(seq, "hand_r", f, False) for f in range(nf + 1)]
    probe = list(range(0, nf + 1, max(1, nf // 12))) + [nf]
    vorher = {(b, f): cs(seq, b, f) for b in PRUEF for f in probe}
    lo_rot, ha_rot, ha_pos, verlegt = [], [], [], []
    for f in range(nf + 1):
        m = gewicht(dr[f]) * dr[f]
        verlegt.append(m)
        lo_rot.append(unreal.Quat(*mul(q(lo[f]), achs_quat(U, -m))))
        t = achs_quat(U, m)
        ha_rot.append(unreal.Quat(*mul(t, q(ha[f]))))
        ha_pos.append(dreh_vec(t, ha[f].translation))
    lo_pos = [k.translation for k in lo]
    ctrl = seq.get_editor_property("controller")

    def schreiben(lp, hp):
        ctrl.set_bone_track_keys("lowerarm_r", lp, lo_rot, [k.scale3d for k in lo], True)
        ctrl.set_bone_track_keys("hand_r", hp, ha_rot, [k.scale3d for k in ha], True)
        AL.set_bone_compression_settings(seq, AL.get_bone_compression_settings(seq))

    schreiben(lo_pos, ha_pos)
    vers = {"lowerarm_r": AL.get_bone_pose_for_frame(seq, "lowerarm_r", 0, False).translation - lo_pos[0],
            "hand_r": AL.get_bone_pose_for_frame(seq, "hand_r", 0, False).translation - ha_pos[0]}
    schreiben([p - vers["lowerarm_r"] for p in lo_pos], [p - vers["hand_r"] for p in ha_pos])
    wpos, wrot = 0.0, 0.0
    for (b, f), x0 in vorher.items():
        x1 = cs(seq, b, f)
        wpos = max(wpos, (x0.translation - x1.translation).length())
        if b != "lowerarm_r":
            d = mul(inv(q(x0)), q(x1))
            wrot = max(wrot, math.degrees(2 * math.acos(min(1.0, abs(d[3])))))
    _, _, dr2 = messen(seq)
    if wpos > 0.1 or wrot > 0.2:
        # nicht speichern: Paket bleibt ungespeichert (S7even/Claude entscheiden) – Fehler melden
        return f"{name}: FEHLER Lage {wpos:.2f} cm / Richtung {wrot:.2f}° verschoben – NICHT gespeichert"
    ok = eal.save_loaded_asset(seq, only_if_is_dirty=False)
    return f"{name}: Drall größter {max(abs(a) for a in dr):.0f}° -> {max(abs(a) for a in dr2):.0f}°, verlegt bis {max(abs(m) for m in verlegt):.0f}°, Hand/Finger {wpos:.2f} cm / {wrot:.2f}°, gespeichert {ok}"


if PART == "liste":
    zu, gut = [], []
    for pfad in animationen():
        seq = unreal.load_asset(pfad)
        add = seq.get_editor_property("additive_anim_type") != unreal.AdditiveAnimationType.AAT_NONE
        _, _, dr = messen(seq)
        g = max(abs(a) for a in dr)
        (zu if g > AB and not add else gut).append((pfad.split("/")[-1], round(g), "Zusatz" if add else ""))
    print(TAG, "liste: zu korrigieren", len(zu), sorted(zu, key=lambda x: -x[1]))
    print(TAG, "liste: unverändert", len(gut), [n for n, _, _ in gut][:60])

if PART == "anwenden":
    namen = [n for n in NAMEN if not n.startswith("--")]
    ziel = animationen() if namen == ["alle"] else [p for p in animationen() if p.split("/")[-1] in namen]
    von = int(next((n.split("=")[1] for n in NAMEN if n.startswith("--von=")), 0))
    bis = int(next((n.split("=")[1] for n in NAMEN if n.startswith("--bis=")), len(ziel)))
    ziel = ziel[von:bis]   # in Paketen (Speicher, Zeitlimit von ue_remote)
    for pfad in ziel:
        print(TAG, anwenden(pfad))
        unreal.SystemLibrary.collect_garbage()

if PART == "knopf_aus":
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    cdo = unreal.get_default_object(abp.generated_class())
    alt = (cdo.get_editor_property("AshDrallArmRot"), cdo.get_editor_property("AshDrallHandRot"))
    cdo.set_editor_property("AshDrallArmRot", unreal.Rotator(0.0, 0.0, 0.0))
    cdo.set_editor_property("AshDrallHandRot", unreal.Rotator(0.0, 0.0, 0.0))
    abp.modify()
    print(TAG, "knopf_aus: vorher", alt, "gespeichert", eal.save_loaded_asset(abp, only_if_is_dirty=False))
