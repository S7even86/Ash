# U4 Konzept: Sicht des Prüfers (09.11.)

Für das gemeinsame Konzept mit der Leitung. Geprüft wurde nur anhand von Commits, Prüfausgaben und Bildern unter `H:/ASH/Saved/qa/u4a_a3/`, ohne Editor. Grundlage sind die Fundliste `2026-11-09-u4a-a3-funde.md` (F1 bis F23) und S7evens Antworten auf die U4-Fragen vom 09.11.

## 1. Abnahme je Punkt

| Punkt | Commit | Urteil | Grund |
|---|---|---|---|
| A1 Rahmen | a626bc7 | angenommen | 52/52, Bilder a1_* |
| A2 Titel/Öffnen | 246bc52 | angenommen | 52/52, Bildfolge a2_oeffnen_* |
| A3 Knöpfe | bc50a79 | angenommen | 52/52. Meinen Fund F8 nehme ich zurück: §3b sagt beim Hauptknopf Cinzel 600, nicht Oswald |
| A4 Fächer | e5603a4 | angenommen | 52/52. Der Fix am Hover-Rand gilt auch für U4b |
| A5 Reiter | fefd95c | angenommen | Cinzel, Raute unter dem aktiven Reiter, Farben nach §3b (a5_*, a6_*) |
| A6 Inhalte | b20298c | **abgelehnt** | a6_werkbank zeigt **zwei Suchfelder** (F17, in der Liste als „nach Esc“ geführt, ist aber im Normalbild zu sehen). a6_feuer: Kochen-Fächer gestaucht, leere Arten mit „0“ (F12 unverändert). Rucksack an der Werkbank schneidet die untere Reihe an (F2) |
| A7 HUD | 14240b1 | angenommen mit Auflage | Siegel, Linien und Rauten nach §1a. Auflage: Die Zahlen unter den Rauten (41, 13) sind farbig, sehr klein und kaum lesbar, siehe Punkt 2.1 |
| A10 Grundstil 62 Fenster | f6634c4 | als Grundlage angenommen, **nicht fertig** | Schriften stimmen, Aufbau ist noch der des Pakets. r_fertigkeiten und r_tagebuch sind nicht nach Fenster-Vorgabe umgebaut (S7evens Antwort 3) |
| 10e W_Dialogue | 80ab0eb | **offen** | Kein Bild vorhanden. Ohne Rahmen weicht das Fenster von §3a ab. Dafür einen anderen Weg suchen, etwa einen Rahmen um das Eltern-Widget statt um Border_2 |
| 10j/10l Drohne, Emote, Codeschloss | fd68afd | angenommen mit Auflage | Umkehrbarkeit belegen: Sicherung der entfernten Tasten- und Rezeptzeilen nennen (Pfad). Ein Codeschloss an Kisten und Türen darf im Spiel nicht mehr angeboten werden, bitte mit Bild |
| Sprache L1/L2a | e20752a, 266caa04d | angenommen für das Hauptmenü | l2_spiel_en/de: der Wechsel wirkt im echten Spiel. Offen: F23 („CONFIGURATION“ statt „SETTINGS“, „Welt 3 · Tag 1“ bleibt im englischen Spiel deutsch). Fenster-Ring nur auf Englisch belegt (r_*). In a6_* (deutsch) sind die Rahmentitel englisch: deutsche Übersetzung von ST_AshUI fehlt oder ist nicht eingespielt. Es braucht ein Bildpaar EN/DE vom Ring |

## 2. Konzept: Probleme, Verbesserungen, Optik

Je Fenster höchstens drei Punkte. Ganz oben steht, was S7even beim Spielen sofort sieht.

### 2.1 HUD (sieht man immer)
1. **Rauten-Werte unlesbar:** Die farbigen Zahlen unter den Rauten wirken wie Pixelreste. Vorschlag: Zahl in Oswald 500, 13 px, `#ECE4D2`, mit Schatten, oder nur bei Gefahr zeigen (Siegel-Logik §1a).
2. **„PRESS [ENTER] TO CHAT“ dauerhaft unten links (F22):** Das widerspricht „wenig UI“. Vorschlag: nur im Koop mit mindestens einem Mitspieler und nur drei Sekunden nach einer neuen Nachricht zeigen.
3. **Blaue Streifen am oberen Rand und ein großes blaues „S“ am linken Rand** (a7_1920_hud): klären, ob das Testkarten-Schilder sind (blaue Schilder, Welt) oder HUD-Reste. Ist es das HUD, muss es weg.

### 2.2 Baumodus-Hinweis (sieht man bei jedem Bauen)
1. Der Hinweis ist noch im Paket-Stil: heller Kasten, leeres Tastenkästchen „AIM“, Englisch holprig („PRESS R to Interaction Mode“). Vorschlag: Hinweisleiste im A3-Stil mit Tasten-Kästchen nach §3b, Text „R · Interact“ und „Hold RMB · Choose building“, deutsch über ST_AshUI.
2. Fehlende Mengen in Rot ist richtig, aber die Zeilen kleben direkt am Geist-Bauteil. Die Hinweise in die feste Mitte unten setzen (Vorgabe Interaktion 57 %, F21).

### 2.3 Werkbank und Herstellen
1. **Zwei Suchfelder** (F17): Eines entfernen, und zwar das obere in der Filterleiste. Das breite darunter liest sich besser.
2. **Rezeptliste:** Zwei „Wall Torch“, Paketname „Static Torch Stick“, Fackeln unter „Tools“ (F11). Eindeutige Namen vergeben, Fackeln in eine Gruppe „Light“ oder „Building“, und für jedes Rezept die Sinn-Prüfung laufen lassen.
3. **Hauptknopf im gesperrten Zustand:** „NOT ENOUGH ITEMS“ steht als Gold auf Gold und ist kaum lesbar. Gesperrt besser als dunkler Knopf mit Messingrand und gedämpfter Schrift (`#8D887E`), den Goldverlauf nur im freien Zustand.
Dazu F15: Statt der Kennung „Alpha-…“ den Spielernamen zeigen.

### 2.4 Feuer
1. **Anordnung (F13):** Der Rucksack steht in der Mitte, links ist alles leer. Vorschlag für alle Stationen: Rucksack links an der gleichen Stelle wie im Inventar, Station rechts daneben.
2. **Fächer:** Brennstoff und Kochen in gleicher Fachgröße. Leere Arten gedimmt ohne „0“ (F12).
3. **Texte** fest deutsch (F14): auf ST_AshUI legen. Den Hilfetext kürzen auf „Click fuel to add · click food to cook · click finished to take“.

### 2.5 Inventar
1. Die untere Reihe des Rucksacks ist angeschnitten (F2). Entweder ganze Reihen zeigen oder einen klaren Rand ans Ende des Bildlaufs setzen.
2. Die Platzhalter der Ausrüstungsfächer sind falsch (F3), je Fach ein eigenes Umriss-Symbol.
3. Ausrüstungs-Kasten über den Namen schalten statt über die Position (F1).

### 2.6 Kiste
1. Die Platzzahl in einer einzigen Schreibweise (F7).
2. Die Zahl der Plätze klären: 14 oder 20 (F6), Frage an S7even.

### 2.7 Fertigkeiten (Reiter SKILLS)
1. Noch der Aufbau des Pakets: graue Kästen, große Symbole, „Level“ doppelt (unter dem Titel und als Zeile). Nach Fenster-Vorgabe umbauen (S7even Antwort 3): drei Spalten im Rahmen WBP_AshWindowFrame, Fortschrittslinie im Stil der Lebenslinie.
2. Die Tastenzeile „LMB Select · TAB Close Inventory“ stammt aus dem Paket. Sie widerspricht „Menüs nur Klicken“ und dem Esc-„Zurück“ der anderen Fenster und muss vereinheitlicht werden.

### 2.8 Tagebuch (Reiter JOURNAL)
1. Paket-Reste: Tippfehler „SURIVOR POINTS“, greller Goldbalken „MAIN QUEST“, Kärtchen „MULTIPLAYER | MAX. PLAYERS“, leere Quest-Liste mit zwei leeren Kästchen neben „ALL QUESTS“.
2. „ACTIVATE QUEST“ ist ein winziger Knopf ohne Ash-Stil.
3. Nach Fenster-Vorgabe umbauen: links die Liste, rechts das Blatt im Rahmen, Belohnungen als Zeilen in Oswald. Quest-Texte englisch mit deutscher Übersetzung.

### 2.9 Hauptmenü
1. „CONFIGURATION“ durch „SETTINGS“ ersetzen, „Welt 3 · Tag 1, 9:35“ als übersetzbares Format (F23).
2. Sonst gut, so lassen.

### 2.10 Dialog und Rest-Fenster ohne Bild
W_Dialogue, Karte (r_karte nicht gesichtet), Lobby mit Figur-Anpassung (Antwort 4), Niedergeschlagen (Antwort 5), Ash-Hilfe statt Paket-Tutorial (Antwort 8): je ein Bild auf Englisch und Deutsch, vorher gibt es keine Abnahme.

## 3. Reihenfolge (Vorschlag)

1. HUD und Baumodus-Hinweis: sieht man ständig.
2. Werkbank (Suchfeld, Rezeptnamen, gesperrter Knopf) und Feuer (Anordnung, Fächer).
3. Inventar F1 bis F3, Kiste.
4. Sprache: Bildpaar EN/DE vom Ring, F14, F19 (Gegenstandsnamen), F23.
5. Fertigkeiten und Tagebuch umbauen.
6. Dialog, Lobby, Niedergeschlagen, Ash-Hilfe, jeweils mit Bild.
7. Schluss: 1280×720-Bilder, Koop-Probe als Gast, Testkarte, Handtest-Seite, Bericht, STAND, ROADMAP.
