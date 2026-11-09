"""Deutsche Übersetzungen aus Tools/ash_tables/u4_texte.csv in die PO-Datei des Localization Dashboards (Plan U4a in A3, Aufgabe L4).

Aufruf:
  python -I Tools/po_fuellen.py <Game.po>                 füllt msgstr der vom Dashboard exportierten PO (überschreibt sie)
  python -I Tools/po_fuellen.py <Game.manifest> <Game.po> baut die PO aus dem Gather-Manifest neu (msgctxt "Namespace,Key")
  python -I Tools/po_fuellen.py --pruefen                 Selbstprüfung ohne Dateien
Danach im Dashboard: Import → Compile (de/Game.locres).
Zuordnung über den Quelltext (msgid = EN). Gibt es denselben EN-Text mehrfach (Chest = Kiste/Brust), entscheidet die Spalte
„quelle“ gegen SourceLocation bzw. Pfad; Gegenstandsnamen gelten nur für DT_ItemData. Meldet alle msgid ohne Treffer."""
import csv, json, os, re, sys

LISTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ash_tables", "u4_texte.csv")
ESC = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"}


def esc(s):
    return "".join(ESC.get(c, c) for c in s)


def unesc(s):
    return re.sub(r'\\(.)', lambda m: {"n": "\n", "r": "\r", "t": "\t"}.get(m.group(1), m.group(1)), s)


def norm(s):
    return s.replace("\r\n", "\n").strip().lower()


def liste_laden(pfad=LISTE):
    tab = {}
    for z in csv.DictReader(open(pfad, encoding="utf-8", newline="")):
        if z["en"] and z["de"]:
            tab.setdefault(norm(z["en"]), []).append((z["de"], z["quelle"].split()))
    return tab


def waehlen(kand, ort):
    """Bei mehreren Zeilen mit gleichem EN die passende Quelle; DT_ItemData nur für Pfade aus DT_ItemData."""
    for de, quellen in kand:
        if any(q in ort for q in quellen if not q.startswith("DefaultGame")):
            return de
    rest = [de for de, quellen in kand if quellen != ["DT_ItemData"]]
    return (rest or [kand[0][0]])[0]


def po_fuellen(text, tab):
    """Füllt msgstr in PO-Text. Gibt (neuer Text, gefüllt, ohne Treffer) zurück."""
    bloecke, gefuellt, fehlt = text.replace("\r\n", "\n").split("\n\n"), 0, []
    for i, b in enumerate(bloecke):
        m = re.search(r'^msgid "((?:[^"\\]|\\.)*)"((?:\n"(?:[^"\\]|\\.)*")*)', b, re.M)
        if not m:
            continue
        src = unesc(m.group(1) + "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(2))))
        if not src:
            continue   # Kopf
        kand = tab.get(norm(src))
        if not kand:
            fehlt.append(src)
            continue
        de = waehlen(kand, b)
        b = re.sub(r'^msgstr "(?:[^"\\]|\\.)*"(\n"(?:[^"\\]|\\.)*")*', lambda _: f'msgstr "{esc(de)}"', b, flags=re.M)
        bloecke[i] = b
        gefuellt += 1
    return "\n\n".join(bloecke), gefuellt, fehlt


KOPF = ('msgid ""\nmsgstr ""\n"Project-Id-Version: Game\\n"\n"Language: de\\n"\n"MIME-Version: 1.0\\n"\n'
        '"Content-Type: text/plain; charset=UTF-8\\n"\n"Content-Transfer-Encoding: 8bit\\n"\n"Plural-Forms: nplurals=2; plural=(n != 1);\\n"\n')


def manifest_zu_po(manifest, tab):
    """Gather-Manifest (JSON) → PO-Text mit gefüllten msgstr."""
    eintraege = []

    def lauf(knoten, ns):
        for kind in knoten.get("Children", []):
            for k in kind.get("Keys", []):
                eintraege.append((ns, k["Key"], k.get("Path", ""), kind["Source"]["Text"]))
        for sub in knoten.get("Subnamespaces", []):
            lauf(sub, sub.get("Namespace", ""))
    lauf(manifest, manifest.get("Namespace", ""))
    teile = [KOPF]
    for ns, key, pfad, src in eintraege:
        ctx = esc(ns.replace(",", "\\,") + "," + key)
        teile.append(f'#. Key:\t{key}\n#. SourceLocation:\t{pfad}\n#: {pfad}\nmsgctxt "{ctx}"\nmsgid "{esc(src)}"\nmsgstr ""\n')
    return po_fuellen("\n".join(teile), tab)


def lesen(pfad):
    roh = open(pfad, "rb").read()
    return roh.decode("utf-16") if roh[:2] in (b"\xff\xfe", b"\xfe\xff") else roh.decode("utf-8-sig")


def pruefen():
    tab = {"chest": [("Brust", ["W_ArmorPanel"]), ("Kiste", ["DT_ItemData"])], "close map": [("Karte schließen", ["W_Bigmap"])],
           'say "hi"\nnow': [("Sag „hallo“\njetzt", ["W_X"])]}
    po = (KOPF + '\n#. SourceLocation:\t/Game/Ash/Core/Data/Inventory/DT_ItemData.DT_ItemData(Ash_Build_ChestMedium).Name\n'
          'msgctxt "[ABC],K1"\nmsgid "Chest"\nmsgstr ""\n\n#. SourceLocation:\t/Game/Ash/UI/W_ArmorPanel.W_ArmorPanel\n'
          'msgctxt "[ABC],K2"\nmsgid "Chest"\nmsgstr "alt"\n\nmsgctxt ",K3"\nmsgid "Close Map\\r\\n"\nmsgstr ""\n\n'
          'msgctxt ",K4"\nmsgid ""\n"Say \\"hi\\"\\n"\n"now"\nmsgstr ""\n\nmsgctxt ",K5"\nmsgid "Unknown"\nmsgstr ""\n')
    neu, n, fehlt = po_fuellen(po, tab)
    assert n == 4 and fehlt == ["Unknown"], (n, fehlt)
    assert 'msgid "Chest"\nmsgstr "Kiste"' in neu.split("K2")[0], neu
    assert neu.count('msgstr "Brust"') == 1 and 'msgstr "alt"' not in neu
    assert 'msgstr "Karte schließen"' in neu and 'msgstr "Sag „hallo“\\njetzt"' in neu
    man = {"Namespace": "", "Children": [{"Source": {"Text": "Close map"}, "Keys": [{"Key": "K9", "Path": "/Game/Ash/UI/W_Bigmap"}]}],
           "Subnamespaces": [{"Namespace": "AshUI", "Children": [{"Source": {"Text": "Chest"},
                              "Keys": [{"Key": "K8", "Path": "/Game/Ash/Core/Data/Inventory/DT_ItemData.DT_ItemData"}]}]}]}
    neu, n, fehlt = manifest_zu_po(man, tab)
    assert n == 2 and not fehlt and 'msgctxt "AshUI,K8"\nmsgid "Chest"\nmsgstr "Kiste"' in neu and 'msgctxt ",K9"' in neu, neu
    echt = liste_laden()
    assert all(de for v in echt.values() for de, _ in v), "u4_texte.csv hat leere DE"
    print("Selbstprüfung ok;", len(echt), "EN-Texte in der Liste")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--pruefen"]:
        pruefen()
        sys.exit()
    if len(a) not in (1, 2):
        sys.exit(__doc__)
    tab = liste_laden()
    if a[0].endswith(".manifest"):
        neu, n, fehlt = manifest_zu_po(json.loads(lesen(a[0])), tab)
        ziel = a[1] if len(a) == 2 else os.path.join(os.path.dirname(a[0]), "de", "Game.po")
    else:
        neu, n, fehlt = po_fuellen(lesen(a[0]), tab)
        ziel = a[1] if len(a) == 2 else a[0]
    os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
    open(ziel, "w", encoding="utf-8", newline="\n").write(neu)
    print(f"{ziel}: {n} msgstr gefüllt, {len(fehlt)} msgid ohne Treffer in u4_texte.csv")
    for s in fehlt:
        print("  OHNE:", s.replace("\n", "\\n"))
