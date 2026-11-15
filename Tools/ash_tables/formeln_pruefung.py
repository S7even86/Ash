"""Ash Werte-Formeln: Referenz und Prüfung. Nur Standardbibliothek.

Entwurf: docs/superpowers/specs/2026-11-15-werte-formeln-design.md
Aufruf: python -I Tools/ash_tables/formeln_pruefung.py          -> Tabellen + "ok"
        python -I Tools/ash_tables/formeln_pruefung.py --still  -> nur Prüfung
Alle Werte als float; im Spiel rechnet AC_AshVorteile ganzzahlig ×1000 (ash_vorteile_rechner.py).
"""
import math
import sys

STUFEN = (1, 5, 10, 15)
SPIELER = (1, 2, 3, 4)

# ---------- Parameter (Startwerte, alles an einer Stelle) ----------
P = dict(
    # Spieler
    leben_grund=100, ausdauer_grund=100, stufe_wachstum=0.03,
    ausdauer_erholung=30, ausdauer_pause=1.0, ausdauer_pause_treffer=0.5,
    leben_erholung_anteil=0.005, leben_erholung_pause=8.0, satt_schwelle=0.5,
    krit_chance=0.05, krit_chance_max=0.50, krit_schaden=1.5,
    schleich_bonus=9.0, hinrichtung_bonus=5.0,
    # Erfahrung
    xp_start=1000, xp_steigung=0.25, xp_kill_basis=12,
    # Waffen und Rüstung
    gs_wachstum=0.18, minderung_max=0.80,
    # Gegner (Treffer-Eichung)
    hiebe_bis_tod=3.8, treffer_bis_tod=6.5,
    koop_leben=0.30, koop_boss=0.60,
)

WAFFE_GRUND = {"Schwert": 9.0, "Axt": 9.5, "Hammer": 10.5, "Speer": 8.5, "Dolch": 6.0, "Bogen": 10.0}
MATERIAL_GS = {"Holz": 1, "Stein": 2, "Feuerstein": 3, "Kupfer": 4, "Bronze": 6, "Eisen": 8, "Stahl": 10, "Ahnen": 14}
GUETE = {"normal": 1.0, "gut": 1.2, "meisterhaft": 1.4}
# volle Rüstung: Minderung je Stoff, Anteil je Körperteil
STOFF_MINDERUNG = {"Leinen": 0.10, "Wolle": 0.15, "Leder": 0.25, "Kette": 0.40, "Platte": 0.55}
KOERPER_ANTEIL = {"Body": 0.40, "Legs": 0.25, "Head": 0.15, "Feet": 0.10, "Hands": 0.10}
# Gegner-Rang: (Leben, Schaden, Erfahrung, Wucht)
RANG = {"schwach": (0.75, 0.8, 0.5, 60), "normal": (1.0, 1.0, 1.0, 100),
        "elite": (2.5, 1.5, 3.0, 200), "boss": (8.0, 1.8, 20.0, 400)}
WUCHT = dict(leicht=10, schwer=25, block=15, parade=40, abbau=10, abbau_pause=2.0, taumeln=3.0)
AUSDAUER_KOSTEN = dict(leicht=12, schwer=25, ausweichen=20, sprint_s=10, klettern_s=8, schwimmen_s=5, block_treffer=10)
WELT = {"leicht": dict(g_schaden=0.70, g_leben=0.80, boss_leben=0.80, frequenz=0.80),
        "normal": dict(g_schaden=1.00, g_leben=1.00, boss_leben=1.00, frequenz=1.00),
        "hart": dict(g_schaden=1.25, g_leben=1.25, boss_leben=1.50, frequenz=1.25)}
KAELTE = dict(vorrat=120, unterkuehlung_anteil=0.01, feuer_s=6, feuer_m=4, essen_warm=40,
              frostschutz_max=0.90, naesse=1.5)
FROSTSCHUTZ = {"nackt": 0.0, "Leinen": 0.10, "Leder": 0.25, "Wolle": 0.40, "Pelz": 0.75}
BERUF = dict(start=100, faktor=3, ertrag=0.10, verschleiss=0.08, tempo=0.05,
             gut_je=0.05, meister_ab=4, meister_je=0.02, reparatur_rabatt=0.10)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


# ---------- Spieler ----------
def leben_max(stufe, prozent=0.0, absolut=0.0):
    """Grund × (1 + Stufe-Quelle + andere Prozent) + Absolut (Prozent nur auf Grund, CD-Regel)."""
    return P["leben_grund"] * (1 + P["stufe_wachstum"] * (stufe - 1) + prozent) + absolut


def ausdauer_max(stufe, prozent=0.0, absolut=0.0):
    return P["ausdauer_grund"] * (1 + P["stufe_wachstum"] * (stufe - 1) + prozent) + absolut


def leben_erholung_s(lmax, hunger, durst, sek_seit_treffer, ausgeruht=False):
    if hunger < P["satt_schwelle"] or durst < P["satt_schwelle"] or sek_seit_treffer < P["leben_erholung_pause"]:
        return 0.0
    return lmax * P["leben_erholung_anteil"] * (2 if ausgeruht else 1)


# ---------- Erfahrung ----------
def xp_bedarf(stufe):
    """Erfahrung von Stufe -> Stufe+1."""
    return P["xp_start"] * (1 + P["xp_steigung"] * (stufe - 1))


def xp_gesamt(stufe):
    """Erfahrung von Stufe 1 bis zum Erreichen von stufe."""
    return sum(xp_bedarf(k) for k in range(1, stufe))


def xp_kill(gegner_stufe, rang, spieler_stufe):
    roh = P["xp_kill_basis"] * gegner_stufe * RANG[rang][2]
    abstand = max(0, spieler_stufe - gegner_stufe)
    return roh * max(0.1, 1 - 0.15 * abstand)


QUEST_GEWICHT = {"prolog": 1.0, "haupt": 0.7, "neben": 0.3, "auftrag": 0.1,
                 "ort": 0.10, "siegel": 0.25, "set": 0.15, "aussicht": 0.10}


def xp_quest(quest_stufe, art):
    return QUEST_GEWICHT[art] * xp_bedarf(quest_stufe)


# ---------- Waffen und Rüstung ----------
def waffen_schaden(art, gs, guete="normal"):
    return WAFFE_GRUND[art] * (1 + P["gs_wachstum"] * (gs - 1)) * GUETE[guete]


def ruestung_minderung(teile):
    """teile: {Körperteil: Stoff}. Summe der Teile, geklemmt (Topf additiv)."""
    return clamp(sum(STOFF_MINDERUNG[s] * KOERPER_ANTEIL[k] for k, s in teile.items()), 0, P["minderung_max"])


def voll(stoff):
    return {k: stoff for k in KOERPER_ANTEIL}


def stoff_fuer_stufe(stufe):
    return "Leinen" if stufe <= 2 else "Leder" if stufe <= 7 else "Kette" if stufe <= 9 else "Platte"


# ---------- Schadensweg (Reihenfolge fest) ----------
def schaden(roh, boni=0.0, krit=False, krit_schaden=None, sonder=0.0, anfaellig=1.0,
            minderung=0.0, durchschlag=0.0, aufschlag=0.0, block=0.0, welt=1.0):
    """roh × (1+Σboni) × Krit × (1+sonder) × Anfälligkeit × (1 − Minderung×(1−Durchschlag))
       × (1+Aufschlag) × (1 − Block) × Welt.  Ergebnis ≥ 1, außer Block 100 %."""
    k = (1 + (P["krit_schaden"] if krit_schaden is None else krit_schaden)) if krit else 1.0
    m = clamp(minderung, 0, P["minderung_max"]) * (1 - clamp(durchschlag, 0, 1))
    x = roh * (1 + boni) * k * (1 + sonder) * anfaellig * (1 - m) * (1 + clamp(aufschlag, -0.5, 1.0)) \
        * (1 - clamp(block, 0, 1)) * welt
    return 0.0 if block >= 1 else max(1.0, x)


def krit_chance(boni=0.0):
    return clamp(P["krit_chance"] + boni, 0, P["krit_chance_max"])


# ---------- Gegner ----------
def ref_schaden(stufe):
    """Gleichstufiger Spieler: Schwert aus dem Material dieser Stufe, normal, ohne Boni."""
    return waffen_schaden("Schwert", stufe)


def gegner_leben(stufe, rang="normal", spieler=1, welt="normal"):
    w = WELT[welt]
    koop = 1 + (P["koop_boss"] if rang == "boss" else P["koop_leben"]) * (spieler - 1)
    welt_f = w["boss_leben"] if rang == "boss" else w["g_leben"]
    return P["hiebe_bis_tod"] * WAFFE_GRUND["Schwert"] * (1 + P["gs_wachstum"] * (stufe - 1)) * RANG[rang][0] * koop * welt_f


def gegner_schaden(stufe, rang="normal", welt="normal"):
    """Roh-Schaden je Treffer; geeicht: Stufe 1 in Leinen = 6,5 Treffer bis zum Tod."""
    s1 = P["leben_grund"] / (P["treffer_bis_tod"] * (1 - ruestung_minderung(voll("Leinen"))))
    return s1 * (1 + P["gs_wachstum"] * (stufe - 1)) * RANG[rang][1] * WELT[welt]["g_schaden"]


def gegner_anzahl(grund, spieler):
    return grund + (spieler - 1) // 2


def gegner_wucht(rang, spieler=1):
    return RANG[rang][3] * (1 + P["koop_leben"] * (spieler - 1))


# ---------- Zustände ----------
def kaelte_abzug_s(umgebung, frostschutz, nass=False, kaelte_mod=0.0):
    """umgebung: 0 warm, 1 kalte Nacht, 2 Schnee oder kaltes Wasser."""
    return umgebung * (1 - clamp(frostschutz, 0, KAELTE["frostschutz_max"])) * (KAELTE["naesse"] if nass else 1) \
        * (1 + kaelte_mod)


def sek_bis_unterkuehlung(umgebung, frostschutz, nass=False):
    a = kaelte_abzug_s(umgebung, frostschutz, nass)
    return math.inf if a == 0 else KAELTE["vorrat"] / a


AUSGERUHT = dict(ausdauer_max=0.20, ausdauer_erholung=0.25, min_grund=10, min_je_komfort=5, komfort_max=8,
                 lade_min_je_s=1 / 3)


def ausgeruht_max_min(komfort):
    return AUSGERUHT["min_grund"] + AUSGERUHT["min_je_komfort"] * clamp(komfort, 0, AUSGERUHT["komfort_max"])


# ---------- Berufe und Reparatur ----------
def beruf_bedarf(stufe):
    return BERUF["start"] * BERUF["faktor"] ** (stufe - 1)


def beruf_gesamt(stufe):
    return sum(beruf_bedarf(k) for k in range(1, stufe))


def beruf_wirkung(stufe):
    s = stufe - 1
    return dict(ertrag=BERUF["ertrag"] * s, verschleiss=-BERUF["verschleiss"] * s, tempo=BERUF["tempo"] * s,
                gut=BERUF["gut_je"] * s, meister=max(0, stufe - BERUF["meister_ab"] + 1) * BERUF["meister_je"])


def reparatur_kosten(rezept_menge, haltbarkeit, h_max, berufsstufe=1):
    fehlt = 1 - haltbarkeit / h_max
    if fehlt <= 0:
        return 0
    k = rezept_menge * fehlt * 0.5 * (1 - BERUF["reparatur_rabatt"] * (berufsstufe - 1))
    return max(1, math.ceil(k - 1e-9))


# ---------- Tabellen ----------
def tabellen():
    z = []
    z.append("Stufe | XP Bedarf | XP gesamt | Leben | Ausdauer | Schwert (GS=Stufe) | Rüstung | Bandit Leben | Bandit Schaden | Hiebe | Treffer")
    for s in STUFEN:
        st = stoff_fuer_stufe(s)
        m = ruestung_minderung(voll(st))
        bl, bs = gegner_leben(s), gegner_schaden(s)
        hiebe = math.ceil(bl / ref_schaden(s))
        treffer = math.ceil(leben_max(s) / schaden(bs, minderung=m))
        z.append(f"{s} | {xp_bedarf(s):.0f} | {xp_gesamt(s):.0f} | {leben_max(s):.0f} | {ausdauer_max(s):.0f} | "
                 f"{ref_schaden(s):.1f} | {st} {m:.0%} | {bl:.0f} | {bs:.1f} | {hiebe} | {treffer}")
    z.append("")
    z.append("Stufe | Rang | Leben 1/2/3/4 Spieler | Anzahl bei Grund 3 | Wucht 1/4 | XP (Spieler gleichstufig)")
    for s in STUFEN:
        for r in ("normal", "elite", "boss"):
            lv = "/".join(f"{gegner_leben(s, r, n):.0f}" for n in SPIELER)
            an = "/".join(str(gegner_anzahl(3, n)) for n in SPIELER)
            z.append(f"{s} | {r} | {lv} | {an} | {gegner_wucht(r, 1):.0f}/{gegner_wucht(r, 4):.0f} | {xp_kill(s, r, s):.0f}")
    z.append("")
    z.append("Beruf Stufe | Bedarf bis nächste | gesamt | Ertrag | Verschleiß | Tempo | Chance gut | Chance meisterhaft")
    for b in (1, 2, 3, 4, 5):
        w = beruf_wirkung(b)
        z.append(f"{b} | {beruf_bedarf(b):.0f} | {beruf_gesamt(b):.0f} | +{w['ertrag']:.0%} | {w['verschleiss']:.0%} | "
                 f"+{w['tempo']:.0%} | {w['gut']:.0%} | {w['meister']:.0%}")
    z.append("")
    z.append("Kälte: Sekunden bis Unterkühlung (kalte Nacht / Schnee, trocken)")
    for k, f in FROSTSCHUTZ.items():
        z.append(f"{k} {f:.0%}: {sek_bis_unterkuehlung(1, f):.0f} / {sek_bis_unterkuehlung(2, f):.0f}")
    return "\n".join(z)


# ---------- Prüfung ----------
def pruefen():
    n = 0

    def ok(name, bed):
        nonlocal n
        assert bed, name
        n += 1

    ok("Stufe 2 bei 1000", xp_gesamt(2) == 1000)
    ok("bis Stufe 15 = 36 750", xp_gesamt(15) == 36750)
    ok("Erste Hauptquest = genau eine Stufe", xp_quest(1, "prolog") == xp_bedarf(1))
    ok("Kurve steigt", all(xp_bedarf(s + 1) > xp_bedarf(s) for s in range(1, 40)))
    ok("Leben Stufe 15 = 142", round(leben_max(15)) == 142)
    ok("Waffenleiter: Holzschwert 9", round(waffen_schaden("Schwert", MATERIAL_GS["Holz"])) == 9)
    ok("Waffenleiter: Stahlschwert ≈ 23", abs(waffen_schaden("Schwert", MATERIAL_GS["Stahl"]) - 23) < 1)
    ok("Waffenleiter: Ahnenklinge ≈ 30", abs(waffen_schaden("Schwert", MATERIAL_GS["Ahnen"]) - 30.5) < 1)
    ok("Handtest 04.10.: Bandit Stufe 10 ≈ 90 Leben", abs(gegner_leben(10) - 90) < 2)
    ok("Altwert: Banditenhieb Stufe 1 ≈ 18", abs(gegner_schaden(1) - 18) < 2)
    for s in range(1, 21):
        ok(f"Bandit fällt in 4 Hieben (Stufe {s})", math.ceil(gegner_leben(s) / ref_schaden(s)) == 4)
        m = ruestung_minderung(voll(stoff_fuer_stufe(s)))
        t = math.ceil(leben_max(s) / schaden(gegner_schaden(s), minderung=m))
        ok(f"Spieler hält 5–8 Treffer (Stufe {s}: {t})", 5 <= t <= 8)
    ok("Rüstung Platte voll = 55 %", abs(ruestung_minderung(voll("Platte")) - 0.55) < 1e-9)
    ok("Rüstung nie über 80 %", ruestung_minderung({"Body": "Platte"}) <= P["minderung_max"])
    ok("Stoffe gestaffelt", ruestung_minderung(voll("Leder")) < ruestung_minderung(voll("Kette")) < ruestung_minderung(voll("Platte")))
    ok("Durchschlag 100 % ignoriert Rüstung", schaden(50, minderung=0.55, durchschlag=1) == 50)
    ok("Minderung klemmt auf 80 %", abs(schaden(100, minderung=2.0) - 20) < 1e-9)
    ok("Krit ×2,5", abs(schaden(20, krit=True) - 50) < 1e-9)
    ok("Krit-Chance gedeckelt 50 %", krit_chance(0.9) == 0.5)
    ok("Beispiel Topf-Regel: 20 × 1,15 × 2,5 × 0,7 = 40,25", abs(schaden(20, boni=0.15, krit=True, minderung=0.3) - 40.25) < 1e-9)
    ok("Perfekte Parade = 0", schaden(100, block=1.0) == 0)
    ok("Treffer immer mindestens 1", schaden(1, minderung=0.8, block=0.9) == 1)
    ok("Koop: 4 Spieler ×1,9 Leben", abs(gegner_leben(5, spieler=4) / gegner_leben(5) - 1.9) < 1e-9)
    ok("Koop: Boss zu viert ×2,8", abs(gegner_leben(14, "boss", 4) / gegner_leben(14, "boss") - 2.8) < 1e-9)
    ok("Koop: Anzahl 3 → 3/3/4/4", [gegner_anzahl(3, k) for k in SPIELER] == [3, 3, 4, 4])
    ok("Tötungs-XP sinkt bei schwachen Gegnern", xp_kill(3, "normal", 10) < xp_kill(3, "normal", 3))
    ok("Tötungs-XP nie unter 10 %", xp_kill(1, "normal", 15) == P["xp_kill_basis"] * 0.1)
    ok("Leben-Erholung nur satt", leben_erholung_s(100, 0.4, 0.9, 20) == 0 and leben_erholung_s(100, 0.6, 0.6, 20) == 0.5)
    ok("Leben-Erholung erst nach 8 s", leben_erholung_s(100, 1, 1, 7.9) == 0)
    ok("Kälte nackt: 2 Minuten", sek_bis_unterkuehlung(1, 0) == 120)
    ok("Kälte Pelz: 8 Minuten", sek_bis_unterkuehlung(1, 0.75) == 480)
    ok("Frostschutz gedeckelt 90 %", kaelte_abzug_s(1, 1.0) > 0)
    ok("Beruf Stufe 5 nach 4000", beruf_gesamt(5) == 4000)
    ok("Reparatur: halbes Stahlschwert (4 Stahl) = 1", reparatur_kosten(4, 75, 150) == 1)
    ok("Reparatur: heil = 0", reparatur_kosten(4, 150, 150) == 0)
    ok("Reparatur: Schmied 5 billiger", reparatur_kosten(10, 0, 150, 5) < reparatur_kosten(10, 0, 150, 1))
    ok("Ausgeruht max 50 min bei Komfort 8", ausgeruht_max_min(8) == 50)
    # Eichung Erfahrung im Slice (Annahme: 50 normale Tötungen auf Stufe 7, 6 Elite, General Stufe 14)
    kampf = 50 * xp_kill(7, "normal", 7) + 6 * xp_kill(7, "elite", 7) + xp_kill(14, "boss", 14)
    ok(f"Kampf-Anteil Slice ≈ 25 % ({kampf / xp_gesamt(15):.0%})", 0.20 <= kampf / xp_gesamt(15) <= 0.30)
    haupt = xp_quest(1, "prolog") + sum(xp_quest(s, "haupt") for s in (3, 5, 7, 9, 11, 12, 14))
    neben = 8 * xp_quest(7, "neben")
    ok(f"Quest-Anteil Slice ≈ 60 % ({(haupt + neben) / xp_gesamt(15):.0%})", 0.55 <= (haupt + neben) / xp_gesamt(15) <= 0.65)
    return n


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--still" not in sys.argv:
        print(tabellen())
    print(f"{pruefen()} Prüfungen ok")
