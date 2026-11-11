# Woche 1: Koop-Test (2 Fenster, Demo_Multiplayer)

Datum: 2026-09-27 · Tester: S7even · Beobachter: Claude (Log)

- [x] Beide Fenster zeigen je einen Charakter, keiner steckt im anderen
- [x] Spieler 2 sieht, wie Spieler 1 sich bewegt (und umgekehrt)
- [x] Spieler 1 hebt ein Item auf, Spieler 2 sieht es verschwinden
- [x] Spieler 2 baut ein Fundament, Spieler 1 sieht es (Bauen liegt in der Demo im Tab-Menü; Q = Emotes, B unbelegt)
- [x] Spieler 1 schlägt Spieler 2, Lebensbalken sinkt in beiden Ansichten
- [x] Speichern über das ESRPG-Menü (Pos1, nicht Esc: Esc beendet PIE), PIE beenden, neu starten, laden: Fundament ist da
- [x] Kein Netzwerk-/Spawn-Fehler im Output Log (Claude geprüft)

## Befunde
1. **Laden im Pausemenü ist dreistufig:** Spielstand anklicken → Button „Load“ → Dialog „Load the Game? Current progress will be lost!“ → Yes. Nur Anklicken lädt nichts.
2. **Laden aus dem Pausemenü ist immer Einzelspieler:** `UI_PauseMenu → LoadGame_BPI(IsMultiplayer=false)` → `StartAndLoadGame` öffnet das Level ohne `?listen`. Der zweite Spieler verliert dabei die Verbindung (Fenster 2 friert ein). Koop-Laden läuft bei ESRPG über das Hauptmenü → Multiplayer → Load. Wird in Woche 11 (Steam-Koop) geprüft; für Ash vermutlich Pausemenü-Laden als Host mit `?listen` ergänzen.
3. **Fehlermeldungen beim Laden:** `Issue in the LoadData_BPI interface function in the BP_SpawnPoint_C class …` (mehrfach) und `… BP_Character_Player_Survivor_C …` (ESRPG-eigene Print-Strings aus `LoadLevelData → TryToLoadData`). Weltzustand (Fundament) wurde trotzdem wiederhergestellt. Ursache offen; wird im WP-Spike (Task 5) mit untersucht, weil dort das Speichersystem ohnehin geprüft wird.
4. Ein zuvor auf den Boden gelegter Trank war nach dem Laden nicht mehr da (Spielstand vermutlich vor dem Ablegen gespeichert bzw. anderer Slot); nicht weiter verfolgt.
5. Zwei Slots entstanden („test“, „test 1“): ESRPG legt bei jedem Speichern über das Menü einen neuen Slot an, wenn der Name vergeben ist.

Notizen: ESRPG-Warnungen `LogCharacterMovement: Max iterations 8 hit … BP_Character_Hen_C` (Hühner-KI, harmlos).
