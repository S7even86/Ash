// STAND Einzelpunkt 22 (02.11.): BgPfeilZeigen sprach nach dem Wegstecken ein entferntes Teil an (auch als Meldung SetChargedState_BPI im Protokoll), AshArrowFate las die
// Lage des schon zerstörten Pfeils. Schreibt nur diese zwei Funktionen, Text aus add_bogen.mjs und add_arrow.mjs. Aufruf: node Tools/fix_bogen_gueltig.mjs (Editor offen, kein Play, danach speichern)
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
const T = "editor_toolset.toolsets.blueprint.BlueprintTools";
const env = { ...process.env, MSYS_NO_PATHCONV: "1", MCP_MAX: "400000" };
const call = (tool, args) => {
  const o = JSON.parse(execFileSync("node", ["G:/Game/Tools/mcp_call.mjs", T, tool, JSON.stringify(args)], { env, encoding: "utf8", maxBuffer: 1e8 }));
  if (o.isError) throw new Error(`${tool}: ${o.content[0].text}`);
  return JSON.parse(o.content[0].text).returnValue;
};
const schreibe = (bp, name, code) => {
  const graph = { refPath: `${bp}:${name}` };
  for (const n of call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) call("delete_node", { node: n });
  call("write_graph_dsl", { graph, code });
  call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
  console.log("ASH-GUELTIG", name, "\n" + call("read_graph_dsl", { graph }));
};
const V = n => `(Variables|Default|Get${n})`;
const NOW = "(Utilities|Time|GetGameTimeinSeconds)";
let pz = readFileSync("G:/Game/Tools/add_bogen.mjs", "utf8").match(/const PFEIL_ZEIGEN = `([\s\S]*?)`;/)[1];
pz = pz.replaceAll("${FIG}", V("Figur")).replaceAll("${NOW}", NOW).replace(/\$\{V\("(\w+)"\)\}/g, (_, n) => V(n));
schreibe("/Game/Ash/Systems/Combat/AC_AshBogen.AC_AshBogen", "BgPfeilZeigen", pz);
const af = readFileSync("G:/Game/Tools/add_arrow.mjs", "utf8").match(/writeFn\(P, "AshArrowFate", \[\], `([\s\S]*?)`\);/)[1];
if (af.includes("${")) throw new Error("AshArrowFate: Platzhalter im Text");
schreibe("/Game/Ash/Items/Arrow/BP_AshArrowProjectile.BP_AshArrowProjectile", "AshArrowFate", af);
