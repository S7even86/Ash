# Oberfläche Feinschliff: Prüfbericht nach dem Bilder-Lauf (16.11.)

Grundlage: 288 Bilder, das sind 36 Fenster in 8 Auflösungen (1280×720 bis 3440×1440). Die Bilder liegen unter `H:/ASH/Saved/qa/f6/shots/`, die Galerie ist die [Bildschirm-Probe](https://claude.ai/artifact/HoGKaGpocjyPejFEB1g3iH).

Drei getrennte Prüfer haben die Bilder angesehen. Ihre Berichte liegen in `H:/ASH/Saved/qa/f6/pruef1–3/bericht.md`:
- **Layout:** Agent `ue-umg-specialist`, Skills game-ui-ux und ux-review.
- **Texte:** Skill localize.
- **Abnahme gegen den Plan:** Agent `qa-lead`, Skill qa-pruefteam.

Die schweren Funde hat der Planer selbst am Bild nachgeprüft.

## Gebaut (mit Commits)
- Bauer f1 bis f5: Commits siehe [STAND](../STAND.md), Zeile „Oberfläche Feinschliff“.
- Bilder-Lauf f6: Das Hilfsskript `qa/f6/w/in.ps1` war zweimal fehlerhaft. Es meldete ein fehlendes Fenster nicht und hielt ein veraltetes Hilfsbild für das Spiel. Beides ist behoben. Danach waren alle 8 Auflösungen vollständig.

## Urteil
Abnahme **mit Rest**. Die Kernmängel aus den Aufgaben 1–6 und 9 sind auf den Bildern behoben: Kiste, Werkbank, Lager-Welteinstellungen, Pausenmenü, Karte, Hilfe, Sicherungen bei 16:9 und Handel.

## Offen, nach Schwere

### Hoch (selbst gegengeprüft)
1. **Rechtsklick-Menü am Gegenstand:**
   - „Split“ und „Drop“ stehen noch englisch.
   - „Drop“ ist übersetzt (`key.drop` = Ablegen), das Menü nutzt die Übersetzung aber nicht.
   - Für „Split“ fehlt ein Eintrag in der Text-Tabelle.
   - „ZERSTÖREN ENTF“ ist deutlich größer und anders gestaltet als die beiden anderen Einträge.
2. **Rückfrage „Alle ablegen“:** Die Frage „Drop all items?“ ist englisch, und es gibt keinen Tabellen-Eintrag dafür.
3. **Sicherungen bei 21:9 (2560×1080, 3440×1440):**
   - Das rechte Feld (Laden) überdeckt das linke.
   - Die Spalte „AUTOSPEICHERN“ scheint durch.
   - Bei 2560×1080 fehlen unten die Zeilen „Figur“ und „Version“.

### Mittel
4. **Welten-Liste und Welten-Detail:** Die Zeile „… ließ hier zurück“ überlappt mit ihrem langen Wert. Das passiert ab 1280×800, der Abstand ist 0. Schlüssel `hm.w.left`.
5. **Lager-Welteinstellungen:** Der Fenstertitel heißt „NEUE WELT“ statt „WELT-EINSTELLUNGEN“. `hm.nw.change` ist vorhanden, verwendet wird aber `hm.w.new`.
6. **Fußleiste im Inventar:** „RMB Menü“ ist ein fest eingebautes englisches Kürzel.
7. **Herstellen:**
   - Das Gewicht steht mit Dezimalpunkt („0.2 kg“), sonst steht überall deutsches Format.
   - „MATERIAL FEHLT“ ist weiter kontrastarm.
   - Es bleibt viel Leerraum.
8. **Fensterbreite:** Sie wechselt weiter von Reiter zu Reiter (Tagebuch, Fertigkeiten, Station, Inventar). Das gehört zum eigenen Kapitel „gemeinsame Fensterhülle“.

### Niedrig
- **Listenende angeschnitten:** Welten-Liste und Koop beitreten bei 1280×800. Der Eintrag ist über die Bildlaufleiste erreichbar.
- **21:9:** Die Karte nutzt nur etwa 40 % der Breite. Die Fertigkeiten-Karten stehen in einer großen leeren Fläche.
- **Kleine Schrift bei 1280×800:** Fußzeilen und Tasten-Kästchen sind etwa 7–8 px hoch.
- **Uneinheitliche Begriffe:**
  - „Host“ und „Gastgeber“
  - „Können“ und „Fertigkeiten“
  - „Quest“ und „Aufgabe“
  - „ABBRECHEN“ und „NEIN“
  - „kg“ und „KG“
- **„Über“-Seite:** Die Knöpfe „STANDARDWERTE/ÜBERNEHMEN“ stehen auf einer Seite, die man nur lesen kann.
- **Tagebuch:** Die Quest-Liste links ist leer, obwohl rechts eine Quest steht. Das kann am Test-Spielstand liegen.

## Nicht mit Bildern prüfbar
- Quest-Text und Kompass im HUD: Beide sind auf dem Bild nicht zu sehen.
- Die Sicht des Gasts in der Lobby.
- Die Lager-Zustandstexte.
- Der Abgleich der Datei `Game.po`.
- Kamera nach dem Wiederbeleben (Handtest 128).

## Fehler im Bilder-Skript (kein Spielfehler)
- `lager_2560x1080` zeigt das Aussehen-Fenster statt des Lagers.
- Rechtsklick und Rückfrage „Alle ablegen“ fehlen bei 2560×1440 und 3440×1440, weil der Klickpunkt das Feld nicht trifft.

## Gelernt
- **Fokus:** Das Hilfsskript bekam den Fokus nur deshalb nicht, weil es zu früh klickte, bevor das Fenster da war. Windows hat den Fensterwechsel nicht blockiert. Ein Titelleisten-Klick als zweiter Weg und eine echte Prüfung auf das Fenster machen den Lauf auch tagsüber stabil.
- **Prüfer:** Drei Prüfer mit getrennten Aufgaben finden verschiedene Dinge. Die beiden englischen Reste hätte die Abnahme gegen den Plan allein übersehen.

## Nachtrag: Behebung f7 und f8 (16.11. nachmittags)

**Bauer f7** (H:\ASH, nicht gepusht):
- Rechtsklick-Menü „TEILEN / ABLEGEN / ZERSTÖREN“ über die Text-Tabelle, alle drei in gleicher Schrift (38afc47, bb26aa2).
- Rückfrage „Alle Gegenstände ablegen?“ (8db263d).
- Fußleiste „Rechtsklick Menü“ statt „RMB“ (c7c1fd1).
- Sicherungen in einer HorizontalBox (512a740).
- Welten-Zeile „… ließ hier zurück“ bricht um (44a6a69).
- Titel „WELT-EINSTELLUNGEN“ (4884e5f).
- Gewicht „0,2 kg“ (d1cc334).
- Übersetzung gesammelt, gefüllt und kompiliert (d67a291).
- Text-Tabelle in G:\Game: 710c248bd.

**Bauer f8:** behebt einen Rückschritt aus f7. Die Sicherungen waren bei jeder Auflösung zu schmal, weil in der SizeBox das Häkchen für die Breite fehlte (22e125e). Dazu:
- Werkbank-Rezeptliste mit Untertitel-Schrift 14 statt 12, damit die Leerzeichen bei 1280×720 nicht verschwinden (64f90ec).
- „ALLES REPARIEREN“ in derselben Skalierung wie die anderen Knöpfe (6b7c788).

**Prüfung:**
- Fensterprüfung nach f7 und nach f8 jeweils 52/52.
- Bilder im eigenständigen Spiel auf Deutsch:
  - nach f7: 1280×720, 1920×1080, 2560×1080, 3440×1440
  - nach f8: 1280×720, 1920×1080, 3440×1440
- Ein frischer Prüfer hat nach Rückschritten gesucht (`qa/f6/pruef4/bericht.md`) und den Sicherungen-Rückschritt gefunden.
- Der Planer hat die Ergebnisse von f7 und f8 selbst am Bild bestätigt.

**Stand jetzt:** Alle Funde mit Schwere „hoch“ und „mittel“ aus diesem Bericht sind behoben. Ausnahme ist die Fensterbreite, die zum eigenen Kapitel gehört. Weiter offen sind die Punkte unter „Niedrig“ sowie:
- „MATERIAL FEHLT“ ist kontrastarm.
- Die englische Rückfrage „Repair all damaged items?“ ist fest eingebaut.
- Kleine Beschriftungen wie KOPF, BRUST und Fußleiste sind bei jeder Auflösung klein. Bei 3440×1440 ist die Schrift nachgemessen sogar etwa 1,33-mal größer als bei 1920×1080, weil die Oberfläche nach der Höhe skaliert. Die frühere Meldung „bei 3440 klein“ war falsch.
- Die Werte-Zeilen der Sicherungen brauchen bei 1280×720 die Bildlaufleiste.

**Gelernt:**
- In UMG wirkt eine SizeBox-Breite nur mit gesetztem Häkchen `bOverride_WidthOverride`. Ein Umbau ohne Bild in allen Seitenverhältnissen ist deshalb nicht fertig.
- Im Editor-Play erscheinen die deutschen Spieltexte nicht. Deutsch prüft man nur im eigenständigen Spiel (Bilder-Lauf).
