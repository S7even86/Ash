# Sucht in den Blueprint-DSL-Bauskripten (Tools/*.mjs) nach der IsValid-Falle (17.10.): Der DSL kennt „Utilities|IsValid“ nur als
# Verzweigungs-Makro. (1) Als Wert (in not/and/or/select, als Pin-Wert, in bind/return) entsteht daraus „false“ oder ein loses Makro –
# kaputt. (2) Als Bedingung eines if oder als Makro-Anweisung fallen alle Anweisungen danach weg – kaputt, sobald noch etwas folgt.
# Richtige Form als Wert: (Utilities|IsValidClass (Utilities|GetClass x)); Makro nur als letzte Anweisung.
# Aufruf: python Tools/dsl_isvalid_pruefen.py [--alle | --selbsttest]   (ohne --alle nur verdächtige Stellen)
import glob
import os
import re
import sys

ISV = "Utilities|IsValid"


def templates(text):
    # Backtick-Literale mit DSL (fn/event); ${...} durch Platzhalter ersetzen (Klammern zählen)
    i = 0
    while True:
        a = text.find("`", i)
        if a < 0:
            return
        j, tiefe, out = a + 1, 0, []
        while j < len(text):
            c = text[j]
            if c == "\\":
                out.append(text[j:j + 2]); j += 2; continue
            if text.startswith("${", j):
                k, d = j + 2, 1
                while k < len(text) and d:
                    if text[k] == "{": d += 1
                    elif text[k] == "}": d -= 1
                    k += 1
                out.append("X" + " " * (k - j - 1))   # gleiche Länge -> Zeilen bleiben stimmig
                j = k
                continue
            if c == "`":
                break
            out.append(c)
            j += 1
        body = "".join(out)
        if "(fn " in body or "(event " in body:
            yield a + 1, body
        i = j + 1


def tokens(src):
    i = 0
    while i < len(src):
        c = src[i]
        if c in " \t\r\n":
            i += 1
        elif c == ";":
            while i < len(src) and src[i] != "\n":
                i += 1
        elif c in "()":
            yield c, i; i += 1
        elif c == '"':
            j = i + 1
            while j < len(src) and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            yield src[i:j + 1], i; i = j + 1
        else:
            j = i
            while j < len(src) and src[j] not in ' \t\r\n();"':
                j += 1
            yield src[i:j], i; i = j


def parse(src):
    stack, top = [], []
    for t, pos in tokens(src):
        if t == "(":
            stack.append([("LIST", pos)])
        elif t == ")":
            if not stack:
                continue
            node = stack.pop()
            (stack[-1] if stack else top).append(node)
        else:
            (stack[-1] if stack else top).append((t, pos))
    return top


def kopf(n):
    return n[1][0] if isinstance(n, list) and len(n) > 1 and isinstance(n[1], tuple) else None


def pos(n):
    return n[0][1] if isinstance(n, list) else n[1]


def koerper(n):
    """Liefert (Liste der Anweisungs-Körper, Schleife?) eines Anweisungs-Knotens."""
    h = kopf(n)
    teile = n[1:]
    if h == "fn":
        return [teile[3:]], False
    if h == "event":
        rest = teile[2:]
        if rest and isinstance(rest[0], list) and kopf(rest[0]) is None:   # Parameterliste
            rest = rest[1:]
        return [rest], False
    if h in ("if", "elif"):
        haupt, sonst = [], []
        for x in teile[2:]:
            if kopf(x) in ("else", "elif"):
                sonst.append(x)
            else:
                haupt.append(x)
        bodies = [haupt]
        for s in sonst:
            if kopf(s) == "else":
                bodies.append(s[2:])
            else:
                bodies.append([s])
        return bodies, False
    if h == "for":
        return [teile[3:]], True
    # Verzweigungen (:then …) (:CastFailed …) (:"Is Valid" …) an bind/Cast/Makro
    bodies = [x[2:] for x in teile if isinstance(x, list) and kopf(x) and kopf(x).startswith(":")]
    return bodies, False


def ausdruecke(n):
    """Teile eines Anweisungs-Knotens, die Ausdrücke sind (keine Körper)."""
    h = kopf(n)
    teile = n[1:]
    if h in ("if", "elif"):
        return [teile[1]] if len(teile) > 1 else []
    if h == "for":
        return [teile[2]] if len(teile) > 2 else []
    if h == "bind":
        return [x for x in teile[2:] if not (isinstance(x, list) and kopf(x) and kopf(x).startswith(":"))]
    if h in ("fn", "event", "else"):
        return []
    return [x for x in teile[1:] if not (isinstance(x, list) and kopf(x) and kopf(x).startswith(":"))]


def isv_in(n):
    if isinstance(n, list):
        if kopf(n) == ISV:
            yield n
        for x in n[1:]:
            yield from isv_in(x)


def pruefe_koerper(body, weiter, schleife, funde, name):
    # weiter: folgt nach diesem Körper noch etwas (Fortsetzung in einem umschließenden Körper)?
    for k, st in enumerate(body):
        if not isinstance(st, list):
            continue
        folgt = (k < len(body) - 1) or (weiter and not schleife)
        h = kopf(st)
        # Rolle der IsValid-Stellen in dieser Anweisung
        if h == ISV:   # Makro als Anweisung
            funde.append((pos(st), name, "Makro-Anweisung", folgt))
        elif h in ("if", "elif") and len(st) > 2 and kopf(st[2]) == ISV:
            funde.append((pos(st[2]), name, "if-Bedingung", folgt))
            for x in isv_in(st[2]):
                if x is not st[2]:
                    funde.append((pos(x), name, "Wert", True))
        for ex in ausdruecke(st):
            if h in ("if", "elif") and ex is st[2] and kopf(ex) == ISV:
                continue
            for x in isv_in(ex):
                if h == ISV and x is st:
                    continue
                funde.append((pos(x), name, "Wert", True))
        bodies, loop = koerper(st)
        for b in bodies:
            pruefe_koerper(b, folgt, loop, funde, name)


def stellen(text):
    out = []
    for start, body in templates(text):
        for top in parse(body):
            if not isinstance(top, list) or kopf(top) not in ("fn", "event"):
                continue
            name = top[2][0] if len(top) > 2 and isinstance(top[2], tuple) else "?"
            funde = []
            for b in koerper(top)[0]:
                pruefe_koerper(b, False, False, funde, name)
            out += [(fn, rolle, rolle == "Wert" or folgt) for p, fn, rolle, folgt in funde]
    return out


def selbsttest():
    t = "`(fn A () (return (not (Utilities|IsValid x))))`"
    assert stellen(t) == [("A", "Wert", True)], stellen(t)
    t = "`(fn B () (if (Utilities|IsValid x) (Tu)) (Mehr))`"
    assert stellen(t) == [("B", "if-Bedingung", True)], stellen(t)
    t = '`(fn C () (Vorher) (Utilities|IsValid x (:"Is Valid" (Tu)) (:"Is Not Valid")))`'
    assert stellen(t) == [("C", "Makro-Anweisung", False)], stellen(t)
    t = '`(fn D () (if c (Utilities|IsValid x (:"Is Valid" (Tu)))) (Danach))`'
    assert stellen(t) == [("D", "Makro-Anweisung", True)], stellen(t)
    t = '`(fn E () (for a l (Utilities|IsValid a (:"Is Valid" (Tu)))))`'
    assert stellen(t) == [("E", "Makro-Anweisung", False)], stellen(t)
    t = "`(fn F () (if (Utilities|IsValidClass (Utilities|GetClass x)) (Tu)) (Mehr))`"
    assert stellen(t) == [], stellen(t)
    t = "`(fn G () (bind ok (and (Utilities|IsValid ${X}) true)))`"
    assert stellen(t) == [("G", "Wert", True)], stellen(t)
    print("SELBSTTEST ok")


def main():
    if "--selbsttest" in sys.argv:
        selbsttest()
        return
    alle = "--alle" in sys.argv
    gesamt = []
    for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__), "*.mjs"))):
        text = open(f, encoding="utf-8").read()
        for start, body in templates(text):
            for top in parse(body):
                if not isinstance(top, list) or kopf(top) not in ("fn", "event"):
                    continue
                name = top[2][0] if len(top) > 2 and isinstance(top[2], tuple) else "?"
                funde = []
                bodies, _ = koerper(top)
                for b in bodies:
                    pruefe_koerper(b, False, False, funde, name)
                for p, fn, rolle, folgt in funde:
                    zeile = text.count("\n", 0, start + p) + 1
                    kaputt = rolle == "Wert" or folgt
                    gesamt.append((os.path.basename(f), zeile, fn, rolle, folgt, kaputt))
    gesehen = set()
    for f, z, fn, rolle, folgt, kaputt in gesamt:
        if (f, z, rolle) in gesehen:
            continue
        gesehen.add((f, z, rolle))
        if kaputt or alle:
            print(f"{'KAPUTT' if kaputt else 'ok    '} {f}:{z} {fn} – {rolle}{', danach folgt noch etwas' if folgt and rolle != 'Wert' else ''}")
    k = sum(1 for x in gesamt if x[5])
    print(f"ZUSAMMEN {len(gesehen)} Stellen, davon verdächtig {len({(f, z, r) for f, z, _, r, _, kp in gesamt if kp})}")


if __name__ == "__main__":
    main()
