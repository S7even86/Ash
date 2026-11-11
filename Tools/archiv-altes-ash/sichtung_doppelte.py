"""Inhaltlich doppelte Animationen JE PAKET finden (S7even 11.10.: „nur doppelt im Sinn von doppelt im Pack“).
Fingerabdruck je Animation: Länge, Bilderzahl, Anzahl Knochenspuren und die Lage der Körperknochen
(Wurzel, Becken, Wirbelsäule, Hals, Kopf, Arme, Beine zu 5 Zeitpunkten; auf 0,1 cm/0,1° gerundet). Gleicher Fingerabdruck im selben Paket = doppelt; die Fassung mit dem kürzesten Namen bleibt.
Headless im Lager: UnrealEditor-Cmd AshLager.uproject -run=pythonscript -script="G:/Game/Tools/sichtung_doppelte.py" -unattended -nullrhi
Liest/schreibt Saved/sichtung_karte.json (Feld "doppelt_inhalt": Nr -> Nr des Originals)."""
import collections
import json
import unreal

TAG = "ASH-DOPPELT"
f = unreal.Paths.project_saved_dir() + "sichtung_karte.json"
d = json.load(open(f, encoding="utf-8"))
AL = unreal.AnimationLibrary


def fingerprint(anim):
    try:
        length = round(anim.get_play_length(), 3)
        frames = AL.get_num_frames(anim)
        tracks = list(AL.get_animation_track_names(anim))
    except Exception:
        return None
    parts = [length, frames, len(tracks)]
    names = sorted(str(t) for t in tracks)
    # echte Körperknochen (11.10.: die ersten 4 nach Alphabet waren bei GASP starre Knöchel-Hilfsknochen -> 2628 Falschtreffer)
    # root: Drehung/Weg der Figur (Reface 90° vs 180°); Wirbelsäule/Hals: Blick-Posen (LookAt_U vs _C) unterscheiden sich nur dort
    BODY = ("root", "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "neck_01", "head", "clavicle_l", "clavicle_r",
            "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "hand_l", "hand_r", "thigh_l", "thigh_r", "calf_l", "calf_r", "foot_l", "foot_r")
    key = [n for n in BODY if n in names]
    if len(key) < 8:   # andere Skelette (Tiere, Bögen, Speer-IK): 16 gleichmäßig verteilte Knochen
        key = names[::max(1, len(names) // 16)][:16]
    for bone in key:
        for t in (0.0, length * 0.25, length * 0.5, length * 0.75, max(length - 0.01, 0.0)):
            try:
                tf = AL.get_bone_pose_for_time(anim, bone, t, False)
                l, r = tf.translation, tf.rotation.rotator()
                parts += [round(l.x, 1), round(l.y, 1), round(l.z, 1), round(r.roll, 1), round(r.pitch, 1), round(r.yaw, 1)]
            except Exception:
                parts.append("x")
    return tuple(parts)


groups = collections.defaultdict(list)
todo = list(d["index"].items())
for i, (k, v) in enumerate(todo):
    a = unreal.load_asset(v["pfad"])
    if not isinstance(a, unreal.AnimSequence):
        continue   # Montagen/Mischräume: kein Spur-Vergleich
    fp = fingerprint(a)
    if fp:
        groups[(v["paket"], fp)].append(int(k))
    if i % 500 == 0:
        unreal.log_warning(f"{TAG} {i}/{len(todo)}")
dup = {}
for (pack, _), nrs in groups.items():
    if len(nrs) < 2:
        continue
    nrs.sort(key=lambda n: (len(d["index"][str(n)]["name"]), d["index"][str(n)]["name"]))
    for n in nrs[1:]:
        dup[str(n)] = nrs[0]
# Namens-Regel wie beim Kartenbau (_RM/_Root): „InPlace“-Fassung neben der Fassung mit Vorwärtsbewegung = Variante, bleibt die normale
import re
names_by_pack = collections.defaultdict(dict)
for k, v in d["index"].items():
    names_by_pack[v["paket"]][v["name"]] = int(k)
for pack, nm in names_by_pack.items():
    for name, k in nm.items():
        base = re.sub(r"_?In_?Place(?=_|$)", "", name, flags=re.I)
        if base != name and base in nm and str(k) not in dup:
            dup[str(k)] = nm[base]
d["doppelt_inhalt"] = dup
json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False)
per = collections.Counter(d["index"][k]["paket"] for k in dup)
unreal.log_warning(f"{TAG} {len(dup)} inhaltlich doppelt: " + ", ".join(f"{p} {n}" for p, n in per.most_common()))
for k, o in list(dup.items())[:25]:
    unreal.log_warning(f"{TAG}   {k} {d['index'][k]['name']}  ==  {o} {d['index'][str(o)]['name']}")
