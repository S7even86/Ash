import unreal
o=""
r=unreal.SystemLibrary.get_supported_fullscreen_resolutions() if hasattr(unreal.SystemLibrary,"get_supported_fullscreen_resolutions") else None
o+="roh:"+str(r)+"\n"
for n in dir(unreal.SystemLibrary):
    if "resol" in n.lower(): o+=n+"\n"
for n in dir(unreal.GameUserSettings):
    if "resol" in n.lower(): o+=n+"\n"
try:
    o+="conv:"+str(unreal.GameUserSettings.get_game_user_settings().get_desktop_resolution())+"\n"
    o+="convwin:"+str(unreal.SystemLibrary.get_convenient_windowed_resolutions())+"\n"
except Exception as e: o+=str(e)+"\n"
open(OUT,"w",encoding="utf-8").write(o)
