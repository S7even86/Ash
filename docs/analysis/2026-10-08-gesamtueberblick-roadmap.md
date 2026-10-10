# Gesamtüberblick und Vorschlag neue Reihenfolge (08.10.2026 abends)

**Aktueller Stand:** siehe `2026-10-10-stand.md` (10.10. nachts).

**Status:** Reihenfolge freigegeben von S7even am 08.10. (mit Testkarten-Umbau als Schritt B, Tal als Schritt H). Grundlage: Gedächtnis, offene Listen, Pläne, Nachtberichte, Git-Stand (nur gelesen).
Abhak-Stände auf den Testseiten liegen in Artifact-Datenbanken und sind hier nicht ausgewertet.

## 1. Wo wir stehen

| Block | Stand |
|---|---|
| Paket 1 (Content, Tal im Koop) | fertig, Tag `week-02` |
| Paket 2+3 (MetaHuman, Ich-Sicht) | fertig, Tag `week-03` |
| Paket 4 (Spikes) | fertig |
| Paket 5 (Überleben-Content) | fertig, Tag `week-05` |
| Paket 6 (Wetter 1, Temperatur, Müdigkeit, Schlaf, Himmel) | gebaut, **nicht abgenommen** (kein `week-06`) |
| Paket 7a/7b (Kampfbewegung, Banditen + Lager) | gebaut, Handtests laufen (kein `week-08`) |
| Wasser, Crafting Stufe 1, Asset-Leiter A+B, Fackel, Siegelkette | gebaut, Handtests großteils offen |
| Paket 13 Interface (vorgezogen) | HUD abgenommen; Fenster/Menüs gebaut mit Resten; Fassung 2 teils gebaut |
| Paket 7c/7d/7e (Waffen/Pfeil, Wolf, Tod/Grab/Wiederbeleben) | **nicht begonnen, keine Detailpläne** |
| Paket 8 (Bauen mit Flagge, Speichern im Koop) → Tag `slice-loop` | **nicht begonnen** |
| Animations-Kapitel (GASP-Spike vorweg) | nicht begonnen |
| Pakete 9–12 (Fertigkeiten, Weltzustand/Siegel, Ruine/General, Quests) | Plan Teil 2 ist Entwurf, nicht abgenommen |
| Gegenstands-BPs (ESRPG-Abbau Teil 1) | Plan fertig, Start auf Zuruf |
| Wetter-Rest, Paket 14 Politur, Paket 15 Freundes-Test | ganz am Schluss |

## 2. Die vier großen Befunde

1. **Ungesicherte Arbeit:** 564 offene Einträge im Arbeitsbaum, darunter 448 Änderungen an der Tal-Karte (Handarbeit),
   67 ESRPG-Dateien aus Absturz-Wiederherstellungen, `MH_Ash_M` (130 MB). Ein falscher `git checkout` oder Absturz kann Tage kosten.
2. **Abnahme-Stau:** sechs Testseiten offen (Woche 6, Kampf, Crafting, Wasser, Tal, Interface). Es wird auf nicht abgenommenem
   Stand weitergebaut; Fehler stapeln sich und werden teurer.
3. **Leistung im Koop:** zwei Spieler im Tal ca. 8 fps (Grafikspeicher voll; Streaming/HLOD fehlen). Für ein Koop-Spiel ein
   Grundproblem, und es blockiert das Befüllen des Tals (Wald, Erz). Hängt an offenen Entscheidungen zu Server-Streaming und Wald.
4. **Kern-Schleife fehlt:** Tod/Grab/Wiederbeleben, Bauen mit Flagge, Speichern im Koop sind nicht begonnen; das Interface wurde
   mit Platzhaltern vorgezogen. Ohne diese Schleife ist der Slice nicht spielbar.

## 3. Dringlichkeit

**Sofort (Sicherheit):**
- Arbeitsbaum sortieren: Tal-Handarbeit, Testkarte, MetaHuman, Konzept-Dateien einchecken; ESRPG-Dateien aus Absturz-Wiederherstellung
  bei geschlossenem Editor zurücksetzen (nur nach Einzelprüfung, nie ganze Ordner); dann pushen.

**Hoch (bevor Neues gebaut wird):**
- Abnahme-Runde: eine zusammengefasste Testseite in Reihenfolge Woche 6 → Kampf (7a/7b) → Crafting → Wasser → Interface;
  danach Tags `week-06`, `week-08`. Tal-Punkte entfallen (siehe unten).

**Entscheidung S7even 08.10.: Das Tal wird am Schluss komplett neu gebaut.** Bis dahin ruhen Tal-Entscheidungen (Streaming, Wald,
Ressourcen-Mengen, Ort der Ruine), Tal-Leistung und Tal-Handtests. Gebaut und getestet wird auf `L_AshTests` und kleinen
Entwicklungskarten; Inhalte mit festem Ort (Dorf, Ruine, Banditenlager) entstehen als verschiebbare Bausteine.

**Mittel (Kern-Schleife):**
- Detailpläne und Bau 7c, 7d, 7e, 8 → Tag `slice-loop`.
- Gegenstands-BPs direkt **vor 7c** (7c baut Waffen und Pfeil, dieselben Gegenstände – so keine doppelte Arbeit).
- Netz-Befunde aus dem Interface-Review in 7e/8 einplanen (Server→Client-Ereignisse, Actor-Tags beim Client setzen).

**Später:**
- Animations-Kapitel + eigene Figuren (MetaHumans in Qualitätsstufen) – **vor** 9–12, weil 11/12 Banditen-General und Quest-Figuren
  bauen, die sonst doppelt gemacht werden.
- Pakete 9–12 (nach Abnahme Plan Teil 2) mit den passenden Interface-Resten je Paket.
- ESRPG-Löschrunden jeweils nach Gegenstands-BPs und nach Figuren; Demo-Karten jederzeit.
- Wetter-Rest, Paket 14, Paket 15.

## 4. Vorschlag neue Reihenfolge

| Schritt | Inhalt | Ergebnis |
|---|---|---|
| A | Sichern: Arbeitsbaum sortieren, ESRPG-Absturzreste zurück, Push; Tal-Karten-Änderungen nicht einchecken (nach Rückfrage verwerfen); Doku-Altlasten | sauberer, gesicherter Stand |
| B | **Testkarte umbauen** (`L_AshTests`, Wunsch S7even 08.10.; Umfang wird noch geklärt) | Testkarte trägt alle weiteren Tests |
| C | Abnahme-Runde (eine Testseite: Woche 6 → Kampf → Crafting → Wasser → Interface) + Fehlerbehebung | Tags `week-06`, `week-08` |
| D | Gegenstands-BPs (Plan steht) | Fackel/Werkzeuge/Stationen sauber |
| E | Pakete 7c → 7d → 7e → 8 (Detailpläne zuerst), auf der Testkarte | Tag `slice-loop` |
| F | Animations-Kapitel + eigene Figuren (MetaHuman-Stufen); ESRPG-Löschrunde | ein Skelett für alle Menschen |
| G | Pakete 9–12 mit Interface-Resten, Orte als verschiebbare Bausteine | Slice-Inhalt komplett |
| H | **Tal komplett neu** (Streaming, Wald, Ressourcen, Leistung mit zwei Spielern, Orte einsetzen) | Tal im Koop spielbar |
| I | Wetter-Rest, Paket 14 Politur, Paket 15 Freundes-Test | Tag `slice-01` |

**Arbeitsregel:** höchstens ein Bau-Strang und ein Test-Strang gleichzeitig; neue Ideen wandern in die Brainstorming-Liste statt
in einen neuen Strang.

## 5. Offene Entscheidungen (gesammelt)

- Plan Teil 2 abnehmen (Namen Dorf/NPCs, Taste Mana-Sicht, Vision-Bilder, Ruined Crypt ja/nein); Ort der Ruine (Fort-Ruine Talmitte
  oder Gipfel Nordwest).
- Detailpläne 7c/7d/7e/8 und Reihenfolge.
- Tal: Server-Streaming, Wald-Fragen, Radius Banditenlager; Wasserfläche fängt Blick ab; Streuung Bogenschütze.
- Was mit den nicht eingecheckten Dateien passiert (Tal-Karte, Testkarte, MetaHuman, Konzept, ESRPG-Absturzreste).
- Deutsche Rezeptnamen; nächste Crafting-Stufen; Wasser-BPs je Wasserart.
- Interface: was vor dem Freundes-Test fertig sein muss; Startzeichen Fassung-2-Fenster.
- Sketchfab (Flasche als Tonkrug, welcher Bogen, CGTrader-Lizenzen); Herkunft MCO_Mocap_Basics; ca. 49 GB Sicherungen löschen.
- Startzeichen Gegenstands-BPs.

## 6. Veraltete Stellen (gefunden 08.10.)

- Gedächtnis korrigiert: Slice-Stand (gepusht), Asset-Nacharbeit (nur Pfeil + alte Schlafrolle offen), doppelte ESRPG-Doku-Zeile.
- Noch offen: `docs/analysis/2026-10-06-offene-punkte-gesamt.md` neu erzeugen; Kopf des Interface-Plans („nichts gebaut“);
  `nacharbeit-queue.md`/`warteschlange.md` (Herstellen, Hauptmenü-Hintergrund sind gebaut); Wochen-Checklisten 8, 9, 13 nicht
  abgehakt (Stände nur in Artifact-Datenbanken); Plan Teil 2 nennt 7e/8 noch als Voraussetzung fürs Interface.
