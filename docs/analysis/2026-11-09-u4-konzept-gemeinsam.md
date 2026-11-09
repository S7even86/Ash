# U4 Gemeinsames Konzept (Leitung + Prüfer, 09.11.)

Grundlage: Prüfer-Sicht `2026-11-09-u4-konzept-pruefer.md`, Fundliste `2026-11-09-u4a-a3-funde.md`, Bilder unter `H:/ASH/Saved/qa/u4a_a3/`. Regel für immer: Texte zuerst Englisch, Deutsch als Übersetzung, Umschalten über Settings → Language.

## 1. Stand je Prüfer-Punkt

| Punkt | Stand | Beleg |
|---|---|---|
| A6 zwei Suchfelder (F17) | erledigt, oberes Paket-Suchfeld dauerhaft aus | H:\ASH 7ed49cb-Folge, G e89b3244d |
| A6 Feuer-Fächer gestaucht, „0“ (F12) | erledigt, 56×56, leere Arten ohne Zahl | wie oben |
| A6/F13 Feuer-Anordnung | erledigt: Rucksack links wie im Inventar, Feuer rechts | f13_rauten, 254f767 |
| A7 Rauten-Zahlen | erledigt: 14 px, hell, Schatten | f13_rauten |
| 2.3.3 gesperrter Hauptknopf | erledigt: dunkler Knopf, helle Schrift; frei Gold | hauptknopf |
| F9 Mengenzeile | erledigt (kompakt, gleich breit) | knoepfe |
| A10 Tagebuch/Fertigkeiten | umgebaut nach Fenster-Vorgabe (Rahmen, Zeilen wie Settings) | u10c/u10d; Bilder nach dem Umbau: ring_en_/ring_de_fertigkeiten, ring_en_/ring_de_tagebuch (die r_* von 11:11 zeigen noch den Paket-Aufbau) |
| 10e Dialog | ohne Rahmen im A3-Stil; Rahmen um Eltern-Widget bleibt Konzeptpunkt 3.4 | 80ab0eb |
| 10j/10l | Sicherung: `Tools/ash_tables/u4a_tasten_entfernt.json`, `u4a_codeschloss_entfernt.json` | fd68afd |
| HUD blaues „S“, Streifen | Testkarten-Schilder in der Welt, kein HUD | Bild a7_1920_hud |
| F23 „Configuration“ | erledigt: Ash-Schlüssel me.settings vor Paket-Schlüssel | b1f882a87 |

## 2. Gemeinsame Entscheidungen

1. **Eine Anordnung für alle Stationen:** Rucksack links an der Stelle des Inventars, Station rechts. Gilt für Kiste, Feuer, Schneiderbank, Alchemie. **Ausnahme Werkbank:** Rezepte links, Rucksack zweite Spalte, Werkbank dritte, Rezept rechts (Herstellen Fassung 4) – nicht umbauen.
2. **Gesperrt = dunkel, frei = Gold.** Für alle Hauptknöpfe (U4a und U4b).
3. **Hover nur unter der Maus**, über Sichtbarkeit geschaltet (Slate zeichnet den Rand sonst immer). Gilt für alle Knöpfe und Fächer.
4. **Texte:** Designer-Texte über ST_AshUI, Laufzeit-Texte über AshTxK/„src:<Englisch>“, Formate über eigene Schlüssel (l2b_b). Gegenstandsnamen werden übersetzt (S7even).
5. **Steam nie pro Bild abfragen:** Spielername einmal holen und merken (Hänger-Ursache 09.11.).
6. **Paket-Tastenzeilen** („LMB Select · TAB Close“) fallen weg, Esc = Zurück überall. Die Tasten-Kästchen an den Knöpfen der Spielfenster bleiben (S7even 05.11., Herstellen Fassung 4).
7. **Chat-Hinweis entfällt ganz** (statt „im Koop drei Sekunden“); Enter öffnet den Chat weiter, Beleg bei der Koop-Probe.

## 3. Offen, Reihenfolge

1. **Laufzeit-Formate l2b_b** (erledigt e239a80; Feuer „Fuel · burns for“ und „Esc Back“ im englischen Spiel belegt: r4_feuer_en, st_de_feuer) (Hauptmenü-Zeile „World · Day“, Händler-Summen, Feuer-Rest, Werkbank „{0} is working here“ mit Spielername statt Kennung = F15, F23-Rest). Planer liefert, Leitung baut und prüft im Spiel EN/DE.
2. **Bildpaar EN/DE vom Fenster-Ring** im echten Spiel (`-culture=en/de`).
3. **Inventar:** F2 ganze Reihen, F1 Ausrüstungs-Kasten über Namen, F3 Umriss-Symbole je Fach.
4. **Baumodus-Hinweis und Interaktion (F21):** feste Stelle Mitte unten, A3-Hinweisleiste.
5. **Chat-Hinweis (F22):** nur im Koop mit Mitspieler, drei Sekunden nach neuer Nachricht.
6. **Rezeptliste (F11):** später, mit S7even (Fackeln und alle Werkzeuge gemeinsam: Rezepte, Namen, Animationen; S7even 09.11.).
7. **Kiste:** Platzzahl eine Schreibweise (F7); 14 oder 20 Plätze (F6) → Frage an S7even.
8. **F18:** `BFL_OnlineSystem.GetPlayerName` (Steam) auf Aufrufer prüfen, wie Punkt 2.5 merken.
9. **Rest-Fenster mit Bild EN/DE:** Dialog, Karte, Lobby-Figur, Niedergeschlagen, Ash-Hilfe.
10. **Schluss:** Koop-Probe als Gast, Handtest durch S7even (Seite https://claude.ai/artifact/4ju3C8yFgtMSBBvaRbYgaS), Bericht, STAND.

Abnahme nur mit Commit + Bild oder Fensterprüfung 52/52.
