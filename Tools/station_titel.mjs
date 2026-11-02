// Stationsfenster (02.11.): WBP_AshStationBox.Refresh kannte nur vier Stationen, alle anderen zeigten „By hand“. Schreibt nur diese eine Funktion neu
// (Liste wie STATIONS in add_windows.mjs). Speichern: danach per ue_remote nur dieses Paket. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/station_titel.mjs
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
async function rpc(body, session) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const text = await r.text(); const m = text.match(/data: (.*)/);
  return { session: r.headers.get("mcp-session-id"), json: JSON.parse(m ? m[1] : text) };
}
const init = await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "ash-cli", version: "1" } } });
await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", "mcp-session-id": init.session }, body: JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) });
let id = 2;
async function call(tool, args) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: BT, tool_name: tool, arguments: args } } }, init.session);
  const c = JSON.stringify(res.json.result?.content ?? res.json.error ?? res.json).slice(0, 600);
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  return c;
}
const ST_ID = "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI";
const MGR = "/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent.BP_PlayerManagerComponent_C";
const STATIONS = [["Workbench", "st_workbench"], ["Campfire", "st_campfire"], ["Furnace", "st_furnace"], ["Mortar", "st_mortar"], ["Anvil", "st_anvil"], ["TailorBench", "st_tailorbench"], ["TanningRack", "st_tanningrack"], ["CharcoalKiln", "st_charcoalkiln"], ["BeeSkep", "st_beeskep"], ["MasonBench", "st_masonbench"], ["AlchemyTable", "st_alchemytable"], ["PressBarrel", "st_pressbarrel"], ["MillStone", "st_millstone"]];
const kette = STATIONS.reduceRight((rest, [teil, key]) => `(select (Utilities|String|Contains :SearchIn cname :Substring "${teil}") "${key}" ${rest})`, '"st_body"');
const titel = `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key key)`;
const code = `(fn Refresh ()
  (bind mgr (Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self (Widget|GetOwningPlayer) :ComponentClass "${MGR}"))
    (:then
      (bind craft (Class|BPPlayerManagerComponent|GetCurrentCraftingComponent :self mgr))
      (if (Utilities|IsValidClass (Utilities|GetClass craft))
        (bind station (Components|GetOwner :self craft))
        (bind cname (Utilities|GetObjectName :Object station))
        (bind key ${kette})
        (Widget|SetText(Text) :self (Variables|WBP_AshStationBox|GetStationName) :InText (Utilities|Text|TexttoUpper ${titel}))
        (Variables|Default|SetStationTitle ${titel})
        (CallFunction|ShowWorker :Station station)
        (CallFunction|ShowFuel :Station station)))
    (:CastFailed)))`;
console.log(await call("write_graph_dsl", { graph: { refPath: "/Game/Ash/UI/Windows/WBP_AshStationBox.WBP_AshStationBox:Refresh" }, code }));
