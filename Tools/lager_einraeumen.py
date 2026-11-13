"""Unreal-Pakete aus J:\\Assets in ein Lager-Projekt einräumen (Dateiebene, ohne Editor).

Aufruf:  python Tools/lager_einraeumen.py <Ziel-Content> <Quelle> [<Quelle> ...] [--los]
Ohne --los nur Plan ausgeben. Quelle = Kategorie-Ordner (z. B. J:\\Assets\\Requisiten).

Je Paket (Zip, entpackter Ordner, .rar/.7z ohne entpackten Nachbarn):
- liegt ein Ordner "Content" über den .uasset-Dateien: dessen Inhalt nach Ziel-Content
- sonst: /Game/<Name>/ aus den .uasset-Dateien lesen und ab dem Ordner <Name> kopieren
Nichts wird überschrieben; Doppel kommen ins Protokoll. Pakete aus Zips in Zips
(Plugins mit Engine-Versionen) und reine FBX/GLB werden nur gemeldet.
"""
import collections, os, re, shutil, subprocess, sys, tempfile, zipfile

SEVENZIP = r"C:\Program Files\7-Zip\7z.exe"
SKIP_TOP = {"Developers", "Collections"}
UE_ENDUNGEN = (".uasset", ".umap", ".uexp", ".ubulk", ".uptnl")
GAME_RE = re.compile(rb"/Game/([A-Za-z0-9_\-]+)/")


class Quelle:
    """Gemeinsame Sicht auf Zip und Ordner: Liste relativer Pfade + Lesen/Kopieren."""

    def __init__(self, pfad):
        self.pfad = pfad
        if pfad.lower().endswith(".zip"):
            self.zip = zipfile.ZipFile(pfad)
            self.namen = [n for n in self.zip.namelist() if not n.endswith("/")]
        else:
            self.zip = None
            self.namen = [os.path.relpath(os.path.join(r, f), pfad).replace("\\", "/")
                          for r, _, fs in os.walk(pfad) for f in fs]

    def lesen(self, name, n=200_000):
        if self.zip:
            with self.zip.open(name) as f:
                return f.read(n)
        with open(os.path.join(self.pfad, name), "rb") as f:
            return f.read(n)

    def kopieren(self, name, ziel):
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        if self.zip:
            with self.zip.open(name) as s, open(ziel, "wb") as d:
                shutil.copyfileobj(s, d, 1 << 20)
        else:
            shutil.copy2(os.path.join(self.pfad, name), ziel)

    def groesse(self, name):
        if self.zip:
            return self.zip.getinfo(name).file_size
        return os.path.getsize(os.path.join(self.pfad, name))


def wurzel(q, ua):
    """Gibt (Präfix, Hinweis) für einen Teil von ua zurück: alles unter Präfix gehört nach Content."""
    mit_content = [n for n in ua if "/Content/" in "/" + n]
    if mit_content:
        praefixe = {("/" + n)[1:("/" + n).index("/Content/") + 9] for n in mit_content}
        return min(praefixe, key=len), None
    zaehler = collections.Counter()
    for n in ua[:40]:
        zaehler.update(m.decode() for m in GAME_RE.findall(q.lesen(n)))
    for name, _ in zaehler.most_common():
        treffer = [n for n in ua if ("/" + n).find("/" + name + "/") >= 0]
        if len(treffer) >= len(ua) * 0.5:
            i = ("/" + treffer[0]).index("/" + name + "/")
            return treffer[0][:i], name
    return None, f"unklar ({zaehler.most_common(3)})"


def wurzeln(q):
    """Alle Präfixe eines Pakets (ein Ordner kann mehrere Pakete enthalten)."""
    rest = [n for n in q.namen if n.lower().endswith((".uasset", ".umap"))]
    if not rest:
        return [], ["keine .uasset"]
    praefixe, hinweise = [], []
    while rest:
        p, h = wurzel(q, rest)
        if p is None:
            hinweise.append(f"{len(rest)} Dateien {h}: {rest[0]}")
            break
        praefixe.append((p, h))
        hinweise.append(f"/Game/{h}" if h else "Content-Ordner")
        rest = [n for n in rest if not n.startswith(p + (h + "/" if h else ""))]
    return praefixe, hinweise


def pakete(kategorie):
    """Alle Paket-Quellen einer Kategorie (eine Ebene Unterordner)."""
    for sub in sorted(os.listdir(kategorie)):
        sp = os.path.join(kategorie, sub)
        if not os.path.isdir(sp):
            continue
        for e in sorted(os.listdir(sp)):
            p = os.path.join(sp, e)
            # Ordner nur mit Zip darin (kein entpackter Inhalt): die Zips selbst nehmen
            if os.path.isdir(p) and not any(f.lower().endswith((".uasset", ".umap"))
                                            for _, _, fs in os.walk(p) for f in fs):
                zips = [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith(".zip")]
                if zips:
                    yield from zips
                    continue
            yield p


def entpackte_quelle(p):
    """Ordner mit Archiv + entpacktem Inhalt: den entpackten Teil nehmen."""
    if os.path.isdir(p):
        return p
    if p.lower().endswith((".rar", ".7z")):
        return "ARCHIV"
    if p.lower().endswith(".zip"):
        return p
    return None


def einraeumen(ziel, q, praefix, los, log):
    """praefix = (Pfad-Präfix, Paketordner oder None für Content-Ordner)."""
    p, top = praefix
    neu = doppel = 0
    for n in q.namen:
        if not n.startswith(p + (top + "/" if top else "")) or not n.lower().endswith(UE_ENDUNGEN):
            continue
        rel = n[len(p):]
        if rel.split("/")[0] in SKIP_TOP:
            continue
        assert rel and not rel.startswith(("/", "\\")) and ".." not in rel.split("/"), rel
        zp = os.path.join(ziel, rel)
        if os.path.exists(zp):
            if os.path.getsize(zp) != q.groesse(n):
                log.append(f"  DOPPEL anders: {rel}")
            doppel += 1
            continue
        if los:
            q.kopieren(n, zp)
        neu += 1
    return neu, doppel


def main():
    args = [a for a in sys.argv[1:] if a != "--los"]
    los = "--los" in sys.argv
    ziel, kategorien = args[0], args[1:]
    log, gemeldet = [], []
    for kat in kategorien:
        for p in pakete(kat):
            name = os.path.relpath(p, kat)
            src = entpackte_quelle(p)
            if src is None:
                gemeldet.append(f"EINZELDATEI {name}")
                continue
            tmp = None
            if src == "ARCHIV":
                if os.path.isdir(os.path.splitext(p)[0]):
                    continue  # entpackter Nachbar wird als Ordner behandelt
                if not los:
                    gemeldet.append(f"ARCHIV (wird entpackt) {name}")
                    continue
                tmp = tempfile.mkdtemp(dir=os.path.dirname(ziel.rstrip("\\/")), prefix="_entpack_")
                subprocess.run([SEVENZIP, "x", "-y", f"-o{tmp}", p], check=True, stdout=subprocess.DEVNULL)
                src = tmp
            q = Quelle(src)
            if q.zip and all(n.lower().endswith(".zip") for n in q.namen):
                gemeldet.append(f"ZIP-IN-ZIP (Plugin?) {name}: {q.namen}")
                continue
            praefixe, hinweise = wurzeln(q)
            if not praefixe:
                gemeldet.append(f"NICHT EINGERÄUMT {name}: {hinweise}")
            elif len(hinweise) > len(praefixe):
                gemeldet.append(f"TEILWEISE {name}: {hinweise[-1]}")
            for praefix, hinweis in zip(praefixe, hinweise):
                neu, doppel = einraeumen(ziel, q, praefix, los, log)
                ziele = [praefix[1]] if praefix[1] else sorted({n[len(praefix[0]):].split("/")[0] for n in q.namen
                                                                 if n.startswith(praefix[0]) and n.lower().endswith(UE_ENDUNGEN)})
                print(f"{'OK  ' if los else 'PLAN'} {name} -> {ziele[:6]} | {hinweis} | neu {neu}, schon da {doppel}")
            if tmp:
                shutil.rmtree(tmp, ignore_errors=True)
    print("\n".join(["", "Gemeldet:"] + gemeldet + ["", "Doppel mit anderer Größe:"] + log[:200]))


if __name__ == "__main__":
    main()
