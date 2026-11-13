# Aufruf: python -X utf8 Tools/menue_klaenge.py   (Seite: J:/Lager/_Sicherung/AshLager_alt/Hoerprobe/Menue/index.html, bleibt lokal: Lizenzware)
# Menü-Klänge ohne Editor aus .uasset lesen (Funktionen aus Tools/hoerprobe.py), gleich laut als MP3 nach J:/Lager/_Sicherung/AshLager_alt/Hoerprobe/Menue,
# Katalog katalog.json (Quelle, Name, Dauer, Rauschverdacht). Vorhandene MP3s werden übersprungen.
import json, os, re, subprocess
src = open("G:/Game/Tools/hoerprobe.py", encoding="utf-8").read()
exec(compile(src[:src.index("\ndef sicher(")], "hoerprobe", "exec"))

ZIEL_M = r"J:/Lager/_Sicherung/AshLager_alt/Hoerprobe/Menue"
L = r"J:/Lager/AshLager_Environment/Content"
E = r"G:\Game\Ash\Content\EasySurvivalRPG\Audio\Sounds"
V = r"C:\ProgramData\Epic\EpicGamesLauncher\VaultCache"
MENUE = re.compile(r"click|klick|button|ui_|menu|hover|select|tab|page|book|paper|parchment|scroll|map|coin|money|gold|cash|purchase|buy|sell|"
                   r"trade|bag|pouch|sack|chest|box|crate|lid|drawer|lock|unlock|key|open|close|equip|pick|drop|item|inventory|loot|"
                   r"error|deny|denied|fail|wrong|invalid|confirm|accept|cancel|back|notif|craft|leather|cloth|rustle|swish|whoosh|swoosh", re.I)
# (Quelle, Ordner, Filter: None = alles)
QUELLEN = [
    ("Altes Ash (UI)", E + r"\UI", None),
    ("Altes Ash (Behälter)", E + r"\Containers", None),
    ("Altes Ash (Handlungen)", E + r"\Interactions", MENUE),
    ("UI Menus: Fantasy RPG", L + r"\UltimateUIMenusSFX\Fantasy_RPG", None),
    ("UI Menus: Minimal Modern", L + r"\UltimateUIMenusSFX\Minimal_Modern", None),
    ("UI Menus: Horror Dark", L + r"\UltimateUIMenusSFX\Horror_Dark", None),
    ("UI Menus: Tactical Military", L + r"\UltimateUIMenusSFX\Tactical_Military", None),
    ("UI Menus: Casual Mobile", L + r"\UltimateUIMenusSFX\Casual_Mobile", None),
    ("UI Menus: Retro Arcade", L + r"\UltimateUIMenusSFX\Retro_Arcade", None),
    ("UI Menus: SciFi Cyberpunk", L + r"\UltimateUIMenusSFX\SciFi_Cyberpunk", None),
    ("RPG Fantasy SFX", L + r"\RPG_Fantasy_SFX", None),
    ("Free Game Sounds", L + r"\FreeGameSoundsVol1", MENUE),
    ("RPG Inventory System", L + r"\RPG_InventorySystem", None),
    ("Moore's RPG Template", L + r"\MRPGT", MENUE),
    ("RPG Lite Edition", L + r"\RPG_Lite_Edition", MENUE),
    ("Medieval Game Environment", L + r"\Vendor\MedievalGameEnvironment\Audio", MENUE),
    ("Medieval Village", L + r"\MedievalVillage", MENUE),
    ("Holzkiste", L + r"\AnimatedWoodenCrateV1\Audio", None),
    ("Ash-Grundpaket", r"H:\ASH\Content\Ash\Shared\BaseAssets\Audio\Sounds\UI", None),
    ("Ash-Grundpaket", r"H:\ASH\Content\Ash\Shared\BaseAssets\Audio\Sounds\Effects", MENUE),
    ("Ultimate Survival Pack (Fab-Cache)", V + r"\Ultimated9feb7647d8eV9\data", MENUE),
    ("Engine", r"G:\Unreal Engine\UE_5.8\Engine\Content\VREditor\Sounds\UI", None),
]


def messen(pfad, filt=""):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", pfad, "-af", filt + "volumedetect", "-f", "null", "-"], capture_output=True)
    m = re.search(rb"mean_volume: ([-\d.]+)", r.stderr); x = re.search(rb"max_volume: ([-\d.]+)", r.stderr)
    return (float(m.group(1)) if m else -99), (float(x.group(1)) if x else -99)


def gleich_laut(roh, ziel):
    """Mittlere Lautstärke auf -20 dB, Spitze höchstens -1 dB."""
    mittel, spitze = messen(roh)
    g = min(-20 - mittel, -1 - spitze)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", roh, "-af", f"volume={g:.1f}dB", "-ac", "2", "-c:a", "libmp3lame", "-q:a", "3", ziel], check=True)


os.makedirs(ZIEL_M, exist_ok=True)
kat, gesehen = [], set()
for quelle, ordner, filt in QUELLEN:
    if not os.path.isdir(ordner):
        print("FEHLT", ordner); continue
    for wurzel, _, dateien in os.walk(ordner):
        for f in sorted(dateien):
            if not f.endswith(".uasset") or f.startswith(("SC_", "Cue_")) or f.endswith("_Cue.uasset"):
                continue
            n = f[:-7]
            pfad = os.path.join(wurzel, f)
            if filt and not filt.search(n) and not filt.search(os.path.basename(wurzel)):
                continue
            schluessel = (quelle.split(":")[0], n)
            if schluessel in gesehen:
                continue
            w = wave(pfad)
            if not w:
                continue
            gesehen.add(schluessel)
            datei = re.sub(r"[^A-Za-z0-9_]+", "_", f"{quelle}_{n}") + ".mp3"
            ziel = os.path.join(ZIEL_M, datei)
            if not os.path.exists(ziel):
                roh = ziel[:-4] + ".wav"
                open(roh, "wb").write(w)
                try:
                    gleich_laut(roh, ziel)
                except Exception as e:
                    print("FEHLER", n, e); continue
                finally:
                    os.remove(roh)
            rausch = messen(ziel, "highpass=f=8000,")[0] > -25
            kat.append({"quelle": quelle, "name": n, "datei": datei, "dauer": round(dauer(w), 2), "rauschen": rausch})
json.dump(kat, open(os.path.join(ZIEL_M, "katalog.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
from collections import Counter
print("GESAMT", len(kat), "Rauschverdacht", sum(k["rauschen"] for k in kat))
for q, c in Counter(k["quelle"] for k in kat).items():
    print(" ", q, c)
