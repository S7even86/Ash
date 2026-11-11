# U5 Figur: Abschluss des Überwacher-Chats (11.11.2026)

Der Überwacher-Chat U5 lief vom 09.11. 19:30 bis 10.11. 08:03 und wurde am 11.11. auf Wunsch von S7even beendet. Er hat nicht selbst gebaut, sondern den Bau-Chat „metahuman“ geführt und dessen Meldungen an Bildern, Commits und Log geprüft.

## Gebaut (mit Commits)
Gebaut hat der Bau-Chat. Vom Überwacher mit Beleg abgenommen:
- **Blick nach unten in der Ich-Sicht (u4.8):** Kamera höchstens 30 cm vor der Figurenmitte (`H:/ASH` f1dc48d).
- **Aussehen speichern und laden im Einzelspieler (u6.3/u6.4):** auch mit Kopf 3 (`H:/ASH` c795c9e, Prüfung `ASH-U6-06-CHECK`).
- **Creator-Band bei 1280×720.**
- u1, u2 und u3 Schritte 1–6 (09.11. abends), Stand im [U5-Plan](../superpowers/plans/2026-11-05-u5-figur.md).

Eigene Commits: nur Nachträge in `docs/STAND.md` (rund 38, letzter 106d5ff3e) und der [Auftrag für den Folge-Chat](../superpowers/plans/2026-11-10-u5-folgechat-auftrag.md).

## Entscheidungen
- Nachts nach Nachtregel entschieden, alle stehen in [STAND](../STAND.md) „Fragen für morgens“, Block „Überwacher U5“, Punkte 1–22. S7even hat davon nur Punkt 1 beantwortet (Ich-Sicht in U5: ja).
- Noch von S7even zu entscheiden: Punkt 13 (Aussehen-Code bleibt eigene Variable – Empfehlung: so lassen) und Punkt 16 (30 oder 15 cm beim Blick nach unten; bei 30 cm sieht man nur Fuß und Saum).

## Gelernt
- Ein grünes „PASSED“ im Log belegt kein Bild. Jedes Bild selbst ansehen und die Bildgröße messen: Die „2560×1440“-Bilder waren 1700×1440 mit Balken.
- Uhrzeiten in den Meldungen des Bau-Chats wichen bis zu einer Stunde von der Systemzeit ab. Immer mit `date` und den Dateizeiten gegenprüfen.
- Bildaufnahme bei zwei Spielern folgt laut Bau-Chat nicht der Sicht des Wirts (nicht nachgeprüft). Bilder für Kleidung und Ganzkörper darum mit einem Spieler machen.
- Die App sperrt Nachrichten an andere Chats nach zehn Nachrichten ohne Eingabe von S7even, und neue Chats lassen sich bei Fernsteuerung nicht starten. Nachts die Mängelliste früh und gesammelt schicken.

## Fehler
- Ab 10.11. 02:29 erreichte keine Mängelliste mehr den Bau-Chat (Sperre oben). Er arbeitete bis 07:24 nach seiner eigenen Liste weiter; die Mängel ab „Ü-ba“ kennt er nicht.
- Kleine Helfer-Aufgaben an günstigere Modelle wurden nach der Sperre nicht mehr vergeben.

## Offen
- **Mängelliste des Überwachers** (Buchstaben bis „Ü-cf“) steht vollständig im [U5-Plan](../superpowers/plans/2026-11-05-u5-figur.md), Punkt 14. Nicht abgenommen:
  - Kleidung: kein Ganzkörperbild, kein Nahbild von vorn je Stück; Hose und Schuhe unbelegt.
  - Creator-Bild: Gesicht in der Nahsicht hinter dem Band, Figur schaut zur Seite nach unten, Figuren in der Ganzkörpersicht kahl, Bart blond zu rotem Haar, Gesicht von Kopf 3 wachsartig, Zacke an der Schulter, Wimpern unbelegt.
  - 2560×1440 nicht belegt, Deutsch nicht gebaut.
  - Spiegelhof der Testkarte: drei spiegelverkehrte Schriften im Bild, Spiegelfigur ohne Kleidung.
  - Koop: Speichern, Laden und Übertragung der Wahl zu zweit nicht belegt.
- **Erster Schritt für den nächsten Bau-Gang:** Play auf einen Spieler stellen, Kleidungs-Prüfung `u5_u5_check.py` neu, dann Ganzkörper- und Nahbild je Stück.
- **Handtest-Seite** https://claude.ai/artifact/86rytUD8fBTUBrAfeDVZxr ist nicht freigegeben, weil die Mängel oben offen sind.
- **Löschfragen** (nichts gelöscht): stehen in STAND, Block „Überwacher U5“, letzter Punkt.
- Nichts gepusht.
