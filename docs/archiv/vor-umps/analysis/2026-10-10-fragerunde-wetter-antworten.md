# Fragerunde Wetter und Himmel – Antworten (10.10.2026)

Seite: https://claude.ai/artifact/NzdFAyuBxDU5dPFa3GrX9z (`docs/tests/seiten/ash-fragerunde-wetter.html`, Sammlung `antworten`).
Grundsatz S7even: Das richtige Wetter kommt **nach dem Slice**. Jetzt: Ziel festlegen und das heutige Wetter einigermaßen besser
und sparsamer machen. Die Entscheidungen vom 03.10. (`2026-10-02-fragenkatalog-wetter.md`) gelten weiter (Z1).

## Teil 1 – Zwischenlösung bis zum Slice-Ende

| Nr. | Antwort |
|---|---|
| J1 Umfang | klein: messen, Regen sichtbar und sparsam, Einstellung „Wetter-Effekte“ wirksam (etwa 1–2 Tage) |
| J2 Leistung | schlechtes Wetter kostet höchstens **20 %** Bildrate gegenüber klar (1 Spieler, Testgelände, „hoch“) |
| J3 Regen | nur nah um die Kamera, weniger und gut sichtbare Tropfen; Ferne grau-diesig über Nebel |
| J4 Bildschirmtropfen | behalten, schwächer |
| J5 Volumen-Nebel | nur bei „Wetter-Effekte: hoch“, sonst einfacher Höhennebel |
| J6 Wolken | Qualität hängt an „Wetter-Effekte“ |
| J7 Standard | „Wetter-Effekte: niedrig“ |
| J8 Wetter im Slice | klar, bewölkt, Nebel, Regen (Sturm nur per Testbefehl) |
| J9 Wichtig | Stimmung (Licht, Nebel, Himmel) und Bildrate |

**Arbeitspaket Zwischenlösung (Vorschlag, braucht Editor; Platz im Plan: kurz vor dem Slice-Ende, S7even 10.10. – „grade nicht so wichtig“):**
1. Messen je Wetter (klar, bewölkt, Nebel, Regen, Sturm) × „niedrig/hoch“ mit `Tools/archiv-altes-ash/probe_perf.py` – Ausgangswerte.
2. Regen: GPU-Regen auf einen Kasten um die Kamera begrenzen, weniger und größere, hellere Tropfen; Ferne über Höhennebel-Dichte
   und Farbe bei Regen.
3. „Wetter-Effekte“ wirksam: niedrig = einfacher Höhennebel ohne Volumen, gröbere Wolken, weniger Tropfen; hoch = wie heute.
   Standard niedrig.
4. Bildschirmtropfen schwächer.
5. Sturm aus der Zufallsfolge nehmen (nur Testbefehl).
6. Nachmessen: Ziel ≤ 20 % Verlust bei „hoch“; Prüfungen `check_weather*.py`.

## Teil 2 – Zielbild nach dem Slice

| Nr. | Antwort |
|---|---|
| Z1 | Entscheidungen vom 03.10. gelten weiter |
| Z2 Technik | **Mischung:** eigener Wettermanager, Himmel und Wolken aus einem Paket |
| Z3 Leistung | höchstens 2 ms bei „hoch“, 1 ms bei „niedrig“ |
| Z4 Vorbild Regen/Sturm | Valheim |
| Z5 Regen-Bild | nasse glänzende Oberflächen, Spritzer und Ringe am Boden, Regenschleier in der Ferne, Tropfen von Dächern und Bäumen |
| Z6 Gewitter | gleich beim Umbau mit (Blitze in den Wolken, Donner verzögert) – ändert „später“ vom 03.10. |
| Z7 Schnee | wie entschieden (Schicht; Höhe und Spuren später) |
| Z8 Wind | ein Wind für alles: Gras, Bäume (Brushify `MPC_Wind`), Regen, Rauch, Fahnen, Geräusch |
| Z9 Gebiete | mit dem Neubau des Tals (Gebirge kälter, Schnee eher oben) |
| Z10 Reihenfolge | 1. Himmel und Licht, 2. Wolken und Nebel, 3. Regen und Schnee, 4. Wind und Sturm, 5. Gewitter |

## Teil 3 – Himmel

| Nr. | Antwort |
|---|---|
| H1 Vorbild | Witcher 3 |
| H2 Nacht | dunkel; bei Mondlicht Umrisse, ohne Mond fast schwarz (Fackel nötig) |
| H3 Mond | Mondphasen |
| H4 Sterne | Sterne und Milchstraße, nur ohne Wolken |
| H5 Dämmerung | länger: Sonnenuntergang + blaue Stunde zusammen etwa 6–8 echte Minuten |
| H6 Jahreszeiten | Winter: tiefe Sonne, kürzere Tage, kälteres Licht |
| H7 Wolken | ziehen sichtbar, Arten je Wetter |
| H8 Eigenes | Polarlicht im Norden |
| H9 Leistung | höchstens so viel wie heute |
| H10 Auswahl | Vergleichskarte, vier Tageszeiten, Wahl nach Bildern |

**Folgerung für den Vergleich (H10 + Z2):** Weil Himmel und Wolken aus einem Paket kommen sollen, vergleicht die Vergleichskarte
Pakete statt „Paket gegen eigen“: Dynamic Volumetric Sky (neu eingestellt auf eine gemeinsame Lichtwelt) gegen ein zweites Paket aus
der Bibliothek (GOOD SKY; Wolken ggf. mit Cloudscape Seasons). Vorher die Lichtwelt festlegen (Vorbereitung §3), sonst ist der
Vergleich unfair. Witcher-3-Stimmung + Valheim-Regen + Polarlicht als Bildvorgabe.
