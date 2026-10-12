"""Eigene Bewegung (Plan docs/superpowers/plans/2026-10-12-eigene-bewegung-survival-pack.md), Python-Schritte im Ash-Editor.
Aufruf: ue_remote.py "G:/Game/Tools/bewegung_setup.py <teil>" --project Ash   (kein Play)"""
import sys
import unreal
sys.stdout.reconfigure(encoding="utf-8")
TAG = "ASH-BEW"
PART = sys.argv[1] if len(sys.argv) > 1 else ""
V = "/Game/Vendor/SimpleSurvivalAnimationPack"
B = "/Game/Ash/Characters/Animations/Bewegung"
MH = B + "/MH"
eal = unreal.EditorAssetLibrary
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError(f"{TAG}: Play läuft")


def fail(t):
    raise RuntimeError(f"{TAG} FEHLER {t}")


if PART == "vendor_pruefen":
    # 839 Dateien + Demo-Karte; Skelett am neuen Ort, ohne Lager-Verknüpfung
    n = len(eal.list_assets(V, recursive=True, include_folder=False))
    a = unreal.load_asset(V + "/Animation/Sequence/BH/Walk/AS_BH_Walk_F_Seq")
    sk = a.get_editor_property("skeleton") if a else None
    comp = list(sk.get_editor_property("compatible_skeletons")) if sk else None
    print(TAG, "Dateien", n, "Skelett", sk.get_path_name() if sk else None, "kompatibel", comp)
    if n < 839 or not sk or not sk.get_path_name().startswith(V + "/Demo/Characters/Mannequins/Meshes/SK_Mannequin") or comp:
        fail("Paket unvollständig, Skelett falsch oder noch mit dem Lager verknüpft")
    print(TAG, "vendor_pruefen OK")


def component_z(seq, bone, t):
    # Höhe im Komponenten-Raum: lokale Posen von root bis zum Knochen aufmultiplizieren
    xf = unreal.Transform()
    for n in reversed(list(unreal.AnimationLibrary.find_bone_path_to_root(seq, bone))):
        xf = unreal.MathLibrary.compose_transforms(unreal.AnimationLibrary.get_bone_pose_for_time(seq, n, t, False), xf)
    return xf.translation.z


def measure(seq):
    # mittlere Beckenhöhe und tiefster Fußballen über 9 Zeitpunkte
    L = seq.get_play_length()
    ts = [L * i / 8.0 for i in range(9)]
    pel = sum(component_z(seq, "pelvis", t) for t in ts) / len(ts)
    ball = min(min(component_z(seq, "ball_l", t), component_z(seq, "ball_r", t)) for t in ts)
    return pel, ball


if PART == "probe":
    jess = unreal.load_asset("/Game/Ash/Characters/Animations/Retargeted/A_Jess_Idle_MH")
    neu = unreal.load_asset(MH + "/AS_BH_Idle_Seq_MH")
    if not neu:
        fail("AS_BH_Idle_Seq_MH fehlt (erst umrechner + probe_umrechnen)")
    (pj, bj), (pn, bn) = measure(jess), measure(neu)
    print(TAG, f"Becken Jess {pj:.1f} / neu {pn:.1f} cm, tiefster Fußballen Jess {bj:.1f} / neu {bn:.1f} cm")
    if abs(pn - pj) > 6.0 or bn < -2.0 or bn > 6.0:
        fail("Umrechnung: Becken oder Fuß falsch (Gewand/Zehenspitzen-Fehler wie 29.09.)")
    print(TAG, "probe OK")
