# Entwurf: Skill „projekt-aktualisieren“ (23.10.2026)

Abgestimmt mit S7even am 23.10.2026 im Chat „Stand und offene Punkte“, Abschnitt für Abschnitt.

## Ziel

Ein Skill, den S7even auf Zuruf startet („Projekt aktualisieren“). Er gleicht STAND und Roadmap mit dem tatsächlichen Stand des Projekts ab, räumt Veraltetes weg und zeigt am Ende auf einer Seite, was sich geändert hat und was S7even entscheiden soll.

Anlass: STAND.md ist auf 184 Zeilen gewachsen, einzelne Einträge sind ganze Absätze, „Letzte Pflege“ zeigt noch den 17.10. Veraltetes bleibt liegen, zum Beispiel standen die Fab-Sale-Punkte fünf Tage nach Ende des Sales noch drin. Eine aktuelle Roadmap gibt es nicht: die Word-Datei vom 02.10. und der Gesamtüberblick vom 08.10. sind überholt. Der Skill `unterlagen-ablage` fügt am Chat-Ende nur hinzu, er räumt nicht auf.

## Vorgaben von S7even

- **Auf Zuruf, großer Abgleich.** Nicht automatisch am Chat-Ende und nicht fest beim Kapitelwechsel. Der kurze Eintrag am Chat-Ende bleibt bei `unterlagen-ablage`.
- **Roadmap als eigene Datei plus Übersichtsseite.** Eine lebende Datei `docs/ROADMAP.md` und eine klickbare Seite, die jeder Lauf neu veröffentlicht.
- **Klares selbst, Unklares fragen.** Was belegt ist, trägt der Skill selbst ein: ein Commit zeigt „fertig“, eine Prüfseite sagt „passt“, eine Frist ist abgelaufen. Was nur vermutlich überholt ist, kommt auf eine Abhak-Liste der Seite.
- **Weg A:** fester Ablauf im Skill plus ein kleines Sammel-Skript, das die Fakten zusammenträgt. Begründung: spart Tokens und prüft bei jedem Lauf dasselbe.
- **Kapitel-Tabelle zieht um** von STAND.md nach ROADMAP.md, damit Reihenfolge und Stand nur an einer Stelle stehen.
- **Alte Roadmaps** vom 02.10. und 08.10. kommen nach `docs/archiv/`, sie werden nicht gelöscht.
- **Pushen** gehört nicht zum Lauf, nur auf ausdrücklichen Wunsch.

## Lösung

### Bausteine

| Baustein | Ort | Aufgabe |
|---|---|---|
| Skill | `.claude/skills/projekt-aktualisieren/SKILL.md` | fester Ablauf des Abgleichs |
| Sammel-Skript | `Tools/stand/abgleich.py` | liest nur, schreibt einen kurzen Bericht, ändert keine Datei im Repo |
| Roadmap | `docs/ROADMAP.md` | lebende Datei, ersetzt die alten Roadmaps |
| Übersichtsseite | `docs/tests/seiten/projekt-uebersicht.html` + Datendatei `projekt-uebersicht.json` | feste Adresse, jeder Lauf schreibt nur die Datendatei neu |
| Fertig-Archiv | `docs/archiv/stand-fertig.md` | nimmt alte „Fertig“-Zeilen auf, für die es keinen Kapitel-Bericht gibt |

### Was das Sammel-Skript findet

Aufruf `python Tools/stand/abgleich.py`, Ausgabe als Markdown-Bericht auf die Konsole (Claude legt ihn im eigenen Arbeitsordner ab).

1. **Commits seit der letzten Pflege.** Das Datum kommt aus der Zeile „Letzte Pflege“ in STAND.md. Die Commits werden nach Kapitel-Stichwort sortiert, zum Beispiel „Bogen“, „Schwert“, „Pflanzen“. Die Stichwörter stehen als feste Liste oben im Skript und werden ergänzt, wenn ein neues Kapitel beginnt. Commits ohne passendes Stichwort stehen unter „ohne Zuordnung“.
2. **Abgelaufene Fristen.** Einträge mit einem Datum hinter Wörtern wie „bis“, „endet“ oder „Frist“, das vor heute liegt. Ein Datum ohne Jahr wie „17.10.“ gilt als im laufenden Jahr.
3. **Alte Fertig-Einträge.** Zeilen unter „Fertig“, die älter als 14 Tage sind, jeweils mit dem Hinweis, ob ein Kapitel-Bericht sie verlinkt.
4. **Zu lange Einträge.** Jeder Eintrag in STAND.md mit mehr als 400 Zeichen.
5. **Tote Verweise.** Links auf Dateien unter `docs/`, die es nicht gibt.
6. **Prüfseiten.** Alle Links auf `claude.ai/artifact/…` in STAND.md und ROADMAP.md, damit Claude ihre Urteile ausliest.

Fehlt die Zeile „Letzte Pflege“, nimmt das Skript die letzten 7 Tage und sagt das im Bericht.

### Ablauf eines Laufs

1. **Vorab sichern.** `git fetch` und Reflog prüfen. Hat STAND.md oder ROADMAP.md fremde, nicht committete Änderungen, wartet der Lauf und meldet sich bei S7even.
2. **Fakten sammeln.** Das Sammel-Skript läuft.
3. **Antworten zuerst.** Die Abhak-Liste der Übersichtsseite vom letzten Lauf wird ausgelesen und umgesetzt. Danach werden die Prüfseiten aus dem Bericht ausgelesen.
4. **Belegtes selbst eintragen.**
   - Fertiges mit Commit oder Prüfseiten-Urteil wandert nach „Fertig“.
   - Abgelaufene Fristen werden gestrichen.
   - „Fertig“-Einträge über 14 Tage fallen weg, wenn ein Kapitel-Bericht sie enthält. Sonst ziehen sie nach `docs/archiv/stand-fertig.md`.
   - Lange Einträge werden auf eine Zeile mit Verweis gekürzt. Der Rest wandert in den passenden Kapitel-Bericht.
   - Tote Verweise werden repariert, „Letzte Pflege“ bekommt das heutige Datum.
5. **Unklares sammeln.** Alles, was nur vermutlich überholt ist, kommt auf die Abhak-Liste und bleibt in STAND unverändert.
6. **Roadmap nachziehen.** Stand je Kapitel, aktuelles Kapitel, Abschnitt „Letzte Pflege“.
7. **Seite veröffentlichen.** Datendatei neu schreiben, Seite unter derselben Adresse neu veröffentlichen.
8. **Abschluss.** Nur die eigenen Dateien committen. Bericht an S7even in drei Teilen: was geändert wurde, was zu entscheiden ist, Link zur Seite.

### Gliederung von ROADMAP.md

1. **Ziel:** was der Vertical Slice ist und woran man erkennt, dass er fertig ist. Wenige Sätze nach der Spielvision.
2. **Phase 1, Kapitel:** die Kapitel-Tabelle mit Nummer, Kapitel, Stand, Handtest und Verweis auf die Kapitel-Unterlagen.
3. **Phase 2, Slice zusammensetzen:** Pakete 9 bis 12, neues Tal, Wetter-Zwischenlösung, Politur, Freundes-Test.
4. **Phase 3, nach dem Slice:** nur die großen Brocken, etwa Himmel und Wetter, eigene Figuren, Kirschholz. Kleinkram bleibt in STAND.
5. **Letzte Pflege:** Datum und drei bis fünf Zeilen, was sich seit dem letzten Lauf geändert hat.

STAND.md behält oben statt der Tabelle eine Zeile „Aktuelles Kapitel“ mit Verweis auf ROADMAP.md. In `unterlagen-ablage` ändert sich eine Zeile: Den Kapitel-Stand trägt jeder Chat am Ende in ROADMAP.md nach. Entscheidung 0010 nennt STAND.md als Ort der Reihenfolge. Sie bekommt einen Nachtrag, dass die Reihenfolge seit 23.10. in ROADMAP.md steht.

### Übersichtsseite

- **Kopf:** Datum des Laufs, aktuelles Kapitel, Kapitel-Leiste von 1 bis 10 mit „fertig“, „läuft“ und „offen“.
- **Zu entscheiden:** die Abhak-Liste. Je Punkt die Knöpfe „streichen“ und „bleibt“ sowie ein Notizfeld. Gespeichert im Seitenspeicher, Sammlung `entscheidung`, ein Eintrag je Punkt-Kennung. Der nächste Lauf setzt diese Antworten zuerst um und leert die Liste danach.
- **Offene Handtests:** je Test eine Zeile mit Link auf die Prüfseite.
- **Seit der letzten Pflege:** was der Lauf geändert hat.

Die Seite selbst bleibt gleich gebaut. Sie liest ihre Inhalte aus der mitveröffentlichten Datendatei. Bilder kommen nicht vor.

### Sonderfälle

- **Paralleler Chat ändert STAND während des Laufs:** Vor dem Schreiben wird die Datei frisch gelesen, jede Änderung prüft, ob ihre Stelle noch genau so dasteht. Sonst neu lesen und neu aufsetzen, nie blind überschreiben.
- **Prüfseite nicht lesbar:** im Bericht als „nicht gelesen“, auf der Abhak-Liste als „selbst prüfen“, nichts eingetragen.
- **Commit ohne Kapitel:** im Bericht unter „ohne Zuordnung“, keine Änderung in STAND.
- **Kein Kapitel-Bericht für alte Fertig-Zeile:** nach `docs/archiv/stand-fertig.md`, nicht löschen.
- **Löschen:** Der Lauf löscht keine Dateien. Unterlagen verschiebt er nur nach `docs/archiv/` mit `git mv`. `Ash/Content` und den Editor fasst er nie an.

### Prüfung

- **Selbsttest:** `python Tools/stand/abgleich.py --selbsttest` läuft über einen eingebauten Beispiel-STAND mit einer abgelaufenen Frist, einem 15 Tage alten Fertig-Eintrag, einem toten Verweis und einem zu langen Eintrag. Der Test schlägt fehl, wenn eines davon nicht gefunden wird.
- **Erster echter Lauf als Abnahme:** S7even sagt in einem neuen Chat „Projekt aktualisieren“ und sieht die Änderungen an STAND.md vor dem Commit.
- **Erwartet nach dem ersten Lauf:** kein Eintrag in STAND.md über 400 Zeichen. „Letzte Pflege“ trägt das Datum des Laufs. ROADMAP.md existiert, die Übersichtsseite ist veröffentlicht. Die Roadmaps vom 02.10. und 08.10. liegen in `docs/archiv/`.

## Was nicht dazugehört

- Kein automatischer Start am Chat-Ende oder beim Kapitelwechsel.
- STAND wird nicht aus einer Datendatei erzeugt. Chats tragen weiter von Hand nach.
- Kein Pushen ohne Auftrag.
- Kein Abgleich von Gedächtnisdateien und keine claude-mem-Arbeitslisten.
- Der allgemeine Archiv-Umzug fertiger Kapitel-Unterlagen ist eine eigene Aufgabe. Der Lauf verschiebt nur die alten Roadmaps und alte Fertig-Zeilen.

## Offene Fragen

Keine. Alle Weichen sind mit S7even am 23.10. entschieden.
