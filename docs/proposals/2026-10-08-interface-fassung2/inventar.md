# Nacharbeit Inventar (Fassung 2) – Festlegungen S7even 08.10. (Vormittag), abgenommen „passt erstmal soweit“

## Fassung 3 für U4a auf UMPS (S7even 05.11.2026, abgenommen; ersetzt §2 unten, §1 Kopfzeile bleibt)
Drei Runden auf der Seite „Ash Inventar“ (https://claude.ai/artifact/MgPbCMcaoGLTjzTSzPrT75, Fassung „Endfassung mit Aufklappmenü“). Logik bleibt bei UMPS (`BPC_PlayerInventoryComponent`, nur Server-Befehle ändern Daten), Fenster als Inhalt der UMPS-Hülle `W_Inventory` (Weg A).
- **Raster:** Fenster 5 % Rand links und rechts, oben 12 %, unten 9 %; drei Spalten 31 % · Rest · 24 %, Abstand 1,6 %; dunkle Kästen wie Fassung 2.
- **Links oben, Rucksack:** Kopf „Rucksack · 14 / 60 kg“, Filterzeile (Alle, Werkzeuge, Waffen, Kleidung, Nahrung, Material, Bauteile) und Suche, Raster 5 Spalten, darunter vier Knöpfe **Fallenlassen · Alles fallenlassen (Rückfrage, Shift+G) · Zerstören (Rückfrage, Entf) · Sortieren (F)**, darunter Gewichtsleiste und Münzen.
- **Links unten, In der Nähe:** Liste der Gegenstände am Boden aus der UMPS-Beute in der Nähe, Klick nimmt einen, **T nimmt alle**; Fallengelassenes erscheint dort sofort.
- **Mitte:** echte Figur statt Umriss (UMPS-Render wie `W_ArmorPanel`), Plätze links Kopf, Brust, Hände, Beine, Füße, rechts Rucksack und **Schild** (Schild-Platz neu, S7even 05.11.); Halskette und Ringe entfallen vorerst.
- **Rechts:** Spielername, Leben und Ausdauer mit Zahl, darunter alle Werte mit Symbol: Hunger, Durst, Temperatur, Gift, Schadensminderung, Kälteschutz.
- **Aufklappmenü per Rechtsklick** (UMPS `W_Inventory_ItemOptions` im Ash-Aussehen): Ausrüsten (Enter), Teilen (Shift), Reparieren (R), Zerlegen (X), Fallenlassen (G), Zerstören (Entf, rot). Tooltip beim Überfahren wie Fassung 2.
- **Fußzeile:** Enter Benutzen · Rechtsklick Menü · Shift+G Alles fallenlassen · T Alle nehmen · F Sortieren · Q/E Reiter · Esc Zurück.
- Herstellen bleibt ein eigener Reiter, nicht im Inventar (UMPS-Dreiteilung abgelehnt).
- Schnellleiste wie in allen Fenstern gleich wie im Spiel unten in der Mitte (Herstellen Fassung 4, S7even 05.11.); das Raster endet darüber.

Vorschau (verbindlich für Anordnung und Optik): `docs/tests/seiten/ash-inventar-vorschau.html` (Artifact 9VJq3nQtsryocZqi7skBZ6),
Bild `docs/tests/bilder/interface/vorgabe/inventar-v2-vorschau.png`. Grundlage bleibt Vorschlag 17 (`vorgabe/inventar-17.png`).
Gebaut wurde in Task 4 (`Tools/setup_windows.py`, `Tools/add_windows.mjs`, `WBP_AshWindowFrame`, `WBP_AshFigure`, `WBP_AshCharacterValues`).

## 1 Kopfzeile = Fenster-Ring (gilt für ALLE Vollbild-Fenster, im Rahmen `WBP_AshWindowFrame`)
- Reiter in dieser Reihenfolge: **Inventar · Herstellen · Berufe · Fertigkeiten · Tagebuch · Karte · Zauberbuch**. Aktives Fenster größer
  (Oswald, Goldlinie darunter), die anderen klein grau; links davon Tastenkästchen Q, rechts E. **Q/E wechseln zum Nachbarn, nur bei
  offenem Fenster.** Tab (Inventar), K (Fertigkeiten), J (Tagebuch), M (Karte) springen direkt; Esc schließt.
- **Weg:** Gewicht/Münzen links, Berufsanzeige + XP-Leiste rechts, Schließen-Kreuz. Die Kopfzeile hat außer dem Ring nichts.
- Reiter, deren Fenster es noch nicht gibt, öffnen eine Seite im selben Rahmen mit Hinweis: **Berufe** = eigene Seite mit den drei
  Berufen (Inhalt aus `WBP_AshSkillsWindow`-Berufsteil/`WBP_AshProfessions`: Ring, Stufe, Fortschritt, nächste Stufe); **Zauberbuch** =
  eigene Seite mit `WBP_AshSpellList` + `WBP_AshSpellCard` (Task 5) – der Unterreiter „Rucksack · Zauberbuch“ im Inventar entfällt;
  **Herstellen** = vorerst das heutige Herstellen-Fenster (Umbau folgt nach eigener Vorschau); **Fertigkeiten** = `WBP_AshSkillsWindow`
  ohne den Berufe-Block.

## 2 Inventar-Seite
- **Links:** Filterzeile (Symbole mit Tooltip-Namen: Alle, Werkzeuge, Waffen, Kleidung, Nahrung, Material, Bauteile, Quest) + Suchfeld;
  darunter das ESRPG-Raster (`UI_Inventory`, 5 Spalten wie heute, Symbole in den Fächern etwa 25 % kleiner); darunter Knöpfe
  **Fallenlassen · Zerstören · Sortieren**; darunter Gewichtsleiste mit Zahl **und** Münzen in einer Zeile. Keine Reiter mehr.
  - Filter/Suche: ESRPG hat keinen Inventar-Filter → eigene Logik: nicht passende Fächer abdunkeln (Opacity 0,25), passende normal;
    Suche filtert nach Anzeigename (Teilstring). Kategorie aus ESRPG-Item-Daten (`ItemType`/Kategorie-Spalte per `list_functions`/Tabelle).
  - Zerstören: Gegenstand aus dem Inventar entfernen (ESRPG-Serverfunktion zum Entfernen, sonst Fallenlassen + Zerstören des Pickups),
    mit kurzer Rückfrage „Wirklich zerstören?“ (Enter ja / Esc nein). Taste Entf.
  - Sortieren (F): eigene Server-Logik über vorhandene ESRPG-Verschiebefunktionen: nach Kategorie, dann Name; Stapel bleiben.
- **Mitte:** Silhouette wie Vorschlag 17 (dünne helle Umrisslinie, keine graue Füllung; neue Pinselversion `T_AshUI_Silhouette` über
  `render_ui_brushes.py`), gleiche Größe wie heute, **mittig im Fenster**. Plätze links: Kopf, Brust, Hände, Beine, Füße; rechts:
  **Halskette, Ring 1, Ring 2, Rucksack** (beschriftet wie heute).
  - Halskette/Ringe: neue Ausrüstungsarten in ESRPG anlegen (Equipment-Slot-Definition per `list_variables`/Tabelle suchen; Kind-/
    Ash-Weg, keine ESRPG-Quelldatei ändern außer Tabellenzeilen mit `esrpg-changes.md`-Eintrag). Noch keine Gegenstände dafür – die
    Plätze existieren und nehmen später die Siegelkette/Ringe auf. Geht das nicht ohne ESRPG-Quelländerung: Plätze als Ash-Platzhalter
    (sichtbar, gedimmt, Tooltip „kommt mit der Siegelkette“) und im Bericht nennen.
- **Rechts:** **Spielername** (Oswald, Personensymbol davor) statt Berufsring; darunter Leben und Ausdauer mit Zahl; darunter „Werte“
  mit **Symbol vor jedem Namen**: Hunger, Durst, Temperatur, Nässe, Müdigkeit, Kälteschutz, Rüstung – **kein Gewicht** (steht unten
  links), keine Münzen unten rechts.
- **Fußzeile:** Enter Benutzen · R Fallenlassen · Entf Zerstören · F Sortieren · Q/E Reiter · Esc Zurück (kein „C Werte“, C-Logik raus).

## Regeln
- Editor läuft, **S7even testet parallel darin**: nur bauen, kompilieren, speichern; **kein Play** (kein run_check, kein ui_shot), bis der
  Controller „Editor frei“ meldet – dann 1-Spieler-Lauf + Bilder `inventar`, `inventar-filter`, `berufe`, `zauberbuch`, dann ein
  2-Spieler-Lauf von `check_windows.py` (anpassen: Ring-Tasten Q/E, Filter, Zerstören-Rückfrage, Sortieren, Plätze, Name rechts).
- `WBP_AshHUD`-Funktionen nur mit `ONLYFN=` schreiben (nie voller hud-Schritt; Task 5 hat eigene Funktionen angehängt – `Tools/README-ui-skripte.md`).
  Neue Funktionen lieber in `WBP_AshWindowFrame`/eigenen Widgets.
- Checkliste `docs/tests/week-13-interface-checkliste.md`: Abschnitt „Fenster 1“ (fe1–fe16) an die neue Fassung anpassen (Ring, Filter,
  Zerstören, Plätze, Name), Vorgabe `docs/proposals/2026-10-06-interface-vorgabe-fenster.md` §1/§2 nachführen (Ring statt Nachbarn,
  Filterzeile, Zerstören, Halskette/Ringe, Spielername, Gewicht unten).
- Commit nur eigene Dateien, Betreff „Interface Nacharbeit: Inventar Fassung 2 (…)“, Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>, kein Push.
