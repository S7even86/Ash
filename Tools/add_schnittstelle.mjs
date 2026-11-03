// Schnittstelle an einer Blueprint-Klasse eintragen (Class Settings, Implemented Interfaces). Weder Python noch das Blueprint-Werkzeug können das (UE 5.8), darum über die Editor-Oberfläche
// wie Tools/ash_rpc.mjs: Blueprint öffnen, Class Settings, Add, Suchfeld, Zeile anklicken, kompilieren, prüfen, speichern, Blueprint wieder schließen. Vorhandene Schnittstelle: nichts zu tun.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_schnittstelle.mjs <Schnittstelle ohne Pfad> <BlueprintPfad> [<BlueprintPfad> …]   (Editor offen, kein Play, Oberfläche Englisch)
//   z. B. node Tools/add_schnittstelle.mjs BPI_InteractionObject /Game/Ash/Systems/Building/BP_AshBuild_WindowShutter_L
import { execFileSync } from "node:child_process";
import { writeFileSync } from "node:fs";

const SLATE = "SlateInspectorToolset.SlateInspectorToolset";
const TMP = process.env.TEMP || "C:/Windows/Temp";
const BPI = "/Game/EasySurvivalRPG/Blueprints/Interfaces/";

function mcp(tool, args) {
  const out = execFileSync("node", ["G:/Game/Tools/mcp_call.mjs", SLATE, tool, JSON.stringify(args)],
    { env: { ...process.env, MCP_MAX: "30000000" }, maxBuffer: 256 * 1024 * 1024 }).toString();
  const j = JSON.parse(out);
  const t = j?.content?.[0]?.text ?? out;
  if (j?.isError) throw new Error(`${tool}: ${String(t).slice(0, 400)}`);
  try { return JSON.parse(t).returnValue; } catch { return t; }
}
const warte = ms => execFileSync("node", ["-e", `setTimeout(()=>0,${ms})`]);
function snapshot() {
  warte(500);   // Oberflächen-Baum frischt alle ~100 ms auf, Details-Bereich zeichnet nach dem Umstellen neu
  mcp("Observe", { ref: "", maxDepth: 120 });
  return String(mcp("Snapshot", { ref: "", maxDepth: 120 })).split(/\r?\n/).filter(l => !/size=0,0/.test(l));   // verdeckte Reiter haben keine Größe
}
const refOf = l => (l.match(/\[ref=([a-z]+\d+)\]/) || [])[1];
function editorPy(code) {
  const f = `${TMP}/ash_schnittstelle_${Date.now()}.py`;
  writeFileSync(f, code);
  return execFileSync("python", ["G:/Game/Tools/ue_remote.py", f, "--timeout", "120"]).toString();
}
const HAT = (bp, name) => `unreal.SystemLibrary.does_implement_interface(unreal.get_default_object(unreal.load_asset("${bp}").generated_class()), unreal.load_asset("${BPI}${name}").generated_class())`;

const [name, ...bps] = process.argv.slice(2);
for (const bp of bps) {
  const vorher = editorPy(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-SCHNITTSTELLE: Play laeuft")
hat = ${HAT(bp, name)}
print("ASH-HAT", hat)
if not hat:
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([unreal.load_asset("${bp}")])
`);
  if (/ASH-HAT True/.test(vorher)) { console.log(`ASH-SCHNITTSTELLE ${bp}: ${name} schon da`); continue; }
  let z = snapshot();
  const voll = z.find(l => l.includes('generic "Open Full Blueprint Editor"'));   // Klasse ohne eigene Funktionen: der Editor zeigt erst nur die Standardwerte
  if (voll) { mcp("Click", { ref: refOf(voll) }); z = snapshot(); }
  const klasse = z.find(l => l.includes('checkbox "Class Settings"'));
  if (!klasse) throw new Error("ASH-SCHNITTSTELLE: Knopf Class Settings nicht gefunden – Blueprint-Editor offen?");
  if (klasse.includes("[unchecked]")) mcp("Click", { ref: refOf(klasse) });
  z = snapshot();
  const i = z.findIndex(l => l.includes('text "Implemented Interfaces"'));
  const add = z.slice(i, i + 5).find(l => l.trim().startsWith("button"));
  if (i < 0 || !add) throw new Error("ASH-SCHNITTSTELLE: Feld Implemented Interfaces oder Add nicht gefunden");
  mcp("Click", { ref: refOf(add) });
  z = snapshot();
  const suche = z.find(l => /textbox "Search" \[focused\]/.test(l));
  if (!suche) throw new Error("ASH-SCHNITTSTELLE: Suchfeld der Auswahl nicht gefunden");
  mcp("Type", { ref: refOf(suche), text: name });
  z = snapshot();
  const zeile = z.findLast(l => l.includes(`text "${name}"`));
  if (!zeile) throw new Error(`ASH-SCHNITTSTELLE: ${name} nicht in der Auswahl`);
  mcp("Click", { ref: refOf(zeile) });
  warte(800);
  const nachher = editorPy(`import unreal
bp = unreal.load_asset("${bp}")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
hat = ${HAT(bp, name)}
if not hat:
    raise RuntimeError("ASH-SCHNITTSTELLE: nach dem Klick nicht eingetragen")
bp.modify()
print("ASH-GESPEICHERT", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(bp)
`);
  console.log(`ASH-SCHNITTSTELLE ${bp}: ${name} eingetragen; ${nachher.trim().split(/\r?\n/).pop()}`);
}
