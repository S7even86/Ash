"""Vorliste aller Oberflächen-Texte (EN = Quelle, DE = Übersetzung) ohne Editor, aus den .uasset-Dateien gelesen.
Maßgeblich bleibt der Gather des Localization Dashboards (Plan U4a in A3, Aufgabe L). Diese Liste füllt danach die PO-Datei.
Aufruf: python -I Tools/ash_tables/u4_texte_bauen.py   (liest H:/ASH/Content, schreibt Tools/ash_tables/u4_texte.csv)
FText im Paket: Base = int8 0, FString Namespace, FString Schlüssel (32 Hex), FString Quelle;
ohne Schlüssel (FText::FromString/ToText(String), nicht übersetzbar) = int8 -1, int32 1, FString."""
import ast, csv, os, re, struct

ROOT = "H:/ASH/Content/Ash"
UEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "u4_uebersetzung.csv")
HIER = os.path.dirname(os.path.abspath(__file__))
KOMPONENTEN = ["BPC_MissionComponent", "BPC_PlayerInventoryComponent", "BPC_SharedActions", "BPC_Player_ExperienceComponent",
               "BPC_AshDialoguePlayer", "BP_PlayerController", "ThirdPersonCharacter", "BPC_AshEinstellungen", "BPC_AshWeltDaten",
               "BPC_ChestInventoryComponent", "BPC_ItemRefinery", "BP_Crafting_Master", "BPC_SocialSystem", "BPC_AI_DataComponent",
               "BP_EnemyCamp", "BPC_AshPlayerInteractionComponent"]
KEY = re.compile(rb"\x21\x00\x00\x00[0-9A-F]{32}\x00")
FEST = re.compile(rb"\xff\x01\x00\x00\x00")
OK = re.compile(r"[\w\s.,:;!?'\"()/%+\-–—…·×»«„“”$&#°<>\[\]{}=*|~@^]+")
META = {"completed", "default", "appearance", "style", "behavior", "interaction", "content", "notify", "notification",
        "notification name", "multiplayer", "widgets references", "mission timer", "minimap system", "quest database", "screen",
        "minimap", "text block", "textblock", "button", "events", "variables", "functions", "graph", "config", "debug"}
DE_WORT = re.compile(r"[äöüÄÖÜß]|\b(der|die|das|und|nicht|mit|für|ist|du|dein|deine|noch|nur|ein|eine|zu|im|auf|wird|kein|"
                     r"alles|aus|bei|nach|vom|zum|zur|wie|oder|hier|jetzt|Welt|Spiel|Freund|Laden|Speichern|Zurück|Weiter|Beenden)\b")


def fstr(d, i):
    n = struct.unpack_from("<i", d, i)[0]
    i += 4
    if 0 < n < 2000:
        return d[i:i + n - 1].decode("latin-1")
    if -2000 < n < 0:
        return d[i:i - 2 * n - 2].decode("utf-16-le")
    raise ValueError


def lesen(path):
    d = open(path, "rb").read()
    out = []
    for m in KEY.finditer(d):
        try:
            s = fstr(d, m.end())
        except Exception:
            continue
        ns_paket = d[max(0, m.start() - 40):m.start()].rstrip(b"\x00").endswith(b"]")
        out.append((s, "ja", ns_paket))
    for m in FEST.finditer(d):
        try:
            s = fstr(d, m.end())
        except Exception:
            continue
        b = s.encode("latin-1", "ignore")
        if d.count(struct.pack("<i", len(b) + 1) + b + b"\x00") == 0:   # steht nicht in der Namenstabelle: echter fester Text
            out.append((s, "nein", False))
    return out


def sauber(s):
    s = s.strip()
    if not (1 < len(s) < 400) or not OK.fullmatch(s) or not re.search(r"[A-Za-zÄÖÜäöü]{2}", s):
        return None
    if s.lower() in META or re.fullmatch(r"[A-Za-z]+(_[A-Za-z0-9]+)+|[A-Z][a-z]+[A-Z]\w*|[A-Za-z]+_?\d+", s):
        return None   # Widget-, Variablen- und Knotennamen
    return s


def beschreibungen(ids):
    """Beschreibungen der Gegenstände mit Sinn „ok“ aus dem Tabellen-Export (Text aus NSLOCTEXT, \\' → ')."""
    csv.field_size_limit(10 ** 8)
    out = set()
    for z in csv.DictReader(open("H:/ASH/Saved/m0/ist/DT_ItemData.csv", encoding="utf-8-sig", newline="")):
        m = re.match(r'NSLOCTEXT\(".*?", ".*?", "(.*)"\)$', z["Description"], re.S)
        if z["---"] in ids and m and m.group(1).strip():
            out.add(m.group(1).replace("\\'", "'").replace('\\"', '"'))
    return sorted(out)


def skript_texte():
    """Deutsche Texte, die U4b per Skript in Bäume und Graphen schrieb (Graph-Literale sind oft FString → nicht übersetzbar)."""
    src = open(os.path.join(HIER, "..", "u4b_menue.py"), encoding="utf-8").read()
    kand = set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            v = n.value
            kand.update(re.findall(r'"([^"\n]{2,300})"', v) if ("Variables|" in v or "(fn " in v or "Widget|" in v) else [v])
    out = set()
    for s in kand:
        s = s.strip()
        if re.match(r'(\w+\)\s*)?"', s):   # Bruchstück aus einem DSL-Text: EText) "…")) bzw. "…")
            s = re.sub(r'^(\w+\)\s*)?"', "", s).rstrip('")').strip()
        if not (2 <= len(s) <= 300) or "\n" in s or re.search(r"/Game/|/Script/|\||_[A-Za-z]|\.py|[<>=]{2}|\b[A-Z][a-z]+[A-Z]\w*", s):
            continue
        if DE_WORT.search(s) and re.search(r"[A-Za-zÄÖÜäöü]{3}", s) and not re.search(r"\b(def|import|print|unreal|self|Abschnitt|Skript|Graph)\b", s):
            out.add(s)
    return out


def main():
    sicht = {z["widget"]: z["sichtbar"] for z in csv.DictReader(open(f"{HIER}/u4_alle_fenster.csv", encoding="utf-8"))}
    de_en, en_de = {}, {}
    for z in csv.DictReader(open(f"{HIER}/ash_ui_strings.csv", encoding="utf-8")):
        de_en.setdefault(z["de"].strip().lower(), z["en"].strip())
        en_de.setdefault(z["en"].strip().lower(), z["de"].strip())
    ueb = list(csv.DictReader(open(UEB, encoding="utf-8"))) if os.path.exists(UEB) else []   # L3, von Hand gepflegt, geht vor
    gg = {z["en"]: z["de"] for z in ueb if z["bereich"] == "DT_ItemData"}
    hinw = {(z["en"] or z["de"]).lower(): z["hinweis"] for z in ueb if z["hinweis"]}
    hinw.update({z["de"].lower(): z["hinweis"] for z in ueb if z["hinweis"] and z["de"]})
    for z in ueb:
        if z["bereich"] == "" and z["en"] and z["de"]:
            de_en[z["de"].strip().lower()] = z["en"].strip()
            en_de[z["en"].strip().lower()] = z["de"].strip()
    dateien = {}
    for dd, _, fs in os.walk(f"{ROOT}/UI"):
        for f in fs:
            if f.endswith(".uasset"):
                dateien[f[:-7]] = os.path.join(dd, f)
    for dd, _, fs in os.walk(ROOT):
        for f in fs:
            if f[:-7] in KOMPONENTEN and f.endswith(".uasset"):
                dateien[f[:-7]] = os.path.join(dd, f)
    zeilen = {}   # Quelltext -> Eintrag
    for name, p in sorted(dateien.items()):
        if name not in sicht and name not in KOMPONENTEN:
            continue   # Schriften, Texturen, Strukturen im UI-Ordner
        if sicht.get(name, "ja") == "nein":
            continue
        for s, lok, paket in lesen(p):
            s = sauber(s)
            if not s or (name in KOMPONENTEN and lok == "ja" and not paket):
                continue   # in Komponenten sind Texte ohne Paket-Namensraum Editor-Kategorien
            e = zeilen.setdefault(s, {"quelle": set(), "lok": set()})
            e["quelle"].add(name)
            e["lok"].add(lok)
    ini = open("H:/ASH/Config/DefaultGame.ini", encoding="utf-8", errors="replace").read()
    for k, s in re.findall(r'NSLOCTEXT\("ULSLoadingScreen", "(AshTip\d+)", "([^"]+)"\)', ini):
        zeilen.setdefault(s, {"quelle": set(), "lok": set()})["quelle"].add("DefaultGame.ini " + k)
        zeilen[s]["lok"].add("ja")
    sinn = [z for z in csv.DictReader(open(f"{HIER}/sinn_pruefung.csv", encoding="utf-8-sig")) if z["urteil"] == "ok"]
    namen = sorted({z["name"].strip() for z in sinn if z["name"].strip()})   # Gegenstandsnamen (S7even 09.11.: übersetzen), nur Sinn „ok“
    namen_ids = {z["id"] for z in sinn}
    for z in csv.DictReader(open(f"{HIER}/u4_graph_texte.csv", encoding="utf-8", newline="")):   # Graph-Literale (u4_graph_texte_bauen.py zuerst)
        for s in filter(None, (t.strip() for t in z["text"].split(" | "))):
            e = zeilen.setdefault(s, {"quelle": set(), "lok": set()})
            e["quelle"].add(z["widget"])
            e["lok"].add("prüfen")
    for s in skript_texte():
        if s not in zeilen:
            zeilen[s] = {"quelle": {"u4b_menue.py"}, "lok": {"prüfen"}}
    raus = []
    for s, e in zeilen.items():
        sk = s.replace("\r\n", "\n").lower()   # Assets haben Windows-Umbrüche, die Übersetzungsdatei nicht
        if hinw.get(sk, "").startswith("raus"):
            continue   # Skript-Meldungen aus u4b_menue.py, kein Spieltext
        ist_de = bool(DE_WORT.search(s)) or sk in de_en
        if ist_de:
            en, de = de_en.get(sk, ""), s
        else:
            en, de = s, en_de.get(sk, "")
        hinweis = [hinw[sk]] if sk in hinw else []
        if "$" in s:
            hinweis.append("Paket-Rest $")
        if re.search(r"UMPS|UMSE|Dreamrise", s, re.I):
            hinweis.append("Paketname")
        lok = "prüfen" if e["lok"] == {"prüfen"} else ("nein" if e["lok"] == {"nein"} else ("teils" if len(e["lok"]) > 1 else "ja"))
        sv = "ja" if any(sicht.get(q, "ja") == "ja" for q in e["quelle"]) else "unklar"   # Komponenten, ini und Skript zählen als sichtbar
        raus.append({"en": en, "de": de, "heute": "de" if ist_de else "en", "uebersetzbar": lok, "sichtbar": sv,
                     "quelle": " ".join(sorted(e["quelle"])), "hinweis": "; ".join(hinweis)})
    for s in namen:   # eigene Zeilen, auch wenn derselbe Text in der Oberfläche steht (Chest = Kiste, nicht Brust)
        raus.append({"en": s, "de": gg.get(s) or en_de.get(s.lower(), ""), "heute": "en", "uebersetzbar": "nein", "sichtbar": "ja", "quelle": "DT_ItemData",
                     "hinweis": "; ".join(filter(None, ["Name heute ohne Schlüssel (L2)", hinw.get(s.lower(), "") if s in gg else ""]))})
    for s in beschreibungen(namen_ids):   # haben Schlüssel (NSLOCTEXT), Quelle: Export H:/ASH/Saved/m0/ist (m0_export.py)
        raus.append({"en": s, "de": gg.get(s, ""), "heute": "en", "uebersetzbar": "ja", "sichtbar": "ja", "quelle": "DT_ItemData",
                     "hinweis": hinw.get(s.lower(), "Beschreibung")})
    raus.sort(key=lambda r: (r["quelle"].split(" ")[0], r["en"] or r["de"]))
    with open(f"{HIER}/u4_texte.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["en", "de", "heute", "uebersetzbar", "sichtbar", "quelle", "hinweis"], lineterminator="\n")
        w.writeheader()
        w.writerows(raus)
    n = len(raus)
    print(f"Texte {n}: heute deutsch {sum(r['heute'] == 'de' for r in raus)}, englisch {sum(r['heute'] == 'en' for r in raus)}; "
          f"EN fehlt {sum(not r['en'] for r in raus)}, DE fehlt {sum(not r['de'] for r in raus)}; "
          f"nicht übersetzbar (ohne Schlüssel) {sum(r['uebersetzbar'] == 'nein' for r in raus)}, teils {sum(r['uebersetzbar'] == 'teils' for r in raus)}; "
          f"Paket-Reste {sum('Paket' in r['hinweis'] for r in raus)}; Gegenstandsnamen {len(namen)}, Beschreibungen {sum(r['uebersetzbar'] == 'ja' and r['quelle'] == 'DT_ItemData' for r in raus)}")


if __name__ == "__main__":
    main()
