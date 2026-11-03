# Kapitel 8 (Schaden an einer Stelle, Entwurf docs/superpowers/specs/2026-11-02-schaden-eine-stelle-design.md §3): prüft
# Tools/ash_tables/ash_schaden.csv und vergleicht sie im Editor mit dem Spiel. Kein Play nötig.
#   Teil csv (ohne Editor, normales Python): Format, keine doppelten Schlüssel (ziel, wert), Haltbarkeit eines Gegenstands unter 10
#     ist ein Fehler (Gewicht/Haltbarkeit vertauscht), jede Zeile in ash_items_slice.csv mit Vorlage, die Schaden oder Rüstung hat,
#     braucht eine Zeile in ash_schaden.csv (stilles Erben), dasselbe für die Rezept-Ergebnisse aus ash_quality.csv,
#     keine zweite Quelle (Schadens-/Haltbarkeitszellen in ash_items_slice.csv und ash_weapons.csv leer), Rüstungs-Staffel je Stoff
#     (Summe der Teile = SchutzProzent × ArmorJeProzent), Stufen-Zeilen da, Wehrlos-Schwelle im DSL add_bandit.mjs = Tabelle.
#   Teil editor (nur wenn das Skript im Editor läuft): alle Tabellen- und Standardwerte, die apply_schaden.py schreibt
#     (Trockenlauf von apply_schaden.py, jede Abweichung ist ein Fehler), dazu die Werte der Erzeuger-Skripte: Baum-Leben,
#     Stück-Haltbarkeit, Fall-Anteil, AC_AshKampf.Faktor, Tier-Biss, Schärfen-Treffer.
# Aufruf ohne Editor:  python Tools/check_schaden.py          -> „ASH-SCHADENCHECK PASSED“, Exit 0; Fehler: „… FAILED“, Exit 4
# Aufruf im Editor:    Tools/run_check.sh Tools/check_schaden.py ASH-SCHADENCHECK   (Editor offen, kein Play, Tabellen gespeichert)
import csv
import io
import os
import re
import sys

TAG = "ASH-SCHADENCHECK"
HERE = os.path.dirname(os.path.abspath(globals().get("__file__") or "G:/Game/Tools/check_schaden.py"))
A = os.path.join(HERE, "ash_tables")
try:
    import unreal
except ImportError:
    unreal = None
fehler = []
BEREICHE = {"waffe", "bogen", "pfeil", "werkzeug", "rohstoff", "gegner", "tier", "kleidung", "spieler", "zustand", "feuer", "bau", "stufe", "kampf"}
GEGENSTAND = ("waffe", "bogen", "werkzeug", "kleidung")
KENN = ("Damage", "WoodcuttingDamage", "MiningDamage", "CriticalDamage", "Armor")


def err(t):
    fehler.append(t)
    print(f"{TAG} FEHLER {t}")


def lies(name):
    with open(os.path.join(A, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def attrs(cell):
    return {t.split(".")[-1]: float(v) for t, v in re.findall(r'TagName="([^"]+)"\),Value=([-\d.]+)', cell or "")}


# ---------------------------------------------------------------- Teil csv
zeilen = lies("ash_schaden.csv")
if list(zeilen[0].keys()) != ["bereich", "ziel", "wert", "zahl", "bemerkung"]:
    err(f"Spalten {list(zeilen[0].keys())} statt bereich,ziel,wert,zahl,bemerkung")
S = {}
for n, r in enumerate(zeilen, start=2):
    if r["bereich"] not in BEREICHE:
        err(f"Zeile {n}: Bereich {r['bereich']!r} unbekannt")
    if not r["ziel"] or not r["wert"]:
        err(f"Zeile {n}: ziel oder wert leer")
    try:
        float(r["zahl"])
    except ValueError:
        err(f"Zeile {n}: Zahl {r['zahl']!r} ist keine Zahl")
        continue
    k = (r["ziel"], r["wert"])
    if k in S:
        err(f"Zeile {n}: doppelter Schlüssel {k[0]},{k[1]} (schon mit {S[k]['zahl']})")
    S[k] = r
    if r["bereich"] in GEGENSTAND and r["wert"] == "MaxDurability" and float(r["zahl"]) < 10:
        err(f"Zeile {n}: {r['ziel']} Haltbarkeit {r['zahl']} unter 10 (Gewicht und Haltbarkeit vertauscht?)")
zahl = lambda z, w: float(S[(z, w)]["zahl"]) if (z, w) in S else None
gegenstaende = {r["ziel"] for r in zeilen if r["bereich"] in GEGENSTAND and not r["ziel"].startswith("_")}

# Stilles Erben: Slice-Zeilen, deren Vorlage (oder eigene Zelle) Schaden oder Rüstung hat
dt_items = {r["---"]: r for r in lies("DT_Items.csv")}
slice_ = {r["row"]: r for r in lies("ash_items_slice.csv")}


def wirkung(row, tiefe=0):
    if tiefe > 10:
        return {}
    s = slice_.get(row)
    if s is None:
        return attrs(dt_items.get(row, {}).get("EquipmentAttributes"))
    out = dict(wirkung(s["template"], tiefe + 1))
    for p in (s.get("equip_attrs") or "").split(";"):
        if ":" in p:
            out[p.split(":")[0].split(".")[-1]] = float(p.split(":")[1])
    return out


for row, s in slice_.items():
    if s["template"] and any(k in wirkung(row) for k in ("Damage", "Armor")) and row not in gegenstaende:
        err(f"ash_items_slice.csv {row} (Vorlage {s['template']}) hat Schaden/Rüstung, aber keine Zeile in ash_schaden.csv")
    # keine zweite Quelle
    if row in gegenstaende:
        if s.get("max_durability"):
            err(f"ash_items_slice.csv {row}: max_durability {s['max_durability']} – gehört nur in ash_schaden.csv")
        doppelt = [p for p in (s.get("equip_attrs") or "").split(";") if p.startswith("EasyRPG.Attributes.Base.") and p.split(":")[0].split(".")[-1] in KENN]
        if doppelt:
            err(f"ash_items_slice.csv {row}: {doppelt} – gehört nur in ash_schaden.csv")
for w in lies("ash_weapons.csv"):
    if any(w.get(c) for c in ("damage", "woodcutting", "mining", "max_durability")):
        err(f"ash_weapons.csv {w['row']}: Schadens-/Haltbarkeitswerte – gehören nur in ash_schaden.csv")
# Rezept-Ergebnisse mit Stufen (ash_quality.csv)
bps = {r["---"]: r for r in lies("DT_Blueprints.csv")}
raus = {r["Row"] for r in lies("ash_recipe_info.csv") if r["Unlock"] == "Raus"}
for q in lies("ash_quality.csv"):
    if q["recipe"] in raus or q["recipe"] not in bps:
        continue
    item = bps[q["recipe"]]["ResultItems"].split('RowName="')[1].split('"')[0]
    if any(k in wirkung(item) for k in ("Damage", "Armor")) and item not in gegenstaende:
        err(f"ash_quality.csv {q['recipe']} -> {item} hat Schaden/Rüstung, aber keine Zeile in ash_schaden.csv")

# Rüstungs-Staffel je Stoff (Frage 1a)
STOFF = {"Linen": "Leinen", "Wool": "Wolle", "Leather": "Leder", "Rogue": "Schurke", "Chain": "Kette", "Paladin": "Platte", "Civil": "Buerger"}
SLOT = {"Body": "Body", "BodyB": "Body", "Legs": "Legs", "Feet": "Feet", "FeetB": "Feet", "Shoes": "Feet", "Hands": "Hands",
        "Head": "Head", "HeadB": "Head", "HeadMask": "Head"}
je_prozent = zahl("_Formel", "ArmorJeProzent")
if je_prozent is None or zahl("_Formel", "Gemessen") is None:
    err("kleidung,_Formel,ArmorJeProzent bzw. Gemessen fehlt")
for en, de in STOFF.items():
    pct = zahl(f"_Stoff_{de}", "SchutzProzent")
    teile = {}
    for z in gegenstaende:
        if z.startswith(f"Ash_Cloth_{en}_") and (z, "Armor") in S:
            teile.setdefault(SLOT.get(z.split("_")[-1], "?"), set()).add(zahl(z, "Armor"))
    if pct is None or not teile:
        err(f"Staffel {de}: SchutzProzent oder Teile fehlen")
        continue
    for slot, werte in teile.items():
        if len(werte) > 1 or slot == "?":
            err(f"Staffel {de}: Teil {slot} mit verschiedenen Rüstungswerten {sorted(werte)}")
    summe = sum(min(w) for w in teile.values())
    if je_prozent is not None and abs(summe - pct * je_prozent) > 0.5 * len(teile):
        err(f"Staffel {de}: Rüstung der Teile {summe:g} statt {pct:g} % × {je_prozent:g} – Armor-Zeilen neu rechnen")
for suf in ("_Gut", "_Meister"):
    for w in ("HaltbarkeitFaktor", "WirkungFaktor"):
        if zahl(suf, w) is None:
            err(f"stufe {suf},{w} fehlt")
# Wehrlos-Schwelle: fest im DSL von add_bandit.mjs (WehrlosPruefen), muss der Tabelle entsprechen
dsl = open(os.path.join(HERE, "add_bandit.mjs"), encoding="utf-8").read()
m = re.search(r'writeFn\(AB, "WehrlosPruefen".*?GetMaxHealth :self ch\) ([\d.]+)\)', dsl, re.S)
if not m:
    err("add_bandit.mjs: Wehrlos-Schwelle in WehrlosPruefen nicht gefunden")
elif zahl("AC_AshBandit", "WehrlosBelowHealth") is None or abs(float(m.group(1)) - zahl("AC_AshBandit", "WehrlosBelowHealth")) > 1e-6:
    err(f"add_bandit.mjs WehrlosPruefen {m.group(1)} ≠ ash_schaden.csv AC_AshBandit,WehrlosBelowHealth – DSL anpassen und neu bauen")
print(f"{TAG} csv: {len(zeilen)} Zeilen, {len(gegenstaende)} Gegenstände, {len(fehler)} Fehler")


# ---------------------------------------------------------------- Teil editor
def editor():
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        err("Play läuft – Prüfung ohne Play")
        return
    # 1) alles, was apply_schaden.py schreibt: Trockenlauf, jede „geschrieben“-Zeile ist eine Abweichung
    eigene = []
    druck = print

    def mitschreiben(*a, **k):
        t = " ".join(str(x) for x in a)
        if t.startswith("ASH-SCHADEN geschrieben") or "WARNUNG" in t:
            eigene.append(t)
        druck(*a, **k)
    g = {"__file__": os.path.join(A, "apply_schaden.py"), "print": mitschreiben, "__name__": "apply_schaden"}
    alt_argv = sys.argv
    sys.argv = [g["__file__"], "--dry"]
    try:
        exec(open(g["__file__"], encoding="utf-8").read(), g)
    finally:
        sys.argv = alt_argv
    for t in eigene:
        err("Abweichung " + t.replace("ASH-SCHADEN geschrieben: ", "").replace("ASH-SCHADEN ", ""))
    schaden, schaden_gruppe, schaden_bereich = g["schaden"], g["schaden_gruppe"], g["schaden_bereich"]
    eal = unreal.EditorAssetLibrary

    # 2) Bäume (baum_setup.py werte): Leben = Hiebe × Holzschaden Steinbeil nach Modellhöhe, Stück-Haltbarkeit, Fall-Anteil
    res = "/Game/Ash/Items/Resources"
    holz = schaden("Tool_StoneHatchet", "WoodcuttingDamage")
    hiebe = schaden_gruppe("BP_AshTree_*", "Hiebe_")
    for p in sorted(a.split(".")[0] for a in eal.list_assets(res, recursive=False) if a.split("/")[-1].startswith("BP_AshTree_")):
        c = unreal.get_default_object(unreal.load_asset(p).generated_class())
        name = p.split("/")[-1]
        for w in ("StueckHaltbarkeit", "FallSchadenAnteil"):
            if abs(float(c.get_editor_property(w)) - schaden("BP_AshTree_*", w)) > 1e-4:
                err(f"{name}.{w} {c.get_editor_property(w)} statt {schaden('BP_AshTree_*', w)} – baum_setup.py werte")
        if name == "BP_AshTree_Base":
            continue
        b = c.get_editor_property("DefaultMesh").get_bounding_box()
        h = b.max.z - b.min.z
        groesse = "jung" if h < 1000.0 else "mittel" if h < 2000.0 else "gross"   # JUNG_BIS / MITTEL_BIS aus baum_setup.py
        soll = hiebe[groesse] * holz
        if abs(float(c.get_editor_property("MaxDurability")) - soll) > 0.01:
            err(f"{name}.MaxDurability {c.get_editor_property('MaxDurability')} statt {soll:g} ({groesse}) – baum_setup.py werte")

    # 3) AC_AshKampf.Faktor (kampf_setup.py werte, schwert_kampf.py werte)
    liste = lambda datei, name: eval(re.search(rf"^{name} = (\[[^\]]*\])", open(os.path.join(HERE, datei), encoding="utf-8").read(), re.M).group(1))
    rollen, schlaege = liste("kampf_setup.py", "ROLLEN"), liste("schwert_kampf.py", "SCHLAEGE")
    faust, schwert = schaden_gruppe("Faust", "Faktor_"), schaden_gruppe("Schwert", "Faktor_")
    soll = [1.0] + [faust[r if r in faust else r[0]] for r in rollen[1:]]
    soll += [schwert["WH" if r.startswith("WH") else r if r in schwert else r[0]] for r in schlaege]
    ist = list(unreal.get_default_object(unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshKampf").generated_class()).get_editor_property("Faktor"))
    if len(ist) != len(soll) or any(abs(a - b) > 1e-4 for a, b in zip(ist, soll)):
        err(f"AC_AshKampf.Faktor {[round(x, 2) for x in ist]} statt {soll} – kampf_setup.py werte, dann schwert_kampf.py werte")

    # 4) Bauteil-Vorlagen: Tier-Biss (create_tiere.py), Schärfen-Treffer (setup_sharpen.py)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary

    def vorlage(bp, name):
        for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = sdl.get_object(sdl.get_data(hd))
            if o and o.get_name().replace("_GEN_VARIABLE", "") == name:
                return sdl.get_object_for_blueprint(sdl.get_data(hd), bp)
        return None
    for tid, werte in schaden_bereich("tier").items():
        bp = unreal.load_asset(f"/Game/Ash/Characters/Animals/BP_AshAnimal_{tid}")
        if not bp:
            if "ENTFÄLLT" not in next(r["bemerkung"] for r in zeilen if r["ziel"] == tid and r["wert"] == "MaxHealth"):
                err(f"BP_AshAnimal_{tid} fehlt – create_tiere.py")
            continue
        ac = vorlage(bp, "AshWolf")
        biss = werte.get("BiteDamage", 0.0)
        if ac is None or abs(float(ac.get_editor_property("BiteDamage")) - biss) > 1e-4:
            err(f"BP_AshAnimal_{tid} Biss {ac.get_editor_property('BiteDamage') if ac else 'ohne Bauteil'} statt {biss:g} – create_tiere.py tiere")
    sharpen = vorlage(unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter"), "AshSharpen")
    if sharpen is None or abs(float(sharpen.get_editor_property("HitsPerSharpen")) - schaden("AC_AshSharpen", "HitsPerSharpen")) > 1e-4:
        err(f"BP_AshPlayerCharacter.AshSharpen.HitsPerSharpen ≠ {schaden('AC_AshSharpen', 'HitsPerSharpen'):g} – setup_sharpen.py")
    print(f"{TAG} editor: {g['zaehler']['unverändert']} Tabellen-/Standardwerte gleich, {len(eigene)} abweichend")


if unreal is not None:
    try:
        editor()
    except Exception as e:   # Urteil muss im Log landen (run_check.sh wartet darauf)
        err(f"Editor-Teil abgebrochen: {e}")
print(f"{TAG} {'FAILED' if fehler else 'PASSED'} ({len(fehler)} Fehler{', nur Teil csv' if unreal is None else ''})")
if unreal is None and fehler:
    sys.exit(4)
