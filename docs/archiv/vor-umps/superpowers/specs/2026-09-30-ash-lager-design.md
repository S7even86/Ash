# AshLager: Lagerprojekt für gekaufte Packs (Design)

Stand: 2026-09-30 · Status: Entwurf im Chat abgenommen, Spec zur Prüfung · Bezug: Content-Struktur (`docs/proposals/2026-09-28-content-struktur.md`, Fragerunde Block 5), Spec v2 §3.1

## 1. Ziel und Anlass

Gekaufte Packs landen nicht mehr direkt in Ash. Sie kommen zuerst in ein eigenes Unreal-Projekt („Lager“), werden dort nach `/Game/Vendor/<Pack>/` einsortiert und angesehen. Nach Ash wird nur übernommen, was gebraucht wird.

Anlass:
- **Umleitungsfalle in Ash:** `Ash/Config/DefaultEngine.ini` leitet seit dem Umzug des Medieval Game Environment alles unter `/Game/{Audio, Blueprints, Cinematics, Effects, Environment, Maps, Materials, Megascans, Meshes, MSPresets, PhysMat, Textures}/…` nach `/Game/Vendor/MedievalGameEnvironment/…` um (`[CoreRedirects]`). Ein neues Pack, das einen dieser Ordner anlegt, wäre in Ash kaputt. Über das Lager kommen Packs schon einsortiert an, deshalb braucht es keine neuen Umleitungen.
- Der Content-Ordner bleibt sauber (Wunsch des Nutzers nach einer genauen Struktur).
- Nach Ash kommt nur, was gebraucht wird, statt ganzer Packs.

## 2. Entscheidungen (Fragerunde 30.09.)

| Nr. | Frage | Antwort |
|---|---|---|
| 1 | Was passiert mit den 9 Packs, die schon in `Ash/Content/Vendor/` liegen? | **Bleiben unverändert.** Nur neue Packs laufen übers Lager. |
| 2 | Speicherort | **`G:\AshLager`**, außerhalb des Repos. Vom Nutzer angelegt: `G:\AshLager\AshLager\AshLager.uproject` (UE 5.8, Vorlage Blank, leer). |
| 3 | Migrierte Teile ins Git? | **Nein**, `Ash/Content/Vendor/` bleibt ignoriert. Dafür gibt es eine Migrationsliste unter `docs/` und gelegentlich ein Backup auf `I:`. |
| 4 | Erstes Pack | **Animal Variety Pack (Protofactor, 5.5), nur den Wolf.** |
| 5 | Lager als Bibliothek (30.09. abends) | Der Nutzer hat gleich rund 46 Packs (94 GB) ins Lager geladen. Das Lager ist also eine **Bibliothek**: Es darf beliebig viele Packs enthalten, einsortiert wird erst vor einer Migration (§5). |

## 3. Aufbau des Lagers

- UE 5.8.3, kein Git, nur gekaufte Inhalte (nie eigene Assets von Ash).
- Plugins: `PythonScriptPlugin` + `EditorScriptingUtilities`. Python Remote Execution an, dieselbe Multicast-Gruppe wie Ash (`239.0.0.1:6766`, Bind `127.0.0.1`). Englische Editor-Oberfläche wie in Ash.
- Plugins, die ein Pack braucht (z. B. Water, PCG, Niagara-Module), werden im Lager **und** in Ash eingeschaltet. Das steht in der Migrationsliste.

## 4. Claudes Zugriff auf das Lager

- **Python Remote Execution:** `Tools/ue_remote.py <skript> --project AshLager` wählt den Editor über den Projektnamen aus. Deshalb geht es auch, wenn Ash gleichzeitig offen ist. Damit sind Verschieben, „Fix Up Redirectors“, Abhängigkeiten auflisten und Migrieren per Skript möglich.
- **MCP** wird für das Lager nicht gebraucht. Falls doch: eigener Port (`ServerPortNumber=8001`) und ein zweiter Eintrag in `G:\Game\.mcp.json`. Port 8000 bleibt bei Ash.
- **Erster Schritt der Umsetzung ist ein Test:** (a) nur das Lager läuft → `ue_remote.py --project AshLager` antwortet; (b) beide laufen → jeder Editor antwortet nur auf seinen eigenen Namen. Schlägt der Test fehl, klickt der Nutzer im Lager nach genauer Anleitung, und Claude prüft das Ergebnis in Ash.

## 5. Ablauf für jedes Pack

1. **Hinzufügen (Nutzer):** Epic Launcher → Fab-Bibliothek → Pack → „Zum Projekt hinzufügen“ → AshLager. Bei älteren Packs „Alle Projekte anzeigen“ und die höchste angebotene Version wählen. Es dürfen beliebig viele Packs im Lager liegen.
2. **Lizenz prüfen (Claude):** Bevor aus einem Pack etwas migriert wird, wird der Besitz mit `docs/reference/lager-lizenzen.md` (Stand aller Lager-Ordner), `docs/reference/asset-inventory.md` und `docs/fab-library/fab_library.json` abgeglichen. Packs mit ❌ werden nie migriert. Stand 01.10.: `Content/Animal_pack_ultra`, `Content/DG_medieval_VK`, `ScavengersLootPack_CompletePack`, `Survival_Items_Pack` (Altkopien von F:). `Ship` ist **belegt** (Fab „Ultimate Ship Package“ von PackDev), nicht die gesperrte Altkopie `0_Import/Ship`.
3. **Einsortieren (Claude per Skript, sonst Nutzer), erst vor der Migration:** Die Wurzelordner des Packs im Lager-Editor nach `/Game/Vendor/<Pack>/` verschieben (Editor-Move, keine Dateikopie), danach „Fix Up Redirectors“ und Speichern. Keine `[CoreRedirects]` im Lager. Ordner ohne eindeutigen Pack-Namen im Lager (`Geometry`, `Lighting`, `Mannequin`, `MSPresets`, `Project`, `Rocks`, `SampleMap`, `StarterContent`, `ThirdPerson`, `ThirdPersonBP`, lose Dateien direkt in `/Game/`) werden erst zugeordnet, wenn ein zu migrierendes Asset davon abhängt. Das zeigt die Abhängigkeitsliste aus Schritt 4.
4. **Aussuchen (gemeinsam):** Die benötigten Assets festlegen. Beim Wolf sind das Skeletal Mesh, Skelett, Physics Asset, Animationen und Materialien. Claude listet die Abhängigkeiten per Skript auf. Alles, was außerhalb von `/Game/Vendor/<Pack>/` liegt, wird vor dem Migrieren geklärt.
5. **Migrieren (Ash geschlossen):** Ausgewählte Assets → Migrate → Ziel `G:\Game\Ash\Content`. Abhängigkeiten kommen automatisch mit.
6. **Prüfen (Claude):** `Tools/archiv-altes-ash/check_vendor_migration.py` in Ash (§6).
7. **Eintragen (Claude):** eine Zeile in `docs/reference/vendor-migrationen.md` (§7).

## 6. Prüfskript `Tools/archiv-altes-ash/check_vendor_migration.py`

Läuft im Ash-Editor, Parameter = Pack-Ordner. Ausgabe endet mit `MIGRATION CHECK PASSED` oder `MIGRATION CHECK FAILED`.

1. Alle neuen Assets liegen unter `/Game/Vendor/<Pack>/`.
2. Unter den umgeleiteten MGE-Wurzeln (§1) ist nichts hinzugekommen, und in `/Game/` gibt es keinen neuen Ordner auf oberster Ebene. Bekannt sind: `Ash`, `Collections`, `Developers`, `EasySurvivalRPG`, `MetaHumans`, `Splash`, `Vendor`, `__ExternalActors__`, `__ExternalObjects__`.
3. Jedes Asset des Packs lädt, und alle harten Verweise lassen sich auflösen (Asset Registry + Laden).
4. Skeletal Meshes haben Skelett und Physics Asset. Animationen verweisen auf ein Skelett im selben Pack. Static Meshes haben in allen Material-Slots ein Material.
5. **Negativkontrolle:** Das Skript meldet einen Fehler, wenn es einen absichtlich falschen Pack-Namen bekommt (leeres Ergebnis ist kein Erfolg).

## 7. Migrationsliste `docs/reference/vendor-migrationen.md`

Eine Zeile pro Migration: Datum · Pack (Fab-Name, Hersteller, Engine-Version laut Fab) · Ordner in Ash · übernommene Assets (Hauptassets, Anzahl gesamt) · Größe in Ash · benötigte Plugins · Prüfergebnis.

## 8. Regeln

1. **Neue Packs kommen nie mehr direkt in Ash**, nur über das Lager.
2. Aus einem Pack wird erst migriert, wenn es im Lager unter `/Game/Vendor/<Pack>/` liegt und die Lizenz geprüft ist.
3. Die 9 vorhandenen Packs in `Ash/Content/Vendor/` und die MGE-Umleitungen bleiben unangetastet.
4. Ash ist beim Migrieren geschlossen.
5. Backup: `robocopy "G:\Game\Ash\Content\Vendor" "I:\Backup\AshVendor" /E` (kopiert nur dazu und löscht nichts). Wann und wie oft, entscheidet der Nutzer.

Die Regeln kommen zusätzlich in die Content-Struktur (Spec v2 §3.1) und in Claudes Gedächtnis.

## 9. Abnahme (erster Durchlauf)

- Der Wolf liegt in Ash unter `/Game/Vendor/AnimalVarietyPack/Wolf/…`. `ANIM_Wolf_Walk` und `ANIM_Wolf_Bite` zeigen im Animations-Editor den texturierten Wolf in Bewegung (Nutzer sieht nach). Der Animations-Editor statt `L_AshTests`, weil `L_AshTests` gerade ungespeicherte Änderungen aus einem anderen Tab enthält.
- `check_vendor_migration.py` meldet `PASSED`, die Negativkontrolle `FAILED`.
- `vendor-migrationen.md` hat den ersten Eintrag.
- In `git status` taucht nichts aus `Vendor/` auf.

## 10. Nicht Teil davon

Ausdünnen der 9 vorhandenen Packs · eigene Inhalte im Lager · Git für das Lager · Einbau des Wolfs als Gegner (das ist Paket 7).
