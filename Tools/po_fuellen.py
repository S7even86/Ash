"""Deutsche Übersetzungen aus Tools/ash_tables/u4_texte.csv in die PO-Datei des Localization Dashboards (Plan U4a in A3, Aufgabe L4).

Aufruf:
  python -I Tools/po_fuellen.py <Game.po>                 füllt msgstr der vom Dashboard exportierten PO (überschreibt sie)
  python -I Tools/po_fuellen.py <Game.manifest> <Game.po> baut die PO aus dem Gather-Manifest neu (msgctxt "Namespace,Key")
  python -I Tools/po_fuellen.py --beide [Quelle] [Ziel]   liest <Quelle>/en|de/Game.po (Standard H:/ASH/Content/Localization/Game, nur lesen),
                                                          schreibt <Ziel>/en_Game.po und de_Game.po (Standard H:/ASH/Saved/qa/loc) + je _ohne_treffer.csv
      en: deutsche Quelle (u4_texte heute=de, ash_st_texte_ersatz „heute“) -> msgstr = Englisch; englische Quelle -> msgstr leer (Quelle gilt)
      de: englische Quelle -> Deutsch, deutsche Quelle -> msgstr = msgid, ST_AshUI (auch src:-Keys) -> Spalte de
  python -I Tools/po_fuellen.py --pruefen                 Selbstprüfung ohne Dateien
Danach im Dashboard: Import → Compile (de/Game.locres).
Zuordnung über den Quelltext (msgid = EN); Einträge der String-Tabelle (msgctxt "ST_AshUI,<Key>") über den Key aus ash_st_texte.csv. Gibt es denselben EN-Text mehrfach (Chest = Kiste/Brust), entscheidet die Spalte
„quelle“ gegen SourceLocation bzw. Pfad; Gegenstandsnamen gelten nur für DT_ItemData. Schreibt die msgid ohne Treffer nach <Ziel>_ohne_treffer.csv (msgid, msgctxt, quelle)."""
import csv, json, os, re, sys

LISTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ash_tables", "u4_texte.csv")
ST_CSV = os.path.join(os.path.dirname(LISTE), "ash_st_texte.csv")   # String-Tabelle ST_AshUI (ash_st_texte_bauen.py)
ST_NS = "ST_AshUI"
ESC = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"}


def esc(s):
    return "".join(ESC.get(c, c) for c in s)


def unesc(s):
    return re.sub(r'\\(.)', lambda m: {"n": "\n", "r": "\r", "t": "\t"}.get(m.group(1), m.group(1)), s)


def norm(s):
    return s.replace("\r\n", "\n").strip().lower()


def st_laden(pfad=ST_CSV):
    """Key -> DE aus ash_st_texte.csv (leer, wenn es die Datei nicht gibt)."""
    if not os.path.exists(pfad):
        return {}
    return {z["Key"]: z["de"] for z in csv.DictReader(open(pfad, encoding="utf-8", newline="")) if z["de"]}


def liste_laden(pfad=LISTE):
    """EN (norm) -> [(DE, Quellen)]. Bereich „@<Teil der SourceLocation>“ in u4_uebersetzung.csv gilt nur dort (Kompass E = O)."""
    tab = {}
    zeilen = list(csv.DictReader(open(pfad, encoding="utf-8", newline="")))
    for z in zeilen:
        if z["en"] and z["de"]:
            tab.setdefault(norm(z["en"]), []).append((z["de"], z["quelle"].split()))
    ueb = os.path.join(os.path.dirname(pfad), "u4_uebersetzung.csv")   # auch Texte, die nur das Gather kennt (Quests, Fertigkeiten …)
    if os.path.exists(ueb):
        for z in csv.DictReader(open(ueb, encoding="utf-8", newline="")):
            if z["en"] and z["de"] and (norm(z["en"]) not in tab or z["bereich"].startswith("@")):
                tab.setdefault(norm(z["en"]), []).append((z["de"], z["bereich"].split()))
    for k, (de, _) in de_quellen_laden().items():   # Quelle noch deutsch (vor L2): msgstr = derselbe deutsche Text
        if k not in tab:
            tab[k] = [(de, [])]
    return tab


ERSATZ = os.path.join(os.path.dirname(LISTE), "ash_st_texte_ersatz.csv")


def de_quellen_laden():
    """Texte, die heute noch deutsch im Spiel stehen: norm(DE) -> (DE, EN). Aus u4_texte (heute=de) und ash_st_texte_ersatz.csv (heute)."""
    out = {}
    if os.path.exists(ERSATZ) and os.path.exists(ST_CSV):   # zuerst die String-Tabelle, damit EN dort und in der PO gleich lautet
        en = {z["Key"]: z["SourceString"] for z in csv.DictReader(open(ST_CSV, encoding="utf-8", newline=""))}
        for z in csv.DictReader(open(ERSATZ, encoding="utf-8", newline="")):
            if z["key"] in en and norm(z["heute"]) != norm(en[z["key"]]) and "ToText" not in z["heute"]:
                out.setdefault(norm(z["heute"]), (z["heute"], en[z["key"]]))
    for z in csv.DictReader(open(LISTE, encoding="utf-8", newline="")):
        if z["heute"] == "de" and z["de"] and z["en"] and norm(z["de"]) != norm(z["en"]):   # gleich geschrieben = englische Quelle
            out.setdefault(norm(z["de"]), (z["de"], z["en"]))
    return out


FENSTER = os.path.join(os.path.dirname(LISTE), "u4_alle_fenster.csv")
SINN = os.path.join(os.path.dirname(LISTE), "sinn_pruefung.csv")
PLATZHALTER = {"Text Block", "Player1", "Ash", "Manual Weather State"}


def einordnen(src, quelle, _c={}):
    """Für msgid ohne Treffer: nie sichtbar / gleich lassen (mit Grund) oder übersetzen."""
    if not _c:
        _c["nein"] = {z["widget"] for z in csv.DictReader(open(FENSTER, encoding="utf-8")) if z["sichtbar"] == "nein"}
        _c["ok"] = {z["id"] for z in csv.DictReader(open(SINN, encoding="utf-8-sig")) if z["urteil"] == "ok"}
    asset = quelle.split(".")[0].split("/")[-1].split("(")[0]
    if asset in _c["nein"]:
        return "nie sichtbar: Fenster laut u4_alle_fenster.csv nicht sichtbar"
    if asset == "DT_ItemData" and quelle.split(".")[2] not in _c["ok"]:
        return "nie sichtbar: Gegenstand ohne Sinn-Prüfung ok"
    if asset.startswith("E_"):
        return "nie sichtbar: Enum-Anzeigename, nur im Editor"
    if asset.startswith("IA_"):
        return "nie sichtbar: Eingabe-Aktion, nur im Paket-Tastenmenü (aus); die Ash-Hilfe hat eigene Texte"
    if asset.startswith("L_"):
        return "nie sichtbar: Editor-Einstellung in der Karte"
    if "Dreamrise" in src:
        return "Paket-Name: in Aufgabe 10i entfernen, nicht übersetzen"
    if src in PLATZHALTER or not re.search(r"[A-Za-zÄÖÜäöü]{2}", src):
        return "gleich lassen: Zahl, Zeichen, Taste, Spielname oder Platzhalter, zur Laufzeit gesetzt"
    return "übersetzen"


def waehlen(kand, ort):
    """Bei mehreren Zeilen mit gleichem EN die passende Quelle; DT_ItemData und „@…“ nur dort. None = keine passende."""
    for de, quellen in kand:
        if any(q.lstrip("@") in ort for q in quellen if not q.startswith("DefaultGame")):
            return de
    rest = [de for de, quellen in kand if quellen != ["DT_ItemData"] and not any(q.startswith("@") for q in quellen)]
    if rest:
        return rest[0]
    return None if all(any(q.startswith("@") for q in quellen) for _, quellen in kand) else kand[0][0]


MSGID = re.compile(r'^msgid "((?:[^"\\]|\\.)*)"((?:\n"(?:[^"\\]|\\.)*")*)', re.M)
MSGSTR = re.compile(r'^msgstr "((?:[^"\\]|\\.)*)"((?:\n"(?:[^"\\]|\\.)*")*)', re.M)


def zusammen(m):
    return unesc(m.group(1) + "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(2))))


def bloecke_fuellen(text, finde):
    """finde(src, ns, key, block) -> neuer msgstr | None (ohne Treffer) | False (unverändert, kein Fehlen)."""
    bloecke, gefuellt, fehlt = text.replace("\r\n", "\n").split("\n\n"), 0, []
    for i, b in enumerate(bloecke):
        m = MSGID.search(b)
        if not m or not zusammen(m):
            continue   # Kopf
        src = zusammen(m)
        ctx = re.search(r'^msgctxt "((?:[^"\\]|\\.)*)"', b, re.M)
        ctxt = unesc(ctx.group(1)) if ctx else ""
        ns, _, key = ctxt.partition(",")
        neu = finde(src, ns, key.replace("\\,", ","), b)
        if neu is False:
            continue
        if neu is None:
            ort = re.search(r"^#\. SourceLocation:\s*(.+)$", b, re.M)
            fehlt.append((src, ctxt, ort.group(1).strip() if ort else ""))
            continue
        bloecke[i] = MSGSTR.sub(lambda _: f'msgstr "{esc(neu)}"', b)
        gefuellt += 1
    return "\n\n".join(bloecke), gefuellt, fehlt


def po_fuellen(text, tab, st=None):
    """Füllt msgstr (de) in PO-Text. Gibt (neuer Text, gefüllt, ohne Treffer) zurück."""
    def finde(src, ns, key, b):
        if ns == ST_NS:   # String-Tabelle ST_AshUI: Zuordnung über den Key, nicht über den Text
            return (st or {}).get(key)
        kand = tab.get(norm(src))
        return waehlen(kand, b) if kand else None
    return bloecke_fuellen(text, finde)


def sieht_deutsch_aus(src, b, en_bekannt=()):
    # ponytail: Umlaute oder Ash-eigenes Widget (U4b-Graphen mit deutscher Quelle); Paket-Texte, bekanntes Englisch und Zeichen gelten als englisch
    if norm(src) in en_bekannt or not re.search(r"[A-Za-zÄÖÜäöü]{2}", src):
        return False
    return bool(re.search(r"[äöüÄÖÜß„“]", src)) or "/WBP_Ash" in b


def en_bekannt_laden():
    """norm(EN) aus u4_texte (Spalte en) und ash_st_texte (SourceString)."""
    s = {norm(z["en"]) for z in csv.DictReader(open(LISTE, encoding="utf-8", newline="")) if z["en"]}
    if os.path.exists(ST_CSV):
        s |= {norm(z["SourceString"]) for z in csv.DictReader(open(ST_CSV, encoding="utf-8", newline=""))}
    return s


def po_fuellen_en(text, de_en, en_bekannt=()):
    """en-PO: deutsche Quelle -> msgstr = Englisch; englische Quelle und ST_AshUI -> msgstr leer (Quelle gilt). Ohne Treffer = deutsch ohne EN."""
    def finde(src, ns, key, b):
        en = de_en.get(norm(src))
        if en is not None and ns != ST_NS:
            return en[1]
        return None if ns != ST_NS and sieht_deutsch_aus(src, b, en_bekannt) else ""
    return bloecke_fuellen(text, finde)


def zaehlen(text):
    """(msgstr gefüllt, msgstr leer) ohne Kopf."""
    voll = leer = 0
    for b in text.split("\n\n"):
        m, s = MSGID.search(b), MSGSTR.search(b)
        if m and s and zusammen(m):
            voll, leer = (voll + 1, leer) if zusammen(s) else (voll, leer + 1)
    return voll, leer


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


QUELLE_ORDNER = "H:/ASH/Content/Localization/Game"   # nur lesen
ZIEL_ORDNER = "H:/ASH/Saved/qa/loc"


def liste_schreiben(liste, fehlt):
    from collections import Counter
    with open(liste, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["msgid", "msgctxt", "SourceLocation", "einordnung"])
        w.writerows([*e, einordnen(e[0], e[2])] for e in fehlt)
    print(" ", os.path.basename(liste), dict(Counter(einordnen(e[0], e[2]).split(":")[0] for e in fehlt)))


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
    assert n == 4 and fehlt == [("Unknown", ",K5", "")], (n, fehlt)
    assert 'msgid "Chest"\nmsgstr "Kiste"' in neu.split("K2")[0], neu
    assert neu.count('msgstr "Brust"') == 1 and 'msgstr "alt"' not in neu
    assert 'msgstr "Karte schließen"' in neu and 'msgstr "Sag „hallo“\\njetzt"' in neu
    man = {"Namespace": "", "Children": [{"Source": {"Text": "Close map"}, "Keys": [{"Key": "K9", "Path": "/Game/Ash/UI/W_Bigmap"}]}],
           "Subnamespaces": [{"Namespace": "AshItems", "Children": [{"Source": {"Text": "Chest"},
                              "Keys": [{"Key": "K8", "Path": "/Game/Ash/Core/Data/Inventory/DT_ItemData.DT_ItemData"}]}]}]}
    neu, n, fehlt = manifest_zu_po(man, tab)
    assert n == 2 and not fehlt and 'msgctxt "AshItems,K8"\nmsgid "Chest"\nmsgstr "Kiste"' in neu and 'msgctxt ",K9"' in neu, neu
    tab2 = {"e": [("O", ["@W_Minimap_C:WidgetTree.txtNorth_2"])]}
    po2 = ('#. SourceLocation:\t/Game/Ash/UI/W_Minimap.W_Minimap_C:WidgetTree.txtNorth_2.Text\nmsgctxt ",A"\nmsgid "E"\nmsgstr ""\n\n'
           '#. SourceLocation:\t/Game/Ash/UI/W_PlayerInteraction.W_PlayerInteraction_C:WidgetTree.InputText.Text\nmsgctxt ",B"\nmsgid "E"\nmsgstr ""\n')
    neu, n, fehlt = po_fuellen(po2, tab2)
    assert n == 1 and neu.count('msgstr "O"') == 1 and [f[1] for f in fehlt] == [",B"], (n, fehlt)
    assert einordnen("E", fehlt[0][2]).startswith("gleich lassen") and einordnen("Floor", "/Game/Ash/X/E_BuildingPart.E_BuildingPart.D").startswith("nie")
    po3 = ('msgctxt "ST_AshUI,shop.total"\nmsgid "Total: {0} coins"\nmsgstr ""\n\nmsgctxt "ST_AshUI,fehlt.key"\nmsgid "Close map"\nmsgstr ""\n')
    neu, n, fehlt = po_fuellen(po3, {"close map": [("Karte schließen", [])]}, {"shop.total": "Summe: {0} Münzen"})
    assert n == 1 and 'msgstr "Summe: {0} Münzen"' in neu and fehlt == [("Close map", "ST_AshUI,fehlt.key", "")], (n, fehlt)   # ST nur über Key
    po4 = ('#. SourceLocation:\t/Game/Ash/UI/WBP_AshSettings.X\nmsgctxt "[A],1"\nmsgid "Rucksack"\nmsgstr "Rucksack"\n\n'
           'msgctxt "[A],2"\nmsgid "Close map"\nmsgstr "Close map"\n\nmsgctxt "[A],3"\nmsgid "Größe"\nmsgstr "Größe"\n\n'
           '#. SourceLocation:\t/Game/Ash/UI/WBP_AshCoop.X\nmsgctxt "[A],4"\nmsgid "Freunde"\nmsgstr ""\n\n'
           'msgctxt "ST_AshUI,src:Yes\\\\, go"\nmsgid "Yes, go"\nmsgstr ""\n')
    neu, n, fehlt = po_fuellen_en(po4, {"rucksack": ("Rucksack", "Backpack")})
    assert 'msgid "Rucksack"\nmsgstr "Backpack"' in neu and 'msgid "Close map"\nmsgstr ""' in neu, neu
    assert [f[0] for f in fehlt] == ["Größe", "Freunde"] and zaehlen(neu) == (2, 3), (fehlt, zaehlen(neu))
    neu, n, fehlt = po_fuellen(po4, {}, {"src:Yes, go": "Ja, los"})
    assert 'msgstr "Ja, los"' in neu and n == 1, neu   # Komma im Key (UE schreibt „\,“)
    echt = liste_laden()
    assert all(de for v in echt.values() for de, _ in v), "u4_texte.csv hat leere DE"
    print("Selbstprüfung ok;", len(echt), "Texte in der Liste;", len(de_quellen_laden()), "deutsche Quellen;", len(st_laden()), "Keys in ash_st_texte.csv")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--pruefen"]:
        pruefen()
        sys.exit()
    if a[:1] == ["--beide"]:
        quelle, ziel = (a[1:] + [QUELLE_ORDNER, ZIEL_ORDNER][len(a) - 1:])[:2]
        os.makedirs(ziel, exist_ok=True)
        tab, st, de_en = liste_laden(), st_laden(), de_quellen_laden()
        for spr in ("en", "de"):
            text = lesen(os.path.join(quelle, spr, "Game.po"))
            neu, n, fehlt = po_fuellen_en(text, de_en, en_bekannt_laden()) if spr == "en" else po_fuellen(text, tab, st)
            datei = os.path.join(ziel, f"{spr}_Game.po")
            open(datei, "w", encoding="utf-8-sig", newline="\n").write(neu)
            liste_schreiben(os.path.splitext(datei)[0] + "_ohne_treffer.csv", fehlt)
            voll, leer = zaehlen(neu)
            print(f"{datei}: {n} msgstr gesetzt; danach {voll} gefüllt, {leer} leer; {len(fehlt)} ohne Treffer")
        sys.exit()
    if len(a) not in (1, 2):
        sys.exit(__doc__)
    tab = liste_laden()
    if a[0].endswith(".manifest"):
        neu, n, fehlt = manifest_zu_po(json.loads(lesen(a[0])), tab)
        ziel = a[1] if len(a) == 2 else os.path.join(os.path.dirname(a[0]), "de", "Game.po")
    else:
        neu, n, fehlt = po_fuellen(lesen(a[0]), tab, st_laden())
        ziel = a[1] if len(a) == 2 else a[0]
    os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
    open(ziel, "w", encoding="utf-8-sig", newline="\n").write(neu)   # mit BOM wie der Export des Dashboards
    liste = os.path.splitext(ziel)[0] + "_ohne_treffer.csv"
    liste_schreiben(liste, fehlt)
    print(f"{ziel}: {n} msgstr gefüllt, {len(fehlt)} msgid ohne Treffer -> {liste}")
