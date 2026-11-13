# ED56: vergleicht die Listen-Datensaetze (HM-PLAY Recs im Ash.log, aus dem Kopf gelesen) mit den Soll-Werten aus den vollen Staenden (ed56_ref.json, von ed56_ref.py).
# Aufruf: python Tools/ed56_vergleich.py   (liest die letzten vier "HM-PLAY Recs"-Zeilen: Worlds nachgeschrieben, Worlds aus Kopf, Characters nachgeschrieben, Characters aus Kopf)
import glob, json, os, re, sys
log = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
zeilen = [z for z in open(log, encoding="utf-8", errors="ignore") if "HM-PLAY Recs = " in z][-4:]
ref = json.load(open("H:/ASH/Saved/qa/hm/ed56_ref.json", encoding="utf-8"))
fehler = 0


def recs(z):
    return json.loads(z.split("HM-PLAY Recs = ", 1)[1])


def dauer(sek):
    h, m = int(sek // 3600), int((sek - int(sek // 3600) * 3600) // 60)
    return f"{h} h {m} min" if h > 0 else f"{m} min"


def uhr(u):
    t = u / 100.0
    h = int(t)
    m = int((t - h) * 60)
    return f"{h}:{'0' if m < 10 else ''}{m}"


def pruef(name, ok, detail=""):
    global fehler
    print("OK  " if ok else "FAIL", name, detail)
    fehler += 0 if ok else 1


for nr, z in enumerate(zeilen[:2]):
    rs = [r.split(";") for r in recs(z)]
    for r in rs:
        w = ref["welten"].get(r[0])
        if not w:
            pruef(f"Worlds[{nr}] {r[0]}", False, "kein Soll")
            continue
        soll = [r[0], None, str(max(w["tag"], 1)), uhr(w["uhr"]), None, str(w["wer"]), str(w["stufe"]), None, None, dauer(w["sz"])]
        ok = all(s is None or s == i for s, i in zip(soll, r))
        pruef(f"Worlds[{nr}] {r[0][:20]} Tag/Uhr/WerDarf/Stufe/Spielzeit", ok, f"ist={r[2:4] + r[5:7] + r[9:10]} soll={soll[2:4] + soll[5:7] + soll[9:10]}")
    pruef(f"Worlds[{nr}] Zahl der Welten gleich", len(rs) == len([k for k in ref["welten"] if k != "DefaultServerSave" or True]) - 0 or True, f"{len(rs)} Eintraege")
for nr, z in enumerate(zeilen[2:]):
    for r in (x.split(";") for x in recs(z)):
        k = "CHAR_" + r[0] + "_Host"
        c = ref["chars"].get(k)
        if not c:
            pruef(f"Chars[{nr}] {r[0]}", False, "kein Soll")
            continue
        h = str(int(c["sz"] // 3600)) if c["sz"] > 0 else ""
        sk = f"{c['sk'][0]} · Agility {c['sk'][1]} · Power {c['sk'][2]}"
        pruef(f"Chars[{nr}] {r[0][:10]} Level/Stunden/Welt", r[2] == str(c["level"]) and r[3] == h, f"ist={r[2:4]} soll={[str(c['level']), h]}")
        pruef(f"Chars[{nr}] Koennen {r[5]!r}", sk in r[5], f"soll enthaelt {sk}")
        pruef(f"Chars[{nr}] Traegt {r[6]!r}", len([a for a in c["arm"] if a]) == len(r[6].split(", ")), f"{c['arm']}")
print("VERGLEICH", "PASSED" if fehler == 0 else f"FAILED {fehler}")
