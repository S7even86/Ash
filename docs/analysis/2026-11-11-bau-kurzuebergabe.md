# Kurzübergabe Bau (11.11. nachts) – nur diese Datei und CLAUDE.md lesen

## 1 Werkzeuge (Git Bash, Pfade mit `/`)
- Engine-Python: `"G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" -I <datei>` (nie `python` ohne Pfad, hängt).
- Vor jedem Editor-Skript: `bash G:/Game/Tools/hm_frei.sh` (0 = kein Play). Skript im Editor: `bash G:/Game/Tools/hm_ue.sh "G:/Game/Tools/<skript>.py <abschnitt>" 300 3`.
- Bau-Abschnitte: `hm_menue.py <abschnitt>` (lädt per exec `hm_chars`, `hm_aussehen`, `hm_editor2`: `ed_vars|ed_pick|ed_chars|ed_main`, `chars_*`, `speichere <Name>`), `hm_anschluss.py` (`as_*`, über hm_menue), `hm_lagerfigur.py bauen` (AC_AshFigur.KoerperSichern), `hm_lobby.py lb_*` und `hm_lager.py` (Karte, nur mit Karten-Regel), `hm_editor.py anlegen|namen|karte`.
- Play: Plan `H:/ASH/Saved/qa/hm/plan.json` schreiben (Schritte im Kopf von `Tools/hm_play.py`, u. a. `pods`, `seite`, `shot`, `optionen`, `schalter`), dann `bash Tools/hm_play.sh 240 80 60` (legt `ash_pie.lock` an, Spielstände beiseite und zurück; `SAVE_LocalData.sav: FAILED` ist bekannt). Mindestens 40 s zwischen Läufen.
- MCP ohne Claude-Anbindung: `export MSYS_NO_PATHCONV=1; node Tools/speicher_umbau/mcp_call.mjs editor_toolset.toolsets.blueprint.BlueprintTools read_graph_dsl '{"graph":{"refPath":"/Game/...BP.BP:Funktion"}}'` (`MCP_MAX=9000` für lange Ausgabe).
- Normalspiel-Probe: `Tools/speicher_umbau/normalspiel.py` (über `lauf1.sh`, `FULL=1`), Schalter aus 4/4, an 5/5.
- Karten-Sperre: `Tools/speicher_umbau/karten_sperre.py` (`lade`) und in `hm_play.py`: ungespeicherte Karte = Abbruch, geladene Karte nie neu laden.

## 2 Zehn Fallen
1. `read_graph_dsl` markiert Pakete ungespeichert (auch BP_LobbyPod, AC_AshFigur): Lese-Markierungen nie speichern.
2. Fertige DSL nie lesen und zurückschreiben: immer aus dem Generator neu schreiben (`bt_dsl.write_fn`, Fehler nur im Log/Ausnahme).
3. Aufruf auf eine fehlende Funktion/Knotenname lässt die ganze Funktion leer: Inhalt prüfen (`muss=`), Knotennamen mit `find_node_types` suchen.
4. Reihenfolge: erst Platzhalter-Funktionen anlegen (`ensure_fn`), wenn sich zwei Blueprints gegenseitig rufen.
5. Test muss das Spiel abbilden: Lager-Plätze brauchen `Load Pod` + `Load Player Data` + `Apply Customization` (sonst gebückte Figuren).
6. Kompilieren eines BP mit Instanzen auf `L_AshLobby` (AC_AshFigur) macht die Karte ungespeichert; vor Karten-Arbeit `get_dirty_map_packages()`.
7. `RenderOpacity 0` lässt Rundkasten-Ränder stehen, `Hidden`/`Collapsed` stoppt den Tick der Seite: Seite per `SetRenderTranslation` aus dem Bild schieben.
8. Lager zählt jeden `BP_LobbyPod` (auch Kinder) als Platz: Editor-Figur nur zur Laufzeit erzeugen und danach zerstören.
9. Kameras/Marke der Karte werden über Anzeigenamen gefunden (`Kamera_Editor_Ganz`, `Kamera_Editor_Gesicht`, `Marke_Editor_Platz`), Rückfall alte Objektnamen; fehlt einer, steht „Aussehen: Akteur … nicht auf der Karte gefunden“ im Ash.log. Neu schreiben: `hm_menue.py ed_lager`.
10. Heredocs mit Umlauten/Pfaden brechen: Schrägstriche, Write-Werkzeug, Python mit `-I -`; Ash.log-Zeit UTC, Ortszeit +1 h.

## 3 Stand
- Fertig: Lager-Figuren aufrecht (H:\ASH `1dd8725`, G:\Game `ed9b291ef`); Aufgabe 8 Aussehen am Editor-Platz mit `BP_AshEditorFigur`, Zugänge Characters, Lager, erster Start (H:\ASH `3217008`, G:\Game `e73517c11`); Handtest 28–34, Pläne, STAND (G:\Game, Commit „Hauptmenü Nachtrag 11“).
- Nacht 11.11. (H:\ASH `d420636`): Lager-Kästchen folgen der Belegung (Invite nur frei, Player Info nur belegt, `FensterLager`, Bilder `ed5_lager_*`); Editor-Platz über Anzeigenamen (`hm_editor2.py`, Abschnitt `ed_lager`).
- Charaktername im Spiel: NICHT gebaut. Der Paket-Aufruf `BFL_OnlineSystem.GetPlayerName` steht nur in `BPC_PlayerComponent.SetData` (Wert wird in die replizierte Variable PlayerName gespeichert, Zeitpunkt vor der Figur) und im Namensfeld (`HmNameSetzen`); in Widgets ist „PlayerName“ meist eine Variable. `BPC_AshWeltDaten` nutzt `PlayerState.GetPlayerName` und macht daraus einen Speicher-Schlüssel (`AnzeigeNameW`). Lösung braucht Ansatz an den Lese-Stellen der Variable PlayerName (viele Paket-Widgets), noch nicht belegt.
- Aussehen-Fenster 12.11.: Spielerdaten aus CHAR-Datei + Standard-Code gebaut (H:ASH `42db756`, G:Game `2c74baafc`), Play-Beleg `ed6_*` offen (Karte L_AshTests ungespeichert), Nachtrag 12.
- Offen: Größen-Regel übrige Menüs mit Bild vorher/nachher und Pausenmenü-Bild; Testkarte `L_AshTests` (Schild Speichern, Kiste) und `ash_fenster_pruefung.py` 52/52; `hm_pruefung.py aussehen`; Invite-Kästchen kehren nach dem Aussehen-Fenster im Lager an belegten Plätzen zurück (`FensterLager(true)`); Schalter `AshCharakterDateiAn` bleibt aus bis nach dem Handtest; Dekorieren der Lobby macht S7even.

## 4 Belegbilder (`H:/ASH/Saved/qa/hm/`)
`lager_vier_aufrecht_1920.png` (Figuren), `ed1_*` (Characters → Appearance: ganz, Gesicht, geändert, zurück), `ed2_*` (New Character), `ed3_*` (erster Start), `ed4_*` (Lager → Appearance, zurück), ältere `lager_*`, `lobby_*`, `characters_*`.
