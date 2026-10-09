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

## Fassung 3 – S7even 09.10. „passt so“ (Abnahme fe11, fe12, fe13)
Vorschau (verbindlich): `docs/tests/seiten/ash-herstellen-v3-vorschau.html` (Artifact 8JdrVuijSNpFPHctDDFBuj, gebaut von
`Tools/build_herstellen_v3.py`). Ändert gegenüber Fassung 2 nur die Mitte und die Fußzeile:
- **Werkbank:** oben „Dein Rucksack“ und „Werkbank“ nebeneinander, je **4 Fächer breit** (größere Fächer); im Werkbank-Kasten unten
  die Knöpfe **Reparieren (R)** für den gewählten beschädigten Gegenstand und **Alles reparieren**. Darunter die **Warteschlange** über
  die ganze Mittelbreite (Felder, Klick auf einen Auftrag bricht ihn ab, Alle · 10 · Leeren). Rechts das Rezept **wie von Hand**
  (ohne Warteschlange, ohne Reparieren).
- **Lagerfeuer (und Ofen):** derselbe Aufbau; rechts neben dem Rucksack das Feuer mit Brennstoffleiste, Brennstoff- und Koch-Fächern.
- **Von Hand:** Rucksack über die ganze Mittelbreite (7 breit), darunter neu die Warteschlange „Aus der Hand“ (Herstell-Bauteil der Figur).
- **Schnellleiste:** kein eigener Kasten im Fenster – sie bleibt an ihrem HUD-Platz unten in der Mitte (9 + Lichtplatz) und ist bei
  offenem Herstellen-Fenster sichtbar und bedienbar (ziehen zwischen Rucksack und Leiste). Die Spalten enden darüber; die Tastenhinweise
  stehen links („Q/E Reiter · Esc Zurück“) und rechts („Enter Herstellen · F Anheften · R Reparieren“) neben ihr.
- **Skalierung:** Entwurf für 1920 × 1080, DPI-Regel kürzeste Seite (720 p 0,67 · 1080 p 1 · 1440 p 1,33 · 2160 p 2); bei 21:9 wird die
  Mittelspalte breiter (beim Bau prüfen).
- **Gebaut 09.10. abends** (`Tools/add_windows.mjs` Schritt hud: EnsureFrames, LayoutCrafting, FitCraftInventory, FitStation,
  LayoutWindow, RepairAllAtBench): Rezeptliste 470 breit; Rucksack an Stationen 4 × 5 (Maßstab 0,86), von Hand 7 × 3 (0,92); Werkbank-Fach
  4 breit, Lagerfeuer-Speisen 3 breit; Warteschlangen-Block des Rezept-Kastens in einem eigenen Kasten unter der Zeile; Schnellleiste an der
  Inventar-Stelle (sichtbar); Fußzeile links „Q/E Reiter · Esc Zurück“, rechts „Enter Herstellen · F Anheften (· R Reparieren)“.
  Kontrollbilder `Tools/shot_herstellen.py`. Offen: ESRPG-Knöpfe „Ignite/Take all“ am Lagerfeuer noch englisch.
