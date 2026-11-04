# Schrittliste: Ash-Bilder statt UMPS-Bilder, Funk beim Beitritt aus (H:\ASH)

Datum: 2026-11-05. Auftrag von S7even über den Koordinator, vorbereitet ohne Editor. Durchgeführt wird er vom U3-Chat zwischen zwei U3a-Aufgaben, Rahmen höchstens 30 Minuten mit einem kurzen Play-Lauf. Gelöscht wird nichts, Löschwünsche stehen unten.

Vorlage: der Einbau im alten Ash vom 08.10. (Menü-Siegel und drei Ladebilder unter `/Game/Ash/UI/Menus`, UI-Einstellungen, sRGB, ohne Mips).

## Gefunden (aus den .uasset-Dateien, ohne Editor)

| Stelle | Heute | Neu |
|---|---|---|
| Ladebildschirm (Plugin UltimateLoadingScreen, `Config/DefaultGame.ini`, `+Images=`) | 6 UMPS-Demo-Bilder `T_Demo_*`, Titel „DID YOU KNOW?“ ohne Tipps | `T_AshLoad_Wald`, `T_AshLoad_Archiv`, `T_AshLoad_Gebirge`, Titel leer |
| Logo in Lobby-Menü, Pause-Menü und Willkommen (`T_UMSELogo`, seit U2 leer) | leeres Bild | Ash-Siegel, rund freigestellt. Die Datei wird umbenannt zu `/Game/Ash/UI/Menus/T_AshMenuLogo` |
| Hintergrund von Lobby- und Pause-Menü (`T_ConcreteUI`, Betonstruktur) | Beton | dunkler linker Teil des Ash-Startmenü-Bilds |
| Bild in Kartenwahl und Spielstand-Plätzen (`T_ScreenshotTemplate_02` in `W_LevelChooser`, `W_SaveSelectorItem`) | UMPS-Screenshot | Ash-Key-Art |
| Startbild (Splash) | seit U2 Ash | – |
| **Funk beim Spielbeitritt:** `ThirdPersonCharacter` spielt beim Erscheinen `DA_SubtitledDialogue_Male_Respawn` ab („Commander, I am back online!“ – „Good to know you are still alive, over.“, Ton `WAV_Dialogue_Respawn_*`) | läuft bei jedem Erscheinen | Aufruf abklemmen |
| **Funk in der Lobby:** `BP_LobbyController` spielt `WAV_Monologue_Commander_Welcome` über `PlaySound2D` | läuft beim Lobby-Start | Ton auf None setzen |

Die fertigen Bilder liegen im Notizordner: `C:/Users/s7eve/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/side-session-notes/local_3a099ebe-8561-4e0e-bffe-68a786f27288/ladebilder/`. Dateiname = Ziel-Asset.
- `T_AshLoad_Wald.png`, `T_AshLoad_Archiv.png`, `T_AshLoad_Gebirge.png` (1672 × 941)
- `T_UMSELogo.png` (512², Siegel rund freigestellt)
- `T_ConcreteUI.png` (635 × 941)
- `T_ScreenshotTemplate_02.png` (Key-Art 1672 × 941)

Quelle sind die Bilder in `G:/Game/docs/concept-art` (S7even 07.10.).

## Schritte

0. Vor jedem Skript: Play aus, keine ungespeicherten Pakete.

1. **Bilder einspielen** (Skript unten, rund 1 Minute):
   - drei Ladebilder neu nach `/Game/Ash/UI/Menus`
   - drei vorhandene Texturen mit gleichem Namen und Pfad ersetzen
   - danach `T_UMSELogo` nach `/Game/Ash/UI/Menus/T_AshMenuLogo` umbenennen
   - Prüfung: Das Skript meldet sechs Mal OK und „UNGESPEICHERT 0“.

2. **Config** (`H:/ASH/Config/DefaultGame.ini`, Abschnitt `ULSLoadingScreenSettings`):
   - die sechs Zeilen `+Images=/Game/Ash/Shared/BaseAssets/Assets/Art/UI/T_Demo_*` ersetzen durch:
     ```
     +Images=/Game/Ash/UI/Menus/T_AshLoad_Wald.T_AshLoad_Wald
     +Images=/Game/Ash/UI/Menus/T_AshLoad_Archiv.T_AshLoad_Archiv
     +Images=/Game/Ash/UI/Menus/T_AshLoad_Gebirge.T_AshLoad_Gebirge
     ```
   - `TipTitle=NSLOCTEXT("ULSLoadingScreen", "TipTitle", "")` setzen.
   - Der Standalone-Start liest die Datei neu ein, ein Neustart des Editors ist nicht nötig.

3. **Funk beim Beitritt abklemmen** (Blueprint-DSL, 5–10 Minuten):
   - In `/Game/Ash/Core/ThirdPersonCharacter` den Knoten suchen, der `DA_SubtitledDialogue_Male_Respawn` abspielt. Suchhilfe im Skript unten, Teil B. Den Exec-Eingang trennen und die Kette dahinter direkt verbinden. Den Knoten nicht löschen. Kompilieren, speichern.
   - In `/Game/Ash/Core/BP_LobbyController` am `PlaySound2D`-Knoten mit `WAV_Monologue_Commander_Welcome` den Ton auf None setzen. Kompilieren, speichern.
   - Prüfung: Beide kompilieren ohne neuen Fehler. Der Zeitlupen-Fehler in `BP_AIBase` ist alt.

4. **Sicherung:** `T_ConcreteUI` und `T_ScreenshotTemplate_02` liegen in `Ash/Shared/BaseAssets` und damit nicht im Git. Danach:
   ```
   robocopy "H:\ASH\Content\Ash\Shared\BaseAssets" "H:\ASH_Sicherung\Ash\Shared\BaseAssets" /MIR /R:1 /W:1 /NFL /NDL /NP /MT:8
   ```

5. **Kurzer Play-Lauf:** „Standalone Game“ starten.
   - Ladebild zeigt Ash
   - Lobby mit Siegel, ohne Kommandanten-Funk
   - Start ins Spiel ohne „back online“
   - Esc zeigt das Pause-Menü mit Siegel

   Ein Lauf, zwei bis drei Minuten.

6. **Commit** in `s7games/Ash`: „Ash-Ladebilder, Menü-Siegel, Funk beim Beitritt aus“, mit `.uasset`-Dateien und `Config/DefaultGame.ini`, dann Push.

## Skript für den Editor (über `G:/Game/Tools/ue_remote.py`)

```python
# Teil A: Ash-Bilder einspielen. Teil B: Funk-Stellen in der DSL zeigen (nur lesen).
import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit("Play läuft")
SRC = r"C:/Users/s7eve/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/side-session-notes/local_3a099ebe-8561-4e0e-bffe-68a786f27288/ladebilder/"
ART = "/Game/Ash/Shared/BaseAssets/Assets/Art/UI"
JOBS = [("T_AshLoad_Wald", "/Game/Ash/UI/Menus"), ("T_AshLoad_Archiv", "/Game/Ash/UI/Menus"), ("T_AshLoad_Gebirge", "/Game/Ash/UI/Menus"),
        ("T_UMSELogo", ART), ("T_ConcreteUI", ART), ("T_ScreenshotTemplate_02", ART)]
tasks = []
for name, path in JOBS:
    t = unreal.AssetImportTask(); t.filename = SRC + name + ".png"; t.destination_path = path; t.destination_name = name
    t.replace_existing = True; t.automated = True; t.save = False; tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for name, path in JOBS:
    tex = unreal.load_asset(f"{path}/{name}")
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property("srgb", True)
    print("OK" if unreal.EditorAssetLibrary.save_asset(f"{path}/{name}", only_if_is_dirty=False) else "FEHLER", name)
print("Umbenannt:", unreal.EditorAssetLibrary.rename_asset(ART + "/T_UMSELogo", "/Game/Ash/UI/Menus/T_AshMenuLogo"))
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("UNGESPEICHERT", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
# Teil B
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
for bp_path, needle in [("/Game/Ash/Core/ThirdPersonCharacter", "Respawn"), ("/Game/Ash/Core/BP_LobbyController", "Welcome")]:
    bp = unreal.load_asset(bp_path)
    for g in BT.list_graphs(bp):
        t = BT.read_graph_dsl(g); i = t.find(needle)
        while i >= 0:
            print("==", bp_path.split("/")[-1], g.get_name(), "::", t[max(0, i-300):i+150].replace("\n", " | ")); i = t.find(needle, i+1)
```

Hinweis: `T_UMSELogo` hat in Lobby und Pause vielleicht ein anderes Seitenverhältnis. Steht das Siegel verzerrt da, am Image-Knoten „Size to Content“ setzen oder die Größe quadratisch machen. Das ist nur Optik und kein Grund, den Lauf abzubrechen.

## Prüfpunkte (für die U3a-Handtest-Seite oder eine eigene kleine Seite)

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| L1 | Standalone, Ladebildschirm | Play-Menü › „Standalone Game“ | Ladebild Wald, Archiv oder Gebirge, kein UMPS-Demo-Bild, kein „DID YOU KNOW?“ |
| L2 | Lobby | Nach dem Laden ins Lobby-Menü | Ash-Siegel statt Logo, dunkler Ash-Hintergrund statt Beton, kein Funk des Kommandanten |
| L3 | Spielstand wählen | Lobby › Spiel starten oder laden | Bild in Spielstand und Kartenwahl ist Ash-Key-Art |
| L4 | Beitritt | ins Spiel starten | kein „Commander, I am back online!“, kein Funk-Ton |
| L5 | Pause | in der Welt Esc (nur im Standalone) | Pause-Menü mit Siegel und Ash-Hintergrund |
| L6 | Koop | Play mit 2 Spielern, Listen Server | Auch der Gast hört beim Beitritt keinen Funk |

## Löschwünsche für S7even (gesammelt, nichts gelöscht)
- `DA_SubtitledDialogue_Male_Respawn` mit `WAV_Dialogue_Respawn_01` und `WAV_Dialogue_Respawn_Female_01`. Erst wenn klar ist, dass das Erscheinen keinen anderen Satz braucht.
- `WAV_Monologue_Commander_Welcome`
- die Ladebilder `T_Demo_*` (39 Stück in `Art/UI`). Vorher prüfen, ob das Tutorial-Fenster `W_Tutorial` sie nutzt.
- `T_Dreamriselogo`, `T_Dreamrise_Info_01`, `T_Fablogo_UI`, `T_Discord_UI` (nur in ausgeblendeten Fenstern genutzt), `T_DRProfile_UI`

## Nachtrag (Koordinator 05.11. nachts, S7even bestätigt morgen, umkehrbar): Fallschirm-Landung abschalten
Ein moderner Absprung passt nicht zu Ash. Abschalten, nicht löschen.
- **Ort:** `/Game/Ash/Core/ThirdPersonCharacter`. Dort stehen „Toggle Parachute Effects“, die Variablen „Parachute Mesh“ und „Parachute Sound“ und der Sockel `ParachuteSocket`. Ein Gegenstand „Parachute“ steht in `DT_ItemData`.
- **Schritt 3b:**
  - Im Skript Teil B die Liste der Suchwörter um `("/Game/Ash/Core/ThirdPersonCharacter", "Parachute")` und `("/Game/Ash/Core/SurvivalGamemode", "Parachute")` ergänzen.
  - Die Stelle suchen, an der der Absprung beginnt, also wo der Spieler in der Luft erscheint und der Fallschirm aufgeht.
  - Dort abschalten, mit dem kleinsten Eingriff:
    - Kommt der Absprung über einen Schalter oder eine Variable (zum Beispiel „Spawn with Parachute“ oder eine Fallhöhe), diesen auf aus stellen.
    - Sonst den Exec-Eingang vor „Toggle Parachute Effects“ trennen und die Kette überbrücken, sodass der Spieler normal auf dem Boden erscheint.
  - Nichts löschen. Kompilieren, speichern.
- **Prüfung:** Beim Beitritt erscheint der Spieler am Boden, ohne Fallschirm-Ton und ohne Fallschirm-Modell. Auch der Gast im Koop.
- **Prüfpunkt L7:** Beitritt in der Testwelt. Erwartet: kein Absprung, kein Fallschirm, der Spieler steht am PlayerStart.
- **Löschwunsch (später):** Fallschirm-Modelle, Fallschirm-Töne und der Gegenstand „Parachute“ (`SM_Parachute`, `SK_*_Parachute_Backpack`, `CUE_Parachute`, `WAV_Parachute*`, `T_Demo_Parachute`).

## Nachtrag 2 (05.11. nachts, aus dem Plan Tester-Build): Paketnamen als sichtbarer Text
Startbild und Programmsymbol sind schon erledigt, ohne Editor (H:\ASH `817ce68`):
- `Content/Splash/Splash.png` zeigt jetzt das Ash-Bild ohne „EDITOR“. `EdSplash.png` behält ihn.
- `Build/Windows/Application.ico` ist das Ash-Symbol aus G:\Game.

Für U3 im Editor bleiben die Widgets, die UMPS-Namen als Text tragen. Die Texte stecken in den Paketen und kommen sonst mit ins Spiel, auch wenn das Widget ausgeblendet ist.

| Widget | Text | Schritt |
|---|---|---|
| `/Game/Ash/UI/W_Minimap` | „VERIFY UMSE AT dreamrisestudios.com“ | Text leeren |
| `/Game/Ash/UI/W_PlayerStats` | „VERIFY UMSE AT dreamrisestudios.com“ | Text leeren |
| `/Game/Ash/UI/Lobby/W_LobbyMenu` | „UMSE: Missing FREE Steam Integration“ | Text leeren |
| `/Game/Ash/UI/W_Watermark` | „ULTIMATE MULTIPLAYER SURVIVAL ENGINE DEMO“, „Developed by Dreamrise Studios“, Link | Texte leeren. Seit U2 ist das Widget ausgeblendet |
| `/Game/Ash/UI/W_Promo` | „PURCHASE UMSE“, Discord, Fab-Links | Texte leeren. Seit U2 ausgeblendet |
| `/Game/Ash/UI/W_WelcomeInfo`, `/Game/Ash/UI/Lobby/W_Credits` | Dreamrise-Texte und Links | Texte leeren. Seit U2 ausgeblendet. Ash-Credits kommen in U4b |

Weg, 10–15 Minuten:
1. Zuerst per Skript versuchen:
   ```python
   bp = unreal.load_asset(p)
   tree = bp.get_editor_property("widget_tree")
   ```
   Dann alle `TextBlock` und `RichTextBlock` durchgehen, deren Text „UMSE“, „UMSP“, „Dreamrise“ oder „Ultimate Multiplayer“ enthält. Text auf "" setzen, kompilieren, speichern.
2. Gibt Python den `widget_tree` nicht her, im UMG-Designer von Hand: Text auswählen, Feld leeren.
3. Steht ein Link als String-Variable im Graph, zum Beispiel ein „Open URL“-Knopf, den Standardwert der Variable leeren. Knoten nicht löschen.

Prüfung ohne Editor danach:
```
grep -rla -i "UMSE\|Dreamrise\|Ultimate Multiplayer" H:/ASH/Content/Ash/UI
```
Übrig bleiben dürfen nur Import-Angaben in Modellen und Texturen.
