const url = "http://127.0.0.1:8000/mcp";
const [name, argsJson] = [process.argv[2], process.argv[3] || "{}"];
async function rpc(body, session) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const text = await r.text(); const m = text.match(/data: (.*)/);
  return { session: r.headers.get("mcp-session-id"), json: JSON.parse(m ? m[1] : text) };
}
const init = await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "ash-cli", version: "1" } } });
await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", "mcp-session-id": init.session }, body: JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) });
const res = await rpc({ jsonrpc: "2.0", id: 2, method: "tools/call", params: { name, arguments: JSON.parse(argsJson) } }, init.session);
console.log(JSON.stringify(res.json.result ?? res.json.error).slice(0, Number(process.env.MCP_MAX || 4000)));
