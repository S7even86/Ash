# Nacharbeit Kiste und Beute (Fassung 2) – Festlegungen S7even 08.10. (Mittag), abgenommen „Kiste etc passt“

## Fassung 3 für U4a auf UMPS (S7even 05.11.2026; ersetzt die Spalten-Aufteilung unten, Kopfzeile bleibt)
Gewählt auf der Seite „Ash Kiste“ (https://claude.ai/artifact/XrwcXhrYkEaX54D9qK1R87, Fassung „Knöpfe unter der Truhe“). Logik bei UMPS (`BPC_ChestInventoryComponent`, `CLIENT Open Chest Inventory`), Weg A.
- **Kopfzeile:** kein Ring; Name des Behälters (Oswald) und Zeile darunter wie in Fassung 2.
- **Zwei gleich große Kästen** nebeneinander, Ränder 8 %, oben 13 %, unten 17 % (Schnellleiste), Abstand 2 %: links „Dein Rucksack“ (Hinweis „Doppelklick legt um“, Gewicht unten), rechts der Behälter mit „n Fächer“. Beide **7 Spalten, gleiche große Fachgröße** (4,9 %).
- **Knöpfe als Reihe unten im Behälter-Kasten**, Tasten an den Knöpfen: **Alles nehmen (T, gold) · Alles einlagern (G) · Gleiche stapeln (H) · Sortieren (F)**. Grab: nur Alles nehmen + Sortieren; Kadaver: nur Alles nehmen. Keine Tastenzeile, unten links nur Esc.
- **Schnellleiste** wie in allen Fenstern gleich wie im Spiel unten in der Mitte.

Vorschau (verbindlich): `docs/tests/seiten/ash-kiste-vorschau.html` (Artifact TCBw6rshsqt4pMvxx1J8ws; #truhe, #grab, #kadaver), Bild
`docs/tests/bilder/interface/vorgabe/kiste-v2-vorschau.png`. Ersetzt das rohe ESRPG-Fenster (INVENTORY/LOOT/Take all) und den
Task-5-Entwurf `WBP_AshLootFrame`; Weg A (ESRPG-Container-Widget umhängen).

- **Kopfzeile:** kein Ring. Mitte: Name des Behälters (Oswald 1,45 em) und darunter eine Zeile (Truhe: Ort · „n von m Fächern belegt“;
  Grab: Ort · Tag n, hh:mm; Kadaver: „Kadaver · verwest in n min“). Links/rechts nichts.
- **Links (1fr):** Kasten „Dein Rucksack“ (ESRPG `UI_Inventory` umgehängt, 7 Spalten, gleiche Fachgröße wie Herstellen), Hinweis
  „Doppelklick legt um“, darunter Gewichtsleiste mit Zahl und Münzen.
- **Mitte (13 em):** Überschrift „Tausch“, Knöpfe untereinander: **Alles nehmen (T, gold)**, **Alles einlagern (G)**, **Gleiche stapeln (H)**
  (legt vom Rucksack alles in die Truhe, was dort schon liegt), **Sortieren (F)** (Truhe sortieren). Grab: nur Alles nehmen + Sortieren;
  Kadaver: nur Alles nehmen. Knöpfe nur mit vorhandener ESRPG-Transferfunktion, sonst eigene Server-Logik über die vorhandenen
  Verschiebe-Funktionen (`BP_ContainerComponent`), wie beim Inventar-Sortieren.
- **Rechts (1fr):** Kasten mit Behältername und rechts „n Fächer“ / „n Gegenstände“; Grab zusätzlich rote Zeile „zerfällt in n min“
  (Totenkopf-Symbol, nur bei DestroyTime > 0); Fächer in derselben Fachgröße, 7 Spalten. Kadaver: wenige Fächer (Ausbeute).
- Kästen nur so hoch wie ihr Inhalt, vertikal mittig; Doppelklick/Ziehen legt einzelne Gegenstände um (ESRPG).
- **Fußzeile:** T Alles nehmen · G Alles einlagern · H Gleiche stapeln · F Sortieren · Esc Zurück (je nach Behälter).
- Prüfung: Schritte in `check_windows2.py` (Truhe, Grab mit Restzeit, Kadaver); Bilder `truhe`, `grab`, `kadaver`.
