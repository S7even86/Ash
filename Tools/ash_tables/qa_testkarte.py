"""QA-Prüfung 07.11.: Platz 12 „QA“ auf L_AshTests (H:/ASH) hinter Platz 11, gleiche Reihe, für den Handtest der Behebungen
(Bericht docs/analysis/2026-11-07-qa-pruefung.md): Händler (Kaufen/Verkaufen ohne Gewinn), Werkbank (Reparieren zum halben Preis,
Lederwams nicht mehr an der Werkbank), Gegenstände am Boden (Stoffbeutel, Holz, Stein, Planken, Stöcke, Steinbeil).
Bauteile für den Steinbau-Punkt kommen aus dem Baumenü. Nutzt die Helfer aus u4a_testkarte.py (Schild, Prüfpunkt, Gegenstände).
Wiederholbar (eigener Ordner AshTests/12_QA wird vorher entfernt), speichert die Karte.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/qa_testkarte.py" --timeout 300"""
import unreal
TAG = "ASH-QAKARTE"
src = open("G:/Game/Tools/ash_tables/u4a_testkarte.py", encoding="utf-8").read()
exec(src.split("PL = [")[0].replace('in ("7", "8", "9", "10", "11")', 'in ("12",)'))  # Helfer, räumt nur Ordner 12_ weg
of, x, Y0 = "AshTests/12_QA", 6000.0 + 900.0 * 5, p1.y
schild("12 QA", x, Y0, of, "AshT_12_QA_Schild")
pruefpunkt(x + 230, Y0 - 330, of, "AshT_12_QA_P")
gegenstaende([("Ash_Bag_Cloth", 1), ("Ash_Wood", 30), ("Ash_Stone", 30), ("Ash_Plank", 12), ("Ash_Stick", 10),
              ("Ash_Hatchet_Stone", 1)], x, Y0, of, "12")  # nur Sinn-Regel „ok“ (Bogen, Wurfklinge, Leder haben noch keine Quelle)
setze("/Game/Ash/Characters/Enemies/AI/Characters/NPC/BP_NPC_Trader", x - 250, Y0 - 750, of, "AshT_12_Haendler")
setze("/Game/Ash/Buildings/Blueprints/Final/BP_Workbench", x + 250, Y0 - 700, of, "AshT_12_Werkbank")
schild("Trader", x - 250, Y0 - 750, of, "AshT_12_Haendler_Schild", 260, False)
schild("Workbench", x + 250, Y0 - 700, of, "AshT_12_Werkbank_Schild", 230, False)
les.save_current_level()
print(TAG, "FERTIG", of)
