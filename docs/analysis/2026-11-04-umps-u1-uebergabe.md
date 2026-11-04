# Übergabe: Kapitel U1 „Probe“ für den Umzug auf UMPS

Datum: 2026-11-04 · Bezug: [Entscheidung 0011](../decisions/0011-umps-als-grundlage.md), [Entwurf Umzug](../superpowers/specs/2026-11-04-umps-umzug-design.md)

## Worum es geht
Ash soll auf das gekaufte Paket UMPS (Ultimate Multiplayer Survival Engine, UE 5.8, Inhalt `Dreamrise_UMSE`) umziehen. U1 prüft, ob das ohne Verbiegen geht: **Ein Hausteil läuft einmal ganz durch.** Es wird als UMPS-Gegenstand an der Werkbank hergestellt, liegt in der Schnellleiste, wird mit House-Forge-Modell und Ash-Andockpunkten gesetzt, abgerissen (das Teil kommt zurück), gespeichert und neu geladen. Das alles bei beiden Spielern. Klappt das, wird 0011 endgültig.

## Stand
- Quelle: `C:/Users/s7eve/Downloads/Neuer Ordner/Ok/tamplet/Ultimate Multiplayer Survival Engine 5.8/`, darin die ZIP als sauberes Original und der entpackte Ordner `UltimateMultiplayerSurviv` (8,2 GB Inhalt, rund 4.260 Assets).
- S7even hat UMPS im Editor mit zwei Spielern getestet: alles funktioniert. Der Test über Steam mit einem Freund fehlt.
- Neues Projekt: **`H:\ASH`** mit Projektdatei **`Ash.uproject`** (umbenannt, `ProjectName` in `Config/DefaultGame.ini` nachziehen), Kopie ohne `DerivedDataCache`, `Intermediate` und `Saved`. Vorher prüfen, ob S7even die Kopie schon angelegt hat. Auf H: (schnellste Platte, M.2) waren am 04.11. 219 GB frei, auf G: nur 70 GB.
- Advanced Sessions: Die RAR aus dem Paket enthält nur Quellcode (AdvancedSessions und AdvancedSteamSessions), ohne fertig gebaute Dateien. Deshalb wurde am 04.11. die fertig gebaute 5.8-Fassung aus `G:/Game/Ash/Plugins/AdvancedSessions` nach `H:/ASH/Plugins/AdvancedSessions` kopiert. Die RAR liegt noch daneben. Meldet der Editor, dass AdvancedSteamSessions fehlt, muss dieser Teil gebaut werden, und dafür braucht das Projekt eine C++-Klasse.
- Im Ash-Projekt `G:\Game\Ash` gibt es kein eigenes Plugin außer AdvancedSessions. Die MCP-Verbindung zum Editor (Epic MCP, Blueprint-DSL) muss im neuen Projekt erst eingeschaltet werden, siehe [unreal-mcp-howto] im Gedächtnis.
- **House Forge in Ash** sind Modelle unter `Content/Vendor/HouseForge_01` (Lizenz-Zeile in `reference/lager-lizenzen.md`). Darauf liegen die Ash-Teile: eine Klasse je Form, Andockpunkte, Rezepte, Rückerstattung. Daten in `Tools/ash_tables/DT_BuildingObjects.csv`, `DT_BuildingLists.csv`, `DT_Blueprints.csv`, Plan in `Tools/hausteile_plan.py`, Einrichten mit `Tools/setup_hausteile.py`, Prüfung `Tools/check_hausteile.py`. Diese Ash-Teile laufen bisher auf dem ESRPG-Bausystem.

## Was der nächste Chat zuerst tut
0. **Zuerst [reference/umps-doku.md](../reference/umps-doku.md) lesen** (Auszug aus der Hersteller-Doku). Er beantwortet schon einiges: Ein UMPS-Bauteil ist bereits ein Gegenstand in `DT_ItemData` mit Geist und fertigem Teil, das Einrasten läuft über `BPI_BuildingSystem` mit Teiltypen, Stationen haben je eine eigene Rezept-Tabelle, Animationen kommen aus `ABP_Human`, ohne Hinweis auf Motion Matching. AdvancedSteamSessions liegt bei Bedarf in `E:/Projekte Clean Saves/UMSP/UMSP_SteamPack_V5`.
1. **Ansehen, nichts bauen.** UMPS-Bausystem (`Blueprints/Buildings/Parent`, `Ghost`, `Final`, `S_Building`, `S_BuildSave`), Inventar (`BPC_MasterInventoryComponent`, `S_InventoryItem`, `S_InventoryItemData`, `Data/Inventory`) und Herstellen (`W_Crafting`, `S_Crafting_Recipe`) lesen. Ergebnis in wenigen Sätzen:
   - Wie setzt UMPS ein Bauteil, und wie rastet es ein?
   - Wie hängen Gegenstand und Bauteil zusammen?
   - Wie wird gespeichert?
2. **Kernfrage beantworten:** Nehmen wir für das Setzen die UMPS-Bautechnik (Geist, Einrasten, Speichern) und füttern sie mit einem Gegenstand statt mit dem Baumenü? Oder ziehen die Ash-Andockpunkte samt eigener Setz-Logik um? Empfehlung mit Begründung, dann eine Frage an S7even.
3. **Bewegung prüfen:** Nutzt UMPS Motion Matching wie GASP in Ash? Nur nachsehen und festhalten, nichts ändern.
4. Ein Hausteil bauen: **Holzwand** aus Ash. Modell aus `Vendor/HouseForge_01` in die Kopie migrieren, Gegenstand anlegen, Rezept an der UMPS-Werkbank, Schnellleiste, Setzen, Abriss mit Rückgabe, Speichern und Laden.
5. Prüfen mit zwei Spielern, Netzmodus Listen Server, Netzwerk-Emulation „Average“. Gesetzt wird vom Mitspieler-Fenster aus, nicht nur vom Server.
6. **Zeit messen** und festhalten. Dauert U1 länger als 5 Tage, wird die Schätzung im Entwurf hochgesetzt.
7. Bericht nach `docs/analysis/`, Handtest-Seite mit Urteils-Knöpfen, Eintrag in `docs/STAND.md`.

## Regeln
- **Keine Spuren vom Paket in Namen:** Ordner, Projektdatei, Assets, Klassen und Plugins tragen nie UMPS, Dreamrise, UMSE oder UMSP im Namen. Neu Angelegtes bekommt sofort Ash-Namen. Umbenennen des Bestands ist Aufgabe von U2.
- **G:\Game bleibt unberührt.** Nichts aus dem Ash-Projekt verschieben oder löschen, nur kopieren oder migrieren. Unterlagen bleiben in `G:\Game\docs`.
- Ash-Editor und UMPS-Editor nie gleichzeitig offen (Grafikspeicher, Bluescreen 0x18).
- UMPS-Updates sind eingefroren. Die ZIP ist das Original zum Nachschlagen.
- In U1 noch nichts aus UMPS löschen oder umbenennen, das ist Aufgabe von U2.
- Editor auf Englisch (Blueprint-DSL). Vor jedem Skript prüfen, ob Play läuft.
- Alle sonstigen Regeln aus `G:\Game\CLAUDE.md` gelten weiter: Deutsch, eine Frage pro Runde, chirurgisch ändern.

## Offene Fragen an S7even
1. Bekommt `H:\ASH` ein eigenes Git-Verzeichnis? Wenn ja: nur lokal, oder mit eigenem Online-Speicher? Das Speicherbudget für große Dateien (LFS) ist bei Ash schon knapp.
