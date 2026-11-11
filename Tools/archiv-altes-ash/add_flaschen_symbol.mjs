// Glasflasche (02.11., S7even „wenn sie voll ist brauch sie auch ein gefüllt symbol“): das Symbol kommt dort, wo ESRPG es setzt, in UI_ItemSlot.UpdateItemIcon und UI_ItemToolTip.UpdateIcon:
// Usable_WaterJar ab 1 Ladung das Voll-Symbol, sonst das Tabellen-Symbol. (Erster Weg über BFL_AshUI.StyleSlot griff nur in der Schnellleiste, darum schreibt das Skript StyleSlot wieder wie in add_windows.mjs.)
// Mehrfach ausführbar. Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_flaschen_symbol.mjs   (Editor offen, kein Play). Speichern danach: Tools/glasflasche_tabelle.py speichern.
import { readFileSync } from "node:fs";
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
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
const BFL = "/Game/Ash/Core/BFL_AshUI.BFL_AshUI";
const EL = "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/";
const VOLL = "/Game/Ash/UI/Icons/T_AshIcon_Usable_WaterJar_Voll.T_AshIcon_Usable_WaterJar_Voll";
const WENN_VOLL = x => `(if (and (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) (ItemsLibrary|Property|GetItemID :Item ${x})) "Usable_WaterJar") (> (ItemsLibrary|Property|GetItemCharges :Item ${x}) 0))
      (CallFunction|AshSetIcon :Texture "${VOLL}"))`;

// AshSetIcon(Texture): die DSL kennt SetBrushFromTexture nur als Border-Knoten, darum einmal von Hand den Image-Knoten verdrahten (wie add_hud.mjs SetImageTexture)
async function hilfe(bp, getter, passt) {
  const graphen = await call("list_graphs", { blueprint: { refPath: bp } });
  if (graphen.some(g => g.refPath.endsWith(":AshSetIcon"))) return;
  const graph = await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: "AshSetIcon" });
  await call("add_object_function_param", { graph, param_name: "Texture", object_class: { refPath: "/Script/Engine.Texture2D" }, input_param: true });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const nr = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt (${pins.map(p => p.name)})`); return i; };
  const entry = (await call("find_nodes", { graph, title: "" })).find(n => /FunctionEntry/.test(n.refPath));
  const ei = await info(entry);
  const node = await call("create_node", { graph, type_id: "Appearance|SetBrushfromTexture", pos: { x: 400, y: 0 }, declaring_class: { refPath: "/Script/UMG.Image" } });
  const ni = await info(node);
  const get = await call("create_node", { graph, type_id: getter, pos: { x: 100, y: 200 } });
  const gi = await info(get);
  const OUT = "EGPD_Output", IN = "EGPD_Input";
  await call("connect_pins", { output_pin: { direction: OUT, index_id: nr(ei.output_pins, "then"), node: entry }, input_pin: { direction: IN, index_id: nr(ni.input_pins, "execute"), node } });
  await call("connect_pins", { output_pin: { direction: OUT, index_id: nr(ei.output_pins, "Texture"), node: entry }, input_pin: { direction: IN, index_id: nr(ni.input_pins, "Texture"), node } });
  await call("connect_pins", { output_pin: { direction: OUT, index_id: 0, node: get }, input_pin: { direction: IN, index_id: nr(ni.input_pins, "self"), node } });
  await call("set_pin_value", { pin: { direction: IN, index_id: nr(ni.input_pins, "bMatchSize"), node }, value: passt });
  await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
  console.log(`ASH-FLASCHE ${bp.split(".").pop()}.AshSetIcon angelegt`);
}

async function neu(pfad, code) {
  const graph = { refPath: pfad };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
}
const SLOT = `${EL}UI_ItemSlot.UI_ItemSlot`, TIP = `${EL}UI_ItemToolTip.UI_ItemToolTip`;
await hilfe(SLOT, "Variables|UI_ItemSlot|GetIcon", "true");
await hilfe(TIP, "Variables|UI_ItemToolTip|GetItemIcon", "false");
// Wortlaut der ESRPG-Funktionen, SetBrushFromTexture über AshSetIcon, je eine Zeile WENN_VOLL ergänzt
await neu(`${SLOT}:UpdateItemIcon`, `(fn UpdateItemIcon ()
  (bind _icon (Variables|UI_ItemSlot|GetIcon))
  (bind _itemdata (Variables|State|GetItemData))
  (if (ItemsLibrary|State|ItemIsValid _itemdata)
    (bind _output_get (Variables|Default|SetLocalIcon (ItemsLibrary|Property|GetItemIcon _itemdata)))
    (CallFunction|AshSetIcon :Texture _output_get)
    ${WENN_VOLL("_itemdata")}
    (Appearance|SetBrushTintColor _icon (Variables|Settings|GetCommonBrushTint))
    (else
      (bind _output_get (Variables|Default|SetLocalIcon (Variables|Settings|GetBackgroundTexture)))
      (CallFunction|AshSetIcon :Texture _output_get)
      (Appearance|SetBrushTintColor _icon (Variables|Settings|GetBlackboardBrushTint))))
  (if (Utilities|IsValidClass (Utilities|GetClass (Variables|Default|GetLocalIcon)))
    (Widget|SetVisibility (Variables|UI_ItemSlot|GetIcon) "Visible")
    (else
      (Widget|SetVisibility (Variables|UI_ItemSlot|GetIcon) "Hidden"))))
`);
await call("compile_blueprint", { blueprint: { refPath: SLOT }, warnings_as_errors: false });
console.log("ASH-FLASCHE UI_ItemSlot.UpdateItemIcon geschrieben");
await neu(`${TIP}:UpdateIcon`, `(fn UpdateIcon ()
  (CallFunction|AshSetIcon :Texture (ItemsLibrary|Property|GetItemIcon (Variables|Default|GetItemData)))
  ${WENN_VOLL("(Variables|Default|GetItemData)")})
`);
await call("compile_blueprint", { blueprint: { refPath: TIP }, warnings_as_errors: false });
console.log("ASH-FLASCHE UI_ItemToolTip.UpdateIcon geschrieben");
const m = readFileSync("G:/Game/Tools/add_windows.mjs", "utf8").match(/writeFn\(BFL, "StyleSlot", `([\s\S]*?)`\);/);
if (!m || m[1].includes("${") || m[1].includes("WaterJar")) throw new Error("StyleSlot in add_windows.mjs unerwartet");
await neu(`${BFL}:StyleSlot`, m[1]);
await call("compile_blueprint", { blueprint: { refPath: BFL }, warnings_as_errors: true });
console.log("ASH-FLASCHE StyleSlot wieder ohne Flasche");
