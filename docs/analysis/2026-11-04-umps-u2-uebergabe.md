# Übergabe: Kapitel U2 „Aufräumen und übernehmen“ (UMPS-Umzug)

Datum: 2026-11-04 · Bezug: [Entscheidung 0011](../decisions/0011-umps-als-grundlage.md) (endgültig), [Entwurf Umzug](../superpowers/specs/2026-11-04-umps-umzug-design.md), [Bericht U1](2026-11-04-umps-u1-bericht.md)

## Worum es geht
UMPS wird zum Ash-Kern. Jedes UMPS-Teil bekommt **ein** Urteil (behalten, umbauen, raus), dann wird gelöscht, was raus ist. Was bleibt, zieht in Ash-Ordner mit Ash-Namen. Am Ende steht eine neue Testkarte als Gerüst. Schätzung 2–3 Tage.

## Stand
- Projekt `H:\ASH\Ash.uproject` (UE 5.8), Git **`s7games/Ash`** (privat), Autor „S7 Games“. Push ohne Eingabe (Token in `credential.helper store`, nur für H:\ASH). G:\Game und `gh` bleiben auf S7even86.
- Nicht im Git: `Dreamrise_UMSE/Assets|Demo|Animations|Audio`, `MetaHumans`, `Vendor`. Siehe `H:\ASH\WIEDERHERSTELLEN.md`, Sicherung House Forge `H:\ASH_Sicherung\Vendor`. **Vor dem Löschen in diesen Ordnern gibt es kein Zurück außer ZIP und Sicherung.**
- Aus U1 im Spiel: Timber Wall (`/Game/Ash/Buildings/Wood/Wall`), Gegenstand `Ash_Build_Wall` in `DT_ItemData`, Rezept in `DT_Crafting_Workbench`, Rückgabe beim Abriss (`AshRefund` in `BP_Holdable_BuildingPlan`, Tag = Gegenstands-ID), `W_WelcomeInfo` schließt sofort.
- Ordnung (S7even): Platzierbares unter `/Game/Ash/Buildings/` (`Wood`/`Stone`/`Thatch` mit Unterordner je Form, Stationen unter `CraftingStations/<Station>/`), Fremdpakete unter `/Game/Vendor/`, Content-Wurzel so leer wie möglich.
- Bewegung: UMPS ohne Motion Matching (State Machines in `ABP_Human`).

## Was der nächste Chat zuerst tut
1. **Liste aller UMPS-Teile** (Blueprints, Komponenten, Widgets, Karten, Plugins) mit Vorschlag behalten / umbauen / raus. Grundlage: Tabelle „Erste Ideen“ im Entwurf. Als Artifact-Seite mit Urteils-Knöpfen, S7even entscheidet.
2. **Nahkampf vergleichen** (offene Frage 1 im Entwurf): UMPS-Schwert gegen Ash-Kombos und Kamerastoß. Nur ansehen, Ergebnis in die Liste.
3. **Löschen** nach Urteil, gesammelt am Schluss mit Auflistung, nur mit Ja von S7even. Vorher Verweise prüfen (Asset-Registry).
4. **Umziehen und umbenennen** im Editor (verschieben im Editor passt die Verweise an), danach Weiterleitungen aufräumen. Keine Namen mit UMPS, Dreamrise, UMSE, UMSP (auch `UMSEDialogueEditor`, `BP_GameInstance_UMSP`, `UMSE_ClimbingIntegration`).
5. **Neue Testkarte** als Gerüst (Plätze, Schilder blau, Prüfpunkte wie `L_AshTests_V2`), Timber Wall bekommt den ersten Platz.
6. Commit und Push in `s7games/Ash`, Bericht nach `docs/analysis/`, Handtest-Seite, STAND.

## Regeln
- Editor-Zugang: MCP Port 8000, Python-Fernsteuerung (`G:/Game/Tools/ue_remote.py`, Engine-Python). Blueprint-Werkzeuge gehen auch aus Python (`from editor_toolset.toolsets.blueprint import BlueprintTools`).
- Editor nie hart beenden, nie `reload_packages`. Beenden über File → Exit + „Don't Save“ (S7even klickt). Neuen Editor erst starten, wenn der alte ganz zu ist (sonst ist Port 8000 belegt).
- Fallen aus U1 (Bericht, Abschnitt Gelernt): `DT_ItemData` nur per CSV mit angeführten Enum-Listen und Vergleich gegen den Plattenstand, JSON verliert `Name`. Fertige UMPS-Teile haben das Modell als Wurzel. Kollision von UMPS-Teilen übernehmen (BodyInstance). Spieler starten an zufälligen PlayerStarts. UMPS speichert automatisch.
- Alle Regeln aus `G:\Game\CLAUDE.md` gelten (Deutsch, eine Frage pro Runde, chirurgisch, Testkarte mitziehen).

## Offene Fragen an S7even
1. Welche UMPS-Teile umbauen, welche raus (Urteil in Schritt 1)?
2. Bleibt der Cupboard als Bedingung fürs Abreißen (passt zu „Fahne zum Bauen“)?

## Aus STAND übernommen (09.11.2026)

- **Kapitel U1 Probe fertig (04.11., H:\ASH), [Handtest](https://claude.ai/artifact/AxkeS1nLCqGLhC75Cmq6kr) bestanden (9 von 9, nach drei Runden):** Timber Wall (House-Forge-Modell) als Gegenstand an der UMPS-Werkbank, Setzen mit UMPS-Vorschau und Einrasten bei Server und Client, Abriss gibt die Wand zurück, Speichern und Laden automatisch, Willkommens-Seite beim Play-Start weg, House Forge unter `/Game/Vendor/HouseForge_01`. Rund 4 Stunden mit Tests. **Entscheidung 0011 ist damit endgültig.** Nächstes: U2 im eigenen Chat, [Übergabe U2](analysis/2026-11-04-umps-u2-uebergabe.md). [Bericht](analysis/2026-11-04-umps-u1-bericht.md). Test-Helfer zurückgebaut (S7even), Test-Spielstand mit den Test-Wänden als `Saved/SaveGames/DefaultServerSave.sav.u1test_beiseite` umbenannt, UMPS startet mit leerer Welt. **Studio „S7 Games“** (04.11.): H:\ASH liegt jetzt im eigenen Git `s7games/Ash` (privat), große, wiederherstellbare Ordner stehen nicht darin (`H:\ASH\WIEDERHERSTELLEN.md`, House-Forge-Sicherung `H:\ASH_Sicherung\Vendor`).
