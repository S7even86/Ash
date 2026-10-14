"""Lager (14.10., Kapitel 2 unbewaffneter Kampf): Sichtungs-Karte /Game/Sichtung/L_Sichtung_Faust – Faustkampf-Kandidaten (Schläge, Tritte,
Block, Parade, Kampf-Haltung) je Paket in einer Reihe, nummeriert, alle in Schleife (Simulieren Alt+S = alle laufen).
Liste mit Nummern -> G:/Game/Ash/Saved/faust_sichtung.txt (Nr | Paket | Name | Pfad).
Aufruf: ue_remote.py G:/Game/Tools/lager_faust_karte.py --project AshLager --timeout 600   (Lager offen, kein Play)"""
import re
import unreal

TAG = "ASH-FAUSTKARTE"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play/Simulieren läuft – erst beenden")
MAP = "/Game/Sichtung/L_Sichtung_Faust"
STEP, REIHE = 170.0, 650.0   # cm zwischen Figuren, cm zwischen Paket-Reihen
# Paket -> (Ordner, Ausschluss-Muster); Kandidaten = AnimSequence mit Faustkampf-Wort im Namen
PAKETE = [   # (Reihe, Ordner, Ausschluss-Muster, Pflicht-Muster statt Faustkampf-Wort)
    ("Survival (heute)", "/Game/Vendor/SimpleSurvivalAnimationPack/Animation/Sequence/BH", None, r"Attack|Block|Kick"),
    ("Close Combat", "/Game/Vendor/CloseCombatAnimSet", None, None),
    ("Flexible Combat", "/Game/Vendor/FlexibleCombatSystem", None, None),
    ("Movement Animset Pro", "/Game/MovementAnimsetPro/Animations/InPlace", None, None),
    ("RamsterZ", "/Game/RamsterZ_FreeAnims_Volume1", None, None),
    ("Quaternius", "/Game/Vendor/QuaterniusUAL", r"_RM", None),
    ("Combat Magic", "/Game/CombatMagicAnims", None, None),
    ("Orca", "/Game/Vendor/OrcaGamesFullAnimBundle", None, None),
    # 14.10. dazu (S7even): Platten-Pakete F:/I: (Lizenz ❓, lager-lizenzen.md)
    ("Fight Animations Pack", "/Game/FightAnimations/Animations", None, None),
    ("Hyper Fäuste", "/Game/Hyper/Locomotion/Chars/Mannequin_UE5/Anims/Locomotion", None, r"Fists|Unarmed_Idle_Ready"),
    ("Mixamo", "/Game/Vendor/MixamoKampf", None, r"Punch"),
    ("CMU Boxen (lange Aufnahmen)", "/Game/MocapCMU-InPlace", None, r"^0(02_05|13_1[78]|14_0[123]|15_13|17_10|56_0[3-6])$"),
]
WORT = re.compile(r"punch|fist|jab|hook|uppercut|kick|boxing|unarmed|brawl|block|parry|guard|backfist|evade|attack|charged", re.I)
WEG = re.compile(r"rifle|pistol|gun|sword|shield|spear|axe|bow|2h|1h|dualwield|walk|jog|run|fall|jump|land|dash|trashcan|door|_vic$|ninjacutdown", re.I)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.scan_paths_synchronous(["/Game/FightAnimations", "/Game/Hyper", "/Game/MocapCMU-InPlace", "/Game/Vendor/MixamoKampf"], True)   # frisch kopierte Pakete (14.10.)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mesh_cache = {}


def mesh_for(anim):   # wie sichtung_auswahl.py: Vorschau-Modell des Skeletts, sonst erstes passende Modell
    skel = anim.get_editor_property("skeleton")
    if skel is None:
        return None
    sp = skel.get_path_name()
    if sp not in mesh_cache:
        m = skel.get_skeleton_preview_mesh() if hasattr(skel, "get_skeleton_preview_mesh") else None   # 14.10.: MovementAnimsetPro hat nur die Vorschau (fremdes Skelett)
        if not m:
            flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")], recursive_classes=True)
            m = next((ad.get_asset() for ad in ar.get_assets(flt)
                      if skel.get_name() in str(ad.get_tag_value("Skeleton") or "") and skel.get_outermost().get_name() in str(ad.get_tag_value("Skeleton") or "")), None)
        mesh_cache[sp] = m
    return mesh_cache[sp]


def sign(text, loc, size, label):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, loc, unreal.Rotator(roll=0, pitch=0, yaw=180))
    t.set_actor_label(label)
    t.text_render.set_editor_property("text", text)
    t.text_render.set_editor_property("world_size", size)
    t.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)


# 14.10.: „lager_faust_karte.py Rolle=Nr|Pfad ...“ -> nur diese Auswahl in Rollen-Reihenfolge auf /Game/Sichtung/L_Sichtung_Faust_Vorschlag
import sys
if len(sys.argv) > 1:
    MAP = "/Game/Sichtung/L_Sichtung_Faust_Vorschlag"
    nummern = {l.split(" | ")[0]: l.rstrip().split(" | ")[3] for l in open("G:/Game/Ash/Saved/faust_sichtung.txt", encoding="utf-8") if " | " in l}
    AUSWAHL = []
    for arg in sys.argv[1:]:
        rolle, werte = arg.split("=", 1)
        for j, wert in enumerate(werte.split(",")):
            AUSWAHL.append((rolle if j == 0 else f"{rolle} Alt {j}", nummern.get(wert, wert), wert))
if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Faust_"):
        eas.destroy_actor(a)
nr, zeilen, ohne = 0, [], []
if len(sys.argv) > 1:   # Vorschlag: eine Reihe, Schild = Rolle + Name
    y, vorher = 0.0, None
    for i, (rolle, pfad, wert) in enumerate(AUSWAHL):
        gruppe = rolle.split(" Alt ")[0]
        if vorher is not None:
            y += STEP if gruppe == vorher else STEP * 3   # Lücke zwischen Rollen-Gruppen
        vorher = gruppe
        anim = unreal.load_asset(pfad)
        mesh = mesh_for(anim) if anim else None
        if not mesh:
            ohne.append(pfad)
            continue
        act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=180))
        act.set_actor_label(f"Faust_V_{rolle}")
        comp = act.skeletal_mesh_component
        comp.set_editor_property("skeletal_mesh_asset", mesh)
        comp.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        comp.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_play_rate=1.0))
        sign(f"{rolle}\n{'Nr ' + wert if wert.isdigit() else ''} {pfad.split('/')[-1]}", unreal.Vector(-40, y, 215), 10.0, f"Faust_V_{rolle}_Schild")
        nr += 1
    PAKETE = []

x = 0.0
for paket, ordner, weg, nur in PAKETE:
    def passt(n):
        if nur:
            return re.search(nur, n) is not None and not (WEG.search(n) and "Unarmed_Idle_Ready" not in n)
        return WORT.search(n) is not None and not WEG.search(n) and not (weg and re.search(weg, n))
    kand = sorted({str(d.package_name) for d in ar.get_assets_by_path(ordner, recursive=True)
                   if str(d.asset_class_path.asset_name) == "AnimSequence" and passt(str(d.asset_name))})
    if not kand:
        ohne.append(paket)
        continue
    sign(paket, unreal.Vector(x, -250, 260), 40.0, f"Faust_Paket_{paket}")
    y = 0.0
    for pfad in kand:
        anim = unreal.load_asset(pfad)
        mesh = mesh_for(anim) if anim else None
        if not mesh:
            ohne.append(pfad)
            continue
        nr += 1
        act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(x, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=180))
        act.set_actor_label(f"Faust_{nr}")
        comp = act.skeletal_mesh_component
        comp.set_editor_property("skeletal_mesh_asset", mesh)
        comp.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        comp.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_play_rate=1.0))
        comp.set_editor_property("cast_shadow", False)
        name = pfad.split("/")[-1]
        sign(f"{nr}\n{name}", unreal.Vector(x - 40, y, 215), 9.0, f"Faust_{nr}_Schild")
        zeilen.append(f"{nr} | {paket} | {name} | {pfad}")
        y += STEP
    x += REIHE
floor = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(x / 2, 2000, 0))
floor.set_actor_label("Faust_Boden")
floor.set_actor_scale3d(unreal.Vector(x / 100 + 10, 60, 1))
if not any(a.get_actor_label() == "Faust_Licht" for a in eas.get_all_level_actors()):
    eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-50, yaw=200)).set_actor_label("Faust_Licht")
    eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600)).set_actor_label("Faust_Himmel")
unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(
    unreal.Vector(-700, -400, 300), unreal.Rotator(roll=0, pitch=-10, yaw=30))
unreal.EditorLoadingAndSavingUtils.save_current_level()
if len(sys.argv) <= 1:   # nur die große Karte schreibt die Nummern-Liste (Vorschlag hat sie 14.10. überschrieben)
    open("G:/Game/Ash/Saved/faust_sichtung.txt", "w", encoding="utf-8").write("\n".join(zeilen) + "\n")
print(TAG, MAP, nr, "Figuren; ohne Modell/leer:", ohne)
