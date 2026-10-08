# Nacharbeit Herstellen (Fassung 2) – Festlegungen S7even 08.10. (Vormittag), abgenommen „das passt so“

Vorschau (verbindlich): `docs/tests/seiten/ash-herstellen-vorschau.html` (Artifact Hv3pe5MDvt2ioMJSnyyLLX, Ansichten #hand, #werkbank,
#feuer), Bild `docs/tests/bilder/interface/vorgabe/herstellen-v2-vorschau.png`. Baut auf dem Rahmen/Ring aus „Inventar Fassung 2“ auf.

## Grundriss (alle Orte gleich)
- **Kopfzeile:** nur der Fenster-Ring, „Herstellen“ aktiv. Keine Reiter „Herstellen · Reparieren“ mehr, keine Berufsanzeige, kein Kreuz.
- **Links (30 em):** Filterzeile (Symbole mit Tooltip: Alle, Werkzeug, Waffen, Kleidung, Überleben, Material, Bauteile, Stationen) +
  Suchfeld; darunter die Rezeptliste in Gruppen (ESRPG `UI_CraftingList` umgehängt, Gruppenköpfe wie Task 4), Statuszeile grün
  „Alle Teile da“ / rot „X fehlt n“, rechts die Qualität.
- **Mitte:** Kasten **„Dein Rucksack“** = das ESRPG-Spielerinventar (`UI_Inventory`, 7 Spalten), Zutaten des gewählten Rezepts
  **grün umrandet**, darunter Gewichtsleiste mit Zahl und Münzen in einer Zeile. Von Hand 4 Reihen hoch; an einer Station 3 Reihen,
  darunter der **Stationskasten** in derselben Fachgröße (7 Spalten): Titel (Werkbank/Lagerfeuer/…), rechts „<Name> arbeitet hier“
  (`AC_AshCraftTracker.LastActive`), die Station-Fächer (ESRPG-Container der Station, bisher `WBP_AshWorkbenchContainer`/Lagerfeuer-Fächer),
  beim Lagerfeuer darüber die Brennstoffleiste („Brennstoff: Holz n · brennt noch m min“). Der Stationskasten füllt die Höhe bis unten.
- **Rechts (26 em):** das gewählte Rezept: Bild, Name, Art · Qualität, Beschreibung (max. 2 Zeilen), Zutaten als Zeilen mit „Vorrat / Bedarf“
  (grün wenn genug), Zeile Menge [−] n [+] · Dauer, Knöpfe **Herstellen (Enter) · Anheften (F)**, an der Werkbank zusätzlich
  **Reparieren (R)** für einen beschädigten Gegenstand in einem Werkbank-Fach (Kosten als Tooltip); darunter an Stationen die
  **Warteschlange**: Titel, rechts „<Station> · n läuft“, Felder + Alle · 10 · Leeren in einer Zeile (ESRPG `UI_CraftingQueue` umgehängt);
  darunter die Werte des Rezepts kompakt in einer Zeile (Symbol Name Zahl …) und die Berufsleiste.
- **Fußzeile:** Enter Herstellen · F Anheften · (R Reparieren) · Q/E Reiter · Esc Zurück.
- Von Hand: kein Stationskasten, keine Warteschlange, kein Reparieren.

## Technik-Hinweise
- Herstellen am Figur-Inventar läuft wie bisher über den Ring-Reiter (kein Knopf „Herstellen“ mehr im Inventar).
- Reparieren: Logik aus Task 4/„Tests“-Chat (`WBP_AshWorkbenchContainer` BtnRepair/RepairInfo) auf den Knopf rechts umlegen; Auswahl =
  angeklicktes Fach im Stationskasten.
- Brennstoff: Zeitgeber ist privat (Task 4) → Leiste aus Brennstoffmenge/Verbrauch schätzen oder nur an/aus + Menge zeigen; ehrlich im Bericht.
- Prüfung: `check_windows.py` Herstellen-Schritte anpassen (von Hand, Werkbank mit Reparieren, Lagerfeuer); Bilder `herstellen-hand`,
  `herstellen-werkbank`, `herstellen-lagerfeuer`.
