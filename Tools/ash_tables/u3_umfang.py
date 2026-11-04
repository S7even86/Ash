"""U3-Umfang nach den Antworten von S7even (04.11.) berechnen und Liste „nicht umgezogen“ schreiben. Nur lesend in G:/Game/Tools.
Regeln:
- Rezepte: Start-Listen (DT_CraftingLists) + Rezepte, die ein erreichbarer Bauplan oder eine Fertigkeit freischaltet (alles frei in U3).
- Gegenstände: Beute, Startausrüstung, Ergebnisse und Zutaten dieser Rezepte (geschlossen gerechnet).
- Raus: Qualität _Gut/_Meister, Baupläne (Ash_Plan_*, *_Blueprint), Debug, gesperrte Dachteile, Stall, Schmiede; Rezepte mit einem Raus-Gegenstand.
- Aufwertungen (Rezepte ohne Ergebnis) ziehen nach DT_Crafting_Building um, zählen nicht als raus.
"""
import csv, re, sys, collections
csv.field_size_limit(10**8)
T = "G:/Game/Tools/ash_tables/"
def lies(n):
    with open(T + n, encoding="utf-8-sig", newline="") as f:
        r = list(csv.reader(f))
    return {x[0]: dict(zip(r[0], x)) for x in r[1:]}
items, bps, cl = lies("DT_Items.csv"), lies("DT_Blueprints.csv"), lies("DT_CraftingLists.csv")
loot, start = lies("DT_LootLists.csv"), lies("DT_StartingEquipment.csv")
RN = re.compile(r'RowName="([A-Za-z0-9_]+)"')
def ids(s): return set(RN.findall(s))

# Texte: deutscher Name
de = {}
with open("G:/Game/Tools/sprache/texte.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["tabelle"] == "DT_Items" and r["spalte"] == "Name":
            de[r["zeile"]] = r["de"]
def name(k):
    if k in de: return de[k]
    m = re.search(r'NSLOCTEXT\([^,]*,[^,]*,\s*"(.*)"\)', items.get(k, {}).get("Name", ""))
    return m.group(1) if m else ""

# Rezepte, die irgendwo außerhalb von DT_Blueprints genannt werden (Fertigkeiten, Notizen, Fähigkeiten)
freigeschaltet = collections.defaultdict(set)
for n in ["DT_Skills.csv", "DT_JournalNotes.csv", "DT_Abilities.csv", "DT_Items_Abilities.csv", "DT_UsableItems.csv", "DT_TradeLists.csv"]:
    for k, r in lies(n).items():
        for x in ids(" ".join(r.values())):
            if x in bps: freigeschaltet[x].add(n[:-4])

listen = collections.defaultdict(list)
for k, r in cl.items():
    for b in ids(r["Blueprints"]): listen[b].append(k)

GESPERRT = {"Ash_Build_RoofWall", "Ash_Build_TopRoof", "Ash_Build_Stone_RoofWall", "Ash_Build_Stone_TopRoof"}
def raus_grund(k):
    if re.search(r"_(Gut|Meister)$", k): return "Qualitätsstufe (kommt nach dem Gleichstand)"
    if k.startswith("Ash_Plan_") or k.endswith("_Blueprint") or k.startswith("Debug_"): return "Bauplan (in U3 sind alle Rezepte frei, zurück in U6)"
    if k.startswith("Quest_"): return "ESRPG-Quest-Gegenstand (Quests kommen nicht mit)"
    if "Spoiled" in k: return "Verderben-Ergebnis (Verderben zurück in U6)"
    if k in ("Building_MillStone", "Building_AlchemicalCauldron"): return "Station entfällt (keine eigenen Rezepte, siehe Abschnitt 4)"
    if k in GESPERRT: return "gesperrtes Dachteil (hausteile_plan.py GESPERRT)"
    if k in ("Ash_Build_Stall", "Ash_Build_Stall_Holz", "Ash_Build_Trog"): return "Stall und Trog (U6 nach UMPS-Züchten)"
    if k == "Ash_Build_Forge": return "Schmiede-Bauteil, in keinem Start-Rezept (prüfen)"
    return None

# Ash-Quelle der Freischaltung: ash_recipe_info.csv (Unlock Start/Beruf/Fund/Fest/Raus, Quality, List = Stationen)
with open(T + "ash_recipe_info.csv", encoding="utf-8-sig", newline="") as f:
    info = {r["Row"]: r for r in csv.DictReader(f)}
gestrichen_r = {b: "in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus)" for b, r in info.items() if r["Unlock"] == "Raus"}
qual_r = {b: "Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand)" for b, r in info.items() if r["Unlock"] != "Raus" and r["Quality"] != "Einfach"}
qual_r.update({b: "ESRPG-Quest ohne Station (Quests kommen nicht mit)" for b in info if b.startswith("Quest_")})
R = {b for b, r in info.items() if r["Unlock"] != "Raus" and r["Quality"] == "Einfach" and b not in qual_r} & set(bps)
I = set()
for r in loot.values(): I |= ids(r["LootItems"])
for r in start.values(): I |= ids(" ".join(r.values()))
for b in R: I |= ids(bps[b]["ResultItems"]) | ids(bps[b]["RequiredItems"])
I &= set(items)
# Aufwertungen: Ash_Upgrade_* ohne Ergebnis, Kosten der nächsten Stufe -> DT_Crafting_Building
R |= {b for b in bps if b.startswith("Ash_Upgrade_")}
station = {b: info[b]["List"] for b in R if b in info}

raus_i = {k: raus_grund(k) for k in I if raus_grund(k)}
mit = I - set(raus_i)
def ergebnis(b): return ids(bps[b]["ResultItems"])
raus_r = {}
for b in R:
    alle = ids(bps[b]["ResultItems"]) | ids(bps[b]["RequiredItems"])
    schlecht = sorted(x for x in alle if x in raus_i or x not in items)
    if schlecht: raus_r[b] = "braucht " + ", ".join(schlecht)
mit_r = R - set(raus_r)
nie = sorted(set(items) - I)
raus_r.update({b: g for b, g in {**gestrichen_r, **qual_r}.items() if b in bps})
nie_r = sorted(set(bps) - R - set(raus_r))

art = lambda k: ("Aufwertung" if not ergebnis(k) else "")
out = []
w = out.append
w("# Liste: Was in U3 nicht umzieht\n")
w("Datum: 2026-11-05 · Bezug: [Plan U3](../superpowers/plans/2026-11-05-u3-umrechnung.md), Antworten von S7even 04.11. abends (Umfang: nur Erreichbares; Baupläne, Verderben, Stationsstufen in U6; Qualität nach dem Gleichstand). Erzeugt aus `G:/Game/Tools/ash_tables/` (Stand des Exports), Regeln oben im Skript `Tools/ash_tables/u3_umfang.py` (neu erzeugen: `python -I Tools/ash_tables/u3_umfang.py docs/analysis/2026-11-05-u3-nicht-umgezogen.md`).\n")
w(f"**Zahlen:** Gegenstände {len(items)}, davon ziehen **{len(mit)} um**, {len(raus_i)} sind erreichbar, aber gestrichen, {len(nie)} sind im Spiel nicht erreichbar. Rezepte {len(bps)}, davon ziehen **{len(mit_r)} um** (darunter {sum(1 for b in mit_r if not ergebnis(b))} Aufwertungen nach `DT_Crafting_Building`), {len(raus_r)} fallen weg (" + ", ".join(f"{v} {k.split(' (')[0]}" for k, v in collections.Counter(g if not g.startswith('braucht') else 'braucht einen gestrichenen Gegenstand' for g in raus_r.values()).most_common()) + ").\n")
w("Quelle der Freischaltung ist `ash_recipe_info.csv` (Spalte `Unlock`: Start, Beruf, Fund = Bauplan, Fest, Raus). Weil in U3 alle Rezepte frei sind, ziehen alle Rezepte mit Start, Beruf, Fund und Fest in der Stufe „Einfach“ um, dazu die 64 Aufwertungen. Gegenstände ziehen um, wenn eines dieser Rezepte, eine Beute-Liste oder die Startausrüstung sie nennt. Die Bauplan-Gegenstände selbst ziehen nicht um.\n")
w("## 1. Gegenstände, erreichbar, aber gestrichen\n")
w("| ID | Name | Grund |\n|---|---|---|")
for k in sorted(raus_i, key=lambda k: (raus_i[k], k)): w(f"| `{k}` | {name(k)} | {raus_i[k]} |")
w("\n## 2. Rezepte, die wegfallen (gestrichen, Qualität oder ein Gegenstand fehlt)\n")
w("| Rezept | Grund |\n|---|---|")
for b in sorted(raus_r): w(f"| `{b}` | {raus_r[b]} |")
w("\n## 3. Gegenstände, im Spiel nicht erreichbar (ziehen nicht um)\n")
w("Kein Start-Rezept, kein freischaltbares Rezept, keine Beute und keine Startausrüstung führt zu ihnen. Fast nur ESRPG-Reste.\n")
w("| ID | Name |\n|---|---|")
for k in nie: w(f"| `{k}` | {name(k)} |")
assert not nie_r, nie_r  # jedes Rezept hat in ash_recipe_info.csv ein Urteil
w("\n## 4. Stationen, die entfallen\n")
w("- `AlchemicalCauldron`, `ResearchTable`, `Furnace2`: Liste leer, kein Ash-Rezept.")
w("- `MillStone`: sein einziges Rezept steht auch am Mörser (`Mortar/MillStone`), es kommt nur dorthin.")
w("- Stufen `Anvil2`, `Anvil3`, `Campfire2`: gehen in der Tabelle ihrer Station auf (Stufen zurück in U6).")
w("- Rezepte mit mehreren Stationen (`Character/Workbench`, `Campfire/Campfire2/Furnace`): eine Zeile in jeder Tabelle, Stufen ausgenommen.")
w("\n## 5. Daten und Funktionen, die nicht mitkommen\n")
w("| Was | Wo in Ash | Wann zurück |\n|---|---|---|")
for z in [
    ("Verderben (25 Gegenstände)", "`CanDecay`, `DecayTime`, `DecayItem`", "U6"),
    ("Rezepte lernen über Baupläne", "`Ash_Plan_*`, `BP_AshAbility_Plan`", "U6"),
    ("Stationsstufen", "Listen `Anvil2/3`, `Furnace2`, `Campfire2`", "U6"),
    ("Qualitätsstufen Gut/Meister", "`ash_quality.csv`, Zeilen `_Gut`, `_Meister`", "nach dem Gleichstand"),
    ("Rezept-Erfahrung", "`Experience` (überall 0)", "entfällt"),
    ("Rezept-Name, -Beschreibung, -Symbol", "`DT_Blueprints`", "entfällt, UMPS zeigt den Gegenstand"),
    ("Kleidungswerte Höchst-Energie, Höchst-Leben", "`EquipmentAttributes` `MaxEnergy`, `MaxHealth`", "offen, UMPS kennt sie nicht"),
    ("Kleidung anlegen", "Jess-Modelle `SkeletalMeshes`", "U5"),
    ("Mehrere Pfeilarten", "`Ammo_*`, Ash-Pfeile", "U6 (Feinschliff Waffen)"),
    ("Gegenstands-Tags", "`ItemTags` (Brennstoff, reparierbar, Haltung)", "gehen in Brennstoff-Liste, Reparatur-Tabelle, Halte-Klasse auf"),
    ("Geräusche je Gegenstand", "`Sounds`", "entfällt, UMPS-Geräusche je Halte-Klasse"),
    ("Ladungen", "`MaxCharges`, `Charges`", "entfällt"),
    ("Beute von Bäumen, Felsen, Tieren", "`DT_LootLists`", "U6 (Fällen, Sammeln)"),
    ("Händlerlisten (nur ESRPG-Standard `Default`, `Trader_Multiplayer`, kein Händler auf den Ash-Karten; nur dort: Pökelsalz, Stoff, zerriebene Blüten, Hemd)", "`DT_TradeLists`", "Dorf-Händler nach dem Gleichstand"),
    ("Stall nach Ash-Regeln", "`BP_AshStall_Holz`", "U6 nach UMPS-Züchten"),
    ("ESRPG-Modelle und -Symbole", "`/Game/EasySurvivalRPG/…`", "UMPS-Modell oder Platzhalter, Ersatz in eigenem Durchgang"),
]: w(f"| {z[0]} | {z[1]} | {z[2]} |")
w("\n## Anhang: Gegenstände, die umziehen, nach Art\n")
c = collections.Counter(k.split("_")[0] + ("_" + k.split("_")[1] if k.startswith("Ash_") else "") for k in mit)
w(", ".join(f"{k} {v}" for k, v in c.most_common()))
open(sys.argv[1], "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print(f"mit {len(mit)}, raus {len(raus_i)}, nie {len(nie)}; Rezepte mit {len(mit_r)}, raus {len(raus_r)}, nie {len(nie_r)}; freigeschaltet über Tabellen: {len(freigeschaltet)}")
print("Rezepte ohne Station:", sorted(b for b in mit_r if not station.get(b) and not b.startswith("Ash_Upgrade_")))
print("Stationen:", collections.Counter(s.split("/")[0] for b, s in station.items() if b in mit_r).most_common())
print("Unlock der übernommenen:", collections.Counter(info[b]["Unlock"] for b in mit_r if b in info))
