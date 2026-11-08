# Aufruf: python -X utf8 Tools/menue_klaenge.py   (Seite: G:/AshLager/Hoerprobe/Menue/index.html, bleibt lokal)
# Menü-Klänge ohne Editor aus .uasset lesen (Funktionen aus Tools/hoerprobe.py), als MP3 nach G:/AshLager/Hoerprobe/Menue
import os, re, sys
src = open("G:/Game/Tools/hoerprobe.py", encoding="utf-8").read()
ende = src.index("\ndef sicher(")
exec(compile(src[:ende], "hoerprobe", "exec"))

ZIEL_M = r"G:\AshLager\Hoerprobe\Menue"
os.makedirs(ZIEL_M, exist_ok=True)
L = r"G:\AshLager\AshLager\Content"
A = r"H:\ASH\Content\Ash\Shared\BaseAssets\Audio\Sounds"
E = r"G:\Unreal Engine\UE_5.8\Engine\Content\VREditor\Sounds\UI"
quellen = []
for d, pre in ((L + r"\UltimateUIMenusSFX\Fantasy_RPG\Wav", "Fantasy"), (L + r"\UltimateUIMenusSFX\Minimal_Modern\Wav", "Minimal"),
               (L + r"\UltimateUIMenusSFX\Horror_Dark\Wav", "Dark")):
    quellen += [(os.path.join(d, f), pre) for f in os.listdir(d)]
for f in ("UI_Access_Denied/UI_Access_Denied_01", "UI_Click/UI_Click_01", "UI_Confirm/UI_Confirm_01", "UI_Interface_Click/UI_Interface_Click_01",
          "UI_Slot_Insert_Click/UI_Slot_Insert_Click_01"):
    quellen.append((L + "/FreeGameSoundsVol1/SFX/" + f + ".uasset", "FGS"))
for f in ("SW_WoodenCrateOpen", "SW_WoodenCrateClose"):
    quellen.append((L + "/AnimatedWoodenCrateV1/Audio/" + f + ".uasset", "Kiste"))
for f in ("Effects/WAV_UI_Click_01", "UI/WAV_UI_Click_02", "UI/WAV_MenuAccept_Stereo", "UI/WAV_MenuBack01_Stereo", "UI/WAV_MenuCursor01_Stereo",
          "UI/WAV_MenuCursor03_Stereo", "UI/WAV_MenuDiscard_Stereo", "UI/WAV_MenuEnter03_Stereo", "UI/WAV_MenuExit_Stereo",
          "Effects/WAV_treasurechest_Open_01", "Weapons/WAV_PistolClick_01"):
    quellen.append((A + "/" + f + ".uasset", "Ash"))
for f in ("Floating_UI_Open", "Floating_UI_Close", "Gizmo_Handle_Clicked", "Invalid_Action", "Selection_Changes", "Flashlight_Switch"):
    quellen.append((E + "/" + f + ".uasset", "Engine"))
for p, pre in quellen:
    if not p.endswith(".uasset"):
        continue
    n = os.path.basename(p)[:-7]
    ziel = os.path.join(ZIEL_M, f"{pre}_{n}.mp3")
    w = wave(p) if os.path.exists(p) else None
    if not w:
        print("LEER", p); continue
    if not os.path.exists(ziel):
        mp3(w, ziel)
    print(f"{pre}_{n}\t{dauer(w):.2f}")
