# Erzeugt die Play-Plaene ed10a-d (Ash-Figur im Pod, Lager-Ruestung) nach H:/ASH/Saved/qa/hm. Aufruf: python Tools/hm_plan_ed10.py
import json

QA = "H:/ASH/Saved/qa/hm"
CH = "/Game/Ash/UI/Menus/WBP_AshCharacters"
PK = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
BPS = ["/Game/Ash/Core/BP_LobbyPod", "/Game/Ash/Core/Components/BPC_LobbyComponent", "/Game/Ash/UI/Menus/WBP_AshMainMenu", "/Game/Ash/UI/Menus/WBP_AshCharacters",
       "/Game/Ash/UI/Menus/WBP_AshCoop", "/Game/Ash/UI/Menus/WBP_AshLager", "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"]
RU = {"ChestArmor": "Ash_Cloth_Linen_Body", "LegsArmor": "Ash_Cloth_Linen_Legs"}
VOR = [{"art": "char", "slot": "CHAR_T1_Host", "id": "T1", "name": "Testa"}]


def w(s):
    return {"op": "wait", "s": s}


def seite(cls, fn, *args):
    return {"op": "seite", "cls": cls, "fn": fn, "args": list(args)}


def shot(n):
    return {"op": "shot", "name": n}


start = [w(3), {"op": "size", "v": "1920x1080"}, w(3)]
chars = [{"op": "schalter", "v": True}, {"op": "main", "fn": "CharactersAuf"}, w(3), seite(CH, "HmTestOptionen", "T1", "Testa"), w(2), seite(CH, "HmAussehen"), w(7)]
koop = [{"op": "main", "fn": "KoopAuf"}, w(3), seite("/Game/Ash/UI/Menus/WBP_AshCoop", "HmSitzungStart", "Test World", 4, 1), w(8),
        {"op": "paketpod", "name": "Testa", "id": "T9"}, w(6)]
hals = lambda ziel, winkel, name: [{"op": "hals", "ziel": ziel, "pod": 0, "winkel": winkel, "dist": 120, "fov": 40, "dz": 8}, w(3), shot(name), w(3)]
plaene = {
    "a": {"ruestung": RU, "vorher": VOR, "schritte": start + chars + [shot("ed10_aussehen_ganz_1920"), w(3), seite(PK, "FensterGesicht", True), w(4), shot("ed10_aussehen_gesicht_1920"), w(3),
          seite(PK, "FensterVerwerfen"), w(4), seite(CH, "HmNeu"), w(6), seite(PK, "FensterVerwerfen"), w(4), seite(CH, "HmNeu"), w(6),
          shot("ed10_new_character_zweites_oeffnen_1920"), w(3), seite(PK, "FensterVerwerfen"), w(3), {"op": "schalter", "v": False}, {"op": "ende"}]},
    "b": {"ruestung": RU, "schritte": start + koop + [{"op": "podinfo"}, {"op": "animinfo"}, shot("ed10_lager_hemd_1920"), w(3), {"op": "ende"}]},
    "c": {"ruestung": {"ChestArmor": "", "LegsArmor": ""}, "schritte": start + koop + hals("lager", 0, "ed10_hals_lager_ohne_vorn") + hals("lager", 90, "ed10_hals_lager_ohne_seitlich") + [{"op": "ende"}]},
    "d": {"ruestung": {"ChestArmor": "", "LegsArmor": ""}, "vorher": VOR, "schritte": start + chars + hals("editor", 0, "ed10_hals_editor_ohne_vorn") + hals("editor", 90, "ed10_hals_editor_ohne_seitlich") + [{"op": "schalter", "v": False}, {"op": "ende"}]},
}
for k, p in plaene.items():
    p["bps"] = BPS
    p["karte_dirty_ok"] = True
    json.dump(p, open(f"{QA}/plan_ed10{k}.json", "w"), ensure_ascii=False)
    print("ok", k)
