"""Anims-Lager sichten (headless, nur Asset-Registry, lädt nichts): je Paketordner Animationen, Skelette,
Längen, Montagen, Blend Spaces, Wurzelbewegung. Schreibt J:/Lager/AshLager_Anims/Saved/anim_bestand.json
und je Animation/Montage eine Zeile in anim_namen.json (Pfad, Klasse, Sekunden, Wurzelbewegung, Skelett).
Aufruf: UnrealEditor-Cmd.exe J:/Lager/AshLager_Anims/AshLager_Anims.uproject -run=pythonscript
        -script="G:/Game/Tools/lager_anim_bestand.py" -unattended -nullrhi
"""
import collections
import json
import unreal

reg = unreal.AssetRegistryHelpers.get_asset_registry()
KLASSEN = {"AnimSequence": "anims", "AnimMontage": "montagen", "BlendSpace": "blendspaces", "BlendSpace1D": "blendspaces",
           "Skeleton": "skelette", "SkeletalMesh": "meshes", "AnimBlueprint": "animbps"}
pakete = collections.defaultdict(lambda: collections.defaultdict(int))
skel_je = collections.defaultdict(collections.Counter)
laenge = collections.defaultdict(float)
namen = []
for a in reg.get_assets_by_path("/Game", recursive=True):
    cls = str(a.asset_class_path.asset_name)
    if cls not in KLASSEN:
        continue
    teile = str(a.package_path).split("/")
    pk = teile[2] if len(teile) > 2 else "(Wurzel)"
    pakete[pk][KLASSEN[cls]] += 1
    if cls in ("AnimSequence", "AnimMontage"):
        sk = (a.get_tag_value("Skeleton") or "").split(".")[-1].strip("'\"")
        try:
            sek = float(a.get_tag_value("SequenceLength") or 0)
        except ValueError:
            sek = 0.0
        rm = (a.get_tag_value("bEnableRootMotion") or "").lower() == "true"
        namen.append([f"{a.package_path}/{a.asset_name}", cls, round(sek, 2), rm, sk])
    if cls == "AnimSequence":
        skel_je[pk][sk] += 1
        laenge[pk] += sek
        if rm:
            pakete[pk]["wurzelbewegung"] += 1
erg = {pk: dict(w, minuten=round(laenge[pk] / 60, 1), skelett_der_anims=dict(skel_je[pk].most_common(4)))
       for pk, w in sorted(pakete.items())}
json.dump(erg, open("J:/Lager/AshLager_Anims/Saved/anim_bestand.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(sorted(namen), open("J:/Lager/AshLager_Anims/Saved/anim_namen.json", "w", encoding="utf-8"), ensure_ascii=False)
for pk, w in erg.items():
    unreal.log_warning(f"BESTAND {pk}: {json.dumps(w, ensure_ascii=False)}")
unreal.log_warning(f"BESTAND gesamt Anims {sum(w.get('anims', 0) for w in erg.values())}")
