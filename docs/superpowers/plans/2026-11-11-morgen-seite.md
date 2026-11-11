# Morgen-Seite – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Ziel:** Morgen-Seite (Artifact) mit Nachtbericht und Antwort-Knöpfen; Antworten landen per geplanter Aufgabe in STAND.md, im Archiv und beim fragenden Chat.

**Aufbau:** `Tools/hooks/ash_morgen.py` sammelt (`--sammeln`) und übernimmt (`--uebernehmen`). Die Seite liest Bericht und Fragen aus ihrer Datenbank und schreibt Antworten hinein. Zwei geplante Aufgaben (`ash-morgen` 8:05, `ash-antworten` alle 30 Minuten 8–22:30) verbinden Skript, Datenbank, STAND.md und Chats.

**Technik:** Engine-Python 3.11 (Standardbibliothek), Artifact mit `db`-Fähigkeit (Vertrag 0.2.96), geplante Aufgaben der App, `ArtifactData`, `SendMessage`/`send_message`, `PushNotification`.

**Entwurf:** `docs/superpowers/specs/2026-11-11-morgen-seite-design.md`

## Global Constraints

- Fragenkennung = erste 10 Zeichen von SHA-1 der Kopfzeile (ohne Zeilenende, getrimmt). Folgezeilen = direkt folgende, mit Leerzeichen oder Tab eingerückte, nicht leere Zeilen.
- Vorläufiger Weg = Text nach „Vorläufig“ (mit oder ohne Doppelpunkt) bis zum ersten Punkt einschließlich.
- Chat-Kennung nur aus `[Chat: local_…]`.
- Übernehmen ändert STAND.md nur durch Entfernen der beantworteten Fragezeilen, Zeilenenden bleiben byteweise erhalten. Archiv `docs/archiv/fragen-antworten.md`, Eintrag `- TT.MM.JJJJ · Gruppe · Frage → **Antwort**`.
- Nachtfenster: 23:00 Uhr Ortszeit des Vortags bis jetzt (läuft die Sammlung nach 23 Uhr, ab 23:00 desselben Tags).
- Geplante Aufgaben führen keine Freigabe selbst aus, löschen nichts, pushen nicht. Die Antworten-Aufgabe committet nur STAND.md und das Archiv.
- Texte Deutsch. Git: vor jedem Commit `git fetch` und `git reflog -1`; nur eigene Dateien; Commit endet mit `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

- STAND.md mit CRLF-Zeilenenden → nach dem Übernehmen unverändert bis auf die entfernten Zeilen → Test in Aufgabe 1.
- Eine Frage wurde inzwischen von Hand geändert oder entfernt (Kennung passt nicht) → `gefunden: false`, nichts geändert, Antwort bleibt in der Datenbank sichtbar als „nicht übernommen“ → Test in Aufgabe 1, Verhalten der Aufgabe in Aufgabe 3.
- Seite ohne Anmeldung oder ohne Daten → „Noch kein Bericht“, keine Knöpfe ohne Datenbank → Aufgabe 2.
- Zwei Antworten schnell nacheinander auf dieselbe Frage → die letzte gilt (ein Dokument je Frage) → Aufgabe 2.
- Sammlung, wenn einzelne Quellen fehlen (kein Git, kein Log, kein Autosave-Ordner) → nur dieser Teil meldet `fehler` → Test in Aufgabe 1.

---

### Aufgabe 1: `ash_morgen.py`

**Dateien:**
- Neu: `Tools/hooks/ash_morgen.py`
- Neu: `Tools/hooks/test_ash_morgen.py`

**Schnittstellen:**
- Liefert: `--sammeln` → `{erstellt, bericht: {fenster_ab, commits, neustarts, nachtwache, wache, chats, log}, fragen: [{id, gruppe, text, vorlaeufig, chat}]}`; `--uebernehmen <json>` (Eingabe `[{id, wahl, text}]`) → `[{id, gefunden, chat, frage, antwort}]`.

- [ ] **Schritt 1: Test schreiben**

`Tools/hooks/test_ash_morgen.py`:

```python
"""Selbsttest von ash_morgen. Aufruf: <Engine-Python> -I Tools/hooks/test_ash_morgen.py (nur Temp-Ordner)."""
import json, os, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ash_morgen as am
import ash_wache as w

TMP = Path(tempfile.mkdtemp())
am.REPO = TMP
am.STAND = TMP / "STAND.md"
am.ARCHIV = TMP / "archiv" / "fragen-antworten.md"
am.NACHTLOG = TMP / "nachtwache-log.md"
am.AUTOSAVES = TMP / "Autosaves"
am.CHATS = TMP / "ash_chats"
w.LOGDIR = TMP / "Logs"
w.PROTOKOLL = TMP / "ash_wache.log"
JETZT = datetime(2026, 11, 12, 7, 5, tzinfo=timezone.utc)   # 08:05 Ortszeit

STAND = ("# Stand\r\n## Läuft gerade\r\n- **X:** nicht gemeint\r\n## Fragen für morgens\r\n\r\n"
         "Nachts fragt kein Chat, Einleitung.\r\n\r\n**Allgemein**\r\n"
         "- **Prüf-Team (07.11.):** Dürfen Prüfer ändern? Vorläufig: nur vorschlagen. [Chat: local_abc-123]\r\n\r\n"
         "**U5 Figur (Nacht 09./10.11.)**\r\n"
         "- Frau in U5 oder später? Vorläufig später. Danach mehr.\r\n  Folgezeile mit Details\r\n"
         "- Ohne vorläufigen Weg\r\n## Fertig\r\n- **Alt:** z\r\n")


def test_fragen():
    am.STAND.write_bytes(STAND.encode("utf-8"))
    f = am.sammeln(JETZT)["fragen"]
    assert len(f) == 3
    assert f[0] == {"id": am.kennung("- **Prüf-Team (07.11.):** Dürfen Prüfer ändern? Vorläufig: nur vorschlagen. [Chat: local_abc-123]"),
                    "gruppe": "Allgemein", "text": "**Prüf-Team (07.11.):** Dürfen Prüfer ändern? Vorläufig: nur vorschlagen.",
                    "vorlaeufig": "nur vorschlagen.", "chat": "local_abc-123"}
    assert f[1]["gruppe"] == "U5 Figur (Nacht 09./10.11.)" and f[1]["vorlaeufig"] == "später."
    assert f[1]["text"].endswith("Folgezeile mit Details") and f[1]["chat"] == ""
    assert f[2]["vorlaeufig"] == "" and f[2]["text"] == "Ohne vorläufigen Weg"
    assert am.sammeln(JETZT)["fragen"][0]["id"] == f[0]["id"]   # Kennung stabil


def test_uebernehmen():
    am.STAND.write_bytes(STAND.encode("utf-8"))
    am.ARCHIV.unlink(missing_ok=True)
    f = am.sammeln(JETZT)["fragen"]
    r = am.uebernehmen([{"id": f[0]["id"], "wahl": "bestaetigt", "text": ""},
                        {"id": f[1]["id"], "wahl": "anders", "text": "gleich in U5"},
                        {"id": "gibtsnicht", "wahl": "bestaetigt", "text": ""}], JETZT)
    assert r[0] == {"id": f[0]["id"], "gefunden": True, "chat": "local_abc-123", "frage": f[0]["text"],
                    "antwort": "bestätigt (vorläufiger Weg)"}
    assert r[1]["antwort"] == "anders: gleich in U5" and r[2] == {"id": "gibtsnicht", "gefunden": False}
    erwartet = STAND.replace(
        "- **Prüf-Team (07.11.):** Dürfen Prüfer ändern? Vorläufig: nur vorschlagen. [Chat: local_abc-123]\r\n", "").replace(
        "- Frau in U5 oder später? Vorläufig später. Danach mehr.\r\n  Folgezeile mit Details\r\n", "")
    assert am.STAND.read_bytes() == erwartet.encode("utf-8")
    archiv = am.ARCHIV.read_text(encoding="utf-8")
    assert archiv.startswith("# Beantwortete Fragen für morgens")
    assert "- 12.11.2026 · Allgemein · **Prüf-Team (07.11.):** Dürfen Prüfer ändern? Vorläufig: nur vorschlagen. → **bestätigt (vorläufiger Weg)**" in archiv
    assert "· U5 Figur (Nacht 09./10.11.) · Frau in U5" in archiv and "→ **anders: gleich in U5**" in archiv
    # nichts gefunden -> nichts geändert
    vorher = am.STAND.read_bytes()
    assert am.uebernehmen([{"id": "gibtsnicht", "wahl": "bestaetigt", "text": ""}], JETZT) == [{"id": "gibtsnicht", "gefunden": False}]
    assert am.STAND.read_bytes() == vorher


def test_bericht():
    am.STAND.write_bytes(STAND.encode("utf-8"))
    am.AUTOSAVES.mkdir(parents=True, exist_ok=True)
    (am.AUTOSAVES / "PackageRestoreData_nachtwache_20261112_013000.json").write_text("{}", encoding="utf-8")
    (am.AUTOSAVES / "PackageRestoreData_nachtwache_20261111_120000.json").write_text("{}", encoding="utf-8")
    w.PROTOKOLL.write_text("2026-11-11 23:30:00Z\tA\tWÜRDE SPERREN\tg\t'x'\n2026-11-11 10:00:00Z\tA\tWÜRDE SPERREN\tg\t'x'\n"
                           "2026-11-12 01:00:00Z\tB\tSPERRE GEHOLT\t\t'x'\n", encoding="utf-8")
    am.NACHTLOG.write_text("".join(f"0{i % 10}:00 | WACHE OK | geweckt: - | neu gestartet: -\n" for i in range(30)), encoding="utf-8")
    am.CHATS.mkdir(parents=True, exist_ok=True)
    (am.CHATS / "a.json").write_text(json.dumps({"titel": "Alt", "zustand": "beendet", "aktualisiert": "2026-11-10T10:00:00.000Z"}), encoding="utf-8")
    (am.CHATS / "b.json").write_text(json.dumps({"titel": "Bau", "zustand": "fertig", "aktualisiert": "2026-11-12T05:00:00.000Z"}), encoding="utf-8")
    (am.CHATS / "kaputt.json").write_text("{halb", encoding="utf-8")
    b = am.sammeln(JETZT)["bericht"]
    assert b["fenster_ab"].startswith("2026-11-11T23:00:00")
    assert b["neustarts"] == 1
    assert b["wache"] == {"WÜRDE SPERREN": 1, "SPERRE GEHOLT": 1}
    assert len(b["nachtwache"]) == 27
    assert b["chats"] == [{"titel": "Bau", "zustand": "fertig", "aktualisiert": "2026-11-12T05:00:00.000Z"}]
    assert isinstance(b["commits"], list)        # kein Git im Temp-Ordner: leere Liste
    assert "fehler" in b["log"]                    # kein Ash.log: nur dieser Teil meldet fehler


def test_main():
    am.STAND.write_bytes(STAND.encode("utf-8"))
    env = dict(os.environ, ASH_MORGEN_REPO=str(TMP), ASH_MORGEN_STAND=str(am.STAND), ASH_MORGEN_ARCHIV=str(am.ARCHIV),
               ASH_MORGEN_NACHTLOG=str(am.NACHTLOG), ASH_MORGEN_AUTOSAVES=str(am.AUTOSAVES), ASH_MORGEN_CHATS=str(am.CHATS),
               ASH_WACHE_LOGDIR=str(w.LOGDIR), ASH_WACHE_PROTOKOLL=str(w.PROTOKOLL))
    r = subprocess.run([sys.executable, "-I", str(Path(am.__file__)), "--sammeln"], capture_output=True, env=env, timeout=60)
    daten = json.loads(r.stdout.decode("utf-8"))
    assert r.returncode == 0 and len(daten["fragen"]) == 3
    antworten = TMP / "antworten.json"
    antworten.write_text(json.dumps([{"id": daten["fragen"][2]["id"], "wahl": "bestaetigt", "text": ""}]), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(Path(am.__file__)), "--uebernehmen", str(antworten)], capture_output=True, env=env, timeout=60)
    assert r.returncode == 0 and json.loads(r.stdout.decode("utf-8"))[0]["gefunden"] is True


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
    print(f"OK, {len(tests)} Testgruppen")
```

- [ ] **Schritt 2: Test ausführen, er muss scheitern**

Ausführen: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I Tools/hooks/test_ash_morgen.py`
Erwartet: `ModuleNotFoundError: No module named 'ash_morgen'`

- [ ] **Schritt 3: Skript schreiben**

`Tools/hooks/ash_morgen.py`:

```python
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
            antwort = "bestätigt (vorläufiger Weg)" + (f": {a['text']}" if a.get("text") else "")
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
```

- [ ] **Schritt 4: Test ausführen, er muss bestehen**

Ausführen: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I Tools/hooks/test_ash_morgen.py`
Erwartet: `OK, 4 Testgruppen`

Danach lesend am echten System: `… ash_morgen.py --sammeln` → JSON mit den echten Fragen aus STAND.md (Anzahl prüfen) und Nachtbericht.

- [ ] **Schritt 5: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -1 --format='%h %gs'
git add Tools/hooks/ash_morgen.py Tools/hooks/test_ash_morgen.py
git commit -m "Ash-Morgen: Nachtbericht und Fragen sammeln, Antworten übernehmen (Morgen-Seite Aufgabe 1)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- Tools/hooks/ash_morgen.py Tools/hooks/test_ash_morgen.py
```

---

### Aufgabe 2: Seite veröffentlichen und füllen

**Dateien:**
- Neu: `Tools/morgen/morgen-seite.html` (Quelle der Seite)

**Schnittstellen:**
- Nutzt: JSON von `--sammeln`.
- Liefert: Artifact-URL (in Aufgabe 3 in beide Aufgaben-Texte eintragen); Datenbank `bericht/aktuell` (`{erstellt, bericht}`), `fragen/<id>` (`{gruppe, text, vorlaeufig, chat, nr}`), `antworten/<id>` (`{wahl, text, zeit, uebernommen}`).

- [ ] **Schritt 1: Gestaltungsregeln laden**

`Artifact` mit `action: "quickstart"`, `intent: "other"` aufrufen und dessen Gestaltungsregeln befolgen (Titel, Farb-Tokens, Hell und Dunkel, 16-px-Rand, keine waagerechte Laufleiste am Handy). Die Seite unten erfüllt sie bereits; Abweichungen aus den Regeln gehen vor.

- [ ] **Schritt 2: Seite schreiben**

`Tools/morgen/morgen-seite.html`:

```html
<title>Ash Morgen</title>
<style>
:root{--bg:#f7f6f2;--fg:#1d1d1b;--mute:#6b6a64;--card:#fff;--line:#e2e0d8;--ok:#2f7d4f;--warn:#9a6200;--bad:#b3261e;--acc:#3553c8}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#151514;--fg:#ecebe6;--mute:#9b9a93;--card:#1f1f1d;--line:#34332f;--ok:#62c690;--warn:#e3a94a;--bad:#f2766c;--acc:#93a6ff}}
:root[data-theme="dark"]{--bg:#151514;--fg:#ecebe6;--mute:#9b9a93;--card:#1f1f1d;--line:#34332f;--ok:#62c690;--warn:#e3a94a;--bad:#f2766c;--acc:#93a6ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:760px;margin:0 auto;padding:20px 16px 48px}
h1{font-size:24px;margin:0 0 4px}h2{font-size:17px;margin:28px 0 10px}h3{font-size:14px;margin:18px 0 8px;color:var(--mute);text-transform:uppercase;letter-spacing:.04em}
.mute{color:var(--mute)}.zahlen{display:flex;flex-wrap:wrap;gap:8px}
.zahl{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 12px}
.zahl b{display:block;font-size:20px}
details{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 12px;margin-top:8px}
summary{cursor:pointer;font-weight:600}details li{overflow-wrap:anywhere}
.frage{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;margin-bottom:10px}
.frage p{margin:0 0 6px;overflow-wrap:anywhere}.weg{color:var(--mute);font-size:14px}
.knoepfe{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
button{font:inherit;border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:8px;padding:6px 12px;cursor:pointer}
button.haupt{background:var(--acc);border-color:var(--acc);color:#fff}
textarea{width:100%;min-height:70px;margin-top:8px;font:inherit;padding:8px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--fg)}
.status{font-size:14px;margin-top:6px}.ok{color:var(--ok)}.warn{color:var(--warn)}.bad{color:var(--bad)}
</style>
<main>
  <h1>Morgen</h1>
  <p id="stand" class="mute">wird geladen …</p>
  <section><h2>Nacht</h2><div id="nacht" class="mute">Noch kein Bericht</div></section>
  <section><h2>Fragen</h2><div id="fragen" class="mute">Noch keine Fragen</div></section>
</main>
<script>
const $ = s => document.querySelector(s)
function el(tag, attrs, ...kinder) {
  const e = document.createElement(tag)
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === 'class') e.className = v
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v)
    else e.setAttribute(k, v)
  }
  for (const k of kinder.flat()) if (k != null && k !== false) e.append(k.nodeType ? k : String(k))
  return e
}
const uhr = iso => new Date(iso).toLocaleString('de-DE', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Berlin' })
let db = null, bericht = null, fragen = [], antworten = {}, offen = null

function liste(titel, eintraege) {
  return el('details', {}, el('summary', {}, `${titel} (${eintraege.length})`),
    eintraege.length ? el('ul', {}, eintraege.map(t => el('li', {}, t))) : el('p', { class: 'mute' }, 'nichts'))
}
const zahl = (wert, name) => el('div', { class: 'zahl' }, el('b', {}, wert), name)
const fehlt = t => t && typeof t === 'object' && !Array.isArray(t) && 'fehler' in t

function nachtZeichnen() {
  const ziel = $('#nacht')
  ziel.replaceChildren()
  if (!bericht) { ziel.append('Noch kein Bericht'); return }
  const b = bericht.bericht || {}
  const commits = fehlt(b.commits) ? [] : b.commits || []
  const wache = fehlt(b.wache) ? {} : b.wache || {}
  const chats = fehlt(b.chats) ? [] : b.chats || []
  const log = fehlt(b.log) ? null : b.log
  ziel.className = ''
  ziel.append(
    el('p', { class: 'mute' }, `Seit ${uhr(b.fenster_ab)} · erstellt ${uhr(bericht.erstellt)}`),
    el('div', { class: 'zahlen' },
      zahl(commits.length, 'Commits'),
      zahl(fehlt(b.neustarts) ? '?' : b.neustarts, 'Editor-Neustarts'),
      zahl(Object.values(wache).reduce((a, n) => a + n, 0), 'Wache-Einträge'),
      zahl(log ? log.summe_fehler : '?', 'Log-Fehler')),
    liste('Commits', commits.map(c => `${uhr(c.zeit)} ${c.text}`)),
    liste('Nachtwache', fehlt(b.nachtwache) ? [] : b.nachtwache || []),
    liste('Ash-Wache', Object.entries(wache).map(([was, n]) => `${was}: ${n}`)),
    liste('Chats', chats.map(c => `${c.zustand} · ${c.titel} · ${uhr(c.aktualisiert)}`)))
}

async function antworten_(id, wahl, text) {
  if (!db) return
  try {
    await db.doc('antworten/' + id).set({ wahl, text: text || '', zeit: new Date().toISOString(), uebernommen: false })
    offen = null
  } catch (e) {
    alert('Antwort nicht gespeichert: ' + (e && e.message || e))
  }
}

function frageZeichnen(f) {
  const a = antworten[f.id]
  const karte = el('div', { class: 'frage' }, el('p', {}, f.text), f.vorlaeufig ? el('p', { class: 'weg' }, 'Vorläufig: ' + f.vorlaeufig) : null)
  if (a) {
    const was = a.wahl === 'bestaetigt' ? 'bestätigt' : a.wahl === 'anders' ? 'anders: ' + a.text : 'später'
    karte.append(el('p', { class: 'status ' + (a.uebernommen ? 'ok' : 'warn') }, `${a.uebernommen ? 'übernommen' : 'beantwortet'} · ${was}`))
  }
  if (db && !(a && a.uebernommen)) {
    const knoepfe = el('div', { class: 'knoepfe' },
      el('button', { class: 'haupt', onclick: () => antworten_(f.id, 'bestaetigt', '') }, 'Bestätigen'),
      el('button', { onclick: () => { offen = offen === f.id ? null : f.id; fragenZeichnen() } }, 'Anders'),
      el('button', { onclick: () => antworten_(f.id, 'spaeter', '') }, 'Später'))
    karte.append(knoepfe)
    if (offen === f.id) {
      const feld = el('textarea', { placeholder: 'Deine Antwort …' })
      karte.append(feld, el('div', { class: 'knoepfe' },
        el('button', { class: 'haupt', onclick: () => feld.value.trim() && antworten_(f.id, 'anders', feld.value.trim()) }, 'Senden')))
    }
  }
  return karte
}

function fragenZeichnen() {
  const ziel = $('#fragen')
  ziel.replaceChildren()
  if (!fragen.length) { ziel.className = 'mute'; ziel.append('Keine offenen Fragen'); return }
  ziel.className = ''
  let gruppe = null
  for (const f of [...fragen].sort((x, y) => (x.nr ?? 0) - (y.nr ?? 0))) {
    if (f.gruppe !== gruppe) { gruppe = f.gruppe; ziel.append(el('h3', {}, gruppe || 'Allgemein')) }
    ziel.append(frageZeichnen(f))
  }
}

function zeichnen() {
  nachtZeichnen()
  fragenZeichnen()
  const n = fragen.filter(f => !antworten[f.id]).length
  $('#stand').textContent = db ? `${n} von ${fragen.length} Fragen offen` : 'Ohne Anmeldung nur lesbar.'
}

claude.use('db').then(d => {
  db = d
  if (!d) { $('#stand').textContent = 'Keine Datenbank erreichbar (angemeldet?).'; return }
  const warte = setTimeout(() => { $('#stand').textContent = 'Daten kommen nicht an. Später neu öffnen.' }, 10000)
  const fertig = () => clearTimeout(warte)
  const fehler = e => { fertig(); $('#stand').textContent = 'Fehler beim Laden: ' + (e && e.message || e) }
  d.doc('bericht/aktuell').onSnapshot(s => { fertig(); bericht = s.exists ? s.data() : null; zeichnen() }, fehler)
  d.collection('fragen').onSnapshot(q => { fertig(); fragen = q.docs.map(x => ({ id: x.id, ...x.data() })); zeichnen() }, fehler)
  d.collection('antworten').onSnapshot(q => { fertig(); antworten = Object.fromEntries(q.docs.map(x => [x.id, x.data()])); zeichnen() }, fehler)
})
</script>
```

- [ ] **Schritt 3: Veröffentlichen**

`Artifact` publish: `file_path` `G:/Game/Tools/morgen/morgen-seite.html`, `icon` „sunrise“, `description` „Nachtbericht und Fragen für morgens mit Antwort-Knöpfen“, `capabilities` `{"db": {}}`. URL notieren.

- [ ] **Schritt 4: Füllen und prüfen**

1. `ash_morgen.py --sammeln > <scratchpad>/morgen.json`.
2. Mit `ArtifactData` `batch` schreiben: `bericht/aktuell` = `{erstellt, bericht}`; je Frage `fragen/<id>` = `{gruppe, text, vorlaeufig, chat, nr: <Reihenfolge>}` (höchstens 50 Einträge je Batch).
3. `ArtifactData` `list` auf `fragen` und `bericht`: Anzahl stimmt. Dazu `list` auf `antworten` mit `as_level: "view"`: leer, und ein Schreibversuch mit `as_level: "view"` wird abgelehnt.
4. S7even öffnet die Seite am Handy und beantwortet eine unwichtige Frage mit „Später“. `ArtifactData` `list` `antworten` zeigt sie.

- [ ] **Schritt 5: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -1 --format='%h %gs'
git add Tools/morgen/morgen-seite.html
git commit -m "Morgen-Seite: Quelle der Seite (Morgen-Seite Aufgabe 2)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- Tools/morgen/morgen-seite.html
```

---

### Aufgabe 3: Geplante Aufgaben und Regel

**Dateien:**
- Neu (über das Werkzeug): `C:/Users/s7eve/.claude/scheduled-tasks/ash-morgen/SKILL.md`, `…/ash-antworten/SKILL.md`
- Ändern: `CLAUDE.md` (Nachtbetrieb, eine Zeile)

- [ ] **Schritt 1: Aufgabe `ash-morgen` anlegen**

`create_scheduled_task`: `taskId` `ash-morgen`, `title` „Morgen-Seite Ash“, `cronExpression` `5 8 * * *`, `description` „Täglich 8:05: Nachtbericht und Fragen auf die Morgen-Seite schreiben, Link aufs Handy“, `prompt`:

```
Du füllst die Morgen-Seite für das Spielprojekt Ash (G:\Game). Immer Deutsch, kurz, keine Rückfragen.
Seite: <URL aus Aufgabe 2>
1. In Bash: "/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I G:/Game/Tools/hooks/ash_morgen.py --sammeln > <dein Scratchpad>/morgen.json
2. Mit ArtifactData (url wie oben): list "fragen" (limit 1000). Dann batch (höchstens 50 Einträge je Batch, mehrere Batches wenn nötig):
   - set "bericht"/"aktuell" = {"erstellt": …, "bericht": …} aus morgen.json (vorhandenes Dokument mit if_version der gelesenen Version, sonst ohne);
   - je Frage aus morgen.json set "fragen"/<id> = {"gruppe","text","vorlaeufig","chat","nr": Reihenfolge ab 0} (vorhandene mit if_version);
   - delete jedes "fragen"-Dokument, dessen id nicht mehr in morgen.json steht (mit if_version).
   Antworten nie anfassen.
3. PushNotification: "Morgen-Seite: <Anzahl Fragen> Fragen offen, <Commits> Commits, <Neustarts> Neustarts" (unter 200 Zeichen).
4. Nichts löschen außer den Fragen-Dokumenten in Schritt 2, nichts committen, nichts pushen.
```

- [ ] **Schritt 2: Aufgabe `ash-antworten` anlegen**

`create_scheduled_task`: `taskId` `ash-antworten`, `title` „Antworten der Morgen-Seite übernehmen“, `cronExpression` `*/30 8-22 * * *`, `description` „Alle 30 Min. 8–22:30: Antworten der Morgen-Seite in STAND.md übernehmen und den fragenden Chat informieren“, `prompt`:

```
Du übernimmst Antworten von S7even von der Morgen-Seite (Spielprojekt Ash, G:\Game). Immer Deutsch, kurz, keine Rückfragen.
Seite: <URL aus Aufgabe 2>
1. ArtifactData list "antworten" (limit 1000). Nimm nur Dokumente mit uebernommen != true und wahl "bestaetigt" oder "anders". Keine: sofort beenden, ohne Ausgabe.
2. Schreib sie als JSON-Liste [{"id","wahl","text"}] in <dein Scratchpad>/antworten.json und führe in Bash aus:
   "/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I G:/Game/Tools/hooks/ash_morgen.py --uebernehmen <dein Scratchpad>/antworten.json
3. Für jedes Ergebnis mit gefunden=true und nicht leerem chat: per send_message (ccd_session_mgmt) an diese Sitzung:
   "Antwort von S7even (Morgen-Seite) auf deine Frage „<frage>“: <antwort>. Das ist seine Entscheidung; setz sie in deinem Auftrag um."
   Läuft die Sitzung nicht mehr oder schlägt das Senden fehl: nur in der Ausgabe nennen.
4. ArtifactData batch: für jede verarbeitete Antwort update "antworten"/<id> = {"uebernommen": true} (mit if_version), auch bei gefunden=false (dann zusätzlich "hinweis": "Frage nicht mehr in STAND.md").
5. Wenn sich etwas geändert hat: in G:\Game `git fetch -q`, dann nur docs/STAND.md und docs/archiv/fragen-antworten.md committen: "STAND: Antworten von der Morgen-Seite übernommen" plus Leerzeile und "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>". Kein Push.
6. Nichts von dem, was eine Antwort freigibt (Löschen, Push, Ausgaben), selbst ausführen. Das tut der fragende Chat.
```

- [ ] **Schritt 3: Regel in CLAUDE.md**

Im Abschnitt „## Nachtbetrieb“ nach dem Punkt „Fragen nicht stellen: …“ einfügen:

```markdown
- Jede Frage unter „Fragen für morgens“ endet mit `[Chat: <Wert von $CLAUDE_CODE_HOST_SESSION_ID>]` (in Bash `echo $CLAUDE_CODE_HOST_SESSION_ID`). S7even beantwortet sie auf der Morgen-Seite, die Antwort kommt als Nachricht in diesen Chat.
```

- [ ] **Schritt 4: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -1 --format='%h %gs'
git diff -- CLAUDE.md
git add CLAUDE.md
git commit -m "Nachtbetrieb: Fragen für morgens mit Chat-Kennung für die Morgen-Seite

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- CLAUDE.md
```

---

### Aufgabe 4: Durchlauf und Unterlagen

**Dateien:**
- Ändern: `docs/README.md`, `docs/STAND.md`

- [ ] **Schritt 1: Durchlauf**

1. `run_scheduled_task` `ash-morgen`: Seite zeigt Bericht und alle Fragen; Push kam an.
2. S7even beantwortet eine Frage mit „Bestätigen“ (eine, deren vorläufigen Weg er ohnehin will).
3. `run_scheduled_task` `ash-antworten`: Frage ist aus STAND.md raus, steht im Archiv, Seite zeigt „übernommen“, Commit vorhanden. Hat die Frage eine Chat-Kennung, kam die Nachricht dort an; sonst steht das in der Ausgabe.

- [ ] **Schritt 2: Landkarte und STAND**

`docs/README.md` unter „Lebende Dokumente“:

```markdown
- `superpowers/specs/2026-11-11-morgen-seite-design.md` – Morgen-Seite (Nachtbericht, Fragen für morgens mit Antwort-Knöpfen; Teilprojekt 5), Plan `superpowers/plans/2026-11-11-morgen-seite.md`, Skript `Tools/hooks/ash_morgen.py`, Seite `Tools/morgen/morgen-seite.html` (<URL>), Aufgaben `ash-morgen` und `ash-antworten`, Archiv `archiv/fragen-antworten.md`
```

`docs/STAND.md`: im Eintrag zur App-Anpassung „Morgen-Seite (Teilprojekt 5) gebaut, <URL>“ ergänzen; im Einleitungssatz von „Fragen für morgens“ ergänzen: „Antworten über die [Morgen-Seite](<URL>).“ Datei frisch lesen, fremde Zeilen nicht anfassen.

- [ ] **Schritt 3: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -1 --format='%h %gs'
git add docs/README.md docs/STAND.md
git commit -m "Morgen-Seite eingerichtet, Landkarte und STAND nachgetragen

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- docs/README.md docs/STAND.md
```

## Abschluss

- Teilprojekt 5 ist fertig, wenn der Selbsttest besteht, die Seite am Handy Antworten speichert, ein Durchlauf eine Antwort in STAND.md, Archiv und (falls Kennung) Chat gebracht hat und beide Aufgaben eingeplant sind.
- Danach folgt Teilprojekt 6 (Codex und weitere Modelle).
