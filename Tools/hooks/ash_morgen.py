"""Ash-Morgen: Nachtbericht und Fragen für die Morgen-Seite sammeln, Antworten in STAND.md übernehmen.
Entwurf: docs/superpowers/specs/2026-11-11-morgen-seite-design.md
Aufrufe: <Engine-Python> -I ash_morgen.py --sammeln
         <Engine-Python> -I ash_morgen.py --uebernehmen <antworten.json>"""
import hashlib, json, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import ash_leiste as leiste  # noqa: E402
import ash_wache as wache  # noqa: E402

REPO = Path(os.environ.get("ASH_MORGEN_REPO", str(HIER.parent.parent)))
STAND = Path(os.environ.get("ASH_MORGEN_STAND", str(REPO / "docs" / "STAND.md")))
ARCHIV = Path(os.environ.get("ASH_MORGEN_ARCHIV", str(REPO / "docs" / "archiv" / "fragen-antworten.md")))
NACHTLOG = Path(os.environ.get("ASH_MORGEN_NACHTLOG", str(REPO / "docs" / "analysis" / "nachtwache-log.md")))
AUTOSAVES = Path(os.environ.get("ASH_MORGEN_AUTOSAVES", "H:/ASH/Saved/Autosaves"))
CHATS = Path(os.environ.get("ASH_MORGEN_CHATS", "H:/ASH/Saved/ash_chats"))
ABSCHNITT = "## Fragen für morgens"
CHAT = re.compile(r"\s*\[Chat: (local_[0-9A-Za-z-]+)\]")
VORLAEUFIG = re.compile(r"[Vv]orläufig\b:?\s*([^.]*\.?)")  # \b: nicht „vorläufigen“
GRUPPE = re.compile(r"^\*\*(.+?)\*\*$")
NEUSTART = re.compile(r"PackageRestoreData_nachtwache_(\d{8})_(\d{6})\.json$")


def kennung(kopfzeile):
    return hashlib.sha1(kopfzeile.strip().encode("utf-8")).hexdigest()[:10]


def fragen_bloecke(zeilen):
    """[(start, ende, gruppe, kopfzeile)] der Fragen im Abschnitt; ende exklusiv; zeilen ohne Zeilenende."""
    bloecke, im, gruppe, i = [], False, "", 0
    while i < len(zeilen):
        z = zeilen[i]
        if z.startswith("## "):
            im = z.strip() == ABSCHNITT
        elif im:
            m = GRUPPE.match(z.strip())
            if m:
                gruppe = m.group(1).strip().rstrip(":")
            elif z.startswith("- "):
                ende = i + 1
                while ende < len(zeilen) and zeilen[ende].startswith((" ", "\t")) and zeilen[ende].strip():
                    ende += 1
                bloecke.append((i, ende, gruppe, z))
                i = ende
                continue
        i += 1
    return bloecke


def frage_aus(zeilen, start, ende, gruppe):
    text = " ".join(z.strip() for z in zeilen[start:ende])[2:].strip()
    c = CHAT.search(text)
    ohne = CHAT.sub("", text).strip()
    m = VORLAEUFIG.search(ohne)
    return {"id": kennung(zeilen[start]), "gruppe": gruppe, "text": ohne,
            "vorlaeufig": m.group(1).strip() if m else "", "chat": c.group(1) if c else ""}


def fenster_ab(jetzt):
    lokal = jetzt.astimezone()
    ab = lokal.replace(hour=23, minute=0, second=0, microsecond=0)
    return ab if lokal.hour >= 23 else ab - timedelta(days=1)


def teil(funktion):
    try:
        return funktion()
    except Exception as fehler:
        return {"fehler": f"{type(fehler).__name__}: {fehler}"}


def bericht(jetzt):
    ab = fenster_ab(jetzt)
    ab_utc = ab.astimezone(timezone.utc)

    def commits():
        r = subprocess.run(["git", "-C", str(REPO), "log", f"--since={ab.isoformat()}", "--format=%h%x09%cI%x09%s", "-n", "50"],
                           capture_output=True, text=True, encoding="utf-8", timeout=30)
        return [dict(zip(("hash", "zeit", "text"), z.split("\t", 2))) for z in r.stdout.splitlines() if z.count("\t") >= 2]

    def neustarts():
        anzahl = 0
        for p in AUTOSAVES.glob("PackageRestoreData_nachtwache_*.json"):
            m = NEUSTART.search(p.name)
            if m and datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S").astimezone() >= ab:
                anzahl += 1
        return anzahl

    def nachtwache_zeilen():
        try:
            return NACHTLOG.read_text(encoding="utf-8").splitlines()[-27:]
        except OSError:
            return []

    def wache_treffer():
        zaehler = {}
        try:
            zeilen = wache.PROTOKOLL.read_text(encoding="utf-8").splitlines()
        except OSError:
            return zaehler
        for zeile in zeilen:
            t = zeile.split("\t")
            if len(t) < 3:
                continue
            try:
                zeit = datetime.strptime(t[0], "%Y-%m-%d %H:%M:%SZ").replace(tzinfo=timezone.utc)
            except ValueError:
                continue
            if zeit >= ab_utc:
                zaehler[t[2]] = zaehler.get(t[2], 0) + 1
        return zaehler

    def chats():
        liste = []
        for p in CHATS.glob("*.json"):
            try:
                h = json.loads(p.read_text(encoding="utf-8"))
                aktualisiert = datetime.fromisoformat(h["aktualisiert"].replace("Z", "+00:00"))
            except (OSError, ValueError, KeyError):
                continue
            if h.get("zustand") != "beendet" or aktualisiert >= ab_utc:
                liste.append({k: h.get(k) for k in ("titel", "zustand", "aktualisiert")})
        return sorted(liste, key=lambda h: h["aktualisiert"], reverse=True)

    def log():
        t = leiste.log_teil()
        return t if "fehler" in t else {"summe_fehler": t["summe_fehler"], "summe_warnungen": t["summe_warnungen"]}

    return {"fenster_ab": ab.isoformat(), "commits": teil(commits), "neustarts": teil(neustarts),
            "nachtwache": teil(nachtwache_zeilen), "wache": teil(wache_treffer), "chats": teil(chats), "log": teil(log)}


def sammeln(jetzt):
    zeilen = STAND.read_text(encoding="utf-8").splitlines()
    fragen = [frage_aus(zeilen, s, e, g) for s, e, g, _ in fragen_bloecke(zeilen)]
    return {"erstellt": jetzt.isoformat(), "bericht": bericht(jetzt), "fragen": fragen}


def uebernehmen(antworten, jetzt):
    mit_ende = STAND.read_bytes().decode("utf-8").splitlines(keepends=True)
    zeilen = [z.rstrip("\r\n") for z in mit_ende]
    bloecke = {kennung(k): (s, e, g) for s, e, g, k in fragen_bloecke(zeilen)}
    weg, ergebnis, archiv = set(), [], []
    datum = jetzt.astimezone().strftime("%d.%m.%Y")
    for a in antworten:
        b = bloecke.get(a["id"])
        if not b:
            ergebnis.append({"id": a["id"], "gefunden": False})
            continue
        s, e, g = b
        f = frage_aus(zeilen, s, e, g)
        if a["wahl"] == "bestaetigt":
            antwort = ("bestätigt (vorläufiger Weg)" if f["vorlaeufig"] else "bestätigt") + (f": {a['text']}" if a.get("text") else "")
        else:
            antwort = f"anders: {a.get('text', '')}"
        weg.update(range(s, e))
        archiv.append(f"- {datum} · {g or 'Allgemein'} · {f['text']} → **{antwort}**\n")
        ergebnis.append({"id": a["id"], "gefunden": True, "chat": f["chat"], "frage": f["text"], "antwort": antwort})
    if weg:
        STAND.write_bytes("".join(z for i, z in enumerate(mit_ende) if i not in weg).encode("utf-8"))
        neu = not ARCHIV.exists()
        ARCHIV.parent.mkdir(parents=True, exist_ok=True)
        with open(ARCHIV, "a", encoding="utf-8", newline="") as datei:
            if neu:
                datei.write("# Beantwortete Fragen für morgens\n\nAntworten von S7even über die Morgen-Seite, neueste unten.\n\n")
            datei.writelines(archiv)
    return ergebnis


def main():
    jetzt = datetime.now(timezone.utc)
    if len(sys.argv) >= 2 and sys.argv[1] == "--sammeln":
        print(json.dumps(sammeln(jetzt)))
        return 0
    if len(sys.argv) >= 3 and sys.argv[1] == "--uebernehmen":
        antworten = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        print(json.dumps(uebernehmen(antworten, jetzt)))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
