---
name: projekt-aktualisieren
description: Großer Abgleich von docs/STAND.md und docs/ROADMAP.md mit dem tatsächlichen Projektstand (Commits, Prüfseiten, Fristen, alte und zu lange Einträge), danach aufräumen und die Übersichtsseite neu veröffentlichen. Benutzen, wenn S7even „Projekt aktualisieren“, „Stand abgleichen“, „Roadmap aktualisieren“ oder „aufräumen“ sagt. Nicht für den kurzen Eintrag am Chat-Ende, der gehört zu unterlagen-ablage.
---

# Projekt aktualisieren

Läuft nur auf Zuruf. Ändert nur Unterlagen unter `docs/`, nie `Ash/Content`, nie den Editor. Löscht keine Dateien. Pusht nicht.

**Übersichtsseite:** https://claude.ai/artifact/8An4ebYrMporyn7kJSB477 · Vorlage `docs/tests/seiten/projekt-uebersicht.html` · Daten `docs/tests/seiten/projekt-uebersicht.json` · Antworten in der Speicher-Sammlung `entscheidung`.

## Ablauf

1. **Vorab sichern.** `git fetch -q`, `git reflog -5`, `git status --short docs/`. Haben STAND.md, ROADMAP.md, die Kapitel-Berichte unter `docs/analysis/` oder `docs/archiv/` fremde, nicht committete Änderungen: anhalten, S7even sagen, welcher Chat vermutlich gerade schreibt, und warten.
2. **Fakten sammeln.** `python Tools/stand/abgleich.py > "<Arbeitsordner>/abgleich.md"` und die Datei lesen. Vorher einmal `python Tools/stand/abgleich.py --selbsttest`. Scheitert der Selbsttest: anhalten und melden.
3. **Antworten zuerst.** ArtifactData `list` auf die Seite, Sammlung `entscheidung`. Nur Dokumente zählen, deren Kennung in der jetzigen `docs/tests/seiten/projekt-uebersicht.json` unter `entscheiden` steht und deren Feld `text` mit dem `text` dieses Punkts übereinstimmt. Ältere Antworten sind schon umgesetzt und bleiben unbeachtet. Punkte ohne Antwort wandern in Schritt 5 mit ihrer alten Kennung und ihrem alten Text wieder auf die Liste, damit eine angefangene Notiz erhalten bleibt. Jedes zählende Dokument mit `urteil` = `streichen`: den Punkt (Feld `text`) aus STAND.md nehmen. `bleibt`: den Punkt in STAND.md stehen lassen und mit „S7even <Datum>: bleibt“ ergänzen. Eine Notiz gilt als Auftrag von S7even, nur wenn sie klar sagt, was zu tun ist; sonst nachfragen. Danach die Prüfseiten aus dem Bericht (Abschnitt `## Prüfseiten`) mit ArtifactData `list` auslesen. Welche Sammlung eine Seite benutzt, steht in ihrer Quelle unter `docs/tests/seiten/` (Suche nach `collection(`). Lässt sich eine Seite nicht lesen: im Abschlussbericht als „nicht gelesen“ nennen und auf die Abhak-Liste mit „selbst prüfen“ setzen.
4. **Belegtes selbst eintragen.**
   - Ein Punkt ist fertig, wenn ein Commit ihn belegt (Bericht `## Commits seit der letzten Pflege`) oder eine Prüfseite „passt“ sagt. Dann nach „Fertig“ mit Datum und Verweis. Commits unter „ohne Zuordnung“ belegen allein nichts. Sie ändern STAND nicht und werden nur im Abschlussbericht genannt.
   - Abgelaufene Fristen (Bericht `## Abgelaufene Fristen`) streichen, wenn der Eintrag nur wegen der Frist besteht, etwa ein Sale. Hängt noch etwas anderes daran: Abhak-Liste.
   - Alte Fertig-Einträge (Bericht `## Alte Fertig-Einträge`): Bei „Bericht verlinkt: ja“ löschen. Bei „nein“ die Zeile unverändert ans Ende von `docs/archiv/stand-fertig.md` hängen (Datei bei Bedarf mit der Überschrift `# Alte Fertig-Zeilen aus STAND` anlegen) und dann aus STAND nehmen.
   - Zu lange Einträge (Bericht `## Zu lange Einträge`): auf eine Zeile mit Kern und Verweis kürzen. Die Einzelheiten wandern in den verlinkten Kapitel-Bericht unter einen Abschnitt „Aus STAND übernommen (<Datum>)“. Gibt es keinen Bericht: nach `docs/archiv/stand-fertig.md` unter derselben Überschrift.
   - Tote Verweise (Bericht `## Tote Verweise`) reparieren. Ist die Datei nur umgezogen, den neuen Pfad suchen (`git log --follow --name-status -- <alter Pfad>`). Ist sie weg: Verweis entfernen und das in den Abschlussbericht schreiben.
   - In STAND die Zeile `- Letzte Pflege: TT.MM.JJJJ (…)` auf heute setzen.
5. **Unklares sammeln.** Unbeantwortete Punkte aus Schritt 3 bleiben mit alter Kennung stehen. Alles neu Gefundene, was nur vermutlich überholt ist, kommt als Punkt in `entscheiden` der Datendatei (neue Kennung `JJJJ-MM-TT-HHMM-N` mit Uhrzeit des Laufs, damit zwei Läufe am selben Tag sich nicht in die Quere kommen, `text` = Kern des Punkts, `grund` = warum vermutlich überholt). In STAND bleibt es unverändert.
6. **Roadmap nachziehen.** In `docs/ROADMAP.md`, Abschnitt `## Etappe 1` (Unterabschnitte Fertig, Läuft oder wartet auf Handtest, Als Nächstes), Stand und Handtest je Kapitel aus den Commits und STAND nachtragen; fertige Kapitel wandern nach „Fertig“, Stand je Kapitel ein kurzer Satz. In STAND die Zeile „Aktuelles Kapitel“ angleichen. Unter `## Letzte Pflege` oben eine Zeile mit Datum und den drei bis fünf wichtigsten Änderungen einfügen, ältere Zeilen nach drei Läufen streichen.
7. **Seite veröffentlichen.** `docs/tests/seiten/projekt-uebersicht.json` neu schreiben: `datum`, `aktuell`, `kapitel` aus ROADMAP.md (fertig / laeuft / offen), `entscheiden` aus Schritt 5, `handtests` aus „Wartet auf S7even“ in STAND (Name, Prüfseiten-Adresse, kurzer Stand), `geaendert` aus Schritt 3 und 4. Dann in dieser Reihenfolge: `Artifact read` mit `url` = Übersichtsseite, `Artifact list` mit `scope: files` und derselben `url`, danach Artifact publish mit `url` = Übersichtsseite, `file_path` = die Vorlage und `files` = `{"projekt-uebersicht.json": "docs/tests/seiten/projekt-uebersicht.json"}`, ohne `icon` und ohne `capabilities`. Ohne `url` entstünde eine neue Seite mit neuer Adresse und leerem Speicher. Mit `url` bleibt die Adresse gleich.
8. **Abschluss.** `git fetch -q`, `git status --short`, dann nur die eigenen Dateien committen (STAND.md, ROADMAP.md, die JSON-Datei, geänderte Kapitel-Berichte, `docs/archiv/…`). Bericht an S7even in drei Teilen: was geändert wurde, was zu entscheiden ist (mit Anzahl), Link zur Seite. Pushen nur auf Wunsch.

## Regeln beim Schreiben

- STAND.md und ROADMAP.md direkt vor dem Schreiben frisch lesen.
- Jede Änderung ersetzt einen Textanker, der genau einmal vorkommt (`assert s.count(alt) == 1`). Kommt er nicht genau einmal vor, hat ein anderer Chat geschrieben: neu lesen und die Änderung neu aufsetzen, nie blind überschreiben.
- Zeilen anderer Chats nicht umformulieren, nur verschieben, kürzen mit Verweis oder streichen nach den Regeln oben.
- Unterlagen nur mit `git mv` nach `docs/archiv/` verschieben, vorher `git ls-files` prüfen.
- Deutsch, eine Frage pro Runde, keine Kürzel ohne Erklärung.
