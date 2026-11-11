"""Ash-Leiste: Lesewerkzeug für die Seitenleiste (Ash.log gruppiert, Wache-Protokoll, offene Punkte, Bilder).
Entwurf: docs/superpowers/specs/2026-11-11-ash-leiste-design.md
Aufruf: <Engine-Python> -I G:/Game/Tools/hooks/ash_leiste.py  -> eine JSON-Zeile
Schreibt nur in ABLAGE (Zwischenstand des Logs, Vorschaubilder)."""
import base64, json, os, re, struct, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import ash_wache as wache  # noqa: E402

STAND = Path(os.environ.get("ASH_LEISTE_STAND", str(HIER.parent.parent / "docs" / "STAND.md")))
BILDER = Path(os.environ.get("ASH_LEISTE_BILDER", "H:/ASH/Saved/Screenshots"))
ABLAGE = Path(os.environ.get("ASH_LEISTE_ABLAGE", "H:/ASH/Saved/ash_leiste"))
VORSCHAU_PS = HIER / "ash_vorschau.ps1"
BREITE = 320
LISTE = 40
ABSCHNITTE = ("Wartet auf S7even", "Fragen für morgens")

LOGZEILE = re.compile(r"^(?:\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):\d+\]\[\s*\d+\])?(\w+): (Error|Warning): (.*)$")
ZAHL = re.compile(r"0x[0-9A-Fa-f]+|\d+(?:\.\d+)?")


def gruppen_einlesen(text, gruppen):
    for zeile in text.splitlines():
        m = LOGZEILE.match(zeile)
        if not m:
            continue
        art = "Fehler" if m.group(8) == "Error" else "Warnung"
        kategorie, rest = m.group(7), m.group(9).strip()
        zeit = datetime(*map(int, m.groups()[:6]), tzinfo=timezone.utc).isoformat() if m.group(1) else None
        schluessel = f"{art}|{kategorie}|{ZAHL.sub('#', rest)}"
        g = gruppen.get(schluessel)
        if g is None:
            gruppen[schluessel] = {"art": art, "kategorie": kategorie, "text": rest[:200], "anzahl": 1,
                                   "erst": zeit, "zuletzt": zeit}
        else:
            g["anzahl"] += 1
            if zeit:
                g["zuletzt"] = zeit
                g["erst"] = g["erst"] or zeit


def log_teil():
    log = wache.aktives_log()
    if log is None:
        return {"fehler": "kein Ash.log gefunden"}
    with open(log, "rb") as f:
        anfang = f.readline(256).decode("utf-8", "replace")  # erste Zeile: enthält die Öffnungszeit des Logs
    groesse = log.stat().st_size
    stand_datei = ABLAGE / "log_stand.json"
    try:
        stand = json.loads(stand_datei.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        stand = None
    kennung = {"datei": str(log), "anfang": anfang}
    if not stand or stand.get("kennung") != kennung or stand.get("gelesen", 0) > groesse:
        stand = {"kennung": kennung, "gelesen": 0, "gruppen": {}}
    with open(log, "rb") as f:
        f.seek(stand["gelesen"])
        neu = f.read(groesse - stand["gelesen"])
    ende = neu.rfind(b"\n") + 1  # nur ganze Zeilen
    gruppen_einlesen(neu[:ende].decode("utf-8", "replace"), stand["gruppen"])
    stand["gelesen"] += ende
    ABLAGE.mkdir(parents=True, exist_ok=True)
    tmp = stand_datei.with_name(f"log_stand.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(stand), encoding="utf-8")
    os.replace(tmp, stand_datei)
    alle = sorted(stand["gruppen"].values(), key=lambda g: g["zuletzt"] or "", reverse=True)
    nur_fehler = [g for g in alle if g["art"] == "Fehler"]
    summe_fehler = sum(g["anzahl"] for g in nur_fehler)
    return {"summe_fehler": summe_fehler, "summe_warnungen": sum(g["anzahl"] for g in alle) - summe_fehler,
            "nur_fehler": nur_fehler[:LISTE], "alle": alle[:LISTE]}


def wache_teil():
    try:
        zeilen = wache.PROTOKOLL.read_text(encoding="utf-8").splitlines()[-20:]
    except OSError:
        return {"eintraege": []}  # noch kein Protokoll ist kein Fehler
    eintraege = []
    for zeile in reversed(zeilen):
        t = zeile.split("\t")
        if len(t) >= 5:
            zeit = datetime.strptime(t[0], "%Y-%m-%d %H:%M:%SZ").replace(tzinfo=timezone.utc).isoformat()
            eintraege.append({"zeit": zeit, "chat": t[1], "was": t[2], "grund": t[3], "befehl": t[4]})
    return {"eintraege": eintraege}


def offen_teil():
    try:
        text = STAND.read_text(encoding="utf-8")
    except OSError as fehler:
        return {"fehler": f"STAND.md nicht lesbar: {fehler}"}
    punkte = {name: [] for name in ABSCHNITTE}
    aktuell = None
    for zeile in text.splitlines():
        if zeile.startswith("## "):
            name = zeile[3:].strip()
            aktuell = name if name in ABSCHNITTE else None
        elif aktuell and zeile.startswith("- "):
            m = re.match(r"- \*\*(.+?)\*\*", zeile)
            punkte[aktuell].append(m.group(1).rstrip(":").strip() if m else zeile[2:82].strip())
    return {"abschnitte": [{"name": n, "punkte": punkte[n]} for n in ABSCHNITTE]}


def png_groesse(pfad):
    with open(pfad, "rb") as f:
        kopf = f.read(24)
    if kopf[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("kein PNG")
    return struct.unpack(">II", kopf[16:24])


def vorschau(pfad, mtime):
    breite, hoehe = png_groesse(pfad)
    ziel = ABLAGE / f"{pfad.stem}_{int(mtime)}.jpg"
    if not ziel.exists():
        ABLAGE.mkdir(parents=True, exist_ok=True)
        subprocess.run(["powershell", "-NoProfile", "-File", str(VORSCHAU_PS), "-Quelle", str(pfad),
                        "-Ziel", str(ziel), "-Breite", str(BREITE)], capture_output=True, timeout=30)
    if not ziel.exists():
        return None
    return {"jpeg": base64.b64encode(ziel.read_bytes()).decode("ascii"), "breite": BREITE,
            "hoehe": max(1, round(hoehe * BREITE / breite))}


def bilder_teil():
    if not BILDER.is_dir():
        return {"fehler": f"kein Bilderordner {BILDER}"}
    dateien = sorted(((p, p.stat().st_mtime) for p in BILDER.rglob("*.png")), key=lambda x: x[1], reverse=True)[:6]
    liste = []
    for pfad, mtime in dateien:
        try:
            v = vorschau(pfad, mtime)
        except Exception:
            v = None
        liste.append({"name": pfad.name, "zeit": datetime.fromtimestamp(mtime, timezone.utc).isoformat(),
                      "pfad": str(pfad), "vorschau": v})
    return {"liste": liste}


def teil(funktion):
    try:
        return funktion()
    except Exception as fehler:
        return {"fehler": f"{type(fehler).__name__}: {fehler}"}


def main():
    print(json.dumps({"log": teil(log_teil), "wache": teil(wache_teil), "offen": teil(offen_teil),
                      "bilder": teil(bilder_teil)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
