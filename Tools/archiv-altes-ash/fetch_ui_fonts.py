"""Schriften für das Ash-Interface „Hexer-Grundriss“ (Plan Paket 13, Task 1 Schritt 1): lädt Oswald 500, Source Sans 3
400/600 und Cormorant Garamond 400 als **statische** TTF samt Lizenztext nach G:/AshLager/Fonts/<Familie>/ und schreibt
docs/reference/lizenzen-schriften.md.
Nur statische Dateien, weil Unreal 5.8 bei variablen Schriften nur das Standardgewicht lädt (Slate ruft keine
FreeType-Achsen-Funktionen auf; Standard wäre Source Sans 3 = 200, Cormorant = 300, Oswald = 400).
Quellen je Datei: google/fonts auf main (bzw. master) → dieselbe Datei im letzten google/fonts-Stand, der sie noch
enthielt (Commit-Suche über die GitHub-API) → Release des Schriftherstellers (UPSTREAM; Source Sans 3 gab es in
google/fonts nie statisch, darum Adobes TTF-Zip, Ruling Controller 07.10. Option a).
Aufruf:  python Tools/fetch_ui_fonts.py          (holen + Lizenz-Doku schreiben + prüfen)
         python Tools/fetch_ui_fonts.py --check  (nur prüfen: 4 statische TTF und Lizenztexte da, Umlaute und ß darstellbar)"""
import datetime
import glob
import io
import json
import os
import struct
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile

from PIL import ImageFont

ZIEL = "G:/AshLager/Fonts"
DOKU = "G:/Game/docs/reference/lizenzen-schriften.md"
RAW = "https://raw.githubusercontent.com/google/fonts/{ref}/ofl/{fam}/{pfad}"
API = "https://api.github.com/repos/google/fonts/commits?sha={ref}&path=ofl/{fam}/{pfad}&per_page=1"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36"}
PROBE = "ÄÖÜäöüß"
# Ordner, Datei auf der Platte (= Import in Unreal), Familie in google/fonts, Pfad dort (wie im Brief), Gewicht, Schnitt
WUNSCH = [
    ("Oswald", "Oswald-Medium.ttf", "oswald", "static/Oswald-Medium.ttf", 500, "Regular (500)"),
    ("SourceSans3", "SourceSans3-Regular.ttf", "sourcesans3", "static/SourceSans3-Regular.ttf", 400, "Regular (400)"),
    ("SourceSans3", "SourceSans3-Semibold.ttf", "sourcesans3", "static/SourceSans3-SemiBold.ttf", 600, "Bold (600)"),
    ("CormorantGaramond", "CormorantGaramond-Regular.ttf", "cormorantgaramond", "CormorantGaramond-Regular.ttf", 400, "Regular (400)"),
]
# Hersteller-Release, wenn google/fonts eine Familie nie statisch hatte: Repo, Zip-Präfix, Lizenzdatei im Repo
UPSTREAM = {"sourcesans3": ("adobe-fonts/source-sans", "TTF-", "LICENSE.md")}


def holen(url):
    try:
        return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def api(url):
    d = holen(url)
    return json.loads(d) if d else None


def commit_von(ref, fam, pfad):
    """Neuester Commit auf `ref`, der ofl/<fam>/<pfad> berührt (None, wenn die API nichts liefert)."""
    d = api(API.format(ref=ref, fam=fam, pfad=urllib.parse.quote(pfad)))
    return d[0] if d else None


def aus_google(fam, pfad):
    """Statische Datei aus google/fonts: main, master, sonst der Stand vor dem Lösch-Commit."""
    refs = ["main", "master"]
    alt = commit_von("main", fam, pfad)  # letzter Commit, der die Datei berührt hat = meist der Lösch-Commit
    if alt and alt["parents"]:
        refs.append(alt["parents"][0]["sha"])
    for ref in refs:
        daten = holen(RAW.format(ref=ref, fam=fam, pfad=urllib.parse.quote(pfad)))
        if daten is None:
            print(f"  404 google/fonts {ref[:12]} ofl/{fam}/{pfad}")
            continue
        c = commit_von(ref, fam, pfad)
        sha = c["sha"] if c else ref
        lizenz = holen(RAW.format(ref=sha, fam=fam, pfad="OFL.txt"))
        return daten, lizenz, dict(quelle=f"github.com/google/fonts · `ofl/{fam}/{pfad}`", commit=sha,
                                   datum=c["commit"]["committer"]["date"][:10] if c else "?",
                                   art="google/fonts" + ("" if ref in ("main", "master") else ", älterer Repo-Stand"))
    return None


_zips = {}


def aus_upstream(fam, datei):
    """Datei aus dem TTF-Zip des neuesten Hersteller-Release (nur diese eine Datei entpacken)."""
    repo, praefix, lizenzdatei = UPSTREAM[fam]
    if fam not in _zips:
        rel = api(f"https://api.github.com/repos/{repo}/releases/latest")
        asset = next(a for a in rel["assets"] if a["name"].startswith(praefix) and a["name"].endswith(".zip"))
        tag = api(f"https://api.github.com/repos/{repo}/git/ref/tags/{rel['tag_name']}")["object"]
        if tag["type"] == "tag":  # annotiertes Tag → Commit
            tag = api(tag["url"])["object"]
        z = zipfile.ZipFile(io.BytesIO(holen(asset["browser_download_url"])))
        lizenz = holen(f"https://raw.githubusercontent.com/{repo}/{rel['tag_name']}/{lizenzdatei}")
        _zips[fam] = (z, rel, asset, tag["sha"], lizenz)
        print(f"  Release {repo} {rel['tag_name']}: {asset['name']} ({asset['size']} Bytes)")
    z, rel, asset, sha, lizenz = _zips[fam]
    name = next(n for n in z.namelist() if n.endswith("/" + datei) and not n.startswith("__MACOSX"))
    return z.read(name), lizenz, dict(quelle=f"github.com/{repo} · Release {rel['tag_name']} · `{asset['name']}` → `{name}`",
                                      commit=sha, datum=rel["published_at"][:10], art=f"Hersteller-Release ({repo.split('/')[0]})")


def version(pfad):
    """Versions-Text (name-Tabelle, ID 5) aus der TTF lesen, ohne fontTools."""
    d = open(pfad, "rb").read()
    for i in range(struct.unpack(">H", d[4:6])[0]):
        tag, _, off, _ = struct.unpack(">4sIII", d[12 + 16 * i:28 + 16 * i])
        if tag == b"name":
            _, anz, txt = struct.unpack(">HHH", d[off:off + 6])
            for j in range(anz):
                pid, _, _, nid, laenge, o = struct.unpack(">6H", d[off + 6 + 12 * j:off + 18 + 12 * j])
                if nid == 5 and pid == 3:
                    return d[off + txt + o:off + txt + o + laenge].decode("utf-16-be")
    return "?"


def ist_variabel(pfad):
    try:
        ImageFont.truetype(pfad, 20).get_variation_axes()
        return True
    except OSError:
        return False


def umlaut_test(pfad):
    """Breite von „ÄÖÜäöüß“ > 0 und Ä ragt höher als A (Akzent wirklich vorhanden, kein Ersatzkasten)."""
    f = ImageFont.truetype(pfad, 48)
    b = f.getbbox(PROBE)
    return b[2] - b[0] > 0 and f.getbbox("Ä")[1] < f.getbbox("A")[1], b[2] - b[0]


def laden():
    erg = []
    for ordner, datei, fam, pfad, gewicht, schnitt in WUNSCH:
        os.makedirs(f"{ZIEL}/{ordner}", exist_ok=True)
        treffer = aus_google(fam, pfad) or (aus_upstream(fam, datei) if fam in UPSTREAM else None)
        if not treffer:
            sys.exit(f"FEHLER: keine statische Quelle für {ordner}/{datei}")
        daten, lizenz, info = treffer
        ziel = f"{ZIEL}/{ordner}/{datei}"
        open(ziel, "wb").write(daten)
        open(f"{ZIEL}/{ordner}/OFL.txt", "wb").write(lizenz)
        info.update(ordner=ordner, datei=datei, gewicht=gewicht, schnitt=schnitt, groesse=len(daten), version=version(ziel),
                    copyright=lizenz.decode("utf-8").splitlines()[0].strip())
        erg.append(info)
        print(f"  OK  {info['art']}: {ziel} ({len(daten)} Bytes, {info['version']}, Commit {info['commit'][:12]})")
    return erg


def doku(erg):
    z = ["# Schrift-Lizenzen (Interface „Hexer-Grundriss“)", "",
         f"Stand: {datetime.date.today():%d.%m.%Y} · erzeugt von `Tools/fetch_ui_fonts.py` (nicht von Hand ändern, Skript neu laufen lassen) · "
         "Bezug: Plan Paket 13 Task 1, HUD-Vorgabe §3", "",
         "Der Editor importiert genau diese vier statischen Dateien (eine je Schnitt):", "",
         "| Familie | Schnitt für Unreal | Datei in `G:/AshLager/Fonts/` | Herkunft (Repo · Datei) | Commit (Datum) | Version | Lizenz |",
         "|---|---|---|---|---|---|---|"]
    for e in erg:
        z.append(f"| {e['ordner']} | {e['schnitt']} | `{e['ordner']}/{e['datei']}` ({e['groesse'] // 1024} KB) | {e['quelle']} | "
                 f"`{e['commit'][:12]}` ({e['datum']}) | {e['version']} | SIL OFL 1.1 |")
    z += ["", "In Unreal (`/Game/Ash/UI/Style`, angelegt von `Tools/setup_ui_style.py`):", "",
          "| Familie | Font-Asset (Cache Runtime) | Typeface-Eintrag → Font Face |", "|---|---|---|",
          "| Oswald | `F_AshOswald` | „Regular“ → `FF_AshOswald_500` |",
          "| SourceSans3 | `F_AshSourceSans` | „Regular“ → `FF_AshSourceSans_400`, „Bold“ → `FF_AshSourceSans_600` |",
          "| CormorantGaramond | `F_AshCormorant` | „Regular“ → `FF_AshCormorant_400` |"]
    z += ["", "Lizenztext je Ordner: `OFL.txt`, aus derselben Quelle wie die Schrift (google/fonts `OFL.txt` bzw. Adobes "
          "`LICENSE.md` zum Release). Copyright-Vermerke (erste Zeile):", ""]
    z += [f"- **{o}:** {c}" for o, c in dict((e["ordner"], e["copyright"]) for e in erg).items()]
    z += ["", "## Warum statische Dateien und diese Quellen", "",
          "- **Unreal 5.8 lädt bei variablen Schriften nur das Standardgewicht** (Slate/FreeType ohne Achsen-Auswahl; geprüft in "
          "`Engine/Source/Runtime/SlateCore`). Die variablen Dateien aus google/fonts hätten im Spiel Source Sans 3 in 200 "
          "(ExtraLight), Cormorant in 300 (Light) und Oswald in 400 gezeigt statt 400/600, 400 und 500.",
          "- **google/fonts** führt heute nur noch variable Dateien. Oswald und Cormorant Garamond kommen deshalb aus dem letzten "
          "google/fonts-Stand, der die statische Datei noch enthielt (gleiche Quelle, gleiche Lizenz).",
          "- **Source Sans 3** gab es in google/fonts nie statisch. Die beiden Schnitte kommen unverändert aus Adobes eigenem "
          "Release (`adobe-fonts/source-sans`, das google/fonts selbst als Upstream nennt), dieselbe Schrift unter OFL 1.1 "
          "(Ruling Controller 07.10.2026, Option a).", "",
          "## Pflichten aus der SIL Open Font License 1.1", "",
          "- **Lizenztext liegt bei:** `OFL.txt` liegt im selben Ordner wie jede Schrift. Wird das Spiel weitergegeben, gehören "
          "Copyright-Vermerk und Lizenztext mit ins Paket (z. B. Ordner `Licenses/` im Build oder lesbar im Abspann).",
          "- **Nicht einzeln verkaufen:** Die Schriften dürfen mit dem Spiel ausgeliefert, aber nicht allein verkauft werden.",
          "- **Nicht verändern:** Die Dateien werden unverändert in Unreal importiert. Source Sans 3 hat den reservierten Namen "
          "„Source“ (siehe `OFL.txt`): eine veränderte Fassung (Teilmenge, umgerechnet, umbenannt) dürfte diesen Namen nicht tragen.",
          "", "## Credits-Zeile (für `WBP_AshCredits`, später)", "",
          "> Schriften: Oswald (The Oswald Project Authors), Source Sans 3 (Adobe), Cormorant Garamond (The Cormorant Project "
          "Authors / Christian Thalmann) – SIL Open Font License 1.1", ""]
    open(DOKU, "w", encoding="utf-8", newline="\n").write("\n".join(z))
    print(f"  Doku: {DOKU}")


def pruefen():
    fehler = 0
    for ordner, datei, fam, pfad, gewicht, schnitt in WUNSCH:
        p = f"{ZIEL}/{ordner}/{datei}"
        if not os.path.isfile(p):
            print(f"FEHLT  {p}")
            fehler += 1
            continue
        ok, breite = umlaut_test(p)
        variabel = ist_variabel(p)
        fehler += (not ok) + variabel
        print(f"{'OK   ' if ok and not variabel else 'FEHLER'} {p} ({schnitt}, {'variabel!' if variabel else 'statisch'}): "
              f"„{PROBE}“ {breite} px breit bei 48 px")
    for ordner in sorted({w[0] for w in WUNSCH}):
        ok = os.path.isfile(f"{ZIEL}/{ordner}/OFL.txt") and "Open Font License" in open(f"{ZIEL}/{ordner}/OFL.txt", encoding="utf-8").read()
        fehler += not ok
        print(f"{'OK   ' if ok else 'FEHLER'} {ZIEL}/{ordner}/OFL.txt")
    alle = sorted(glob.glob(f"{ZIEL}/*/*.ttf"))
    ok = len(alle) == len(WUNSCH)
    fehler += not ok
    print(f"{'OK   ' if ok else 'FEHLER'} genau {len(WUNSCH)} TTF unter {ZIEL} (gefunden {len(alle)})")
    ok = os.path.isfile(DOKU)
    fehler += not ok
    print(f"{'OK   ' if ok else 'FEHLER'} {DOKU}")
    print(f"{'PASSED' if not fehler else 'FAILED'}: {len(alle)} statische TTF für {len(WUNSCH)} Schnitte, {fehler} Fehler")
    return fehler


if __name__ == "__main__":
    if "--check" not in sys.argv:
        doku(laden())
    sys.exit(1 if pruefen() else 0)
