# U4b Schritt 12: Löschliste zur Freigabe (08.11.)

Sichtung für S7evens Freigabe am Schluss. Gelöscht ist noch nichts. Jede Datei ist mit `git ls-files` in `H:\ASH` geprüft. Die Verwender stammen aus der Asset-Registry (harte und weiche Verweise).

## Gebaut
- Die Liste unten. Skript für die Suche: `Tools/u4b_menue.py` (Abschnitte der Sichtung liefen als Einzelskripte aus dem Arbeitsordner, die Ergebnisse stehen hier).

## Freigabe erbeten (löschbar ohne Folgen)

| Nr. | Was | Pfad | Im Repo | Verwendet von |
|---|---|---|---|---|
| 1 | Demo-Karte | `/Game/Dreamrise_UMSE/Levels/L_Demo` | ja | niemand |
| 2 | Demo-Karte | `/Game/Dreamrise_UMSE/Levels/L_Showcase` | ja | niemand |
| 3 | 32 Demo-Bilder `T_Demo_*` | `/Game/Ash/Shared/BaseAssets/Assets/Art/UI/` (und `Minimap/T_Demo_Minimap`) | ja | nur `L_Demo`. Nach Nr. 1 frei |
| 4 | Fallschirm-Klang und -Bilder ohne Verwender | `T_Parachute`, `T_Parachute_Normal`, `WAV_ParachuteLoop_01`, `WAV_ParachuteStart` | ja | niemand |
| 5 | Test-Spielstände vom 08.11. (U4b Schritt 4 und Nacharbeit) | Dateien `SAVE_C4DA4D…`, `SAVE_F01EF…`, `SAVE_67278F…` ohne Eintrag (UMPS löschte nur den Eintrag); `SAVE_D1505…` „Welt 4“ mit Eintrag; Eintrag „Welt 3“ (`SAVE_4217F5…`) ohne Datei | nein (Saved) | Laufzeitdaten |
| 6 | Alter Spielstand, der auf `L_Demo` zeigt (Eintrag vom 05.11.) | Eintrag „My New Save 849422“ in `SAVE_LocalData` | nein (Saved) | Laufzeitdaten; im Lade-Fenster löschbar |
| 7 | Zweite Währung (nur wenn S7even „Cash bleibt“ sagt, Frage C16) | Zeile `Ash_Coins` in `DT_ItemData`, Anzeige in `W_Inventory`, Testkiste `BP_AshTestKiste_2_Rohstoffe_1` | ja | Händler, Lagerfeuer und Beute nutzen `Cash` |
| 8 | Händler-Proben im Testkarten-Spielstand (08.11. abends) | `DefaultServerSave` von `L_AshTests`: Münzen, Brot, Äpfel, Marker und Grab aus den Proben | nein (Saved) | Laufzeitdaten; die Fensterprüfung lädt ihren eigenen festen Stand |

## Nicht löschen, weil noch verwendet
- **`T_Demo_Template`**: `BFL_Ash.GetLevelSaveImage` nimmt es als Bild für `L_AshTests`. Erst ein Ash-Bild einsetzen, dann löschen.
- **`W_Tutorial`**: `BPC_PlayerInventoryComponent` öffnet es. Erst den Aufruf entfernen (eigener Schritt, gehört zur Hilfe aus Schritt 5).
- **Paket-Schriften** `/Game/Ash/UI/Fonts/` (Eightgon, EightgonItalic, Gemah, ChristopherDone): `W_HUD`, `W_HUD_Drone`, `W_LobbyInfo`, `W_PlayerStats`, `W_Defeated`, `W_LevelUp`, `W_ArmorPanel` u. a. nutzen sie. Löschen erst nach dem HUD-Umbau.
- **Fallschirm-Teile mit Verwendern**: `SM_Parachute` (`ThirdPersonCharacter`, `L_AshLobby`), `CUE_Parachute` (`ThirdPersonCharacter`), Rucksack-Fallschirm (`DT_ItemData`), `MI_Parachute` (`SM_Airdrop02`). Erst den Fallschirm aus Figur und Datentabelle nehmen.
- **`W_Options`**: Hauptmenü und Pause öffnen es nicht mehr, aber `W_LobbyMenu` und `W_PauseMenu` verweisen noch darauf (alte Ereignisse). Bleibt bis zum Aufräumen dieser Ereignisse.

## Entscheidungen
- Schon weg: `W_Watermark`, `W_Promo`, `W_WelcomeInfo`, `T_UMSELogo`, `T_Dreamriselogo` (frühere Runden), `W_Credits` (H:\ASH 18fe922).

## Offen
- **Ordner `/Game/Dreamrise_UMSE/`** trägt den Paketnamen (47 Dateien: Fahrzeuge, Dialog-Grundlagen, Fahrzeug-Eingaben, Demo-Gras). Nach Nr. 1 und 2 bleiben `BP_UMSEVehicle` (von `BP_Holdable_TireRepair` genutzt), Dialoge und Eingaben. Frage an S7even: Fahrzeuge ganz raus oder Ordner umbenennen?
- Prüfung nach dem Löschen: Editor neu starten, keine Kompilierfehler, Byte-Suche nach „UMSE“, „Dreamrise“, „dreamrise“ in sichtbaren Texten leer.

## Freigabe S7even (Fragen-Seite 08.11. abends) und Ausführung
- Nr. 1 und 2 (`L_Demo`, `L_Showcase`): nein, bleiben.
- Nr. 3 (`T_Demo_*`): ja, aber nicht gelöscht, weil `L_Demo` bleibt und die Bilder nutzt.
- Nr. 4 (Fallschirm-Bilder und -Klänge): ja, aber nicht gelöscht. Die Sichtung oben war falsch: `T_Parachute` und `T_Parachute_Normal` nutzt `MI_Parachute`, `WAV_ParachuteLoop_01` und `WAV_ParachuteStart` nutzt `CUE_Parachute`; beide stehen unter „Nicht löschen“. Die Dateien liegen auch nicht im Repo (BaseAssets). Erst mit dem Fallschirm zusammen.
- Nr. 5, 6 und 8: erledigt. Dateien `SAVE_C4DA4D…`, `SAVE_F01EF…`, `SAVE_67278F…`, `SAVE_D1505…` („Welt 4“), `SAVE_48BE70…` („Welt 6“, darin landeten die Händler-Proben), `SAVE_C59170…` („My New Save 849422“) liegen jetzt in `H:/ASH/Saved/qa/loesch_sicherung_0811/entfernt`; die Einträge dazu und „Welt 3“ sind aus `SAVE_LocalData` entfernt, ausgewählt ist „Testwelt“ (`DefaultServerSave`). Vollständige Sicherung vorher: `H:/ASH/Saved/qa/loesch_sicherung_0811`.
- Nr. 7 (`Ash_Coins`): kommt mit dem Umbau auf Kupfer, Silber, Gold.
