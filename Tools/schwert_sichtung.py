"""Schwert-Überarbeitung 23.10.: Filmstreifen der 9CG-Clips (Manny + Paket-Schwert am Knochen weapon_r1) für S7evens Auswahl, ohne Play.
Muster Tools/lager_zieh_karte.py: je Clip eine Reihe aus BILDER Figuren (jede auf ihren Zeitpunkt eingefroren über animation_data),
Wurzelweg herausgerechnet, Paket-Schwert am Sockel weapon_r1Socket; je Reihe ein Foto der Editor-Ansicht (ein Bild pro Takt, auf die Datei
warten). Weit außerhalb der Karte, danach alles wieder entfernt (Karte NICHT speichern). Ausgabe: <Ziel>/<Nr>_<Clip>.png
Aufruf: ue_remote.py "G:/Game/Tools/schwert_sichtung.py <Zielordner> [Clip1,Clip2,…]" --project Ash --timeout 1800   (kein Play, Editor im Vordergrund)"""
import os
import sys
import unreal

TAG = "ASH-SICHT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
ZIEL = (sys.argv[1] if len(sys.argv) > 1 else "G:/Game/Ash/Saved/SchwertSichtung").rstrip("/") + "/"
os.makedirs(ZIEL, exist_ok=True)
V = "/Game/Vendor/SwordAnimations9CG"
Q = f"{V}/Animations/Sequence2"
CLIPS = ["Combo_Attack_01_All", "Combo_Attack_02_All", "Combo_Attack_03_All", "Combo_Attack_04_All", "Combo_Attack_05_All", "Combo_Attack_Wave_05_All",
         "Power_Attack_End", "Combo_Attack_01_04", "Combo_Attack_02_04", "Combo_Attack_03_04", "Combo_Attack_04_04",
         "Idle_Combat", "Idle_Combat_v02", "Block_Start", "Block_Loop", "Parry_L", "Parry_Counter_Attack_L", "Parry_Counter_Attack_R",
         "Run_Attack_01", "Run_Attack_02", "Idle_To_Idle_Combat", "Idle_To_Idle_Combat_v02"]
if len(sys.argv) > 2 and sys.argv[2]:   # eigene Auswahl: Komma-Liste der Clip-Namen (ohne _Seq)
    CLIPS = sys.argv[2].split(",")
BILDER, ABSTAND, REIHE = 10, 150.0, 4000.0
BASIS = unreal.Vector(-200000.0, -200000.0, 0.0)
AL = unreal.AnimationLibrary
eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
pfade = {p.split(".")[0].split("/")[-1]: p.split(".")[0] for p in eal.list_assets(Q, recursive=True, include_folder=False)}
manny = unreal.load_asset(f"{V}/Demo/Mannequins/Character/Meshes/SKM_Manny")
schwert_sm = unreal.load_asset(f"{V}/Demo/Mannequin_UE4/Character/Mesh/Sword")
grau = unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial")
neu = []
boden = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), BASIS + unreal.Vector(0, len(CLIPS) * REIHE / 2, 0), unreal.Rotator(0, 0, 0))
boden.set_actor_scale3d(unreal.Vector(60, len(CLIPS) * REIHE / 100 + 60, 1))
neu.append(boden)
reihen = []
for nr, name in enumerate(CLIPS, 1):
    p = pfade.get(name + "_Seq")
    if not p:
        print(TAG, "fehlt", name)
        continue
    seq = unreal.load_asset(p)
    L = seq.get_play_length()
    y0 = nr * REIHE
    for k in range(BILDER):
        t = L * k / (BILDER - 1)
        root = AL.get_bone_pose_for_time(seq, "root", t, False).translation
        ort = BASIS + unreal.Vector(-root.x, y0 + k * ABSTAND - root.y, 0.0)   # Gier 0: Manny schaut nach +Y; Kamera von -X sieht die rechte Seite
        act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(0, 0, 0))
        c = act.skeletal_mesh_component
        c.set_editor_property("skeletal_mesh_asset", manny)
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=seq, saved_looping=False, saved_playing=False, saved_position=t))
        c.set_editor_property("cast_shadow", False)
        # Schwert von Hand an den Waffen-Knochen (Anhängen an den nicht tickenden Sockel griff nicht): Knochen-Lage zur Zeit t im
        # Komponenten-Raum (mit Wurzel) x Figur
        w = unreal.Transform()
        for bn in reversed(list(AL.find_bone_path_to_root(seq, "weapon_r1"))):
            w = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, bn, t, False), w)
        wl = unreal.MathLibrary.compose_transforms(w, unreal.Transform(ort, unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1)))
        s = eas.spawn_actor_from_object(schwert_sm, wl.translation, wl.rotation.rotator())
        s.static_mesh_component.set_material(0, grau)
        neu += [act, s]
    reihen.append((nr, name, y0, round(L, 2)))
print(TAG, "aufgebaut", len(reihen), "Reihen,", len(neu), "Teile")

st = {"i": 0, "warte": 0}


def aufraeumen():
    for a in neu:
        try:
            eas.destroy_actor(a)
        except Exception:
            pass
    print(TAG, "aufgeräumt", len(neu))


def tick(dt):
    if st["warte"] > 0:
        st["warte"] -= 1
        return
    if st["i"] >= len(reihen):
        unreal.unregister_slate_post_tick_callback(st["h"])
        aufraeumen()
        print(TAG, f"Fotos fertig: {len(reihen)} in {ZIEL}")
        return
    nr, name, y0, L = reihen[st["i"]]
    if not st.get("kamera"):
        mitte = y0 + (BILDER - 1) * ABSTAND / 2
        ues.set_level_viewport_camera_info(BASIS + unreal.Vector(-1150.0, mitte, 115.0), unreal.Rotator(roll=0, pitch=-3, yaw=0))
        st["kamera"], st["warte"] = True, 8
        return
    datei = f"{ZIEL}{nr:02d}_{name}.png"
    if not st.get("auftrag"):
        unreal.AutomationLibrary.take_high_res_screenshot(2000, 520, datei)
        st["auftrag"], st["warte_datei"] = True, 0
        return
    st["warte_datei"] += 1
    if not os.path.exists(datei) and st["warte_datei"] < 600:
        return
    print(TAG, "Foto", nr, name, L)
    st["i"] += 1
    st["kamera"], st["auftrag"], st["warte"] = False, False, 5


st["h"] = unreal.register_slate_post_tick_callback(tick)
