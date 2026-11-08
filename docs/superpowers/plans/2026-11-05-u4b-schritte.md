# Plan: U4b „Menüs“, Schritte bis zum Handtest

Datum: 2026-11-05 (Nachtmodus, ohne Editor vorbereitet, in H:\ASH nur Dateilisten, Namen aus `.uasset`-Dateien und `git show` gelesen) · Bezug: [U4-Plan](2026-11-05-u4-fenster.md), Abschnitt „Aus U2 nach U4 geschoben“, [U4a-Schritte](2026-11-05-u4a-schritte.md), [Ash-Bilder und Funk](2026-11-05-ash-ladebilder-funk.md), Vorgabe [Fenster und Menüs](../../proposals/2026-10-06-interface-vorgabe-fenster.md) §4, §9, §15–18, Zuordnung [`Tools/ash_tables/u4b_menues.csv`](../../../Tools/ash_tables/u4b_menues.csv)

## Ziel
Diese Teile bekommen in H:\ASH den Ash-Aufbau und Ash-Stil:
- Hauptmenü, Spielstände (Weiterspielen, Laden), Pause, Einstellungen und Koop
- Ladebildschirm, große Karte, Händler und die Kostenzeile am Hammer

Kein sichtbarer Text, kein Bild und kein Kartenname trägt danach noch UMPS oder Dreamrise. Die Logik der Lobby und der Sitzungen bleibt bei UMPS und Advanced Sessions. Am Ende steht ein Handtest mit zwei Spielern: Start, Eröffnen, Beitreten, Pause, Speichern und Laden.

## Voraussetzungen
- U4a ist fertig und im Handtest bestanden. U4b nutzt den Stil, den Rahmen und die Bausteine aus U4a Schritt 1 und 3.
- Frage 6 (Hülle oder neue Klassen) ist beantwortet. Sie gilt hier genauso: Bei Weg A bleiben `W_LobbyMenu`, `W_PauseMenu`, `W_Options`, `W_SaveSelector`, `W_Bigmap` und `W_Shop` als Hülle stehen.
- Fragen 7 und 8 sind beantwortet (unten).
- Editor auf Englisch, MCP auf Port 8000. Vor jedem Skript prüfen, ob Play läuft, beim Beenden das Fenster „Save Content“ prüfen.

### Was U3 heute Nacht in H:\ASH schon erledigt hat
| Commit | Inhalt | Folge für U4b |
|---|---|---|
| eaffe8c | Ash-Ladebilder Wald, Archiv, Gebirge im Plugin, Tipp-Titel geleert. Menü-Siegel `T_AshMenuLogo`. UMPS-Texte und -Links in 7 Fenstern geleert (`W_LobbyMenu`, `W_PauseMenu`, `W_Credits` u. a.). Funk beim Beitritt aus. | Bilder und Siegel liegen schon in `/Game/Ash/UI/Menus/`. U4b baut nur den Aufbau, die leeren Stellen werden Ash-Text. |
| 623b49d | Pause: Link dreamrise.ai geleert, Knoten bleibt | Den leeren `LaunchURL`-Knoten in Schritt 5 entfernen |
| 1875013 | `ServerDefaultMap` auf `L_AshTests`, `L_Redirector` bleibt Startkarte | Startkarte und Umbenennen in Schritt 2 |
| 6ebe5dc | Spielstand-Fenster bietet `L_AshTests`, Lobby-Tutorial und PlayDemo öffnen `L_AshTests`, Prüfung im Controller | Die Kartenwahl zeigt schon die Ash-Welt. Schritt 4 baut nur das Fenster. |

### Die Zuordnung (`u4b_menues.csv`, 19 Zeilen)
Spalten: `bereich`, `ash_widget`, `vorgabe`, `schritt`, `ersetzt_umps`, `umps_quelle`, `umps_karte`, `stand_u3_nacht`, `hinweis`. Je Bereich eine Zeile, dazu Karten und ausgeblendete UMPS-Fenster.

## Aufgaben

### Schritt 1: Ablesen (Editor, nur lesen, etwa 30 Minuten)
- Schritte: `BT.read_graph_dsl` auf `BP_LobbyController`, `BPC_LobbyComponent`, `W_LobbyMenu`, `W_PauseMenu`, `W_Options`, `W_SaveSelector`, `W_Bigmap`, `W_Shop` und `BP_PlayerController`. Danach nichts speichern.
- Festhalten:
  - wie das Menü eine Welt eröffnet, lädt und beitritt (Aufrufe von Advanced Sessions)
  - wo die Einstellungen gespeichert werden
  - welche Felder der Spielstand für „Tag, Uhrzeit, Ort“ hergibt
  - wer `OpenLevel` mit welchem Namen ruft
- Prüfung: Ergebnis als Abschnitt „Menüs“ in `docs/reference/umps-fenster-anbindung.md` (aus U4a Schritt 2), CSV nachziehen.
- Commit: G:\Game.

### Schritt 2: Karten und Namen (nach Frage 7)
- Schritte:
  - `L_Redirector` → `L_AshStart`, `L_Lobby` → `L_AshLobby`, umbenannt mit `rename_asset`, das Weiterleitungen anlegt.
  - Danach die Kartennamen, die als Text in Blueprints stehen, einzeln ersetzen. Die Liste steht unten bei „Kartennamen als Text“.
  - `GameDefaultMap` und `ServerDefaultMap` in `DefaultEngine.ini` nachziehen.
  - Weiterleitungen am Ende mit „Fix Up Redirectors“ auflösen.
- Prüfung:
  - Ein neuer Start landet im Ash-Menü.
  - Eröffnen führt nach `L_AshTests`, Beitreten beim Gast ebenso.
  - Im Log steht kein „Failed to load map“.
  - Die Byte-Suche nach `L_Redirector`, `L_Lobby`, `L_Showcase` und `L_Demo` findet nur noch Weiterleitungen.
- Commit: `s7games/Ash`.

### Schritt 3: Hauptmenü (§15)
- **Bestätigt S7even 05.11. abends** (Seite „Ash Hauptmenü“ https://claude.ai/artifact/LFozriuQ7THvZzZXvF8Mr8, Fassung „Altes Ash, nur übertragen“): das Oktober-Menü unverändert. Die Figur im Pod entfällt im Hauptmenü; Gruppe sammeln und READY kommen als Lobby „Lager vor dem Aufbruch“ nach „Start“ (Schritt 7, S7even 05.11.); Lobby-Karte, `BP_LobbyController`, `BPC_LobbyComponent` und die Steam-Sitzung (H:\ASH 97c3254) bleiben, `W_LobbyMenu` wird als Hülle mit dem Ash-Menü gefüllt (Weg A). Koop über Steam-Einladung und „Koop beitreten“.
- **Einstiege für das Ash-Menü** (Roadmap-Chat 05.11., H:\ASH 97c3254):
  - Sitzung anlegen: `BP_LobbyController`, Ereignis `AshSteamSitzung` (nur mit Autorität: DestroySession → CreateAdvancedSession, 4 Plätze, Lobbys, Einladungen); läuft heute aus BeginPlay, das Menü kann es selbst rufen.
  - Welt eröffnen: `BPC_LobbyComponent` `StartHostCountdown(Level, Countdown Time)` bzw. `HostGame(Level, Delay)` → `servertravel <Level>?listen` (heute `L_AshWorld`).
  - Beitreten per Einladung: automatisch in `BP_AshGameInstance` (`OnSessionInviteAccepted` → JoinSession); mit Suchergebnis: `BPC_LobbyComponent` `JointoSession(Session to Join)`.
  - Steam-Einladung öffnen: `ShowInviteUI(GetPlayerController 0)` wie in `W_InvitePlusButton`.
  - Fehlt: Sitzungen suchen (`FindSessionsAdvanced`) für „Koop beitreten“ ohne Einladung – Aufgabe von U4b.
- Schritte:
  - Band links mit Siegel `T_AshMenuLogo`, „ASH“ in Oswald und der Liste Weiterspielen, Neues Spiel, Laden, Koop beitreten, Einstellungen, Beenden.
  - Szene rechts mit dem Siegel-Bild und langsamer Drift.
  - Version unten links.
  - Die Figur im Menü (`BP_LobbyPod`, `W_Customization*`) wird ausgeblendet. Charakter-Erstellung kommt in U5.
  - `W_Credits` bekommt die Ash-Credits mit den Lizenzen aus `lager-lizenzen.md`.
- Prüfung: Maus und Tastatur (↑↓ Enter), Esc fragt nach. Jeder Eintrag führt richtig weiter.
- Commit: `s7games/Ash`.

### Schritt 4: Spielstände (Weiterspielen, Laden)
- **Aufbau nach S7even 05.11. abends** (Seite „Ash Spielstände“ https://claude.ai/artifact/1kfBHWPP75A1xskvsgUsJb, Fassung „Liste und großes Bild“): Vollbild wie die Einstellungen, oben Reiter Laden · Speichern (Q/E, Speichern nur Host). Links (50 %) die Stände untereinander mit Welt, „Tag · Uhrzeit · Ort“ und Herkunft rechts (Autospeichern grau, Bettrolle / Dorf / Bett gold), gewählter Stand Goldrahmen. Rechts (38 %) großes Bild vom Ort, Welt, Zeile, dann Gespeichert, Spielzeit, Gruppe, Figur, Version; Knöpfe Löschen (Entf, Rückfrage) · Zurück (Esc) · Laden (Enter).
- Schritte:
  - Lade-Fenster mit den Plätzen aus `W_SaveSelector`. Je Platz Bild (Ash-Key-Art, schon in eaffe8c), Name und die Zeile „Tag · Uhrzeit · Ort“ aus dem Spielstand (Felder aus Schritt 1).
  - „Weiterspielen“ nimmt den neuesten Platz.
  - Speichern geht nur als Host.
- Prüfung: Speichern, Hauptmenü, Weiterspielen, und der Stand ist gleich. Ein zweiter Platz lässt sich laden. Der Gast sieht kein Speichern.
- Commit: `s7games/Ash`.

### Schritt 5: Pause (§16)
- **Bestätigt S7even 05.11. abends** (Seite „Ash Pause“ https://claude.ai/artifact/Wz1CheqQzksvSsidhzxPxz, Fassung „Altes Ash, aufgeräumt“): Band links mit Weiter · Tagebuch · Karte · Fertigkeiten und Berufe · Einstellungen · Speichern (Grund klein darunter) · Laden · Hauptmenü · Beenden, Fenster-Tasten klein an ihren Einträgen (Esc, J, M, K); unten im Band die Gruppe „2 von 4“ mit Host-Zeichen, Zustand und kleiner Lebenslinie, freie Plätze „Freund einladen“, Knopf Freunde einladen (Tab, `ShowInviteUI`); oben rechts „Spiel läuft weiter“.
- Schritte:
  - Band wie §15 ohne Siegel-Ring, mit der Liste Weiter, Tagebuch, Karte, Fertigkeiten, Einstellungen, Speichern (nur Host), Hauptmenü und Beenden.
  - Unten im Band die Gruppe aus `GameState.PlayerArray`, einladen über das Steam-Overlay.
  - Chip „Spiel läuft weiter“.
  - Den leeren `LaunchURL`-Knoten aus 623b49d entfernen.
  - **S7even 08.11.:** „Change Viewport“ (Paket-Eintrag) fällt weg. Neu ein Eintrag **Hilfe**: ein Tutorial zum Durchklicken über viele Bereiche, schön sortiert (S7even 08.11.), z. B. Bewegung, Kampf, Fenster und Tasten, Herstellen, Bauen, Reparieren, Händler, Koop. Je Bereich Seiten mit Bild und kurzem Text, vor/zurück. Rucksack-Seite mit der Tastenliste aus dem QA-Handtest (Doppelklick/Enter benutzen, Rechtsklick Menü, Shift+Klick übertragen, Shift/Alt+Ziehen teilen, G, Shift+G, Del, F, T, Q/E, Esc; S7even 08.11.).
- Prüfung: Esc öffnet und schließt. Beim Host fragt „Hauptmenü“ nach und sagt, dass die Welt für alle endet. Der Gast sieht „Speichern“ gedimmt. Zwei Fenster.
- Commit: `s7games/Ash`.

### Schritt 6: Einstellungen (§17)
- **Aufbau nach S7even 05.11. abends** (Seite „Ash Einstellungen“ https://claude.ai/artifact/7kJppMANEFs16zVjqrGtuC, Fassung „Vollbild wie die Spiel-Fenster“): kein Kasten über dem Siegelbild, sondern ein ganzes Fenster wie Inventar und Herstellen über abgedunkeltem Hintergrund. Oben die sechs Reiter wie der Fenster-Ring (Q/E), links (52 %) die Zeilen in Gruppen mit ‹ Wert › und Schiebern (Goldraute), rechts (36 %) Erklärung mit **Vorschaubild** der gewählten Einstellung und die Knöpfe Standardwerte (F) · Zurück (Esc). Neue Zeile „Lebensanzeige“ (Rauten bei Bedarf · immer, HUD-Vorgabe §1a). Gleich im Hauptmenü und in der Pause.
- Schritte:
  - Reiter Spiel, Anzeige, Grafik, Ton, Steuerung und Barrierefreiheit, Zeilen mit ‹ › und Schiebern, Erklärkasten rechts.
  - Die Ash-Seite „Spiel“ ist neu: HUD-Dichte, Kompass, Zahlen, Sichtfeld Ich-Sicht und Dritte Person, Untertitel, Hinweise, Autospeichern (Host), Sprache (nach Frage 5).
  - Die UMPS-Seiten bekommen die Ash-Zeilen-Optik.
  - Gespeichert wird dort, wo UMPS speichert (Schritt 1). Die Ash-Felder kommen dazu.
  - Dieselbe Seite läuft im Hauptmenü und in der Pause.
- Prüfung: Jede Änderung wirkt sofort und ist nach einem Neustart noch da. F setzt nur die eigene Seite zurück.
- Commit: `s7games/Ash`.

### Schritt 7: Koop beitreten und eröffnen (§18)
- **Aufbau nach S7even 05.11. abends** (Seite „Ash Koop“ https://claude.ai/artifact/RLXtjDgoJUTLRyK1UTJTAC, Runde 2 „Mischung“ und „Lager vor dem Aufbruch“):
  - Ein Bildschirm mit Band links (Siegel, ASH) und zwei gleich hohen Kästen: **Beitreten** mit den Reitern Freunde · Offene Welten · Code (Q/E). Freunde: Steam-Freunde mit Zustand („spielt Ash · Welt · 2 / 4 · Tag 3“, online, offline gedimmt) und Beitreten / Einladen / „voll“, darunter „Einladungen an dich“ mit Annehmen. Offene Welten: Welten ohne Passwort mit Gastgeber, Spielern, Ping, Aktualisieren (R), volle gedimmt (braucht `FindSessionsAdvanced`). Code: Feld „ASH-____-____“ + Beitreten.
  - **Eröffnen** daneben: Weltname, Spielstand, Spieler 2–4, Nur Freunde, Passwort, Tageslänge 30 · 60 · 90 min; Knöpfe Zurück (Esc) · Freunde einladen (Tab, Steam-Fenster `ShowInviteUI`) · Start (Enter).
  - **Danach „Lager vor dem Aufbruch“** (Lobby zum gemeinsamen Starten, S7even 05.11.): auf der Lobby-Karte bis zu vier Figuren der Gruppe nebeneinander mit Name und „Bereit“ (R), freie Plätze „Freund einladen“; Band-Liste Aufbrechen (Gastgeber, Countdown aus `StartHostCountdown`) · Bereit · Freunde einladen · Welt-Einstellungen · Zurück. Wer später kommt, tritt der laufenden Welt bei. Das ist die UMPS-Lobby (READY, Countdown) im Ash-Aussehen; die Figur im Hauptmenü bleibt weg.
- Schritte:
  - „Eigene Welt eröffnen“ und „Beitreten“ mit der Liste der Freunde und Sitzungen. Grundlage sind die Aufrufe von Advanced Sessions aus Schritt 1, die Logik bleibt unverändert.
  - Funk beim Beitritt (eaffe8c) und Fallschirm-Landung (Nachtrag) bleiben aus.
- Prüfung: Zwei Rechner oder zwei Fenster:
  - Host eröffnet, Gast tritt bei, beide stehen in `L_AshTests`.
  - Der Gast verlässt das Spiel und tritt neu bei.
  - Der Host lädt einen Spielstand, der Gast bleibt verbunden oder bekommt den Hinweis.
- Commit: `s7games/Ash`.

### Schritt 8: Ladebildschirm (Frage 8 beantwortet: Plugin bleibt)
- **Aufbau nach S7even 05.11. abends** (Seite „Ash Ladebildschirm“ https://claude.ai/artifact/T1QkGbkH4zYeL6drmZvm6i, Fassung „Bild voll, Tipp unten“): Ladebild über den ganzen Schirm, unten dunkler Verlauf mit dem Tipp mittig in Source Sans, statt des gelben „Loading“ dreht sich klein das Ash-Siegel unten rechts (Plugin-Einstellungen, kein eigenes Widget).
- Schritte:
  - Das Plugin `UltimateLoadingScreen` bleibt. Es bekommt nur Ash-Bilder (schon da) und Ash-Tipps in `DefaultGame.ini`.
  - Kein eigener `WBP_AshLoadingScreen`.
  - Übergänge `W_FadeFromBlack` und `W_Black` mit Siegel.
- Prüfung: Jeder Kartenwechsel zeigt Ash-Bild und Ash-Text, nirgends steht UMPS.
- Commit: `s7games/Ash`.

### Schritt 9: Große Karte (§4)
- **Aufbau nach S7even 05.11. abends** (Seite „Ash Karte“ https://claude.ai/artifact/Y9b468n7Dktsm7TKHLA3jm, Fassung „Karte groß, Legende mit Häkchen“): Fenster-Ring oben (Karte aktiv), Karte groß links (Pergament, Wappen-Marker, Mitspieler grün mit Namen, Grab, Questziel-Kreis, eigene Marker, Zoom + / − und Rad, Maßstab unten rechts). Rechts (25 %) oben die **Legende mit Häkchen** (Orte, Lager, Mitspieler, Grab, Questziel, Eigene Marker) zum Ein- und Ausblenden, darunter der gewählte Eintrag mit Wappen, Name, Art und Entfernung, Kurztext, drei Kurzinfos und den Knöpfen Ziel setzen (F) · Marker setzen (Leertaste). Keine Liste mehr (ersetzt Fassung 2 links). Schnellleiste unten wie in allen Fenstern, Esc zurück.
- Schritte:
  - Pergament-Stil, Marker aus `BPC_MissionComponent` (`Add Bigmap Marker`, `Add Custom Marker`).
  - Mitspieler grün, Grab als letzter Tod, Legende mit Häkchen, Leertaste setzt einen Marker, M schließt.
  - Die Minikarte bleibt aus.
- Prüfung: Eigene Lage und Mitspieler stimmen bei Host und Gast. Ein eigener Marker bleibt nach dem Laden.
- Commit: `s7games/Ash`.

### Schritt 10: Händler (§9)
- **Aufbau nach S7even 05.11. abends** (Seite „Ash Händler“ https://claude.ai/artifact/UtcL68hcuMbCMFaU5Y1y4n, Fassung „Handeln mit Korb“): Kopf mit Händlername und „<Ort> · kauft und verkauft“, kein Ring. Drei Kästen gleich hoch: links Rucksack (Verkaufspreis im Fach, Gewicht und eigene Münzen), Mitte Angebot (Kaufpreis im Fach, Münzen des Händlers), rechts (22 %) der **Korb**: Posten mit kaufen (rot, − Münzen) und verkaufen (grün, + Münzen), Summe, „Deine Münzen danach“, Knöpfe Handel abschließen (Enter) · Leeren (Entf). Klick oder Ziehen legt einen Gegenstand in den Korb. Gleiche Fachgröße, Schnellleiste unten, Esc zurück.
  - Technik: Der Korb ist nur Client-Liste; „Handel abschließen“ ruft je Posten `SERVER Purchase Item` bzw. `SERVER Sell Item` nacheinander und prüft vorher Münzen und Platz. Schlägt ein Posten fehl, bleibt er im Korb mit einer Zeile Grund.
- Schritte:
  - Links das eigene Raster mit 5 Spalten, rechts der Händler mit Münzen und Namen.
  - Kaufen über `SERVER Purchase Item`, verkaufen über `SERVER Sell Item`, Ereignis `CLIENT Update Shop Widget`.
  - Ash-Münze statt „$“, Stapel über den Schieber „Wie viele?“.
  - Die Waren kommen aus `DT_ShopList`, schon mit Ash-Namen aus U3a.
- Prüfung: Kaufen und Verkaufen bei Host und Gast, die Münzen stimmen, nichts verdoppelt sich.
- Commit: `s7games/Ash`.

### Schritt 11: Kostenzeile und Lebensbalken am Hammer
- **08.11. (S7even): gehört nicht mehr zu U4b, wird im Bauen-Kapitel gemacht.** Dort zuerst klären, ob mit dem Hammer oder über die Bauteile als Gegenstände gebaut wird.
- **Aufbau nach S7even 05.11. abends** (Seite „Ash Bauanzeige“ https://claude.ai/artifact/AxPqGTQwZMEgNPtC7dQjzc):
  - **Beim Setzen** (Fassung „Stapel wie im alten Ash“): Kasten über der Schnellleiste mit Name und „noch n im Stapel“, Tasten LMT Setzen · R Drehen · Esc Abbrechen, fehlt die Fahne: rote Zeile „Hier fehlt deine Fahne · im Umkreis von 30 m einer Fahne bauen“. Keine Rohstoffkosten beim Setzen (Bauteile sind Gegenstände, U3b-Vorgabe).
  - **Beim Anschauen** (Fassung „Kasten mit Leben“): neben dem Zielpunkt Kasten mit Name, Material · Stufe, Lebensbalken mit Zahl, darunter R Reparieren (Kosten), E Aufwerten (Kosten), X Abbauen (Rückgabe).
- Schritte: `W_BuildingResources` und `W_BuildingInfo` im Ash-Stil zeigen die Kosten beim Setzen und das Leben des Bauteils beim Anschauen (Urteile b_kosten und b_leben). Das geht erst, wenn U3b fertig ist.
- Prüfung: Ein Stroh-, ein Holz- und ein Steinteil zeigen die richtigen Kosten und das richtige Leben.
- Commit: `s7games/Ash`.

### Schritt 12: Aufräumen und Löschwünsche
- Schritte: Liste für die Freigabe am Schluss, jede Datei vorher mit `git ls-files` geprüft:
  - `W_Watermark`, `W_Promo`, `W_WelcomeInfo`
  - `W_Tutorial` samt den 39 `T_Demo_*`, wenn nichts anderes sie nutzt
  - `L_Demo` und `L_Showcase`
  - die UMPS-Schriften
  - `T_UMSELogo` und `T_Dreamriselogo`
  - die Fallschirm-Teile (Nachtrag Ash-Bilder)
- Prüfung: Nach Löschen und Neustart keine Kompilierfehler. Die Byte-Suche nach „UMSE“, „Dreamrise“ und „dreamrise“ findet in sichtbaren Texten nichts mehr.
- Commit: `s7games/Ash`, erst nach dem Ja von S7even.

### Schritt 13: Testkarte und Handtest
- Schritte:
  - Auf `L_AshTests` einen Platz 7 „Trade“ mit Händler und Kiste voll Ware zum Verkaufen, dazu Platz 8 „Map“ mit Schild und zwei Marker-Orten.
  - Die übrigen Menüs brauchen keinen Platz. Sie werden über Start, Esc und M geprüft.
  - Handtest-Seite als Artifact mit Urteils-Knöpfen, Ablauf in fester Reihenfolge: Start → Hauptmenü → Einstellungen → Eröffnen → Gast tritt bei → Pause → Speichern → Hauptmenü → Weiterspielen → Karte → Händler → Bauen mit Kostenzeile.
- Prüfung: Handtest mit zwei Spielern bestanden.
- Commit: `s7games/Ash`, Handtest-Liste in G:\Game.

## Abschluss
- Bericht nach `docs/analysis/`, Zeile in `docs/STAND.md`, Kapitel-Stand in `docs/ROADMAP.md`, Push `s7games/Ash` (LFS vorher prüfen).
- Schätzung: 2–3 Tage wie im U4-Plan. Schritt 11 hängt an U3b, Schritt 7 an einem zweiten Rechner für den echten Steam-Test.

## Kartennamen als Text (Byte-Suche 05.11. nachts)
Gesucht wurde nach `L_Lobby`, `L_Redirector`, `L_Showcase`, `L_Demo` und `L_AshTests` als eigenes Wort, in allen `.uasset` und den ini-Dateien. Karten (`.umap`) wurden nicht durchsucht.

| Datei | nennt |
|---|---|
| `Ash/Core/BP_PlayerController` | L_AshTests, L_Demo, L_Redirector |
| `Ash/Core/Libraries/BFL_Ash` | L_Demo, L_Showcase |
| `Ash/Core/Libraries/BFL_Shortcuts` | L_Demo |
| `Ash/Core/Structs/S_SaveSelectorData` | L_Showcase (Standardwert) |
| `Ash/UI/W_LevelChooser` | L_Showcase |
| `Ash/UI/W_SaveSelector` | L_AshTests, L_Demo, L_Showcase |
| `Ash/UI/W_SaveSelectorItem` | L_Showcase |
| `Ash/UI/Lobby/W_LobbyMenu` | L_AshTests |
| `Config/DefaultEngine.ini` | L_AshTests, L_Redirector |

- `L_Lobby` steht in keinem Blueprint als Text. Den Namen öffnet laut 1875013 die Karte `L_Redirector` selbst. In Schritt 2 also `L_Redirector.umap` im Editor ansehen (Level-Blueprint).
- Die alten Namen `L_Demo` und `L_Showcase` stehen noch in 7 Dateien. 6ebe5dc hat nur die sichtbaren Wege umgestellt. Schritt 2 ersetzt den Rest, bevor die Demokarten in Schritt 12 auf die Löschliste kommen.

## Neue Fragen für den Morgen
7. **Startkarte und Menü-Szene:** UMPS startet über `L_Redirector` in die Lobby-Karte `L_Lobby` mit 3D-Figur (`BP_LobbyPod`). Die Ash-Vorgabe §15 hat ein Band links und ein Standbild rechts.
   - Vorschlag: **`L_Lobby` wird zu `L_AshLobby` und bleibt die Menükarte**, weil dort die Sitzungs-Logik hängt. Die 3D-Figur wird ausgeblendet, das Siegel-Bild liegt als Ebene davor. `L_Redirector` wird zu `L_AshStart`. Eine eigene neue Menükarte würde die Sitzungs-Logik zerreißen.
   - **Antwort S7even (06.11.): Ja, so machen. Alles nach und nach auf Ash umstellen.**
8. **Ladebildschirm: Plugin behalten oder eigener?** S7even hat gesagt: „alles ersetzen, was nicht unseren Namen trägt“. Das Plugin `UltimateLoadingScreen` zeigt seit eaffe8c schon Ash-Bilder und keinen UMPS-Text mehr.
   - Vorschlag: **eigener Ladebildschirm `WBP_AshLoadingScreen`** über `PreLoadMap`, das Plugin wird danach abgeschaltet und gelöscht. Das sind etwa 2 Stunden mehr, dafür gibt es keinen fremden Namen und ein Plugin weniger, das bei Engine-Updates brechen kann.
   - **Antwort S7even (05.11.): Das Plugin bleibt, es wird kein eigener Ladebildschirm gebaut.**
