# Leere Testkarte H:\ASH: eigenes Minikarten-Bild der Insel (S7even 05.11. „ja eigenes bild“). Eine Szenen-Kamera rendert die ganze
# Landschaft senkrecht von oben ohne Perspektive (2016 m), ohne Wolken und Nebel (Show-Flags der Kamera, an UDS ändert sich nichts),
# Bild oben = +X, rechts = +Y. Die Kamera ist nur kurz in der Karte und wird wieder entfernt. Ergebnis: /Game/Ash/World/Maps/T_AshTests_Minimap.
# Aufruf: ue_remote.py G:/Game/Tools/testkarte_neu/n6_minikarte_bild.py --timeout 300
import unreal, os
KARTE = "/Game/Ash/World/Maps/L_AshTests"
ZIEL_ORDNER, ZIEL_NAME = "/Game/Ash/World/Maps", "T_AshTests_Minimap"
PNG = "H:/ASH/Saved/ash_minikarte_roh.png"   # Bodenfarben; n6b_minikarte_malen.py rechnet Wasser und Schatten dazu
FERTIG = "H:/ASH/Saved/ash_minikarte.png"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor() or not w.get_path_name().startswith(KARTE + "."):
    raise RuntimeError(f"ASH-NEU: Play läuft oder falsche Karte ({w.get_path_name()})")
demo = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Assets/Art/UI/Minimap/T_Demo_Minimap")
print("ASH-NEU Demo-Bild", demo.blueprint_get_size_x(), demo.blueprint_get_size_y(), demo.get_editor_property("lod_group"),
      demo.get_editor_property("compression_settings"), demo.get_editor_property("mip_gen_settings"), demo.get_editor_property("srgb"))

RL = unreal.RenderingLibrary
rt = RL.create_render_target2d(w, 2048, 2048, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cam = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 40000), unreal.Rotator(0, -90, 0))
try:
    sc = cam.capture_component2d
    sc.set_editor_property("projection_type", unreal.CameraProjectionMode.ORTHOGRAPHIC)
    sc.set_editor_property("ortho_width", 201600.0)
    sc.set_editor_property("texture_target", rt)
    # Bodenfarbe ohne Licht: das fertige Bild war bei jeder Belichtung fast schwarz (05.11.)
    sc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_BASE_COLOR)
    sc.set_editor_property("capture_every_frame", False)
    flags = []
    # Belichtung bleibt automatisch: feste Belichtung (EV 11) war fast schwarz (05.11.)
    for n in ("VolumetricCloud", "Fog", "VolumetricFog", "Cloud", "AtmosphericFog", "LightShafts", "Bloom"):
        f = unreal.EngineShowFlagsSetting(); f.set_editor_property("show_flag_name", n); f.set_editor_property("enabled", False); flags.append(f)
    sc.set_editor_property("show_flag_settings", flags)
    for _ in range(6): sc.capture_scene()                       # mehrere Läufe: die Belichtung braucht ein paar Bilder zum Einpendeln
    if os.path.exists(PNG): os.remove(PNG)
    RL.export_render_target(w, rt, os.path.dirname(PNG), os.path.basename(PNG))
finally:
    eas.destroy_actor(cam)
import sys
if len(sys.argv) < 2 and not os.path.exists(FERTIG + ".bereit"):
    print("ASH-NEU Rohbild geschrieben", PNG, "- jetzt n6b_minikarte_malen.py, dann dieses Skript noch einmal"); raise SystemExit
os.remove(FERTIG + ".bereit")
PNG = FERTIG
if not os.path.exists(PNG):
    raise RuntimeError("ASH-NEU: Bild nicht geschrieben")
t = unreal.AssetImportTask()
t.filename, t.destination_path, t.destination_name = PNG, ZIEL_ORDNER, ZIEL_NAME
t.automated, t.replace_existing, t.save = True, True, False
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
tex = unreal.load_asset(f"{ZIEL_ORDNER}/{ZIEL_NAME}")
for p in ("lod_group", "compression_settings", "mip_gen_settings", "srgb"):   # wie das Demo-Bild
    tex.set_editor_property(p, demo.get_editor_property(p))
unreal.EditorAssetLibrary.save_asset(tex.get_path_name())
print("ASH-NEU Minikarte", tex.get_path_name(), tex.blueprint_get_size_x(), "Punkte, gespeichert")
