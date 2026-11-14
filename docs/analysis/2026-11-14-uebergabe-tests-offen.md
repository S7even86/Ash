# Übergabe: offene Tests und Reste Menüs/Figur (14.11.2026)

## Worum es geht
Der Planer-Chat „Menüs und Figur“ (14.11.) hat Menüs, Einstellungen, Spielstände, Inventar-Vorschau und Lager nach einer unabhängigen Profi-Prüfung (`analysis/2026-11-14-profi-pruefung-menues.md`) mit den Bauern ed64 bis ed75 behoben. Die Prüfer pt1 bis pt3 haben die Handtest-Punkte im eigenständigen Spiel selbst geprüft. Der nächste Chat arbeitet ab, was an Tests und Resten offen ist.

## Stand
- Fensterprüfung nach jedem Bau 52/52, Spielstände byte-gleich (Ausnahme: siehe Fehler).
- Einzelheiten je Bauer mit Commits und Belegbildern stehen in `docs/STAND.md` (Absatz „Handtest 14.11. nachts“, Einträge ed60 bis ed75, pt1 bis pt3). Bilder liegen in `H:/ASH/Saved/qa/ui60` bis `ui75` und `pt1` bis `pt3`.
- Handtest-Seiten:
  - [Handtest Menü und Figur](https://claude.ai/artifact/SgTFrrkkXQ5sgTzCgcfkUp), 9 Punkte, fertige Punkte sind entfernt. Der Quelltext liegt im Scratchpad des alten Chats. Zum Ändern die Seite mit dem Artifact-Werkzeug lesen und neu veröffentlichen.
  - [Handtest zwei Rechner](https://claude.ai/artifact/Eh96RqLCb295iTJvdR4UnS), 13 Punkte (18–27, 29, 45, 46), erst prüfbar, wenn ein zweiter Rechner da ist.
- Die Urteile speichert jede Seite in ihrer Sammlung `bewertung`, Dokumente `p<Nummer>`. Lesen mit dem ArtifactData-Werkzeug.

### Offene Handtest-Punkte für S7even (Hauptseite)
| Nr. | Thema | Warum nicht selbst prüfbar |
|---|---|---|
| 14 | Alter Stand wird übernommen | braucht Schalter `AshCharakterDateiAn` an; S7even hat „falsch“ ohne Notiz gegeben |
| 33 | Erster Start ohne Charakter | Schalter an |
| 50 | Hide clothing | Schalter an |
| 53 | Sperre ohne Charakter | Schalter an |
| 41 | Kiste schräg anwählen | Testkarte L_AshTests_V2 fehlt in H:\ASH (nur alte Kopie in G:/Game/Ash) |
| 59 | Haarfarbe Rot | Urteil: dunkles Rotbraun, aber orangefarbenes Glanzlicht am Scheitel |
| 77 | Minikarte, Chat, Bildrate | Chat und Bildrate gehen; Minikarte gibt es nicht (Frage) |
| 78 | Lautstärke | hören |
| 101 | UI-Größe bei 1440p | Urteil, ob es passt |

### Offene Fehler und Reste
- Neue Welt im Standalone: Die Ich-Sicht-Kamera steht beim Start auf Bodenhöhe, bis man zweimal V drückt. Die Ursache liegt in `ThirdPersonCharacter.GetRelativeCameraLocation`; das Paket ist fremd geändert und gesperrt.
- Weiße Strichreste im Herstellen-Fenster (ed73: Pixel mit Alpha 0, Ursache unklar).
- „Freund einladen“-Kästen im Lager nicht auf einer Höhe, einer überdeckt den Rauch; liegt in BP_LobbyPod/L_AshLobby (gesperrt).
- Englische Texte in der deutschen Oberfläche („not ready yet“, „you are ready“, „BACK“, „to your inventory“ …): gehört zur verschobenen Übersetzungsrunde (Roadmap).
- Rund 25 ungeprüfte LoadGameFromSlot in BFL_AshMenuDaten (Absturzschutz).
- Profi-Befund 31 (21:9-Layout, Rahmenbreiten) nur gemeldet.
- BP_LobbyPod ist in H:\ASH neu gespeichert und nicht committet. ed71 hat zwei Funktionen zum Testen umgeschrieben und nach dem ed61-Quelltext zurückgeschrieben (Vergleich `H:/ASH/Saved/qa/ui71/pod_dsl_jetzt.txt`).

## Was der nächste Chat zuerst tut
1. `docs/STAND.md` lesen, „Fragen für morgens“ auf Antworten von S7even prüfen (Morgen-Seite).
2. Die Urteile auf beiden Handtest-Seiten auslesen; „falsch“ mit Notiz als Fehler behandeln, Bestandenes entfernen.
3. Für die Schalter-Punkte (14, 33, 50, 53) mit S7even klären, ob `AshCharakterDateiAn` dauerhaft an soll (Frage in STAND). Danach selbst prüfen statt S7even prüfen zu lassen.
4. Offene Fehler nach Antwort abarbeiten. Was nur über gesperrte Pakete geht, braucht ein Ja von S7even.

## Regeln
- Arbeitsweise: Opus plant und prüft, ein Sonnet-Bauer baut, immer nur einer im Editor. Abnahme nur mit Bild oder Log.
- Erst selbst prüfen (Prüfer-Agent im Standalone), dann S7even nur das geben, was er wirklich selbst beurteilen muss.
- Fertige Handtest-Punkte von der Seite entfernen, Zwei-Rechner-Punkte stehen auf eigener Seite.
- Standalone-Läufe mit `Tools/ed60_sa_start.sh` / `ed60_sa_stop.sh`, Eingaben mit `Tools/pt3_in.ps1` bzw. `ed75_in.ps1`. Nie zwei Standalone-Läufe gleichzeitig.
- Vor jedem Play im Editor `H:/ASH/Saved/SaveGames` sichern: Play schreibt in den zuletzt gespielten Welt-Spielstand.
- Lokalisierung: kompilieren direkt mit UnrealEditor-Cmd und `-config=H:/ASH/Config/Localization/Game_Compile.ini`. Nach jedem Sammeln mit git diff prüfen, dass kein deutsches msgstr leer wurde. `po_fuellen.py` nicht ohne H:/ASH-Pfad starten.
- Gesperrt (fremde, nicht committete Änderungen): ThirdPersonCharacter, AC_AshFigur, BPC_PlayerComponent, AC_AshKleidung, BFL_Ash, BP_LobbyPod, L_AshLobby, Ash.uproject. Nie speichern oder committen.
- Inventar und Herstellen behalten ihre Tasten-Kästchen (Vorgabe 08.11.), Menüs nicht.
- Fensterprüfung nach jedem Bau: 52/52.

## Offene Fragen an S7even
Stehen in `docs/STAND.md` unter „Fragen für morgens“, die wichtigsten:
- Minikarte einbauen (Map-Data-Actor in L_AshWorld fehlt) oder samt Einstellung weglassen?
- Entwicklungsspuren („WORKING TITLE · SLICE 0.1“, Steam-Bild, FPS-Zähler) entfernen?
- Testwelt „My New Save 61194“ aus der Kopie vom 13.11. zurückholen?
- Kamera am Boden in neuen Welten: Freigabe für ThirdPersonCharacter?
- NPC Joe am Spawn stehen lassen oder verschieben?
- InventoryReference aus den Spielständen nehmen (72 Warnungen je Betreten)?
- Schalter `AshCharakterDateiAn` dauerhaft an?
- Alte ESRPG-Kleidungszeilen ohne Quelle löschen? Aufräumen: `Tools/_ed66_o.txt`, `Tools/_ed66_fp.txt`, `Tools/_ed71_wrap.py`, Sicherung `H:/ASH/Saved/SaveGames_ed75_vorpie`.

Entschieden in diesem Chat (S7even): Countdown 3, 2, 1, GO! läuft auch allein; UI-Größe 75–110 % als Einstellung.
