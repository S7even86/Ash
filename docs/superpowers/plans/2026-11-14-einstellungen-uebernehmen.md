# Einstellungen: Knopf „Apply“ und wirkungslose Zeilen reparieren (14.11.)

## Ziel
1. Im Fenster `WBP_AshSettings` wirkt eine Änderung nicht mehr sofort. Ein Klick auf ‹ › ändert nur den angezeigten Wert. Erst der neue Knopf **Apply** (DE „Übernehmen“) speichert und wendet alle offenen Änderungen an, auch die von anderen Reitern.
2. Jede sichtbare Einstellung wirkt nach Apply wirklich, im laufenden Spiel und nach Neustart. Was sich nicht anschließen lässt, verschwindet aus der Liste (keine Zeile ohne Nutzen).

S7even 14.11. nachts, sinngemäß: „Alles wird direkt übernommen, lieber einen Knopf drücken. Viele vorhandene Einstellungen funktionieren nicht. Fix das ganze.“

## Voraussetzungen
- Editor frei: ED61 fertig, Sperre `H:/ASH/Saved/ash_editor.lock` frei oder eigene. Play aus.
- Bauweg wie bisher: `Tools/u4b_menue.py` mit neuem `ABSCHNITT` (Muster `s6n_zeile`/`s6n_fenster`, Zeilen 4132–4430). Das Skript enthält den Ist-Zustand: Liste `EINST_N`, `R_UEBERNEHMEN_N`, `sonder_lesen()`, `sonder_schreiben()`, `BPC_AshEinstellungen` (`s6n_start`). Sprach-Nacharbeit ab Zeile 8181 (`AshTxK`, Texte über String Table `ST_AshUI`) nicht überschreiben: vor jedem `schreiben()` den Live-Graphen lesen und nur die genannten Stellen ändern.
- Neue Texte zuerst Englisch, Deutsch als Übersetzung in `ST_AshUI` (Regel Sprache).
- Menüs nur Klicken: kein Tasten-Kästchen am Knopf.

## Aufgaben

### 1. Ist-Zustand lesen (ohne Ändern)
- Live-Graphen lesen: `WBP_AshSettingRow` (Aendern, Uebernehmen, Setzen, SonderSchreiben), `WBP_AshSettings` (ReiterZeigen, ZeilenBauen, Standard, EventGraph, OnKeyDown).
- Aus den Paket-Blueprints herausfinden, wann die Werte gelesen werden:
  - `ThirdPersonCharacter`: „Get Camera FOV“ (liest Control Settings) – wann aufgerufen? Mausempfindlichkeit: wo multipliziert?
  - `W_HUD`: Funktion „Update UI“ (liest UI Settings: Minimap, Chat, Bildrate, Untertitel) – wer ruft sie? Was ruft `W_OptionButton_UI` / `W_OptionButton_Controlls` nach einer Änderung auf?
  - `BP_PlayerController`: wird `SCM_Master` gepusht (`PushSoundMixModifier`)? Ohne Push wirkt `SetSoundMixClassOverride` nicht.
  - `BPC_AshWeltDaten`: liest es `AshWerte` „autosave“?
- Ergebnis als Tabelle in den Bericht: Schlüssel · wird gelesen von · wann · wirkt heute ja/nein.

### 2. Knopf Apply
- `WBP_AshSettings`: neue Variable `Offen` (Map String→Int). Neuer Knopf `KnopfUebernehmen` im selben Stil und in derselben Leiste wie `KnopfStandard`/`KnopfZurueck`, Text „Apply“/„Übernehmen“. Gesperrt (`SetIsEnabled false`), solange `Offen` leer ist.
- `WBP_AshSettingRow.Aendern`: ruft `Uebernehmen` nicht mehr auf, sondern trägt Schlüssel → Index in `Owner.Offen` ein (Owner-Variable setzen in `ZeilenBauen`, falls noch leer) und schaltet den Knopf frei. Wert in der Zeile gold färben, solange er offen ist.
- `Setzen`: liegt der Schlüssel in `Owner.Offen`, diesen Index zeigen (sonst wie heute). Damit überleben offene Werte den Reiterwechsel.
- `Standard`: setzt nur die Anzeige und trägt in `Offen` ein, ruft nicht `Uebernehmen`.
- Neue Funktion `AllesUebernehmen`: für jeden Eintrag in `Offen` die Zeile aus `DKey`/`DLabel`/`DWerte`/`DStd`/`DText` bauen (unsichtbar, `CreateWidget` + `Setzen`), `SetIndex`, `Uebernehmen`. Danach `Offen` leeren, aktuellen Reiter neu zeigen, Knopf sperren. `textgroesse` steht zweimal in der Liste: Map verhindert Doppeltes.
- Schließen (Esc, Zurück) mit offenen Änderungen: verwerfen, nichts anwenden. (Rückfrage-Fenster ist nicht verlangt.)
- `Uebernehmen` selbst bleibt die eine Stelle, die speichert und anwendet.

### 3. Wirkungslose Zeilen anschließen
Nach Aufgabe 1 je Zeile, nur an der Wurzel (eine Stelle, über die alle Wege laufen):
- **Sichtfeld, Mausempfindlichkeit, Untertitel, Minikarte, Chat, Bildrate anzeigen:** nach `Uebernehmen` dieselbe Auffrischung auslösen, die die Paket-Optionsknöpfe auslösen (z. B. `W_HUD.Update UI`, Kamera-FOV neu setzen). Kein Nachbau der Paket-Logik.
- **Lautstärken:** Wirkt der Override nicht, `SCM_Master` einmal pushen (in `BPC_AshEinstellungen.AnwendenE`, vor `TonAlleE`).
- **Fenstermodus, Auflösung, VSync, Bildrate, Grafik, Lumen, Sprache:** im eigenständigen Spiel prüfen (im Editor-Play wirken sie nicht; das ist kein Fehler). Beim Öffnen echten Wert aus GameUserSettings lesen (heute nur gespeicherter Index) – in `SonderLesen` ergänzen für `fenster`, `aufloesung`, `vsync`, `bildrate`.
- **Nur gespeichert, ohne Leser** (laut Binärsuche liest außer dem Fenster niemand `hud`, `lebensanzeige`, `kompass`, `zahlen`, `schaden`, `textgroesse`, `hinweise`, `untertitelgroesse`; `autosave` nur, falls `BPC_AshWeltDaten` es nicht liest): anschließen, wenn das Gegenstück im HUD schon existiert und es ein einzelner Schalter ist (z. B. HUD-Dichte Aus → HUD verbergen, Kompass an/aus). Sonst die Zeile aus `EINST_N` nehmen und in STAND unter „Fragen für morgens“ vermerken, welche Zeilen bis zum HUD-Umbau fehlen.
- Text „Wirkt sofort“ in den Erklärungen durch „Wirkt nach Apply“ ersetzen (EN und DE).

### 4. Testkarte und Prüfung
- Editor-Play (Lobby → Einstellungen): Wert ändern → nichts passiert; Reiter wechseln und zurück → Wert offen (gold); Apply → wirkt, Knopf gesperrt; Fenster schließen ohne Apply → beim Öffnen alter Wert.
- Je Zeile aus Aufgabe 3 ein Beleg (Bild 1920×1080 in `H:/ASH/Saved/qa/einstellungen/` oder Log-Zeile mit Wert vorher/nachher). Grafik/Fenster/Sprache im eigenständigen Spiel (`Ash_Start_Standalone.bat`).
- `L_AshTests_V2`: Einstellungen sind ein Menü, kein Gegenstand; nur falls dort ein Einstellungs-Prüfpunkt steht, Text nachziehen.
- Commit nur der eigenen Dateien (Skript, geänderte Assets), Nachricht deutsch.

## Abschluss
- Bericht `docs/analysis/2026-11-14-einstellungen-bericht.md` (Gebaut · Entscheidungen · Gelernt · Fehler · Offen) mit der Tabelle aus Aufgabe 1.
- Handtest-Seite (Artifact mit Urteils-Knöpfen, Texte deutsch, Menünamen englisch): ein Punkt je Zeile, die angeschlossen wurde.
- `docs/STAND.md` nachtragen.
