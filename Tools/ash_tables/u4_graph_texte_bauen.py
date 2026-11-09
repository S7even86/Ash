"""L2-Arbeitsliste (Plan U4a in A3): alle Graph-Stellen, die sichtbaren Text als feste Zeichenkette oder über ToText(String) setzen.
Liest die Blueprint-DSL in Tools/u4b_menue.py, Tools/u4a_a3.py und Tools/ash_tables/u4a_*.py (ohne Editor) und schreibt
Tools/ash_tables/u4_graph_texte.csv: datei, zeile, widget, funktion, art, text, en, umstellen. Aufruf: python -I Tools/ash_tables/u4_graph_texte_bauen.py
Grenze: Widget je Zeile aus (Variables|W…|…), {V…}-Kürzeln oder der zuletzt genannten Widget-Datei im selben Python-Block.
Ob ein Text-Pin-Literal einen Schlüssel bekommt, entscheidet die Probe L0; die Liste nennt nur die Stellen."""
import csv, glob, os, re

HIER = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HIER)
DATEIEN = [os.path.join(TOOLS, "u4b_menue.py"), os.path.join(TOOLS, "u4a_a3.py")] + sorted(glob.glob(os.path.join(HIER, "u4a_*.py")))
LIT = re.compile(r'"([^"\n{}()|]*[A-Za-zÄÖÜäöü]{2}[^"\n{}()|]*)"')
WIDGET = re.compile(r"\b((?:WBP|W)_[A-Za-z0-9_]+?)(?:\||\.|'|\"|\b)")
NAMEN = re.compile(r"GetPlayerName|GetPlatformUserName|\bname\d?\b|\bsn\b|ToText\(Name\)|Spielername", re.I)


def uebersetzung():
    m = {}
    for p in (os.path.join(HIER, "u4_uebersetzung.csv"), os.path.join(HIER, "u4_texte.csv")):
        for z in csv.DictReader(open(p, encoding="utf-8", newline="")):
            if z["de"] and z["en"]:
                m.setdefault(z["de"], z["en"])   # genau, damit Leerzeichen der Bruchstücke bleiben
                m.setdefault(z["de"].strip().lower(), z["en"])
    return m


def scannen(pfad, en):
    kuerzel, fn, py_fn, letztes_w, out = {}, "", "", "", []
    for nr, z in enumerate(open(pfad, encoding="utf-8").read().split("\n"), 1):
        m = re.match(r'\s*(V[A-Z0-9]*) = "Variables\|(\w+)\|Get"', z)
        if m:
            kuerzel[m.group(1)] = m.group(2)
        m = re.match(r"(?:def|class) (\w+)", z)
        if m:
            py_fn, fn = m.group(1), ""
        m = re.search(r"\(fn (\w+)", z)
        if m:
            fn = m.group(1)
        ws = [w for w in WIDGET.findall(z) if not w.endswith("_C") and not re.fullmatch(r"W_[A-Z0-9_]+", w)]   # W_SETZEN_N = Python-Name
        ws += [kuerzel[k] for k in re.findall(r"\{(V[A-Z0-9]*)\}", z) if k in kuerzel]
        ws += ["WBP_AshMenuItem"] * ("Class|WBPAshMenuItem" in z)
        if ws:
            letztes_w = ws[0]
        totext = "Text|ToText(String)" in z   # nur DSL-Zeilen, nicht Python-Code, der danach sucht
        settext = "Widget|SetText(Text)" in z or ":Neu " in z or "Text|Format" in z
        if not (totext or settext):
            continue
        lit = [s for s in LIT.findall(z) if s not in ("true", "false") and not re.fullmatch(r"[A-Z][a-z]+[A-Z]\w*|\w+_\w+", s)   # Schlüssel wie AshWelt, Namen
               and not re.search(r'EqualExactly\(String\)[^"]*\)\s*"' + re.escape(s) + '"', z)]   # Vergleichswert, nicht sichtbar
        if totext and lit:
            art, rat = "ToText(String) mit festem Text", "Format Text: Muster als Text-Pin (EN), Zahlen/Namen als Argumente"
        elif totext:
            if NAMEN.search(z):
                art, rat = "ToText(String) aus Name", "bleibt (Eigenname, nicht übersetzen)"
            else:
                art, rat = "ToText(String) aus Variable", "prüfen: Herkunft der Zeichenkette; sichtbarer Text → FText-Variable bzw. Format Text"
        elif lit:
            art, rat = "fester Text am Text-Pin", "Text-Pin mit Schlüssel (Weg aus L0), Quelltext EN"
        else:
            continue
        if "ToText(Name)" in z and not totext:
            continue
        out.append({"datei": pfad.replace("\\", "/").split("/Game/")[-1], "zeile": nr,
                    "widget": (ws[0] if ws else letztes_w) or "?", "funktion": fn or py_fn, "art": art,
                    "text": " | ".join(lit), "en": " | ".join(en.get(s) or en.get(s.strip().lower(), "") for s in lit) if lit else "",
                    "umstellen": rat})
    return out


def main():
    en = uebersetzung()
    zeilen = [r for p in DATEIEN for r in scannen(p, en)]
    zeilen.sort(key=lambda r: (r["widget"], r["funktion"], r["datei"], r["zeile"]))
    with open(os.path.join(HIER, "u4_graph_texte.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)
    from collections import Counter
    print(f"Stellen {len(zeilen)} in {len({r['widget'] for r in zeilen})} Widgets:", dict(Counter(r["art"] for r in zeilen)))
    print("ohne EN:", sum(bool(r["text"]) and "" in r["en"].split(" | ") for r in zeilen), "; Widget ?:", sum(r["widget"] == "?" for r in zeilen))


def pruefen():
    import tempfile
    p = os.path.join(tempfile.mkdtemp(), "t.py")
    open(p, "w", encoding="utf-8").write('VQ = "Variables|WBP_Test|Get"\ndef f():\n    x = f"""(fn Zeile ()\n'
                                         '  (Widget|SetText(Text) ({VQ}Kopf) (Utilities|Text|ToText(String) (Utilities|String|Append "Gruppe · " n)))\n'
                                         '  (Widget|SetText(Text) ({VQ}Name) (Utilities|Text|ToText(String) (PlayerState|GetPlayerName ps)))\n'
                                         '  (Widget|SetText(Text) ({VQ}Info) "Platz frei"))"""\n')
    r = scannen(p, {"platz frei": "Free slot"})
    assert [x["art"] for x in r] == ["ToText(String) mit festem Text", "ToText(String) aus Name", "fester Text am Text-Pin"], r
    assert all(x["widget"] == "WBP_Test" and x["funktion"] == "Zeile" for x in r) and r[2]["en"] == "Free slot", r


if __name__ == "__main__":
    pruefen()
    main()
