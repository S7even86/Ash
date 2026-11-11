// Kopf (rpc/call/info/pin/idx/link) aus gasp_bewegung.mjs.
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
async function call(tool, args, toolset = BT) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: toolset, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const link = async (a, ao, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ao.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });

// ESRPG-Schrift in Ash-Fenstern durch die Ash-Schrift ersetzen (Bericht docs/analysis/2026-10-14-esrpg-schrift-design-reste.md, Abschnitt 1).
// Jede Eigenschaft „font“ (Textblöcke) bzw. „widgetStyle.font“ (Eingabefelder) mit F_ESRPG -> F_AshSourceSans „Regular“, Größe bleibt.
// Aufruf (Ash offen, kein Play): MSYS_NO_PATHCONV=1 node Tools/ui_schrift_tausch.mjs [pruefen]
const UMG = "UMGToolSet.UMGToolSet", OT = "editor_toolset.toolsets.object.ObjectTools";
const ASH = "/Game/Ash/UI/Style/F_AshSourceSans.F_AshSourceSans";
const WBS = ["WBP_AshLumenOption", "WBP_AshProfessions", "WBP_AshWaterStorageContainer", "WBP_AshWellContainer", "WBP_AshWorkbenchContainer"]
  .map(n => `/Game/Ash/UI/${n}.${n}`);
const nur = process.argv[2] === "pruefen";
let rest = 0;
for (const W of WBS) {
  const ws = (await call("GetWidgetDescription", { widgetBlueprint: { refPath: W }, maxDepth: 30 }, UMG)).widgets.map(w => w.widgetName);
  let n = 0;
  for (const name of ws) {
    const inst = { refPath: `${W}:WidgetTree.${name}` };
    for (const prop of ["font", "widgetStyle"]) {
      let v;
      try { v = JSON.parse(await call("get_properties", { instance: inst, properties: [prop] }, OT))[prop]; } catch { continue; }
      const f = prop === "font" ? v : v?.font;
      if (!f || !/F_ESRPG/.test(JSON.stringify(f.fontObject || ""))) continue;
      n++;
      if (nur) continue;
      Object.assign(f, { fontObject: ASH, typefaceFontName: "Regular" });
      await call("set_properties", { instance: inst, values: JSON.stringify({ [prop]: v }) }, OT);
    }
  }
  if (!nur) await call("compile_blueprint", { blueprint: { refPath: W }, warnings_as_errors: false });
  rest += n;
  console.log("ASH-SCHRIFT", W.split(".").pop(), nur ? "ESRPG-Schrift noch" : "ersetzt", n);
}
console.log("ASH-SCHRIFT gesamt", rest);
