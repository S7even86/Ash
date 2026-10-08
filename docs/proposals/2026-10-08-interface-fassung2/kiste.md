# Nacharbeit Kiste und Beute (Fassung 2) – Festlegungen S7even 08.10. (Mittag), abgenommen „Kiste etc passt“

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
