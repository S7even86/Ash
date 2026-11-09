# Übergabe: Kapitel U4b Menüs

Datum: 07.11.2026 · Erstellt im QA-Chat (Gesamtprüfung Fenster und Tasten), ohne Bau an U4b.

## Worum es geht
U4b gibt dem Spiel in H:\ASH die Ash-Menüs: Hauptmenü, Spielstände, Pause, Einstellungen, Koop (Eröffnen, Beitreten, Lobby), Ladebildschirm, große Karte, Händler und Kostenzeile am Hammer. Die Logik von Lobby und Sitzungen bleibt beim Paket. Danach trägt kein sichtbarer Text, kein Bild und kein Kartenname mehr einen Paketnamen. Alle Bildrunden sind entschieden. Der Bauplan steht fertig in [U4b-Schritte](../superpowers/plans/2026-11-05-u4b-schritte.md) (13 Schritte, 2–3 Bautage).

## Stand
- **Voraussetzung:** U4a Spiel-Fenster ([Handtest](https://claude.ai/artifact/RX8K2QyLhPUvAp8MRy7r3Y), 48 Punkte) und die QA-Nachbesserung ([Handtest](https://claude.ai/artifact/T754u6UYmdt8epmpcLthxJ), 30 Punkte) müssen bestanden sein. Ohne das startet U4b nicht (CLAUDE.md, Entscheidung 0010). Stand 08.11. nachts: Die Nachbesserungen sind gebaut, der QA-Handtest ist bestanden (42 Punkte). S7even hat entschieden: U4b kommt vor der Probe der harten Teile.
- H:\ASH bis f4b0453. Fenster und Tasten sind geprüft, Bericht: [QA-Prüfung](2026-11-07-qa-pruefung.md).
- Fragen 6, 7 und 8 aus dem Plan sind beantwortet:
  - Hülle behalten.
  - `L_Lobby` wird zu `L_AshLobby`, `L_Redirector` zu `L_AshStart`.
  - Das Plugin für den Ladebildschirm bleibt.
- Schon erledigt (U3, 05.11.): Ash-Ladebilder, Menü-Siegel, Paket-Texte und -Links geleert, Funk beim Beitritt aus, Kartenwahl zeigt `L_AshTests`.
- M0: Steam- und Pack-Einstellungen sind gesetzt, gepackt wird später. Ein echter Steam-Beitritt ist nur mit zweitem Rechner prüfbar.

## Was der nächste Chat zuerst tut
1. STAND und diese Übergabe lesen, dann die U4b-Schritte.
2. Im Editor nachsehen, ob Play läuft, dann Schritt 1 „Ablesen“ (nur lesen, nichts speichern).
3. Danach Schritt für Schritt nach Plan bauen. Nach jedem Umbau an Fenstern oder Tasten die Fenster- und Tastenprüfung laufen lassen (42 Prüfungen, muss grün bleiben; lädt den festen Prüf-Spielstand `H:/ASH/Saved/qa/saves_v2`):
   ```
   MSYS_NO_PATHCONV=1 "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ash_fenster_pruefung.py
   ```
   Neue Menüs (Pause, Hauptmenü, Karte, Händler) bekommen dort eigene Prüfschritte.

## Aus der QA nach U4b
- **Pausenmenü:** „Change Viewport“ fällt weg, neu „Hilfe“ als Tutorial zum Durchklicken nach Bereichen, mit der Rucksack-Tastenliste (U4b-Plan Schritt 5, S7even 08.11.).
- **Tasten ohne Wirkung entscheiden:** O (Emotes), K (Nahbereichs-Chat, dazu Suicide auf K), T (Aufwertmodus), H (UI ausblenden), L (Schwimmen an der Oberfläche) und Steuerkreuz unten (Begleiter rufen). Entweder belegen oder aus der Eingabe nehmen.
- Feuer-Ansicht nach Vorgabe (C7), Hinweisseiten für Skills, Journal und Map (C9), eine Währung statt Cash und Ash_Coins (C16), Ton der Fenster (C11).
- Am Gamepad schließt die rechte Taste bei offenem Rechtsklick-Menü auch das Inventar (Paket-Verhalten).
- Esc ohne Fenster öffnet das Pausenmenü. Im Editor-Play ist das nicht prüfbar, weil Esc dort Play beendet. Darum Pause per P prüfen oder im Handtest.
- **Nicht in U4b:** Bogen-Anzeige und HUD-Teile im Paket-Stil (C8). Sie bleiben bis zum HUD-Umbau (S7even 07.11.).

## Testkarte
- In H:\ASH ist es `L_AshTests`. Die Plätze 0–12 sind belegt: Platz 9 Truhen, Platz 11 Feuer, Platz 12 QA mit Händler und Werkbank.
- Im Plan stehen Platz 7 „Trade“ und Platz 8 „Map“. Das ist veraltet. Der Händler steht schon auf Platz 12, dort wird nur die Kiste mit Ware ergänzt. Die Karte bekommt den nächsten freien Platz 13.
- Ortsangaben im Handtest vorher mit der Karte abgleichen, z. B. mit `get_all_level_actors` und dem Präfix `AshT_`.

## Regeln
- CLAUDE.md und Skill unterlagen-ablage am Ende.
- Vor jedem Skript prüfen, ob Play läuft. Beim Beenden des Editors das Fenster „Save Content“ prüfen.
- Den Spielstand vor Play-Prüfungen sichern und byte-gleich zurückspielen. Das Prüfskript macht das selbst.
- DSL-Fallen aus der QA (Gedächtnis `unreal-mcp-howto.md`):
  - Eigene Funktionen immer mit benannten Werten aufrufen.
  - Nach dem Schreiben die festen Werte nachlesen.
- Löschliste aus Schritt 12 erst am Schluss, mit `git ls-files` geprüft, nur nach Ja von S7even.

## Offene Fragen an S7even
- Tasten O, K, T, H, L und Steuerkreuz unten: belegen oder streichen? (Vorschlag: K und H streichen, O und T erst mit Emotes bzw. Aufwertung.)
- „Ash World“ lädt `L_AshWorld` (M0-Entscheidung). Soll dort die Tester-Karte bleiben oder die Testinsel?

## Start-Text zum Kopieren
```
Kapitel U4b Menüs. Lies zuerst docs/analysis/2026-11-07-uebergabe-u4b-menues.md, dann docs/STAND.md und den Plan docs/superpowers/plans/2026-11-05-u4b-schritte.md. Starte mit Schritt 1 (Ablesen), vorher prüfen, ob Play läuft.
```

## Aus STAND übernommen (09.11.2026)

- **Übergabe U4b Menüs (07.11. abends, QA-Chat, ohne Bau):** [Übergabe](analysis/2026-11-07-uebergabe-u4b-menues.md) mit Start-Text. Startet erst, wenn die Handtests U4a und QA bestanden sind. Dabei die Orte im [QA-Handtest](https://claude.ai/artifact/T754u6UYmdt8epmpcLthxJ) mit `L_AshTests` abgeglichen: Kiste steht auf Platz 9 (nicht 7/8), Punkte ohne Ort haben jetzt einen Platz. Händler `AshT_12_Haendler` steht im Play an Platz 12, sieht aber noch wie die Paket-Figur „Joe“ aus (silbern, Paketname über dem Kopf); Aussehen und Name gehören zu U4b Schritt 10 bzw. U5.
