"""Ordnung bei den Animationen (S7even 19./20.10. nachts: „Namen passend, Unbenutztes raus“). Rechnet OHNE Editor aus den Inventar-Dateien
(Ash/Saved/anim_ergebnis.json von anim_inventar.py/anim_live.py/anim_rows_cdo.py, erzeugt in der Sitzung Schuss-Kombo) den Plan:
  Ash/Saved/anim_plan.json  = {"umbenennen": [[alt, neu], …], "archiv": [[alt, neu], …], "zeilen_loeschen": [...], "namen": {altname: neuname}}
Namensschema (englisch wie die Sockel, Ash drin, Rolle statt Herkunft):  A_Ash_<Bereich>_<Aktion>_<Zusatz>
  Bereiche: Bow (Essential Bow and Arrow, Zielen/Spannen/Schuss/Kombo/Nahkampf), BowMove (Archer Animset Pro, Bewegung mit Bogen),
  BowMocap (Rest aus Mocap Bow, Ausweichen/Treffer/Sprung), Fist (Fight Animations), Tool (Werkzeuge), Enemy (Jess), Base (Grundbewegung)
  Zusätze: _Crouch, _Upper (Oberkörper-Kopie, vorher _Oben), _Aim, Richtungen F/B/L/R wie gehabt. Blend Spaces/Zielversätze: BS_Ash_…, AO_Ash_…
  Grundbewegung (MH/AS_*, GASP_MH, Retargeted = Motion-Matching-Datenbanken) behält die Quellnamen.
Archiv: /Game/Ash/_Archiv/Animations/<Unterordner wie bisher>; unbenutzte Tabellenzeilen werden gelöscht (Liste im Plan).
Aufruf: python Tools/anim_ordnung.py  (schreibt den Plan und druckt die Zusammenfassung)"""
import json
import re

E = json.load(open("G:/Game/Ash/Saved/anim_ergebnis.json", encoding="utf-8"))
ROOT = "/Game/Ash/Characters/Animations/"
ARCHIV = "/Game/Ash/_Archiv/Animations/"

DIR = {"FC": "C", "FU": "U", "FD": "D", "LC": "L", "LU": "LU", "LD": "LD", "RC": "R", "RU": "RU", "RD": "RD"}


def essential(n):
    n = n[len("UE5_"):] if n.startswith("UE5_") else n
    oben = n.endswith("_Oben")
    n = n[:-5] if oben else n
    n = n[:-len("_Seq_MH")] if n.endswith("_Seq_MH") else n
    m = re.match(r"AimOffset_(Aim|Draw)_(Crouch_)?A_(\w\w)$", n)
    if m:
        neu = f"AO_{m.group(1)}_{DIR[m.group(3)]}" + ("_Crouch" if m.group(2) else "")
    else:
        m = re.match(r"(Aim|Draw)_(Crouch_)?([AC])_(Begin|Loop)$", n)
        if m:
            akt = {"Aim": "Aim", "Draw": "Draw"}[m.group(1)] if m.group(3) == "A" else "HipDraw"
            neu = f"{akt}_{m.group(4)}" + ("_Crouch" if m.group(2) else "")
        elif re.match(r"Release_(Crouch_)?[AC]$", n):
            neu = ("HipShoot" if n.endswith("_C") else "Shoot") + ("_Crouch" if "Crouch" in n else "")
        elif n.startswith("Reload_"):
            neu = "Reload" + ("_Crouch" if "Crouch" in n else "")
        elif n == "A_Idle":
            neu = "Idle"
        else:
            m = re.match(r"Attack_(\d+)(_RM2)?$", n)
            if not m:
                return None
            nr = int(m.group(1))
            melee = {1: 1, 2: 2, 5: 3, 7: 4, 9: 5}
            combo = {10: 1, 13: 2, 14: 3}
            neu = f"Melee_{melee[nr]}" if nr in melee else (f"Combo_{combo[nr]}" if nr in combo else None)
            if neu is None:
                return None
    return f"A_Ash_Bow_{neu}" + ("_Upper" if oben else "")


FAUST_ZEILEN = {"L1": "Light_1", "L2": "Light_2", "L3": "Light_3", "L4": "Light_4", "H0": "Heavy_0", "H1": "Heavy_1", "H2": "Heavy_2", "H3": "Heavy_3",
                "Lauf": "Run", "Konter": "Counter", "BlockTreffer": "BlockHit", "Drehen_L45": "Turn_L45", "Drehen_R45": "Turn_R45",
                "Drehen_L90": "Turn_L90", "Drehen_R90": "Turn_R90", "Drehen_180": "Turn_180"}


def faust(e):
    n = e["name"]
    if n == "BS_AshFaust_Kampf":
        return "BS_Ash_Fist_Combat"
    oben = n.endswith("_Oben")
    rows = [r for r in e["zeilen"] if r.startswith("Faust_")]
    rows = [r for r in rows if r.endswith("_Oben") == oben]
    if rows:
        k = rows[0][len("Faust_"):]
        k = k[:-5] if k.endswith("_Oben") else k
        if k in FAUST_ZEILEN:
            return f"A_Ash_Fist_{FAUST_ZEILEN[k]}" + ("_Upper" if oben else "")
    m = re.match(r"A_(Move|Run)_([FBLR]+(?:_[LR])?)_MH$", n)
    if m:
        return f"A_Ash_Fist_{m.group(1)}_{m.group(2)}"
    return {"A_Block_Idle_MH": "A_Ash_Fist_Block_Idle", "A_Idle_Active_MH": "A_Ash_Fist_Idle", "A_Idle_Active_Aufrecht_MH": "A_Ash_Fist_Idle_Upright"}.get(n)


WERKZEUG = {"Werkzeug_Beil_Hoch1": "Axe_High_1", "Werkzeug_Beil_Hoch2": "Axe_High_2", "Werkzeug_Beil_Tief": "Axe_Low", "Werkzeug_Beil_Geduckt": "Axe_Crouch",
            "Werkzeug_Messer_Stich": "Knife_Stab", "Werkzeug_Messer_Geduckt": "Knife_Crouch", "Werkzeug_Hacke_Hoch1": "Pickaxe_High_1",
            "Werkzeug_Hacke_Hoch2": "Pickaxe_High_2", "Werkzeug_Hacke_Tief": "Pickaxe_Low", "Werkzeug_Hacke_Geduckt": "Pickaxe_Crouch",
            "Werkzeug_Hacke_Halten_Loop": "Pickaxe_Hold_Loop", "Werkzeug_Hacke_Halten_End": "Pickaxe_Hold_End", "Haeuten": "Skinning",
            "Haeuten_Geduckt": "Skinning_Crouch", "Werkzeug_Beil_Halten_Start": "Axe_Hold_Start", "Werkzeug_Beil_Halten_Loop": "Axe_Hold_Loop",
            "Werkzeug_Beil_Halten_End": "Axe_Hold_End"}


def werkzeug(e):
    for r in e["zeilen"]:
        if r in WERKZEUG:
            return f"A_Ash_Tool_{WERKZEUG[r]}"
    return None


BOGEN_ZEILEN = {"Ash_Bogen_Ausweichen_Cr_B": "Dodge_B_Crouch", "Ash_Bogen_Ausweichen_Cr_L": "Dodge_L_Crouch", "Ash_Bogen_Ausweichen_Cr_R": "Dodge_R_Crouch",
                "Ash_Bogen_Schuss_Hart_Cr": "Shoot_Hard_Crouch", "Ash_Bogen_Schuss_Cr": "Shoot_Crouch", "Ash_Bogen_Schuss_Hart_St": "Shoot_Hard",
                "Ash_Bogen_Schuss_St": "Shoot", "Charge_Release_Bow": "Shoot_ESRPG", "Ash_Bogen_Spannen": "Draw", "Charge_Start_Bow": "Draw_ESRPG",
                "Ash_Bogen_Treffer_St_F2": "Hit_F_2", "Ash_Bogen_Treffer_St_F3": "Hit_F_3", "Ash_Bogen_Treffer_St_F": "Hit_F",
                "Ash_Bogen_Drehen_L90": "Turn_L90", "Ash_Bogen_Sprung_Idle": "Jump_Idle", "Ash_Bogen_Sprung_Run": "Jump_Run", "Ash_Bogen_Sprung_Walk": "Jump_Walk"}
BOGEN_FREI = {"Bow_Cr_HideUp_MH": "Unequip_Crouch", "Bow_Cr_Idle01_MH": "Idle_Crouch", "Bow_Cr_TakeUp_MH": "Equip_Crouch", "Bow_Melee01_MH": "Melee_1",
              "Bow_Melee02_Light_MH": "Melee_2_Light", "Bow_Melee04_Hard_MH": "Melee_4_Hard", "Bow_Melee04_Light_MH": "Melee_4_Light",
              "Bow_Melee05_Hard_MH": "Melee_5_Hard", "Bow_Patrol_Act_Idle01_MH": "Patrol_Idle", "Bow_Sprint_MH": "Sprint", "Bow_St_HideUp_MH": "Unequip",
              "Bow_St_Idle01_MH": "Idle", "Bow_St_TakeUp_MH": "Equip"}


def bogen_mocap(e):
    for r in e["zeilen"]:
        if r in BOGEN_ZEILEN:
            return f"A_Ash_BowMocap_{BOGEN_ZEILEN[r]}"
    if e["name"] in BOGEN_FREI:
        return f"A_Ash_BowMocap_{BOGEN_FREI[e['name']]}"
    return None


def archer(n):
    # Bow_<Rest>_MH / _Ash_MH -> A_Ash_BowMove_<Rest>, Tippfehler der Quelle bereinigt
    m = re.match(r"Bow_(.+?)(_Ash)?_MH$", n)
    if not m:
        return None
    # InPlace bleibt als „IP“ (es gibt beide Fassungen), „_Ash“ (unsere bearbeitete Kopie) wird „_Edit“
    rest = m.group(1).replace("Trun_", "Turn_").replace("Ligjt", "Light").replace("InPlace_", "IP_")
    return f"A_Ash_BowMove_{rest}" + ("_Edit" if m.group(2) else "")


BEWEGUNG = {"AM_AshTod": "AM_Ash_Death", "AO_AshArcher_Cr": "AO_Ash_BowMove_Crouch", "AO_AshArcher_St": "AO_Ash_BowMove_Stand",
            "AO_AshEssential_Aim_Cr": "AO_Ash_Bow_Aim_Crouch", "AO_AshEssential_Aim_St": "AO_Ash_Bow_Aim_Stand", "AO_AshEssential_Draw_Cr": "AO_Ash_Bow_Draw_Crouch",
            "AO_AshEssential_Draw_St": "AO_Ash_Bow_Draw_Stand", "BS1D_AshGASP_Neigung": "BS1D_Ash_Base_Lean", "BS_AshArcher_Cr": "BS_Ash_BowMove_Crouch",
            "BS_AshArcher_CrZiel": "BS_Ash_BowMove_Crouch_Aim", "BS_AshArcher_St": "BS_Ash_BowMove_Stand", "BS_AshArcher_StZiel": "BS_Ash_BowMove_Stand_Aim",
            "BS_AshDucken_1H": "BS_Ash_Base_Crouch_1H", "BS_AshDucken_2H": "BS_Ash_Base_Crouch_2H", "BS_AshDucken_BH": "BS_Ash_Base_Crouch_BH",
            "BS_AshGASP_Bewegung": "BS_Ash_Base_Move", "BS_AshGASP_Schleichen": "BS_Ash_Base_Sneak",
            "AO_AshArcher_StZiel": "AO_Ash_BowMove_Stand_Aim", "AO_AshArcher_CrZiel": "AO_Ash_BowMove_Crouch_Aim", "BS_AshBogen_St": "BS_Ash_BowMocap_Stand",
            "BS_AshBogen_Cr": "BS_Ash_BowMocap_Crouch", "BS_AshBogen_Patrouille": "BS_Ash_BowMocap_Patrol", "AO_AshBogen_Cr": "AO_Ash_BowMocap_Crouch",
            "AO_AshBogen_St": "AO_Ash_BowMocap_Stand"}


def jess(n):
    m = re.match(r"(AM_|)AS_(\dH|BH)_Enemy_(Execution_)?(\d+)_Seq_Jess$", n) or re.match(r"(AM_)AS_(\dH|BH)_Enemy_(Execution_)?(\d+)_Jess$", n)
    if m:
        return ("AM_Ash" if m.group(1) else "A_Ash") + f"_Enemy_{'Execution' if m.group(3) else 'Attack'}_{m.group(2)}_{int(m.group(4))}"
    m = re.match(r"AS_BH_(Hurt_Light_F|Stun_Start_01|Stun_Loop_01|Stun_End_01)_Seq_Jess$", n)
    if m:
        return "A_Ash_Enemy_" + {"Hurt_Light_F": "Hurt_F", "Stun_Start_01": "Stun_Start", "Stun_Loop_01": "Stun_Loop", "Stun_End_01": "Stun_End"}[m.group(1)]
    return None


plan = {"umbenennen": [], "archiv": [], "namen": {}, "unverändert": [], "offen": []}
for e in E:
    p, n = e["pfad"], e["name"]
    ordner = p[len(ROOT):].rsplit("/", 1)[0] if p.startswith(ROOT) and "/" in p[len(ROOT):] else (p[len(ROOT):] if p.startswith(ROOT) else "Dev")
    if e["status"] in ("unbenutzt", "nur Tabelle (Zeile unbenutzt)"):
        rel = p[len(ROOT):] if p.startswith(ROOT) else "Dev/" + n
        plan["archiv"].append([p, ARCHIV + rel])
        continue
    neu = None
    if ordner == "Bewegung/MH/EssentialBow":
        neu = essential(n)
    elif ordner == "Kampf/Faust":
        neu = faust(e)
    elif ordner == "Werkzeug":
        neu = werkzeug(e)
    elif ordner == "Bewegung/MH/Bogen":
        neu = bogen_mocap(e)
    elif ordner == "Bewegung/MH/Archer":
        neu = archer(n)
    elif ordner == "Bewegung":
        neu = BEWEGUNG.get(n)
    elif ordner == "Bewegung/Jess":
        neu = jess(n)
    if neu is None:
        (plan["unverändert"] if ordner in ("Bewegung/MH", "Bewegung/GASP_MH", "Retargeted") else plan["offen"]).append(p)
        continue
    if neu == n:
        plan["unverändert"].append(p)
        continue
    plan["umbenennen"].append([p, p.rsplit("/", 1)[0] + "/" + neu])
    plan["namen"][n] = neu

# Doppelte neue Namen?
ziele = [z for _, z in plan["umbenennen"]]
dopp = sorted({z for z in ziele if ziele.count(z) > 1})
json.dump(plan, open("G:/Game/Ash/Saved/anim_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("umbenennen", len(plan["umbenennen"]), "| archiv", len(plan["archiv"]), "| unverändert", len(plan["unverändert"]), "| offen", len(plan["offen"]), "| doppelt", len(dopp))
for d in dopp:
    print("  DOPPELT", d, [a for a, z in plan["umbenennen"] if z == d])
for p in plan["offen"]:
    print("  OFFEN", p)
