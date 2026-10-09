// Interface Task 2 (Paket 13), HUD-Gerüst: Blueprint-Logik von WBP_AshHUD (Kind von ESRPG UI_HUD) und BP_AshHUD (Kind von
// BP_HUD_Game) über die Blueprint-DSL des Unreal MCP. Weg A (Entscheidung 0008): ESRPG behält die Fenster-Logik, WBP_AshHUD
// verschiebt, blendet aus und färbt um – zur Laufzeit, nach dem Erzeugen.
// Seit Interface Task 3 schreibt Tools/add_hud.mjs AshBuild, AshAfterContainers, AshStyleHUD, ApplyDensity und SetCinematic neu: danach add_hud.mjs ausführen.
// Ablauf (Editor offen, kein Play, Editor-Oberfläche Englisch):
//   Tools/setup_hud_shell.py -> MSYS_NO_PATHCONV=1 node Tools/add_hud_shell.mjs -> (ruft setup_hud_shell.py zum Speichern)
//   1) WBP_AshHUD: AshBuild (Umbau, hier nur die Probe am Inventar), AshAfterContainers, Stil (Restyle, AshStyleHUD,
//      AshStyleWindows, Sweep), Fensterzustand (CurrentWindow, WatchWindows, SetWindow), Tasten (OnPreviewKeyDown -> HandleKey,
//      OpenWindowByKey, NextTab), SetCinematic, ApplyDensity, Prüf-/Konsolen-Einstieg AshOpenWindow, Messung SetSlotColumns.
//   2) BP_AshHUD: CreateHUD/InitPlayerContainers (Eltern-Aufruf aus add_function_override) -> AshHudCreated/AshContainersReady.
// Mehrfach ausführbar: jede Funktion wird geleert und neu geschrieben; der eigene Aufruf hinter dem Eltern-Aufruf nur einmal.
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";

const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";
const WBP = "/Game/Ash/UI/WBP_AshHUD.WBP_AshHUD";
const HUD = "/Game/Ash/Core/BP_AshHUD.BP_AshHUD";
const TAG = "ASH-HUDSHELL";

async function rpc(body, session) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const text = await r.text(); const m = text.match(/data: (.*)/);
  return { session: r.headers.get("mcp-session-id"), json: JSON.parse(m ? m[1] : text) };
}
const init = await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "ash-cli", version: "1" } } });
await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", "mcp-session-id": init.session }, body: JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) });
let id = 10;
async function call(tool, args, toolset = BT) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: toolset, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const tmp = mkdtempSync(`${tmpdir()}/ash-hudshell-`);
function editorPy(code, name) {
  const f = `${tmp}/${name}.py`;
  writeFileSync(f, code);
  return execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "300"]).toString();
}
async function writeFn(bp, name, code) {
  const graph = { refPath: `${bp}:${name}` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
  console.log(`${TAG} ${bp.split(".").pop()}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`${TAG} ${bp.split(".").pop()} kompiliert`); };

editorPy(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("${TAG}: Play läuft")
`, "guard");

// ---------- Bausteine ----------
// E_AshWindow-Glieder heißen intern NewEnumeratorN (Reihenfolge wie in add_ui_style.mjs)
const WINDOWS = ["None", "Inventar", "Fertigkeiten", "Tagebuch", "Karte", "Herstellen", "Handel", "Bauen", "Beute", "Dialog", "Einstellungen", "Berufe", "Zauberbuch"];
const W = name => `NewEnumerator${WINDOWS.indexOf(name)}`;
const WLIT = name => `(Utilities|Enum|LiteralenumE_AshWindow "${W(name)}")`;
const SCOPE = { HUD: "NewEnumerator0", Window: "NewEnumerator1" };
const OPEN = "(Variables|Default|GetOpenWindow)";
const IS = (a, b) => `(Utilities|Enum|Equal(Enum) ${a} ${b})`;
// geerbte ESRPG-Bauteile (Widget-Variablen von UI_HUD; Namen im Designer: InventoryContainer, CharacterInformation, HotBar …)
const UIHUD = n => `(Variables|UI_HUD|Get${n})`;
const V2 = (x, y) => `(Math|Vector2D|MakeVector2D ${x} ${y})`;
const PLACE = (slot, ax, ay, x, y, w, h) => `(Layout|CanvasSlot|SetAnchors :self ${slot} :InAnchors (Utilities|Struct|MakeAnchors :Minimum ${V2(ax, ay)} :Maximum ${V2(ax, ay)}))
  (Layout|CanvasSlot|SetAlignment :self ${slot} :InAlignment ${V2(0.0, 0.0)})
  (Layout|CanvasSlot|SetPosition :self ${slot} :InPosition ${V2(x, y)})
  (Layout|CanvasSlot|SetSize :self ${slot} :InSize ${V2(w, h)})`;
const OWNER = "(Widget|GetOwningPlayer)";
// dynamisch erzeugte ESRPG-Widgets, die der Sweep bei offenem Fenster umfärbt (UI_DraggedItem fehlt: es hat keine Widget-Variable,
// EntryOf kann es nicht öffnen – es bleibt in ESRPG-Optik, siehe 0008)
const UIDIR = "/Game/EasySurvivalRPG/Blueprints/UserInterface";
const SWEEP = ["Elements/UI_ItemToolTip", "Elements/UI_DescriptionToolTip", "Elements/UI_ToolTip", "Elements/UI_SkillToolTip",
  "Elements/UI_AbilityItemToolTip", "Elements/UI_StatusEffectToolTip", "Menus/UI_MessageBox"];
const ST_ID = "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI";

// ---------- 1) WBP_AshHUD ----------
await writeFn(WBP, "Restyle", `(fn Restyle (Root Scope)
  ; BFL_AshUI.Restyle mit dem passenden Gedächtnis: HUD-Teile in Seen (bleibt), Fenster-Teile in SeenWindow (SetWindow leert es je
  ; Öffnung, damit keine entfernten ESRPG-Widgets festgehalten werden und neue Fächer ihren Stil bekommen)
  (if ${IS("Scope", `(Utilities|Enum|LiteralenumE_AshRestyleScope "${SCOPE.HUD}")`)}
    (Class|BFLAshUI|Restyle :Root Root :Seen (Variables|Default|GetSeen) :Scope Scope)
    (else
      (Class|BFLAshUI|Restyle :Root Root :Seen (Variables|Default|GetSeenWindow) :Scope Scope))))`);
await writeFn(WBP, "AshStyleHUD", `(fn AshStyleHUD ()
  ; HUD-Teile in Ash-Optik (Task 2: Schnellleiste; Task 3 ergänzt)
  (CallFunction|Restyle :Root ${UIHUD("HotBar")} :Scope "${SCOPE.HUD}"))`);
await writeFn(WBP, "AshStyleWindows", `(fn AshStyleWindows ()
  ; Fenster in Ash-Optik (Task 2: Inventar und Figur; Task 4 ergänzt die übrigen)
  (CallFunction|Restyle :Root ${UIHUD("InventoryContainer")} :Scope "${SCOPE.Window}")
  (CallFunction|Restyle :Root ${UIHUD("CharacterInformation")} :Scope "${SCOPE.Window}"))`);
await writeFn(WBP, "AshBuild", `(fn AshBuild ()
  ; Umbau der geerbten ESRPG-Bauteile nach CreateHUD (BP_AshHUD). Abschnitt 1 (Fenster-Anordnung) ersetzt Task 4, Abschnitt 2
  ; (HUD-Teile ausblenden/anordnen) Task 3; 3–4 bleiben.
  (Development|PrintString :InString "Ash: HUD-Gerüst" :bPrintToScreen false :bPrintToLog true)
  ; 1) Anordnung – Probe-Werte des Spikes (Task 4 ersetzt sie): Inventar links oben, Figur am Mittelanker
  (bind inv (Slot|SlotasCanvasSlot :Widget ${UIHUD("InventoryContainer")}))
  ${PLACE("inv", 0.0, 0.0, 58.0, 128.0, 576.0, 820.0)}
  (bind chr (Slot|SlotasCanvasSlot :Widget ${UIHUD("CharacterInformation")}))
  ${PLACE("chr", 0.5, 0.0, -192.0, 128.0, 690.0, 820.0)}
  ; 2) Ausblenden: Minikarte (Ash zeigt einen Kompass, Task 3); SetVisibility ersetzt dabei ESRPG Bind_Minimap_Visibility
  (Widget|SetVisibility :self ${UIHUD("Minimap")} :InVisibility "Collapsed")
  ; 3) Stil
  (CallFunction|AshStyleHUD)
  (CallFunction|AshStyleWindows)
  ; 4) Tasten und Fenster-Wächter. Fokussierbar (zur Laufzeit; der Klassen-Standardwert kommt bei der Instanz nicht an, gemessen
  ; 07.10.): ESRPG OpenHUD fokussiert das HUD (SetInputModeGameAndUI), UI_HUD war nicht fokussierbar („does not support focus“).
  ; Der Wächter liest alle 0,1 s die ESRPG-Zustände: die Fenster hängen an Bindungen (Bind_*_Visibility), OnVisibilityChanged
  ; feuert dabei nicht.
  (Variables|Interaction|SetIsFocusable true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "WatchWindows" :Time 0.1 :bLooping true))`);
await writeFn(WBP, "AshAfterContainers", `(fn AshAfterContainers ()
  ; nach InitPlayerContainers (BP_AshHUD): ESRPG hat die Fächer von Inventar und Schnellleiste neu angelegt -> Stil neu
  (Utilities|Array|Clear (Variables|Default|GetSeen))
  (Utilities|Array|Clear (Variables|Default|GetSeenWindow))
  (CallFunction|AshStyleHUD)
  (CallFunction|AshStyleWindows))`);
// Achtung (09.10.): CurrentWindow und OpenWindowByKey sind hier nur die Grundfassung. Nach einem erneuten Lauf dieses Skripts
// add_windows.mjs (alle Schritte) laufen lassen – es zieht add_windows2 --phaseB --hud --fix1 und den Schritt ring selbst nach.
await writeFn(WBP, "CurrentWindow", `(fn CurrentWindow ()
  ; offenes Fenster aus den ESRPG-Zuständen (UI_HUD, Kategorie State), Vorrang: Gespräch, Handel, Behälter, Inventar, Tagebuch,
  ; Karte. Herstellen an Stationen und Bauen (Hammer-Menü) bekommen ihren Zustand mit Task 4/5.
  (if (Variables|State|GetDialogueIsOpen)
    (return "${W("Dialog")}")
    (elif (Variables|State|GetTradeIsOpen)
      (return "${W("Handel")}")
      (elif (Variables|State|GetContainerIsOpen)
        (return "${W("Beute")}")
        (elif (Variables|State|GetInventoryIsOpen)
          (return "${W("Inventar")}")
          (elif (Variables|State|GetJournalIsOpen)
            (return "${W("Tagebuch")}")
            (elif (and (Variables|State|GetMapIsOpen) (Variables|State|GetMapEnabled))
              (return "${W("Karte")}")
              (else
                (return "${W("None")}")))))))))`);
await writeFn(WBP, "WatchWindows", `(fn WatchWindows ()
  ; alle 0,1 s (AshBuild): Wechsel des offenen ESRPG-Fensters an SetWindow melden
  (bind now (CallFunction|CurrentWindow))
  (if (Utilities|Enum|NotEqual(Enum) now ${OPEN})
    (CallFunction|SetWindow :Window now)))`);
await writeFn(WBP, "SetWindow", `(fn SetWindow (Window)
  ; Fensterwechsel: Tastaturfokus aufs HUD (OnPreviewKeyDown sieht die Tasten), Fenster-Stil neu, Sweep nur solange ein Fenster
  ; offen ist
  (Variables|Default|SetOpenWindow Window)
  (Utilities|Array|Clear (Variables|Default|GetSeenWindow))
  (if ${IS("Window", WLIT("None"))}
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Sweep")
    (else
      (Widget|SetKeyboardFocus :self self)
      (CallFunction|AshStyleWindows)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Sweep" :Time 0.25 :bLooping true))))`);
await writeFn(WBP, "Sweep", `(fn Sweep ()
  ; alle 0,25 s bei offenem Fenster: dynamisch erzeugte ESRPG-Widgets (Tooltips, Meldungsfenster) in Ash-Optik; Läufe zählen
  (Variables|Default|SetSweepRuns (+ (Variables|Default|GetSweepRuns) 1))
  ${SWEEP.map(p => `(for w (Widget|GetAllWidgetsOfClass :WidgetClass "${UIDIR}/${p}.${p.split("/")[1]}_C" :TopLevelOnly false)
    (CallFunction|Restyle :Root w :Scope "${SCOPE.Window}"))`).join("\n  ")})`);
await writeFn(WBP, "CloseCurrent", `(fn CloseCurrent ()
  ; offenes Fenster schließen wie ESRPG (BPI_Player.CloseHUD_BPI am eigenen Controller -> CloseHUD als Server-RPC)
  (if (Utilities|Enum|NotEqual(Enum) ${OPEN} ${WLIT("None")})
    (Interfaces|BPIPlayer|HUD|CloseHUDBPI(Message) :self ${OWNER})))`);
await writeFn(WBP, "OpenSkills", `(fn OpenSkills ()
  ; Fertigkeiten und Berufe kommen mit Paket 9 (WBP_AshSkillsWindow); bis dahin eine HUD-Meldung. Geprüft über die
  ; Asset-Registry: kein harter Verweis, keine Ladewarnung. Paket 9 verdrahtet hier das Öffnen.
  (bind data (AssetRegistry|GetAssetByObjectPath :self (AssetRegistry|GetAssetRegistry)
    :ObjectPath (Utilities|MakeSoftObjectPath :PathString "/Game/Ash/UI/Windows/WBP_AshSkillsWindow.WBP_AshSkillsWindow")))
  (if (not (AssetData|IsValidAssetData :InAssetData data))
    (Other|AddEventMessage :Text (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key "msg_skills_later")
      :TextColor (Math|Color|LinearColorWhite))))`);
await writeFn(WBP, "OpenWindowByKey", `(fn OpenWindowByKey (Window)
  ; Fenstertaste bei offenem Fenster (und AshOpenWindow): das eigene Fenster schließt, ein anderes wechselt – wie ESRPG bei I/J/M:
  ; CloseHUD_BPI, dann Öffnen_BPI am eigenen Controller (beide als Server-RPC, in dieser Reihenfolge)
  (if ${IS("Window", OPEN)}
    (Interfaces|BPIPlayer|HUD|CloseHUDBPI(Message) :self ${OWNER})
    (else
      (switch Utilities|FlowControl|Switch|SwitchonE_AshWindow Window
        (:${W("Inventar")}
          (CallFunction|CloseCurrent)
          (Interfaces|BPIPlayer|Interactions|OpenInventoryBPI(Message) :self ${OWNER}))
        (:${W("Tagebuch")}
          (CallFunction|CloseCurrent)
          (Interfaces|BPIPlayer|HUD|OpenJournalBPI(Message) :self ${OWNER}))
        (:${W("Karte")}
          (CallFunction|CloseCurrent)
          (Interfaces|BPIPlayer|HUD|OpenMapBPI(Message) :self ${OWNER}))
        (:${W("Fertigkeiten")}
          (CallFunction|OpenSkills))))))`);
await writeFn(WBP, "NextTab", `(fn NextTab (Dir)
  ; Reiter des aktiven Fenster-Rahmens wechseln (Q zurück, E vor): Frames[OpenWindow] mit Reitern kommt mit WBP_AshWindowFrame
  ; (Task 4); bis dahin ohne Wirkung
  (return false))`);
await writeFn(WBP, "HandleKey", `(fn HandleKey (Key)
  ; Tasten bei offenem Fenster (S7even 07.10., Tabelle KeyActions): Esc und Tab schließen (Tab wie ESRPG ToggleHUD), Q/E Reiter
  ; (nie Emote-Menü), I/K/J/M eigenes Fenster zu oder wechseln, Pfeiltasten geschluckt (sonst Slate-Navigation, das HUD verlöre den
  ; Fokus); alles andere geht weiter an ESRPG. Ohne offenes Fenster und bei offenem Chat (Texteingabe) bleibt jede Taste beim
  ; Spiel bzw. beim Chat.
  ; Aktionsnummern (setup_hud_shell.py KEY_ACTIONS): 0 schließen, 1 Reiter zurück, 2 Reiter vor, 3–6 Inventar/Fertigkeiten/
  ; Tagebuch/Karte, 7 schlucken
  (bind (action found) (Utilities|Map|Find (Variables|Default|GetKeyActions) Key))
  (if (or (or ${IS(OPEN, WLIT("None"))} (not found)) (Variables|State|GetChatIsOpen))
    (return false)
    (else
      (switch int action
        (:0
          (CallFunction|OpenWindowByKey :Window ${OPEN})
          (return true))
        (:1
          (bind back (CallFunction|NextTab :Dir -1))
          (return true))
        (:2
          (bind next (CallFunction|NextTab :Dir 1))
          (return true))
        ${["Inventar", "Fertigkeiten", "Tagebuch", "Karte"].map((n, i) => `(:${i + 3}
          (CallFunction|OpenWindowByKey :Window "${W(n)}")
          (return true))`).join("\n        ")}
        (:7
          (return true))
        (:Default
          (return false))))))`);
await writeFn(WBP, "OnPreviewKeyDown", `(fn OnPreviewKeyDown (MyGeometry InKeyEvent)
  ; vor ESRPG und der Figur: Tasten bei offenem Fenster (HandleKey); was nicht behandelt wird, geht unverändert weiter
  (bind handled (CallFunction|HandleKey :Key (Input|KeyEvent|GetKey :Input InKeyEvent)))
  (if handled
    (return (Widget|EventReply|Handled))
    (else
      (return (Widget|EventReply|Unhandled)))))`);
await writeFn(WBP, "PendWindow", `(fn PendWindow (Window)
  ; Fenster über einen Zeitgeber öffnen: aus Python oder der Konsole gerufene Server-RPCs kommen sonst nicht an
  (Variables|Default|SetPendingWindow Window)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshOpenPending" :Time 0.05 :bLooping false))`);
await writeFn(WBP, "AshOpenPending", `(fn AshOpenPending ()
  (CallFunction|OpenWindowByKey :Window (Variables|Default|GetPendingWindow)))`);
await writeFn(WBP, "AshOpenWindow", `(fn AshOpenWindow (Name)
  ; nur Prüfung, Bilder und Konsole (ke * AshOpenWindow Inventar): Fenster öffnen wie mit der Taste (Name wie in E_AshWindow);
  ; "Zu" schließt das offene Fenster, unbekannte Namen tun nichts
  (if (Utilities|String|EqualExactly(String) Name "Zu")
    (CallFunction|PendWindow :Window ${OPEN})
    (else
      (for i (range 1 ${WINDOWS.length})
        (bind window (Utilities|Enum|BytetoEnumE_AshWindow (Math|Conversions|ToByte(Integer) i)))
        (if (Utilities|String|EqualExactly(String) Name (Utilities|String|EnumtoString window))
          (CallFunction|PendWindow :Window window))))))`);
await writeFn(WBP, "SetCinematic", `(fn SetCinematic (On)
  ; alles außer dem Zielpunkt aus (Vision, Schlafblende) bzw. wieder an – über die Deckkraft, damit ESRPG-Sichtbarkeits-
  ; Bindungen unberührt bleiben (Task 3 nimmt die Ash-Teile dazu)
  (bind cross ${UIHUD("CrosshairImage")})
  (for w (Widget|Panel|GetAllChildren :self (Widget|GetParent :self cross))
    (if (Utilities|Operators|NotEqual(!=) w cross)
      (Widget|SetRenderOpacity :self w :InOpacity (select On 0.0 1.0)))))`);
await writeFn(WBP, "ApplyDensity", `(fn ApplyDensity (NewDensity)
  ; HUD-Dichte Voll/Schlank/Aus (Einstellung je Rechner); Task 3 blendet die Teile je Dichte
  (Variables|Default|SetDensity NewDensity))`);
await writeFn(WBP, "SetSlotColumns", `(fn SetSlotColumns (Box Columns)
  ; Spaltenzahl eines ESRPG-Fachrasters zur Laufzeit (Messung Schritt 6a, Task 4): SlotsPerRow gilt für spätere
  ; CreateSlots/ResizeSlots, die vorhandenen Fächer werden neu eingereiht
  (Class|UIItemSlotsBox|SetSlotsPerRow :self Box :SlotsPerRow Columns)
  (bind grid (Class|UIItemSlotsBox|GetItemSlotsGridBox :self Box))
  (for i (range (Widget|Panel|GetChildrenCount :self grid))
    (bind cell (Slot|SlotasGridSlot :Widget (Widget|Panel|GetChildAt :self grid :Index i)))
    (Layout|GridSlot|SetRow :self cell :InRow (/ i Columns))
    (Layout|GridSlot|SetColumn :self cell :InColumn (Math|Integer|%(Integer) i Columns))))`);
await compile(WBP);

// ---------- 2) BP_AshHUD: eigener Aufruf hinter dem Eltern-Aufruf der Overrides ----------
const hudCall = (fn, method) => `(fn ${fn} ()
  ; nach ESRPG ${method === "AshBuild" ? "CreateHUD" : "InitPlayerContainers"}: ${method} am HUD-Widget (WBP_AshHUD)
  (bind w (Utilities|Casting|CastToWBP_AshHUD :Object (Variables|References|GetHUD))
    (:then
      (Class|WBPAshHUD|${method} :self w))
    (:CastFailed)))`;
await writeFn(HUD, "AshHudCreated", hudCall("AshHudCreated", "AshBuild"));
await writeFn(HUD, "AshContainersReady", hudCall("AshContainersReady", "AshAfterContainers"));
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pinOf = (node, dir, pins, name) => {
  const i = pins.findIndex(p => p.name === name);
  if (i < 0) throw new Error(`${TAG}: Pin ${name} fehlt (${pins.map(p => p.name)})`);
  return { direction: dir, index_id: i, node };
};
for (const [override, fn] of [["CreateHUD", "AshHudCreated"], ["InitPlayerContainers", "AshContainersReady"]]) {
  const graph = { refPath: `${HUD}:${override}` };
  const nodes = await call("find_nodes", { graph, title: "" });
  if (nodes.some(n => /K2Node_CallFunction/.test(n.refPath))) { console.log(`${TAG} BP_AshHUD.${override} -> ${fn} schon verdrahtet`); continue; }
  const parent = nodes.find(n => /CallParentFunction/.test(n.refPath));
  if (!parent) throw new Error(`${TAG}: ${override} ohne Eltern-Aufruf`);
  const node = await call("create_node", { graph, type_id: `CallFunction|${fn}`, pos: { x: 600, y: 0 } });
  const pi = await info(parent), ni = await info(node);
  await call("connect_pins", { output_pin: pinOf(parent, "EGPD_Output", pi.output_pins, "then"), input_pin: pinOf(node, "EGPD_Input", ni.input_pins, "execute") });
  console.log(`${TAG} BP_AshHUD.${override}: Eltern-Aufruf -> ${fn}`);
}
await compile(HUD);
console.log(editorPy("exec(open('G:/Game/Tools/setup_hud_shell.py', encoding='utf-8').read())", "save").trim());
