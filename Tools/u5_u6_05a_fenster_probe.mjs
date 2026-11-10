// U5 u6.5a (10.11. nachts): kleine Probe für das Creator-Band über den MCP-Server des H:\ASH-Editors (Weg laut STAND Frage 9):
//   WBP_AshCharacterPick neu unter /Game/Ash/UI/Lobby (UserWidget), Wurzel + Titel „Appearance“ + eine Zeile
//   „HEAD ‹ K1 ›“ (FRow0: FLabelBox0>FLabel0, FPrev0>FPrevText0, FVal0, FNext0>FNextText0), kompilieren, Baum zurücklesen.
//   Erst wenn das Rücklesen stimmt, folgt das ganze Band (u6.5). Nichts wird gespeichert – speichern per ue_remote (save_asset) im Anschluss.
// Aufruf: node Tools/u5_u6_05a_fenster_probe.mjs   (Editor offen, kein Play, Englisch)   → Zeilen ASH-U6-05a
const url = "http://127.0.0.1:8000/mcp";
const UMG = "UMGToolSet.UMGToolSet", OT = "editor_toolset.toolsets.object.ObjectTools";
const TAG = "ASH-U6-05a";
const DIR = "/Game/Ash/UI/Lobby", NAME = "WBP_AshCharacterPick", B = `${DIR}/${NAME}.${NAME}`;
async function rpc(body, session) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const text = await r.text(); const m = text.match(/^data: (.*)$/m);
  return { session: r.headers.get("mcp-session-id"), json: JSON.parse(m ? m[1] : text) };
}
const init = await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "ash-cli", version: "1" } } });
await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", "mcp-session-id": init.session }, body: JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) });
let id = 10;
async function call(tool, args, toolset = UMG) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: toolset, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const PAD = (l, t, r, b, extra = {}) => ({ padding: { left: l, top: t, right: r, bottom: b }, ...extra });
const DECO = { visibility: "HitTestInvisible" }, NOHIT = { visibility: "SelfHitTestInvisible" }, MID_V = { verticalAlignment: "VAlign_Center" };
const GROW = { size: { value: 1.0, sizeRule: "Fill" } };
const SIZE = w => ({ widthOverride: w, bOverride_WidthOverride: true });

const vorhanden = (await call("ListWidgetBlueprints", { folderPath: DIR })) || [];
if (!JSON.stringify(vorhanden).includes(NAME)) {
  await call("CreateWidgetBlueprint", { folderPath: DIR, assetName: NAME, parentClass: { refPath: "/Script/UMG.UserWidget" } });
  console.log(`${TAG} angelegt ${B}`);
} else console.log(`${TAG} vorhanden ${B}`);
const tree = async () => (await call("GetWidgets", { widgetBlueprint: { refPath: B } })).widgets;
let ws = await tree();
const find = n => ws.find(w => w.widgetName === n);
const spec = [
  ["VerticalBox", "Root", null, NOHIT, null, true],
  ["TextBlock", "Titel", "Root", { text: "Appearance", ...DECO }, PAD(0, 0, 0, 16), true],
  ["HorizontalBox", "FRow0", "Root", NOHIT, PAD(0, 1, 0, 1), true],
  ["SizeBox", "FLabelBox0", "FRow0", { ...SIZE(150), ...DECO }, MID_V],
  ["TextBlock", "FLabel0", "FLabelBox0", { text: "HEAD", ...DECO }, PAD(10, 0, 10, 0, MID_V), true],
  ["Button", "FPrev0", "FRow0", null, MID_V, true],
  ["TextBlock", "FPrevText0", "FPrev0", { text: "‹", ...DECO }, PAD(10, 0, 10, 0), true],
  ["TextBlock", "FVal0", "FRow0", { text: "K1", justification: "Center", ...DECO }, PAD(10, 0, 10, 0, { ...MID_V, ...GROW }), true],
  ["Button", "FNext0", "FRow0", null, MID_V, true],
  ["TextBlock", "FNextText0", "FNext0", { text: "›", ...DECO }, PAD(10, 0, 10, 0), true]];
for (const [cls, name, parent, props, slot, isVar] of spec) {
  if (!find(name)) {
    await call("AddWidget", { widgetBlueprint: { refPath: B }, widgetClass: { refPath: `/Script/UMG.${cls}` }, widgetDisplayName: name, ...(parent ? { parentWidget: find(parent).widget } : {}) });
    ws = await tree();
  }
  const w = find(name);
  if (!w) throw new Error(`${TAG}: ${name} nicht angelegt`);
  if (props) await call("set_properties", { instance: w.widget, values: JSON.stringify(props) }, OT);
  if (slot && w.slot && w.slot !== "None") await call("set_properties", { instance: w.slot, values: JSON.stringify(slot) }, OT);
  if (isVar && !w.bIsVariable) await call("ToggleWidgetAsVariable", { widgetBlueprint: { refPath: B }, widget: w.widget, bIsVariable: true });
}
await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: B } });
ws = await tree();
const zeile = w => `${w.widgetName}(${String(w.widgetClass?.refPath ?? w.widgetClass ?? "").split(".").pop()}${w.parent ? "<" + String(JSON.stringify(w.parent)).match(/WidgetTree\.(\w+)/)?.[1] : ""})`;
console.log(`${TAG} Baum ${ws.length}: ${ws.map(zeile).join(" ")}`);
const muss = spec.map(s => s[1]);
const fehlt = muss.filter(n => !find(n));
const txt = {}; for (const n of ["Titel", "FLabel0", "FVal0", "FPrevText0", "FNextText0"]) txt[n] = await call("get_properties", { instance: find(n).widget, properties: ["Text"] }, OT).catch(e => String(e).slice(0, 80));
console.log(`${TAG} Texte ${JSON.stringify(txt).slice(0, 400)}`);
console.log(`${TAG} ${fehlt.length ? "FAILED fehlt " + fehlt.join(",") : "PASSED Probe-Fenster steht (ungespeichert)"}`);
