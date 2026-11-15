# Bericht: offene Tests Menüs und Figur abgearbeitet (15.11.2026, nachts)

Test-Chat nach der [Übergabe 14.11.](2026-11-14-uebergabe-tests-offen.md). Opus plante und nahm ab, Sonnet-Prüfer pt4 bis pt7 und Bauer pt8 arbeiteten im Editor, immer nur einer. Belege: `H:/ASH/Saved/qa/pt4` bis `pt8`. Spielstände nach jedem Lauf aus einer Sicherung wiederhergestellt und per md5 belegt.

## Gebaut (H:\ASH)
- `6ac0769` Steinpilz wieder mit eigenem Modell `SM_AshPilz_Porcini_v1` (Grenzen geprüft, kein NaN mehr).
- `a231f16` DT_ItemData: Spalte Name wieder auf Anzeigenamen. Ursache: Der CSV-Rundlauf für den Steinpilz (6ac0769) hatte 542 Namen auf die Zeilennamen zurückgesetzt, Herstellen zeigte „MISSING STRING TABLE ENTRY“.
- pt8 (`943634b` Inventar-Komponente, `31e4e82` W_Crafting, `cc9d3ed` W_Inventory, `4540e46` Klang; Fensterprüfung 52/52): Herstellen mit vollem Rucksack legt das Ergebnis vor der Figur ab und meldet „Backpack full“ (vorher verloren, Zutaten weg; BPC_PlayerInventoryComponent.Craft Item). Warteschlange zeigt die Auftrags-Kacheln, Klick bricht einen Auftrag ab (W_Crafting). Reparatur ohne Material meldet den Grund (Repair Item). Rückfrage „Drop all“ hat den passenden Titel statt „DESTROY“ (W_Inventory). Menü-Klang „Open“ spielt einmal statt 3–5-mal je Öffnen (SFX_AshUI_Open, Begrenzung 1).

## Geprüft und bestanden (ohne S7even)
- Fehlersuche-Reste: Play-Start ohne Ensure `Matrix.h`/`OriginMax`, keine NaN-Grenzen, keine Meldungen zu W_PlayerStats, AshEyes, InventoryReference, Accessed None (drei Läufe).
- Hauptseite: 41 Kiste schräg öffnen, 78 Musik ändert sich erst nach Apply (technisch: Musik-Lautstärke 0,08 bis Apply, danach 0), 77 Chat und Bildrate.
- U4a (alte Seite, nie beurteilt): 1, 3, 6, 7, 8 (Drop all fünfmal ohne Verlust), 9, 13a, 15, 16, 18–22, 24, 34–37, 39, 40, 42, 44–48.
- U4b (alte Seite, nie beurteilt): 11 Hilfe, 15/16/18 Händler, 19, 21 Lagerfeuer, 22 Klänge feuern; 1–7, 9, 10, 12, 13 durch die neuen Menüs überholt.
- QA 07.11.: 26 Chat lesen, 29 Esc im eigenständigen Spiel.
- U5 (alte Seite, nie beurteilt): 15–17 Aussehen im Lager, 18/20 teilweise, 12 Umschalten V.
- Aufheben per E vom Boden geht (Verdacht aus pt6 war ein Werkzeugfehler).

## Fehler, nicht behoben
- Ich-Sicht: Kopf und Haar werfen keinen Schatten (pt6 `sh_cmp.png`, Dritte Person hat ihn). Kopf/Haar haben „Cast Hidden Shadow“ an; Ursache vermutlich im gesperrten ThirdPersonCharacter (AshHeadForOwner). Frage für morgens.
- Große Karte: Grab unter dem eigenen Marker nicht nachstellbar (Grab-Pin liegt laut Graph zuletzt). Klick auf freie Karte wählt nichts.
- Händler: Enter im Handelsfenster löste per Fernsteuerung nichts aus (Klick geht); Verkaufsfach zeigt nach dem Handel kurz den alten Stand.
- Aufbau Herstellen bei vielen Aufträgen nicht gesondert geprüft.

## Nicht selbst prüfbar
- 14, 33, 50, 53 und Profi-Befund 5: Der Schalter `AshCharakterDateiAn` lässt sich zur Laufzeit nicht setzen („cannot be edited on instances“), Setzen im Asset ist gesperrt.
- U5 2, 3, 4, 7, 11, 19 brauchen die Testkarte `L_AshTests_V2` (fehlt in H:\ASH). 5, 6, 14 (Griff in der Ich-Sicht) mit den Werkzeugen nicht machbar, auf die Handtest-Seite.
- U5 13: Ich-Sicht-Sichtfeld steht auf 85 (UMPS), Roadmap nennt 90.

## Gelernt
- Keinen CSV-Rundlauf von DT_ItemData ohne Namensprüfung (`Tools/ed64_i_dt.py`): Er setzt die Name-Spalte zurück.
- Der Schalter `AshCharakterDateiAn` ist nur im Klassen-Standard änderbar, nicht am laufenden Spielobjekt.
- Fernsteuerung: Shift+G und Enter im Händlerfenster kommen per SendKeys nicht an; Klicks brauchen ca. 1,5 s Abstand; Pause im Editor-Play ist P.

## Offen
- Handtest-Seiten: [Menü und Figur](https://claude.ai/artifact/SgTFrrkkXQ5sgTzCgcfkUp) jetzt 11 Punkte (Schalter 4, Geschmack 5, Gehör 2), [zwei Rechner](https://claude.ai/artifact/Eh96RqLCb295iTJvdR4UnS) 17 Punkte (neu 110–113 aus U4a/U4b). Die alten Seiten U4a, U4b, U5 und QA 07.11. sind damit abgelöst.
- Fragen in STAND unter „Fragen für morgens“.

## Aus STAND übernommen (15.11.2026)

- **Menüs und Figur, Tests (15.11. nachts, Test-Chat):** Alles selbst prüfbare geprüft, auch die nie beurteilten alten Seiten U4a, U4b, U5, QA 07.11. (Prüfer pt4–pt7, Bauer pt8, Belege H:/ASH/Saved/qa/pt4–pt8, Fenster 52/52, Spielstände byte-gleich). Behoben in H:\ASH: Steinpilz eigenes Modell (6ac0769), Herstellen-Namen „MISSING STRING TABLE ENTRY“ nach CSV-Rundlauf (a231f16), Herstellen bei vollem Rucksack legt ab statt zu vernichten + Reparatur-Meldung (943634b), Warteschlangen-Kacheln mit Einzelabbruch (31e4e82), Titel „Drop all“ (cc9d3ed), Klang Open einmal (4540e46). Offen: Ich-Sicht ohne Kopfschatten (bestätigt, gesperrte Datei), Grab unter Marker nicht nachstellbar. Für S7even: [Handtest](https://claude.ai/artifact/SgTFrrkkXQ5sgTzCgcfkUp) 11 Punkte (Schalter 14/33/50/53, Geschmack, Gehör), [zwei Rechner](https://claude.ai/artifact/Eh96RqLCb295iTJvdR4UnS) 17 Punkte. Alte Seiten U4a/U4b/U5/QA abgelöst. [Bericht](analysis/2026-11-15-pruefung-tests-menue-figur.md).
