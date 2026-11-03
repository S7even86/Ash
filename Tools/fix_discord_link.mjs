// Platz 14 (01.11., S7even F6): BtnDiscord in UI_MainMenu und UI_PauseMenu öffnet den eigenen Ash-Discord statt des ESRPG-Servers.
import { execFileSync } from "node:child_process";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const LINK = "https://discord.gg/da2UfGsZff";
const call = (tool, args) => {
  const j = JSON.parse(execFileSync("node", ["G:/Game/Tools/mcp_call.mjs", BT, tool, JSON.stringify(args)], { env: { ...process.env, MCP_MAX: "900000" }, maxBuffer: 1 << 26 }).toString());
  const t = j?.content?.[0]?.text ?? "";
  if (j?.isError) throw new Error(`${tool}: ${t.slice(0, 600)}`);
  return JSON.parse(t).returnValue;
};
for (const name of ["UI_MainMenu", "UI_PauseMenu"]) {
  const bp = `/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/${name}.${name}`;
  const knoten = call("find_nodes", { graph: { refPath: `${bp}:EventGraph` }, title: "Launch" });
  if (knoten.length !== 1) throw new Error(`${name}: ${knoten.length} LaunchURL-Knoten`);
  const i = call("get_node_infos", { nodes: [knoten[0]] })[0];
  const n = i.input_pins.findIndex(p => p.name === "URL");
  if (n < 0) throw new Error(`${name}: Eingang URL fehlt: ${i.input_pins.map(p => p.name)}`);
  const vorher = i.input_pins[n].value;
  if (!String(vorher).includes("discord.gg")) throw new Error(`${name}: Wert unerwartet: ${vorher}`);
  call("set_pin_value", { pin: { direction: "EGPD_Input", index_id: n, node: knoten[0] }, value: LINK });
  console.log(name, vorher, "->", call("get_node_infos", { nodes: [knoten[0]] })[0].input_pins[n].value, JSON.stringify(call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false })).slice(0, 200));
}
