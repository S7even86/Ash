// Bilder-Spike Ich-Sicht (Paket 7 vorbereiten, 01.10.2026): Halte-Pose "Werkzeug unten rechts im Bild".
// Arbeitet NUR an der Kopie /Game/Ash/Dev/Spike/ABP_Jess_MH_FPSpike (Dev/Spike = nur lokal, nicht im Spiel).
// AnimGraph: ... Slot_9 → LocalToComponent → TwoBoneIK (rechte Hand an FPHandTarget, Ellbogen Richtung FPElbowTarget,
// beides in Weltkoordinaten, Stärke FPAlpha) → ComponentToLocal → Ausgang. SetFPHand(Target, Elbow, Alpha) setzt die
// Werte (das Foto-Skript Tools/spike_fp_look.py ruft es jedes Bild mit einem Punkt relativ zur Kamera auf).
// Aufruf (Git Bash, Editor offen, kein Play): MSYS_NO_PATHCONV=1 node Tools/spike_fp_pose.mjs
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const ABP = "/Game/Ash/Dev/Spike/ABP_Jess_MH_FPSpike.ABP_Jess_MH_FPSpike";
const VEC = { refPath: "/Script/CoreUObject.Vector" };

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
const blueprint = { refPath: ABP };
const graphNames = async () => (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());

// Variablen
const have = await call("list_variables", { blueprint });
for (const name of ["FPHandTarget", "FPElbowTarget"]) if (!have.includes(name)) await call("add_struct_variable", { blueprint, name, struct_type: VEC, container_type: null });
if (!have.includes("FPAlpha")) await call("add_variable", { blueprint, name: "FPAlpha", type_name: "float", container_type: null });
await call("compile_blueprint", { blueprint, warnings_as_errors: false });

// Setzer
if (!(await graphNames()).includes("SetFPHand")) {
  const graph = await call("add_function_graph", { blueprint, graph_name: "SetFPHand" });
  await call("add_struct_function_param", { graph, param_name: "Target", struct_type: VEC, input_param: true });
  await call("add_struct_function_param", { graph, param_name: "Elbow", struct_type: VEC, input_param: true });
  await call("add_function_param", { graph, param_name: "Alpha", param_type: "float", input_param: true });
}
{
  const graph = { refPath: `${ABP}:SetFPHand` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(fn SetFPHand (Target Elbow Alpha)
  (Variables|Default|SetFPHandTarget Target)
  (Variables|Default|SetFPElbowTarget Elbow)
  (Variables|Default|SetFPAlpha Alpha))` });
}
await call("compile_blueprint", { blueprint, warnings_as_errors: false });

// AnimGraph (einmal, auf einer frischen Kopie): Slot_9 → LocalToComponent → TwoBoneIK → ModifyBone (Handgelenk) →
// ComponentToLocal → Ausgang
const graph = { refPath: `${ABP}:AnimGraph` };
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const have2 = await call("list_variables", { blueprint });
if (!have2.includes("FPHandRot")) {
  await call("add_struct_variable", { blueprint, name: "FPHandRot", struct_type: { refPath: "/Script/CoreUObject.Rotator" }, container_type: null });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
}
if (!(await graphNames()).includes("SetFPHandRot")) {
  const g = await call("add_function_graph", { blueprint, graph_name: "SetFPHandRot" });
  await call("add_struct_function_param", { graph: g, param_name: "Rot", struct_type: { refPath: "/Script/CoreUObject.Rotator" }, input_param: true });
  await call("write_graph_dsl", { graph: { refPath: `${ABP}:SetFPHandRot` }, code: `(fn SetFPHandRot (Rot)
  (Variables|Default|SetFPHandRot Rot))` });
}
const root = { refPath: `${ABP}:AnimGraph.AnimGraphNode_Root_0` };
const ri = await info(root);
const fed = ri.input_pins[0].connected_pins?.[0]?.node?.refPath ?? "";
if (!fed.includes("AnimGraphNode_Slot_9")) {
  console.log("ASH-FPSPIKE schon umgebaut (Ausgang hängt an", fed.split(".").pop(), ")");
} else {
  const slot = { refPath: `${ABP}:AnimGraph.AnimGraphNode_Slot_9` };
  const l2c = await call("create_node", { graph, type_id: "Animation|ConvertSpaces|LocalToComponent", pos: { x: -1500, y: 900 } });
  const ik = await call("create_node", { graph, type_id: "Animation|SkeletalControls|TwoBoneIK", pos: { x: -1250, y: 900 } });
  const mb = await call("create_node", { graph, type_id: "Animation|SkeletalControls|Transform(Modify)Bone", pos: { x: -1000, y: 900 } });
  const c2l = await call("create_node", { graph, type_id: "Animation|ConvertSpaces|ComponentToLocal", pos: { x: -750, y: 900 } });
  const gT = await call("create_node", { graph, type_id: "Variables|Default|GetFPHandTarget", pos: { x: -1500, y: 1050 } });
  const gE = await call("create_node", { graph, type_id: "Variables|Default|GetFPElbowTarget", pos: { x: -1500, y: 1150 } });
  const gA = await call("create_node", { graph, type_id: "Variables|Default|GetFPAlpha", pos: { x: -1500, y: 1250 } });
  const gR = await call("create_node", { graph, type_id: "Variables|Default|GetFPHandRot", pos: { x: -1250, y: 1250 } });
  const gA2 = await call("create_node", { graph, type_id: "Variables|Default|GetFPAlpha", pos: { x: -1250, y: 1350 } });
  const [si, li, ii, mi, ci, ti, ei, ai, gri, ai2] = await Promise.all([slot, l2c, ik, mb, c2l, gT, gE, gA, gR, gA2].map(info));
  const link = async (a, ao, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ao.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });
  await link(slot, si, si.output_pins[0].name, l2c, li, "LocalPose");
  await link(l2c, li, "ComponentPose", ik, ii, "ComponentPose");
  await link(gT, ti, ti.output_pins[0].name, ik, ii, "EffectorLocation");
  await link(gE, ei, ei.output_pins[0].name, ik, ii, "JointTargetLocation");
  await link(gA, ai, ai.output_pins[0].name, ik, ii, "Alpha");
  await link(ik, ii, "Pose", mb, mi, "ComponentPose");
  await link(gR, gri, gri.output_pins[0].name, mb, mi, "Rotation");
  await link(gA2, ai2, ai2.output_pins[0].name, mb, mi, "Alpha");
  await link(mb, mi, "Pose", c2l, ci, "ComponentPose");
  await link(c2l, ci, "Pose", root, ri, "Result");
  console.log("ASH-FPSPIKE eingebaut:", ik.refPath.split(".").pop(), mb.refPath.split(".").pop());
}
await call("compile_blueprint", { blueprint, warnings_as_errors: false });
console.log("ASH-FPSPIKE fertig – jetzt Knoten-Einstellungen per Python (Tools/spike_fp_setup.py)");
