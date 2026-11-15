"""Referenzrechner für AC_AshVorteile (Testorakel). Nur Standardbibliothek.

Regel aus der Prüfung docs/analysis/2026-11-15-crimson-desert-stat-modell-pruefung.md §3.4/§3.7:
Quellen werden ganzzahlig ×1000 zusammengezählt (Prozent und Absolut getrennt, kein Zinseszins),
Prozent wirkt nur auf den Grundwert, die Grenzen Min/Max gelten erst beim Lesen.
Aufruf: python -I Tools/ash_tables/ash_vorteile_rechner.py  → „ok“
"""
import itertools
import random

S = 1000  # Festkomma: 1000 = 1 Einheit bzw. 1 %
I64_MIN, I64_MAX = -2**63, 2**63 - 1


def tdiv(a, b):
    """Ganzzahl-Division Richtung null (wie Integer64-Division im Blueprint)."""
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q


def ash_sum(sources, attr):
    """sources: Liste (quelle, attribut, format, wert_milli). Gibt (prozent_milli, absolut_milli)."""
    pct = sum(w for q, a, f, w in sources if a == attr and f == "Prozent")
    ab = sum(w for q, a, f, w in sources if a == attr and f == "Absolut")
    for x in (pct, ab):
        if not I64_MIN <= x <= I64_MAX:
            raise OverflowError(attr)
    return pct, ab


def ash_wert(sources, attr, grund_milli, lo_milli, hi_milli):
    """Endwert = clamp(Grund + Absolut + Grund*Prozent/100000). Gibt (end, roh)."""
    pct, ab = ash_sum(sources, attr)
    roh = grund_milli + ab + tdiv(grund_milli * pct, 100 * S)
    return max(lo_milli, min(roh, hi_milli)), roh


def ash_krit_wurf(chance_milli_prozent, zufall_0_bis_99999):
    """chance in 1/1000 %, Wurf ganzzahlig 0..99 999 vom Server."""
    return zufall_0_bis_99999 < chance_milli_prozent


def run():
    n = 0

    def check(name, got, want):
        nonlocal n
        assert got == want, (name, got, want)
        n += 1

    q = [("A", "CritChance_Adder", "Absolut", 10 * S), ("B", "CritChance_Adder", "Absolut", 10 * S)]
    check("+10 +10 = +20 (nicht 21)", ash_wert(q, "CritChance_Adder", 5 * S, 0, 75 * S)[0], 25 * S)
    q = [("A", "X", "Prozent", 10 * S), ("B", "X", "Prozent", 10 * S)]
    check("+10 % +10 % = +20 %", ash_wert(q, "X", 100 * S, 0, 10**9)[0], 120 * S)
    q = [("A", "Leben", "Absolut", 20 * S), ("B", "Leben", "Prozent", 10 * S)]
    check("Prozent nur auf Grundwert", ash_wert(q, "Leben", 100 * S, 1 * S, 500 * S)[0], 130 * S)
    q = [("A", "CritChance_Adder", "Absolut", 90 * S)]
    check("Klemmung Max 75", ash_wert(q, "CritChance_Adder", 5 * S, 0, 75 * S), (75 * S, 95 * S))
    q = [("A", "Armor_Physical_Mod", "Prozent", -150 * S)]
    check("Debuff am Min", ash_wert(q, "Armor_Physical_Mod", 40 * S, 0, 1000 * S)[0], 0)
    check("ohne Quellen = Grund", ash_wert([], "X", 7 * S, 0, 100 * S)[0], 7 * S)
    check("Rundung Richtung null", ash_wert([("A", "X", "Prozent", 333)], "X", 10 * S, -10**9, 10**9)[1], 10 * S + 33)
    check("Rundung negativ Richtung null", ash_wert([("A", "X", "Prozent", -333)], "X", 10 * S, -10**9, 10**9)[1], 10 * S - 33)
    check("Krit-Wurf Grenze", (ash_krit_wurf(5 * S, 4_999), ash_krit_wurf(5 * S, 5_000)), (True, False))
    try:
        ash_sum([("A", "X", "Absolut", I64_MAX), ("B", "X", "Absolut", 1)], "X")
        check("Überlauf erkannt", False, True)
    except OverflowError:
        check("Überlauf erkannt", True, True)
    # Beispiel aus ash_faehigkeiten.csv: Scharfe Klinge 3 Ränge (3/3/4 %) auf 50 Schnittschaden
    q = [("Skill:KeenEdge#%d" % r, "MeleeDamageMod_Physical_Cut", "Prozent", w * S) for r, w in ((1, 3), (2, 3), (3, 4))]
    check("Scharfe Klinge 50 → 55", ash_wert(q, "MeleeDamageMod_Physical_Cut", 50 * S, 0, I64_MAX)[0], 55 * S)

    # Eigenschaften: Reihenfolge egal, Hinzu + Weg = neutral, Ergebnis immer in den Grenzen
    rnd = random.Random(15112026)
    for _ in range(300):
        qs = [("Q%d" % i, "X", rnd.choice(("Prozent", "Absolut")), rnd.randint(-50 * S, 50 * S)) for i in range(rnd.randint(0, 6))]
        g = rnd.randint(0, 200 * S)
        base = ash_wert(qs, "X", g, 0, 150 * S)
        for p in itertools.islice(itertools.permutations(qs), 6):
            assert ash_wert(list(p), "X", g, 0, 150 * S) == base
        extra = ("Z", "X", "Prozent", rnd.randint(-50 * S, 50 * S))
        assert ash_wert([x for x in qs + [extra] if x[0] != "Z"], "X", g, 0, 150 * S) == base
        assert 0 <= base[0] <= 150 * S
    n += 1
    print(f"{n} Prüfungen ok")


if __name__ == "__main__":
    run()
