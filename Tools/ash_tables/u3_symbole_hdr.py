"""Vergleichsseite: UMPS-Symbole mit HDR-Quelle (PNG-Exporter lehnt sie ab) per ExportTexture2D als .hdr nach H:/ASH/Saved/u3/umps_icons. Nur lesen.
Aufruf nach u3_symbole_export.py: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/u3_symbole_hdr.py --timeout 300"""
import os, unreal
Z = "H:/ASH/Saved/u3/umps_icons"
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
namen = [z.strip() for z in open("H:/ASH/Saved/u3/umps_icons_liste.txt", encoding="utf-8") if z.strip()]
n = 0
for name in namen:
    if os.path.exists(f"{Z}/{name}.png"): continue
    t = unreal.load_asset(f"/Game/Ash/Shared/BaseAssets/Assets/Art/ItemIcons/{name}")
    if isinstance(t, unreal.Texture2D):
        unreal.RenderingLibrary.export_texture2d(w, t, Z, name + ".hdr"); n += os.path.exists(f"{Z}/{name}.hdr")
print("ASH-HDR FERTIG", n)
