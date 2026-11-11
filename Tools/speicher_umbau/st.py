import unreal
st = unreal.load_asset("/Game/Ash/UI/Localization/ST_AshUI")
print("PROBE st", st.get_name(), [a for a in dir(unreal.StringTableLibrary) if 'string' in a.lower()][:12])
print("PROBE keys", [str(k) for k in unreal.StringTableLibrary.get_key_values(st)][:3] if hasattr(unreal.StringTableLibrary,'get_key_values') else 'nokv')
