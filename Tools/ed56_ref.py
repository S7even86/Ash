# ED56: Soll-Werte der Listen aus den VOLLEN Staenden (nur Lesen): je Welt Tag/Uhr/Spielzeit/WerDarf/Stufe/Sicherungen, je Charakter Level/Fertigkeiten/Ausruestung/Spielzeit/Welt.
import json, re, os, unreal
G = unreal.GameplayStatics; SD = "H:/ASH/Saved/qa/hm/ed56_vorlage"
out = {"welten": {}, "chars": {}}
for f in sorted(os.listdir(SD)):
    if not f.endswith(".sav"): continue
    # die Vorlage liegt nicht im SaveGames-Ordner: kurz hineinkopieren waere ein Eingriff; stattdessen den echten Ordner lesen (nur Lesen)
    s = f[:-4]
    if s in ("SAVE_LocalData", "SAVE_Customization", "EnhancedInputUserSettings") or "DELETED" in s: continue
    o = G.load_game_from_slot(s, 0)
    if o is None: continue
    cn = o.get_class().get_name()
    if cn.startswith("SAV_ServerData"):
        out["welten"][s] = {"tag": o.get_editor_property("AshTag"), "uhr": o.get_editor_property("AshUhrzeit"), "sz": o.get_editor_property("AshSpielzeit"), "wer": o.get_editor_property("AshWerDarf"), "stufe": o.get_editor_property("AshReiseStufe"),
                            "zuletzt": o.get_editor_property("AshZuletzt"), "sich": dict(o.get_editor_property("AshSicherungen"))}
    elif cn.startswith("SAV_AshCharacter"):
        pd_ = o.get_editor_property("PlayerData").export_text()
        arm = re.search(r"Armor_12_[0-9A-F]+=\((.*?)\)", pd_)
        out["chars"][s] = {"level": int(re.search(r"Level_16_[0-9A-F]+=(\d+)", pd_).group(1)), "sk": [int(x) for x in re.findall(r"(?:Survivor|Agility|Power)SkillData_\d+_[0-9A-F]+=\(.*?Level_8_[0-9A-F]+=(\d+)", pd_)],
                           "arm": re.findall(r'_[0-9A-F]{32}="?([^",)]*)"?', arm.group(1)) if arm else [], "sz": o.get_editor_property("Spielzeit"), "welt": o.get_editor_property("LetzteWelt")}
json.dump(out, open("H:/ASH/Saved/qa/hm/ed56_ref.json", "w", encoding="utf-8"), indent=1)
print("ED56-REF", len(out["welten"]), len(out["chars"]))
