# Crimson Desert – Video-Auswertung 13.10.2026 (Runde 1)

Quelle: 7 ShadowPlay-Aufnahmen von S7even (`C:\Users\s7eve\Videos\NVIDIA\Crimson Desert\`, 3440×1440, 60 fps). Werkzeug: ffmpeg (imageio-ffmpeg), Messung je Bild: Helligkeitsänderung zum Vorbild (Bewegung/Stillstand) und Sättigung (Grau-Effekte). Legal: eigene Aufnahmen, nur Beobachtung.

## Was die Clips zeigen
| Clip | Länge | Inhalt | Für Messung |
|---|---|---|---|
| 14.00.43 | 21 s | Kampf im Freien | nicht ausgewertet (Gruppe) |
| 14.02.08 | 44 s | Kampf gegen mehrere, Spieler stirbt | Grau-/Standbild-Suche: nur Aufnahme-Doppelbilder bei fps-Einbruch (Sek. 24–25) |
| 14.04.46 | 63 s | Kampf | nicht ausgewertet (Gruppe) |
| 14.12.46 | 23 s | Gruppenkampf vor Lager, 4 Grau-Ereignisse | ja |
| 14.13.12 | 12 s | Gruppenkampf, Spieler trifft/kniet, Lebensleiste rot | kein Grau-Ereignis |
| 14.13.29 | 7 s | Gruppenkampf | kein Grau-Ereignis |
| 14.13.45 | 14 s | Gruppenkampf, 5 Grau-Ereignisse | ja |

## Messwerte
1. **Grau-Effekt (Bild entsättigt, grüne Energie am Spieler) bei Fähigkeits-Einsatz:** Dauer **0,25–0,55 s** (gemessen 0,12 / 0,25 / 0,27 / 0,32 / 0,37 / 0,48 / 0,53 / 0,55 / 0,55 s). Während des Effekts steht die Welt nahezu still (Zeitlupe/Zeitstopp, Kamera bewegt sich leicht weiter), Farbe kehrt in ~0,1 s zurück. Ausgelöst sichtbar beim Aufladen/Auslösen einer Fähigkeit (Stampfer, Hieb mit grünem Leuchten), nicht bei jedem normalen Schlag.
2. **Treffer-Stocken bei normalen Schlägen:** in den Gruppenkämpfen **nicht messbar** (zu viele Figuren, Kamera dreht ständig). Die gefundenen 2–5-Bild-Stillstände liegen alle in der ersten Sekunde jedes Clips = Aufnahmestart, keine Spielwirkung.
3. **Kamerawackeln:** Bewegungsspitzen (3–4-fach über Median) treten in Gruppen von 5–10 Bildern (~0,1–0,15 s) auf, meist bei eigenen Treffern/Fähigkeiten → kurzes Wackeln ca. 0,1–0,15 s. Amplitude nicht trennbar von Kameradrehung des Spielers.
4. **Aufnahme-Hinweis:** Bei fps-Einbruch des Spiels zeichnet ShadowPlay Doppelbilder (0,033–0,05 s) auf, die wie Stocken aussehen. Erkennbar an gleichmäßigem Takt über eine Sekunde oder länger (Clip 14.02.08 bei Sek. 24–25).

## Was Ash daraus übernimmt (Vorschlag, zu bestätigen)
- **Fähigkeits-Moment:** bei starken Angriffen/Zaubern 0,3–0,5 s Zeitlupe (Global Time Dilation 0,1) + Entsättigung (Post-Process) + Farbakzent am Spieler; normale Schläge bekommen **kein** Grau, nur das kurze Stocken aus Schritt 1 (0,05–0,1 s) – das muss die nächste Aufnahme liefern.
- **Kamerawackeln** 0,1–0,15 s bei eigenen Treffern, klein; stärker bei schweren Treffern.

## Nächste Aufnahme (Pflicht für echte Zahlen)
Je 10–15 s, **ein** Gegner, Kamera ruhig, volles Leben, Spiel auf stabile 60 fps (oder ShadowPlay 120 fps):
1. Kombo 3–4 leichte Schläge, dann Pause. 2. Ein schwerer Schlag. 3. Block normal + perfekt. 4. Ausweichen normal + perfekt. 5. Einen Treffer einstecken. 6. Schlag mitten im Schwung in Ausweichen abbrechen.
Dann messbar: Stocken je Treffer (Bilder), Kombo-Abstand, Block-/Ausweichfenster, Abbruch-Zeitpunkt.

## Runde 2 (14.18.42 Plündern, 14.22.57 Übungsgegner, 20 s, 58 fps)
- **Kein Treffer-Stocken.** Im ganzen Puppen-Kampf (11–20 s) gibt es keinen einzigen Stillstand von ≥ 2 Bildern; Bewegung bleibt bei jedem Schlag durchgehend. Crimson Desert erzeugt „Wumms“ **nicht** über eingefrorene Bilder, sondern über Animation (Ausholen/Durchschwung mit Nachlauf), Reaktion des Gegners (Rückstoß, Wegstoßen 0,3–0,5 s) und Kamerabewegung.
- **Kamera:** Bewegungsschübe von 0,2–0,6 s bei Angriffen/Ausweichen (Kamera zieht mit, kein hartes Wackeln), bei schnellen Drehungen bis 1,1 s.
- **Gegner-Ausweichen:** der Übungsgegner weicht mit Sprung/Hechtrolle in ca. 0,3 s aus, der Spieler setzt sofort nach (kein Leerlauf).
- **Fähigkeiten:** wieder grünes Leuchten am Spieler bei Spezialangriffen (Grau-Effekt hier nicht, Szene war sonnig und bunt – Schwelle 45 % Sättigung nicht erreicht; Ereignis sichtbar als grüner Schub ~0,2 s).
- **Messgrenze:** Block-/Ausweichfenster sind aus dieser Kameradistanz nicht bildgenau bestimmbar. Dafür bräuchte es einen Clip mit Zielerfassung, näherer Kamera, und erkennbar getrenntem „perfekt“-Hinweis im HUD.

## Folgerung für Ash (Schritt 1 „Wumms“ anpassen)
1. **Statt Bild-Stocken:** Trefferreaktion des Gegners (Rückstoß 0,3–0,5 s, Taumeln), kurzer Kamera-Schub in Schlagrichtung (0,15–0,25 s, weich), Treffer-Ton + Partikel. Ein winziges Stocken (2–3 Bilder) höchstens bei schweren Treffern – als Schalter zum Vergleich.
2. **Spezial/Zauber:** 0,3–0,5 s Zeitlupe + Entsättigung + Farbakzent (Runde 1).
3. **Gegner weichen aktiv aus** (0,3 s) und der Spieler kann sofort nachsetzen – kein Erholungs-Leerlauf nach dem Schlag (Abbruch in Bewegung/Schlag erlauben).
4. Kamera zieht bei Angriffen weich mit (Lock-on-Kamera mit Nachlauf statt starrer Schulterkamera).
