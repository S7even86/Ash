# Recherche: Direkt in Unreal arbeiten, Template-Neubewertung, Fab-Einsicht

> Stand: 2026-09-27 · Engine: Unreal Engine **5.8.3** (`G:\Unreal Engine\UE_5.8`) · Rechner: Windows 11, **kein Visual Studio installiert**, Git for Windows vorhanden
> Alle Quellen wurden im Recherche-Lauf tatsächlich abgerufen (Web-Agenten und eigene Abrufe) oder lokal in der Engine-Installation geprüft. ✅ = für UE 5.8 belegt · ⚠️ = 5.8 nicht belegt bzw. mit Einschränkung · ❌ = nicht nutzbar

## Kurzfassung

1. **Ich kann Blueprints lesen und schreiben.** Meine frühere Aussage „Blueprints sind für mich Binärdateien“ ist mit UE 5.8 überholt. Epic liefert in 5.8 einen eigenen **MCP-Server im Editor** („Unreal MCP“) plus **Python-Toolsets** mit einer **Textsprache für Blueprint-Graphen** (`write_graph_dsl` / `read_graph_dsl`). Beides liegt in deiner Installation. Dazu gibt es Epics offizielles **Claude-Code-Plugin „Unreal Engine Skills“**, das in deinem Plugin-Katalog verfügbar ist. Kein Compiler nötig.
2. **Dein Asset-Tausch-Argument ist richtig.** Grafik zu tauschen ist Routinearbeit, die du nachweislich kannst. Es war das schwächste meiner Gegenargumente.
3. **Templates neu bewertet:** Mit den Bibliotheksdaten aus dem Epic Launcher steht fest, welche Vorlagen du wirklich besitzt. **Easy Survival RPG V5** (besessen, gepflegt, 5.7/5.8-Builds, Steam und Dedicated Server) wird damit zum realistischen Fundament. Hyper Combat Framework, RPG System AIO, Survival Game Kit V2 und Modern RPG Bundle wurden **nicht** in deiner Bibliothek gefunden und fallen für ein kommerzielles Spiel weg.
4. **Fab-Einsicht:** Deine Bibliothek ließ sich bereits **ohne Login aus dem Launcher-Cache** auslesen: **575 besessene Titel** (siehe `docs/fab-library/`). Für Lizenztyp und Kaufdatum gibt es einen 2-Minuten-Weg über deinen eingeloggten Browser.

---

## 1. Direkt in Unreal arbeiten: alle gefundenen Wege

### 1.1 Was in deiner UE-5.8.3-Installation liegt (lokal geprüft)

| Plugin (Ordner unter `Engine\Plugins\Experimental`) | Was es ist | Status |
|---|---|---|
| `ModelContextProtocol` („Unreal MCP“) | Epics MCP-Server im Editor, HTTP+SSE auf `http://127.0.0.1:8000/mcp`, nur loopback, keine Authentifizierung. Konsole: `ModelContextProtocol.StartServer`, `GenerateClientConfig ClaudeCode` | experimentell, standardmäßig aus |
| `ToolsetRegistry` | Werkzeug-Framework: Python-Klassen (`unreal.ToolsetDefinition`, `@toolset_registry.tool_call`) oder C++ (`UFUNCTION(meta=(AICallable))`) mit JSON-Schema | experimentell |
| `Toolsets\EditorToolset` | **58 Blueprint-Werkzeuge** (`BlueprintTools`): `create`, `add_variable`, `set_variable_replication`, `add_event`, `add_function_graph`, `create_node`, `connect_pins`, `set_pin_value`, `compile_blueprint`, **`write_graph_dsl`**, **`read_graph_dsl`**, `get_graph_dsl_docs` u. a. Dazu Actor-, Asset-, DataTable-, DataAsset-, Material-, Mesh-, Texture-, StringTable- und Scene-Werkzeuge | experimentell |
| `Toolsets\AllToolsets` | Sammel-Plugin für 21 Toolsets: GAS, UMG, GameplayTags, Niagara, PCG, StateTree, AutomationTest, LiveCoding, SemanticSearch, MCPClient, MetaHumanGenerator u. a. | experimentell |
| `Toolsets\MCPClientToolset` | Umgekehrte Richtung: der Editor-Assistent kann fremde MCP-Server nutzen | experimentell |
| `AIAssistant` | Epics Editor-Assistent (Fenster lädt `dev.epicgames.com/community/assistant/embedded`, den „Epic Developer Assistant“). Laut 5.8.1-Hotfix kann er Skripte ausführen und Blueprints bearbeiten. Öffentliche Doku dazu fehlt weitgehend | experimentell |
| `PythonScriptPlugin` | Python 3.11 im Editor, **Remote Execution** (`remote_execution.py`, UDP 239.0.0.1:6766, TCP 6776), Kommandozeile `-run=pythonscript -script=…` | stabil |
| `VirtualProduction\RemoteControl` | HTTP-API (Port 30010) für Properties und BlueprintCallable-Funktionen | Beta |

Die Blueprint-Textsprache (aus Epics eigener Doku im Plugin, `blueprint_dsl.py`):

```lisp
(event BeginPlay
  (if (> Health 0)
    (Development|PrintString "lebt")
    (else (Variables|Default|SetIsDead true))))
```

Text wird in echte Knoten übersetzt, bestehende Graphen lassen sich als Text auslesen. **Hinweis:** Epic dokumentiert diese Tiefe öffentlich nicht (die Doku nennt nur Beispiel-Toolsets). Was in deiner Installation liegt, ist aber eindeutig. Erster Praxistest: `describe_toolset BlueprintTools` über MCP.

### 1.2 Werkzeug-Übersicht

| # | Werkzeug / Weg | Kategorie | Quelle | UE 5.8 | Blueprint-Graphen bearbeiten? | Anbindung an Claude Code | Hinweise / Risiken |
|---|---|---|---|---|---|---|---|
| 1 | **Unreal MCP (Epic, offiziell)** | MCP im Editor | https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor | ✅ liegt in UE 5.8.3 vor | ✅ über EditorToolset (lokal geprüft: DSL, Knoten, Pins, Variablen, Compile) | HTTP `127.0.0.1:8000/mcp`; `GenerateClientConfig ClaudeCode` schreibt `.mcp.json` | Experimentell, ohne Auth, nur lokal; neue C++-Tools brauchen Editor-Neustart; Python-Escape-Hatch `execute_python_code` |
| 2 | **Unreal Engine Skills (Epics Claude-Code-Plugin)** | Skills + Hook | https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin | ✅ für UE 5.8 (Version 3.0.4 im Katalog) | ✅ via Nr. 1 | `/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official`; braucht Git Bash (vorhanden) | MIT; warnt vor `--dangerously-skip-permissions`; Änderungen nicht immer rückgängig machbar |
| 3 | **Epic AI Assistant / Epic Developer Assistant** | Editor-Assistent (Cloud) | https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/AIAssistant · https://forums.unrealengine.com/t/2659525 · https://forums.unrealengine.com/t/2738864 | ⚠️ Plugin in UE 5.8 vorhanden; Umfang nur aus Hotfix-Notizen belegt | ⚠️ „kann bestimmte Blueprints bearbeiten“ (5.8.1-Notiz) | Keine, das ist Epics eigener Agent, nicht Claude | Kostenlos mit Epic-Konto; kein Nachweis für Wartelisten oder Regionsgrenzen; konkurriert nicht mit Nr. 1, ergänzt es |
| 4 | **Python Editor Scripting + Remote Execution** | Skript | https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python | ✅ UE 5.8 (Python 3.11.8) | ⚠️ ohne EditorToolset: Assets, Variablen, Komponenten, DataTables, Level ja; Knoten verbinden nein. Mit EditorToolset-Modulen: ja | Über MCP `execute_python_code`, headless `UnrealEditor-Cmd.exe <proj> -run=pythonscript -script=x.py`, oder `remote_execution.py` an laufenden Editor | Editor-only; Remote Execution in den Python-Plugin-Einstellungen einschalten |
| 5 | **Remote Control API** | HTTP/WebSocket | https://dev.epicgames.com/documentation/en-us/unreal-engine/remote-control-api-http-reference-for-unreal-engine | ✅ UE 5.8 (Beta) | ❌ nur Properties und BlueprintCallable-Funktionen | `WebControl.StartServer`, Port 30010 | Gut für Live-Werte und Funktionsaufrufe, nicht für Asset-Erstellung |
| 6 | **Blueprint-Zwischenablage als Text (T3D)** | Textformat | https://blueprintue.com/ · https://github.com/KvaDRxniKuS/TextToNodes_UE | ✅ Format seit UE4 unverändert | ✅ Einfügen per Strg+V durch dich | Ich erzeuge/lese den Text; du kopierst ihn | Fehleranfällig bei großen Graphen; kein offizielles „Blueprint als Text“-Format in UE 5.8 angekündigt |
| 7 | ZiggyMar/unreal-mcp | MCP (Community) | https://github.com/ZiggyMar/unreal-mcp | ✅ „UE 5.6 und 5.8 live verifiziert“ | ✅ eigene S-Expression-DSL, Knoten, Pins, Variablen, Compile | stdio | MIT, 42★; C++-Plugin muss kompiliert werden (kein VS vorhanden); SpawnActor-Knoten wegen Abstürzen entfernt |
| 8 | db-lyon/ue-mcp | MCP (Community) | https://github.com/db-lyon/ue-mcp | ✅ UE 5.4–5.8 | ✅ Knoten, Pins, Compile; reicht zusätzlich 830 Epic-Toolset-Aktionen durch | `npx ue-mcp init` | MIT, 369★; C++-Bridge nötig |
| 9 | kevinpbuckley/VibeUE | Erweiterung von Nr. 1 | https://github.com/kevinpbuckley/VibeUE | ✅ UE 5.8+ | ✅ 105 Blueprint-Methoden, `build_graph`, Timelines, AnimBP | Registriert sich in Epics MCP-Endpunkt | MIT, 705★; C++-Plugin, braucht Compiler |
| 10 | ChiR24/Unreal_mcp | MCP (Community) | https://github.com/ChiR24/Unreal_mcp | ✅ UE 5.0–5.8 | ✅ `manage_blueprint` | HTTP oder stdio | MIT, 890★; Prebuilt-Binaries vorhanden; README: „Blueprint-only-Projekte können native Plugins nicht kompilieren“ |
| 11 | mirno-ehf/ue5-mcp | MCP (Community) | https://github.com/mirno-ehf/ue5-mcp | ✅ Port für UE 5.8.1 | ✅ Knoten, Pins, Pin-Defaults, `build_graph` | lokales HTTP | MIT, 75★; keine Prebuilt-5.8-Binaries |
| 12 | chongdashu/unreal-mcp | MCP (Community) | https://github.com/chongdashu/unreal-mcp | ⚠️ „UE 5.5+“, 5.8 ungetestet | ✅ Event-/Funktionsknoten, Variablen | Python stdio ↔ TCP 55557 | MIT, 2.1k★; „experimentell, nicht für Produktion“ |
| 13 | flopperam/unreal-engine-mcp | MCP (Community) | https://github.com/flopperam/unreal-engine-mcp | ⚠️ UE 5.5–5.7 | ✅ 23+ Knotentypen | stdio | MIT, 1.1k★; Wartung an Firma „Aura“ übergegangen |
| 14 | runreal/unreal-mcp | MCP über Python-Remote-Exec | https://github.com/runreal/unreal-mcp | ⚠️ UE 5.4+ | ❌ keine Graph-Werkzeuge | `npx -y @runreal/unreal-mcp` | MIT; **kein Plugin nötig**, nur Remote Execution einschalten |
| 15 | sinkingsugar/bpkit | Python + ctypes | https://github.com/sinkingsugar/bpkit | ⚠️ nur UE 5.6.1 verifiziert | ✅ Lesen/Schreiben/Compile über `ImportNodesFromText` | `.claude/skills` enthalten | MIT; greift per ctypes in die Engine, Absturzrisiko |
| 16 | Italink/UnrealClientProtocol | TCP/JSON (kein MCP) | https://github.com/Italink/UnrealClientProtocol | ⚠️ „UE 5.x“ | ✅ über Text-Zwischenformat | `.claude/skills`, Port 9876 | MIT; Latent-Funktionen und Delegates nicht unterstützt |
| 17 | kvick-games/UnrealMCP | MCP (Community) | https://github.com/kvick-games/UnrealMCP | ❌ nur UE 5.5 | ❌ Roadmap | TCP 13377 | „VERY WIP“ |
| 18 | NodeToCode / BP2CPP | Blueprint → C++ | https://github.com/protospatial/NodeToCode · https://github.com/cameronm18/BP2CPP | ⚠️ NodeToCode UE 5.3–5.5; BP2CPP UE 5.5 | ❌ (Konverter, kein Editor) | NodeToCode nutzt Claude-API | Nur Stubs bzw. LLM-Übersetzung; Blueprint-Nativization ist seit UE 5.0 entfernt |
| 19 | Ludus AI · Sentari · Claude Assistant (pixelsdesign) · StraySpark | Kommerzielle Editor-Agenten | https://ludusengine.com · https://sentaridigital.com · https://pixelsdesign.it/claude-assistant.html · https://strayspark.studio | ✅ alle nennen UE 5.8 | ✅ Graphen erzeugen/verdrahten | Sentari (MCP :8765), Claude Assistant (startet Claude Code CLI), StraySpark (MCP) haben Claude-Code-Brücken; Ludus nicht | 25–180 $/Monat bzw. 50–130 $ einmalig; Quellcode teils enthalten; keine Notwendigkeit, solange Nr. 1 reicht |
| 20 | Headless: Commandlets, UAT, Automation Tests | Build/Test ohne GUI | https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-command-line-arguments-reference · https://dev.epicgames.com/documentation/en-us/unreal-engine/run-automation-tests-in-unreal-engine | ✅ UE 5.8 | – | `-ExecCmds="Automation RunTest X;Quit" -unattended -nullrhi`, `RunUAT.bat BuildCookRun …`, Logs in `Saved/Logs` | Für Builds, Tests und Log-Auswertung durch mich |
| 21 | Live Coding (C++) | C++-Hot-Reload | https://dev.epicgames.com/documentation/en-us/unreal-engine/using-live-coding-to-recompile-unreal-engine-applications-at-runtime | ✅ UE 5.8; Epic-Toolset `LiveCodingToolset` macht Compile per MCP auslösbar | – | via MCP | Nur relevant, falls wir C++ einsetzen; braucht Visual Studio Build Tools |
| 22 | Bildschirmsteuerung (Computer Use) / Slate Automation Driver | GUI-Automation | https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-driver-in-unreal-engine | ✅ versionsunabhängig | ⚠️ technisch ja, praktisch untauglich | Computer-Use-Werkzeuge in dieser Umgebung | Nur für Menüs und Dialoge, nicht für Graph-Verdrahtung |
| 23 | AngelScript (Hazelight) | Alternative Skriptsprache | https://angelscript.hazelight.se | ❌ braucht eigenen Engine-Build, nicht mit Launcher-UE 5.8 | – | – | Für uns nicht praktikabel |
| 24 | Verse / SkookumScript / Nativization | Alternativen | https://dev.epicgames.com/documentation/en-us/unreal-engine/ai-features-tools-and-plugins-in-unreal-engine | ❌ Verse nur UEFN (UE6 frühestens Ende 2027); Skookum tot; Nativization seit UE 5.0 entfernt | – | – | Keine Option heute |
| 25 | Versionsverwaltung für Blueprints | Git LFS + Anchorpoint / Diversion / Perforce | https://docs.anchorpoint.app/git/unreal | ✅ UE 5.8 | – | – | Blueprint-Diffs bleiben visuell; Text-Diff nur über Werkzeuge wie Nr. 6 |

### 1.3 Empfohlener Stack und Testleiter

1. **Aktivieren (kein Compiler nötig):** In UE 5.8.3 die Plugins **Unreal MCP** und **All Toolsets** einschalten, Editor neu starten. Editor-Einstellungen → Model Context Protocol → „Auto Start Server“. Konsole: `ModelContextProtocol.GenerateClientConfig ClaudeCode`.
2. **Claude-Code-Plugin:** „Unreal Engine Skills“ (Epic, v3.0.4) aus dem Plugin-Katalog aktivieren.
3. **Testleiter:** (a) nur lesen: Actors auflisten, einen Blueprint als DSL-Text lesen · (b) kleine Änderung plus Strg+Z · (c) Blueprint mit Variable und Komponente erstellen und kompilieren · (d) Event-Graph „BeginPlay → PrintString“ per DSL schreiben · (e) DataTable per Python füllen · (f) Automation-Test headless starten.
4. **Falls Epics Graph-Werkzeuge nicht reichen:** VibeUE oder db-lyon/ue-mcp ergänzen. Beide brauchen dann Visual Studio Build Tools, oder wir nehmen ChiR24 mit fertigen Binaries.
5. **Rückfallkette:** Epic MCP → Python (`execute_python_code`) → Python Remote Execution → Remote Control HTTP → Zwischenablage-Text zum Einfügen → GUI-Steuerung nur für Dialoge.
6. **Hygiene:** Vor jeder Agenten-Sitzung committen (Git LFS), ein Agent pro Editor, nie `--dangerously-skip-permissions`, Speichern vor und nach Massenänderungen.

---

## 2. Asset-Tausch: Antwort auf dein Argument

**Du hast recht.** Low-Poly-Meshes gegen realistische zu tauschen ist Routinearbeit im Editor: Mesh und Material am Actor oder in der Item-Datentabelle austauschen, Skelett-Meshes neu zuweisen, UI neu stylen. Das hast du in deinen GitHub-Projekten (`Fantasy`, `ASS_Survival`) bereits gemacht. Grafik war das schwächste meiner Gegenargumente gegen eine Vorlage, und ich nehme es zurück.

Was beim Tausch trotzdem an **echter Arbeit** bleibt, damit wir es einplanen und nicht unterschätzen:

| Bereich | Aufwand | Grund |
|---|---|---|
| Statische Meshes, Materialien, Props | gering | Datengetrieben in DataTables (UMSP `DT_ItemData`, ESRPG `DT_Items`); tauschbar per Editor oder per Python-Skript von mir |
| Charaktere und Animationen | mittel | Beide Vorlagen liegen auf dem **UE4-Mannequin-Skelett**; realistische Charaktere (MetaHuman, Fantasy Characters Pack) brauchen **IK-Retargeting** aller Animationen und angepasste AnimBPs |
| UI | mittel | Etwa 65 bis 95 Widgets müssen umgestaltet werden, die Logik bleibt |
| Grafik-Pipeline | mittel, einmalig | Nanite, Lumen und Virtual Shadow Maps sind in den Vorlagen aus, gebackenes Licht ist an; Cascade-Effekte (18 bis 42) müssen auf Niagara |
| **Fehlende Systeme** | **hoch** | Das ist kein Tausch, sondern Neubau: World Partition, First-Person-Kamera (ESRPG), Temperatur und Wetter (ESRPG), Ausweichen, Reittiere, Bau-Statik, Koop-Quest-Abstimmung |

**Fazit:** Der Asset-Tausch spricht nicht gegen eine Vorlage. Entscheidend sind die fehlenden Systeme, die Wartbarkeit der Blueprints und die Lizenzlage. Genau das bewertet Abschnitt 3.

---

## 3. Template-Neubewertung

Zwei Dinge haben sich seit meiner ersten Empfehlung geändert: **(a)** Ich kann Blueprints über Epics MCP und die Blueprint-DSL lesen und schreiben. **(b)** Aus dem Launcher-Cache ist jetzt belegt, welche Vorlagen in deiner Epic/Fab-Bibliothek liegen. Beides gehört als Kriterium in die Tabelle.

**Lizenz** = in deiner Bibliothek gefunden (575 Titel, Stand 2026-09-27; Details in Abschnitt 4). ❌ heißt „nicht gefunden“, nicht „Raubkopie“. Bitte in Fab gegenprüfen, falls du dir bei einem Titel sicher bist.

| Template / Framework | C++ | UE 5.8 | World Partition | Multiplayer | Lizenz (Bibliothek) | Passung zur Vision | Quelle |
|---|---|---|---|---|---|---|---|
| **Easy Survival RPG V5** (Easy Systems) | ❌ nur BP | ✅ 5.7-Update Feb 2026, 5.7/5.8-Build Aug 2026 | ⚠️ nicht dokumentiert, testen | ✅ Listen, Steam, Dedicated, serverseitiges Speichern | ✅ „Easy Survival RPG V5“ | **Hoch:** Survival, Inventar, Crafting, Bauen, Quests, Dialoge, Skilltree, Zauberbuch, Farming, Angeln, Zähmen. Fehlt: FP-Kamera, Wetter/Temperatur, Ausweichen, Reittiere, Statik | https://www.fab.com/library |
| **Ultimate Multiplayer Survival Pack V6** (Dreamrise) | ❌ nur BP | ⚠️ 5.8 nur über Spiegel belegt; Nachfolger „UMSE“ | ❌ | ✅ repliziert, Steam in V6 unvollständig | ✅ „UMSP V5.5“ und „V6“ | **Mittel:** Wetter, Jahreszeiten, Temperatur, Quests, Dialoge, 3 Skilltrees. Modern/Zombie-Thema, schwacher Kampf | https://forums.unrealengine.com/t/dreamrise-studios-simple-multiplayer-survival-kit-v1/2681687 |
| **Easy Building System V10** (Easy Systems) | ❌ nur BP | ⚠️ zu prüfen | ⚠️ | ✅ (Herstellerangabe) | ✅ vorhanden | **Hoch als Baustein:** gleicher Hersteller wie ESRPG, Bausystem mit Snap; Statik zu prüfen | https://www.fab.com/library |
| **Replicated Building System** · **Action RPG Multiplayer Starter Template** · **MoveIt! Multiplayer Locomotion V2** · **Easy Quests** · **Dialogue Tree** · **Ultimate Farming** · **Weather System** · **Dynamic Volumetric Sky** · **Horse Starter Kit** | ❌ BP | ⚠️ je Paket prüfen | ⚠️ | ✅ teils | ✅ alle vorhanden | **Mittel bis hoch als Bausteine** für Bauen, RPG-Basis, Locomotion, Quests, Wetter, Reittiere | https://www.fab.com/library |
| **Hyper Combat Framework** (v2 auf Platte, aktuell v4) | ❌ BP-first | ⚠️ v4 „nur neueste Engine-Versionen“ | ⚠️ | ✅ repliziert | ❌ nicht gefunden | Hoch beim Kampf, aber ohne Lizenz nicht nutzbar; v4 kostet 199,99 $ | https://gamesbyhyper.com/product/combat-framework/ |
| **Survival Game Kit V2** (Defuse) | ❌ BP | ⚠️ Upgrade-Guides bis 5.7, kein 5.8-Guide | ⚠️ | ✅ Advanced Steam Sessions, Dedicated | ❌ nicht gefunden | Hoch bei Survival/Bauen, aber ohne Lizenz nicht nutzbar | https://defusestudios.com/sgkv2documentation/ |
| **RPG System All-In-One** | ❌ BP | ❌ zuletzt 5.4, seit 2022 inaktiv | ❌ | ✅ | ❌ nicht gefunden | Niedrig | https://forums.unrealengine.com/t/update-1-rpg-system-all-in-one-top-down-third-person/248913 |
| **Modern RPG Bundle** | ❌ BP | ❌ zuletzt 5.6, seit Nov 2024 kein Update | ❌ | ✅ | ❌ nicht gefunden | Niedrig | – |
| **MMO Kit** (CodeSpartan) | ⚠️ dünnes C++-Plugin + C#-Server | ⚠️ | ❌ | ⚠️ Dedicated-MMO-Architektur, nicht Listen-Koop | ✅ nur „MMO Kit Code“ (Plugin) | Niedrig, falsche Architektur | https://github.com/CodeSpartan/MMOKitPersistenceServer |
| **Lyra Starter Game** (Epic) | ✅ C++ | ✅ Quellcode im Release-Branch | ⚠️ Lyra-Maps ohne WP | ✅ Listen, Dedicated, EOS | ✅ vorhanden (kostenlos) | **Mittel:** beste Netzwerk-, GAS- und UI-Basis, aber Shooter-zentriert, kein Survival, sehr steil für BP-Einsteiger | https://dev.epicgames.com/documentation/en-us/unreal-engine/lyra-sample-game-in-unreal-engine |
| **Ascent Combat Framework Ultimate V4.4** (Pask) | ✅ C++-Plugin | ✅ 5.6–5.8 (Spiegel/Suche, Fab 403) | ⚠️ | ✅ | ❌ nicht vorhanden, ca. 350 $ | **Hoch bei RPG** inkl. Reittiere, Quests, Dialoge, Crafting; ohne Survival und Bauen; bringt eigene Claude-MCP-Skills mit | Fab-Listing (403) |
| **Narrative Pro 2.4** (Narrative Tools) | ✅ C++ | ✅ 2.4 für 5.7/5.8 | ⚠️ | ⚠️ Multiplayer erst seit 2.4, unerprobt | ❌ nicht vorhanden, 449 $ (kostenlose Community Edition) | Mittel bis hoch für Quests, Dialoge, GAS; ohne Survival und Bauen | https://narrativetools.io · https://docs.narrativetools.io/pro/ |
| **Game Animation Sample / GASP** (Epic) | ❌ BP | ✅ für 5.8 aktualisiert | – | ⚠️ Singleplayer-Demo | ✅ kostenlos (Epic) | **Hoch als Locomotion-Basis** (Motion Matching, Traversal) | https://dev.epicgames.com/documentation/en-us/unreal-engine/game-animation-sample-project-in-unreal-engine |
| **Eigener C++-Kern auf Third-Person-Template** (+ GAS, Advanced Sessions) | ✅ C++ | ✅ | ✅ frei wählbar | ✅ Advanced Sessions 5.8.2 | ✅ Engine-Inhalt | Sauberster Weg, aber langsamster Start; braucht Visual Studio Build Tools | https://github.com/mordentral/AdvancedSessionsPlugin · https://github.com/tomlooman/ActionRoguelike · https://github.com/tranek/GASDocumentation |
| **Voxel Plugin 2** (Terraforming) | ✅ C++ | ⚠️ 2.0p8 nur 5.6/5.7; 2.1 für 5.8 angekündigt | eigenes Streaming | ✅ | ⚠️ nur „Voxel Plugin Free Legacy“ vorhanden; Vollversion 349 $ | Nur falls Voxel-Terraforming kommt | https://docs.voxelplugin.com |

Upgrade-Hinweise für alle BP-Vorlagen von 5.2–5.4 auf 5.8: **sequenziell** migrieren (5.6 → 5.7 → 5.8), Fab blockiert seit 5.7 „Add to Project“ für nicht freigegebene Versionen (Workaround über ein Projekt der letzten freigegebenen Version), vgl. https://strayspark.studio/blog/unreal-engine-5-7-to-5-8-upgrade-guide-2026 und https://forums.unrealengine.com/t/add-to-project-no-longer-works-for-plugins-not-registered-as-5-7-compatible/2676230 . Blueprint-Nativization gibt es seit 5.0 nicht mehr; Konverter liefern nur Stubs (https://forums.unrealengine.com/t/blueprint-to-c-conversion-tool/2247622).

### Empfehlung (überarbeitet)

Ich ändere meine Empfehlung. Die beiden neuen Fakten (Blueprint-Zugriff über Epics MCP, belegte Lizenzlage) verschieben das Gleichgewicht:

**1. Empfohlen: Easy Survival RPG V5 als Fundament, Bausteine aus deiner Bibliothek, C++ nur wo nötig.**
- **Warum:** Einzige *besessene* Vorlage mit belegten 5.7/5.8-Builds und laufender Pflege; Koop mit Steam und Dedicated Server ist fertig; deckt grob 90 % der Systemliste ab. Du arbeitest in der Welt, die du kennst, und ich kann die Blueprints über Epics MCP lesen, erweitern und reparieren.
- **Ergänzungen aus deiner Bibliothek:** Wetter/Jahreszeiten/Temperatur aus UMSP V6 oder „Weather System“ + „Dynamic Volumetric Sky“, Reittiere aus „Horse Starter Kit“, Bauen mit „Easy Building System V10“ (gleicher Hersteller), Locomotion aus GASP oder MoveIt!, NPC-Simulation aus „World Director NPC PRO“.
- **C++ nur für das, was Blueprints schlecht können:** Statik-Solver fürs Bauen, World-Partition-taugliches Speichern, performance-kritische Berechnungen. Dafür müssten Visual Studio Build Tools installiert werden. Das kann warten, bis es gebraucht wird.
- **Risiken:** World Partition ungeprüft, kein First-Person, kein Ausweichen, große monolithische Blueprints, Assets aus UE 5.0 müssen neu gespeichert werden, kein GAS (wir übernehmen ESRPGs Werte-System).

**2. Alternative: eigener C++-Kern mit GAS** (meine erste Empfehlung). Sauberer, aber der langsamste Weg zu einem spielbaren Koop, braucht Visual Studio, und du könntest am Kern nicht mitarbeiten.

**3. Alternative: ACF Ultimate V4.4 kaufen** (ca. 350 $, C++). Starke RPG-Basis mit Reittieren, aber ohne Survival und Bauen, und über dem Budget.

**Bevor wir entscheiden, ein Spike (eine Sitzung):** Unreal MCP + Epics Claude-Plugin aktivieren, ESRPG V5 in 5.8.3 öffnen und drei Dinge prüfen: (a) kann ich `BP_PlayerManagerComponent` als DSL lesen und eine kleine Änderung sauber schreiben, (b) lässt sich eine ESRPG-Map auf World Partition umstellen, ohne dass das Speichersystem bricht, (c) läuft ein 2-Spieler-Steam-Test. Fällt (a) durch, gilt Alternative 2.

---

## 4. Fab-Einsicht: wie du mir deine Bibliothek zeigst

Fab hat **keine Export-Funktion** (offene Nutzeranfrage seit Aug 2026: https://forums.unrealengine.com/t/export-details-of-fab-library-assets-owned/2744512 ), und die Webseite blockt Skripte per Cloudflare. Es gibt trotzdem mehrere Wege. Grundregel: **Ich logge mich nie ein und fasse keine Cookies oder Tokens an.**

### 4.1 Lokaler Launcher-Cache (bereits erledigt, kein Login)

Der Epic Games Launcher hält deine Bibliothek lokal vor: `C:\ProgramData\Epic\EpicGamesLauncher\Data\Catalog\catcache.bin` (Katalog, 1.750 Einträge) und `%LOCALAPPDATA%\EpicGamesLauncher\Saved\Data\OC_<Konto>.dat` (Besitz-Cache, 974 IDs). Abgleich ergibt **575 besessene Titel** (Launcher-Log: `vaultItems=532` für UE 5.8).

Ergebnis liegt im Projekt:
- `docs/fab-library/owned-titles_2026-09-27.csv` – 575 Titel mit Hersteller und Engine-Kompatibilität
- `docs/fab-library/owned-items_2026-09-27.csv` – Rohdaten mit Katalog-IDs und App-Namen
- `docs/fab-library/catalog-cache_2026-09-27.csv` – Katalog-Cache mit Besitz-Flag

Liefert: Titel, IDs, Hersteller, kompatible UE-Versionen. Liefert **nicht**: Lizenztyp, Kaufdatum. Dasselbe Verfahren nutzt https://github.com/dcc-mcp/dcc-mcp-epic .

Schritte, falls du es später neu ziehen willst:
1. Epic Games Launcher einmal starten, damit der Cache aktuell ist.
2. Mir sagen: „Bibliothek neu einlesen“. Ich lese die beiden Dateien nur lesend aus und aktualisiere die CSVs.

### 4.2 Lizenztyp und Kaufdatum per Browser-Konsole (2 Minuten, du bist eingeloggt)

Die Fab-Webseite fragt intern `/i/library/search` ab; die Antwort enthält `licenses[].name` (Standard Personal/Professional, Legacy UE Marketplace License, CC-BY, Quixel Content License) und `createdAt`. Community-Werkzeuge nutzen genau das (https://github.com/LaurentOngaro/FabAssetsManager , https://github.com/Ares9323/ReHoarder ).

1. In deinem normalen Browser bei https://www.fab.com/library anmelden.
2. F12 → Konsole öffnen.
3. Diesen Schnipsel einfügen und Enter drücken (lädt alle Seiten und speichert `fab_library.json`):

```javascript
(async()=>{let c='',all=[];do{const u='/i/library/search?count=100&sort_by=-createdAt'+(c?'&cursor='+encodeURIComponent(c):'');const r=await fetch(u,{credentials:'include',headers:{'X-Requested-With':'XMLHttpRequest','X-CSRFToken':(document.cookie.match(/fab_csrftoken=([^;]+)/)||[])[1]||''}});if(!r.ok){console.error('HTTP',r.status);break;}const j=await r.json();all.push(...(j.results||[]));c=(j.cursors&&j.cursors.next)||'';}while(c);console.log(all.length+' items');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(all)],{type:'application/json'}));a.download='fab_library.json';a.click();})();
```

4. Die heruntergeladene `fab_library.json` nach `G:\Game\docs\fab-library\` legen und mir Bescheid geben.
5. Ich gleiche Titel und Lizenztypen mit den Paketen auf deinen Laufwerken ab und schreibe die Ampel ins Asset-Inventar.

### 4.3 Ich lese die Fab-Seite in meinem Browser, nachdem du dich dort angemeldet hast

1. Ich öffne https://www.fab.com/library im eingebauten Browser.
2. Du meldest dich dort selbst an (ich tippe keine Zugangsdaten).
3. Ich scrolle und lese die Liste aus (`get_page_text`), bei Bedarf einzelne Listings `https://www.fab.com/listings/<uid>` → Bereich „Details“ zeigt den Lizenztyp.

Langsamer als 4.2 (Infinite Scroll, Cloudflare-Prüfungen, die ich nicht umgehe), aber ohne Skript. Dokumentation: https://dev.epicgames.com/documentation/en-us/fab/purchasing-and-downloading-assets-in-fab

### 4.4 Kaufbelege: Epic-Transaktionsseite als PDF

1. https://www.epicgames.com/account/transactions öffnen → Reiter „Purchases“ → „Show More“ bis zum Ende.
2. Strg+P → als PDF speichern → mir die Datei geben (ich lese PDFs).

Zeigt nur **bezahlte** Käufe (Marketplace 2014–2024 und Fab), keine kostenlosen Claims.

### 4.5 Weitere Wege (nur bei Bedarf)

- `legendary list --include-ue --json` (https://github.com/derrod/legendary ): du authentifizierst dich selbst, ich lese die JSON.
- In-Editor-Fenster „Fab“ (https://dev.epicgames.com/documentation/en-us/unreal-engine/fab-window-in-unreal-engine ): nur zum Ansehen, kein Export, keine Python-API.
- UEVaultManager ist seit Fab defekt (https://github.com/LaurentOngaro/UEVaultManager ).

### 4.6 Lizenz-Fakten

- Fab-EULA (https://www.fab.com/eula , Stand 2025-04-06): „Personal“ bis 100.000 US-$ Jahresumsatz aus digitalen Inhalten, sonst „Professional“; gleiche Rechte, kommerzielle Nutzung in Spielen erlaubt, keine Weiterverbreitung als Asset. Früher erworbene Inhalte bleiben unter den damaligen Bedingungen.
- Lizenztypen (https://dev.epicgames.com/documentation/fab/licenses-and-pricing-in-fab ): CC-BY, Standard, Legacy UE Marketplace License (im Listing unter „Details“).
- Alte Marketplace-Käufe behalten ihre Lizenz und mussten nicht neu gekauft werden (https://forums.unrealengine.com/t/questions-about-marketplace-licenses-after-move-to-fab/2024968 ).
- Megascans: kostenlos für alle endete am 2024-12-31; vorher geclaimte Assets bleiben dauerhaft unter Fab-Standardlizenz (https://forums.unrealengine.com/t/reminder-free-megascans-ends-soon/2203090 , https://forums.unrealengine.com/t/quixel-to-fab-transition-faqs/2033839 ).

### 4.7 Erster Abgleich: Pakete auf deinen Laufwerken gegen die Bibliothek

Abgleich nach Titel (Stand 2026-09-27). „Nicht gefunden“ kann auch an abweichender Schreibweise liegen; Weg 4.2 liefert Gewissheit.

| Paket auf Platte | In Bibliothek? | Anmerkung |
|---|---|---|
| Easy Survival RPG V5 · UMSP V5.5 / V6 · ALS V4 · Lyra · MetaHumans · Electronic Nodes | ✅ | |
| Medieval Game Environment (Quixel) · Elite Landscapes Bundle · Procedural Biomes · Food Pack 01 | ✅ | |
| M5 VFX Vol2 · Realistic Starter VFX Vol 2 · Surface Footstep System · Niagara Footstep VFX | ✅ | |
| Third Person Archery · Close Combat Animset · MCO Mocap Basics · Animal Variety Pack · Infinity Blade (alle) · Medieval Dungeon · Megascans (ca. 40 Pakete) · Paragon | ✅ | |
| Voxel Plugin Free Legacy · MMO Kit Code (nur Plugin) | ✅ | |
| **Brushify** | ❌ | 21 GB auf Platte, kein Treffer |
| **Animal Pack Ultra** | ❌ | |
| Leaf Tree Forest Biome · The Forest · Swamp · Village Houses Modular · Modular medieval asset pack | ❌ | |
| Undead Pack · Modular Skeleton · Creature Devourer · Ripper Dog | ❌ | |
| Sword & Shield Animset Pro · SwordAnimsetPro · Essential Sword & Shield · Brutal Axe Shield · Bow Mocap · Archer Animset Pro · LongBow Pack · Adventure Game Animset · Resource Gathering · Ultimate Traversal · Demon Anims · FPP Melee · Open World Animset · OWLS · MocapCMU · Orca Bundle · Movement Animset Pro · Two Sword · Fight Animations · Samurai | ❌ | deckt sich mit den Weiterverbreitungs-Links im WeTransfer-Archiv und auf F: |
| Hyper Combat Framework · RPG System AIO · Survival Game Kit V2 · Modern RPG Bundle · Advanced Fishing Template · RPG Inventory & Interaction · Advanced Inventory & Weapon · SmartAI | ❌ | |
| Riverology · Oceanology · Male Mega Realistic · Hairstyles Female · Small Animal Behavior Pack | ❌ | |

**Bemerkenswert:** Deine Bibliothek enthält viele passende Pakete, die auf keiner Platte liegen und die wir direkt aus Fab laden können, z. B. Medieval Houses Modular Vol 2, Medieval Castle, Medieval Village, Fantasy Characters Pack, Quadruped Fantasy Creatures, Werewolf, Dragon Cave, Skeleton Knight Modular, Combat Magic Animations, Mega Magic VFX Bundle, Horse Starter Kit, Easy Quests, Dialogue Tree, Ultimate Farming, Weather System, Dynamic Volumetric Sky, Easy Building System V10, Replicated Building System, World Director NPC PRO, Sound Phenomenon Fantasy Orchestra, Megascans Trees, Stone Pine Forest, MAE Oak Forest, Lava Field Collections, Moab Desert, Landscape Mountains. Vollständige Liste: `docs/fab-library/owned-titles_2026-09-27.csv`.
