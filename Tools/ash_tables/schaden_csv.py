# Kapitel 8 (Schaden an einer Stelle): Lesehilfe für Tools/ash_tables/ash_schaden.csv (bereich,ziel,wert,zahl,bemerkung).
# Die Erzeuger-Skripte holen ihre Schadens-, Rüstungs- und Haltbarkeitszahlen hier statt aus eigenen Wörterbüchern:
#   exec(open("G:/Game/Tools/ash_tables/schaden_csv.py", encoding="utf-8").read())
#   HIEBE = {k: int(v) for k, v in schaden_gruppe("BP_AshTree_*", "Hiebe_").items()}
# Fehlt eine Zeile, bricht das Skript ab (keine stillen Vorgaben). Ohne Editor nutzbar (nur csv/os).
# Anderer Ort der Tabelle (z. B. Prüfung außerhalb von G:/Game): Umgebungsvariable ASH_SCHADEN_CSV.
import csv as _schaden_csv_mod
import os as _schaden_os

SCHADEN_CSV = globals().get("SCHADEN_CSV") or _schaden_os.environ.get("ASH_SCHADEN_CSV") or "G:/Game/Tools/ash_tables/ash_schaden.csv"
with open(SCHADEN_CSV, encoding="utf-8") as _f:
    SCHADEN_ZEILEN = list(_schaden_csv_mod.DictReader(_f))


def schaden(ziel, wert):
    """Zahl einer Zeile (ziel, wert) als float"""
    for r in SCHADEN_ZEILEN:
        if r["ziel"] == ziel and r["wert"] == wert:
            return float(r["zahl"])
    raise RuntimeError(f"ASH ash_schaden.csv: Zeile {ziel},{wert} fehlt")


def schaden_gruppe(ziel, vorsilbe):
    """{Rest des Kennwerts: Zahl} aller Zeilen von ziel, deren Kennwert mit vorsilbe beginnt (Reihenfolge wie in der Tabelle)"""
    out = {r["wert"][len(vorsilbe):]: float(r["zahl"]) for r in SCHADEN_ZEILEN if r["ziel"] == ziel and r["wert"].startswith(vorsilbe)}
    if not out:
        raise RuntimeError(f"ASH ash_schaden.csv: keine Zeile {ziel},{vorsilbe}*")
    return out


def schaden_bereich(bereich):
    """{ziel: {wert: Zahl}} aller Zeilen eines Bereichs (Reihenfolge wie in der Tabelle)"""
    out = {}
    for r in SCHADEN_ZEILEN:
        if r["bereich"] == bereich:
            out.setdefault(r["ziel"], {})[r["wert"]] = float(r["zahl"])
    if not out:
        raise RuntimeError(f"ASH ash_schaden.csv: Bereich {bereich} leer")
    return out


SCHADEN_GEGENSTAND = ("waffe", "bogen", "werkzeug", "kleidung")


def schaden_gegenstaende():
    """{Zeile in DT_Items: {Kennwert: Zahl}} der Gegenstände (Kennwert Damage, WoodcuttingDamage, MiningDamage, CriticalDamage,
    Armor = EasyRPG.Attributes.Base.<Kennwert>, MaxDurability = Spalte). Steuerzeilen (ziel mit „_“) bleiben draußen.
    Armor der Kleidung nur, wenn kleidung,_Formel,Gemessen = 1 (Rüstungs-Staffel erst nach der Messung der Widerstandsformel)."""
    gemessen = any(r["ziel"] == "_Formel" and r["wert"] == "Gemessen" and float(r["zahl"]) == 1 for r in SCHADEN_ZEILEN)
    out = {}
    for r in SCHADEN_ZEILEN:
        if r["bereich"] not in SCHADEN_GEGENSTAND or r["ziel"].startswith("_"):
            continue
        if r["bereich"] == "kleidung" and r["wert"] == "Armor" and not gemessen:
            continue
        out.setdefault(r["ziel"], {})[r["wert"]] = float(r["zahl"])
    return out
