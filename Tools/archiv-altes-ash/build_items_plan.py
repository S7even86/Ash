# Hausteile als Gegenstände (Entscheidung S7even 07.10.: „alle Hausteile als Items, wie bei Conan und ARK“).
# Eine Quelle für die Holz-Hausteile, die bisher nur über den Bauplan (Rad) gingen: Gegenstand Ash_Build_<Teil> setzt die
# ESRPG-Zeile Building_Modular_<Teil>; die Kosten des alten Bau-Rezepts (DT_Blueprints Modular_*) zahlt man jetzt beim
# Herstellen (Figur oder Werkbank), Setzen kostet nichts mehr, Abreißen (Pickup) gibt den Gegenstand zurück.
# Steinteile bleiben Aufwertungen der Holzteile (Hammer-Menü, ESRPG UpgradeBlueprint).
# Wird per exec() geladen (Editor-Python hat Tools nicht im Pfad) bzw. von Tools/gen_build_items.py gelesen.
# Teil: (BO-Zeile, altes Bau-Rezept, deutscher Name, Beschreibung, Kosten, Zeit s)
# PARTS (Holz) und STONE (Stein) stehen seit 28.10. in Tools/hausteile_plan.py (FORMEN/MESH, Kapitel Bauen, House Forge)
# Schon Gegenstände (Rezepte an Figur/Werkbank), bekommen nur die Rückgabe beim Abreißen
PICKUP_ONLY = ["Building_Door", "Building_Window", "Building_Reinforced_Door", "Building_SpikedWall",
               "Building_SpikedWall_Fortified", "Building_SpikedWall_Gate", "Building_Farming_Fence_Large_001",
               "Building_Farming_Fence_Large_002", "Building_Farming_Fence_Large_003", "Building_Farming_Fence_Short_001",
               "Building_Farming_Fence_Short_002", "Building_Farming_Fence_Gate_001"]
MAX_STACK = 20
# Gewicht = Gewicht der Rohstoffe (DT_Items)
KG = {"Component_Wood": 0.5, "Ash_Straw": 0.05, "Component_Stone": 0.5, "Component_Plank": 0.25, "Component_Fiber": 0.01,
      "Ash_Stick": 0.2, "Component_IronIngot": 1.0}


def item_row(part):
    return "Ash_Build_" + part


def recipe_row(part):
    return "Ash_Recipe_Build_" + part


def stone_part(part):
    return "Stone_" + part


def weight(cost):
    return round(sum(KG[n] * int(a) for n, a in (c.split(":") for c in cost.split(";"))), 2)


def wood_cost(base):
    """Holzteil nach ARK (S7even 07.10.: „Ressourcenmengen auch für Holzbauteile“; ARK Holzfundament 80 Holz, 20 Stroh,
    15 Faser; Holzwand 40/10/7): Holz wie bisher (Spalte Kosten in PARTS), Stroh = 1/4 davon (Dächer: ihr eigenes Stroh,
    wenn mehr), Faser = 3/16 davon (gerundet)."""
    c = {n: int(a) for n, a in (x.split(":") for x in base.split(";"))}
    w = c.get("Component_Wood", 0)
    out = {"Component_Wood": w, "Ash_Straw": max(c.get("Ash_Straw", 0), w // 4), "Component_Fiber": (w * 3 + 8) // 16}
    return ";".join(f"{n}:{a}" for n, a in out.items() if a > 0)


def stone_cost(base):
    """Steinteil nach ARK (S7even 07.10.): Stein = Holzmenge des Holzteils, Holz = Hälfte (aufgerundet),
    Stroh = 3/8 davon (abgerundet) bzw. das Stroh des Holzteils (Dächer), wenn das mehr ist. Keine Bretter."""
    c = {n: int(a) for n, a in (x.split(":") for x in base.split(";"))}
    w = c.get("Component_Wood", 0)
    straw = max(c.get("Ash_Straw", 0), w * 3 // 8)
    out = {"Component_Stone": w, "Component_Wood": (w + 1) // 2, "Ash_Straw": straw}
    return ";".join(f"{n}:{a}" for n, a in out.items() if a > 0)


def upgrade_cost(base):
    """Hammer-Aufwertung Holz -> Stein: was dem Steinteil über das Holzteil (wood_cost) hinaus fehlt"""
    w = {n: int(a) for n, a in (x.split(":") for x in wood_cost(base).split(";"))}
    s = {n: int(a) for n, a in (x.split(":") for x in stone_cost(base).split(";"))}
    return ";".join(f"{n}:{a - w.get(n, 0)}" for n, a in s.items() if a - w.get(n, 0) > 0)


def add_costs(a, b):
    """„Component_Wood:8“ + „Component_Stone:8;Component_Plank:4“ -> zusammengezählt, Reihenfolge wie gelesen"""
    out = {}
    for c in (a + ";" + b).split(";"):
        if c:
            n, x = c.split(":")
            out[n] = out.get(n, 0) + int(x)
    return ";".join(f"{n}:{x}" for n, x in out.items())
