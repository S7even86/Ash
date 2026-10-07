# Hausteile als Gegenstände (Entscheidung S7even 07.10.: „alle Hausteile als Items, wie bei Conan und ARK“).
# Eine Quelle für die Holz-Hausteile, die bisher nur über den Bauplan (Rad) gingen: Gegenstand Ash_Build_<Teil> setzt die
# ESRPG-Zeile Building_Modular_<Teil>; die Kosten des alten Bau-Rezepts (DT_Blueprints Modular_*) zahlt man jetzt beim
# Herstellen (Figur oder Werkbank), Setzen kostet nichts mehr, Abreißen (Pickup) gibt den Gegenstand zurück.
# Steinteile bleiben Aufwertungen der Holzteile (Hammer-Menü, ESRPG UpgradeBlueprint).
# Wird per exec() geladen (Editor-Python hat Tools nicht im Pfad) bzw. von Tools/gen_build_items.py gelesen.
# Teil: (BO-Zeile, altes Bau-Rezept, deutscher Name, Beschreibung, Kosten, Zeit s)
PARTS = {
    "Foundation": ("Building_Modular_Foundation", "Modular_Foundation", "Holzfundament", "Tragender Boden für jedes Haus. Braucht festen Grund.", "Component_Wood:8", 4),
    "TriangleFoundation": ("Building_Modular_TriangleFoundation", "Modular_Triangle_Foundation", "Dreieck-Fundament", "Halbes Fundament für Ecken und Erker.", "Component_Wood:4", 3),
    "Ramp": ("Building_Modular_Ramp", "Modular_Ramp", "Holzrampe", "Schräger Aufgang auf ein Fundament.", "Component_Wood:4", 3),
    "Wall": ("Building_Modular_Wall", "Modular_Wall", "Holzwand", "Volle Wand aus Brettern.", "Component_Wood:4", 3),
    "DoorFrame": ("Building_Modular_DoorFrame", "Modular_Doorframe", "Türrahmen", "Wand mit Öffnung für eine Tür.", "Component_Wood:4", 3),
    "WindowFrame": ("Building_Modular_WindowFrame", "Modular_Windowframe", "Fensterrahmen", "Wand mit Öffnung für ein Fenster.", "Component_Wood:4", 3),
    "Fence": ("Building_Modular_Fence", "Modular_Fence", "Holzgeländer", "Niedriges Geländer für Kanten und Treppen.", "Component_Wood:2", 2),
    "Ceiling": ("Building_Modular_Ceiling", "Modular_Ceiling", "Holzdecke", "Decke und Boden für das obere Stockwerk.", "Component_Wood:4", 3),
    "TriangleCeiling": ("Building_Modular_TriangleCeiling", "Modular_Triangle_Ceiling", "Dreieck-Decke", "Halbe Decke für Ecken.", "Component_Wood:3", 2),
    "TriangleWall_Left": ("Building_Modular_TriangleWall_Left", "Modular_Sloped_Wall_Left", "Schrägwand links", "Wand unter einem schrägen Dach, linke Seite.", "Component_Wood:4", 3),
    "TriangleWall_Right": ("Building_Modular_TriangleWall_Right", "Modular_Sloped_Wall_Right", "Schrägwand rechts", "Wand unter einem schrägen Dach, rechte Seite.", "Component_Wood:4", 3),
    "Stairs": ("Building_Modular_Stairs", "Modular_Stairs", "Holztreppe", "Treppe ins nächste Stockwerk.", "Component_Wood:6", 4),
    "Roof": ("Building_Modular_Roof", "Modular_Roof", "Strohdach", "Schräges Dach aus Holz und Stroh.", "Component_Wood:5;Ash_Straw:6", 4),
    "RoofWall": ("Building_Modular_RoofWall", "Modular_Top_Triangle_Wall", "Giebelwand", "Dreieckige Wand unter dem Dachfirst.", "Component_Wood:3", 2),
    "TopRoof": ("Building_Modular_TopRoof", "Modular_Half_Roof", "Halbes Strohdach", "Flaches halbes Dach aus Holz und Stroh.", "Component_Wood:3;Ash_Straw:4", 3),
}
# Schon Gegenstände (Rezepte an Figur/Werkbank), bekommen nur die Rückgabe beim Abreißen
PICKUP_ONLY = ["Building_Door", "Building_Window", "Building_Reinforced_Door", "Building_SpikedWall",
               "Building_SpikedWall_Fortified", "Building_SpikedWall_Gate", "Building_Farming_Fence_Large_001",
               "Building_Farming_Fence_Large_002", "Building_Farming_Fence_Large_003", "Building_Farming_Fence_Short_001",
               "Building_Farming_Fence_Short_002", "Building_Farming_Fence_Gate_001"]
# Steinteile (S7even 07.10.: „Steinteile soll man auch einzeln bauen können“, Zerstören gibt Stein UND Holz zurück):
# eigener Gegenstand Ash_Build_Stone_<Teil> für die Aufwertungs-Zeile des Holzteils (DT_BuildingObjects UpgradeObject);
# Kosten nach ARK (stone_cost, S7even 07.10.), nur an der Werkbank, Beruf Holz Stufe 2; Zerstören gibt genau die Kosten
# zurück. Aufwerten mit dem Hammer kostet die Differenz zum Holzteil (upgrade_cost, DT_Blueprints Modular_Stone_*); ein
# aufgewertetes Teil gibt beim Zerstören dasselbe zurück wie ein direkt gebautes.
# Teil: (deutscher Name, Beschreibung) – Kosten/Zeilen rechnet Tools/gen_build_items.py aus den Tabellen
STONE = {
    "Foundation": ("Steinfundament", "Gemauerter Boden, hält viel mehr aus als Holz."),
    "TriangleFoundation": ("Dreieck-Steinfundament", "Halbes Steinfundament für Ecken."),
    "Ramp": ("Steinrampe", "Gemauerter Aufgang auf ein Fundament."),
    "Wall": ("Steinwand", "Gemauerte Wand mit Holzbalken."),
    "DoorFrame": ("Stein-Türrahmen", "Steinwand mit Öffnung für eine Tür."),
    "WindowFrame": ("Stein-Fensterrahmen", "Steinwand mit Öffnung für ein Fenster."),
    "Fence": ("Steingeländer", "Niedrige Brüstung aus Stein."),
    "Ceiling": ("Steindecke", "Feste Decke und Boden für das obere Stockwerk."),
    "TriangleCeiling": ("Dreieck-Steindecke", "Halbe Steindecke für Ecken."),
    "TriangleWall_Left": ("Stein-Schrägwand links", "Steinwand unter einem schrägen Dach, linke Seite."),
    "TriangleWall_Right": ("Stein-Schrägwand rechts", "Steinwand unter einem schrägen Dach, rechte Seite."),
    "Stairs": ("Steintreppe", "Gemauerte Treppe ins nächste Stockwerk."),
    "Roof": ("Schindeldach", "Schräges Dach aus Brettern, dichter als Stroh."),
    "RoofWall": ("Stein-Giebelwand", "Dreieckige Steinwand unter dem Dachfirst."),
    "TopRoof": ("Halbes Schindeldach", "Flaches halbes Dach aus Brettern."),
}
MAX_STACK = 20
# Gewicht = Gewicht der Rohstoffe (DT_Items)
KG = {"Component_Wood": 0.5, "Ash_Straw": 0.05, "Component_Stone": 0.5, "Component_Plank": 0.25, "Component_Fiber": 0.01}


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
