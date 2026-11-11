# Nacharbeit Dialog und Abstimmung (Fassung 2) – Festlegungen S7even 08.10. (Nachmittag), abgenommen „passt“

Vorschau (verbindlich): `docs/archiv/vor-umps/tests/seiten/ash-dialog-vorschau.html` (Artifact 8nmCRdihX5Abq6Lo2kjBi9; #gespraech, #abstimmung), Bild
`docs/tests/bilder/interface/vorgabe/dialog-v2-vorschau.png`. Basis: Task-5-Entwurf `WBP_AshDialogueFrame` + `WBP_AshVote`, ESRPG
`UI_Dialogue`/`UI_DialogueReply` umgehängt (Weg A). NPCs/Dialoge kommen mit Paket 12 (Test: ESRPG-Demo-NPC).

- **Szene, kein Fenster:** schwarze Balken oben/unten je 8 % der Höhe; Welt sichtbar, Post-Process leicht abgedunkelt (Helligkeit ~0,45,
  Sättigung 0,8); Kamera-Actor 150 cm vor dem Kopf des Gegenübers, SetViewTargetWithBlend 0,6 s (Task 5 Notizen), beim Schließen zurück.
- **Unten Mitte (62 em breit):** Name des Gegenübers (Oswald, Gold, Versalien, 0,95 em) über dem Satz (1,25 em, zentriert, Schlagschatten);
  darunter die Antworten als Zeilen: Nummernkästchen (1–n, Gold), Text, rechts das Bedingungs-Etikett (Oswald klein Versalien):
  erfüllt = Gold („NAHKAMPF 3“), nicht erfüllt = Rot + Zeile gedimmt („VERBAND FEHLT“), Gruppenentscheidung = blau-grün „ABSTIMMUNG“.
  Gewählte Zeile mit Goldrahmen; Tasten 1–4 und Enter, Esc beendet. Etikett-Text aus `BFL_AshUI.DescribeCondition(ConditionsID)`.
- **Abstimmungskasten (oben rechts, 26 em, Kasten mit Eckmarken):** Titel „Abstimmung“ + Modus („einstimmig“), Frage, je Spieler eine
  Zeile mit Stand (grün = Option 1, rot = Option 2, grau „überlegt …“), Zeitleiste blau-grün mit „noch n s“, zwei Knöpfe mit Tasten 1/2.
  Schnittstelle `WBP_AshVote.ShowVote(Question, Options, EndTime, Votes)` / `OnVoteButton(Index)`; Netzweg mit Paket 12 (repliziertes
  Muster wie `SleepFadeStart`). Läuft die Zeit ab, bleibt das Gespräch offen (keine automatische Wahl).
- **Rechts unten:** Tastenhinweise 1–4 Antwort · Enter Wählen · Esc Gespräch beenden.
- Prüfung: Debug `AshTestVote` + Demo-Dialog; Bilder `dialog`, `dialog-abstimmung`.
