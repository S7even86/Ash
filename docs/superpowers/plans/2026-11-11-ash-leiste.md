# Ash-Seitenleiste – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Ziel:** Eine Seitenleiste „Ash“ mit den Reitern Log, Wache, Offen und Bilder, gespeist von einem Lesewerkzeug `ash_leiste.py`.

**Aufbau:** `Tools/hooks/ash_leiste.py` liefert eine JSON-Zeile mit vier Teilen. Ash.log liest es schrittweise mit Zwischenstand, Vorschaubilder erzeugt es einmal per PowerShell (`ash_vorschau.ps1`). Der Mod `ash-band` bekommt eine Seitenleiste (`Pane`) mit Reitern; die Aufbereitung steckt in reinen Funktionen (`leiste.ts`, Node-Test).

**Technik:** Engine-Python 3.11 (Standardbibliothek), Windows PowerShell 5.1 mit System.Drawing, Mod-API der Claude-App (`Pane`, `Button`, `Svg`), Node v24 für den Logiktest.

**Entwurf:** `docs/superpowers/specs/2026-11-11-ash-leiste-design.md`

## Global Constraints

- `ash_leiste.py` ändert weder Projekt noch Editorsperre noch Wache-Protokoll. Es schreibt nur in `H:/ASH/Saved/ash_leiste/` (Zwischenstand, Vorschauen).
- Jeder der vier Teile meldet seinen Fehler einzeln als `{"fehler": "..."}`; die anderen Teile bleiben gültig. Exit-Code immer 0.
- Log: Gruppenschlüssel = Art + Kategorie + Text mit Zahlen und `0x…` → `#`; 40 Gruppen je Liste, neueste zuerst; Beispieltext höchstens 200 Zeichen.
- Zwischenstand gilt nur für dieselbe Logdatei: gleiche Datei und gleiche erste Zeile (höchstens 256 Bytes; sie enthält die Öffnungszeit des Logs). Sonst Neubeginn. Nur ganze Zeilen werden gezählt.
- Bilder: 6 neueste PNG unter `H:/ASH/Saved/Screenshots`, Vorschau 320 Pixel breit, JPEG; SVG-Text höchstens 131072 Zeichen, sonst keine Vorschau.
- Leiste: Aktualisierung alle 20 s; Öffnen mit `/ash`, beim Chat-Start nur auf `desktop` automatisch.
- Uhrzeiten mit `uhr` aus `band.ts` (Ortszeit mit Sommerzeit).
- Texte Deutsch. Git: vor jedem Commit `git fetch` und `git reflog -1`; nur eigene Dateien; Commit endet mit `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

- Editor neu gestartet, neues Ash.log ist kleiner als der alte Lesestand oder hat eine andere erste Zeile → Neubeginn, keine alten Gruppen → Test in Aufgabe 1.
- Letzte Logzeile ist noch nicht fertig geschrieben → wird erst beim nächsten Lauf gezählt → Test in Aufgabe 1.
- Kein Wache-Protokoll, kein Bilderordner, STAND.md fehlt → jeweils nur dieser Teil meldet „fehler“ oder leer → Test in Aufgabe 1.
- Vorschau-Erzeugung schlägt fehl (kein gültiges PNG) → `vorschau: null`, Bild bleibt in der Liste → Test in Aufgabe 1.
- Ein SVG über 131072 Zeichen → keine Vorschau statt verworfener Zeichnung → Test in Aufgabe 2.

---

### Aufgabe 1: Lesewerkzeug `ash_leiste.py`

**Dateien:**
- Neu: `Tools/hooks/ash_leiste.py`
- Neu: `Tools/hooks/ash_vorschau.ps1`
- Neu: `Tools/hooks/test_ash_leiste.py`

**Schnittstellen:**
- Nutzt: `ash_wache.aktives_log()`, `ash_wache.LOGDIR`, `ash_wache.PROTOKOLL`.
- Liefert: Kommandozeile → JSON `{log, wache, offen, bilder}`.
  - `log`: `{summe_fehler, summe_warnungen, nur_fehler: Gruppe[], alle: Gruppe[]}`, Gruppe `{art: "Fehler"|"Warnung", kategorie, text, anzahl, erst, zuletzt}`.
  - `wache`: `{eintraege: [{zeit, chat, was, grund, befehl}]}`.
  - `offen`: `{abschnitte: [{name, punkte: string[]}]}`.
  - `bilder`: `{liste: [{name, zeit, pfad, vorschau: {jpeg, breite, hoehe} | null}]}`.
  - Jeder Teil kann stattdessen `{fehler}` sein.

- [ ] **Schritt 1: Test schreiben**

`Tools/hooks/test_ash_leiste.py`:

```python
"""Selbsttest der Ash-Leiste. Aufruf: <Engine-Python> -I Tools/hooks/test_ash_leiste.py
Arbeitet nur in einem Temp-Ordner."""
import json, os, struct, subprocess, sys, tempfile, zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ash_leiste as al
import ash_wache as w

TMP = Path(tempfile.mkdtemp())
w.LOGDIR = TMP / "Logs"
w.LOGDIR.mkdir()
w.PROTOKOLL = TMP / "ash_wache.log"
al.STAND = TMP / "STAND.md"
al.BILDER = TMP / "Screenshots"
al.ABLAGE = TMP / "ash_leiste"
LOG = w.LOGDIR / "Ash.log"
KOPF = "Log file open, 11/11/26 13:02:01\n"


def png(pfad, breite, hoehe):
    roh = b"".join(b"\x00" + b"\x80\x40\x20" * breite for _ in range(hoehe))

    def chunk(typ, daten):
        return struct.pack(">I", len(daten)) + typ + daten + struct.pack(">I", zlib.crc32(typ + daten) & 0xFFFFFFFF)
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", breite, hoehe, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(roh)) + chunk(b"IEND", b""))


def test_log():
    LOG.write_text(KOPF
                   + "[2026.11.11-12.02.15:066][  0]LogX: Error: Read 12 bytes at 0x00ff\n"
                   + "[2026.11.11-12.05.00:000][  4]LogX: Error: Read 7 bytes at 0x0a0b\n"
                   + "[2026.11.11-12.03.00:000][  1]LogAudio: Warning: Sample rate 48000\n"
                   + "LogCoreRedirects: Warning: ReadRedirectsFromIni deprecated\n"
                   + "[2026.11.11-12.04.00:000][  2]LogTemp: Display: nur Info\n", encoding="utf-8")
    t = al.log_teil()
    assert t["summe_fehler"] == 2 and t["summe_warnungen"] == 2
    assert len(t["nur_fehler"]) == 1
    g = t["nur_fehler"][0]
    assert g == {"art": "Fehler", "kategorie": "LogX", "text": "Read 12 bytes at 0x00ff", "anzahl": 2,
                 "erst": "2026-11-11T12:02:15+00:00", "zuletzt": "2026-11-11T12:05:00+00:00"}
    assert [x["kategorie"] for x in t["alle"]] == ["LogX", "LogAudio", "LogCoreRedirects"]  # ohne Zeit zuletzt
    # nur neue Zeilen lesen: Anfang bleibt gleich, eine alte Zeile wird verfälscht, eine neue kommt dazu
    text = LOG.read_text(encoding="utf-8").replace("LogAudio: Warning", "LogAudio: Warnixx")
    LOG.write_text(text + "[2026.11.11-12.06.00:000][  5]LogX: Error: Read 99 bytes at 0x1\n"
                   + "[2026.11.11-12.07.00:000][  6]LogX: Error: halbe Zei", encoding="utf-8")
    t = al.log_teil()
    assert t["nur_fehler"][0]["anzahl"] == 3 and t["summe_warnungen"] == 2   # alte Gruppen aus dem Zwischenstand
    assert t["nur_fehler"][0]["zuletzt"] == "2026-11-11T12:06:00+00:00"       # halbe Zeile noch nicht gezählt
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("le\n")
    assert len(al.log_teil()["nur_fehler"]) == 2                              # jetzt ist sie ganz
    # neue Logdatei (Editor neu gestartet): andere erste Zeile -> Neubeginn
    LOG.write_text("Log file open, 11/11/26 15:00:00\n[2026.11.11-14.00.00:000][  0]LogY: Error: neu\n", encoding="utf-8")
    t = al.log_teil()
    assert t["summe_fehler"] == 1 and t["nur_fehler"][0]["kategorie"] == "LogY"
    # kein Log
    LOG.unlink()
    assert "fehler" in al.log_teil()


def test_wache():
    w.PROTOKOLL.unlink(missing_ok=True)
    assert al.wache_teil() == {"eintraege": []}
    zeilen = [f"2026-11-11 12:{i:02d}:00Z\tchat{i:04d}\tWÜRDE SPERREN\tGrund {i}\t'git stash'" for i in range(25)]
    w.PROTOKOLL.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    e = al.wache_teil()["eintraege"]
    assert len(e) == 20 and e[0]["chat"] == "chat0024" and e[-1]["chat"] == "chat0005"
    assert e[0] == {"zeit": "2026-11-11T12:24:00+00:00", "chat": "chat0024", "was": "WÜRDE SPERREN",
                    "grund": "Grund 24", "befehl": "'git stash'"}


def test_offen():
    al.STAND.unlink(missing_ok=True)
    assert "fehler" in al.offen_teil()
    al.STAND.write_text("# Stand\n## Läuft gerade\n- **Nicht gemeint:** x\n## Wartet auf S7even\n"
                        "- **Ash-Wache Live-Test (11.11.):** neuen Chat öffnen\n- ohne Fettdruck " + "y" * 100 + "\n"
                        "## Fragen für morgens\n\n## Fertig\n- **Alt:** z\n", encoding="utf-8")
    assert al.offen_teil() == {"abschnitte": [
        {"name": "Wartet auf S7even", "punkte": ["Ash-Wache Live-Test (11.11.)", "ohne Fettdruck " + "y" * 65]},
        {"name": "Fragen für morgens", "punkte": []}]}


def test_bilder():
    assert "fehler" in al.bilder_teil()
    png(al.BILDER / "WindowsEditor" / "alt.png", 640, 360)
    os.utime(al.BILDER / "WindowsEditor" / "alt.png", (1_700_000_000, 1_700_000_000))
    png(al.BILDER / "neu.png", 640, 360)
    (al.BILDER / "kaputt.png").write_bytes(b"kein png")
    liste = al.bilder_teil()["liste"]
    assert [b["name"] for b in liste] == ["kaputt.png", "neu.png", "alt.png"]
    assert liste[0]["vorschau"] is None
    v = liste[1]["vorschau"]
    assert v["breite"] == 320 and v["hoehe"] == 180 and v["jpeg"].startswith("/9j/")
    jpgs = sorted(al.ABLAGE.glob("neu_*.jpg"))
    stempel = jpgs[0].stat().st_mtime
    al.bilder_teil()
    assert sorted(al.ABLAGE.glob("neu_*.jpg")) == jpgs and jpgs[0].stat().st_mtime == stempel   # nur einmal erzeugt


def test_main():
    LOG.write_text(KOPF + "[2026.11.11-12.02.15:066][  0]LogX: Error: a\n", encoding="utf-8")
    env = dict(os.environ, ASH_WACHE_LOGDIR=str(w.LOGDIR), ASH_WACHE_PROTOKOLL=str(w.PROTOKOLL),
               ASH_LEISTE_STAND=str(al.STAND), ASH_LEISTE_BILDER=str(al.BILDER), ASH_LEISTE_ABLAGE=str(al.ABLAGE))
    r = subprocess.run([sys.executable, "-I", str(Path(al.__file__))], capture_output=True, env=env, timeout=120)
    daten = json.loads(r.stdout.decode("utf-8"))
    assert r.returncode == 0 and set(daten) == {"log", "wache", "offen", "bilder"}
    assert daten["log"]["summe_fehler"] == 1


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
    print(f"OK, {len(tests)} Testgruppen")
```

- [ ] **Schritt 2: Test ausführen, er muss scheitern**

Ausführen: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I Tools/hooks/test_ash_leiste.py`
Erwartet: `ModuleNotFoundError: No module named 'ash_leiste'`

- [ ] **Schritt 3: Vorschau-Skript schreiben**

`Tools/hooks/ash_vorschau.ps1`:

```powershell
# Vorschaubild für die Ash-Leiste: PNG verkleinern und als JPEG speichern (Windows-Bordmittel).
# Aufruf: powershell -NoProfile -File ash_vorschau.ps1 -Quelle <png> -Ziel <jpg> [-Breite 320]
param([string]$Quelle, [string]$Ziel, [int]$Breite = 320)
Add-Type -AssemblyName System.Drawing
$bild = [System.Drawing.Image]::FromFile($Quelle)
try {
  $hoehe = [Math]::Max(1, [int][Math]::Round($bild.Height * $Breite / $bild.Width))
  $klein = New-Object System.Drawing.Bitmap $Breite, $hoehe
  $g = [System.Drawing.Graphics]::FromImage($klein)
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $g.DrawImage($bild, 0, 0, $Breite, $hoehe)
  $g.Dispose()
  $klein.Save($Ziel, [System.Drawing.Imaging.ImageFormat]::Jpeg)
  $klein.Dispose()
} finally {
  $bild.Dispose()
}
```

- [ ] **Schritt 4: Lesewerkzeug schreiben**

`Tools/hooks/ash_leiste.py`:

```python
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
```

- [ ] **Schritt 5: Test ausführen, er muss bestehen**

Ausführen: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I Tools/hooks/test_ash_leiste.py`
Erwartet: `OK, 5 Testgruppen`

Danach am echten System (schreibt nur nach `H:/ASH/Saved/ash_leiste/`), Laufzeit erster und zweiter Lauf messen:
`time "/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I Tools/hooks/ash_leiste.py | head -c 300`
Erwartet: JSON; der zweite Lauf ist deutlich schneller als der erste (Zwischenstand).

- [ ] **Schritt 6: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -1 --format='%h %gs'
git add Tools/hooks/ash_leiste.py Tools/hooks/ash_vorschau.ps1 Tools/hooks/test_ash_leiste.py
git commit -m "Ash-Leiste: Lesewerkzeug für Log, Wache, offene Punkte und Bilder (Leiste Aufgabe 1)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- Tools/hooks/ash_leiste.py Tools/hooks/ash_vorschau.ps1 Tools/hooks/test_ash_leiste.py
```

---

### Aufgabe 2: Aufbereitung der Reiter

**Dateien:**
- Ändern: `Tools/mods/ash-band/types/index.d.ts`
- Neu: `Tools/mods/ash-band/hooks/leiste.ts`
- Neu: `Tools/mods/ash-band/hooks/leiste.test.ts`

**Schnittstellen:**
- Nutzt: `uhr` aus `band.ts`; JSON aus Aufgabe 1.
- Liefert: Typen `Leiste`, `Reiter`, `Zeile`, `BildEintrag`; Funktionen `reiterZeilen(l: LeisteAntwort | null, reiter: 'log' | 'wache' | 'offen', nurFehler: boolean): Zeile[]`, `bildEintraege(l: LeisteAntwort | null): BildEintrag[] | Zeile[]`, `svgVorschau(v: Vorschau | null): string | null`.

- [ ] **Schritt 1: Typen ergänzen**

In `Tools/mods/ash-band/types/index.d.ts` vor `declare module 'claude-code'` einfügen:

```ts
export type LogGruppe = {
  art: 'Fehler' | 'Warnung'
  kategorie: string
  text: string
  anzahl: number
  erst: string | null
  zuletzt: string | null
}
export type Fehlbar<T> = T | { fehler: string }
export type Vorschau = { jpeg: string; breite: number; hoehe: number }
export type Leiste = {
  log: Fehlbar<{ summe_fehler: number; summe_warnungen: number; nur_fehler: LogGruppe[]; alle: LogGruppe[] }>
  wache: Fehlbar<{ eintraege: { zeit: string; chat: string; was: string; grund: string; befehl: string }[] }>
  offen: Fehlbar<{ abschnitte: { name: string; punkte: string[] }[] }>
  bilder: Fehlbar<{ liste: { name: string; zeit: string; pfad: string; vorschau: Vorschau | null }[] }>
}
export type LeisteAntwort = Leiste | { fehler: string }
export type Reiter = 'log' | 'wache' | 'offen' | 'bilder'
export type Zeile = { text: string; farbe?: 'success' | 'warning' | 'error'; titel?: boolean; leise?: boolean }
export type BildEintrag = { kopf: string; svg: string | null; breite: number; hoehe: number }
```

und den Zustand im `PluginState` erweitern:

```ts
    'ash-band': {
      zustand: Zustand | null
      abo: Abo
      leiste: LeisteAntwort | null
      reiter: Reiter
      nurFehler: boolean
    }
```

- [ ] **Schritt 2: Test schreiben**

`Tools/mods/ash-band/hooks/leiste.test.ts`:

```ts
// Logiktest der Ash-Leiste. Aufruf: node Tools/mods/ash-band/hooks/leiste.test.ts
import assert from 'node:assert/strict'
import { bildEintraege, reiterZeilen, svgVorschau } from './leiste.ts'
import type { Leiste, LogGruppe } from '../types/index.d.ts'

const g = (art: 'Fehler' | 'Warnung', kategorie: string, zuletzt: string | null, anzahl = 1): LogGruppe =>
  ({ art, kategorie, text: `${kategorie} Text`, anzahl, erst: zuletzt, zuletzt })
const leiste: Leiste = {
  log: {
    summe_fehler: 5, summe_warnungen: 9,
    nur_fehler: [g('Fehler', 'LogX', '2026-11-11T13:05:00+00:00', 5)],
    alle: [g('Fehler', 'LogX', '2026-11-11T13:05:00+00:00', 5), g('Warnung', 'LogA', null, 9)],
  },
  wache: { eintraege: [
    { zeit: '2026-11-11T13:01:00+00:00', chat: '329d8680', was: 'SPERREN', grund: 'kein git stash', befehl: "'git stash'" },
    { zeit: '2026-11-11T13:00:00+00:00', chat: '329d8680', was: 'SPERRE GEHOLT', grund: '', befehl: "'G:/Game'" },
  ] },
  offen: { abschnitte: [{ name: 'Wartet auf S7even', punkte: ['Live-Test'] }, { name: 'Fragen für morgens', punkte: [] }] },
  bilder: { liste: [
    { name: 'a.png', zeit: '2026-11-11T13:02:00+00:00', pfad: 'H:/a.png', vorschau: { jpeg: '/9j/AAA', breite: 320, hoehe: 180 } },
    { name: 'b.png', zeit: '2026-11-11T13:01:00+00:00', pfad: 'H:/b.png', vorschau: null },
  ] },
}
const kurz = (z: { text: string; farbe?: string; titel?: boolean; leise?: boolean }[]) =>
  z.map(x => `${x.titel ? '#' : ''}${x.leise ? '~' : ''}${x.farbe ?? ''}:${x.text}`)

// Log
assert.deepEqual(kurz(reiterZeilen(leiste, 'log', true)), [
  '#:Fehler 5 · Warnungen 9', 'error:14:05 ×5 LogX: LogX Text',
])
assert.deepEqual(kurz(reiterZeilen(leiste, 'log', false)), [
  '#:Fehler 5 · Warnungen 9', 'error:14:05 ×5 LogX: LogX Text', 'warning:--:-- ×9 LogA: LogA Text',
])
const leer: Leiste = { ...leiste, log: { summe_fehler: 0, summe_warnungen: 0, nur_fehler: [], alle: [] } }
assert.deepEqual(kurz(reiterZeilen(leer, 'log', true)), ['#:Fehler 0 · Warnungen 0', '~:Keine Fehler seit Editorstart'])
// Wache
assert.deepEqual(kurz(reiterZeilen(leiste, 'wache', true)), [
  'error:14:01 329d8680 SPERREN: kein git stash', '~:14:00 329d8680 SPERRE GEHOLT',
])
assert.deepEqual(kurz(reiterZeilen({ ...leiste, wache: { eintraege: [] } }, 'wache', true)), ['~:Noch keine Einträge'])
// Offen
assert.deepEqual(kurz(reiterZeilen(leiste, 'offen', true)), [
  '#:Wartet auf S7even', ':• Live-Test', '#:Fragen für morgens', '~:nichts offen',
])
// Fehler einzelner Teile und der ganzen Quelle
assert.deepEqual(kurz(reiterZeilen({ ...leiste, log: { fehler: 'kein Ash.log gefunden' } }, 'log', true)),
  ['error:unbekannt: kein Ash.log gefunden'])
assert.deepEqual(kurz(reiterZeilen({ fehler: 'Zeitlimit' }, 'offen', true)), ['error:unbekannt: Zeitlimit'])
assert.deepEqual(kurz(reiterZeilen(null, 'wache', true)), ['~:wird geladen …'])
// Bilder
const bilder = bildEintraege(leiste)
assert.equal(bilder.length, 2)
assert.deepEqual(bilder[1], { kopf: '14:01 b.png', svg: null, breite: 320, hoehe: 180 })
assert.equal((bilder[0] as { kopf: string }).kopf, '14:02 a.png')
assert.equal((bilder[0] as { svg: string }).svg,
  '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="180" viewBox="0 0 320 180">'
  + '<image href="data:image/jpeg;base64,/9j/AAA" width="320" height="180"/></svg>')
assert.deepEqual(kurz(bildEintraege({ ...leiste, bilder: { fehler: 'kein Bilderordner' } }) as never), ['error:unbekannt: kein Bilderordner'])
assert.deepEqual(kurz(bildEintraege({ ...leiste, bilder: { liste: [] } }) as never), ['~:Keine Bilder gefunden'])
// zu großes SVG -> keine Vorschau
assert.equal(svgVorschau({ jpeg: 'A'.repeat(140_000), breite: 320, hoehe: 180 }), null)
assert.equal(svgVorschau(null), null)

console.log('OK, Leiste-Logik')
```

- [ ] **Schritt 3: Test ausführen, er muss scheitern**

Ausführen: `node Tools/mods/ash-band/hooks/leiste.test.ts`
Erwartet: `ERR_MODULE_NOT_FOUND` für `leiste.ts`

- [ ] **Schritt 4: Aufbereitung schreiben**

`Tools/mods/ash-band/hooks/leiste.ts`:

```ts
// Reine Aufbereitung der Ash-Leiste (ohne Engine): Zeilen je Reiter und Bildeinträge.
import { uhr } from './band.ts'
import type { BildEintrag, LeisteAntwort, Vorschau, Zeile } from '../types/index.d.ts'

const SVG_GRENZE = 131_072
const zeit = (iso: string | null) => (iso ? uhr(iso) : '--:--')
const unbekannt = (grund: string): Zeile[] => [{ text: `unbekannt: ${grund}`, farbe: 'error' }]

export function svgVorschau(v: Vorschau | null): string | null {
  if (!v) return null
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${v.breite}" height="${v.hoehe}" viewBox="0 0 ${v.breite} ${v.hoehe}">`
    + `<image href="data:image/jpeg;base64,${v.jpeg}" width="${v.breite}" height="${v.hoehe}"/></svg>`
  return svg.length <= SVG_GRENZE ? svg : null
}

export function reiterZeilen(l: LeisteAntwort | null, reiter: 'log' | 'wache' | 'offen', nurFehler: boolean): Zeile[] {
  if (l === null) return [{ text: 'wird geladen …', leise: true }]
  if ('fehler' in l) return unbekannt(l.fehler)
  if (reiter === 'log') {
    const t = l.log
    if ('fehler' in t) return unbekannt(t.fehler)
    const liste = nurFehler ? t.nur_fehler : t.alle
    const kopf: Zeile = { text: `Fehler ${t.summe_fehler} · Warnungen ${t.summe_warnungen}`, titel: true }
    if (liste.length === 0) {
      return [kopf, { text: nurFehler ? 'Keine Fehler seit Editorstart' : 'Keine Meldungen seit Editorstart', leise: true }]
    }
    return [kopf, ...liste.map(g => ({
      text: `${zeit(g.zuletzt)} ×${g.anzahl} ${g.kategorie}: ${g.text}`,
      farbe: g.art === 'Fehler' ? 'error' as const : 'warning' as const,
    }))]
  }
  if (reiter === 'wache') {
    const t = l.wache
    if ('fehler' in t) return unbekannt(t.fehler)
    if (t.eintraege.length === 0) return [{ text: 'Noch keine Einträge', leise: true }]
    return t.eintraege.map(e => {
      const text = `${uhr(e.zeit)} ${e.chat} ${e.was}${e.grund ? `: ${e.grund}` : ''}`
      if (e.was === 'SPERREN') return { text, farbe: 'error' as const }
      if (e.was.endsWith('SPERREN') || e.was.endsWith('FRAGEN')) return { text, farbe: 'warning' as const }
      return { text, leise: true }
    })
  }
  const t = l.offen
  if ('fehler' in t) return unbekannt(t.fehler)
  return t.abschnitte.flatMap(a => [
    { text: a.name, titel: true },
    ...(a.punkte.length ? a.punkte.map(p => ({ text: `• ${p}` })) : [{ text: 'nichts offen', leise: true }]),
  ])
}

export function bildEintraege(l: LeisteAntwort | null): BildEintrag[] | Zeile[] {
  if (l === null) return [{ text: 'wird geladen …', leise: true }]
  if ('fehler' in l) return unbekannt(l.fehler)
  if ('fehler' in l.bilder) return unbekannt(l.bilder.fehler)
  if (l.bilder.liste.length === 0) return [{ text: 'Keine Bilder gefunden', leise: true }]
  return l.bilder.liste.map(b => ({
    kopf: `${uhr(b.zeit)} ${b.name}`,
    svg: svgVorschau(b.vorschau),
    breite: b.vorschau?.breite ?? 320,
    hoehe: b.vorschau?.hoehe ?? 180,
  }))
}
```

- [ ] **Schritt 5: Tests ausführen, sie müssen bestehen**

Ausführen: `node Tools/mods/ash-band/hooks/leiste.test.ts` und `node Tools/mods/ash-band/hooks/band.test.ts`
Erwartet: `OK, Leiste-Logik` und `OK, Band-Logik`

- [ ] **Schritt 6: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -1 --format='%h %gs'
git add Tools/mods/ash-band/types/index.d.ts Tools/mods/ash-band/hooks/leiste.ts Tools/mods/ash-band/hooks/leiste.test.ts
git commit -m "Ash-Leiste: Aufbereitung der Reiter und Logiktest (Leiste Aufgabe 2)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- Tools/mods/ash-band
```

---

### Aufgabe 3: Seitenleiste zeichnen, laden und ansehen

**Dateien:**
- Ändern: `Tools/mods/ash-band/hooks/register.tsx`
- Ändern: `Tools/mods/ash-band/.claude-plugin/plugin.json` (Version 0.2.0)
- Kopie: `C:/Users/s7eve/.claude/dev-mods/ba055ef2-fdd3-423d-a9c4-4d124a3e2fe0/ash-band/`

**Schnittstellen:**
- Nutzt: `reiterZeilen`, `bildEintraege` (Aufgabe 2); `ash_leiste.py` (Aufgabe 1); Engine `$.ui.open`, `$.command.register`, `command.run`, `ui.render` mit `Pane`, `Button`, `Svg`.

- [ ] **Schritt 1: Hook-Modul erweitern**

In `Tools/mods/ash-band/hooks/register.tsx`:

Importe ergänzen:

```tsx
import type { Abo, BildEintrag, LeisteAntwort, Reiter, Zustand } from '../types'
import { bildEintraege, reiterZeilen } from './leiste'
```

(die alte Zeile `import type { Abo, Zustand } from '../types'` entfällt).

Nach `const aboAtom = …` einfügen:

```tsx
const LEISTE = 'G:/Game/Tools/hooks/ash_leiste.py'
const LEISTE_ALLE = 20_000
const PANE = 'ash'
const REITER: { id: Reiter; name: string }[] = [
  { id: 'log', name: 'Log' }, { id: 'wache', name: 'Wache' }, { id: 'offen', name: 'Offen' }, { id: 'bilder', name: 'Bilder' },
]

const leisteAtom = atom({ plugin: 'ash-band', key: 'leiste' } as const, null as LeisteAntwort | null)
const reiterAtom = atom({ plugin: 'ash-band', key: 'reiter' } as const, 'log' as Reiter)
const nurFehlerAtom = atom({ plugin: 'ash-band', key: 'nurFehler' } as const, true)

let leisteLaeuft = false
let leisteTimer: { cancel(): void } | undefined

async function leisteAbfragen($: EngineInterface) {
  if (leisteLaeuft) return
  leisteLaeuft = true
  try {
    let neu: LeisteAntwort
    try {
      const r = await $.process.run([PY, '-I', LEISTE], { timeoutMs: 60_000 })
      neu = JSON.parse(r.stdout) as LeisteAntwort
    } catch (fehler) {
      neu = { fehler: String(fehler) }
    }
    await update($, leisteAtom, () => neu)
  } finally {
    leisteLaeuft = false
  }
}
```

Im Hook `session.start` vor `return ergebnis` einfügen:

```tsx
    await $.command.register({ name: 'ash', description: 'Ash-Seitenleiste öffnen (Log, Wache, Offen, Bilder)' })
    if (e.surface === 'desktop') void $.ui.open({ id: PANE, title: 'Ash' })
    leisteTimer?.cancel()
    void leisteAbfragen($)
    leisteTimer = $.clock.every(LEISTE_ALLE, () => {
      void leisteAbfragen($)
    })
```

Nach dem Hook `ui.render` für `AbovePrompt` einfügen:

```tsx
  on('command.run', { command: 'ash' }, async $ => {
    await $.ui.open({ id: PANE, title: 'Ash' })
    return { text: 'Ash-Seitenleiste geöffnet.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const ui = $.ui.resolve(e)
    const { Box, Text, Button } = ui
    const Svg = 'Svg' in ui ? ui.Svg : undefined
    const l = await read($, leisteAtom)
    const reiter = await read($, reiterAtom)
    const nurFehler = await read($, nurFehlerAtom)
    const kopf = (
      <Box>
        {REITER.map(r => (
          <Button
            key={`reiter-${r.id}`}
            label={r.id === reiter ? `[${r.name}]` : r.name}
            onPress={() => update($, reiterAtom, () => r.id)}
          />
        ))}
        {reiter === 'log' && (
          <Button
            key="filter"
            label={nurFehler ? 'Alle zeigen' : 'Nur Fehler'}
            onPress={() => update($, nurFehlerAtom, v => !v)}
          />
        )}
      </Box>
    )
    if (reiter === 'bilder') {
      const eintraege = bildEintraege(l)
      return (
        <Box flexDirection="column">
          {kopf}
          {eintraege.map(b =>
            'kopf' in b ? (
              <Box flexDirection="column">
                <Text>{b.kopf}</Text>
                {Svg && b.svg ? <Svg source={b.svg} alt={b.kopf} width={b.breite} height={b.hoehe} /> : null}
              </Box>
            ) : (
              <Text color={b.farbe} dimColor={b.leise}>{b.text}</Text>
            ),
          )}
        </Box>
      )
    }
    return (
      <Box flexDirection="column">
        {kopf}
        {reiterZeilen(l, reiter, nurFehler).map(z => (
          <Text color={z.farbe} dimColor={z.leise} weight={z.titel ? 'semibold' : undefined}>
            {z.text}
          </Text>
        ))}
      </Box>
    )
  })
```

Der Typ `BildEintrag` wird nur für die Lesbarkeit importiert; meldet die Typprüfung ihn als unbenutzt, aus dem Import nehmen.

In `.claude-plugin/plugin.json` `"version": "0.1.0"` → `"version": "0.2.0"`.

- [ ] **Schritt 2: Prüfen und laden**

```bash
cd /g/Game && claude plugin validate G:/Game/Tools/mods/ash-band 2>&1 | grep -E "✘|❯" | grep -v -E "author|declares on \\$|passed to \"(read|update)\""
D=/c/Users/s7eve/.claude/dev-mods/ba055ef2-fdd3-423d-a9c4-4d124a3e2fe0
rm -rf $D/ash-band && cp -r /g/Game/Tools/mods/ash-band $D/ && rm -f $D/ash-band/hooks/*.test.ts
```

Erwartet: außer der bekannten Versionsmeldung zu `read`/`update` keine Fehler. Die App lädt den Mod am Ende der Runde neu; eine Ladefehler-Notiz in der nächsten Runde beheben.

- [ ] **Schritt 3: Sichtprüfung durch S7even**

1. Am PC öffnet sich die Leiste „Ash“ beim nächsten Chat-Start oder mit `/ash`.
2. Reiter Log: Summen, Fehlerzeilen rot, Knopf „Alle zeigen“ schaltet um.
3. Reiter Wache und Offen passen zum Protokoll und zu STAND.md.
4. Reiter Bilder: Erscheinen die Vorschaubilder? Wenn nicht: Name und Zeit stehen da; als Befund festhalten (Rückfall laut Entwurf).
5. Am Handy: `/ash` öffnet die Leiste; lesbar?

- [ ] **Schritt 4: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -1 --format='%h %gs'
git add Tools/mods/ash-band
git commit -m "Ash-Leiste: Seitenleiste mit Reitern im Mod ash-band, Version 0.2.0 (Leiste Aufgabe 3)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- Tools/mods/ash-band
```

---

### Aufgabe 4: Installation aktualisieren und eintragen

**Dateien:**
- Ändern: `docs/README.md`, `docs/STAND.md`

- [ ] **Schritt 1: Installierte Fassung aktualisieren**

```bash
claude plugin marketplace update ash
```

```bash
claude plugin update ash-band@ash
```

Erwartet: `ash-band` in Version 0.2.0. Neue Chats zeigen Band und Leiste.

- [ ] **Schritt 2: Landkarte und STAND**

In `docs/README.md` unter der Zeile zum Ash-Band ergänzen:

```markdown
- `superpowers/specs/2026-11-11-ash-leiste-design.md` – Ash-Seitenleiste (Log, Wache, Offen, Bilder; Teilprojekt 3), Plan `superpowers/plans/2026-11-11-ash-leiste.md`, Lesewerkzeug `Tools/hooks/ash_leiste.py`, Vorschaubilder `Tools/hooks/ash_vorschau.ps1`, Zwischenstand und Vorschauen in `H:/ASH/Saved/ash_leiste/`
```

In `docs/STAND.md` im Eintrag zur Ash-Wache unter „Läuft gerade“ den Satz zum Ash-Band ergänzen um: „Ash-Seitenleiste (Teilprojekt 3) gebaut, Öffnen mit `/ash`.“ Datei vorher frisch lesen, fremde Zeilen nicht anfassen.

- [ ] **Schritt 3: Commit**

```bash
cd /g/Game && git fetch -q && git reflog -1 --format='%h %gs'
git add docs/README.md docs/STAND.md
git commit -m "Ash-Leiste installiert, Landkarte und STAND nachgetragen

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- docs/README.md docs/STAND.md
```

## Abschluss

- Teilprojekt 3 ist fertig, wenn beide Python-Selbsttests und beide Node-Tests bestehen, der Mod ohne Ladefehler läuft, S7even die Leiste am PC und am Handy gesehen hat und die Bilderfrage (Vorschau sichtbar oder Rückfall) beantwortet ist.
- Danach folgt Teilprojekt 4 (Chat-Übersicht und Handy-Meldungen).
