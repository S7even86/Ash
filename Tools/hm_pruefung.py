# Prüfskript Hauptmenü-Umbau: ein Fall je Abschnitt, mit Bildern (Plan docs/superpowers/plans/2026-11-10-hauptmenue-umbau.md).
# Aufruf: python -I Tools/ue_remote.py "G:/Game/Tools/hm_pruefung.py <fall>" --project Ash --timeout 300
# Fälle: basis | (weitere folgen mit den Aufgaben)
import sys
import unreal

FALL = sys.argv[1] if len(sys.argv) > 1 else "basis"
TAG = "HM-PRUEFUNG"
ST_ID = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
ergebnis = []


def pruef(name, ok, detail=""):
    ergebnis.append(bool(ok))
    print(TAG, "OK " if ok else "FEHLER", name, detail)


if FALL == "basis":
    sys.path.insert(0, "G:/Game/Tools")
    import hm_texte
    fehlt = [k for k, _, _ in hm_texte.HM_TEXTE if not unreal.StringTableLibrary.is_registered_table_entry(ST_ID, k)]
    pruef("alle hm.*-Schlüssel in ST_AshUI", not fehlt, f"{len(hm_texte.HM_TEXTE)} Schlüssel, fehlen: {fehlt}")
    import csv
    csv_keys = {z["Key"] for z in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_st_texte.csv", encoding="utf-8"))}
    st_keys = {str(k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
    pruef("keine alte Zeile fehlt (CSV = ST)", csv_keys == st_keys, f"CSV {len(csv_keys)}, ST {len(st_keys)}, nur CSV {len(csv_keys - st_keys)}, nur ST {len(st_keys - csv_keys)}")
    W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten").generated_class())
    welten = cdo.call_method("Welten", (W, ))
    pruef("Welten() liefert zwei Einträge", len(str(welten).split("~")) == 2, str(welten)[:120])
    pruef("Charaktere() liefert zwei Einträge", len(str(cdo.call_method("Charaktere", (W, ))).split("~")) == 2)
    pruef("Sicherungen() liefert vier Einträge", len(str(cdo.call_method("Sicherungen", (W, "W1",))).split("~")) == 4)
    pruef("AktuellerCharakter() = Runa", str(cdo.call_method("AktuellerCharakter", (W, ))) == "Runa", str(cdo.call_method("AktuellerCharakter", (W, ))))
    pruef("WeltEinzelheiten(W2) = Greywater", "Greywater" in str(cdo.call_method("WeltEinzelheiten", (W, "W2",))))
    t = cdo.call_method("Fmt", (W, "hm.w.enter_as", "Runa", "", "", ""))
    pruef("Fmt ersetzt {0}", str(t) == "Enter as Runa", str(t))
    t2 = cdo.call_method("Fmt", (W, "hm.c.warn", "20 Wood, 6 Bread", "Ashen Vale", "", ""))
    pruef("Fmt ersetzt {0} und {1}", "20 Wood, 6 Bread will not come" in str(t2) and "stay in Ashen Vale" in str(t2), str(t2)[:90])

def baum_namen(bp):
    unreal.load_asset(bp)
    name = bp.rsplit("/", 1)[1]
    wt = unreal.find_object(None, f"{bp}.{name}:WidgetTree")
    return [w.get_name() for w in unreal.ObjectIterator(unreal.Widget) if w.get_outer() == wt]


def rects_aus_log(links, rechts, n=4):
    """Die letzten n Paare 'HM-PLAY rect <links>' / '<rechts>' aus Ash.log: (x, y, b, h) je Rahmen."""
    import re
    muster = re.compile(r"HM-PLAY rect (\w+) = .*?x: ([\d.-]+), y: ([\d.-]+).*?x: ([\d.-]+), y: ([\d.-]+)")
    out = {links: [], rechts: []}
    for z in open("H:/ASH/Saved/Logs/Ash.log", encoding="utf-8", errors="ignore"):
        m = muster.search(z)
        if m and m.group(1) in out:
            out[m.group(1)].append(tuple(float(m.group(i)) for i in (2, 3, 4, 5)))
    return out[links][-n:], out[rechts][-n:]


if FALL == "worlds":
    P = "/Game/Ash/UI/Menus/WBP_AshWorlds"
    namen = baum_namen(P)
    pruef("keine Widgets mit 'Taste' im Namen", not [n for n in namen if "Taste" in n], str([n for n in namen if "Taste" in n]))
    pruef("Rahmen in der 16:9-Mitte", "Mitte169" in namen and "ListeRahmen" in namen and "DetailRahmen" in namen)
    pruef("keine Reiter (Ring, Q/E, Speichern-Grund)", not [n for n in namen if n in ("Ring", "RingQ", "RingE", "SpeichernGrund", "ReiterLaden")])
    for b in ("KnopfEnter", "KnopfZurueck", "KnopfSicherungen", "KnopfEinst", "KnopfNeu"):
        btn = unreal.find_object(None, f"{P}.WBP_AshWorlds:WidgetTree.{b}")
        pruef(f"{b} nicht fokussierbar", btn is not None and not btn.get_editor_property("is_focusable"))
    l, r = rects_aus_log("ListeRahmen", "DetailRahmen", 4)
    pruef("Rahmen-Lagen aus den vier Bildgrößen gelesen", len(l) == 4 and len(r) == 4, f"{len(l)}/{len(r)}")
    for (x, y, b, h), (x2, y2, b2, h2), breite in zip(l, r, (1280, 1920, 2560, 3440)):
        pruef(f"Breite {breite}: linker Rahmen endet vor dem rechten", x + b < x2, f"links endet {x + b:.0f}, rechts beginnt {x2:.0f}")

def _log_ab_start():
    zz = open("H:/ASH/Saved/Logs/Ash.log", encoding="utf-8", errors="ignore").read().splitlines()
    i = max((k for k, x in enumerate(zz) if "HM-PLAY gestartet" in x), default=0)
    zz = zz[i:]
    j = next((k for k, x in enumerate(zz) if "HM-PLAY PASSED" in x or "HM-PLAY FAILED" in x), len(zz) - 1)
    return zz[:j + 1]


def play_zeilen():
    """HM-PLAY-Zeilen des letzten Laufs aus Ash.log (ab dem letzten 'HM-PLAY gestartet')."""
    z = [x for x in open("H:/ASH/Saved/Logs/Ash.log", encoding="utf-8", errors="ignore") if "HM-PLAY" in x or "Blueprint Runtime Error" in x]
    i = max((k for k, x in enumerate(z) if "HM-PLAY gestartet" in x), default=0)
    z = z[i:]
    j = next((k for k, x in enumerate(z) if "HM-PLAY PASSED" in x or "HM-PLAY FAILED" in x), len(z) - 1)
    return [x.split("LogPython: ")[-1].strip() for x in z[:j + 1]]


if FALL == "neuewelt":
    z = play_zeilen()
    felder = lambda name: [x.split(" = ", 1)[1] if " = " in x else "" for x in z if x.startswith(f"HM-PLAY {name} =")]
    f = felder("Fehler")
    pruef("leerer Name: Fehler E; vergebener Name: D; frischer Name: leer", f[:3] == ["E", "D", ""], str(f[:3]))
    r = felder("Reise")
    pruef("‹ › wechselt im Kreis (1 > 2 > 1 > 0), Standard 1", r[:4] == ["1", "2", "1", "0"], str(r[:4]))
    pruef("Welt-Datei enthält die gewählte Stufe (0)", any("slot SAVE_" in x and "Reise=0" in x and "SAV_ServerData_C" in x for x in z))
    pruef("nach Anlegen steht die Welt in Worlds (Recs)", any(x.startswith("HM-PLAY Recs") and "Mistral Vale" in x for x in z))
    pruef("Seite schließt nach Anlegen", any("SecondaryMenu: ['WBP_AshWorlds_C']" in x for x in z[-12:]))
    pruef("kein Blueprint-Laufzeitfehler", not [x for x in z if "Blueprint Runtime Error" in x], str([x for x in z if "Blueprint Runtime Error" in x][:2]))
    for n in ("neuewelt_leer_1920", "neuewelt_dup_1920", "neuewelt_alles_1920", "neuewelt_wer_1920", "neuewelt_nach_1920", "neuewelt_1280"):
        import os
        pruef(f"Bild {n}", os.path.exists(f"H:/ASH/Saved/qa/hm/{n}.png"))


if FALL == "backups":
    import os
    z = play_zeilen()
    voll = chr(10).join(z)
    pruef("Seite Backups öffnet aus Worlds", "SecondaryMenu: ['WBP_AshWorlds_C', 'WBP_AshBackups_C']" in voll)
    pruef("Zeile 1: Zeitpunkt, Welt · Tag, Charakter in der Sicherung, Verlust", all(t in voll for t in ("DName = Today 15:40", "DZeile = Ashen Vale · Day 12, 9:35", "WCharLabel = Runa in this backup", "WVerlust = Everything after 15:40")))
    pruef("benannte Sicherung wählbar (Before the ruin)", "DName = Before the ruin" in voll)
    pruef("Rückfrage nennt Charakter und Verlust", "FrageText = World and Runa go back to this backup. Everything after 18:20 is lost." in voll)
    pruef("Nein schließt die Rückfrage ohne Aufruf", "vis Rueckfrage = <SlateVisibility.COLLAPSED: 1>" in voll and "SicherungZurueckholen" not in voll)
    pruef("Ja ruft nichts bei Platzhalter-Welt (Log) und schließt die Seite", any("Platzhalter-Sicherung, nichts zurueckgeholt B0" in x for x in _log_ab_start()) and any("SecondaryMenu: ['WBP_AshWorlds_C']" in x for x in z[-4:]))
    pruef("kein Blueprint-Laufzeitfehler", not [x for x in z if "Blueprint Runtime Error" in x])
    for n in ("backups_1920", "backups_1280", "backups_named_1920", "backups_frage_1920", "backups_leer_1920"):
        pruef(f"Bild {n}", os.path.exists(f"H:/ASH/Saved/qa/hm/{n}.png"))


if FALL == "coop":
    import os
    z = play_zeilen()
    voll = chr(10).join(z)
    P = "/Game/Ash/UI/Menus/WBP_AshCoop"
    unreal.load_asset(P)
    pruef("Seite Join Co-op öffnet", "SecondaryMenu: ['WBP_AshCoop_C']" in voll)
    ohne = []
    for n in baum_namen(P):
        if n.endswith("Taste") or n in ("ReiterQ", "ReiterE"):
            w = unreal.find_object(None, f"{P}.WBP_AshCoop:WidgetTree.{n}")
            if w is not None and "COLLAPSED" not in str(w.get_editor_property("visibility")).upper():
                ohne.append(n)
    pruef("kein Tasten-Kästchen sichtbar", not ohne, str(ohne))
    pruef("Regel je Zeile im rechten Fenster: Ausrüstung / Alles", "JW1 = Gear and skills" in voll and "JW1 = Everything" in voll)
    pruef("Ausrüstung: Mitbringen, Bleibt, Knopf nennt den Charakter", all(t in voll for t in ("JW2 = Your gear, level and skills", "JW3Label = Stays in Ashen Vale", "JW3 = 20 Wood, 6 Bread", "KnopfStartText = Join as Runa")))
    warn = "20 Wood, 6 Bread will not come with you. They stay in Ashen Vale. Store them in a chest first if you want them safe."
    pruef("Warnung: rechts als Zusatzinfo und als Rückfrage mit demselben Text", f"JWarn = {warn}" in voll and f"FrageText = {warn}" in voll and "vis Rueckfrage = <SlateVisibility.VISIBLE: 0>" in voll)
    pruef("Back in der Rückfrage schließt ohne Beitritt, Join anyway tritt bei", any("Test-Beitritt zu Kaldur's Reach" in x for x in _log_ab_start()) and voll.count("vis Rueckfrage = <SlateVisibility.COLLAPSED: 1>") >= 3)
    pruef("strenge Regel: Ersatz-Satz, bei Stufe der Welt-Charakter, kein Dialog", "JSatz = You start with a new character in this world." in voll and "JSatz = Your character in this world: Level 3" in voll and "vis JW2Zeile = <SlateVisibility.COLLAPSED: 1>" in voll)
    pruef("Alles reist: nichts bleibt zurück, keine Warnung", "JW3 = Nothing stays behind" in voll and "vis JWarn = <SlateVisibility.COLLAPSED: 1>" in voll)
    pruef("Einladung zeigt den Absender", "JZeile = Invitation from Lena · 3 of 4 players" in voll)
    pruef("leere Liste: Satz zur Auswahl steht da", "JLeer = Pick a world on the left" in voll and "vis JLeer = <SlateVisibility.HIT_TEST_INVISIBLE: 3>" in voll)
    pruef("langer Name bleibt im Fenster (Zeile und Detail gesetzt)", "JName = Averyveryverylongworldname Thirty Chars" in voll)
    pruef("kein Blueprint-Laufzeitfehler", not [x for x in z if "Blueprint Runtime Error" in x], str([x for x in z if "Blueprint Runtime Error" in x][:2]))
    for n in ("coop_1920", "coop_gear_1920", "coop_frage_1920", "coop_welt_1920", "coop_alles_1920", "coop_lang_1280", "coop_leer_1920"):
        pruef(f"Bild {n}", os.path.exists(f"H:/ASH/Saved/qa/hm/{n}.png"))


if FALL == "characters":
    import os, re
    z = play_zeilen()
    voll = chr(10).join(z)
    P = "/Game/Ash/UI/Menus/WBP_AshCharacters"
    namen = baum_namen(P)
    pruef("keine Widgets mit 'Taste' im Namen", not [n for n in namen if "Taste" in n])
    pruef("Seite Characters öffnet aus dem Hauptmenü", "SecondaryMenu: ['WBP_AshCharacters_C']" in voll)
    pruef("echter Charakter aus der Optionen-Datei steht in der Liste", bool(re.search(r"Recs = .*Testa", voll)) and "DName = Testa" in voll)
    pruef("Hauptmenü nennt vor Choose den gewählten echten Charakter", "Spielername = Testa" in voll)
    pruef("Zeile und Einzelheiten (Platzhalter Runa)", all(t in voll for t in ("DName = Runa", "DZeile = Level 7 · 14 h played", "WKoennen = Melee 4 · Survival 3 · Crafting 2", "WTraegt = Iron Sword, Hunter Bow, Leather Armor", "WWelt = Ashen Vale")))
    pruef("zweite Zeile wählbar (Halvar)", "DName = Halvar" in voll)
    pruef("langer Name wird gesetzt", "DName = Averyveryverylongcharactername Thirty" in voll)
    pruef("leere Liste: Satz, Choose gedimmt", "Leer = No character yet." in voll and "vis Leer = <SlateVisibility.HIT_TEST_INVISIBLE: 3>" in voll and "vis KnopfWaehlen = <SlateVisibility.VISIBLE: 0>" in voll)
    sp = [x.split("Spielername =", 1)[1].strip() for x in z if "Spielername =" in x]
    zt = [x.split("E0.ZusatzText =", 1)[1].strip() for x in z if "E0.ZusatzText =" in x]
    pruef("vor jedem Charakter: Name unten rechts leer, Continue ohne Namen (kein Platzhalter Runa)", sp[:1] == [""] and zt[:1] == ["no saved game"] and "Runa ·" not in zt[0], str((sp[:1], zt[:1])))
    pruef("nach Choose (echtes Verhalten, ed43): Name unten rechts Halvar, Continue nennt keinen alten Platzhalter-Satz (Testordner ohne Welt: no saved game)", sp[-1:] == ["Halvar"] and zt[-1:] == ["no saved game"], str((sp[-1:], zt[-1:])))
    i = voll.find("Halvar · Ashen Vale")
    pruef("Seite schließt nach Choose", "SecondaryMenu: []" in voll[voll.find("HmAktion"):i if i > 0 else None])
    pruef("Delete fragt mit dem Namen", "FrageText = Delete Testa? The file is set aside, not erased." in voll)
    md = re.findall(r"datei (\S+) = (\S+)", voll)
    vorher = [x.split("md5=")[1].strip() for x in open("H:/ASH/Saved/Logs/Ash.log", encoding="utf-8", errors="ignore") if "vorher char CHAR_T1_Host md5=" in x][-1:]
    ok_nein = len(md) >= 4 and md[0][1] != "fehlt" and md[1][1] == "fehlt"
    pruef("Nein lässt die Datei liegen (keine _DELETED)", ok_nein, str(md[:2]))
    pruef("Ja: Original weg, CHAR_<Id>_DELETED da und byte-gleich (md5)", len(md) >= 4 and md[2][1] == "fehlt" and md[3][1] != "fehlt" and (not vorher or md[3][1] == vorher[0]), str(md[2:4]) + str(vorher))
    pruef("nach Delete fehlt Testa in der Liste", not re.findall(r"Recs = .*Testa", chr(10).join(z[max(k for k, x in enumerate(z) if "datei CHAR_T1_Host =" in x):])))
    pruef("kein Blueprint-Laufzeitfehler", not [x for x in z if "Blueprint Runtime Error" in x], str([x for x in z if "Blueprint Runtime Error" in x][:2]))
    for n in ("characters_echt_1920", "characters_1920", "characters_zwei_1920", "characters_lang_1280", "characters_leer_1920", "characters_nach_choose_1920", "characters_frage_1920"):
        pruef(f"Bild {n}", os.path.exists(f"H:/ASH/Saved/qa/hm/{n}.png"))


if FALL == "zurueck":   # Aufgabe 9 Schritt 3: Zurück geht überall genau eine Ebene zurück (Plan plan_zurueck.json, Lauf über hm_play.sh)
    z = play_zeilen()
    sek = [x.split("SecondaryMenu: ", 1)[1] for x in z if "SecondaryMenu: " in x]
    pruef("Worlds -> Neue Welt -> zurück -> Worlds -> Backups -> zurück -> Worlds -> zurück -> leer", sek[:6] == ["['WBP_AshWorlds_C']", "['WBP_AshWorlds_C', 'WBP_AshNewWorld_C']", "['WBP_AshWorlds_C']", "['WBP_AshWorlds_C', 'WBP_AshBackups_C']", "['WBP_AshWorlds_C']", "[]"], str(sek[:6]))
    pruef("Characters: Rückfrage zu, Seite bleibt; dann Seite zu", sek[6:9] == ["['WBP_AshCharacters_C']", "['WBP_AshCharacters_C']", "[]"], str(sek[6:9]))
    v = [x.split("Rueckfrage = ", 1)[1] for x in z if "vis Rueckfrage" in x]
    pruef("Rückfrage erst sichtbar, nach Zurück zu", len(v) == 2 and "VISIBLE" in v[0] and "COLLAPSED" in v[1], str(v))
    pruef("Join Co-op: eine Ebene, dann leer", sek[9:11] == ["['WBP_AshCoop_C']", "[]"], str(sek[9:11]))
    a_ = [x.split("anzahl ", 1)[1] for x in z if "anzahl " in x]
    pruef("Lager: Zurück entfernt das Lager, Hauptmenü ist wieder sichtbar", len(a_) == 4 and a_[0].startswith("WBP_AshLager = 1") and a_[1].startswith("WBP_AshMainMenu = 1 vis=<SlateVisibility.COLLAPSED") and a_[2].startswith("WBP_AshLager = 0") and "SELF_HIT_TEST_INVISIBLE" in a_[3], str(a_))
    pruef("kein Blueprint-Laufzeitfehler", not [x for x in z if "Blueprint Runtime Error" in x], str([x for x in z if "Blueprint Runtime Error" in x][:2]))


if FALL == "backups_echt":   # Anschluss 4: Liste aus dem Verzeichnis der Welt-Datei (Plan: mk4 in H:/ASH/Saved/qa/hm, Lauf über hm_play.sh)
    import os
    z = play_zeilen()
    voll = chr(10).join(z)
    recs = [x for x in z if x.startswith("HM-PLAY Recs = [\"B1;")]
    pruef("Liste zeigt drei echte Sicherungen, neueste zuerst (B1, B2, N1)", len(recs) == 1 and recs[0].index("B1;") < recs[0].index("B2;") < recs[0].index("N1;"), str(recs)[:200])
    pruef("Zeitpunkt als Today/Yesterday, benannte mit Namen", "Today " in recs[0] and "Yesterday " in recs[0] and "N1;Before the ruin;" in recs[0], "")
    pruef("Tag je Sicherung aus ihrem eigenen Stand (5, 4, 3)", all(t in recs[0] for t in ("Back Test;5;", "Back Test;4;", "Back Test;3;")))
    pruef("benannt = 1, automatisch = 0", ";0;" in recs[0] and "Before the ruin;Back Test;3;9:30;1;" in recs[0])
    pruef("Zeile 1 im Detail: Welt · Tag, Verlust nach Uhrzeit", "DZeile = Back Test · Day 5, 9:30" in voll and "WVerlust = Everything after " in voll)
    pruef("zweite und dritte Zeile wählbar", "DName = Yesterday " in voll and "DName = Before the ruin" in voll)
    pruef("vor dem Anlegen: leere Liste", "HM-PLAY Recs = []" in voll)
    pruef("kein Blueprint-Laufzeitfehler", not [x for x in z if "Blueprint Runtime Error" in x], str([x for x in z if "Blueprint Runtime Error" in x][:2]))
    pruef("Bild backups_echt_1920", os.path.exists("H:/ASH/Saved/qa/hm/backups_echt_1920.png"))


print(TAG, "Fall", FALL, "ERGEBNIS", sum(ergebnis), "von", len(ergebnis))
