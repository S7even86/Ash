// Server-Befehl (Run on Server, Reliable) an einem Custom Event setzen – Paket 7a Task 1 (04.10.2026).
// Weder der Blueprint-DSL noch Python (Eigenschaft FunctionFlags ist gesperrt) können das. Der Weg führt über die
// Editor-Oberfläche: Blueprint öffnen, Ereignis-Knoten im Graphen anklicken, im Details-Feld „Replicates“ auf
// „Run on Server“ und „Reliable“ anhaken, kompilieren, speichern (Slate-Werkzeuge des Unreal MCP).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/ash_rpc.mjs <BlueprintPfad ohne .Name> <EventName> [--multicast]   (Multicast: an alle, unzuverlässig)
//   z. B. node Tools/ash_rpc.mjs /Game/Ash/Characters/Player/BP_AshPlayerCharacter AshServerDodge
// Als Modul: import { makeServerEvent } from "./ash_rpc.mjs"
// Prüfen lässt sich ein Server-Befehl nur, wenn er im Spielablauf ausgelöst wird (Timer), nicht direkt aus Python –
// Python läuft außerhalb des Netz-Zusammenhangs des Client-Fensters (Tools/check_server_rpc.py).
import { execFileSync } from "node:child_process";
import { writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const SLATE = "SlateInspectorToolset.SlateInspectorToolset";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const TMP = process.env.TEMP || "C:/Windows/Temp";

function mcp(toolset, tool, args) {
  const out = execFileSync("node", ["G:/Game/Tools/mcp_call.mjs", toolset, tool, JSON.stringify(args)],
    { env: { ...process.env, MCP_MAX: "9000000" }, maxBuffer: 64 * 1024 * 1024 }).toString();
  const j = JSON.parse(out);
  const t = j?.content?.[0]?.text ?? out;
  // 14.10.: harmlose Meldungen der Vorschaubild-Figur (TRASH_AC_AshCameraMode, Lehre Tools/add_kampf.mjs) sind kein Fehler –
  // daran scheiterte das Häkchen-Setzen, sobald die Spielfigur einmal kompiliert war
  if (j?.isError && String(t).split("\n").filter(Boolean).every(z => /Attempted to access TRASH_|Accessed None trying to read .*BP_AshPlayerCharacter/.test(z))) return null;
  if (j?.isError) throw new Error(`${tool}: ${t.slice(0, 400)}`);
  try { return JSON.parse(t).returnValue; } catch { return t; }
}

function snapshot() {
  execFileSync("node", ["-e", "setTimeout(()=>0,400)"]);   // Oberflächen-Baum frischt alle ~100 ms auf (12.10.: sonst veraltete Zeilen)
  mcp(SLATE, "Observe", { ref: "", maxDepth: 120 });
  return String(mcp(SLATE, "Snapshot", { ref: "", maxDepth: 120 })).split(/\r?\n/);
}

function editorPy(code) {
  const f = `${TMP}/ash_rpc_${Date.now()}.py`;
  writeFileSync(f, code);
  return execFileSync("python", ["G:/Game/Tools/ue_remote.py", f, "--timeout", "120"]).toString();
}

export function makeServerEvent(bpPath, eventName, mode = "Run on Server") {
  editorPy(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-RPC: Play laeuft")
bp = unreal.load_asset("${bpPath}")
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bp])
`);
  // Ereignis-Knoten im Graphen anzeigen und auswählen: Knoten zur Mitte holen (find_nodes + Kamera gibt es nicht) →
  // Titel-Text des Knotens suchen; falls nicht sichtbar, im Bereich „My Blueprint“ den Eintrag anklicken.
  const short = bpPath.split("/").pop();
  const graph = { refPath: `${bpPath}.${short}:EventGraph` };
  const nodes = mcp(BT, "find_nodes", { graph, title: eventName });
  if (!nodes?.length) throw new Error(`ASH-RPC: Ereignis ${eventName} nicht im EventGraph`);
  let lines = snapshot();
  const refOf = l => (l.match(/\[ref=([a-z]+\d+)\]/) || [])[1];
  let titles = lines.filter(l => l.includes(`text "${eventName}"`));
  if (!titles.length) {   // Knoten nicht im Bild (z. B. weit unten im Graphen): Namen in die Suche von „My Blueprint“ tippen (12.10.)
    const mb = lines.findIndex(l => l.includes('text "My Blueprint"'));
    const search = lines.slice(mb).find(l => /textbox "(Search|AshServer[^"]*)"/.test(l));
    if (mb >= 0 && search) {
      mcp(SLATE, "Click", { ref: refOf(search) });
      mcp(SLATE, "PressKey", { key: "Ctrl+A" });   // alten Suchtext ersetzen
      mcp(SLATE, "Type", { ref: refOf(search), text: eventName });
      for (let k = 0; k < 30 && !mcp(SLATE, "WaitFor", { text: eventName, textGone: "" }); k++) execFileSync("node", ["-e", "setTimeout(()=>0,200)"]);
      execFileSync("node", ["-e", "setTimeout(()=>0,400)"]);   // Baum der Oberfläche frischt alle ~100 ms auf
      lines = snapshot();
      titles = lines.filter(l => l.includes(`text "${eventName}"`));
    }
  }
  if (!titles.length) throw new Error(`ASH-RPC: ${eventName} in der Oberfläche nicht sichtbar – Blueprint-Editor offen? Knoten im Graphen sichtbar?`);
  mcp(SLATE, "Click", { ref: refOf(titles[titles.length - 1]) });
  lines = snapshot();
  const i = lines.findIndex(l => l.includes('text "Replicates"'));
  if (i < 0) throw new Error("ASH-RPC: Feld „Replicates“ im Details-Bereich nicht gefunden");
  const combo = lines.slice(i, i + 4).find(l => l.trim().startsWith("combobox"));
  mcp(SLATE, "SelectOption", { ref: refOf(combo), value: mode });
  // 15.10.: „Multicast“ (an alle, z. B. Treffer-Effekte) bleibt unzuverlässig – geht ein Effekt im Netz verloren, egal
  const zuverlaessig = mode === "Run on Server";
  execFileSync("node", ["-e", "setTimeout(()=>0,500)"]);   // Details-Bereich zeichnet nach dem Umstellen neu (15.10.)
  lines = snapshot();
  const j = lines.findIndex(l => l.includes('text "Replicates"'));
  const rel = lines.slice(j, j + 8).find(l => l.includes('checkbox "Reliable"'));
  if (!rel) throw new Error("ASH-RPC: Haken „Reliable“ nicht gefunden");
  if (rel.includes("[unchecked]") === zuverlaessig) mcp(SLATE, "Click", { ref: refOf(rel) });
  execFileSync("node", ["-e", "setTimeout(()=>0,500)"]);   // Details-Bereich zeichnet nach dem Umstellen neu (15.10.)
  lines = snapshot();
  const k = lines.findIndex(l => l.includes('text "Replicates"'));
  const shown = lines.slice(k, k + 8).join("\n");
  if (!shown.includes(mode) || /checkbox "Reliable" \[checked\]/.test(shown) !== zuverlaessig) throw new Error(`ASH-RPC: Einstellung nicht übernommen:\n${shown}`);
  const out = editorPy(`import unreal
bp = unreal.load_asset("${bpPath}")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
print("ASH-RPC gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
`);
  console.log(`ASH-RPC ${short}.${eventName}: ${mode}${zuverlaessig ? " + Reliable" : ""} gesetzt; ${out.trim().split(/\r?\n/).pop()}`);
}

if (process.argv[1] && fileURLToPath(import.meta.url).replace(/\\/g, "/") === process.argv[1].replace(/\\/g, "/")) {
  makeServerEvent(process.argv[2], process.argv[3], process.argv.includes("--multicast") ? "Multicast" : "Run on Server");
}
