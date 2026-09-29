// Paket 2 Schritt 6: Halte-Punkte (Sockets) der ESRPG-Figur Jess auf die MetaHuman-Körper übertragen.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/copy_sockets.mjs [Körper-Mesh …]   (ohne Angabe: alle BodyMeshes unter /Game/MetaHumans)
// Gleiche Knochennamen (UE4/UE5-Mannequin-Konvention); Jess spine_03 (oberer Rücken, 3 Wirbel) = MetaHuman spine_05 (5 Wirbel).
// Der Editor-MCP-Server muss laufen.
const url = "http://127.0.0.1:8000/mcp";
let session = null, id = 1;
async function rpc(body) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const t = await r.text();
  if (!session) session = r.headers.get("mcp-session-id");
  const m = t.match(/data: (.*)/);
  return body.id ? JSON.parse(m ? m[1] : t) : null;
}
async function call(tool, args) {
  const r = await rpc({ jsonrpc: "2.0", id: ++id, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: "editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools", tool_name: tool, arguments: args } } });
  const text = r.result?.content?.[0]?.text ?? JSON.stringify(r);
  if (r.result?.isError) throw new Error(`${tool}: ${text}`);
  try { return JSON.parse(text).returnValue; } catch { return text; }
}
await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "sockets", version: "1" } } });
await rpc({ jsonrpc: "2.0", method: "notifications/initialized" });

const JESS = "/Game/EasySurvivalRPG/Characters/Jess/Meshes/SK_Jess.SK_Jess";
const BONE_MAP = { spine_03: "spine_05" };
const targets = process.argv.slice(2).length ? process.argv.slice(2)
  : ["/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh.SKM_MH_Ash_M_BodyMesh",
     "/Game/MetaHumans/MH_Ash_F/Body/SKM_MH_Ash_F_BodyMesh.SKM_MH_Ash_F_BodyMesh"];

const sockets = await call("get_socket_names", { mesh: JESS });
const source = [];
for (const s of sockets) {
  source.push({ name: s, bone: await call("get_socket_bone", { mesh: JESS, socket_name: s }), transform: await call("get_socket_transform", { mesh: JESS, socket_name: s }) });
}
for (const mesh of targets) {
  let existing;
  try { existing = new Set(await call("get_socket_names", { mesh })); } catch { console.log(`übersprungen (fehlt): ${mesh}`); continue; }
  for (const s of source) {
    const bone = BONE_MAP[s.bone] ?? s.bone;
    if (!existing.has(s.name)) await call("add_socket", { mesh, socket_name: s.name, bone_name: bone });
    await call("set_socket_transform", { mesh, socket_name: s.name, transform: s.transform });
  }
  const now = await call("get_socket_names", { mesh });
  console.log(`${mesh.split(".").pop()}: ${now.length} Sockets (${now.join(", ")})`);
}
