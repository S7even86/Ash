# Kupfer-Stufe (Stufe 2) – Plan, 11.10.2026

Auftrag S7even 11.10.: „Mach die Kupfer-Stufe und alle Klumpen.“ Entscheidungen 11.10.: Werkzeug-Reihenfolge Stein → Kupfer → Eisen →
Stahl → Endstufe (Bronze/Zinn entfallen); Klumpen sind ein Zwischenschritt (Erz → Schmelzofen → Klumpen → Amboss → Barren);
Barren entstehen an einem neuen Amboss. Leiter: `docs/archiv/vor-umps/analysis/2026-10-05-crafting-leiter.md` (Stufe 2/3 ergänzt).
Modelle: Artisan Tools Pack (`/Game/Vendor/ArtisanToolsPack/Meshes`), Amboss aus MGE (`BlacksmithAnvilA/C/E`, Auswahl per Bild).

## Neue Gegenstände

| Zeile | Name | Modell | Herkunft |
|---|---|---|---|
| `Ash_Copper_Lump` | Kupferklumpen | CopperLump_Mesh | Schmelzofen: 2 Kupfererz |
| `Ash_Copper_Ingot` | Kupferbarren | CopperIngot_Mesh | Amboss: 2 Kupferklumpen |
| `Ash_Iron_Lump` | Eisenklumpen | IronLump_Mesh | Schmelzofen: 2 Eisenerz (ersetzt Erz → Barren direkt) |
| `Component_IronIngot` ✔ | Eisenbarren | IronIngot_Mesh ✔ | neu: Amboss: 2 Eisenklumpen |
| `Tool_CopperHatchet` (+ `_Gut`, `_Meister`) | Kupferbeil | CopperAxe_Mesh | Amboss: Holz + Kupferbarren |
| `Tool_CopperPickaxe` (+ `_Gut`, `_Meister`) | Kupferspitzhacke | CopperPickAxe_Mesh | Amboss: Holz + Kupferbarren |
| `Ash_Knife_Copper` (+ `_Gut`, `_Meister`) | Kupfermesser | CopperCarvingKnife_Mesh | Amboss: Holz/Stock + Kupferbarren |
| Bauobjekt `Ash_Anvil` | Amboss | MGE BlacksmithAnvil (Wahl) | Werkbank: Stein + Eisen/Kupferbarren (Henne-Ei: erster Amboss aus Stein + Kupferklumpen) |

Werte zwischen Stein und Eisen: Haltbarkeit Stein 50 / **Kupfer 75** / Eisen 100, Gewicht 1,0 / 1,25 / 1,5; Ertrag/Schaden beim
Abbau über eine eigene Fähigkeits-Zeile zwischen Stein und Metall. Qualitätsstufen nach dem bestehenden Muster (ash_quality.csv).
Freischalten: Schmieden 1 (Kupfer), Eisen bleibt Schmieden 2–3.

## Schritte

1. Muster lesen: Schmelzofen-Rezepte, Werkbank als Station (BP + DT_BuildingObjects + Rezeptliste), Werkzeug-Fähigkeiten
   (Item_Launch_Tool_Stone/Metal), Gegenstands-BPs (item_bps_plan), Qualitäts-Skript.
2. Gegenstände + Rezepte über die CSV-Quellen (`ash_items_slice.csv`, `ash_recipes_slice.csv`, `ash_quality.csv`, `ash_meshes.csv`),
   Amboss als Bauobjekt nach dem Muster der Werkbank (eigene Rezeptliste).
3. Symbole rendern, Testkiste 5 (Metall) um Klumpen/Barren/Kupferwerkzeuge ergänzen.
4. Prüfungen: Tabellen-Checks (`apply_* --check`, `check_crafting`, `check_quality`, `check_icons`), ein Play-Check: Amboss setzen,
   Klumpen → Barren → Kupferbeil herstellen, Baum fällen. Danach Handtest-Liste für S7even.

Vor jedem Editor-Lauf: Absprache mit dem Chat, der gerade den Editor nutzt; Play-Check vorher prüfen. Commits nur auf
`phase0-fundament` (Arbeitsordner stand 11.10. auf `spike-gasp` eines anderen Chats).

## Stand 11.10. nachts

Vorbereitet (nur Quellen, NICHT eingespielt – Ash-Editor wartet auf S7even, Dialog „Restore Packages“; laut ESRPG-Chat „nicht wiederherstellen“):
- `ash_items_slice.csv`: Ash_Copper_Lump, Ash_Copper_Ingot, Ash_Iron_Lump, Tool_CopperHatchet (Schaden 12, Holz 20, Erz 8, 75 Haltbarkeit, 1,25 kg),
  Tool_CopperPickaxe (12/8/20), Ash_Knife_Copper (Schaden 7, 350), Ash_Build_Anvil (Bau-Gegenstand → Bauzeile Ash_Anvil).
- `ash_recipes_slice.csv`: Schmelzofen Erz×2 → Klumpen (Kupfer, Eisen); Amboss Klumpen×2 → Barren; Amboss Kupferwerkzeuge (Holz + 2–3 Barren);
  Werkbank Amboss (Stein 20, Kupferklumpen 6, Holz 10). `ash_quality.csv`: gut/meister für die drei Kupferwerkzeuge.
- `ash_recipe_info.csv`: Stufe 2, Schmieden 1; ESRPG-Rezept Furnace_IronIngot (Erz → Barren direkt) auf „Raus“.
- `ash_meshes.csv` + `item_bps_plan.py`: Startwerte und BPs CopperHatchet/CopperPickaxe/CopperKnife.
- `apply_slice.py`: Ausrüstungswerte der Vorlage dürfen jetzt ersetzt werden (vorher Fehler).

Offen (Editor): Amboss-Modell wählen (MGE A/C/E), Bauzeile Ash_Anvil + BP_AshAnvil (Kind von BP_Building_Mortar, Rezeptliste „Anvil“ neu in DT_CraftingLists),
einspielen (apply_items/apply_recipes/apply_quality/apply_recipe_info/setup_item_bps), Symbole, Testkiste 5, Prüfungen ohne Play-Kette.
