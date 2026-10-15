# Abschluss-Review Faustkampf (15.10.2026)

Unabhängiger Prüfer (nur gelesen) über alle Kampf-Commits seit 14.10.: 23 Befunde. Behoben ist nur **gebaut und kompiliert** –
die Play-Prüfungen laufen erst, wenn S7even am PC ist (Regel: kein Play bei ausgeschaltetem Bildschirm).

## Behoben (Code)

| Nr | Befund | Änderung |
|---|---|---|
| 1 | Wartende Rolle wurde von einem gemerkten Schlag überholt | `AC_AshDodge.Rollen`: wartet die Rolle auf den Abbruch-Punkt, wird der gemerkte Schlag verworfen |
| 2 | Parade mit wenig Ausdauer unmöglich (Block-Bruch kam zuerst) | `AshBlockBruchPruefen`: im Parade-Fenster nie |
| 3 | Block-Bruch griff beim Waffen-Block, löste ihn aber nicht | `AshBlockBruchPruefen`: nur Faust-Block (`Blockt`); Waffen-Block im Waffen-Kapitel |
| 4 | Schwere Treffer umgingen die Standfestigkeit | `AshTaumeln`: nichts, wenn standfest oder schon am Taumeln |
| 5 | Schritt `drehung` nach `drehung2` nicht wiederholbar | erkennt `GetMitKamera` als „schon“ |
| 6 | `hakenVorn` hängte bei jedem Lauf einen Aufruf mehr ein | vergleicht das Namensende der Knoten-Kennung (eigene Funktionen heißen „\|Name“) |
| 7 | Nach dem Ausweichschritt 0,7 statt 0,45 s keine Schläge | `AC_AshDodge` merkt `AktDauer`; `ROLLT` (add_kampf) liest sie |
| 8 | `EndRoll` las den Modus erst beim Ende | `AktSchritt` beim Start gemerkt |
| 11 | Prüfung „Wumms aus“ bestand auch ohne Treffer | verlangt Blut/Funken; erlaubt nur das Stolpern (≤ 50 cm) |
| 14 | Doppeltes Taumeln beim Block-Bruch durch schweren Treffer | durch Nr. 4 (zweiter Aufruf tut nichts) |
| 17 | Gemerkter Konter nach abgelaufenem Fenster mit Faktor 2 | wird dann zum normalen Schlag L1 |

## Behoben (Anleitung / Hinweise)

9 (Server-Ereignisse `ServerModus*` nach vollem `add_dodge`-Lauf, Skript sagt es jetzt auch), 10 (Bau-Reihenfolge im Kopf von
`add_kampf.mjs`, neue Option `--only`), 15 („3 Treffer je ≤ 3 s auseinander“), 16 (`ke * AshWumms` nur beim Gastgeber),
20 (Zeiten bei 80 % Tempo), 21 (Marker der `_Oben`-Kopien mit verschieben), 4 (§43.12/§43.17 widersprachen sich).

## Offen gelassen (mit Grund)

| Nr | Befund | Warum offen |
|---|---|---|
| 12 | Koop-Prüfung mit zwei Fenstern fehlt | Freundes-Test (S7even 15.10.) |
| 13 | Treffer-Effekt entscheidet vor dem Block-Ergebnis (Funken beim Bruch-Treffer) | klein, nur Optik; mit dem Waffen-Kapitel (Klingen-Treffer) neu ordnen |
| 18 | Block hält sich nicht an den Abbruch-Punkt | Spec-Detail, braucht Handtest-Gefühl – S7even fragen |
| 19 | Kampfhaltung verlängert sich nicht bei Treffer | klein; mit B6 Zustands-Haltungen ansehen |
| 22 | Prüfungen umgehen echte Eingabewege (R halten, Strg im Wasser) | Handtest deckt es ab; eigene Eingabe-Prüfung später |
| 23 | Blutlache hängt am unzuverlässigen Multicast | beim Gast fehlt dann höchstens die Lache – Freundes-Test beobachten |

## Play-Prüfungen (15.10. abends, S7even am PC)

Alle 11 PASSED: `stimme_bew` (nach Prüf-Korrektur: Feld StimmeLetzte), `blut_bew`, `standfest_bew`, `gegner_richtung_bew`,
`kamera_stoss_bew`, `schritte8_bew`, `blockbruch_bew`, `faust_block_bew`, `rollen8_bew`, `faust_kombo_bew`, `ausholen_bew`.
Offen: Handtest-Seite https://claude.ai/artifact/B77z8y4NMEfDoyKg43uWLG.
