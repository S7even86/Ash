// Hammer-Menü: Rechtsklick im OFFENEN Menü schließt es (Handtest S7even 10.10. abends, Abnahme g8-hammer: „nochmal Rechtsklick
// schließt es nicht“). Das offene Menü stellt beim Überfahren seines Klick-Knopfs auf Spiel+Oberfläche um und fängt die Maus ab –
// der Rechtsklick erreicht die Figur nicht. Neu in UI_MalletMenu: OnPreviewMouseButtonDown – rechte Taste -> CloseSubMenu_BPI
// (wie Zerstören/Aufwerten), behandelt; sonst nicht behandelt (Linksklick, Segmente wie bisher).
// ESRPG-Original (Entscheidung 0009, docs/esrpg-changes.md), Sicherung Ash/Saved/VendorBackup/2026-10-10-hammer2/.
// Aufruf (Editor offen, kein Play): MSYS_NO_PATHCONV=1 node Tools/fix_mallet_rightclose.mjs
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";

const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";
const TAG = "ASH-MALLET";
const MM = "/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/UI_MalletMenu.UI_MalletMenu";

async function rpc(body, session) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const text = await r.text(); const m = text.match(/data: (.*)/);
  return { session: r.headers.get("mcp-session-id"), json: JSON.parse(m ? m[1] : text) };
}
const init = await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "ash-cli", version: "1" } } });
await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", "mcp-session-id": init.session }, body: JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) });
let id = 10;
async function call(tool, args) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: BT, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const tmp = mkdtempSync(`${tmpdir()}/ash-mallet-`);
const editorPy = (code, name) => { const f = `${tmp}/${name}.py`; writeFileSync(f, code); return execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "300"]).toString(); };
console.log(editorPy(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("${TAG}: Play läuft")
print("${TAG} kein Play")`, "guard").trim().split("\n").pop());
const graphs = (await call("list_graphs", { blueprint: { refPath: MM } })).map(g => g.refPath.split(":").pop());
if (!graphs.includes("OnPreviewMouseButtonDown")) await call("add_function_graph", { blueprint: { refPath: MM }, graph_name: "OnPreviewMouseButtonDown" });
const graph = { refPath: `${MM}:OnPreviewMouseButtonDown` };
for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
await call("write_graph_dsl", { graph, code: `(fn OnPreviewMouseButtonDown (MyGeometry MouseEvent)
  ; Ash 10.10.: Rechtsklick im offenen Hammer-Menü schließt es (wie Zerstören/Aufwerten), sonst wie ESRPG weiter
  (if (Input|PointerEvent|IsMouseButtonDown MouseEvent "RightMouseButton")
    (Interfaces|BPIPlayer|HUD|CloseSubMenuBPI(Message) (Widget|GetOwningPlayer))
    (return (Widget|EventReply|Handled))
    (else
      (return (Widget|EventReply|Unhandled)))))` });
console.log(`${TAG} UI_MalletMenu.OnPreviewMouseButtonDown geschrieben`);
console.log(editorPy(`import unreal
bp = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/UI_MalletMenu")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print("${TAG} gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))`, "save").trim().split("\n").pop());
console.log(await call("read_graph_dsl", { graph }));
