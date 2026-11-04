"""U3a Aufgabe a4: je Ash-Essen eine Klasse (Kind von BP_Holdable_Edible) mit den Ash-Werten in „Survival Item Data“.
Werte aus docs/reference/essen-werte.md, umgerechnet in UMPS-Punkte (Höchstwert 100: Prozent = Punkte, sofort + über Zeit zusammen).
Ohne Ash-Wert: Vorschlag (steht im Plan unter „Fragen für den Morgen“). Ausdauer kennt UMPS-Essen nicht.
Schreibt H:/ASH/Saved/u3/essen_klassen.csv (Gegenstand, Klasse) für u3_umrechnen.py.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_essen.py" --timeout 300"""
import csv, unreal
TAG = "ASH-U3ESSEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject")
ORDNER = "/Game/Ash/Items/Holdable/Edibles/Ash"
ELTERN = "/Game/Ash/Items/Holdable/Edibles/BP_Holdable_Edible"
# Gegenstand: (Leben, Hunger, Durst, Gift)
W = {}
for k in ("Ash_Meat_Raw", "Ash_Fish_Blue", "Ash_Fish_Orange"): W[k] = (-10, 10, -25, 0)
for k in ("Ash_Meat_Cooked", "Ash_Fish_Blue_Cooked", "Ash_Fish_Orange_Cooked", "Ash_Egg_Cooked"): W[k] = (5, 25, 0, 0)
W["Ash_Meat_Burned"] = (-5, 10, -25, 0)
W["Ash_Pepper"] = (5, 5, -25, 0)
W["Ash_Corn"] = (5, 15, 0, 0); W["Ash_Beet"] = (10, 10, 0, 0); W["Ash_Pumpkin"] = (30, 30, 0, 0); W["Ash_Cabbage"] = (10, 10, 0, 0)
for k in ("Ash_Berries", "Ash_Berries_Blueberry", "Ash_Berries_Raspberry", "Ash_Mushroom_Porcini", "Ash_Mushroom_Honey"): W[k] = (5, 10, 5, 0)
W["Ash_Drink_Red"] = (25, 0, 0, 0); W["Ash_HealthPotion_2"] = (50, 0, 0, 0); W["Ash_HealthPotion_3"] = (75, 0, 0, 0)
W["Ash_HerbalPotion_1"] = (15, 0, 15, 0); W["Ash_HerbalPotion_2"] = (30, 0, 30, 0); W["Ash_HerbalPotion_3"] = (45, 0, 45, 0)
W["Ash_Essence_Distilled"] = (-25, -10, -10, 0)
# ohne Ash-Wert, Vorschlag (Fragen für den Morgen)
W["Ash_Food_Stew"] = (15, 50, 0, 0); W["Ash_Food_FishSoup"] = (10, 40, 10, 0); W["Ash_Food_VegSoup"] = (5, 30, 10, 0)
W["Ash_Tea_Herbal"] = (5, 0, 30, 0); W["Ash_Water_Boiled"] = (0, 0, 40, 0); W["Ash_Honey"] = (5, 15, 0, 0)
W["Ash_Waterskin"] = (0, 0, 30, 0); W["Ash_GlassBottle"] = (0, 0, 25, 0); W["Ash_ClayJug"] = (0, 0, 30, 0)
# Ausdauertränke: UMPS-Essen kennt keine Ausdauer -> vorerst ohne Wirkung (Fragen für den Morgen)
for k in ("Ash_Drink_Blue", "Ash_StaminaPotion_2", "Ash_StaminaPotion_3"): W[k] = (0, 0, 0, 0)

def make_bp(name):
    path = f"{ORDNER}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path): return unreal.load_asset(path)
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.load_asset(ELTERN).generated_class())
    return unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ORDNER, None, f)

zeilen = []
for item, (h, hu, d, t) in sorted(W.items()):
    name = "BP_AshEdible_" + item[len("Ash_"):]
    bp = make_bp(name)
    cdo = unreal.get_default_object(bp.generated_class())
    s = cdo.get_editor_property("Survival Item Data")
    txt = s.export_text()
    import re
    for feld, wert in (("HealthtoAdd", h), ("HungertoAdd", hu), ("ThirsttoAdd", d), ("ToxictoAdd", t)):
        txt = re.sub(rf"({feld}_\d+_[0-9A-F]+=)[-\d.]+", rf"\g<1>{wert:.6f}", txt)
    assert s.import_text(txt), item
    cdo.set_editor_property("Survival Item Data", s)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
    nach = unreal.get_default_object(bp.generated_class()).get_editor_property("Survival Item Data").export_text()
    assert f"HungertoAdd" in nach
    zeilen.append((item, f"{ORDNER}/{name}.{name}_C"))
    print(TAG, item, h, hu, d, t)
with open("H:/ASH/Saved/u3/essen_klassen.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["item", "klasse"]); w.writerows(zeilen)
print(TAG, "FERTIG", len(zeilen), "Klassen")
