# Umlaute in der ESRPG-Schrift (Handtest S7even 07.10.: „BESCH▯DIGTES“, „F▯R“): F_ESRPG__RU_EN_ kennt nur Englisch/Russisch.
# Ersatzschrift für fehlende Zeichen (Ä Ö Ü ä ö ü ß „ “ …) = Engine-Schrift Roboto Regular (CompositeFont FallbackTypeface).
# Übergang bis zur eigenen Ash-Schrift (Interface-Paket 13). ESRPG-Änderung, Eintrag docs/esrpg-changes.md.
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/setup_font_fallback.py"
import unreal

f = unreal.load_asset("/Game/EasySurvivalRPG/Textures/Fonts/F_ESRPG__RU_EN__Font")
cf = f.get_editor_property("composite_font")
txt = cf.export_text()
fb = ('FallbackTypeface=(Typeface=(Fonts=((Name="Regular",Font=(FontFaceAsset="/Script/Engine.FontFace'
      "'/Engine/EngineFonts/Faces/RobotoRegular.RobotoRegular'\")))),ScalingFactor=1.000000)")
start = txt.index("FallbackTypeface=")
end = txt.index(",SubTypefaces=")
new = txt[:start] + fb + txt[end:]
cf.import_text(new)
f.modify()
f.set_editor_property("composite_font", cf)
unreal.EditorAssetLibrary.save_loaded_asset(f, only_if_is_dirty=False)
print("ASH-FONT", f.get_editor_property("composite_font").export_text()[start - 20:start + 220])
