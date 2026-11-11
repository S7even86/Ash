"""Lager (13.10.): Sichtungs-Karte /Game/Sichtung/L_Sichtung_Ziehen – je Zieh-/Wegsteck-Animation ein Filmstreifen aus 8 Figuren
(Anfang bis Ende), dazu ein Foto je Reihe nach G:/Game/Ash/Saved/Screenshots/ziehen/<Nr>_<Name>.png. Liste aus
lager_zieh_vermessen.py (Ash/Saved/lager_zieh.txt; ohne Gewehr, ohne RootMotion-/UE4-Doppel).
Lager:  ue_remote.py G:/Game/Tools/lager_zieh_karte.py --project AshLager --timeout 600   (Lager offen, kein Play)"""
import os
import sys
import unreal

TAG = "ASH-ZIEHKARTE"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play/Simulieren läuft – erst beenden")
MAP = "/Game/Sichtung/L_Sichtung_Ziehen"
OUT = "G:/Game/Ash/Saved/Screenshots/ziehen/"
BILDER, ABSTAND, REIHE = 8, 115.0, 1600.0   # Figuren je Streifen, cm zwischen Figuren, cm zwischen Reihen
DREH = 35.0        # Stellknopf: Figuren um so viel nach rechts gedreht -> Kamera sieht schräg auf die linke Hüfte
ar = unreal.AssetRegistryHelpers.get_asset_registry()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
mesh_cache = {}


def mesh_for(anim):   # wie sichtung_auswahl.py
    skel = anim.get_editor_property("skeleton")
    if skel is None:
        return None
    sp = skel.get_path_name()
    if sp not in mesh_cache:
        m = skel.get_preview_mesh() if hasattr(skel, "get_preview_mesh") else None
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


liste = []
for z in open("G:/Game/Ash/Saved/lager_zieh.txt", encoding="utf-8"):
    pfad = z.split(" | ")[0].strip()
    if pfad and "Rifle" not in pfad and "/RootMotion/" not in pfad and "UE4_Skeleton" not in pfad and "Fehler" not in z:
        liste.append((pfad, z.split(" | ")[2].replace("greift zu: ", "") if z.count(" | ") >= 2 else ""))
if unreal.EditorAssetLibrary.does_asset_exist(MAP):
    les.load_level(MAP)
else:
    les.new_level(MAP)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Ziehen_"):
        eas.destroy_actor(a)
breite = len(liste) * REIHE
floor = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, breite / 2, 0))
floor.set_actor_label("Ziehen_Boden")
floor.set_actor_scale3d(unreal.Vector(20, breite / 100 + 20, 1))
eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 800), unreal.Rotator(roll=0, pitch=-45, yaw=30)).set_actor_label("Ziehen_Licht")
eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600)).set_actor_label("Ziehen_Himmel")
reihen, fehlt = [], []
for r, (pfad, ziel) in enumerate(liste):
    anim = unreal.load_asset(pfad)
    mesh = mesh_for(anim) if anim else None
    nr = f"{r + 1:02d}"
    name = pfad.split("/")[-1]
    if not mesh:
        fehlt.append(name)
        continue
    L = anim.get_play_length()
    y0 = r * REIHE
    for k in range(BILDER):
        t = L * k / (BILDER - 1)
        y = y0 + (k - (BILDER - 1) / 2) * ABSTAND
        # Modelle schauen entlang +Y; Gier 90 -> Blick zur Kamera (−X), dann DREH nach rechts
        act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=90.0 + DREH))
        act.set_actor_label(f"Ziehen_{nr}_{k}")
        c = act.skeletal_mesh_component
        c.set_editor_property("skeletal_mesh_asset", mesh)
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=False, saved_playing=False, saved_position=t))
        c.set_editor_property("cast_shadow", False)
        sign(f"{t:.2f} s", unreal.Vector(-70, y, 3), 9.0, f"Ziehen_{nr}_{k}_Zeit")
    # S7even 13.10.: „nicht animiert“ -> links vor jedem Streifen eine Figur in Dauerschleife (läuft auch ohne Play im Editor)
    y = y0 - ((BILDER - 1) / 2 + 1.8) * ABSTAND
    act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=90.0 + DREH))
    act.set_actor_label(f"Ziehen_{nr}_Schleife")
    c = act.skeletal_mesh_component
    c.set_editor_property("skeletal_mesh_asset", mesh)
    c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True, saved_play_rate=1.0))
    c.set_update_animation_in_editor(True)   # Eigenschaft selbst ist nur über die Funktion setzbar
    c.set_editor_property("cast_shadow", False)
    sign("Schleife", unreal.Vector(-70, y, 3), 9.0, f"Ziehen_{nr}_Schleife_Schild")
    paket = pfad.replace("/Game/Vendor/", "").replace("/Game/", "").split("/")[0]
    sign(f"{nr}  {name}   ({paket}, {L:.2f} s)", unreal.Vector(-30, y0, 215), 12.0, f"Ziehen_{nr}_Schild")
    reihen.append((nr, name, y0))
unreal.EditorLoadingAndSavingUtils.save_current_level()
print(f"{TAG} {MAP}: {len(reihen)} Streifen, ohne Modell: {fehlt}")

if "--ohne_fotos" in sys.argv:
    raise SystemExit
# Fotos: je Reihe Kamera davor stellen, ein Bild pro Tick (Aufnahme braucht ein gezeichnetes Bild)
os.makedirs(OUT, exist_ok=True)
st = {"i": 0, "warte": 0}


def tick(dt):
    if st["warte"] > 0:
        st["warte"] -= 1
        return
    if st["i"] >= len(reihen):
        unreal.unregister_slate_post_tick_callback(st["h"])
        print(f"{TAG} Fotos fertig: {len(reihen)} in {OUT}")
        return
    nr, name, y0 = reihen[st["i"]]
    if not st.get("kamera"):   # erst Kamera setzen, ein paar Bilder später aufnehmen
        ues.set_level_viewport_camera_info(unreal.Vector(-560, y0, 120), unreal.Rotator(roll=0, pitch=-6, yaw=0))
        st["kamera"], st["warte"] = True, 3
        return
    datei = f"{OUT}{nr}_{name}.png"
    if not st.get("auftrag"):
        unreal.AutomationLibrary.take_high_res_screenshot(1600, 700, datei)
        st["auftrag"], st["warte_datei"] = True, 0
        return
    # 13.10.: ohne Warten auf die Datei gingen 35 von 40 Aufnahmen verloren (neuer Auftrag ersetzt den alten)
    st["warte_datei"] += 1
    if not os.path.exists(datei) and st["warte_datei"] < 600:
        return
    st["i"] += 1
    st["kamera"], st["auftrag"], st["warte"] = False, False, 5


st["h"] = unreal.register_slate_post_tick_callback(tick)
