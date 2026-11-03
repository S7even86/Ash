// Interface Task 4 (Paket 13), Fenster Teil 1 – Inventar, Tagebuch, Karte, Herstellen: Elemente der neuen Fenster-Widgets
// (UMG-Toolset) und ihre Logik (Blueprint-DSL des Unreal MCP); Fensterebene in WBP_AshHUD (Weg A, Entscheidung 0008: ESRPG-Teile
// werden zur Laufzeit in die NamedSlots der Ash-Rahmen umgehängt, ESRPG-Logik bleibt).
// Ablauf (Editor offen, kein Play, Editor-Oberfläche Englisch):
//   Tools/setup_windows.py -> MSYS_NO_PATHCONV=1 node Tools/add_windows.mjs [Schritte] -> (ruft setup_windows.py zum Speichern)
//   Schritte (ohne Angabe alle): designer widgets bfl hud
//   Schreibt ein Lauf CurrentWindow neu, folgen am Ende von selbst add_windows2.mjs --phaseB --hud --fix1 und der Schritt ring
//   (sonst fehlen Berufe/Fertigkeiten im Ring; abschalten mit NOCHAIN=1).
// Reihenfolge mit den älteren Skripten: add_hud_shell.mjs (Task 2) -> add_hud.mjs (Task 3) -> add_windows.mjs (schreibt AshBuild,
// AshAfterContainers, AshStyleWindows, CurrentWindow, SetWindow, Sweep, NextTab und HandleKey von WBP_AshHUD neu).
// Mehrfach ausführbar: jede Funktion wird geleert und neu geschrieben, Elemente nur angelegt, wenn sie fehlen, Klick-Ereignisse
// nur einmal gebunden. Takte: kein Widget-Tick; der Fenster-Sweep (0,25 s, nur bei offenem Fenster) und ein 1-s-Zeitgeber der Karte
// (bekannte Orte). Farben, Pinsel, Schriften nur aus DT_AshUiStyle/BFL_AshUI (Task 1).
// Nacharbeit Inventar Fassung 2 (08.10., S7even): Fenster-Ring in der Kopfzeile aller Vollbild-Fenster (Inventar · Herstellen · Berufe ·
// Fertigkeiten · Tagebuch · Karte · Zauberbuch, Q/E Nachbar, Kopfzeile sonst leer), Berufe/Fertigkeiten/Zauberbuch als Rahmen-Seiten,
// Inventar mit Filterzeile (WBP_AshInvFilter), Fallenlassen · Zerstören (Rückfrage, Entf) · Sortieren (F), Gewicht + Münzen unter
// dem Raster, Figur mittig mit Halskette/Ring 1/Ring 2 (Platzhalter), Spielername und Werte mit Symbolen rechts.
//   Zusätzliche Schritte (nicht in „alle“): enum (Glieder Berufe/Zauberbuch von E_AshWindow über die Editor-Oberfläche) und ring
//   (Funktionen, die Teile von Task 5 nutzen: OpenRing, AshPages, PrepSkills, WatchWindows – erst nach add_windows2.mjs). Schritt
//   inventory: AC_AshInventory (Zerstören über den Server; Kennzeichen „Run on Server“ danach mit Tools/ash_rpc.mjs).
// Nacharbeit Herstellen Fassung 2 (08.10., S7even): eine Seite ohne Reiter an allen Orten – links Filterzeile (zweite WBP_AshInvFilter)
// über der ESRPG-Rezeptliste, Mitte „Dein Rucksack“ (ESRPG-Inventar 7 Spalten, Zutaten grün umrandet, Gewicht + Münzen) und an
// Stationen der Stationskasten (ESRPG-Fach der Station, am Lagerfeuer mit Brennstoffzeile), rechts WBP_AshRecipePanel (Rezept, Zutaten
// Vorrat/Bedarf, Menge, Dauer, Herstellen · Anheften · Reparieren an der Werkbank, ESRPG-Warteschlange, Werte kompakt, Berufsleiste).
//   Schritt craft2 (nicht in „alle“): nur diese Widgets (WBP_AshInvFilter, WBP_AshItemValues, WBP_AshStationBox, WBP_AshRecipePanel)
//   und die Herstellen-Funktionen von WBP_AshHUD (CRAFT2_FN) aus den Schritten designer/widgets/hud.
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";

const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const UMG = "UMGToolSet.UMGToolSet";
const OT = "editor_toolset.toolsets.object.ObjectTools";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";
const TAG = "ASH-WIN";
const STEPS = process.argv.slice(2);
const CRAFT2 = STEPS.includes("craft2");
const step = s => (STEPS.length ? STEPS.includes(s) || (CRAFT2 && ["designer", "widgets", "hud", "ring"].includes(s)) : !["enum", "ring", "craft2"].includes(s));
const CRAFT2_W = ["WBP_AshInvFilter", "WBP_AshItemValues", "WBP_AshStationBox", "WBP_AshRecipePanel"];
const CRAFT2_FN = ["EnsureFrames", "MakeFrame", "LayoutWindow", "FitInventory", "UnfitInventory", "LootHome", "LayoutCrafting", "OnPreviewMouseButtonDown",
  "WindowAction", "WindowKey", "CraftSelected", "HandleKey", "SweepWindow", "StyleInventorySlots", "RefreshCrafting", "RefreshSelected",
  "PlaceWeight", "RefreshWeight", "FitCraftInventory", "FitStation", "HideFirstRow", "SizeRoot", "StyleSlotList", "CollectStationSlots",
  "RepairInfo", "RepairPicked", "StationFuel", "RecipeCategory", "FuelCycle", "OpenRing", "SetWindow"];
// FROM=<Widget> (Umgebung): im Schritt widgets erst ab diesem Widget schreiben (Entwicklung; ohne FROM alle)
let reached = !process.env.FROM;
const go = b => (!CRAFT2 || CRAFT2_W.includes(b)) && (reached ||= b === process.env.FROM);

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
const tmp = mkdtempSync(`${tmpdir()}/ash-win-`);
function editorPy(code, name) {
  const f = `${tmp}/${name}.py`;
  writeFileSync(f, code);
  return execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "300"]).toString();
}
const SAVE = new Set();
const WROTE = new Set();   // geschriebene WBP_AshHUD-Funktionen (Wiederaufbau-Folge am Ende)
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
// ONLYFN=A,B (Umgebung): in WBP_AshHUD nur diese Funktionen neu schreiben (Fix-Runden; WBP_AshHUD teilen sich Task 4 und 5)
const ONLYFN = process.env.ONLYFN ? process.env.ONLYFN.split(",") : null;
async function writeFn(bp, name, code) {
  if (ONLYFN && bp.endsWith("WBP_AshHUD") && !ONLYFN.includes(name)) return;
  if (CRAFT2 && bp.endsWith("WBP_AshHUD") && !CRAFT2_FN.includes(name)) return;
  const graph = { refPath: `${bp}:${name}` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  try {
    await call("write_graph_dsl", { graph, code });
  } catch (e) {
    writeFileSync(`${tmp}/${name}.dsl`, code);
    throw new Error(`${bp.split(".").pop()}.${name}: ${e.message.slice(0, 1500)} (DSL: ${tmp}/${name}.dsl)`);
  }
  if (bp.endsWith("WBP_AshHUD")) WROTE.add(name);
  console.log(`${TAG} ${bp.split(".").pop()}.${name} geschrieben`);
}
async function writeEvents(bp, code) {
  // Ereignisgraph eines EIGENEN Widgets neu; gebundene Klick-Ereignisse (ComponentBoundEvent) und ihre Aufrufe bleiben stehen
  const graph = { refPath: `${bp}:EventGraph` };
  const keep = new Set();
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (/ComponentBoundEvent/.test(n.refPath)) {
      keep.add(n.refPath);
      const info = (await call("get_node_infos", { nodes: [n] }))[0];
      for (const p of info.output_pins) for (const c of p.connected_pins ?? []) keep.add(c.node.refPath);
    }
  }
  for (const n of await call("find_nodes", { graph, title: "" })) if (!keep.has(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
  console.log(`${TAG} ${bp.split(".").pop()}.EventGraph geschrieben`);
}
const compile = async bp => {
  try { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); } catch (e) { throw new Error(`${bp.split(".").pop()} kompiliert nicht: ${e.message.slice(0, 1500)}`); }
  SAVE.add(bp.split(".")[0]); console.log(`${TAG} ${bp.split(".").pop()} kompiliert`);
};
async function ensureFn(bp, name) {
  if (!(await graphNames(bp)).includes(name)) { await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name }); console.log(`${TAG} Funktion ${bp.split(".").pop()}.${name}`); }
}
async function bindClick(bp, widget, fn, cls = "/Script/UMG.Button") {
  // OnClicked eines Designer-Elements -> CallFunction|fn (einmal; ein vorhandenes, noch nicht verbundenes Ereignis wird verbunden)
  const eg = { refPath: `${bp}:EventGraph` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  let evNode = null, ei = null;
  for (const n of (await call("find_nodes", { graph: eg, title: "" })).filter(n => /ComponentBoundEvent/.test(n.refPath))) {
    const i = await info(n);
    if (JSON.stringify(i).includes(widget)) { evNode = n; ei = i; }
  }
  if (!evNode) {
    await call("BindToEventProperty", { widgetBlueprint: { refPath: bp }, eventName: "OnClicked", propertyName: widget, propertyClass: { refPath: cls } }, UMG);
    for (const n of (await call("find_nodes", { graph: eg, title: "" })).filter(n => /ComponentBoundEvent/.test(n.refPath))) {
      const i = await info(n);
      if (JSON.stringify(i).includes(widget)) { evNode = n; ei = i; }
    }
  }
  if (!evNode) throw new Error(`${TAG}: OnClicked(${widget}) in ${bp} nicht angelegt`);
  const then = ei.output_pins.findIndex(p => p.name === "then");
  if (ei.output_pins[then].connected_pins?.length) return;
  const fnNode = await call("create_node", { graph: eg, type_id: `CallFunction|${fn}`, pos: { x: 500, y: 300 } });
  const fi = await info(fnNode);
  await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: then, node: evNode },
    input_pin: { direction: "EGPD_Input", index_id: fi.input_pins.findIndex(p => p.name === "execute"), node: fnNode } });
  console.log(`${TAG} ${bp.split(".").pop()}: OnClicked(${widget}) -> ${fn}`);
}

editorPy(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("${TAG}: Play läuft")
`, "guard");

// ---------- Pfade und DSL-Bausteine ----------
const WINDIR = "/Game/Ash/UI/Windows";
const BPP = n => `${WINDIR}/${n}.${n}`;
const CLS = n => `${WINDIR}/${n}.${n}_C`;
const WBP = "/Game/Ash/UI/WBP_AshHUD.WBP_AshHUD";
const BFL = "/Game/Ash/Core/BFL_AshUI.BFL_AshUI";
const ST_ID = "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI";
const UIDIR = "/Game/EasySurvivalRPG/Blueprints/UserInterface";
const ICON = n => `"/Game/Ash/UI/Icons/T_AshIcon_UI_${n}.T_AshIcon_UI_${n}"`;
const M_BAR = `"/Game/Ash/UI/Style/M_AshBar.M_AshBar"`;
const MI_MAP = `"/Game/Ash/UI/Style/MI_AshMapParchment.MI_AshMapParchment"`;
const SILHOUETTE = `"/Game/Ash/UI/Style/Brushes/T_AshUI_Silhouette.T_AshUI_Silhouette"`;
const COMP = n => `"/Game/Ash/Systems/${n}_C"`;
const TEMP_C = COMP("Survival/AC_AshTemperature.AC_AshTemperature"), WATER_C = COMP("Water/AC_AshWater.AC_AshWater");
const FATIGUE_C = COMP("Survival/AC_AshFatigue.AC_AshFatigue"), PROF_C = COMP("Crafting/AC_AshProfessions.AC_AshProfessions");
const TRACKER_C = COMP("Crafting/AC_AshCraftTracker.AC_AshCraftTracker");
const ATTR_C = `"/Game/EasySurvivalRPG/Blueprints/Components/BP_AttributesComponent.BP_AttributesComponent_C"`;
const FUEL_C = `"/Game/EasySurvivalRPG/Blueprints/Components/BP_FuelGeneratorComponent.BP_FuelGeneratorComponent_C"`;
const MGR_C = `"/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent.BP_PlayerManagerComponent_C"`;
const DT_BP = `"/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints.DT_Blueprints"`;
const ROLE = { Titel: "NewEnumerator0", Fliess: "NewEnumerator1", FliessFett: "NewEnumerator2", Erzaehl: "NewEnumerator3" };
const SCOPE_WIN = "NewEnumerator1";
const WINDOWS = ["None", "Inventar", "Fertigkeiten", "Tagebuch", "Karte", "Herstellen", "Handel", "Bauen", "Beute", "Dialog", "Einstellungen",
  "Berufe", "Zauberbuch"];
// Fenster-Ring (Nacharbeit 08.10.): Reihenfolge der Reiter in der Kopfzeile, Fenster und Titel-Text je Reiter
const RING_W = ["Inventar", "Herstellen", "Berufe", "Fertigkeiten", "Tagebuch", "Karte", "Zauberbuch"];
const RING_T = ["win_inventory", "win_crafting", "win_professions", "win_skills", "win_journal", "win_map", "win_spells"];
const W = name => `NewEnumerator${WINDOWS.indexOf(name)}`;
const WLIT = name => `(Utilities|Enum|LiteralenumE_AshWindow "${W(name)}")`;
const IS = (a, b) => `(Utilities|Enum|Equal(Enum) ${a} ${b})`;
const STYLE_FIELDS = ["Text", "TextDim", "Gold", "Health", "Stamina", "Hunger", "Thirst", "Warmth", "Cold", "XP", "GoodQuality", "Red", "Box",
  "Window", "WindowOpaque", "Tooltip", "Line", "LineSoft", "BuildWood", "BuildStone", "BaseFontPx", "MinFontPx", "EsrpgFrameTextures", "Brushes", "BrushMarginPx"];
const STYLE = `(bind style (Class|BFLAshUI|GetStyle))
  (bind (${STYLE_FIELDS.map(f => "s" + f).join(" ")}) (Utilities|Struct|BreakSAshUiStyle style))`;
const V2 = (x, y) => `(Math|Vector2D|MakeVector2D ${x} ${y})`;
const ST = key => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key "${key}")`;
const STK = keyExpr => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key ${keyExpr})`;
const STR = t => `(Utilities|String|ToString(Text) ${t})`;
const TXT = s => `(Utilities|Text|ToText(String) ${s})`;
const CAT = (...p) => p.reduce((a, b) => `(Utilities|String|Append ${a} ${b})`);
const INT = f => `(Utilities|String|ToString(Integer) (Math|Float|Round ${f}))`;
const ISTR = i => `(Utilities|String|ToString(Integer) ${i})`;
const FMT = (key, ...args) => args.reduce((acc, a, i) => `(Utilities|String|Replace :SourceString ${acc} :From "{${i}}" :To ${a})`, STR(ST(key)));
const UP = t => `(Utilities|Text|TexttoUpper ${t})`;
const STYLE_TEXT = (t, role, px, color) => `(Class|BFLAshUI|StyleText :Text ${t} :Role "${ROLE[role]}" :SizePx ${px} :Color ${color})`;
const TIP = (w, t) => `(Class|BFLAshUI|SetAshTip :Target ${w} :Tip ${t})`;   // nie SetToolTipText: das zeigt die Engine-Schrift Roboto
const BRUSH = n => `(Class|BFLAshUI|GetBrush :Name "${n}")`;
const SETBRUSH = (img, n) => `(Class|Image|SetBrush :self ${img} :Brush ${BRUSH(n)})`;
const SETTEX = (img, tex) => `(Class|BFLAshUI|SetImageTexture :Image ${img} :Texture ${tex})`;
const MID = (img, mat) => `(Class|BFLAshUI|SetImageMaterial :Image ${img} :Material ${mat})`;
const SCALAR = (mid, p, v) => `(Class|BFLAshUI|SetMaterialScalar :MID ${mid} :Param "${p}" :Value ${v})`;
const COLOR = (mid, p, c) => `(Class|BFLAshUI|SetMaterialColor :MID ${mid} :Param "${p}" :Color ${c})`;
const TINT = (img, c) => `(Class|Image|SetColorandOpacity :self ${img} :ColorAndOpacity ${c})`;
const TEXTCOLOR = (t, c) => `(Class|Text|SetColorandOpacity :self ${t} :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor ${c} :ColorUseRule "UseColor_Specified"))`;
const VALID = x => `(Utilities|IsValidClass (Utilities|GetClass ${x}))`;
const VISLIT = v => `(Utilities|Enum|LiteralenumESlateVisibility "${v}")`;
const VIS = (w, v) => `(Widget|SetVisibility :self ${w} :InVisibility ${v.startsWith("(")
  ? v.replace(/"(HitTestInvisible|SelfHitTestInvisible|Collapsed|Hidden|Visible)"/g, (_, n) => VISLIT(n)) : `"${v}"`})`;
const CLAMP01 = x => `(Math|Float|Clamp(Float) ${x} 0.0 1.0)`;
const RATIO = (a, b) => CLAMP01(`(/ ${a} (Math|Float|Max(Float) ${b} 1.0))`);
const WV = (bp, w) => `(Variables|${bp}|Get${w})`;
const HV = n => `(Variables|Default|Get${n})`;
const UIHUD = n => `(Variables|UI_HUD|Get${n})`;
const BPI = (fn, pc) => `(Interfaces|BPIPlayer|CharacterAndAttributes|${fn}BPI(Message) :self ${pc})`;
const TAGLIT = t => `(GameplayTags|MakeLiteralGameplayTag "(TagName=\\"${t}\\")")`;
const COLORA = (c, a) => `(Math|Color|MakeLiteralLinearColor ${c} ${a})`;
const HUDCALL = (fn, args) => `(bind hudActor (Utilities|Casting|CastToBP_HUD_Game :Object (HUD|GetHUD :self (Widget|GetOwningPlayer)))
    (:then
      (bind ashHud (Utilities|Casting|CastToWBP_AshHUD :Object (Class|BPHUDGame|GetHUD :self hudActor))
        (:then
          (Class|WBPAshHUD|${fn} :self ashHud ${args}))
        (:CastFailed)))
    (:CastFailed))`;

// ---------- 1) Elemente (Designer) ----------
const tree = async wbp => (await call("GetWidgets", { widgetBlueprint: { refPath: wbp } }, UMG)).widgets;
async function build(wbp, spec) {
  // spec: [Klasse, Name, Eltern (null = Wurzel), Eigenschaften, Slot-Eigenschaften, Variable?]
  if (CRAFT2 && !CRAFT2_W.includes(wbp.split(".").pop())) return;
  let ws = await tree(wbp);
  const find = n => ws.find(w => w.widgetName === n);
  for (const [cls, name, parent, props, slot, isVar, index] of spec) {
    if (!find(name)) {
      const klass = cls.startsWith("/") ? cls : `/Script/UMG.${cls}`;
      await call("AddWidget", { widgetBlueprint: { refPath: wbp }, widgetClass: { refPath: klass }, widgetDisplayName: name, ...(parent ? { parentWidget: find(parent).widget } : {}) }, UMG);
      ws = await tree(wbp);
    }
    // Nacharbeit 08.10.: vorhandenes Element in einen anderen Container umhängen bzw. an die Stelle index (Kind-Reihenfolge) setzen
    let w = find(name);
    if (w && parent) {
      const p = find(parent).widget.refPath;
      const sibs = ws.filter(x => x.parent?.refPath === p);
      if (w.parent?.refPath !== p || (index !== undefined && sibs.indexOf(w) !== index)) {
        await call("MoveWidget", { widgetBlueprint: { refPath: wbp }, widget: w.widget, newParent: find(parent).widget, childIndex: index ?? -1 }, UMG);
        ws = await tree(wbp);
        w = find(name);
      }
    }
    if (!w) throw new Error(`${TAG}: ${name} in ${wbp} nicht angelegt`);
    if (props) await call("set_properties", { instance: w.widget, values: JSON.stringify(props) }, OT);
    if (slot && w.slot && w.slot !== "None") await call("set_properties", { instance: w.slot, values: JSON.stringify(slot) }, OT);
    if (isVar && !w.bIsVariable) await call("ToggleWidgetAsVariable", { widgetBlueprint: { refPath: wbp }, widget: w.widget, bIsVariable: true }, UMG);
  }
  await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: wbp } }, UMG);
  SAVE.add(wbp.split(".")[0]);
  console.log(`${TAG} Elemente ${wbp.split(".").pop()}`);
}
// Elemente entfernen (Herstellen Fassung 2: alte Warteschlange im Stationskasten); Graphen, die sie nutzten, schreibt widgets/hud neu
async function drop(wbp, names) {
  if (CRAFT2 && !CRAFT2_W.includes(wbp.split(".").pop())) return;
  for (const n of names) {
    const w = (await tree(wbp)).find(x => x.widgetName === n);
    if (w) { await call("RemoveWidget", { widgetBlueprint: { refPath: wbp }, widget: w.widget }, UMG); console.log(`${TAG} ${wbp.split(".").pop()}: ${n} entfernt`); }
  }
}
const SIZE = (w, h) => ({ ...(w !== null ? { widthOverride: w, bOverride_WidthOverride: true } : {}), ...(h !== null ? { heightOverride: h, bOverride_HeightOverride: true } : {}) });
const FILL = { horizontalAlignment: "HAlign_Fill", verticalAlignment: "VAlign_Fill" };
const CENTER = { horizontalAlignment: "HAlign_Center", verticalAlignment: "VAlign_Center" };
const PAD = (l, t, r, b, extra = {}) => ({ padding: { left: l, top: t, right: r, bottom: b }, ...extra });
const MID_V = { verticalAlignment: "VAlign_Center" };
const GROW = { size: { value: 1.0, sizeRule: "Fill" } };
const NOHIT = { visibility: "SelfHitTestInvisible" };
const DECO = { visibility: "HitTestInvisible" };
const AT = (h, v, l = 0, t = 0, r = 0, b = 0) => ({ horizontalAlignment: `HAlign_${h}`, verticalAlignment: `VAlign_${v}`, padding: { left: l, top: t, right: r, bottom: b } });

if (step("designer")) {
  await build(BPP("WBP_AshActionButton"), [["Overlay", "Root", null, NOHIT],
    ["Button", "Btn", "Root", null, FILL, true], ["TextBlock", "LabelText", "Btn", { text: "Knopf", ...DECO }, CENTER, true],
    ["SizeBox", "LineBox", "Root", { ...SIZE(null, 2), visibility: "Hidden" }, AT("Fill", "Bottom"), true], ["Image", "Underline", "LineBox", DECO, null, true]]);
  const corner = (n, h, v, sx, sy) => ["Image", n, "Root", { ...DECO, renderTransform: { scale: { x: sx, y: sy } }, renderTransformPivot: { x: 0.5, y: 0.5 } },
    AT(h, v, h === "Left" ? 58 : 0, v === "Top" ? 42 : 0, h === "Right" ? 58 : 0, v === "Bottom" ? 42 : 0), true];
  await build(BPP("WBP_AshWindowFrame"), [["Overlay", "Root", null, NOHIT, null, true],
    ["Border", "Panel", "Root", { ...NOHIT, padding: { left: 0, top: 0, right: 0, bottom: 0 } }, PAD(58, 42, 58, 42, FILL), true],
    ["VerticalBox", "Body", "Panel", NOHIT, FILL],
    ["SizeBox", "HeaderBox", "Body", { ...SIZE(null, 86), ...NOHIT }],
    ["Overlay", "Header", "HeaderBox", NOHIT],
    ["HorizontalBox", "HeadLeft", "Header", NOHIT, AT("Left", "Center", 28), true],
    ["SizeBox", "WeightIconBox", "HeadLeft", { ...SIZE(22, 22), ...DECO }, MID_V], ["Image", "WeightIcon", "WeightIconBox", DECO, null, true],
    ["TextBlock", "WeightText", "HeadLeft", { text: "0 / 60", ...DECO }, PAD(8, 0, 24, 0, MID_V), true],
    ["SizeBox", "CoinIconBox", "HeadLeft", { ...SIZE(22, 22), ...DECO }, MID_V], ["Image", "CoinIcon", "CoinIconBox", DECO, null, true],
    ["TextBlock", "CoinText", "HeadLeft", { text: "0", ...DECO }, PAD(8, 0, 0, 0, MID_V), true],
    ["TextBlock", "TitleText", "Header", { text: "FENSTER", ...DECO }, CENTER, true],
    ["HorizontalBox", "Ring", "Header", NOHIT, CENTER, true],
    ["HorizontalBox", "HeadRight", "Header", NOHIT, AT("Right", "Center", 0, 0, 18), true],
    ["TextBlock", "ExtraText", "HeadRight", { text: "", visibility: "Collapsed" }, PAD(0, 0, 28, 0, MID_V), true],
    ["VerticalBox", "ProfBox", "HeadRight", NOHIT, PAD(0, 0, 12, 0, MID_V)],
    ["TextBlock", "ProfName", "ProfBox", { text: "Beruf", justification: "Right", ...DECO }, { horizontalAlignment: "HAlign_Right" }, true],
    ["SizeBox", "XPBox", "ProfBox", { ...SIZE(134, 8), ...DECO }, PAD(0, 6, 0, 0, { horizontalAlignment: "HAlign_Right" })],
    ["Overlay", "XPStack", "XPBox", DECO], ["Image", "XPBack", "XPStack", DECO, FILL, true], ["Image", "XPFill", "XPStack", DECO, FILL, true],
    ["TextBlock", "ProfLevel", "HeadRight", { text: "1", ...DECO }, PAD(0, 0, 22, 0, MID_V), true],
    ["SizeBox", "CloseBox", "HeadRight", SIZE(34, 34), MID_V],
    ["Button", "CloseBtn", "CloseBox", { widgetStyle: { normalPadding: { left: 0, top: 0, right: 0, bottom: 0 }, pressedPadding: { left: 0, top: 0, right: 0, bottom: 0 } } }, null, true],
    ["Image", "CloseIcon", "CloseBtn", DECO, PAD(4, 4, 4, 4, FILL), true],
    ["SizeBox", "HeadLineBox", "Body", { ...SIZE(null, 1), ...DECO }], ["Image", "HeadLine", "HeadLineBox", DECO, null, true],
    ["HorizontalBox", "Tabs", "Body", { ...NOHIT, visibility: "Collapsed" }, PAD(28, 10, 28, 0), true],
    ["WidgetSwitcher", "Pages", "Body", NOHIT, { ...PAD(28, 18, 28, 6), ...GROW }, true],
    ["HorizontalBox", "Page0", "Pages", NOHIT, FILL],
    ["SizeBox", "LeftBox", "Page0", { ...SIZE(576, null), ...NOHIT }, PAD(0, 0, 28, 0), true], ["NamedSlot", "Left", "LeftBox", NOHIT, null, true],
    ["NamedSlot", "Mid", "Page0", NOHIT, GROW, true],
    ["SizeBox", "RightBox", "Page0", { ...SIZE(422, null), ...NOHIT }, PAD(28, 0, 0, 0), true], ["NamedSlot", "Right", "RightBox", NOHIT, null, true],
    ["HorizontalBox", "Page1", "Pages", NOHIT, FILL],
    ["SizeBox", "P1LeftBox", "Page1", { ...SIZE(576, null), ...NOHIT }, PAD(0, 0, 28, 0), true], ["NamedSlot", "P1Left", "P1LeftBox", NOHIT, null, true],
    ["NamedSlot", "P1Right", "Page1", NOHIT, GROW, true],
    ["HorizontalBox", "Page2", "Pages", NOHIT, FILL],
    ["SizeBox", "P2LeftBox", "Page2", { ...SIZE(576, null), ...NOHIT }, PAD(0, 0, 28, 0), true], ["NamedSlot", "P2Left", "P2LeftBox", NOHIT, null, true],
    ["NamedSlot", "P2Right", "Page2", NOHIT, GROW, true],
    ["HorizontalBox", "Footer", "Body", NOHIT, PAD(0, 0, 28, 16, { horizontalAlignment: "HAlign_Right" }), true],
    corner("CornerTL", "Left", "Top", 1, 1), corner("CornerTR", "Right", "Top", -1, 1), corner("CornerBL", "Left", "Bottom", 1, -1),
    corner("CornerBR", "Right", "Bottom", -1, -1)]);
  // 09.10.: Gruppenkopf zum Zuklappen – Knopf (Pfeil + Titel) über der Linie; der alte Aufbau ohne Knopf wird einmal abgebaut
  // Setup kann noch auf abgebaute Elemente zeigen: vor dem Kompilieren leeren (Schritt widgets schreibt es neu)
  for (const nd of await call("find_nodes", { graph: { refPath: `${BPP("WBP_AshGroupHeader")}:Setup` }, title: "" })) if (!/FunctionEntry|FunctionResult/.test(nd.refPath)) await call("delete_node", { node: nd });
  if (!(await tree(BPP("WBP_AshGroupHeader"))).some(w => w.widgetName === "Btn")) await drop(BPP("WBP_AshGroupHeader"), ["TitleText", "Line", "LineBox"]);
  await build(BPP("WBP_AshGroupHeader"), [["VerticalBox", "Root", null, NOHIT],
    ["Button", "Btn", "Root", null, PAD(0, 8, 0, 2), true], ["HorizontalBox", "Row", "Btn", DECO, { horizontalAlignment: "HAlign_Fill" }],
    ["TextBlock", "Arrow", "Row", { text: "–", ...DECO }, PAD(0, 0, 8, 0, MID_V), true],
    ["TextBlock", "TitleText", "Row", { text: "GRUPPE", ...DECO }, { ...MID_V, ...GROW }, true],
    ["SizeBox", "LineBox", "Root", { ...SIZE(null, 1), ...DECO }, PAD(0, 0, 0, 6)], ["Image", "Line", "LineBox", DECO, null, true]]);
  const VALUE_ROWS = (parent, n, prefix = "") => Array.from({ length: n }, (_, i) => [
    ["HorizontalBox", `${prefix}Row${i}`, parent, DECO, PAD(0, 3, 0, 3)],
    ["TextBlock", `${prefix}Name${i}`, `${prefix}Row${i}`, { text: "Wert", ...DECO }, GROW, true],
    ["TextBlock", `${prefix}Val${i}`, `${prefix}Row${i}`, { text: "0", justification: "Right", ...DECO }, null, true]]).flat();
  await build(BPP("WBP_AshCharacterValues"), [["VerticalBox", "Root", null, NOHIT],
    ["HorizontalBox", "NameRow", "Root", DECO, PAD(0, 0, 0, 16), false, 0],
    ["SizeBox", "NameIconBox", "NameRow", { ...SIZE(22, 22), ...DECO }, MID_V], ["Image", "NameIcon", "NameIconBox", DECO, null, true],
    ["TextBlock", "PlayerName", "NameRow", { text: "Name", ...DECO }, PAD(10, 0, 0, 0, MID_V), true],
    ["HorizontalBox", "ProfRow", "Root", DECO, PAD(0, 0, 0, 18)],
    ["SizeBox", "BadgeBox", "ProfRow", { ...SIZE(69, 69), ...DECO }, MID_V], ["Overlay", "BadgeStack", "BadgeBox", DECO],
    ["Image", "BadgeRing", "BadgeStack", DECO, FILL, true], ["TextBlock", "BadgeLevel", "BadgeStack", { text: "1", ...DECO }, CENTER, true],
    ["VerticalBox", "ProfText", "ProfRow", DECO, PAD(14, 0, 0, 0, MID_V)],
    ["TextBlock", "ProfName", "ProfText", { text: "Beruf", ...DECO, autoWrapText: true }, null, true],
    ["TextBlock", "ProfNext", "ProfText", { text: "nächste Stufe", ...DECO }, null, true],
    ["HorizontalBox", "HealthRow", "Root", DECO, PAD(0, 0, 0, 8)],
    ["SizeBox", "HealthBox", "HealthRow", { ...SIZE(300, 14), ...DECO }, MID_V], ["Overlay", "HealthStack", "HealthBox", DECO],
    ["Image", "HealthBack", "HealthStack", DECO, FILL, true], ["Image", "HealthFill", "HealthStack", DECO, FILL, true],
    ["TextBlock", "HealthText", "HealthRow", { text: "100 / 100", ...DECO }, PAD(12, 0, 0, 0, MID_V), true],
    ["HorizontalBox", "StaminaRow", "Root", DECO, PAD(0, 0, 0, 8)],
    ["SizeBox", "StaminaBox", "StaminaRow", { ...SIZE(300, 10), ...DECO }, MID_V], ["Overlay", "StaminaStack", "StaminaBox", DECO],
    ["Image", "StaminaBack", "StaminaStack", DECO, FILL, true], ["Image", "StaminaFill", "StaminaStack", DECO, FILL, true],
    ["TextBlock", "StaminaText", "StaminaRow", { text: "100 / 100", ...DECO }, PAD(12, 0, 0, 0, MID_V), true],
    ["VerticalBox", "ValueBlock", "Root", DECO, PAD(0, 18, 0, 0), true],
    ["TextBlock", "ValuesTitle", "ValueBlock", { text: "WERTE", ...DECO }, PAD(0, 0, 0, 6), true],
    ...VALUE_ROWS("ValueBlock", 8),
    ...Array.from({ length: 7 }, (_, i) => [["SizeBox", `IconBox${i}`, `Row${i}`, { ...SIZE(18, 18), ...DECO }, PAD(0, 0, 10, 0, MID_V), false, 0],
      ["Image", `Icon${i}`, `IconBox${i}`, DECO, null, true]]).flat(),
    ["HorizontalBox", "CoinRow", "Root", DECO, PAD(0, 24, 0, 0, { horizontalAlignment: "HAlign_Right" })],
    ["SizeBox", "CoinIconBox", "CoinRow", { ...SIZE(22, 22), ...DECO }, MID_V], ["Image", "CoinIcon", "CoinIconBox", DECO, null, true],
    ["TextBlock", "CoinText", "CoinRow", { text: "0", ...DECO }, PAD(8, 0, 0, 0, MID_V), true]]);
  // Nacharbeit 08.10.: links Kopf/Brust/Hände/Beine/Füße (ESRPG-Plätze 0–4), rechts Halskette/Ring 1/Ring 2 (Ash-Platzhalter 6–8:
  // ESRPG E_EquipmentSlot kennt nur sechs Arten) und Rucksack (ESRPG 5); Silhouette mittig
  const SLOTCOL = (i, parent, index) => [
    ["VerticalBox", `SlotCol${i}`, parent, NOHIT, PAD(0, 0, 0, 10, { horizontalAlignment: "HAlign_Center" }), false, index],
    ["SizeBox", `SlotBox${i}`, `SlotCol${i}`, { ...SIZE(69, 69), ...(i > 5 ? { visibility: "Visible" } : NOHIT) }, { horizontalAlignment: "HAlign_Center" }, i > 5],
    ...(i > 5 ? [["Overlay", `PH${i}`, `SlotBox${i}`, DECO], ["Image", `PHBack${i}`, `PH${i}`, DECO, FILL, true],
      ["SizeBox", `PHIconBox${i}`, `PH${i}`, { ...SIZE(34, 34), ...DECO }, CENTER], ["Image", `PHIcon${i}`, `PHIconBox${i}`, DECO, null, true]]
      : [["NamedSlot", `Slot${i}`, `SlotBox${i}`, NOHIT, null, true]]),
    ["TextBlock", `SlotLabel${i}`, `SlotCol${i}`, { text: "PLATZ", justification: "Center", ...DECO }, { horizontalAlignment: "HAlign_Center" }, true]];
  // Fix-Runde 1 (S7even 08.10.): Plätze dicht an der Figur (Zeile Plätze · Silhouette · Plätze, mittig im Fenster)
  await build(BPP("WBP_AshFigure"), [["Overlay", "Root", null, NOHIT],
    ["HorizontalBox", "Row", "Root", NOHIT, CENTER, true],
    ["VerticalBox", "SlotsLeft", "Row", NOHIT, MID_V, true, 0],
    ["SizeBox", "SilBox", "Row", { ...SIZE(240, 600), ...DECO }, PAD(20, 0, 20, 0, MID_V), false, 1], ["Image", "Silhouette", "SilBox", DECO, null, true],
    ["VerticalBox", "SlotsRight", "Row", NOHIT, MID_V, true, 2],
    ...[0, 1, 2, 3, 4].flatMap(i => SLOTCOL(i, "SlotsLeft")),
    ...[6, 7, 8].flatMap((i, k) => SLOTCOL(i, "SlotsRight", k)), ...SLOTCOL(5, "SlotsRight", 3)]);
  // Zerstören-Rückfrage (Fix-Runde 2): eigenes, fokussierbares Widget
  await build(BPP("WBP_AshConfirm"), [["Border", "Root", null, { padding: { left: 0, top: 0, right: 0, bottom: 0 } }, null, true],
    ["VerticalBox", "Col", "Root", NOHIT],
    ["TextBlock", "MsgText", "Col", { text: "", ...DECO }, PAD(28, 18, 28, 10, { horizontalAlignment: "HAlign_Center" }), true],
    ["HorizontalBox", "Hints", "Col", NOHIT, PAD(28, 0, 28, 18, { horizontalAlignment: "HAlign_Center" }), true]]);
  // Filterzeile über dem Inventar-Raster: 8 Symbol-Knöpfe (Tooltip = Name) + Suchfeld
  await build(BPP("WBP_AshInvFilter"), [["HorizontalBox", "Root", null, NOHIT, null, true],
    // 09.10. (S7even: Suchfeld ragte in allen Fenstern über die linke Spalte): Knöpfe ohne Innenrand, Suchfeld füllt den Rest
    ...Array.from({ length: 8 }, (_, i) => [["Button", `FBtn${i}`, "Root", { widgetStyle: { normalPadding: { left: 2, top: 2, right: 2, bottom: 2 }, pressedPadding: { left: 2, top: 2, right: 2, bottom: 2 } } }, PAD(0, 0, 4, 0, MID_V), true],
      ["SizeBox", `FIconBox${i}`, `FBtn${i}`, { ...SIZE(20, 20), ...DECO }, PAD(4, 4, 4, 4, CENTER)], ["Image", `FIcon${i}`, `FIconBox${i}`, DECO, null, true]]).flat(),
    ["Spacer", "Gap", "Root", null, { size: { value: 1.0, sizeRule: "Automatic" } }],
    ["Border", "SearchBack", "Root", { padding: { left: 8, top: 4, right: 8, bottom: 4 } }, { ...MID_V, ...GROW }, true],
    ["SizeBox", "SearchSize", "SearchBack", { bOverride_WidthOverride: false, minDesiredWidth: 60, bOverride_MinDesiredWidth: true }], ["HorizontalBox", "SearchRow", "SearchSize", NOHIT],
    ["SizeBox", "SIconBox", "SearchRow", { ...SIZE(14, 14), ...DECO }, MID_V], ["Image", "SearchIcon", "SIconBox", DECO, null, true],
    ["EditableText", "SearchText", "SearchRow", { hintText: "Suchen …", widgetStyle: { font: { fontObject: "/Game/Ash/UI/Style/F_AshSourceSans.F_AshSourceSans", typefaceFontName: "Regular", size: 15 } } },
      { ...PAD(6, 0, 0, 0, MID_V), ...GROW }, true]]);
  await build(BPP("WBP_AshQuestRow"), [["Button", "Btn", null, null, null, true],
    ["HorizontalBox", "Row", "Btn", DECO, FILL, true],
    ["SizeBox", "BadgeBox", "Row", { ...SIZE(42, 42), ...DECO }, MID_V], ["Image", "Badge", "BadgeBox", DECO, null, true],
    ["VerticalBox", "TextCol", "Row", DECO, { ...PAD(12, 0, 8, 0, MID_V), ...GROW }],
    ["TextBlock", "TitleText", "TextCol", { text: "Quest", ...DECO, autoWrapText: true }, null, true],
    ["TextBlock", "PlaceText", "TextCol", { text: "", ...DECO, visibility: "Collapsed" }, null, true],
    ["HorizontalBox", "Diamonds", "Row", DECO, MID_V, true],
    ["SizeBox", "CheckBox", "Row", { ...SIZE(22, 22), visibility: "Collapsed" }, PAD(8, 0, 0, 0, MID_V), true], ["Image", "Check", "CheckBox", DECO, null, true]]);
  await build(BPP("WBP_AshQuestList"), [["ScrollBox", "Scroll", null, null, null, true], ["VerticalBox", "RowBox", "Scroll", NOHIT, null, true]]);
  await build(BPP("WBP_AshQuestDetail"), [["VerticalBox", "Root", null, NOHIT, null, true],
    ["TextBlock", "KindText", "Root", { text: "Quest", ...DECO, autoWrapText: true }, PAD(0, 0, 0, 14), true],
    ["TextBlock", "GoalsTitle", "Root", { text: "ZIELE", ...DECO }, null, true],
    ["NamedSlot", "GoalsSlot", "Root", NOHIT, PAD(0, 6, 0, 18), true],
    ["TextBlock", "RewardTitle", "Root", { text: "BELOHNUNG", ...DECO }, null, true],
    ["TextBlock", "RewardText", "Root", { text: "", ...DECO, autoWrapText: true }, PAD(0, 6, 0, 24), true],
    ["HorizontalBox", "Buttons", "Root", NOHIT, null, true]]);
  await build(BPP("WBP_AshMapPlace"), [["VerticalBox", "Root", null, null, null, true],
    ["SizeBox", "ShieldBox", "Root", { ...SIZE(50, 58), ...DECO }, { horizontalAlignment: "HAlign_Center" }, true], ["Overlay", "ShieldStack", "ShieldBox", DECO],
    ["Image", "Shield", "ShieldStack", DECO, FILL, true], ["SizeBox", "IconBox", "ShieldStack", { ...SIZE(24, 24), ...DECO }, PAD(0, 0, 0, 6, CENTER), true],
    ["Image", "Icon", "IconBox", DECO, null, true], ["TextBlock", "Mystery", "ShieldStack", { text: "?", ...DECO, visibility: "Collapsed" }, PAD(0, 0, 0, 6, CENTER), true],
    ["TextBlock", "NameText", "Root", { text: "Ort", justification: "Center", ...DECO }, { horizontalAlignment: "HAlign_Center" }, true]]);
  await build(BPP("WBP_AshMapView"), [["Overlay", "Root", null, NOHIT],
    ["SizeBox", "MapBox", "Root", { ...SIZE(780, 780), ...NOHIT }, CENTER, true], ["Overlay", "MapStack", "MapBox", NOHIT],
    ["NamedSlot", "MapSlot", "MapStack", NOHIT, FILL, true], ["Image", "Vignette", "MapStack", DECO, FILL, true],
    ["CanvasPanel", "Marks", "MapStack", NOHIT, FILL, true],
    ["Border", "Legend", "Root", { padding: { left: 14, top: 10, right: 14, bottom: 12 } }, AT("Left", "Bottom"), true],
    ["SizeBox", "LegendBox", "Legend", { ...SIZE(230, null), ...NOHIT }], ["VerticalBox", "LegendRows", "LegendBox", NOHIT],
    ["TextBlock", "LegendTitle", "LegendRows", { text: "ANZEIGEN", ...DECO }, PAD(0, 0, 0, 6), true],
    ...Array.from({ length: 6 }, (_, i) => [["HorizontalBox", `Leg${i}`, "LegendRows", NOHIT, PAD(0, 2, 0, 2)],
      ["CheckBox", `Check${i}`, `Leg${i}`, { checkedState: "Checked" }, MID_V, true],
      ["TextBlock", `LegText${i}`, `Leg${i}`, { text: "Art", ...DECO }, PAD(8, 0, 0, 0, MID_V), true]]).flat(),
    ["Border", "Info", "Root", { padding: { left: 18, top: 10, right: 18, bottom: 12 }, visibility: "Collapsed" }, AT("Center", "Bottom"), true],
    ["SizeBox", "InfoBox", "Info", { minDesiredWidth: 422, bOverride_MinDesiredWidth: true, ...DECO }], ["VerticalBox", "InfoRows", "InfoBox", DECO],
    ["TextBlock", "InfoName", "InfoRows", { text: "ORT", ...DECO }, null, true],
    ["TextBlock", "InfoServices", "InfoRows", { text: "", ...DECO, autoWrapText: true }, null, true],
    ["VerticalBox", "Scale", "Root", DECO, AT("Right", "Bottom", 0, 0, 8, 8), true],
    ["SizeBox", "ScaleBar", "Scale", { ...SIZE(120, 4), ...DECO }, { horizontalAlignment: "HAlign_Right" }, true], ["Image", "ScaleLine", "ScaleBar", DECO, null, true],
    ["TextBlock", "ScaleText", "Scale", { text: "500 Schritt", justification: "Right", ...DECO }, PAD(0, 4, 0, 0, { horizontalAlignment: "HAlign_Right" }), true]]);
  // Herstellen Fassung 2: Werte kompakt in einer Zeile (Symbol Name Zahl …), Titel aus; Berufszeile + Leiste darunter
  await build(BPP("WBP_AshItemValues"), [["VerticalBox", "Root", null, NOHIT],
    ["TextBlock", "TitleText", "Root", { text: "WERTE", ...DECO, visibility: "Collapsed" }, PAD(0, 0, 0, 6), true],
    ["WrapBox", "Chips", "Root", { ...DECO, innerSlotPadding: { x: 12, y: 4 } }, null, true, 1],
    ...[0, 1, 2, 3].flatMap(i => [["HorizontalBox", `Row${i}`, "Chips", DECO, null, true],
      ["SizeBox", `IconBox${i}`, `Row${i}`, { ...SIZE(16, 16), ...DECO }, PAD(0, 0, 4, 0, MID_V), false, 0], ["Image", `Icon${i}`, `IconBox${i}`, DECO, null, true],
      ["TextBlock", `Name${i}`, `Row${i}`, { text: "Wert", ...DECO }, { ...PAD(0, 0, 4, 0, MID_V), size: { value: 1.0, sizeRule: "Automatic" } }, true],
      ["TextBlock", `Val${i}`, `Row${i}`, { text: "0", justification: "Left", ...DECO }, MID_V, true]]),
    ["TextBlock", "ProfLine", "Root", { text: "Beruf", ...DECO, autoWrapText: true }, PAD(0, 12, 0, 4), true],
    ["SizeBox", "ProfBarBox", "Root", { ...SIZE(null, 4), ...DECO }], ["Overlay", "ProfStack", "ProfBarBox", DECO],
    ["Image", "ProfBack", "ProfStack", DECO, FILL, true], ["Image", "ProfFill", "ProfStack", DECO, FILL, true]]);
  // Herstellen Fassung 2: Kasten mit Kopfzeile (Titel links, rechts „Mara arbeitet hier“ bzw. Hinweis), Brennstoffzeile + Leiste, Platz für
  // ein Fach-Raster (SlotHolder in einer ScaleBox 0,92: 7 ESRPG-Fächer à 100 px passen in die Mittelspalte) – Rucksack und Station
  await build(BPP("WBP_AshStationBox"), [["Border", "Frame", null, { padding: { left: 16, top: 12, right: 16, bottom: 12 } }, null, true],
    ["VerticalBox", "Root", "Frame", NOHIT, null, true],
    ["HorizontalBox", "Head", "Root", NOHIT, PAD(0, 0, 0, 8), false, 0],
    ["TextBlock", "StationName", "Head", { text: "STATION", ...DECO }, { ...MID_V, ...GROW }, true],
    ["TextBlock", "WorkerText", "Head", { text: "", ...DECO, visibility: "Collapsed" }, PAD(12, 0, 0, 0, MID_V), true],
    ["VerticalBox", "FuelCol", "Root", { ...DECO, visibility: "Collapsed" }, PAD(0, 0, 0, 10), true, 1],
    ["HorizontalBox", "FuelRow", "FuelCol", DECO, null, true],
    ["TextBlock", "FuelLabel", "FuelRow", { text: "Brennstoff", ...DECO }, { ...MID_V, ...GROW }, true],
    ["TextBlock", "FuelState", "FuelRow", { text: "", ...DECO }, PAD(12, 0, 0, 0, MID_V), true],
    ["SizeBox", "FuelBox", "FuelCol", { heightOverride: 6, bOverride_HeightOverride: true, bOverride_WidthOverride: false, ...DECO }, PAD(0, 6, 0, 0)],
    ["ScaleBox", "SlotScale", "Root", { stretch: "UserSpecified", userSpecifiedScale: 0.92, ...NOHIT }, { ...GROW, horizontalAlignment: "HAlign_Left", verticalAlignment: "VAlign_Top" }, true, 2],
    ["NamedSlot", "SlotHolder", "SlotScale", NOHIT, null, true]]);
  await drop(BPP("WBP_AshStationBox"), ["QueueTitle", "QueueSlot", "Buttons"]);
  // Herstellen Fassung 2: Rezept rechts – Bild 74, Name, Art · Qualität, Beschreibung (höchstens 2 Zeilen), Zutaten-Zeilen (bis 6),
  // Menge [−] n [+] · Dauer, Knöpfe (WrapBox, HUD AddButton), Warteschlange (nur an Stationen), Werte (WBP_AshItemValues im ValuesSlot)
  const IROW = i => [["HorizontalBox", `IRow${i}`, "Root", DECO, PAD(0, 2, 0, 2), true],
    ["SizeBox", `IIconBox${i}`, `IRow${i}`, { ...SIZE(28, 28), ...DECO }, MID_V], ["Overlay", `IStack${i}`, `IIconBox${i}`, DECO],
    ["Image", `IBack${i}`, `IStack${i}`, DECO, FILL, true], ["Image", `IIcon${i}`, `IStack${i}`, DECO, PAD(3, 3, 3, 3, FILL), true],
    ["TextBlock", `IName${i}`, `IRow${i}`, { text: "", ...DECO }, { ...PAD(10, 0, 8, 0, MID_V), ...GROW }, true],
    ["TextBlock", `IVal${i}`, `IRow${i}`, { text: "", justification: "Right", ...DECO }, MID_V, true]];
  await build(BPP("WBP_AshRecipePanel"), [["Border", "Frame", null, { padding: { left: 18, top: 14, right: 18, bottom: 14 } }, null, true],
    ["VerticalBox", "Root", "Frame", NOHIT, null, true],
    ["HorizontalBox", "Head", "Root", NOHIT],
    ["SizeBox", "IconBox", "Head", { ...SIZE(74, 74), ...DECO }, { verticalAlignment: "VAlign_Top" }], ["Overlay", "IconStack", "IconBox", DECO],
    ["Image", "IconBack", "IconStack", DECO, FILL, true], ["Image", "Icon", "IconStack", DECO, PAD(8, 8, 8, 8, FILL), true],
    ["VerticalBox", "HeadText", "Head", DECO, { ...PAD(14, 0, 0, 0), ...GROW }],
    ["TextBlock", "NameText", "HeadText", { text: "", autoWrapText: true, ...DECO }, null, true],
    ["TextBlock", "TypeText", "HeadText", { text: "", ...DECO }, PAD(0, 2, 0, 4), true],
    ["SizeBox", "DescBox", "HeadText", { maxDesiredHeight: 56, bOverride_MaxDesiredHeight: true, clipping: "ClipToBounds", ...DECO }],
    ["TextBlock", "DescText", "DescBox", { text: "", autoWrapText: true, ...DECO }, null, true],
    ["TextBlock", "IngTitle", "Root", { text: "ZUTATEN", ...DECO }, PAD(0, 14, 0, 4), true],
    ...[0, 1, 2, 3, 4, 5].flatMap(IROW),
    ["HorizontalBox", "AmountRow", "Root", NOHIT, PAD(0, 12, 0, 0)],
    ["TextBlock", "AmountLabel", "AmountRow", { text: "Menge", ...DECO }, PAD(0, 0, 12, 0, MID_V), true],
    ["HorizontalBox", "MinusHolder", "AmountRow", NOHIT, MID_V, true],
    ["TextBlock", "AmountText", "AmountRow", { text: "1", justification: "Center", ...DECO }, PAD(4, 0, 4, 0, MID_V), true],
    ["HorizontalBox", "PlusHolder", "AmountRow", NOHIT, MID_V, true],
    ["Spacer", "AmountGap", "AmountRow", null, GROW],
    ["TextBlock", "DurLabel", "AmountRow", { text: "Dauer", ...DECO }, PAD(0, 0, 12, 0, MID_V), true],
    ["TextBlock", "DurText", "AmountRow", { text: "0:00", ...DECO }, MID_V, true],
    ["WrapBox", "Buttons", "Root", { ...NOHIT, innerSlotPadding: { x: 12, y: 8 } }, PAD(0, 12, 0, 0), true],
    ["VerticalBox", "QueueBox", "Root", NOHIT, PAD(0, 14, 0, 0), true],
    ["SizeBox", "QLineBox", "QueueBox", { ...SIZE(null, 1), ...DECO }, PAD(0, 0, 0, 10)], ["Image", "QLine", "QLineBox", DECO, null, true],
    ["HorizontalBox", "QHead", "QueueBox", DECO],
    ["TextBlock", "QueueTitle", "QHead", { text: "WARTESCHLANGE", ...DECO }, { ...MID_V, ...GROW }, true],
    ["TextBlock", "QueueInfo", "QHead", { text: "", ...DECO }, MID_V, true],
    ["HorizontalBox", "QRow", "QueueBox", NOHIT, PAD(0, 8, 0, 0)],
    ["NamedSlot", "QueueSlot", "QRow", NOHIT, { ...MID_V, ...GROW }, true],
    ["HorizontalBox", "QueueBtns", "QueueBox", NOHIT, PAD(0, 8, 0, 0), true],
    ["SizeBox", "VLineBox", "Root", { ...SIZE(null, 1), ...DECO }, PAD(0, 14, 0, 10)], ["Image", "VLine", "VLineBox", DECO, null, true],
    ["NamedSlot", "ValuesSlot", "Root", NOHIT, null, true]]);
}

// ---------- 2) Logik der neuen Widgets ----------
if (step("widgets")) {
  // Knopf (Aktion an WBP_AshHUD.WindowAction; flach = Reiter mit Goldlinie)
  if (go("WBP_AshActionButton")) {
    const B = "WBP_AshActionButton", E = n => WV(B, n);
    await writeFn(BPP(B), "Setup", `(fn Setup (NewAction Label NewFlat)
  ; Aktion (Name, z. B. Tab1, Close, Pin), Text in Versalien (Oswald 17), flach = ohne Kasten (Reiter)
  ${STYLE}
  (Variables|Default|SetAction NewAction)
  (Variables|Default|SetFlat NewFlat)
  (Widget|SetText(Text) :self ${E("LabelText")} :InText ${UP("Label")})
  ${STYLE_TEXT(E("LabelText"), "Titel", "17.0", "sText")}
  (Class|BFLAshUI|RestyleButton :Button ${E("Btn")})
  (if NewFlat
    (Button|Appearance|SetBackgroundColor :self ${E("Btn")} :InBackgroundColor "(R=1.0,G=1.0,B=1.0,A=0.0)"))
  ${TINT(E("Underline"), "sGold")}
  (CallFunction|SetSelected :On false))`);
    await writeFn(BPP(B), "SetSelected", `(fn SetSelected (On)
  ; gewählter Reiter: Goldlinie darunter, Text Gold
  ${STYLE}
  (Variables|Default|SetSelected On)
  ${VIS(E("LineBox"), `(select On "HitTestInvisible" "Hidden")`)}
  ${TEXTCOLOR(E("LabelText"), "(Math|Color|SelectColor :A sGold :B sText :bPickA On)")})`);
    await writeFn(BPP(B), "Clicked", `(fn Clicked ()
  ; Klick -> WBP_AshHUD.WindowAction(Action) des eigenen HUD
  ${HUDCALL("WindowAction", `:Action ${HV("Action")}`)})`);
    await bindClick(BPP(B), "Btn", "Clicked");
    await compile(BPP(B));
  }
  // Rahmen
  if (go("WBP_AshWindowFrame")) {
    const B = "WBP_AshWindowFrame", E = n => WV(B, n);
    await ensureFn(BPP(B), "CloseClicked");
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Kasten Window, Linie, Eckmarken, Kopfzeile (Gewicht, Münzen, Titel Oswald 31, Beruf 15 / Stufe 27 / XP-Leiste 134 × 8, Kreuz)
  ${STYLE}
  (Appearance|SetBrush :self ${E("Panel")} :InBrush ${BRUSH("Window")})
  ${TINT(E("HeadLine"), "sLineSoft")}
  ${["CornerTL", "CornerTR", "CornerBL", "CornerBR"].map(c => SETBRUSH(E(c), "Corner")).join("\n  ")}
  ${SETTEX(E("WeightIcon"), ICON("Gewicht"))}
  ${SETTEX(E("CoinIcon"), ICON("Muenze"))}
  ${SETTEX(E("CloseIcon"), ICON("Schliessen"))}
  ${TINT(E("CoinIcon"), "sGold")}
  ${STYLE_TEXT(E("WeightText"), "Fliess", "17.0", "sText")}
  ${STYLE_TEXT(E("CoinText"), "Fliess", "17.0", "sText")}
  ${STYLE_TEXT(E("TitleText"), "Titel", "31.0", "sText")}
  ${STYLE_TEXT(E("ExtraText"), "Fliess", "15.0", "sTextDim")}
  ${STYLE_TEXT(E("ProfName"), "Fliess", "15.0", "sTextDim")}
  ${STYLE_TEXT(E("ProfLevel"), "Titel", "27.0", "sGold")}
  ${SETBRUSH(E("XPBack"), "BarBack")}
  (bind xp ${MID(E("XPFill"), M_BAR)})
  (Variables|Default|SetXPMID xp)
  ${COLOR("xp", "Color", "sXP")}
  (Button|Appearance|SetBackgroundColor :self ${E("CloseBtn")} :InBackgroundColor "(R=1.0,G=1.0,B=1.0,A=0.0)")
  ; Nacharbeit 08.10.: die Kopfzeile zeigt nur den Fenster-Ring (SetRing) – Gewicht/Münzen, Titel, Beruf und Kreuz aus
  ${VIS(E("HeadLeft"), "Collapsed")}
  ${VIS(E("HeadRight"), "Collapsed")}
  ${VIS(E("TitleText"), "Collapsed")})`);
    await writeFn(BPP(B), "CloseClicked", `(fn CloseClicked ()
  ${HUDCALL("WindowAction", ':Action "Close"')})`);
    await bindClick(BPP(B), "CloseBtn", "CloseClicked");
    await writeFn(BPP(B), "Setup", `(fn Setup (Title Tabs Pages LeftW RightW)
  ; Fenstername (Versalien), Reiter (Name je Reiter, Seite des Umschalters je Reiter: 0 = drei Spalten, 1/2 = zwei Spalten),
  ; Spaltenbreiten der Seite 0 (0 = Spalte weg)
  (Widget|SetText(Text) :self ${E("TitleText")} :InText ${UP("Title")})
  (Layout|SizeBox|SetWidthOverride :self ${E("LeftBox")} :InWidthOverride LeftW)
  (Layout|SizeBox|SetWidthOverride :self ${E("RightBox")} :InWidthOverride RightW)
  ${VIS(E("LeftBox"), `(select (> LeftW 0.0) "SelfHitTestInvisible" "Collapsed")`)}
  ${VIS(E("RightBox"), `(select (> RightW 0.0) "SelfHitTestInvisible" "Collapsed")`)}
  (Widget|Panel|ClearChildren :self ${E("Tabs")})
  (Utilities|Array|Clear ${HV("TabButtons")})
  (Variables|Default|SetTabPages Pages)
  (for i (range (Utilities|Array|Length Tabs))
    (bind b (UserInterface|CreateWidget :Class "${CLS("WBP_AshActionButton")}" :OwningPlayer (Widget|GetOwningPlayer)))
    (Class|WBPAshActionButton|Setup :self b :NewAction (Utilities|String|StringToName ${CAT('"Tab"', ISTR("i"))}) :Label (Utilities|Array|Get(acopy) Tabs i) :NewFlat true)
    (bind s (Widget|AddChildtoHorizontalBox :self ${E("Tabs")} :Content b))
    (Layout|HorizontalBoxSlot|SetPadding :self s :InPadding (Utilities|Struct|MakeMargin 0.0 0.0 26.0 0.0))
    (Utilities|Array|Add ${HV("TabButtons")} b))
  ${VIS(E("Tabs"), `(select (> (Utilities|Array|Length Tabs) 1) "SelfHitTestInvisible" "Collapsed")`)}
  (CallFunction|SetTab :Index 0))`);
    await writeFn(BPP(B), "SetTab", `(fn SetTab (Index)
  ; Reiter Index: Seite des Umschalters, Goldlinie; Shared (z. B. das Inventar) wandert in die linke Spalte der Seite 1/2;
  ; eine leere linke Spalte fällt weg
  (bind n (Utilities|Array|Length ${HV("TabPages")}))
  (Variables|Default|SetTab (Math|Integer|Clamp(Integer) Index 0 (Math|Integer|Max(Integer) (- n 1) 0)))
  (bind page (select (> n 0) (Utilities|Array|Get(acopy) ${HV("TabPages")} ${HV("Tab")}) 0))
  (Switcher|SetActiveWidgetIndex :self ${E("Pages")} :Index page)
  (for i (range (Utilities|Array|Length ${HV("TabButtons")}))
    (Class|WBPAshActionButton|SetSelected :self (Utilities|Array|Get(acopy) ${HV("TabButtons")} i) :On (== i ${HV("Tab")})))
  (if (and (> page 0) ${VALID(HV("Shared"))})
    (bind holder (select (== page 1) ${E("P1Left")} ${E("P2Left")}))
    (if (Utilities|Operators|NotEqual(!=) (Widget|GetParent :self ${HV("Shared")}) holder)
      (Widget|RemovefromParent :self ${HV("Shared")})
      (Widget|Panel|AddChild :self holder :Content ${HV("Shared")})))
  ${VIS(E("P1LeftBox"), `(select (Widget|Panel|HasAnyChildren :self ${E("P1Left")}) "SelfHitTestInvisible" "Collapsed")`)}
  ${VIS(E("P2LeftBox"), `(select (Widget|Panel|HasAnyChildren :self ${E("P2Left")}) "SelfHitTestInvisible" "Collapsed")`)})`);
    await writeFn(BPP(B), "NextTab", `(fn NextTab (Dir)
  ; Q (−1) / E (+1) im offenen Fenster; ohne Reiter keine Wirkung (false)
  (bind n (Utilities|Array|Length ${HV("TabPages")}))
  (if (<= n 1)
    (return false)
    (else
      (CallFunction|SetTab :Index (Math|Integer|%(Integer) (+ (+ ${HV("Tab")} Dir) n) n))
      (return true))))`);
    await writeFn(BPP(B), "SetFooter", `(fn SetFooter (Keys Verbs)
  ; Fußzeile rechts: Taste im Kästchen + Verb (BFL_AshUI.MakeKeyHint)
  (Widget|Panel|ClearChildren :self ${E("Footer")})
  (for i (range (Utilities|Array|Length Keys))
    (bind hint (Class|BFLAshUI|MakeKeyHint :Key (Utilities|Array|Get(acopy) Keys i) :Verb (Utilities|Array|Get(acopy) Verbs i)))
    (bind s (Widget|AddChildtoHorizontalBox :self ${E("Footer")} :Content hint))
    (Layout|HorizontalBoxSlot|SetPadding :self s :InPadding (Utilities|Struct|MakeMargin 18.0 0.0 0.0 0.0))))`);
    await writeFn(BPP(B), "SetHeader", `(fn SetHeader (Weight Coins ProfName Level Fraction Extra)
  ; Kopfzeile: Gewicht „23 / 60“, Münzen, Beruf, Stufe, XP-Anteil, Zusatz (Tagebuch: „Tag 3 · 19:40“)
  (Widget|SetText(Text) :self ${E("WeightText")} :InText Weight)
  (Widget|SetText(Text) :self ${E("CoinText")} :InText Coins)
  (Widget|SetText(Text) :self ${E("ProfName")} :InText ProfName)
  (Widget|SetText(Text) :self ${E("ProfLevel")} :InText ${TXT(ISTR("Level"))})
  (Widget|SetText(Text) :self ${E("ExtraText")} :InText Extra)
  ${VIS(E("ExtraText"), `(select (Utilities|Text|TextIsEmpty Extra) "Collapsed" "HitTestInvisible")`)}
  ${SCALAR(HV("XPMID"), "Fill", CLAMP01("Fraction"))})`);
    await writeFn(BPP(B), "SetRing", `(fn SetRing (Active)
  ; Fenster-Ring in der Kopfzeile (Nacharbeit 08.10.): Q · Inventar · Herstellen · Berufe · Fertigkeiten · Tagebuch · Karte · Zauberbuch · E;
  ; aktives Fenster groß (Oswald 27, Gold, Goldlinie), die anderen klein grau; Klick -> WBP_AshHUD.WindowAction(Ring<n>) -> OpenRing
  ${STYLE}
  (if (== (Utilities|Array|Length ${HV("RingButtons")}) 0)
    (Widget|Panel|ClearChildren :self ${E("Ring")})
    (bind q (Widget|AddChildtoHorizontalBox :self ${E("Ring")} :Content (Class|BFLAshUI|MakeKeyHint :Key ${TXT('"Q"')} :Verb ${TXT('""')})))
    (Layout|HorizontalBoxSlot|SetVerticalAlignment :self q :InVerticalAlignment "VAlign_Center")
    (Layout|HorizontalBoxSlot|SetPadding :self q :InPadding (Utilities|Struct|MakeMargin 0.0 0.0 8.0 0.0))
    ${RING_T.map((k, i) => `(bind b${i} (UserInterface|CreateWidget :Class "${CLS("WBP_AshActionButton")}" :OwningPlayer (Widget|GetOwningPlayer)))
    (Class|WBPAshActionButton|Setup :self b${i} :NewAction "Ring${i}" :Label ${ST(k)} :NewFlat true)
    (bind s${i} (Widget|AddChildtoHorizontalBox :self ${E("Ring")} :Content b${i}))
    (Layout|HorizontalBoxSlot|SetVerticalAlignment :self s${i} :InVerticalAlignment "VAlign_Center")
    (Layout|HorizontalBoxSlot|SetPadding :self s${i} :InPadding (Utilities|Struct|MakeMargin 8.0 0.0 8.0 0.0))
    (Utilities|Array|Add ${HV("RingButtons")} b${i})`).join("\n    ")}
    (bind e (Widget|AddChildtoHorizontalBox :self ${E("Ring")} :Content (Class|BFLAshUI|MakeKeyHint :Key ${TXT('"E"')} :Verb ${TXT('""')})))
    (Layout|HorizontalBoxSlot|SetVerticalAlignment :self e :InVerticalAlignment "VAlign_Center")
    (Layout|HorizontalBoxSlot|SetPadding :self e :InPadding (Utilities|Struct|MakeMargin 8.0 0.0 0.0 0.0)))
  (for i (range (Utilities|Array|Length ${HV("RingButtons")}))
    (bind b (Utilities|Array|Get(acopy) ${HV("RingButtons")} i))
    (Class|WBPAshActionButton|SetSelected :self b :On (== i Active))
    ${STYLE_TEXT("(Class|WBPAshActionButton|GetLabelText :self b)", "Titel", "(select (== i Active) 27.0 17.0)", "(Math|Color|SelectColor :A sGold :B sTextDim :bPickA (== i Active))")}))`);
    await compile(BPP(B));
  }
  // Gruppenkopf
  if (go("WBP_AshGroupHeader")) {
    const B = "WBP_AshGroupHeader", E = n => WV(B, n);
    await writeFn(BPP(B), "Setup", `(fn Setup (Title)
  ; Gruppenkopf Gold in Versalien (Oswald 17) mit feiner Linie; ganzer Kopf ist ein durchsichtiger Knopf (Klick klappt die Gruppe zu/auf)
  ${STYLE}
  (Widget|SetText(Text) :self ${E("TitleText")} :InText ${UP("Title")})
  ${STYLE_TEXT(E("TitleText"), "Titel", "17.0", "sGold")}
  ${STYLE_TEXT(E("Arrow"), "Titel", "17.0", "sGold")}
  (Class|BFLAshUI|RestyleButton :Button ${E("Btn")})
  (Button|Appearance|SetBackgroundColor :self ${E("Btn")} :InBackgroundColor "(R=1.0,G=1.0,B=1.0,A=0.0)")
  ${TINT(E("Line"), "sLineSoft")})`);
    await writeFn(BPP(B), "SetOpen", `(fn SetOpen (On)
  ; Zeichen: – offen, + zugeklappt (Oswald hat keine Pfeile ▾/▸, 09.10.)
  (Widget|SetText(Text) :self ${E("Arrow")} :InText ${TXT(`(select On "–" "+")`)}))`);
    await writeFn(BPP(B), "Clicked", `(fn Clicked ()
  ; Klick -> WBP_AshHUD.WindowAction(Grp<Gruppe>)
  ${HUDCALL("WindowAction", `:Action (Utilities|String|StringToName (Utilities|String|Append "Grp" (Utilities|String|ToString(Integer) ${HV("Group")})))`)})`);
    await bindClick(BPP(B), "Btn", "Clicked");
    await compile(BPP(B));
  }
  // Werte (Inventar rechts)
  if (go("WBP_AshCharacterValues")) {
    const B = "WBP_AshCharacterValues", E = n => WV(B, n);
    const NAMES = ["val_hunger", "val_thirst", "val_temp", "val_wet", "val_fatigue", "val_insulation", "val_armor", "val_weight"];
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Berufsabzeichen (Ring 69 mit Stufe), Leben/Ausdauer (M_AshBar mit Zahl), Werteliste, Münzen
  ${STYLE}
  ${SETBRUSH(E("BadgeRing"), "Ring")}
  ${TINT(E("BadgeRing"), "sGold")}
  ${STYLE_TEXT(E("BadgeLevel"), "Titel", "27.0", "sGold")}
  ${STYLE_TEXT(E("ProfName"), "Titel", "19.0", "sText")}
  ${STYLE_TEXT(E("ProfNext"), "Fliess", "15.0", "sTextDim")}
  ${SETBRUSH(E("HealthBack"), "BarBack")}
  ${SETBRUSH(E("StaminaBack"), "BarBack")}
  (bind health ${MID(E("HealthFill"), M_BAR)})
  (Variables|Default|SetHealthMID health)
  ${COLOR("health", "Color", "sHealth")}
  (bind stamina ${MID(E("StaminaFill"), M_BAR)})
  (Variables|Default|SetStaminaMID stamina)
  ${COLOR("stamina", "Color", "sStamina")}
  ${STYLE_TEXT(E("HealthText"), "Titel", "17.0", "sText")}
  ${STYLE_TEXT(E("StaminaText"), "Titel", "17.0", "sText")}
  (Widget|SetText(Text) :self ${E("ValuesTitle")} :InText ${UP(ST("val_values"))})
  ${STYLE_TEXT(E("ValuesTitle"), "Titel", "17.0", "sGold")}
  ${NAMES.map((k, i) => `(Widget|SetText(Text) :self ${E(`Name${i}`)} :InText ${ST(k)})
  ${STYLE_TEXT(E(`Name${i}`), "Fliess", "17.0", "sTextDim")}
  ${STYLE_TEXT(E(`Val${i}`), "Titel", "17.0", "sText")}`).join("\n  ")}
  ${SETTEX(E("CoinIcon"), ICON("Muenze"))}
  ${TINT(E("CoinIcon"), "sGold")}
  ${STYLE_TEXT(E("CoinText"), "Titel", "19.0", "sText")}
  ; Nacharbeit 08.10.: Spielername statt Berufsring, Symbol vor jedem Wert, kein Gewicht (steht unter dem Raster), keine Münzen
  ${SETTEX(E("NameIcon"), ICON("Person"))}
  ${TINT(E("NameIcon"), "sGold")}
  ${STYLE_TEXT(E("PlayerName"), "Titel", "22.0", "sText")}
  ${["Hunger", "Durst", "Temperatur", "Naesse", "Muedigkeit", "Kalt", "Kat_Ruestung"].map((n, i) => `${SETTEX(E(`Icon${i}`), ICON(n))}
  ${TINT(E(`Icon${i}`), "sTextDim")}`).join("\n  ")}
  ${VIS(`(Widget|GetParent :self (Widget|GetParent :self ${E("ProfName")}))`, "Collapsed")}
  ${VIS(`(Widget|GetParent :self ${E("CoinText")})`, "Collapsed")}
  ${VIS(`(Widget|GetParent :self ${E("Name7")})`, "Collapsed")})`);
    const PCT = v => TXT(CAT(INT(`(* ${v} 100.0)`), '" %"'));
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; Werte der eigenen Figur (Komponenten am eigenen Pawn, BPI am eigenen Controller): Hunger/Durst in % des Höchstwerts,
  ; Temperatur = Wärme wie der Statuskreis (AC_AshTemperature.GetWarmth01), Nässe/Müdigkeit 0–100 %, Kälteschutz
  ; (AC_AshTemperature.GetInsulation = Ash.Attributes.Insulation), Rüstung (ESRPG-Kennwert Armor). Gewicht und Münzen setzt
  ; WBP_AshHUD aus dem ESRPG-Inventar. Beruf: der mit der meisten Erfahrung (AC_AshProfessions)
  (bind pc (Widget|GetOwningPlayer))
  (bind pawn (Player|GetOwningPlayerPawn))
  (bind (hp hpmax) ${BPI("GetCharacterHealth", "pc")})
  (bind (en enmax) ${BPI("GetCharacterEnergy", "pc")})
  (bind (hunger hmax) ${BPI("GetCharacterHunger", "pc")})
  (bind (thirst tmax) ${BPI("GetCharacterThirst", "pc")})
  ${SCALAR(HV("HealthMID"), "Fill", RATIO("hp", "hpmax"))}
  ${SCALAR(HV("StaminaMID"), "Fill", RATIO("en", "enmax"))}
  (Widget|SetText(Text) :self ${E("HealthText")} :InText ${TXT(CAT(INT("hp"), '" / "', INT("hpmax")))})
  (Widget|SetText(Text) :self ${E("StaminaText")} :InText ${TXT(CAT(INT("en"), '" / "', INT("enmax")))})
  (Widget|SetText(Text) :self ${E("Val0")} :InText ${PCT(RATIO("hunger", "hmax"))})
  (Widget|SetText(Text) :self ${E("Val1")} :InText ${PCT(RATIO("thirst", "tmax"))})
  (bind temp (Actor|GetComponentbyClass :self pawn :ComponentClass ${TEMP_C}))
  (if ${VALID("temp")}
    (Widget|SetText(Text) :self ${E("Val2")} :InText ${PCT("(Class|ACAshTemperature|GetWarmth01 :self temp)")})
    (Widget|SetText(Text) :self ${E("Val5")} :InText ${TXT(INT("(Class|ACAshTemperature|GetInsulation :self temp)"))}))
  (bind water (Actor|GetComponentbyClass :self pawn :ComponentClass ${WATER_C}))
  (if ${VALID("water")}
    (Widget|SetText(Text) :self ${E("Val3")} :InText ${PCT(CLAMP01("(/ (Class|ACAshWater|GetWetness :self water) 100.0)"))}))
  (bind fatigue (Actor|GetComponentbyClass :self pawn :ComponentClass ${FATIGUE_C}))
  (if ${VALID("fatigue")}
    (Widget|SetText(Text) :self ${E("Val4")} :InText ${PCT(CLAMP01("(/ (Class|ACAshFatigue|GetFatigue :self fatigue) 100.0)"))}))
  (CallFunction|RefreshArmor)
  (Widget|SetText(Text) :self ${E("PlayerName")} :InText ${TXT("(PlayerState|GetPlayerName :self (Class|Pawn|GetPlayerState :self pawn))")}))`);
    await writeFn(BPP(B), "RefreshArmor", `(fn RefreshArmor ()
  ; Rüstung: ESRPG-Kennwert Armor der eigenen Figur (BP_AttributesComponent)
  (bind pawn (Player|GetOwningPlayerPawn))
  (bind attrs (Actor|GetComponentbyClass :self pawn :ComponentClass ${ATTR_C}))
  (bind attrsC (Utilities|Casting|CastToBP_AttributesComponent :Object attrs)
    (:then
      (Widget|SetText(Text) :self ${E("Val6")} :InText ${TXT(INT(`(Class|BPAttributesComponent|GetAttributeValue :self attrsC :Attribute ${TAGLIT("EasyRPG.Attributes.Base.Armor")})`))}))
    (:CastFailed)))`);
    await writeFn(BPP(B), "RefreshProfession", `(fn RefreshProfession ()
  ; Berufsabzeichen: der Beruf mit der meisten Erfahrung (AC_AshProfessions.GetProgress), Stufe im Ring, „nächste Stufe 40 %“
  (bind pawn (Player|GetOwningPlayerPawn))
  (bind prof (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self pawn :ComponentClass ${PROF_C}))
    (:then
      (bind (l0 f0 x0 n0) (Class|ACAshProfessions|GetProgress :self prof :Index 0))
      (bind (l1 f1 x1 n1) (Class|ACAshProfessions|GetProgress :self prof :Index 1))
      (bind (l2 f2 x2 n2) (Class|ACAshProfessions|GetProgress :self prof :Index 2))
      (bind best (select (and (> x1 x0) (>= x1 x2)) 1 (select (and (> x2 x0) (> x2 x1)) 2 0)))
      (bind (lv fr xp nx) (Class|ACAshProfessions|GetProgress :self prof :Index best))
      (bind pname (Utilities|Array|Get(acopy) (Class|ACAshProfessions|GetProfessionNames :self prof) best))
      (Widget|SetText(Text) :self ${E("ProfName")} :InText ${STK(CAT('"prof_"', "(Utilities|String|ToString(Name) pname)"))})
      (Widget|SetText(Text) :self ${E("BadgeLevel")} :InText ${TXT(ISTR("lv"))})
      (Widget|SetText(Text) :self ${E("ProfNext")} :InText ${TXT(FMT("prof_next", INT("(* fr 100.0)")))}))
    (:CastFailed)))`);
    await compile(BPP(B));
  }
  // Figur (Inventar Mitte)
  if (go("WBP_AshFigure")) {
    const B = "WBP_AshFigure", E = n => WV(B, n);
    const LABELS = ["eq_head", "eq_body", "eq_hands", "eq_legs", "eq_feet", "eq_backpack", "eq_neck", "eq_ring1", "eq_ring2"];
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Silhouette (ESRPG UI_Character rendert keine Vorschau, CharacterRenderImage ohne Pinsel); Plätze rechts mit Beschriftung in
  ; Versalien (die Schrift-Untergrenze MinFontPx 15 hebt die 11,5 px der Vorgabe an)
  ${STYLE}
  ${SETTEX(E("Silhouette"), SILHOUETTE)}
  ${LABELS.map((k, i) => `(Widget|SetText(Text) :self ${E(`SlotLabel${i}`)} :InText ${UP(ST(k))})
  ${STYLE_TEXT(E(`SlotLabel${i}`), "Titel", "11.5", "sTextDim")}`).join("\n  ")}
  ; Halskette, Ring 1, Ring 2: Ash-Platzhalter (gedimmt, Tooltip), bis ESRPG weitere Ausrüstungsarten bekommt (Siegelkette)
  ${[6, 7, 8].map(i => `${SETBRUSH(E(`PHBack${i}`), "Box")}
  ${SETTEX(E(`PHIcon${i}`), ICON(i === 6 ? "Halskette" : "Ring"))}
  ${TINT(E(`PHIcon${i}`), "sTextDim")}
  (Widget|SetRenderOpacity :self ${E(`SlotBox${i}`)} :InOpacity 0.5)
  ${TIP(E(`SlotBox${i}`), ST("eq_seal_later"))}`).join("\n  ")})`);
    await compile(BPP(B));
  }
  // Filterzeile über dem Inventar-Raster (Nacharbeit 08.10.)
  if (go("WBP_AshInvFilter")) {
    const B = "WBP_AshInvFilter", E = n => WV(B, n);
    const ICONS = ["Kat_Alles", "Kat_Werkzeug", "Kat_Waffen", "Kat_Ruestung", "Kat_Nahrung", "Kat_Material", "Kat_Bauteile", "Kat_Quest"];
    const NAMES = ["flt_all", "flt_tools", "flt_weapons", "flt_clothes", "flt_food", "flt_material", "flt_build", "flt_quest"];
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Symbole mit Tooltip-Namen (Alle, Werkzeuge, Waffen, Kleidung, Nahrung, Material, Bauteile, Quest), Suchfeld mit Lupe
  ${STYLE}
  ${ICONS.map((n, i) => `${SETTEX(E(`FIcon${i}`), ICON(n))}
  (Class|BFLAshUI|RestyleButton :Button ${E(`FBtn${i}`)})
  ${TIP(E(`FBtn${i}`), ST(NAMES[i]))}`).join("\n  ")}
  (Appearance|SetBrush :self ${E("SearchBack")} :InBrush ${BRUSH("Box")})
  ${SETTEX(E("SearchIcon"), ICON("Suche"))}
  ${TINT(E("SearchIcon"), "sTextDim")}
  (Class|EditableText|SetHintText :self ${E("SearchText")} :HintText ${ST("inv_search")})
  (CallFunction|Pick :Index 0))`);
    await writeFn(BPP(B), "Pick", `(fn Pick (Index)
  ; gewählte Kategorie Gold, die anderen grau (0 = Alle)
  ${STYLE}
  (Variables|Default|SetFilter Index)
  ${ICONS.map((n, i) => TINT(E(`FIcon${i}`), `(Math|Color|SelectColor :A sGold :B sTextDim :bPickA (== Index ${i}))`)).join("\n  ")})`);
    for (let i = 0; i < 8; i++) {
      await writeFn(BPP(B), `Pick${i}`, `(fn Pick${i} () (CallFunction|Pick :Index ${i}))`);
      await bindClick(BPP(B), `FBtn${i}`, `Pick${i}`);
    }
    await writeFn(BPP(B), "MatchesCat", `(fn MatchesCat (Cat Name)
  ; Filter (0 = Alle) und Suche (Teilstring ohne Groß/Klein) für eine Kategorie und einen Namen – Inventar-Fächer und Rezepte
  (bind q (Utilities|String|ToLower (Utilities|String|Trim ${STR(`(Class|EditableText|GetText :self ${E("SearchText")})`)})))
  (return (and (or (== ${HV("Filter")} 0) (== Cat ${HV("Filter")})) (or (Utilities|String|IsEmpty q) (Utilities|String|Contains :SearchIn (Utilities|String|ToLower Name) :Substring q)))))`);
    await writeFn(BPP(B), "Matches", `(fn Matches (Item)
  ; passt ein Fach-Inhalt zu Filter und Suche? Kategorie aus BFL_AshUI.ItemCategory, Name = Anzeigename (MatchesCat); leere Fächer
  ; passen nur ohne Filter und ohne Suche
  (if (ItemsLibrary|State|ItemIsValid :Item Item)
    (bind ok (CallFunction|MatchesCat :Cat (Class|BFLAshUI|ItemCategory :Item Item) :Name ${STR("(ItemsLibrary|Property|GetItemName :Item Item)")}))
    (return ok)
    (else
      (bind q (Utilities|String|Trim ${STR(`(Class|EditableText|GetText :self ${E("SearchText")})`)}))
      (return (and (== ${HV("Filter")} 0) (Utilities|String|IsEmpty q))))))`);
    await writeFn(BPP(B), "SetCraftMode", `(fn SetCraftMode ()
  ; Herstellen (Fassung 2): dieselbe Filterzeile über den Rezepten – Werkzeug, Überleben (statt Nahrung), Stationen (statt Quest);
  ; Kategorien der Rezepte: WBP_AshHUD.RecipeCategory
  ${TIP(E("FBtn1"), ST("grp_tools"))}
  ${TIP(E("FBtn4"), ST("flt_survival"))}
  ${SETTEX(E("FIcon7"), ICON("Fackel"))}
  ${TIP(E("FBtn7"), ST("flt_stations"))}
  ; Knöpfe ohne Abstand, Suchfeld 132 px (≥ 8,5 em, „Suchen …“ ganz; linke Spalte im Herstellen 564)
  ${[0, 1, 2, 3, 4, 5, 6, 7].map(i => `(Layout|HorizontalBoxSlot|SetPadding :self (Slot|SlotasHorizontalBoxSlot :Widget ${E(`FBtn${i}`)}) :InPadding (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))`).join("\n  ")}
  (bind size (Utilities|Casting|CastToSizeBox :Object (Widget|Panel|GetChildAt :self ${E("SearchBack")} :Index 0))
    (:then
      (Layout|SizeBox|SetWidthOverride :self size :InWidthOverride 132.0))
    (:CastFailed)))`);
    await compile(BPP(B));
  }
  // Zerstören-Rückfrage (Fix-Runde 2)
  if (go("WBP_AshConfirm")) {
    const B = "WBP_AshConfirm", E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Kasten im Tooltip-Stil, Text Oswald 21, Hinweise „Leer Zerstören · Esc Abbrechen“; fokussierbar (hält die Tasten, solange offen)
  ${STYLE}
  (Variables|Interaction|SetIsFocusable true)
  (Appearance|SetBrush :self ${E("Root")} :InBrush ${BRUSH("Tooltip")})
  ${STYLE_TEXT(E("MsgText"), "Titel", "21.0", "sText")}
  (Widget|Panel|ClearChildren :self ${E("Hints")})
  (Widget|AddChildtoHorizontalBox :self ${E("Hints")} :Content (Class|BFLAshUI|MakeKeyHint :Key ${ST("key_name_space")} :Verb ${ST("key_destroy")}))
  (bind esc (Widget|AddChildtoHorizontalBox :self ${E("Hints")} :Content (Class|BFLAshUI|MakeKeyHint :Key ${TXT('"Esc"')} :Verb ${ST("key_cancel")})))
  (Layout|HorizontalBoxSlot|SetPadding :self esc :InPadding (Utilities|Struct|MakeMargin 22.0 0.0 0.0 0.0)))`);
    await writeFn(BPP(B), "SetMessage", `(fn SetMessage (Message)
  (Widget|SetText(Text) :self ${E("MsgText")} :InText Message))`);
    await writeFn(BPP(B), "Answer", `(fn Answer (Yes)
  ; Antwort an WBP_AshHUD.ConfirmDestroy (ja = Stapel über den Server entfernen)
  ${HUDCALL("ConfirmDestroy", ":Yes Yes")})`);
    await writeFn(BPP(B), "OnPreviewKeyDown", `(fn OnPreviewKeyDown (MyGeometry InKeyEvent)
  ; solange offen hat die Rückfrage den Fokus: Leer bestätigt, Esc bricht ab, jede andere Taste (auch Enter) wird verbraucht – so
  ; erreicht keine Taste den ESRPG-Pfad (Benutzen, Schließen) oder das HUD
  (CallFunction|ForwardKey :Key (Input|KeyEvent|GetKey :Input InKeyEvent))
  (return (Widget|EventReply|Handled)))`);
    await writeFn(BPP(B), "ForwardKey", `(fn ForwardKey (Key)
  ; Taste an WBP_AshHUD.ConfirmKey (Tastentabelle KeyActions: 13 Leer = ja, 0 Esc/Tab = nein; eigene Funktion, der Cast beendet den Ablauf)
  ${HUDCALL("ConfirmKey", ":Key Key")})`);
    await writeFn(BPP(B), "OnKeyDown", `(fn OnKeyDown (MyGeometry InKeyEvent)
  (return (Widget|EventReply|Handled)))`);
    await compile(BPP(B));
  }
  // Questzeile
  if (go("WBP_AshQuestRow")) {
    const B = "WBP_AshQuestRow", E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ${STYLE}
  (Class|BFLAshUI|RestyleButton :Button ${E("Btn")})
  ${SETBRUSH(E("Badge"), "Mark_Quest")}
  ${TINT(E("Badge"), "sGold")}
  ${SETTEX(E("Check"), ICON("Haken"))}
  ${TINT(E("Check"), "sGoodQuality")}
  ${STYLE_TEXT(E("TitleText"), "Fliess", "19.0", "sText")}
  ${STYLE_TEXT(E("PlaceText"), "Fliess", "15.0", "sTextDim")}
  (CallFunction|SetSelected :On false))`);
    await writeFn(BPP(B), "Setup", `(fn Setup (ID Title Place Steps Done Finished)
  ; Zeile: Abzeichen 42, Name, Ort klein, Rautenkette (gefüllt = erledigt), erledigte gedimmt mit Haken
  ${STYLE}
  (Variables|Default|SetNoteID ID)
  (Widget|SetText(Text) :self ${E("TitleText")} :InText Title)
  (Widget|SetText(Text) :self ${E("PlaceText")} :InText Place)
  ${VIS(E("PlaceText"), `(select (Utilities|Text|TextIsEmpty Place) "Collapsed" "HitTestInvisible")`)}
  ${VIS(E("CheckBox"), `(select Finished "HitTestInvisible" "Collapsed")`)}
  (Widget|SetRenderOpacity :self ${E("Row")} :InOpacity (select Finished 0.55 1.0))
  (Widget|Panel|ClearChildren :self ${E("Diamonds")})
  (for i (range Steps)
    (bind box (Game|ConstructObjectfromClass :Class "/Script/UMG.SizeBox" :self (Game|GetGameInstance)))
    (Layout|SizeBox|SetWidthOverride :self box :InWidthOverride 9.0)
    (Layout|SizeBox|SetHeightOverride :self box :InHeightOverride 9.0)
    (bind d (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self (Game|GetGameInstance)))
    (Widget|Panel|AddChild :self box :Content d)
    (Widget|Transform|SetRenderTransformAngle :self box :Angle 45.0)
    ${TINT("d", `(select (< i Done) sGold (Math|Color|LinearColorWhite))`)}
    (Widget|SetRenderOpacity :self d :InOpacity (select (< i Done) 1.0 0.3))
    (bind s (Widget|AddChildtoHorizontalBox :self ${E("Diamonds")} :Content box))
    (Layout|HorizontalBoxSlot|SetPadding :self s :InPadding (Utilities|Struct|MakeMargin 5.0 0.0 0.0 0.0))
    (Layout|HorizontalBoxSlot|SetVerticalAlignment :self s :InVerticalAlignment "VAlign_Center")))`);
    await writeFn(BPP(B), "SetSelected", `(fn SetSelected (On)
  ; gewählte Quest: Kasten mit Goldlinie beim Überfahren (Ash-Knopfstil), sonst durchsichtig
  (Button|Appearance|SetBackgroundColor :self ${E("Btn")} :InBackgroundColor (Utilities|Struct|MakeLinearColor :R 1.0 :G 1.0 :B 1.0 :A (select On 1.0 0.0))))`);
    await writeFn(BPP(B), "Clicked", `(fn Clicked ()
  ${HUDCALL("SelectQuest", `:ID ${HV("NoteID")}`)})`);
    await bindClick(BPP(B), "Btn", "Clicked");
    await compile(BPP(B));
  }
  // Questliste
  if (go("WBP_AshQuestList")) {
    const B = "WBP_AshQuestList", E = n => WV(B, n);
    const NL = "\\n";   // Zeilenumbruch als Escape in der DSL-Zeichenkette (ein echter Umbruch bricht den DSL-Leser)
    await writeFn(BPP(B), "GroupOf", `(fn GroupOf (ID)
  ; Gruppe einer laufenden Quest: aus DT_AshQuestInfo.Group (Paket 12). Die Tabelle gibt es noch nicht (Soft-Prüfung über die
  ; Asset-Registry, kein harter Verweis); bis Paket 12 sie liefert und hier ausliest, stehen alle Quests unter „Nebenquests“
  (return ${ST("grp_side_quests")}))`);
    await writeFn(BPP(B), "CountSteps", `(fn CountSteps (Progress)
  ; Rautenkette aus dem ESRPG-Fortschrittstext (eine Zeile je Quest-Aufgabe, „… 2/5“): Zeilen = Schritte, erledigt = Zahl vor dem
  ; Schrägstrich ≥ Zahl dahinter (die Quest-Aktoren laufen nur auf dem Server, der Text kommt bei jedem Spieler an)
  ; Zeilen = ESRPG-Aufgaben, jede beginnt mit „- “ (ST_Quests „- Collect Bananas [ {0} / {1} ]“); ein Zeilenumbruch lässt sich in der
  ; DSL-Zeichenkette nicht schreiben, darum wird am Spiegelstrich getrennt
  (bind lines (Utilities|String|ParseIntoArray :SourceString ${STR("Progress")} :Delimiter "- " :CullEmptyStrings true))
  (Variables|Default|SetTmpSteps 0)
  (Variables|Default|SetTmpDone 0)
  (for line lines
    (bind l (Utilities|String|TrimTrailing (Utilities|String|Trim line)))
    (if (> (Utilities|String|Len l) 0)
      (Variables|Default|SetTmpSteps (+ ${HV("TmpSteps")} 1))
      (bind slash (Utilities|String|FindSubstring :SearchIn l :Substring "/" :bSearchFromEnd true))
      (if (> slash 0)
        ; ESRPG-Format „- Collect Bananas [ 2 / 5 ]“: Zahl = letztes Wort vor dem Schrägstrich, dahinter die Zielzahl
        (bind (lefts rights splitOk) (Utilities|String|Split :SourceString (Utilities|String|TrimTrailing (Utilities|String|Left :SourceString l :Count slash)) :InStr " " :SearchDir "FromEnd"))
        (bind a (Utilities|String|StringToInteger (select splitOk rights (Utilities|String|Left :SourceString l :Count slash))))
        (bind b (Utilities|String|StringToInteger (Utilities|String|RightChop :SourceString l :Count (+ slash 1))))
        (if (and (> b 0) (>= a b))
          (Variables|Default|SetTmpDone (+ ${HV("TmpDone")} 1))))))
  (return ${HV("TmpSteps")} ${HV("TmpDone")}))`);
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; Questliste links (Fenster-Vorgabe §3): ESRPG-Tagebuch-Einträge (BPI GetJournalNotes); Gruppen Hauptquest · Siedlung ·
  ; Nebenquests (laufende, GroupOf), Erledigt (n) (erledigte und gescheiterte), Notizen (ESRPG-Hinweise); neu gebaut nur bei
  ; Änderung (Sig); gewählte Zeile = Selected (WBP_AshHUD.SelectQuest)
  (bind notes (Interfaces|BPIPlayer|HUD|GetJournalNotesBPI(Message) :self (Widget|GetOwningPlayer)))
  (Variables|Default|SetSig (Utilities|String|ToString(Name) ${HV("Selected")}))
  (for n notes
    (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote n))
    (Variables|Default|SetSig ${CAT(HV("Sig"), '"|"', "(Utilities|String|ToString(Name) nid)", "(Utilities|String|EnumtoString ntype)", STR("nprog"))}))
  (if (not (Utilities|String|EqualExactly(String) ${HV("Sig")} ${HV("Last")}))
    (Variables|Default|SetLast ${HV("Sig")})
    (Widget|Panel|ClearChildren :self ${E("RowBox")})
    (Utilities|Array|Clear ${HV("Rows")})
    ${["grp_main_quest", "grp_settlement", "grp_side_quests"].map(g => `(Variables|Default|SetTmpFlag false)
    (for n notes
      (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote n))
      (if (and (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator0")) (Utilities|Text|EqualExactly(Text) (CallFunction|GroupOf :ID nid) ${ST(g)}))
        (if (not ${HV("TmpFlag")})
          (Variables|Default|SetTmpFlag true)
          (CallFunction|AddHeader :Title ${ST(g)}))
        (CallFunction|AddRow :Note n)))`).join("\n    ")}
    (Variables|Default|SetTmpCount 0)
    (for n notes
      (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote n))
      (if (or (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator1")) (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator2")))
        (Variables|Default|SetTmpCount (+ ${HV("TmpCount")} 1))))
    (if (> ${HV("TmpCount")} 0)
      (CallFunction|AddHeader :Title ${TXT(FMT("grp_done_count", ISTR(HV("TmpCount"))))})
      (for n notes
        (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote n))
        (if (or (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator1")) (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator2")))
          (CallFunction|AddRow :Note n))))
    (Variables|Default|SetTmpFlag false)
    (for n notes
      (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote n))
      (if (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator3"))
        (if (not ${HV("TmpFlag")})
          (Variables|Default|SetTmpFlag true)
          (CallFunction|AddHeader :Title ${ST("grp_notes")}))
        (CallFunction|AddRow :Note n)))
    (if (== (Utilities|Array|Length notes) 0)
      (CallFunction|AddHeader :Title ${ST("journal_empty")}))))`);
    await writeFn(BPP(B), "AddHeader", `(fn AddHeader (Title)
  (bind h (UserInterface|CreateWidget :Class "${CLS("WBP_AshGroupHeader")}" :OwningPlayer (Widget|GetOwningPlayer)))
  (Panel|AddChildtoVerticalBox :self ${E("RowBox")} :Content h)
  (Class|WBPAshGroupHeader|Setup :self h :Title Title))`);
    await writeFn(BPP(B), "AddRow", `(fn AddRow (Note)
  (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote Note))
  (bind (steps done) (CallFunction|CountSteps :Progress nprog))
  (bind finished (or (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator1")) (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator2"))))
  (bind r (UserInterface|CreateWidget :Class "${CLS("WBP_AshQuestRow")}" :OwningPlayer (Widget|GetOwningPlayer)))
  (bind s (Panel|AddChildtoVerticalBox :self ${E("RowBox")} :Content r))
  (Layout|VerticalBoxSlot|SetPadding :self s :InPadding (Utilities|Struct|MakeMargin 0.0 2.0 0.0 2.0))
  (Class|WBPAshQuestRow|Setup :self r :ID nid :Title nname :Place ${TXT('""')} :Steps steps :Done (select finished steps done) :Finished finished)
  (Class|WBPAshQuestRow|SetSelected :self r :On (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) nid) (Utilities|String|ToString(Name) ${HV("Selected")})))
  (Utilities|Array|Add ${HV("Rows")} r))`);
    await compile(BPP(B));
  }
  // Questdetail (Tagebuch Mitte)
  if (go("WBP_AshQuestDetail")) {
    const B = "WBP_AshQuestDetail", E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ${STYLE}
  ${STYLE_TEXT(E("KindText"), "Titel", "17.0", "sGold")}
  (Widget|SetText(Text) :self ${E("GoalsTitle")} :InText ${UP(ST("journal_goals"))})
  (Widget|SetText(Text) :self ${E("RewardTitle")} :InText ${UP(ST("journal_reward"))})
  ${STYLE_TEXT(E("GoalsTitle"), "Titel", "17.0", "sGold")}
  ${STYLE_TEXT(E("RewardTitle"), "Titel", "17.0", "sGold")}
  ${STYLE_TEXT(E("RewardText"), "Fliess", "19.0", "sText")})`);
    await writeFn(BPP(B), "SetQuest", `(fn SetQuest (Kind Reward Tracked Valid)
  ; Kennzeile „Hauptquest · Kapitel 1 · Aktiv“ (ohne DT_AshQuestInfo: Gruppe · Status), Belohnung (RewardLine, sonst Platzhalter)
  (Widget|SetText(Text) :self ${E("KindText")} :InText ${UP("Kind")})
  (Widget|SetText(Text) :self ${E("RewardText")} :InText Reward)
  ${VIS(E("Root"), `(select Valid "SelfHitTestInvisible" "Hidden")`)})`);
    await compile(BPP(B));
  }
  // Ort auf der Karte
  if (go("WBP_AshMapPlace")) {
    const B = "WBP_AshMapPlace", E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ${STYLE}
  ${STYLE_TEXT(E("NameText"), "Fliess", "15.0", "sText")}
  ${STYLE_TEXT(E("Mystery"), "Titel", "24.0", "sGold")})`);
    await writeFn(BPP(B), "Show", `(fn Show (Brush Icon NewLabel Tint Dim)
  ; Schild (Pinsel 50 × 58) mit Symbol, Name 15 px darunter; unbekannt = gedimmt mit „?“
  (Variables|Default|SetLabel NewLabel)
  (Class|Image|SetBrush :self ${E("Shield")} :Brush (Class|BFLAshUI|GetBrush :Name Brush))
  ${TINT(E("Shield"), "Tint")}
  (if ${VALID("Icon")}
    ${SETTEX(E("Icon"), "Icon")})
  ${VIS(E("IconBox"), `(select (and (not Dim) ${VALID("Icon")}) "HitTestInvisible" "Collapsed")`)}
  ${VIS(E("Mystery"), `(select Dim "HitTestInvisible" "Collapsed")`)}
  (Widget|SetText(Text) :self ${E("NameText")} :InText (select Dim ${TXT('"?"')} NewLabel))
  (Widget|SetRenderOpacity :self ${E("Root")} :InOpacity (select Dim 0.45 1.0)))`);
    await compile(BPP(B));
  }
  // Karte
  if (go("WBP_AshMapView")) {
    const B = "WBP_AshMapView", E = n => WV(B, n);
    const LEG = ["map_places", "map_camps", "map_grave", "map_mates", "map_quest", "map_own"];
    const RENDER_C = "/Game/EasySurvivalRPG/Blueprints/Misc/MapRenderSystem/BP_MapRenderActor.BP_MapRenderActor_C";
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Legende (230 px), Infokasten (≥ 422 px), Maßstab „500 Schritt“, Vignette; Orte einmal anlegen; bekannte Orte jede Sekunde
  ; prüfen (auch bei geschlossener Karte; Liste nur zur Laufzeit, siehe Bericht Task 4)
  ${STYLE}
  (Appearance|SetBrush :self ${E("Legend")} :InBrush ${BRUSH("Box")})
  (Appearance|SetBrush :self ${E("Info")} :InBrush ${BRUSH("Box")})
  ${SETBRUSH(E("Vignette"), "Vignette")}
  (Widget|SetText(Text) :self ${E("LegendTitle")} :InText ${UP(ST("map_show"))})
  ${STYLE_TEXT(E("LegendTitle"), "Titel", "17.0", "sGold")}
  ${LEG.map((k, i) => `(Widget|SetText(Text) :self ${E(`LegText${i}`)} :InText ${ST(k)})
  ${STYLE_TEXT(E(`LegText${i}`), "Fliess", "15.0", "sText")}
  (Class|BFLAshUI|RestyleWidget :Widget ${E(`Check${i}`)} :Scope "${SCOPE_WIN}")`).join("\n  ")}
  ${STYLE_TEXT(E("InfoName"), "Titel", "19.0", "sGold")}
  ${STYLE_TEXT(E("InfoServices"), "Fliess", "15.0", "sText")}
  ${TINT(E("ScaleLine"), "sText")}
  (Widget|SetText(Text) :self ${E("ScaleText")} :InText ${ST("map_scale")})
  ${STYLE_TEXT(E("ScaleText"), "Fliess", "15.0", "sText")}
  (CallFunction|Build)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "UpdateKnown" :Time 1.0 :bLooping true))`);
    await ensureFn(BPP(B), "UpdateKnown");
    await ensureFn(BPP(B), "ReadCapture");
    await writeFn(BPP(B), "UpdateKnown", `(fn UpdateKnown ()
  ; jede Sekunde: Orte aus DT_AshPlaces, in deren Radius die eigene Figur steht, gelten ab jetzt als bekannt (KnownPlaces)
  (bind pawn (Player|GetOwningPlayerPawn))
  (if ${VALID("pawn")}
    (for p (Class|BFLAshUI|GetPlaces)
      (bind (pid pname ploc pradius picon pservices) (Utilities|Struct|BreakSAshPlace p))
      (if (<= (Math|Vector|Distance2D(Vector) (Transformation|GetActorLocation :self pawn) ploc) pradius)
        (Utilities|Array|AddUnique ${HV("KnownPlaces")} pid)))))`);
    await writeFn(BPP(B), "Build", `(fn Build ()
  ; je DT_AshPlaces-Zeile ein WBP_AshMapPlace im Karten-Canvas (unten mittig verankert), Questziel-Kreis 77 px
  (if (not ${HV("Built")})
    (Variables|Default|SetBuilt true)
    (for p (Class|BFLAshUI|GetPlaces)
      (bind (pid pname ploc pradius picon pservices) (Utilities|Struct|BreakSAshPlace p))
      (bind m (UserInterface|CreateWidget :Class "${CLS("WBP_AshMapPlace")}" :OwningPlayer (Widget|GetOwningPlayer)))
      (Class|WBPAshMapPlace|SetPlaceID :self m :PlaceID pid)
      (Class|WBPAshMapPlace|SetServices :self m :Services pservices)
      (bind s (CanvasPanel|AddChildtoCanvas :self ${E("Marks")} :Content m))
      (Layout|CanvasSlot|SetAutoSize :self s :InbAutoSize true)
      (Layout|CanvasSlot|SetAlignment :self s :InAlignment ${V2(0.5, 1.0)})
      (Utilities|Array|Add ${HV("Places")} m))
    (bind ring (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self (Game|GetGameInstance)))
    ${SETBRUSH("ring", "Mark_Quest")}
    (bind rs (CanvasPanel|AddChildtoCanvas :self ${E("Marks")} :Content ring))
    (Layout|CanvasSlot|SetSize :self rs :InSize ${V2(77.0, 77.0)})
    (Layout|CanvasSlot|SetAlignment :self rs :InAlignment ${V2(0.5, 0.5)})
    ${VIS("ring", "Collapsed")}
    (Variables|Default|SetQuestRing ring)))`);
    await writeFn(BPP(B), "Project", `(fn Project (World)
  ; Welt -> Kartenbild: ESRPG BP_MapRenderActor nimmt senkrecht von oben auf (Kamera Nick −90°, Gier 0: oben = +X, rechts = +Y),
  ; Breite = CurrentRenderWidth, Mitte = Aufnahme-Ort (folgt der Figur)
  (bind (bw bh) (Math|Vector2D|BreakVector2D (Widget|GetDesiredSize :self ${E("MapBox")})))
  (bind ext (Math|Float|Max(Float) ${HV("Extent")} 1.0))
  (bind u (+ 0.5 (/ (- (.y World) (.y ${HV("Center")})) ext)))
  (bind v (- 0.5 (/ (- (.x World) (.x ${HV("Center")})) ext)))
  (return ${V2("(* u bw)", "(* v bh)")} (and (and (>= u 0.0) (<= u 1.0)) (and (>= v 0.0) (<= v 1.0)))))`);
    await writeFn(BPP(B), "ReadCapture", `(fn ReadCapture ()
  ; Aufnahme-Ausschnitt des ESRPG BP_MapRenderActor (Mitte = Ort, Breite = OrthoWidth); eigene Funktion, weil der Cast den Ablauf
  ; beendet
  (bind render (Actor|GetActorOfClass :ActorClass "${RENDER_C}"))
  (if ${VALID("render")}
    (Variables|Default|SetCenter (Transformation|GetActorLocation :self render))
    (bind capture (Utilities|Casting|CastToSceneCaptureComponent2D :Object (Actor|GetComponentbyClass :self render :ComponentClass "/Script/Engine.SceneCaptureComponent2D"))
      (:then
        (Variables|Default|SetExtent (Class|SceneCaptureComponent2D|GetOrthoWidth :self capture)))
      (:CastFailed))))`);
    await writeFn(BPP(B), "PlaceMark", `(fn PlaceMark (Mark World Show)
  (bind (pos inside) (CallFunction|Project :World World))
  (Layout|CanvasSlot|SetPosition :self (Slot|SlotasCanvasSlot :Widget Mark) :InPosition pos)
  ${VIS("Mark", `(select (and Show inside) "Visible" "Collapsed")`)})`);
    // ACHTUNG: ab Paket 7e schreibt Tools/add_tod_grab.mjs anzeige diese Funktion neu (aus diesem Text) – nach einem Lauf hier
    // add_tod_grab.mjs anzeige wiederholen
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; alle 0,25 s bei offener Karte (Sweep von WBP_AshHUD): Aufnahme-Ausschnitt lesen, Orte (bekannt/unbekannt), Mitspieler grün
  ; mit Name, Grab (neuestes aus BP_AshPlayerState, Paket 7e), Questziel (AshQuestTarget, gestrichelter Kreis 77 px), Legende schaltet je Art,
  ; Infokasten beim Überfahren eines Ortes, Maßstab 500 Schritt = 350 m
  ${STYLE}
  (CallFunction|ReadCapture)
  (bind showPlaces (Widget|IsChecked :self ${E("Check0")}))
  (Widget|SetVisibility :self ${E("Info")} :InVisibility "Collapsed")
  (for m ${HV("Places")}
    (bind known (Utilities|Array|ContainsItem ${HV("KnownPlaces")} (Class|WBPAshMapPlace|GetPlaceID :self m)))
    (Class|WBPAshMapPlace|SetKnown :self m :Known known)
    (for p (Class|BFLAshUI|GetPlaces)
      (bind (pid pname ploc pradius picon pservices) (Utilities|Struct|BreakSAshPlace p))
      (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) pid) (Utilities|String|ToString(Name) (Class|WBPAshMapPlace|GetPlaceID :self m)))
        (Class|WBPAshMapPlace|Show :self m :Brush "Mark_Place" :Icon picon :NewLabel pname :Tint sGold :Dim (not known))
        (CallFunction|PlaceMark :Mark m :World ploc :Show showPlaces)
        (if (and known (Widget|IsHovered :self m))
          (Widget|SetText(Text) :self ${E("InfoName")} :InText ${UP("pname")})
          (Widget|SetText(Text) :self ${E("InfoServices")} :InText pservices)
          (Widget|SetVisibility :self ${E("Info")} :InVisibility "HitTestInvisible")))))
  ; Mitspieler
  (bind own (Player|GetOwningPlayerPawn))
  (Variables|Default|SetMateCount 0)
  (for ps (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState))
    (bind pawn (PlayerState|GetPawn :self ps))
    (if (and ${VALID("pawn")} (Utilities|Operators|NotEqual(!=) pawn own))
      (if (>= ${HV("MateCount")} (Utilities|Array|Length ${HV("Mates")}))
        (bind nm (UserInterface|CreateWidget :Class "${CLS("WBP_AshMapPlace")}" :OwningPlayer (Widget|GetOwningPlayer)))
        (bind ns (CanvasPanel|AddChildtoCanvas :self ${E("Marks")} :Content nm))
        (Layout|CanvasSlot|SetAutoSize :self ns :InbAutoSize true)
        (Layout|CanvasSlot|SetAlignment :self ns :InAlignment ${V2(0.5, 0.5)})
        (Utilities|Array|Add ${HV("Mates")} nm))
      (bind mate (Utilities|Array|Get(acopy) ${HV("Mates")} ${HV("MateCount")}))
      (Class|WBPAshMapPlace|Show :self mate :Brush "Mark_Player" :Icon "None" :NewLabel ${TXT("(PlayerState|GetPlayerName :self ps)")} :Tint sXP :Dim false)
      (CallFunction|PlaceMark :Mark mate :World (Transformation|GetActorLocation :self pawn) :Show (Widget|IsChecked :self ${E("Check3")}))
      (Variables|Default|SetMateCount (+ ${HV("MateCount")} 1))))
  (for k (range ${HV("MateCount")} (Utilities|Array|Length ${HV("Mates")}))
    ${VIS(`(Utilities|Array|Get(acopy) ${HV("Mates")} k)`, "Collapsed")})
  ; Grab (Paket 7e): genau eine Marke, neuestes eigenes Grab aus BP_AshPlayerState (statt Actor-Tags); Questziel über Tag (Paket 12)
  (bind (gLoc gFound) (Class|BFLAshUI|GetMyGrave :Player (Widget|GetOwningPlayer)))
  (Variables|Default|SetGraveCount 0)
  (if gFound
    (if (< (Utilities|Array|Length ${HV("Graves")}) 1)
      (bind gm (UserInterface|CreateWidget :Class "${CLS("WBP_AshMapPlace")}" :OwningPlayer (Widget|GetOwningPlayer)))
      (bind gs (CanvasPanel|AddChildtoCanvas :self ${E("Marks")} :Content gm))
      (Layout|CanvasSlot|SetAutoSize :self gs :InbAutoSize true)
      (Layout|CanvasSlot|SetAlignment :self gs :InAlignment ${V2(0.5, 1.0)})
      (Utilities|Array|Add ${HV("Graves")} gm))
    (bind grave (Utilities|Array|Get(acopy) ${HV("Graves")} 0))
    (Class|WBPAshMapPlace|Show :self grave :Brush "Mark_Grave" :Icon "None" :NewLabel ${ST("map_grave")} :Tint sText :Dim false)
    (CallFunction|PlaceMark :Mark grave :World gLoc :Show (Widget|IsChecked :self ${E("Check2")}))
    (Variables|Default|SetGraveCount 1))
  (for k (range ${HV("GraveCount")} (Utilities|Array|Length ${HV("Graves")}))
    ${VIS(`(Utilities|Array|Get(acopy) ${HV("Graves")} k)`, "Collapsed")})
  (bind targets (Actor|GetAllActorswithTag :Tag "AshQuestTarget"))
  (if (> (Utilities|Array|Length targets) 0)
    (bind (qpos qin) (CallFunction|Project :World (Transformation|GetActorLocation :self (Utilities|Array|Get(acopy) targets 0))))
    (Layout|CanvasSlot|SetPosition :self (Slot|SlotasCanvasSlot :Widget ${HV("QuestRing")}) :InPosition qpos)
    ${VIS(HV("QuestRing"), `(select (and qin (Widget|IsChecked :self ${E("Check4")})) "HitTestInvisible" "Collapsed")`)}
    (else
      ${VIS(HV("QuestRing"), "Collapsed")}))
  ; Maßstab: 1 Schritt = 70 cm (500 Schritt = 350 m); größte Länge aus 500/200/100/50/20/10 Schritt, deren Leiste ≤ 400 px bleibt
  (bind (bw bh) (Math|Vector2D|BreakVector2D (Widget|GetDesiredSize :self ${E("MapBox")})))
  (bind perStep (/ (* 70.0 bw) (Math|Float|Max(Float) ${HV("Extent")} 1.0)))
  (bind n (select (<= (* perStep 500.0) 400.0) 500 (select (<= (* perStep 200.0) 400.0) 200 (select (<= (* perStep 100.0) 400.0) 100
    (select (<= (* perStep 50.0) 400.0) 50 (select (<= (* perStep 20.0) 400.0) 20 10))))))
  (Layout|SizeBox|SetWidthOverride :self ${E("ScaleBar")} :InWidthOverride (Math|Float|Max(Float) (* perStep (Math|Conversions|ToFloat(Integer) n)) 4.0))
  (Widget|SetText(Text) :self ${E("ScaleText")} :InText ${TXT(FMT("map_scale_n", "(Utilities|String|ToString(Integer) n)"))}))`);
    await compile(BPP(B));
  }
  // Gegenstandswerte (Herstellen rechts oben)
  if (go("WBP_AshItemValues")) {
    const B = "WBP_AshItemValues", E = n => WV(B, n);
    const NAMES = ["val_damage", "val_chop", "val_durability", "val_weight"];
    const ICONS = ["Kat_Waffen", "Kat_Werkzeug", "Kat_Ruestung", "Gewicht"];
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Herstellen Fassung 2: kompakt – Symbol, Name (Fließtext 14, grau), Zahl (Oswald 14) je Wert in einer Zeile, Berufszeile 13
  ${STYLE}
  (Widget|SetText(Text) :self ${E("TitleText")} :InText ${UP(ST("val_values"))})
  ${STYLE_TEXT(E("TitleText"), "Titel", "17.0", "sGold")}
  ${NAMES.map((k, i) => `(Widget|SetText(Text) :self ${E(`Name${i}`)} :InText ${ST(k)})
  ${SETTEX(E(`Icon${i}`), ICON(ICONS[i]))}
  ${TINT(E(`Icon${i}`), "sTextDim")}
  ${STYLE_TEXT(E(`Name${i}`), "Fliess", "14.0", "sTextDim")}
  ${STYLE_TEXT(E(`Val${i}`), "Titel", "14.0", "sText")}`).join("\n  ")}
  ${STYLE_TEXT(E("ProfLine"), "Fliess", "13.0", "sTextDim")}
  ${SETBRUSH(E("ProfBack"), "BarBack")}
  (bind mid ${MID(E("ProfFill"), M_BAR)})
  (Variables|Default|SetProfMID mid)
  ${COLOR("mid", "Color", "sXP")})`);
    await writeFn(BPP(B), "ShowRecipe", `(fn ShowRecipe (Recipe)
  ; Werte des Ergebnisses (DT_Items über ESRPG ItemsLibrary): Schaden, Fällen (Ausrüstungs-Kennwerte Damage/WoodcuttingDamage),
  ; Haltbarkeit, Gewicht; Berufsleiste des Rezept-Berufs (AC_AshProfessions RecipeNames/RecipeProfession)
  (bind (rid rname rdesc ricon results required rtime rxp rtags) (Utilities|Struct|BreakSTRBlueprint Recipe))
  (if (> (Utilities|Array|Length results) 0)
    (bind (handle amount charges dur decay) (Utilities|Struct|BreakSTRItem (Utilities|Array|Get(acopy) results 0)))
    (bind item (ItemsLibrary|Utility|MakeItems|MakeItemByHandle :ItemHandle handle))
    (bind attrs (ItemsLibrary|Property|GetItemEquipmentAttributes :Item item))
    (bind (dok dmg) (GameLibrary|Attributes|GetAttributeValue :Attributes attrs :Attribute ${TAGLIT("EasyRPG.Attributes.Base.Damage")}))
    (bind (cok chop) (GameLibrary|Attributes|GetAttributeValue :Attributes attrs :Attribute ${TAGLIT("EasyRPG.Attributes.Base.WoodcuttingDamage")}))
    (bind maxDur (ItemsLibrary|Property|GetItemMaxDurability :Item item))
    ; Fassung 2: nur Werte, die das Ergebnis hat (Gewicht immer)
    ${VIS(E("Row0"), `(select dok "HitTestInvisible" "Collapsed")`)}
    ${VIS(E("Row1"), `(select cok "HitTestInvisible" "Collapsed")`)}
    ${VIS(E("Row2"), `(select (> maxDur 0.0) "HitTestInvisible" "Collapsed")`)}
    (Widget|SetText(Text) :self ${E("Val0")} :InText ${TXT(`(select dok ${INT("dmg")} "–")`)})
    (Widget|SetText(Text) :self ${E("Val1")} :InText ${TXT(`(select cok ${INT("chop")} "–")`)})
    (Widget|SetText(Text) :self ${E("Val2")} :InText ${TXT(`(select (> maxDur 0.0) ${INT("maxDur")} "–")`)})
    (Widget|SetText(Text) :self ${E("Val3")} :InText ${TXT("(Utilities|String|ToString(Float) (ItemsLibrary|Property|GetItemWeight :Item item))")}))
  (bind prof (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass ${PROF_C}))
    (:then
      (bind ri (Utilities|Array|FindItem (Class|ACAshProfessions|GetRecipeNames :self prof) rid))
      (bind pname (select (>= ri 0) (Utilities|Array|Get(acopy) (Class|ACAshProfessions|GetRecipeProfession :self prof) (Math|Integer|Max(Integer) ri 0)) (Utilities|Array|Get(acopy) (Class|ACAshProfessions|GetProfessionNames :self prof) 0)))
      ; Rezepte ohne bekannten Beruf (kein Eintrag in RecipeNames oder Beruf nicht in ProfessionNames): Berufsleiste weg, nie ein
      ; fehlender Text-Schlüssel
      (bind piRaw (Utilities|Array|FindItem (Class|ACAshProfessions|GetProfessionNames :self prof) pname))
      (bind pi (Math|Integer|Max(Integer) piRaw 0))
      (bind known (and (>= ri 0) (>= piRaw 0)))
      ${VIS(E("ProfLine"), `(select known "HitTestInvisible" "Collapsed")`)}
      ${VIS(`(Widget|GetParent :self (Widget|GetParent :self ${E("ProfFill")}))`, `(select known "HitTestInvisible" "Collapsed")`)}
      (bind (lv fr xp nx) (Class|ACAshProfessions|GetProgress :self prof :Index pi))
      (Widget|SetText(Text) :self ${E("ProfLine")} :InText ${TXT(FMT("prof_line", STR(STK(CAT('"prof_"', "(Utilities|String|ToString(Name) pname)"))), ISTR("lv"), INT("(* fr 100.0)")))})
      ${SCALAR(HV("ProfMID"), "Fill", "fr")})
    (:CastFailed)))`);
    await compile(BPP(B));
  }
  // Stationskasten (Herstellen rechts unten)
  if (go("WBP_AshStationBox")) {
    const B = "WBP_AshStationBox", E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Kasten, Titel Oswald 17 in Versalien, rechts Hinweis/„… arbeitet hier“ 14 grau, Brennstoffzeile 14 + Leiste (Herstellen Fassung 2)
  ${STYLE}
  (Appearance|SetBrush :self ${E("Frame")} :InBrush ${BRUSH("Box")})
  ${STYLE_TEXT(E("StationName"), "Titel", "17.0", "sText")}
  ${STYLE_TEXT(E("WorkerText"), "Fliess", "14.0", "sTextDim")}
  (Widget|SetText(Text) :self ${E("FuelLabel")} :InText ${ST("craft_fuel")})
  ${STYLE_TEXT(E("FuelLabel"), "Fliess", "14.0", "sText")}
  ${STYLE_TEXT(E("FuelState"), "Fliess", "14.0", "sTextDim")}
  ${SETBRUSH(E("FuelBack"), "BarBack")}
  (bind fuel ${MID(E("FuelFill"), M_BAR)})
  (Variables|Default|SetFuelMID fuel)
  ${COLOR("fuel", "Color", "sWarmth")})`);
    const STATIONS = [["Workbench", "st_workbench"], ["Campfire", "st_campfire"], ["Furnace", "st_furnace"], ["Mortar", "st_mortar"], ["Anvil", "st_anvil"], ["TailorBench", "st_tailorbench"], ["TanningRack", "st_tanningrack"], ["CharcoalKiln", "st_charcoalkiln"], ["BeeSkep", "st_beeskep"], ["MasonBench", "st_masonbench"], ["AlchemyTable", "st_alchemytable"], ["PressBarrel", "st_pressbarrel"], ["MillStone", "st_millstone"]];
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; Station = Besitzer der laufenden ESRPG-Handwerks-Komponente (BP_PlayerManagerComponent.CurrentCraftingComponent): Name,
  ; „Mara arbeitet hier“ (AC_AshCraftTracker.LastActive, nur auf dem Host), Brennstoff (BP_FuelGeneratorComponent: an/aus und
  ; Rest des Brennzyklus, nur wo es die Komponente gibt)
  (bind mgr (Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self (Widget|GetOwningPlayer) :ComponentClass ${MGR_C}))
    (:then
      (bind craft (Class|BPPlayerManagerComponent|GetCurrentCraftingComponent :self mgr))
      (if ${VALID("craft")}
        (bind station (Components|GetOwner :self craft))
        (bind cname (Utilities|GetObjectName :Object station))
        (bind key ${STATIONS.reduceRight((rest, [teil, key]) => `(select (Utilities|String|Contains :SearchIn cname :Substring "${teil}") "${key}" ${rest})`, '"st_body"')})
        (Widget|SetText(Text) :self ${E("StationName")} :InText ${UP(STK("key"))})
        (Variables|Default|SetStationTitle ${STK("key")})
        (CallFunction|ShowWorker :Station station)
        (CallFunction|ShowFuel :Station station)))
    (:CastFailed)))`);
    await writeFn(BPP(B), "ShowWorker", `(fn ShowWorker (Station)
  ; „Mara arbeitet hier“: AC_AshCraftTracker.LastActive (nur auf dem Host vorhanden)
        (bind tracker (Utilities|Casting|CastToAC_AshCraftTracker :Object (Actor|GetComponentbyClass :self Station :ComponentClass ${TRACKER_C}))
          (:then
            (bind who (Class|ACAshCraftTracker|GetLastActive :self tracker))
            (if ${VALID("who")}
              (Widget|SetText(Text) :self ${E("WorkerText")} :InText ${TXT(FMT("craft_works", "(PlayerState|GetPlayerName :self (Class|Controller|GetPlayerState :self who))"))})
              ${VIS(E("WorkerText"), "HitTestInvisible")}
              (else
                ${VIS(E("WorkerText"), "Collapsed")})))
          (:CastFailed
            ${VIS(E("WorkerText"), "Collapsed")})))`);
    await writeFn(BPP(B), "ShowFuel", `(fn ShowFuel (Station)
  ; Brennstoffzeile nur mit BP_FuelGeneratorComponent: rechts „brennt“/„aus“, Leiste voll/leer (Text links: SetFuelText vom HUD)
        (bind fuel (Utilities|Casting|CastToBP_FuelGeneratorComponent :Object (Actor|GetComponentbyClass :self Station :ComponentClass ${FUEL_C}))
          (:then
            ${VIS(E("FuelCol"), "HitTestInvisible")}
            ; ponytail: Leiste zeigt nur an/aus (Brennzyklus-Zeitgeber ist privat in ESRPG); Restdauer, wenn ESRPG sie freigibt
            (bind on (Interfaces|BPIInteractionObject|IsTurnedonBPI(Message) :self Station))
            (Widget|SetText(Text) :self ${E("FuelState")} :InText (select on ${ST("craft_burning")} ${ST("craft_out")}))
            ${SCALAR(HV("FuelMID"), "Fill", "(select on 1.0 0.0)")})
          (:CastFailed
            ${VIS(E("FuelCol"), "Collapsed")})))`);
    await writeFn(BPP(B), "SetTitles", `(fn SetTitles (Title Right)
  ; Kasten ohne Station (Rucksack im Herstellen): Titel in Versalien, rechts Hinweis (leer = aus); keine Brennstoffzeile
  (Widget|SetText(Text) :self ${E("StationName")} :InText ${UP("Title")})
  (Widget|SetText(Text) :self ${E("WorkerText")} :InText Right)
  ${VIS(E("WorkerText"), `(select (Utilities|Text|TextIsEmpty Right) "Collapsed" "HitTestInvisible")`)}
  ${VIS(E("FuelCol"), "Collapsed")})`);
    await writeFn(BPP(B), "SetFuelText", `(fn SetFuelText (Label)
  (Widget|SetText(Text) :self ${E("FuelLabel")} :InText Label))`);
    await compile(BPP(B));
  }
  // Rezept rechts (Herstellen Fassung 2)
  if (go("WBP_AshRecipePanel")) {
    const B = "WBP_AshRecipePanel", E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Kasten (Box), Bildkasten, Name Oswald 22, Art · Qualität Oswald 13 grau, Beschreibung 15 grau, Zutaten-Zeilen 15 (Zahl Oswald 15),
  ; Menge Oswald 22, Dauer Oswald 17, Warteschlange Oswald 13 / 14, Trennlinien
  ${STYLE}
  (Appearance|SetBrush :self ${E("Frame")} :InBrush ${BRUSH("Box")})
  ${SETBRUSH(E("IconBack"), "Box")}
  ${STYLE_TEXT(E("NameText"), "Titel", "22.0", "sText")}
  ${STYLE_TEXT(E("TypeText"), "Titel", "13.0", "sTextDim")}
  ${STYLE_TEXT(E("DescText"), "Fliess", "15.0", "sTextDim")}
  (Widget|SetText(Text) :self ${E("IngTitle")} :InText ${UP(ST("craft_ingredients"))})
  ${STYLE_TEXT(E("IngTitle"), "Titel", "13.0", "sTextDim")}
  ${[0, 1, 2, 3, 4, 5].map(i => `${SETBRUSH(E(`IBack${i}`), "Box")}
  ${STYLE_TEXT(E(`IName${i}`), "Fliess", "15.0", "sText")}
  ${STYLE_TEXT(E(`IVal${i}`), "Titel", "15.0", "sText")}`).join("\n  ")}
  (Widget|SetText(Text) :self ${E("AmountLabel")} :InText ${ST("craft_amount")})
  ${STYLE_TEXT(E("AmountLabel"), "Fliess", "15.0", "sTextDim")}
  ${STYLE_TEXT(E("AmountText"), "Titel", "22.0", "sText")}
  (Widget|SetText(Text) :self ${E("DurLabel")} :InText ${ST("craft_time")})
  ${STYLE_TEXT(E("DurLabel"), "Fliess", "15.0", "sTextDim")}
  ${STYLE_TEXT(E("DurText"), "Titel", "17.0", "sText")}
  (Widget|SetText(Text) :self ${E("QueueTitle")} :InText ${UP(ST("craft_queue"))})
  ${STYLE_TEXT(E("QueueTitle"), "Titel", "13.0", "sTextDim")}
  ${STYLE_TEXT(E("QueueInfo"), "Fliess", "14.0", "sTextDim")}
  ${TINT(E("QLine"), "sLineSoft")}
  ${TINT(E("VLine"), "sLineSoft")})`);
    await writeFn(BPP(B), "SetRow", `(fn SetRow (Index Icon Name Value Ok Show)
  ; Zutaten-Zeile Index (0–5): Symbol, Name, „Vorrat / Bedarf“ grün wenn genug, sonst rot; Show = false blendet sie aus
  ${STYLE}
  (switch int Index
    ${[0, 1, 2, 3, 4, 5].map(i => `(:${i}
      ${VIS(E(`IRow${i}`), `(select Show "HitTestInvisible" "Collapsed")`)}
      (if Show
        ${SETTEX(E(`IIcon${i}`), "Icon")}
        (Widget|SetText(Text) :self ${E(`IName${i}`)} :InText Name)
        (Widget|SetText(Text) :self ${E(`IVal${i}`)} :InText Value)
        ${TEXTCOLOR(E(`IVal${i}`), "(Math|Color|SelectColor :A sGoodQuality :B sRed :bPickA Ok)")}))`).join("\n    ")}
    (:Default)))`);
    await compile(BPP(B));
  }
}

// ---------- 3) Bibliothek: Platz-Tönung der Bauteile ----------
if (step("bfl")) {
  await writeFn(BFL, "BuildTint", `(fn BuildTint (ItemRow)
  ; Bauteil-Tönung je DT_Items-Zeile (S7even 07.10. „farblich abgesetzt“): 0 kein Bauteil, 1 Holz, 2 Stein. Bauteil = ESRPG-Typ
  ; Building (ItemsLibrary.ItemIsBuilding); Stein = Zeilenname enthält „_Stone_“ (Ash_Build_Stone_*), alle übrigen Bauteile Holz
  (bind item (ItemsLibrary|Utility|MakeItems|MakeItemByHandle :ItemHandle (ItemsLibrary|Utility|Transformations|ItemIDToHandle :ItemID ItemRow)))
  (return (select (ItemsLibrary|State|ItemIsBuilding :Item item) (select (Utilities|String|Contains :SearchIn (Utilities|String|ToString(Name) ItemRow) :Substring "_Stone_") 2 1) 0)))`);
  await writeFn(BFL, "StyleSlot", `(fn StyleSlot (Slot)
  ; Platz-Hintergrund eines ESRPG-Fachs (UI_ItemSlot; Bild ohne Variable = erstes Kind des Overlays unter ItemOverlay): Bauteile
  ; Holz ocker / Stein schiefer (Pinsel TintWood/TintStone, 60 %), sonst Kasten; der Rahmen (Qualität) bleibt
  (bind back (Utilities|Casting|CastToImage :Object (Widget|Panel|GetChildAt :self (Widget|GetParent :self (Class|UIItemSlot|GetItemOverlay :self Slot)) :Index 0))
    (:then
      (bind data (Class|UIItemSlot|GetItemData :self Slot))
      ; Bauteil direkt am Fach-Inhalt (kein Umweg über die Zeile: ein leeres Fach gäbe in ESRPG „Wrong ItemID“)
      (bind building (and (ItemsLibrary|State|ItemIsValid :Item data) (ItemsLibrary|State|ItemIsBuilding :Item data)))
      (bind stone (Utilities|String|Contains :SearchIn (Utilities|String|ToString(Name) (ItemsLibrary|Property|GetItemID :Item data)) :Substring "_Stone_"))
      (bind kind (select building (select stone 2 1) 0))
      (switch int kind
        (:0
          (Class|Image|SetBrush :self back :Brush (CallFunction|GetBrush :Name "Box"))
          (Class|Image|SetColorandOpacity :self back :ColorAndOpacity (Math|Color|LinearColorWhite)))
        (:1
          (Class|Image|SetBrush :self back :Brush (CallFunction|GetBrush :Name "TintWood"))
          (Class|Image|SetColorandOpacity :self back :ColorAndOpacity "(R=1.0,G=1.0,B=1.0,A=0.6)"))
        (:2
          (Class|Image|SetBrush :self back :Brush (CallFunction|GetBrush :Name "TintStone"))
          (Class|Image|SetColorandOpacity :self back :ColorAndOpacity "(R=1.0,G=1.0,B=1.0,A=0.6)"))
        (:Default)))
    (:CastFailed)))`);
  await writeFn(BFL, "ItemCategory", `(fn ItemCategory (Item)
  ; Filter-/Sortier-Kategorie (Nacharbeit 08.10.): 1 Werkzeuge, 2 Waffen (auch Munition), 3 Kleidung, 4 Nahrung, 5 Material,
  ; 6 Bauteile, 7 Quest, 0 = kein Gegenstand. Vorrang Quest > Bauteil > Werkzeug > Waffe > Kleidung > Nahrung, Rest Material: ESRPG
  ; markiert auch Bauteile, Werkzeuge und Munition als verbrauchbar (ItemTags EasyRPG.Items.Consumable)
  (if (ItemsLibrary|State|ItemIsValid :Item Item)
    (return (select (ItemsLibrary|State|ItemIsQuestItem :Item Item) 7 (select (ItemsLibrary|State|ItemIsBuilding :Item Item) 6
      (select (ItemsLibrary|State|ItemIsTool :Item Item) 1
      (select (or (ItemsLibrary|State|ItemIsWeapon :Item Item) (GameplayTags|HasTag :TagContainer (ItemsLibrary|Property|GetItemTags :Item Item) :Tag ${TAGLIT("EasyRPG.Items.Ammo")} :bExactMatch false)) 2
      (select (ItemsLibrary|State|ItemIsEquipment :Item Item) 3 (select (ItemsLibrary|State|ItemIsConsumable :Item Item) 4 5)))))))
    (else
      (return 0))))`);
  await compile(BFL);
}

// ---------- 3b) Bibliothek: SizeBox-Größe freigeben (Herstellen Fassung 2) ----------
// Seit dem 08.10. gibt es im Editor zwei Knoten mit der Kennung „Layout|SizeBox|ClearWidthOverride“ (bzw. …Height…): SizeBox und
// SizeBoxComponent (UI-Bauteile); die DSL nimmt den ersten (SizeBoxComponent) und scheitert. Darum je eine BFL-Funktion, deren Knoten
// mit declaring_class SizeBox angelegt und verdrahtet wird; Graphen rufen (Class|BFLAshUI|ClearWidth|ClearHeight :Box …).
if (step("bfl") || CRAFT2) {
  for (const [fn, node] of [["ClearWidth", "Layout|SizeBox|ClearWidthOverride"], ["ClearHeight", "Layout|SizeBox|ClearHeightOverride"]]) {
    const graph = { refPath: `${BFL}:${fn}` };
    const nodes = await call("find_nodes", { graph, title: "" });
    for (const n of nodes) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
    const entry = nodes.find(n => /FunctionEntry/.test(n.refPath));
    const made = await call("create_node", { graph, type_id: node, pos: { x: 400, y: 0 }, declaring_class: { refPath: "/Script/UMG.SizeBox" } });
    const [ei, ni] = await call("get_node_infos", { nodes: [entry, made] });
    const pin = (info, dir, name) => ({ direction: dir, index_id: info[dir === "EGPD_Output" ? "output_pins" : "input_pins"].findIndex(p => p.name === name), node: dir === "EGPD_Output" ? entry : made });
    await call("connect_pins", { output_pin: pin(ei, "EGPD_Output", "then"), input_pin: pin(ni, "EGPD_Input", "execute") });
    await call("connect_pins", { output_pin: pin(ei, "EGPD_Output", "Box"), input_pin: pin(ni, "EGPD_Input", "self") });
    console.log(`${TAG} BFL_AshUI.${fn} geschrieben`);
  }
  await compile(BFL);
}
// Tooltip in Ash-Schrift: SetToolTipText zeigt immer Roboto (Slate-Grundschrift, kein Asset). Fertiges UI_DescriptionToolTip ohne feste Breite;
// ab dem zweiten Aufruf nur noch den Text tauschen, RefreshSelected ruft das alle 0,25 s. Tip leer = Designer-Text des Widgets (BtnFill, fix_tooltips_ash.mjs)
if (step("bfl") || step("tip")) {
  await writeFn(BFL, "SetAshTip", `(fn SetAshTip (Target Tip)
  (bind text (select (Utilities|Text|TextIsEmpty Tip) (Class|Widget|GetToolTipText :self Target) Tip))
  (bind alt (Utilities|Casting|CastToUI_DescriptionToolTip :Object (Class|Widget|GetToolTipWidget :self Target))
    (:then
      (Class|UIDescriptionToolTip|SetDescriptionText :self alt :DescriptionText text)
      (Class|UIDescriptionToolTip|UpdateWidget :self alt))
    (:CastFailed
      (bind neu (UserInterface|CreateWidget :Class "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_DescriptionToolTip.UI_DescriptionToolTip_C" :OwningPlayer (Widget|GetOwningPlayer :self Target)))
      (Class|UIDescriptionToolTip|SetDescriptionText :self neu :DescriptionText text)
      (Widget|SetToolTip :self Target :Widget neu)
      (bind box (Utilities|Casting|CastToSizeBox :Object (CallFunction|FindRoot :Widget (Class|UIDescriptionToolTip|GetDescriptionLabel :self neu)))
        (:then
          (CallFunction|ClearWidth :Box box))))))`);
  await compile(BFL);
}

// ---------- 4) WBP_AshHUD: Fensterebene ----------
const FRAMEVAR = { Inventar: "FrameInv", Tagebuch: "FrameJournal", Karte: "FrameMap", Herstellen: "FrameCraft", Fertigkeiten: "FrameSkills",
  Berufe: "FrameProf", Zauberbuch: "FrameSpells" };
const FRAME = w => `(Variables|Default|Get${FRAMEVAR[w]})`;
const OWNER = "(Widget|GetOwningPlayer)";
const INV = UIHUD("InventoryContainer");
const SLOTS_INV = `(Class|UIItemSlotsBox|GetItemSlots :self (Class|UIInventory|GetItemSlotsBox :self ${INV}))`;
const GROUPS = ["grp_tools", "grp_weapons", "grp_clothes", "grp_survival", "grp_material", "grp_found", "grp_walls", "grp_roofs", "grp_doors", "grp_stations", "grp_furnish",
  "grp_stairs", "grp_small"];   // 28.10. Kapitel Bauen: 11 Treppen und Rampen, 12 Kleinteile (House Forge)
const HAS = (s, words) => `(or ${words.map(w => `(Utilities|String|Contains :SearchIn ${s} :Substring "${w}")`).reduce((a, b) => `(or ${a} ${b})`)} false)`;
const FILLARR = (v, items) => `(Utilities|Array|Clear ${HV(v)})
      ${items.map(x => `(Utilities|Array|Add ${HV(v)} ${x})`).join("\n      ")}`;
// Rahmen-Aufbau mit Feldern über HUD-Variablen (der DSL-Knoten MakeArray hat nur einen Eingang)
const SETUP = (f, title, tabs, pages, l, r) => `${FILLARR("TabTexts", tabs)}
      ${FILLARR("Pages", pages)}
      (Class|WBPAshWindowFrame|Setup :self ${f} :Title ${title} :Tabs ${HV("TabTexts")} :Pages ${HV("Pages")} :LeftW ${l} :RightW ${r})`;
const FOOTER = (f, pairs) => `${FILLARR("Keys", pairs.map(([k]) => TXT(`"${k}"`)))}
      ${FILLARR("Verbs", pairs.map(([, v]) => ST(v)))}
      (Class|WBPAshWindowFrame|SetFooter :self ${f} :Keys ${HV("Keys")} :Verbs ${HV("Verbs")})`;
// eine Fußzeilen-Taste an die Fußzeile ft hängen (Herstellen Fassung 3: rechts neben der Schnellleiste)
const FOOTKEY = (k, v) => { const n = `fk${k.replace(/\W/g, "")}`; return `(bind ${n} (Widget|AddChildtoHorizontalBox :self ft :Content (Class|BFLAshUI|MakeKeyHint :Key ${TXT(`"${k}"`)} :Verb ${ST(v)})))
  (Layout|HorizontalBoxSlot|SetPadding :self ${n} :InPadding (Utilities|Struct|MakeMargin 18.0 0.0 0.0 0.0))`; };
const FULL = ["Inventar", "Tagebuch", "Karte", "Herstellen", "Fertigkeiten", "Berufe", "Zauberbuch"];
// Ring-Stelle eines Fensters (−1 = kein Ring-Fenster), als Ausdruck
const RINGIDX = w => RING_W.reduceRight((acc, name, i) => `(select ${IS(w, WLIT(name))} ${i} ${acc})`, "-1");
const ASHPAGE = w => `(or (or ${IS(w, WLIT("Fertigkeiten"))} ${IS(w, WLIT("Berufe"))}) ${IS(w, WLIT("Zauberbuch"))})`;
const ITEM_OK = s => `(ItemsLibrary|State|ItemIsValid :Item (Class|UIItemSlot|GetItemData :self ${s}))`;
const EQUIP = ["Equipment_HeadSlot", "Equipment_BodySlot", "Equipment_HandsSlot", "Equipment_PantsSlot", "Equipment_FeetSlot", "Equipment_BackpackSlot"];
const SBI = UIHUD("SelectedBlueprintInfo");

if (step("hud")) {
  // craft2: EnsureFrames enthielt die alte Warteschlange des Stationskastens (QueueSlot/Buttons, jetzt entfernt) – vorab leeren, sonst
  // kompiliert WBP_AshHUD bei jedem write_graph_dsl davor nicht (EnsureFrames wird unten neu geschrieben)
  if (CRAFT2 && (!ONLYFN || ONLYFN.includes("EnsureFrames"))) for (const n of await call("find_nodes", { graph: { refPath: `${WBP}:EnsureFrames` }, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  // parameterlose Hilfsfunktionen vorab anlegen (Aufrufe stehen teils vor ihrer Definition; mit Parametern: setup_windows.py)
  for (const fn of ["HotbarTint", "FitInventory", "LayoutCrafting", "SelectDefaultQuest", "CraftSelected", "ToggleTrack", "RefreshQuestDetail",
    "RefreshCrafting", "RefreshSelected", "AshTestEnableMap", "UnfitInventory", "ContainerTitleOf", "WatchWindows"]) await ensureFn(WBP, fn);
  await writeFn(WBP, "AshBuild", `(fn AshBuild ()
  ; Umbau der geerbten ESRPG-Bauteile nach CreateHUD (BP_AshHUD): 1) HUD „Hexer-Grundriss“ (Task 3, AshBuildHud), 2) Fensterebene
  ; (Task 4, EnsureFrames: Rahmen, Hintergrund, ESRPG-Fenster in die NamedSlots umgehängt), 3) Stil, 4) Tasten und Fenster-Wächter
  (Development|PrintString :InString "Ash: HUD-Gerüst" :bPrintToScreen false :bPrintToLog true)
  (CallFunction|AshBuildHud)
  (CallFunction|EnsureFrames)
  (CallFunction|AshStyleHUD)
  (CallFunction|AshStyleWindows)
  (Variables|Interaction|SetIsFocusable true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "WatchWindows" :Time 0.1 :bLooping true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "HotbarTint" :Time 0.5 :bLooping true)
  ; 10.10.: Host gibt die Spielerzahl der Welt („Welt eröffnen“) über den GameState an alle (Pausemenü „Gruppe · n von m“)
  (bind gs (Utilities|Casting|CastToBP_AshGameState :Object (Game|GetGameState))
    (:then
      (if (Networking|HasAuthority :self gs)
        (bind agi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
          (:then
            (Class|BPAshGameState|SetAshMaxPlayers :self gs :AshMaxPlayers (Class|BPAshGameInstance|GetHostMaxPlayers :self agi)))
          (:CastFailed))))
    (:CastFailed)))`);
  await ensureFn(WBP, "HotbarTint");
  await writeFn(WBP, "HotbarTint", `(fn HotbarTint ()
  ; alle 0,5 s: Bauteile in der Schnellleiste getönt (BFL_AshUI.StyleSlot)
  (for s (Class|UIItemSlotsBox|GetItemSlots :self (Class|UIHotbar|GetItemSlotsBox :self ${UIHUD("HotBar")}))
    (Class|BFLAshUI|StyleSlot :Slot s)))`);
  await writeFn(WBP, "MakeText", `(fn MakeText (Text SizePx)
  (bind t (Game|ConstructObjectfromClass :Class "/Script/UMG.TextBlock" :self (Game|GetGameInstance)))
  (Widget|SetText(Text) :self t :InText Text)
  (Class|BFLAshUI|StyleText :Text t :Role "${ROLE.Fliess}" :SizePx SizePx :Color (Math|Color|LinearColorWhite))
  (return t))`);
  await writeFn(WBP, "AddButton", `(fn AddButton (Panel Action Label)
  ; Ash-Knopf (WBP_AshActionButton) mit Aktion für WindowAction; in einer HorizontalBox 12 px Abstand rechts
  (bind b (UserInterface|CreateWidget :Class "${CLS("WBP_AshActionButton")}" :OwningPlayer ${OWNER}))
  (Class|WBPAshActionButton|Setup :self b :NewAction Action :Label Label :NewFlat false)
  (bind hb (Utilities|Casting|CastToHorizontalBox :Object Panel)
    (:then
      (bind s (Widget|AddChildtoHorizontalBox :self hb :Content b))
      (Layout|HorizontalBoxSlot|SetPadding :self s :InPadding (Utilities|Struct|MakeMargin 0.0 0.0 12.0 0.0))
      (return b))
    (:CastFailed
      (Widget|Panel|AddChild :self Panel :Content b)
      (return b))))`);
  await writeFn(WBP, "Stashed", `(fn Stashed (Widget)
  ; ESRPG-Fenster, deren Teile umgehängt sind, in die unsichtbare Ablage (Collapsed: keine Treffer, keine Bindungs-Sichtbarkeit)
  (Widget|RemovefromParent :self Widget)
  (Widget|Panel|AddChild :self ${HV("Stash")} :Content Widget))`);
  await writeFn(WBP, "Fill", `(fn Fill (Holder Content)
  ; Content in Holder umhängen (nur wenn es woanders hängt)
  (if (and ${VALID("Content")} (Utilities|Operators|NotEqual(!=) (Widget|GetParent :self Content) Holder))
    (Widget|RemovefromParent :self Content)
    (Widget|Panel|AddChild :self Holder :Content Content)))`);
  await writeFn(WBP, "FrameOf", `(fn FrameOf (Window)
  ; Rahmen je Fenster (Variablen; die Map Frames trägt dieselben Rahmen), sonst keiner
  (switch Utilities|FlowControl|Switch|SwitchonE_AshWindow Window
    ${Object.entries(FRAMEVAR).map(([w, v]) => `(:${W(w)}
      (return ${HV(v)}))`).join("\n    ")}))`);
  await writeFn(WBP, "MakeFrame", `(fn MakeFrame (Window)
  ; Rahmen eines Vollbild-Fensters in die Wurzel-Leinwand (ZOrder 1: über UI_ItemDropBorder −1 und den HUD-Teilen 0), Vollbild,
  ; unsichtbar bis SetWindow; Titel, Reiter, Spalten, Fußzeile je Fenster (Fenster-Vorgabe §2–§5); Rückgabe je Fall (der Schalter
  ; beendet den Ablauf)
  (bind f (UserInterface|CreateWidget :Class "${CLS("WBP_AshWindowFrame")}" :OwningPlayer ${OWNER}))
  (bind s (CanvasPanel|AddChildtoCanvas :self ${HV("HudCanvas")} :Content f))
  (Layout|CanvasSlot|SetAnchors :self s :InAnchors (Utilities|Struct|MakeAnchors :Minimum ${V2("0.0", "0.0")} :Maximum ${V2("1.0", "1.0")}))
  (Layout|CanvasSlot|SetOffsets :self s :InOffset (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))
  (Layout|CanvasSlot|SetZOrder :self s :InZOrder 1)
  ${VIS("f", "Collapsed")}
  (Utilities|Map|Add ${HV("Frames")} Window f)
  (switch Utilities|FlowControl|Switch|SwitchonE_AshWindow Window
    (:${W("Inventar")}
      ${SETUP("f", ST("win_inventory"), [ST("win_inventory")], [0], "576.0", "422.0")}
      ${FOOTER("f", [["Enter", "key_use"], ["R", "key_drop"], ["Entf", "key_destroy"], ["F", "key_sort"], ["Q/E", "key_tabs"], ["Esc", "key_back"]])}
      (Class|WBPAshWindowFrame|SetRing :self f :Active 0)
      (return f))
    (:${W("Tagebuch")}
      ${SETUP("f", ST("win_journal"), [ST("win_journal")], [0], "576.0", "578.0")}
      ${FOOTER("f", [["F", "key_track"], ["M", "key_on_map"], ["Q/E", "key_tabs"], ["Esc", "key_back"]])}
      (Class|WBPAshWindowFrame|SetRing :self f :Active 4)
      (return f))
    (:${W("Karte")}
      ${SETUP("f", ST("win_map"), [ST("win_map")], [0], "0.0", "0.0")}
      ${FOOTER("f", [["Q/E", "key_tabs"], ["M", "key_close"]])}
      (Class|WBPAshWindowFrame|SetRing :self f :Active 5)
      (return f))
    (:${W("Herstellen")}
      ${SETUP("f", ST("win_crafting"), [ST("key_craft")], [0], "564.0", "416.0")}
      (Class|WBPAshWindowFrame|SetRing :self f :Active 1)
      (return f))
    ${[["Fertigkeiten", "win_skills", 3], ["Berufe", "win_professions", 2], ["Zauberbuch", "win_spells", 6]].map(([w, t, r]) => `(:${W(w)}
      ${SETUP("f", ST(t), [ST(t)], [0], "0.0", "0.0")}
      ${FOOTER("f", [["Q/E", "key_tabs"], ["Esc", "key_back"]])}
      (Class|WBPAshWindowFrame|SetRing :self f :Active ${r})
      (return f))`).join("\n    ")}))`);
  await writeFn(WBP, "EnsureFrames", `(fn EnsureFrames ()
  ; einmal je HUD (AshBuild): Hintergrund (BackgroundBlur 8 + Schwarz 60 %, unter UI_ItemDropBorder), Ablage, vier Rahmen, und die
  ; ESRPG-Teile in ihre Slots (Entscheidung 0008, Weg A: Umhängen behält Variablen, Bindungen, Fach-Aktualisierung und Ziehen).
  ; Inventar und Behälter-Fenster wandern je nach Fenster (LayoutWindow), alles andere bleibt, wo es hier hingehängt wird.
  ${STYLE}
  (if (not ${HV("Built")})
    (Variables|Default|SetBuilt true)
    (bind canvas ${HV("HudCanvas")})
    (bind outer (Game|GetGameInstance))
    ${FILLARR("Groups", GROUPS.map(ST))}
    ; Hintergrund
    (bind blur (Game|ConstructObjectfromClass :Class "/Script/UMG.BackgroundBlur" :self outer))
    (Appearance|SetBlurStrength :self blur :InStrength 8.0)
    (bind dim (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self outer))
    (Class|Image|SetColorandOpacity :self dim :ColorAndOpacity "(R=0.0,G=0.0,B=0.0,A=0.6)")
    (Widget|Panel|AddChild :self blur :Content dim)
    (bind bs (CanvasPanel|AddChildtoCanvas :self canvas :Content blur))
    (Layout|CanvasSlot|SetAnchors :self bs :InAnchors (Utilities|Struct|MakeAnchors :Minimum ${V2("0.0", "0.0")} :Maximum ${V2("1.0", "1.0")}))
    (Layout|CanvasSlot|SetOffsets :self bs :InOffset (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))
    (Layout|CanvasSlot|SetZOrder :self bs :InZOrder -3)
    ${VIS("blur", "Collapsed")}
    (Variables|Default|SetBlur blur)
    (Variables|Default|SetDim dim)
    ; Ablage
    (bind stash (Game|ConstructObjectfromClass :Class "/Script/UMG.Overlay" :self outer))
    (CanvasPanel|AddChildtoCanvas :self canvas :Content stash)
    ${VIS("stash", "Collapsed")}
    (Variables|Default|SetStash stash)
    ; Rahmen
    ${FULL.map(w => `(bind f${w} (CallFunction|MakeFrame :Window ${WLIT(w)}))
    (Variables|Default|Set${FRAMEVAR[w]} f${w})`).join("\n    ")}
    ; Inventar (Fassung 2, 08.10.): links Filterzeile, Raster, Knöpfe Fallenlassen · Zerstören · Sortieren, Gewichtsleiste + Münzen;
    ; Mitte Figur (mittig im Fenster: rechte Spalte mit gleichem Außenmaß wie die linke); rechts Spielername und Werte
    (Layout|HorizontalBoxSlot|SetPadding :self (Slot|SlotasHorizontalBoxSlot :Widget (Class|WBPAshWindowFrame|GetRightBox :self fInventar)) :InPadding (Utilities|Struct|MakeMargin 182.0 0.0 0.0 0.0))
    (bind col (Game|ConstructObjectfromClass :Class "/Script/UMG.VerticalBox" :self outer))
    (bind filter (UserInterface|CreateWidget :Class "${CLS("WBP_AshInvFilter")}" :OwningPlayer ${OWNER}))
    (bind fslot (Panel|AddChildtoVerticalBox :self col :Content filter))
    (Layout|VerticalBoxSlot|SetPadding :self fslot :InPadding (Utilities|Struct|MakeMargin 0.0 0.0 0.0 12.0))
    (Variables|Default|SetInvFilter filter)
    (bind holder (Game|ConstructObjectfromClass :Class "/Script/UMG.SizeBox" :self outer))
    (Widget|Panel|AddChild :self col :Content holder)
    (bind buttons (Game|ConstructObjectfromClass :Class "/Script/UMG.HorizontalBox" :self outer))
    (bind bd (CallFunction|AddButton :Panel buttons :Action "Drop" :Label ${ST("key_drop")}))
    (bind bx (CallFunction|AddButton :Panel buttons :Action "Destroy" :Label ${ST("key_destroy")}))
    ${STYLE_TEXT("(Class|WBPAshActionButton|GetLabelText :self bx)", "Titel", "17.0", "sRed")}
    (bind bsort (CallFunction|AddButton :Panel buttons :Action "Sort" :Label ${ST("key_sort")}))
    (bind bslot (Panel|AddChildtoVerticalBox :self col :Content buttons))
    (Layout|VerticalBoxSlot|SetPadding :self bslot :InPadding (Utilities|Struct|MakeMargin 0.0 14.0 0.0 0.0))
    ; Gewichtsleiste mit Zahl und Münzen in einer Zeile (Texte aus dem ESRPG-Inventar, SweepWindow)
    (bind wrow (Game|ConstructObjectfromClass :Class "/Script/UMG.HorizontalBox" :self outer))
    (bind wbox (Game|ConstructObjectfromClass :Class "/Script/UMG.SizeBox" :self outer))
    (Layout|SizeBox|SetWidthOverride :self wbox :InWidthOverride 18.0)
    (Layout|SizeBox|SetHeightOverride :self wbox :InHeightOverride 18.0)
    (bind wicon (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self outer))
    ${SETTEX("wicon", ICON("Gewicht"))}
    ${TINT("wicon", "sTextDim")}
    (Widget|Panel|AddChild :self wbox :Content wicon)
    (bind ws0 (Widget|AddChildtoHorizontalBox :self wrow :Content wbox))
    (Layout|HorizontalBoxSlot|SetVerticalAlignment :self ws0 :InVerticalAlignment "VAlign_Center")
    (bind bar (Game|ConstructObjectfromClass :Class "/Script/UMG.SizeBox" :self outer))
    (Layout|SizeBox|SetHeightOverride :self bar :InHeightOverride 6.0)
    (bind barStack (Game|ConstructObjectfromClass :Class "/Script/UMG.Overlay" :self outer))
    (Widget|Panel|AddChild :self bar :Content barStack)
    (bind barBack (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self outer))
    ${SETBRUSH("barBack", "BarBack")}
    (bind bbs (Widget|AddChildtoOverlay :self barStack :Content barBack))
    (Layout|OverlaySlot|SetHorizontalAlignment :self bbs :InHorizontalAlignment "HAlign_Fill")
    (Layout|OverlaySlot|SetVerticalAlignment :self bbs :InVerticalAlignment "VAlign_Fill")
    (bind barFill (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self outer))
    (bind bfs (Widget|AddChildtoOverlay :self barStack :Content barFill))
    (Layout|OverlaySlot|SetHorizontalAlignment :self bfs :InHorizontalAlignment "HAlign_Fill")
    (Layout|OverlaySlot|SetVerticalAlignment :self bfs :InVerticalAlignment "VAlign_Fill")
    (bind wmid ${MID("barFill", M_BAR)})
    ${COLOR("wmid", "Color", "sStamina")}
    (Variables|Default|SetWeightMID wmid)
    (bind ws1 (Widget|AddChildtoHorizontalBox :self wrow :Content bar))
    (Layout|HorizontalBoxSlot|SetVerticalAlignment :self ws1 :InVerticalAlignment "VAlign_Center")
    (Layout|HorizontalBoxSlot|SetPadding :self ws1 :InPadding (Utilities|Struct|MakeMargin 10.0 0.0 12.0 0.0))
    (Layout|HorizontalBoxSlot|SetSize :self ws1 :InSize (Utilities|Struct|MakeSlateChildSize :Value 1.0 :SizeRule "Fill"))
    (bind wtext (CallFunction|MakeText :Text ${TXT('""')} :SizePx 15.0))
    (bind ws2 (Widget|AddChildtoHorizontalBox :self wrow :Content wtext))
    (Layout|HorizontalBoxSlot|SetVerticalAlignment :self ws2 :InVerticalAlignment "VAlign_Center")
    (Variables|Default|SetWeightLine wtext)
    (bind cbox0 (Game|ConstructObjectfromClass :Class "/Script/UMG.SizeBox" :self outer))
    (Layout|SizeBox|SetWidthOverride :self cbox0 :InWidthOverride 18.0)
    (Layout|SizeBox|SetHeightOverride :self cbox0 :InHeightOverride 18.0)
    (bind cicon (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self outer))
    ${SETTEX("cicon", ICON("Muenze"))}
    ${TINT("cicon", "sGold")}
    (Widget|Panel|AddChild :self cbox0 :Content cicon)
    (bind ws3 (Widget|AddChildtoHorizontalBox :self wrow :Content cbox0))
    (Layout|HorizontalBoxSlot|SetVerticalAlignment :self ws3 :InVerticalAlignment "VAlign_Center")
    (Layout|HorizontalBoxSlot|SetPadding :self ws3 :InPadding (Utilities|Struct|MakeMargin 22.0 0.0 6.0 0.0))
    (bind ctext0 (CallFunction|MakeText :Text ${TXT('""')} :SizePx 15.0))
    ${STYLE_TEXT("ctext0", "Titel", "17.0", "sText")}
    (bind ws4 (Widget|AddChildtoHorizontalBox :self wrow :Content ctext0))
    (Layout|HorizontalBoxSlot|SetVerticalAlignment :self ws4 :InVerticalAlignment "VAlign_Center")
    (Variables|Default|SetCoinLine ctext0)
    (bind wslot (Panel|AddChildtoVerticalBox :self col :Content wrow))
    (Layout|VerticalBoxSlot|SetPadding :self wslot :InPadding (Utilities|Struct|MakeMargin 0.0 14.0 0.0 0.0))
    ; Rückfrage „Wirklich zerstören? …“ mitten über dem Inventar (WBP_AshConfirm: Leer ja, Esc nein, hält den Fokus)
    (bind cbox (UserInterface|CreateWidget :Class "${CLS("WBP_AshConfirm")}" :OwningPlayer ${OWNER}))
    (bind cos (Widget|AddChildtoOverlay :self (Class|WBPAshWindowFrame|GetRoot :self fInventar) :Content cbox))
    (Layout|OverlaySlot|SetHorizontalAlignment :self cos :InHorizontalAlignment "HAlign_Center")
    (Layout|OverlaySlot|SetVerticalAlignment :self cos :InVerticalAlignment "VAlign_Center")
    ${VIS("cbox", "Collapsed")}
    (Variables|Default|SetConfirmBox cbox)
    (Widget|Panel|AddChild :self (Class|WBPAshWindowFrame|GetLeft :self fInventar) :Content col)
    (Variables|Default|SetLeftCol col)
    (Variables|Default|SetInvHolder holder)
    ; ESRPG-Platz des Inventars merken (Fenster ohne Ash-Rahmen – Beute, Handel – zeigen es dort, InvHome), dann in den Rahmen
    (bind invSlot (Slot|SlotasCanvasSlot :Widget ${INV}))
    (Variables|Default|SetInvLayout (Layout|CanvasSlot|GetLayout :self invSlot))
    (Variables|Default|SetInvZ (Layout|CanvasSlot|GetZOrder :self invSlot))
    (CallFunction|Fill :Holder holder :Content ${INV})
    (CallFunction|SetSlotColumns :Box (Class|UIInventory|GetItemSlotsBox :self ${INV}) :Columns 5)
    (CallFunction|FitInventory)
    (bind figure (UserInterface|CreateWidget :Class "${CLS("WBP_AshFigure")}" :OwningPlayer ${OWNER}))
    (Widget|Panel|AddChild :self (Class|WBPAshWindowFrame|GetMid :self fInventar) :Content figure)
    (Variables|Default|SetFigure figure)
    (bind chr ${UIHUD("CharacterInformation")})
    ${EQUIP.map((e, i) => `(CallFunction|Fill :Holder (Class|WBPAshFigure|GetSlot${i} :self figure) :Content (Class|UICharacter|Get${e} :self chr))`).join("\n    ")}
    (bind values (UserInterface|CreateWidget :Class "${CLS("WBP_AshCharacterValues")}" :OwningPlayer ${OWNER}))
    (Widget|Panel|AddChild :self (Class|WBPAshWindowFrame|GetRight :self fInventar) :Content values)
    (Variables|Default|SetValues values)
    (CallFunction|Stashed :Widget chr)
    ; Tagebuch: links Ash-Questliste, Mitte Detail mit dem ESRPG-Fortschrittstext, rechts das ESRPG-Notizfeld (Titel + Text)
    (bind journal ${UIHUD("Journal")})
    (bind list (UserInterface|CreateWidget :Class "${CLS("WBP_AshQuestList")}" :OwningPlayer ${OWNER}))
    (Widget|Panel|AddChild :self (Class|WBPAshWindowFrame|GetLeft :self fTagebuch) :Content list)
    (Variables|Default|SetQuestList list)
    (bind detail (UserInterface|CreateWidget :Class "${CLS("WBP_AshQuestDetail")}" :OwningPlayer ${OWNER}))
    (Widget|Panel|AddChild :self (Class|WBPAshWindowFrame|GetMid :self fTagebuch) :Content detail)
    (Variables|Default|SetQuestDetail detail)
    (CallFunction|Fill :Holder (Class|WBPAshQuestDetail|GetGoalsSlot :self detail) :Content (Class|UIJournal|GetQuestProgressText :self journal))
    (bind track (CallFunction|AddButton :Panel (Class|WBPAshQuestDetail|GetButtons :self detail) :Action "Track" :Label ${ST("key_track")}))
    (Variables|Default|SetTrackButton track)
    (bind onmap (CallFunction|AddButton :Panel (Class|WBPAshQuestDetail|GetButtons :self detail) :Action "OnMap" :Label ${ST("key_on_map")}))
    (bind info (Class|UIJournal|GetJournalNoteInformationBox :self journal))
    (Class|BFLAshUI|ClearWidth :Box info)
    (Class|BFLAshUI|ClearHeight :Box info)
    (CallFunction|Fill :Holder (Class|WBPAshWindowFrame|GetRight :self fTagebuch) :Content info)
    (for i (range 4)
      (bind note (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self outer))
      (Class|Image|SetBrush :self note :Brush ${"(Class|BFLAshUI|GetBrush :Name \"Note\")"})
      (Widget|SetRenderOpacity :self note :InOpacity 0.05)
      (Widget|Transform|SetRenderTransformAngle :self note :Angle (+ -12.0 (* (Math|Conversions|ToFloat(Integer) i) 8.0)))
      ${VIS("note", "HitTestInvisible")}
      (bind ns (Widget|AddChildtoOverlay :self (Class|WBPAshWindowFrame|GetRoot :self fTagebuch) :Content note))
      (Layout|OverlaySlot|SetHorizontalAlignment :self ns :InHorizontalAlignment "HAlign_Left")
      (Layout|OverlaySlot|SetVerticalAlignment :self ns :InVerticalAlignment "VAlign_Top")
      (Layout|OverlaySlot|SetPadding :self ns :InPadding (Utilities|Struct|MakeMargin (+ 180.0 (* (Math|Conversions|ToFloat(Integer) i) 420.0)) (+ 220.0 (* (Math|Conversions|ToFloat(Integer) (Math|Integer|%(Integer) i 2)) 260.0)) 0.0 0.0)))
    (CallFunction|Stashed :Widget journal)
    ; Karte: ESRPG-Kartenbild (Render-Target RT_Map) in die Ash-Karte, Pergament MI_AshMapParchment
    (bind map ${UIHUD("Map")})
    (bind view (UserInterface|CreateWidget :Class "${CLS("WBP_AshMapView")}" :OwningPlayer ${OWNER}))
    (Widget|Panel|AddChild :self (Class|WBPAshWindowFrame|GetMid :self fKarte) :Content view)
    (Variables|Default|SetMapView view)
    (bind mapImage (Class|UIMap|GetMapImage :self map))
    (CallFunction|Fill :Holder (Class|WBPAshMapView|GetMapSlot :self view) :Content mapImage)
    (bind parchment (Class|BFLAshUI|SetImageMaterial :Image mapImage :Material ${MI_MAP}))
    (CallFunction|Stashed :Widget map)
    ; Herstellen (Fassung 2, 08.10.): links Filterzeile (zweite WBP_AshInvFilter) über der ESRPG-Rezeptliste in einer Leinwand (ESRPG
    ; setzt beim Öffnen ihre Canvas-Größe), ESRPG-Kategorien und -Suche aus; Mitte Kasten „Dein Rucksack“ (das Inventar wandert in
    ; CraftInvHolder, LayoutCrafting) und darunter der Stationskasten (Fach der Station); rechts WBP_AshRecipePanel mit Herstellen ·
    ; Anheften · Reparieren, Menge −/+, ESRPG-Warteschlange (Alle · 10 · Leeren) und Werten; ESRPG-Rezeptinfo in die Ablage (bleibt
    ; Quelle des gewählten Rezepts)
    (bind craftLeft (Game|ConstructObjectfromClass :Class "/Script/UMG.VerticalBox" :self outer))
    (Widget|Panel|AddChild :self (Class|WBPAshWindowFrame|GetLeft :self fHerstellen) :Content craftLeft)
    (bind cfilter (UserInterface|CreateWidget :Class "${CLS("WBP_AshInvFilter")}" :OwningPlayer ${OWNER}))
    (bind cfs (Panel|AddChildtoVerticalBox :self craftLeft :Content cfilter))
    (Layout|VerticalBoxSlot|SetPadding :self cfs :InPadding (Utilities|Struct|MakeMargin 0.0 0.0 0.0 12.0))
    (Variables|Default|SetCraftFilter cfilter)
    (bind craftCanvas (Game|ConstructObjectfromClass :Class "/Script/UMG.CanvasPanel" :self outer))
    (bind ccs (Panel|AddChildtoVerticalBox :self craftLeft :Content craftCanvas))
    (Layout|VerticalBoxSlot|SetSize :self ccs :InSize (Utilities|Struct|MakeSlateChildSize :Value 1.0 :SizeRule "Fill"))
    (Variables|Default|SetCraftHolder craftCanvas)
    (bind clist ${UIHUD("CraftingList")})
    ${VIS(`(Widget|Panel|GetChildAt :self (Widget|GetParent :self (Class|UICraftingList|GetBlueprintsBox :self clist)) :Index 0)`, "Collapsed")}
    ${VIS(`(Widget|GetParent :self (Widget|GetParent :self (Class|UICraftingList|GetCategoryAll :self clist)))`, "Collapsed")}
    ${VIS(`(Widget|GetParent :self (Widget|GetParent :self (Class|UICraftingList|GetSearchBox :self clist)))`, "Collapsed")}
    ${VIS(`(Widget|Panel|GetChildAt :self (Widget|GetParent :self (Class|UICraftingQueue|GetCraftingQueueBox :self ${UIHUD("CraftingQueue")})) :Index 0)`, "Collapsed")}
    (Widget|RemovefromParent :self clist)
    (CanvasPanel|AddChildtoCanvas :self craftCanvas :Content clist)
    ; Fassung 3 (09.10.): oben eine Zeile „Dein Rucksack“ | Stationskasten (an Stationen je halbe Breite, von Hand nur der Rucksack),
    ; darunter der Warteschlangen-Kasten (auch von Hand); die Schnellleiste bleibt am HUD-Platz (LayoutWindow)
    (bind cmid (Game|ConstructObjectfromClass :Class "/Script/UMG.VerticalBox" :self outer))
    (Widget|Panel|AddChild :self (Class|WBPAshWindowFrame|GetMid :self fHerstellen) :Content cmid)
    (Variables|Default|SetCraftMid cmid)
    (bind crow (Game|ConstructObjectfromClass :Class "/Script/UMG.HorizontalBox" :self outer))
    (Panel|AddChildtoVerticalBox :self cmid :Content crow)
    (bind bag (UserInterface|CreateWidget :Class "${CLS("WBP_AshStationBox")}" :OwningPlayer ${OWNER}))
    (bind bgs (Widget|AddChildtoHorizontalBox :self crow :Content bag))
    (Layout|HorizontalBoxSlot|SetSize :self bgs :InSize (Utilities|Struct|MakeSlateChildSize :Value 1.0 :SizeRule "Fill"))
    (Variables|Default|SetBagBox bag)
    (bind invHolder (Game|ConstructObjectfromClass :Class "/Script/UMG.SizeBox" :self outer))
    (CallFunction|Fill :Holder (Class|WBPAshStationBox|GetSlotHolder :self bag) :Content invHolder)
    (Variables|Default|SetCraftInvHolder invHolder)
    (bind sb (UserInterface|CreateWidget :Class "${CLS("WBP_AshStationBox")}" :OwningPlayer ${OWNER}))
    (bind sbs (Widget|AddChildtoHorizontalBox :self crow :Content sb))
    (Layout|HorizontalBoxSlot|SetPadding :self sbs :InPadding (Utilities|Struct|MakeMargin 14.0 0.0 0.0 0.0))
    (Layout|HorizontalBoxSlot|SetSize :self sbs :InSize (Utilities|Struct|MakeSlateChildSize :Value 1.0 :SizeRule "Fill"))
    (Variables|Default|SetStationBox sb)
    ; Reparieren (gewählter beschädigter Gegenstand) und Alles reparieren unten im Stationskasten (nur Werkbank, LayoutCrafting)
    (bind rrow (Game|ConstructObjectfromClass :Class "/Script/UMG.HorizontalBox" :self outer))
    (bind rrs (Panel|AddChildtoVerticalBox :self (Class|WBPAshStationBox|GetRoot :self sb) :Content rrow))
    (Layout|VerticalBoxSlot|SetPadding :self rrs :InPadding (Utilities|Struct|MakeMargin 0.0 12.0 0.0 0.0))
    (bind brep (CallFunction|AddButton :Panel rrow :Action "Repair" :Label ${ST("key_repair")}))
    (Variables|Default|SetRepairButton brep)
    (CallFunction|AddButton :Panel rrow :Action "RepairAll" :Label ${ST("craft_repair_all")})
    (bind rp (UserInterface|CreateWidget :Class "${CLS("WBP_AshRecipePanel")}" :OwningPlayer ${OWNER}))
    (Widget|Panel|AddChild :self (Class|WBPAshWindowFrame|GetRight :self fHerstellen) :Content rp)
    (Variables|Default|SetRecipePanel rp)
    (bind iv (UserInterface|CreateWidget :Class "${CLS("WBP_AshItemValues")}" :OwningPlayer ${OWNER}))
    (CallFunction|Fill :Holder (Class|WBPAshRecipePanel|GetValuesSlot :self rp) :Content iv)
    (Variables|Default|SetItemValues iv)
    (bind queue ${UIHUD("CraftingQueue")})
    (CallFunction|Fill :Holder (Class|WBPAshRecipePanel|GetQueueSlot :self rp) :Content queue)
    (bind bmake (CallFunction|AddButton :Panel (Class|WBPAshRecipePanel|GetButtons :self rp) :Action "Make" :Label ${ST("key_craft")}))
    (bind pin (CallFunction|AddButton :Panel (Class|WBPAshRecipePanel|GetButtons :self rp) :Action "Pin" :Label ${ST("key_pin")}))
    (Variables|Default|SetPinButton pin)
    (bind bminus (CallFunction|AddButton :Panel (Class|WBPAshRecipePanel|GetMinusHolder :self rp) :Action "AmtDown" :Label ${TXT('"−"')}))
    (bind bplus (CallFunction|AddButton :Panel (Class|WBPAshRecipePanel|GetPlusHolder :self rp) :Action "AmtUp" :Label ${TXT('"+"')}))
    (bind ball (CallFunction|AddButton :Panel (Class|WBPAshRecipePanel|GetQueueBtns :self rp) :Action "CraftAll" :Label ${ST("craft_all")}))
    (bind bten (CallFunction|AddButton :Panel (Class|WBPAshRecipePanel|GetQueueBtns :self rp) :Action "CraftTen" :Label ${ST("craft_ten")}))
    (bind bclr (CallFunction|AddButton :Panel (Class|WBPAshRecipePanel|GetQueueBtns :self rp) :Action "CraftClear" :Label ${ST("craft_clear")}))
    ; Fassung 3: der Warteschlangen-Block des Rezept-Kastens (Kopf, ESRPG-Warteschlange, Alle · 10 · Leeren) wandert in einen eigenen
    ; Kasten unter Rucksack und Station (Stationskasten-Rahmen ohne eigenen Kopf)
    (bind qf (UserInterface|CreateWidget :Class "${CLS("WBP_AshStationBox")}" :OwningPlayer ${OWNER}))
    (bind qfs (Panel|AddChildtoVerticalBox :self cmid :Content qf))
    (Layout|VerticalBoxSlot|SetPadding :self qfs :InPadding (Utilities|Struct|MakeMargin 0.0 14.0 0.0 0.0))
    (bind qbox (Class|WBPAshRecipePanel|GetQueueBox :self rp))
    (Widget|RemovefromParent :self qbox)
    ; direkt in die Spalte des Kastens (volle Breite, Kopf: Titel links, „Werkbank · 1 läuft“ rechts), Fach-Maßstab hier unbenutzt
    (Panel|AddChildtoVerticalBox :self (Class|WBPAshStationBox|GetRoot :self qf) :Content qbox)
    ${VIS("(Class|WBPAshStationBox|GetSlotScale :self qf)", "Collapsed")}
    ${VIS("(Class|WBPAshStationBox|GetStationName :self qf)", "Collapsed")}
    ${VIS("(Class|WBPAshStationBox|GetWorkerText :self qf)", "Collapsed")}
    (CallFunction|Stashed :Widget ${SBI})
    ; ESRPG-Warteschlange: Wurzel ohne feste Größe (640 × 160; Felder 56 px, RefreshCrafting)
    (CallFunction|SizeRoot :Root (Class|BFLAshUI|FindRoot :Widget (Class|UICraftingQueue|GetCraftingQueueBox :self queue)) :Width -1.0)))`);
  await writeFn(WBP, "CurrentWindow", `(fn CurrentWindow ()
  ; offenes Fenster aus den ESRPG-Zuständen (UI_HUD, Kategorie State). Herstellen: Station = Behälter + Handwerk offen
  ; (OpenCraftingPlace); an der Figur öffnet ESRPG das Handwerk mit dem Inventar, Ash zeigt dann das Inventar, nach dem Knopf
  ; „Herstellen“ (CraftView) das Herstellen-Fenster
  (if (Variables|State|GetDialogueIsOpen)
    (return "${W("Dialog")}")
    (elif (Variables|State|GetTradeIsOpen)
      (return "${W("Handel")}")
      (elif (and (Variables|State|GetContainerIsOpen) (Variables|State|GetCraftingIsOpen))
        (return "${W("Herstellen")}")
        (elif (Variables|State|GetContainerIsOpen)
          (return "${W("Beute")}")
          (elif (Variables|State|GetInventoryIsOpen)
            (return (select ${HV("CraftView")} ${WLIT("Herstellen")} ${WLIT("Inventar")}))
            (elif (Variables|State|GetJournalIsOpen)
              (return "${W("Tagebuch")}")
              (elif (and (Variables|State|GetMapIsOpen) (Variables|State|GetMapEnabled))
                (return "${W("Karte")}")
                (else
                  (return "${W("None")}"))))))))))`);
  await writeFn(WBP, "SetWindow", `(fn SetWindow (Window)
  ; Fensterwechsel: Rahmen und Hintergrund (LayoutWindow), Tastaturfokus aufs HUD, Fenster-Stil neu, Sweep nur bei offenem Fenster
  (Variables|Default|SetOpenWindow Window)
  (Utilities|Array|Clear (Variables|Default|GetSeenWindow))
  (CallFunction|LayoutWindow :Window Window)
  (if ${IS("Window", WLIT("None"))}
    (Variables|Default|SetCraftView false)
    ; Fenster ganz zu: kein Rückweg mehr zur Station (Herstellen ↔ Ring, Fix-Runde 1)
    (Variables|Default|SetStationRing false)
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Sweep")
    (else
      (Widget|SetKeyboardFocus :self self)
      (CallFunction|AshStyleWindows)
      (CallFunction|SweepWindow)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Sweep" :Time 0.25 :bLooping true))))`);
  const SHOWFRAME = w => VIS(FRAME(w), `(select ${IS("Window", WLIT(w))} "SelfHitTestInvisible" "Collapsed")`);
  await writeFn(WBP, "LayoutWindow", `(fn LayoutWindow (Window)
  ; Rahmen des Fensters sichtbar, die anderen weg; Hintergrund (Blur + Schwarz 60 %) nur bei Vollbild-Fenstern; je Fenster die
  ; wandernden ESRPG-Teile (Inventar, Behälter-Fenster der Station) an ihren Platz, Reiter an Stationen, Fußzeile
  (CallFunction|EnsureFrames)
  ${FULL.map(SHOWFRAME).join("\n  ")}
  (bind full ${FULL.map(w => IS("Window", WLIT(w))).reduce((a, b) => `(or ${a} ${b})`)})
  ${VIS(HV("Blur"), `(select full "HitTestInvisible" "Collapsed")`)}
  ; HUD-Teile hinter dem Fenster aus (über die Deckkraft wie bei der Schlafblende), die Schnellleiste bleibt: Gegenstände werden
  ; zwischen Inventar und Schnellleiste gezogen; während der Schlafblende bleibt das HUD aus
  (if (or full (not ${HV("FadeOn")}))
    (CallFunction|SetCinematic :On full))
  (bind bar (or (not full) (or ${IS("Window", WLIT("Inventar"))} ${IS("Window", WLIT("Herstellen"))})))
  (Widget|SetRenderOpacity :self ${UIHUD("HotBar")} :InOpacity (select bar 1.0 0.0))
  (Widget|SetRenderOpacity :self ${HV("WBPAshHotbarLabels")} :InOpacity (select bar 1.0 0.0))
  ; Inventar: Schnellleiste samt Namen 40 px höher (innerhalb der Rahmenlinie), Fußzeile darüber (frei vom Lichtplatz)
  ; Fassung 3 (09.10.): auch im Herstellen sichtbar und an derselben Stelle wie im Inventar (barUp)
  (bind inInv ${IS("Window", WLIT("Inventar"))})
  (bind barUp (or inInv ${IS("Window", WLIT("Herstellen"))}))
  (Layout|CanvasSlot|SetPosition :self (Slot|SlotasCanvasSlot :Widget ${UIHUD("HotBar")}) :InPosition ${V2("0.0", "(select barUp -82.0 -42.0)")})
  (Layout|CanvasSlot|SetPosition :self (Slot|SlotasCanvasSlot :Widget ${HV("WBPAshHotbarLabels")}) :InPosition ${V2("0.0", "(select barUp -60.0 -20.0)")})
  ; im Inventar über dem Rahmen (ZOrder 2 > Rahmen 1), sonst wie ESRPG (0: die unsichtbare Leiste darf keine Klicks im Rahmen fangen)
  (Layout|CanvasSlot|SetZOrder :self (Slot|SlotasCanvasSlot :Widget ${UIHUD("HotBar")}) :InZOrder (select barUp 2 0))
  (Layout|CanvasSlot|SetZOrder :self (Slot|SlotasCanvasSlot :Widget ${HV("WBPAshHotbarLabels")}) :InZOrder (select barUp 2 0))
  ; Herstellen: Fußzeile über die ganze Breite (links Reiter/Zurück, rechts Herstellen …), auf Höhe der Schnellleiste
  (bind cft (Slot|SlotasVerticalBoxSlot :Widget (Class|WBPAshWindowFrame|GetFooter :self ${FRAME("Herstellen")})))
  (Layout|VerticalBoxSlot|SetHorizontalAlignment :self cft :InHorizontalAlignment "HAlign_Fill")
  (Layout|VerticalBoxSlot|SetPadding :self cft :InPadding (Utilities|Struct|MakeMargin 28.0 0.0 28.0 40.0))
  (Layout|VerticalBoxSlot|SetPadding :self (Slot|SlotasVerticalBoxSlot :Widget (Class|WBPAshWindowFrame|GetFooter :self ${FRAME("Inventar")})) :InPadding (Utilities|Struct|MakeMargin 0.0 0.0 28.0 (select inInv 140.0 16.0)))
  ; Filter dunkelt nur im Inventar ab (das Raster wandert auch ins Herstellen); offene Zerstören-Rückfrage schließt bei jedem Wechsel
  (CallFunction|FilterSlots :On inInv)
  ${VIS(HV("ConfirmBox"), "Collapsed")}
  (bind box (Class|UIInventory|GetItemSlotsBox :self ${INV}))
  (switch Utilities|FlowControl|Switch|SwitchonE_AshWindow Window
    ; kein Fenster: Inventar in den (eingeklappten) Inventar-Rahmen – ESRPG blendet es beim nächsten Öffnen sofort per Bindung ein,
    ; es darf dann nicht an der ESRPG-Stelle aufblitzen, bis der 0,1-s-Wächter umhängt
    (:${W("None")}
      (CallFunction|Fill :Holder ${HV("InvHolder")} :Content ${INV})
      (CallFunction|SetSlotColumns :Box box :Columns 5)
      (CallFunction|FitInventory))
    ${["Handel", "Bauen", "Beute", "Dialog", "Einstellungen"].map(w => `(:${W(w)}
      (CallFunction|InvHome))`).join("\n    ")}
    ${["Fertigkeiten", "Berufe", "Zauberbuch"].map(w => `(:${W(w)}
      (CallFunction|Fill :Holder ${HV("InvHolder")} :Content ${INV})
      (CallFunction|AshPages :Window Window))`).join("\n    ")}
    (:${W("Inventar")}
      (CallFunction|Fill :Holder ${HV("InvHolder")} :Content ${INV})
      (CallFunction|SetSlotColumns :Box box :Columns 5)
      (Class|WBPAshWindowFrame|SetTab :self ${FRAME("Inventar")} :Index 0)
      (CallFunction|PlaceWeight :Holder ${HV("LeftCol")})
      (CallFunction|FitInventory))
    (:${W("Tagebuch")}
      (CallFunction|Fill :Holder ${HV("InvHolder")} :Content ${INV})
      (Class|WBPAshQuestList|Refresh :self ${HV("QuestList")})
      (CallFunction|SelectDefaultQuest))
    (:${W("Karte")}
      (CallFunction|Fill :Holder ${HV("InvHolder")} :Content ${INV})
      (Class|WBPAshMapView|Refresh :self ${HV("MapView")}))
    (:${W("Herstellen")}
      (CallFunction|LayoutCrafting))))`);
  await writeFn(WBP, "InvHome", `(fn InvHome ()
  ; Fenster ohne Ash-Rahmen (Beute, Handel, Dialog …, bis Task 5 sie rahmt): Inventar zurück an den gemerkten ESRPG-Platz in der
  ; Wurzel-Leinwand, 6 Spalten, Breite 640, ESRPG-Kopfzeile wieder sichtbar
  (bind inv ${INV})
  (if (Utilities|Operators|NotEqual(!=) (Widget|GetParent :self inv) ${HV("HudCanvas")})
    (Widget|RemovefromParent :self inv)
    (bind s (CanvasPanel|AddChildtoCanvas :self ${HV("HudCanvas")} :Content inv))
    (Layout|CanvasSlot|SetLayout :self s :InLayoutData ${HV("InvLayout")})
    (Layout|CanvasSlot|SetZOrder :self s :InZOrder ${HV("InvZ")})
    (CallFunction|SetSlotColumns :Box (Class|UIInventory|GetItemSlotsBox :self inv) :Columns 6)
    ${VIS(`(Widget|GetParent :self (Class|UIInventory|GetCoinsText :self inv))`, "SelfHitTestInvisible")}
    ${VIS(`(Widget|GetParent :self (Class|UIInventory|GetWeightText :self inv))`, "SelfHitTestInvisible")}
    (CallFunction|UnfitInventory))
  (CallFunction|LootHome))`);
  await ensureFn(WBP, "LootHome");
  await writeFn(WBP, "LootHome", `(fn LootHome ()
  ; Fenster Beute: Hängt das Fach der Kiste noch im Stationskasten (Mörser-Kinder nutzen dieselbe Klasse), neues Fach am ESRPG-Platz (Tools/fix_kiste_fach.mjs)
  (bind alt (Utilities|Casting|CastToUI_LootContainer :Object (Variables|State|GetLootContainerWidget))
    (:then
      (if (and (and (Variables|State|GetContainerIsOpen) (not (Variables|State|GetCraftingIsOpen))) (Utilities|Operators|NotEqual(!=) (Widget|GetParent :self alt) ${UIHUD("LootContainerWidgetBox")}))
        (bind fach (Class|UILootContainer|GetContainerComponent :self alt))
        (Widget|RemovefromParent :self alt)
        (bind neu (UserInterface|CreateWidget :Class (Utilities|GetClass alt) :OwningPlayer (Widget|GetOwningPlayer)))
        (Variables|State|SetLootContainerWidget neu)
        (Widget|Panel|AddChild :self ${UIHUD("LootContainerWidgetBox")} :Content neu)
        (Interfaces|BPIUIContainer|InitContainerWidgetBPI(Message) :self neu :Container fach)
        (CallFunction|ContainerTitleOf)))
    (:CastFailed)))`);
  await ensureFn(WBP, "UnfitInventory");
  await writeFn(WBP, "UnfitInventory", `(fn UnfitInventory ()
  (bind root (Class|BFLAshUI|FindRoot :Widget (Class|UIInventory|GetItemSlotsBox :self ${INV})))
  (bind sb (Utilities|Casting|CastToSizeBox :Object root)
    (:then
      (Layout|SizeBox|SetWidthOverride :self sb :InWidthOverride 640.0)
      (CallFunction|SizeRoot :Root (Widget|GetParent :self (Widget|GetParent :self (Class|UIInventory|GetItemSlotsBox :self ${INV}))) :Width -1.0))
    (:CastFailed)))`);
  await ensureFn(WBP, "FitInventory");
  await writeFn(WBP, "FitInventory", `(fn FitInventory ()
  ; ESRPG-Inventar (Wurzel SizeBox 640 breit) auf die Spaltenbreite 576 = 5 Fächer à 96 px (Spaltenzahl per SetSlotColumns)
  (bind root (Class|BFLAshUI|FindRoot :Widget (Class|UIInventory|GetItemSlotsBox :self ${INV})))
  (bind sb (Utilities|Casting|CastToSizeBox :Object root)
    (:then
      (Layout|SizeBox|SetWidthOverride :self sb :InWidthOverride 576.0)
      (Class|BFLAshUI|ClearHeight :Box sb)
      ${VIS(`(Widget|GetParent :self (Class|UIInventory|GetCoinsText :self ${INV}))`, "Collapsed")}
      ; Fassung 2: Gewicht steht in der Ash-Zeile unter den Knöpfen, die ESRPG-Gewichtszeile im Raster-Kasten aus
      ${VIS(`(Widget|GetParent :self (Class|UIInventory|GetWeightText :self ${INV}))`, "Collapsed")}
      ; Herstellen setzt die Höhe des Rasters (FitCraftInventory) – hier wie ESRPG ohne feste Höhe
      (CallFunction|SizeRoot :Root (Widget|GetParent :self (Widget|GetParent :self (Class|UIInventory|GetItemSlotsBox :self ${INV}))) :Width -1.0))
    (:CastFailed)))`);
  await ensureFn(WBP, "LayoutCrafting");
  await writeFn(WBP, "LayoutCrafting", `(fn LayoutCrafting ()
  ; Herstellen (Fassung 2, 08.10.): eine Seite ohne Reiter an allen Orten (Kopfzeile nur Ring). Mitte: ESRPG-Inventar mit 7 Spalten im
  ; Kasten „Dein Rucksack“ (4 Reihen hoch von Hand, 3 an Stationen) mit Gewichtszeile; an Stationen darunter der Stationskasten mit dem
  ; ESRPG-Fach der Station (Werkbank, Lagerfeuer …); rechts Warteschlange nur an Stationen, Reparieren nur an der Werkbank.
  ; Rezeptliste füllt ihre Leinwand (ESRPG OpenCrafting/OpenContainer setzt 540 × 900 bzw. 540 × 470)
  (bind f ${FRAME("Herstellen")})
  (bind station (Variables|State|GetContainerIsOpen))
  (bind container (Variables|State|GetLootContainerWidget))
  (bind bench (and station (Utilities|ClassIsChildOf :TestClass (Utilities|GetClass container) :ParentClass "/Game/Ash/UI/WBP_AshWorkbenchContainer.WBP_AshWorkbenchContainer_C")))
  (Variables|Default|SetAtBench bench)
  (Class|WBPAshInvFilter|SetCraftMode :self ${HV("CraftFilter")})
  (Class|WBPAshStationBox|SetTitles :self ${HV("BagBox")} :Title ${ST("craft_bag")} :Right ${ST("craft_marked")})
  (CallFunction|Fill :Holder ${HV("CraftInvHolder")} :Content ${INV})
  ; Fassung 3: an Stationen Rucksack und Fach nebeneinander, je 4 Fächer breit (Maßstab 0,86), von Hand 7 breit, 3 Reihen (0,92)
  (CallFunction|SetSlotColumns :Box (Class|UIInventory|GetItemSlotsBox :self ${INV}) :Columns (select station 4 7))
  (CallFunction|FitCraftInventory :Rows (select station 5 3))
  (Class|ScaleBox|SetUserSpecifiedScale :self (Class|WBPAshStationBox|GetSlotScale :self ${HV("BagBox")}) :UserSpecifiedScale (select station 0.86 0.92))
  (CallFunction|PlaceWeight :Holder (Class|WBPAshStationBox|GetRoot :self ${HV("BagBox")}))
  (bind cs (Slot|SlotasCanvasSlot :Widget ${UIHUD("CraftingList")}))
  (Layout|CanvasSlot|SetAnchors :self cs :InAnchors (Utilities|Struct|MakeAnchors :Minimum ${V2("0.0", "0.0")} :Maximum ${V2("1.0", "1.0")}))
  (Layout|CanvasSlot|SetOffsets :self cs :InOffset (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))
  (Class|WBPAshWindowFrame|SetShared :self f :Shared ${HV("NoWidget")})
  ; Fassung 3: Rezeptliste schmaler (470), damit die Mitte zwei Kästen trägt; Warteschlange immer sichtbar (eigener Kasten)
  ${SETUP("f", ST("win_crafting"), [ST("key_craft")], [0], "470.0", "416.0")}
  ${VIS(HV("StationBox"), `(select station "SelfHitTestInvisible" "Collapsed")`)}
  ${VIS(`(Widget|GetParent :self ${HV("RepairButton")})`, `(select bench "SelfHitTestInvisible" "Collapsed")`)}
  ${VIS(HV("RepairButton"), `(select bench "Visible" "Collapsed")`)}
  ; Fußzeile links und rechts neben der Schnellleiste (sie bleibt am HUD-Platz unten in der Mitte)
  ${FOOTER("f", [["Q/E", "key_tabs"], ["Esc", "key_back"]])}
  (bind ft (Class|WBPAshWindowFrame|GetFooter :self f))
  (bind gap (Widget|AddChildtoHorizontalBox :self ft :Content (Game|ConstructObjectfromClass :Class "/Script/UMG.Spacer" :self f)))
  (Layout|HorizontalBoxSlot|SetSize :self gap :InSize (Utilities|Struct|MakeSlateChildSize :Value 1.0 :SizeRule "Fill"))
  ${[["Enter", "key_craft"], ["F", "key_pin"]].map(([k, v]) => FOOTKEY(k, v)).join("\n  ")}
  (if bench
    ${FOOTKEY("R", "key_repair")}
    (else
      (Variables|Default|SetAtBench false)))
  (if station
    ; Fix-Runde 1: Station merken – OpenRing öffnet sie beim Zurückwechseln auf Herstellen wieder
    (bind sc (CallFunction|StationContainer))
    (if ${VALID("sc")}
      (Variables|Default|SetLastStation (Components|GetOwner :self sc)))
    (bind holder (Class|WBPAshStationBox|GetSlotHolder :self ${HV("StationBox")}))
    (if (Utilities|Operators|NotEqual(!=) (Widget|GetParent :self container) holder)
      (Widget|Panel|ClearChildren :self holder)
      (Widget|RemovefromParent :self container)
      (Widget|Panel|AddChild :self holder :Content container))
    (CallFunction|FitStation :Container container)))`);
  await writeFn(WBP, "FitCraftInventory", `(fn FitCraftInventory (Rows)
  ; Herstellen: ESRPG-Inventar so breit wie seine Spalten (Spalten × 100 + Rand), Raster Rows Reihen hoch (SizeBox um die ESRPG-Rollliste)
  (CallFunction|FitInventory)
  (bind root (Class|BFLAshUI|FindRoot :Widget (Class|UIInventory|GetItemSlotsBox :self ${INV})))
  ; Breite = Spalten × 100 + 20 (Fassung 3: 4 Spalten an Stationen, 7 von Hand)
  (CallFunction|SizeRoot :Root root :Width (+ (* (Math|Conversions|ToFloat(Integer) (Class|UIItemSlotsBox|GetSlotsPerRow :self (Class|UIInventory|GetItemSlotsBox :self ${INV}))) 100.0) 20.0))
  (bind grid (Utilities|Casting|CastToSizeBox :Object (Widget|GetParent :self (Widget|GetParent :self (Class|UIInventory|GetItemSlotsBox :self ${INV}))))
    (:then
      (Layout|SizeBox|SetHeightOverride :self grid :InHeightOverride (+ (* (Math|Conversions|ToFloat(Integer) Rows) 100.0) 6.0)))
    (:CastFailed)))`);
  await writeFn(WBP, "SizeRoot", `(fn SizeRoot (Root Width)
  ; SizeBox ohne feste Höhe; Breite Width (> 0), 0 = Breite lassen, < 0 = ohne feste Breite
  (bind sb (Utilities|Casting|CastToSizeBox :Object Root)
    (:then
      (Class|BFLAshUI|ClearHeight :Box sb)
      (if (> Width 0.0)
        (Layout|SizeBox|SetWidthOverride :self sb :InWidthOverride Width)
        (elif (< Width 0.0)
          (Class|BFLAshUI|ClearWidth :Box sb))))
    (:CastFailed)))`);
  await writeFn(WBP, "HideFirstRow", `(fn HideFirstRow (Root)
  ; Titelzeile eines ESRPG-Fach-Fensters aus (Wurzel SizeBox > Border > VerticalBox > erste Zeile) – der Stationskasten hat den Titel
  (Variables|Default|SetTmpHeader Root)
  (for i (range 2)
    (bind p (Utilities|Casting|CastToPanelWidget :Object ${HV("TmpHeader")})
      (:then
        (if (Widget|Panel|HasAnyChildren :self p)
          (Variables|Default|SetTmpHeader (Widget|Panel|GetChildAt :self p :Index 0))))
      (:CastFailed)))
  (bind vb (Utilities|Casting|CastToVerticalBox :Object ${HV("TmpHeader")})
    (:then
      ${VIS("(Widget|Panel|GetChildAt :self vb :Index 0)", "Collapsed")})
    (:CastFailed)))`);
  await writeFn(WBP, "FitStation", `(fn FitStation (Container)
  ; ESRPG-Fach der Station im Stationskasten: Titelzeile aus, ohne feste Höhe; Werkbank 4 Spalten (420 breit, Fassung 3) ohne die
  ; eigenen Knopfzeile und Kosten-Zeile (Reparieren unten im Stationskasten); Lagerfeuer Brennstoff/Asche + Speisen 3 breit
  ; Wurzel über ein bekanntes Kind (EntryOf kennt die Ash-Kopie WBP_AshWorkbenchContainer nicht)
  (bind wb (Utilities|Casting|CastToWBP_AshWorkbenchContainer :Object Container)
    (:then
      (bind wroot (Class|BFLAshUI|FindRoot :Widget (Class|WBPAshWorkbenchContainer|GetItemSlotsBox :self wb)))
      (CallFunction|HideFirstRow :Root wroot)
      ${VIS("(Class|WBPAshWorkbenchContainer|GetRepairInfo :self wb)", "Collapsed")}
      ; Fix-Runde 1: ganze ESRPG-Knopfzeile weg (Reparieren, Alle reparieren, Take all)
      ${VIS("(Widget|GetParent :self (Widget|GetParent :self (Class|WBPAshWorkbenchContainer|GetBtnRepair :self wb)))", "Collapsed")}
      (CallFunction|SetSlotColumns :Box (Class|WBPAshWorkbenchContainer|GetItemSlotsBox :self wb) :Columns 4)
      (Class|ScaleBox|SetUserSpecifiedScale :self (Class|WBPAshStationBox|GetSlotScale :self ${HV("StationBox")}) :UserSpecifiedScale 0.86)
      (CallFunction|SizeRoot :Root wroot :Width 420.0))
    (:CastFailed
      (bind fire (Utilities|Casting|CastToUI_Container_Campfire :Object Container)
        (:then
          (bind froot (Class|BFLAshUI|FindRoot :Widget (Class|UIContainerCampfire|GetFoodSlotsBox :self fire)))
          (CallFunction|HideFirstRow :Root froot)
          ; Fix-Runde 1: gleiche Fachgröße wie der Rucksack (0,92), 7 Spalten = Brennstoff/Asche 2 + Speisen 5; Überschriften „Fuel“/„Food“
          ; aus, damit Zünden/Alles nehmen im Kasten bleiben
          ${VIS("(Widget|Panel|GetChildAt :self (Widget|GetParent :self (Widget|GetParent :self (Class|UIContainerCampfire|GetFuelItemSlot1 :self fire))) :Index 0)", "Collapsed")}
          ${VIS("(Widget|Panel|GetChildAt :self (Widget|GetParent :self (Widget|GetParent :self (Class|UIContainerCampfire|GetFoodSlotsBox :self fire))) :Index 0)", "Collapsed")}
          (CallFunction|SetSlotColumns :Box (Class|UIContainerCampfire|GetFoodSlotsBox :self fire) :Columns 3)
          ; beide Spalten nach Inhalt breit (ESRPG teilt 50/50 – die fünf Speise-Fächer wären abgeschnitten)
          (Layout|HorizontalBoxSlot|SetSize :self (Slot|SlotasHorizontalBoxSlot :Widget (Widget|GetParent :self (Widget|GetParent :self (Class|UIContainerCampfire|GetFuelItemSlot1 :self fire)))) :InSize (Utilities|Struct|MakeSlateChildSize :Value 1.0 :SizeRule "Automatic"))
          (Layout|HorizontalBoxSlot|SetSize :self (Slot|SlotasHorizontalBoxSlot :Widget (Widget|GetParent :self (Widget|GetParent :self (Class|UIContainerCampfire|GetFoodSlotsBox :self fire)))) :InSize (Utilities|Struct|MakeSlateChildSize :Value 1.0 :SizeRule "Automatic"))
          (Class|ScaleBox|SetUserSpecifiedScale :self (Class|WBPAshStationBox|GetSlotScale :self ${HV("StationBox")}) :UserSpecifiedScale 0.86)
          ; ESRPG-Knöpfe auf Deutsch (09.10.; ESRPG kann den Zünden-Text beim Umschalten wieder setzen)
          (Widget|SetText(Text) :self (Class|UIButton|GetBtnLabel :self (Class|UIContainerCampfire|GetBtnIgnite :self fire)) :InText ${UP(ST("fire_ignite"))})
          (Widget|SetText(Text) :self (Class|UIButton|GetBtnLabel :self (Class|UIContainerCampfire|GetBtnTakeAll :self fire)) :InText ${UP(ST("key_take_all"))})
          ; 10.10.: ohne feste Breite – 2 + 3 Fächer und die Knöpfe sind breiter als 420, der graue Rahmen wächst mit (S7even: ragte heraus)
          (CallFunction|SizeRoot :Root froot :Width -1.0))
        (:CastFailed
          ; 10.10.: Brunnen (Ash-Kopie, EntryOf kennt sie nicht – Wurzel über das Fachraster; sonst blieb die ESRPG-Schrift) und
          ; Mörser u. a. (UI_LootContainer): Knopf „Take all“ auf Deutsch
          (bind well (Utilities|Casting|CastToWBP_AshWellContainer :Object Container)
            (:then
              (bind wellroot (Class|BFLAshUI|FindRoot :Widget (Class|WBPAshWellContainer|GetItemSlotsBox :self well)))
              (CallFunction|HideFirstRow :Root wellroot)
              (CallFunction|Restyle :Root wellroot :Scope "${SCOPE_WIN}")
              (Widget|SetText(Text) :self (Class|UIButton|GetBtnLabel :self (Class|WBPAshWellContainer|GetBtnTakeAll :self well)) :InText ${UP(ST("key_take_all"))})
              (Class|ScaleBox|SetUserSpecifiedScale :self (Class|WBPAshStationBox|GetSlotScale :self ${HV("StationBox")}) :UserSpecifiedScale 0.86)
              (CallFunction|SizeRoot :Root wellroot :Width -1.0))
            (:CastFailed
              (bind root (Class|BFLAshUI|FindRoot :Widget (Class|BFLAshUI|EntryOf :UserWidget Container)))
              (CallFunction|HideFirstRow :Root root)
              (Class|ScaleBox|SetUserSpecifiedScale :self (Class|WBPAshStationBox|GetSlotScale :self ${HV("StationBox")}) :UserSpecifiedScale 0.86)
              (CallFunction|SizeRoot :Root root :Width 0.0)
              (bind loot (Utilities|Casting|CastToUI_LootContainer :Object Container)
                (:then
                  (Widget|SetText(Text) :self (Class|UIButton|GetBtnLabel :self (Class|UILootContainer|GetBtnTakeAll :self loot)) :InText ${UP(ST("key_take_all"))}))
                (:CastFailed)))))))))`);
  await writeFn(WBP, "PlaceWeight", `(fn PlaceWeight (Holder)
  ; Gewichtsleiste + Münzen (eine Zeile, EnsureFrames) wandert zwischen der Inventar-Spalte und dem Rucksack-Kasten im Herstellen
  (bind row (Widget|GetParent :self ${HV("WeightLine")}))
  (if (Utilities|Operators|NotEqual(!=) (Widget|GetParent :self row) Holder)
    (Widget|RemovefromParent :self row)
    (bind s (Panel|AddChildtoVerticalBox :self Holder :Content row))
    (Layout|VerticalBoxSlot|SetPadding :self s :InPadding (Utilities|Struct|MakeMargin 0.0 14.0 0.0 0.0))))`);
  await ensureFn(WBP, "SelectDefaultQuest");
  await writeFn(WBP, "SelectDefaultQuest", `(fn SelectDefaultQuest ()
  ; beim Öffnen des Tagebuchs: gewählte Quest behalten, sonst die erste laufende, sonst den ersten Eintrag (ESRPG-Auswahl)
  (bind notes (Interfaces|BPIPlayer|HUD|GetJournalNotesBPI(Message) :self ${OWNER}))
  (Variables|Default|SetTmpFlag false)
  (for n notes
    (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote n))
    (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) nid) (Utilities|String|ToString(Name) (Class|WBPAshQuestList|GetSelected :self ${HV("QuestList")})))
      (Variables|Default|SetTmpFlag true)))
  (if (not ${HV("TmpFlag")})
    (for n notes
      (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote n))
      (if (and (not ${HV("TmpFlag")}) (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator0")))
        (Variables|Default|SetTmpFlag true)
        (CallFunction|SelectQuest :ID nid))))
  (if (and (not ${HV("TmpFlag")}) (> (Utilities|Array|Length notes) 0))
    (bind (fid ftype fname ftext fprog ftrack) (Utilities|Struct|BreakSTRJournalNote (Utilities|Array|Get(acopy) notes 0)))
    (CallFunction|SelectQuest :ID fid)))`);
  await writeFn(WBP, "SelectQuest", `(fn SelectQuest (ID)
  ; Klick in der Questliste: ESRPG-Auswahl setzen (UI_Journal: Kategorie des Eintrags, dann NoteSelected des Eintrags) – ESRPG
  ; füllt damit Titel, Erzähltext und Fortschritt, die in den Ash-Spalten hängen
  (Class|WBPAshQuestList|SetSelected :self ${HV("QuestList")} :Selected ID)
  (bind journal ${UIHUD("Journal")})
  (for w (Class|UIJournal|GetJournalNotes :self journal)
    (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote (Class|UIJournalNote|GetJournalNote :self w)))
    (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) nid) (Utilities|String|ToString(Name) ID))
      (Class|UIJournal|UpdateNoteCategory :self journal :NoteType ntype)
      (Class|UIJournal|NoteSelected :self journal :JournalNoteWidget w)))
  (Class|WBPAshQuestList|Refresh :self ${HV("QuestList")}))`);
  await writeFn(WBP, "PinRecipe", `(fn PinRecipe (Row)
  ; Rezept anheften (HUD-Zeile WBP_AshPinnedRecipe „Steinaxt · 2 von 3 Zutaten“); dieselbe Zeile ein zweites Mal löst es
  (bind pinned ${HV("WBPAshPinnedRecipe")})
  (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) (Class|WBPAshPinnedRecipe|GetPinnedRow :self pinned)) (Utilities|String|ToString(Name) Row))
    (Class|WBPAshPinnedRecipe|SetPinnedRow :self pinned :PinnedRow "None")
    (else
      (Class|WBPAshPinnedRecipe|SetPinnedRow :self pinned :PinnedRow Row)))
  (Class|WBPAshPinnedRecipe|Refresh :self pinned))`);
  await writeFn(WBP, "SelectedRecipe", `(fn SelectedRecipe ()
  ; im Herstellen gewähltes Rezept (ESRPG UI_SelectedBlueprintInfo.Blueprint)
  (bind bp (Class|UISelectedBlueprintInfo|GetBlueprint :self ${SBI}))
  (bind (rid rname rdesc ricon results required rtime rxp rtags) (Utilities|Struct|BreakSTRBlueprint bp))
  (return bp (not (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) rid) (Utilities|String|ToString(Name) "None")))))`);
  await writeFn(WBP, "StationContainer", `(fn StationContainer ()
  ; Fach der offenen Station (ESRPG BPI GetLootContainer am eigenen Controller)
  (bind c (Interfaces|BPIPlayer|CharacterandAttributes|GetLootContainerBPI(Message) :self ${OWNER}))
  (return c))`);
  await writeFn(WBP, "MarkedSlot", `(fn MarkedSlot ()
  ; Ziel von Enter/R/Entf und den Knöpfen (Fix-Runde 1): das per Klick gewählte Fach (Goldrahmen), wenn es etwas enthält; sonst der
  ; gerade überfahrene, sonst der zuletzt überfahrene Platz (Sweep merkt ihn in Marked)
  (bind sel ${HV("PickedSlot")})
  (if (and ${VALID("sel")} ${ITEM_OK("sel")})
    (return sel)
    (else
      (for s ${SLOTS_INV}
        (if (Widget|IsHovered :self (Class|UIItemSlot|GetButtonItem :self s))
          (Variables|Default|SetMarked s)))
      (return ${HV("Marked")}))))`);
  await writeFn(WBP, "OnPreviewMouseButtonDown", `(fn OnPreviewMouseButtonDown (MyGeometry MouseEvent)
  ; Fix-Runde 1: Klick auf ein Inventar-Fach wählt es (vor ESRPG; nicht behandelt, damit Ziehen und Rechtsklick bei ESRPG bleiben)
  (if (or ${IS(HV("OpenWindow"), WLIT("Inventar"))} ${IS(HV("OpenWindow"), WLIT("Herstellen"))})
    (for s ${SLOTS_INV}
      (if (Widget|IsHovered :self (Class|UIItemSlot|GetButtonItem :self s))
        (Variables|Default|SetPickedSlot s)))
    ; Fix-Runde 2: auch ein Fach der Schnellleiste (Zerstören lehnt es ab, Fallenlassen/Benutzen gehen)
    (for h (Class|UIItemSlotsBox|GetItemSlots :self (Class|UIHotbar|GetItemSlotsBox :self ${UIHUD("HotBar")}))
      (if (Widget|IsHovered :self (Class|UIItemSlot|GetButtonItem :self h))
        (Variables|Default|SetPickedSlot h)))
    ; Herstellen Fassung 2: auch ein Fach der Station (Reparieren an der Werkbank wirkt auf das gewählte Werkbank-Fach)
    (for t ${HV("StationSlots")}
      (if (Widget|IsHovered :self (Class|UIItemSlot|GetButtonItem :self t))
        (Variables|Default|SetPickedSlot t))))
  (return (Widget|EventReply|Unhandled)))`);
  await writeFn(WBP, "InvAction", `(fn InvAction (Drop)
  ; Enter Benutzen = ESRPG-Schnellaktion des Platzes (wie Rechtsklick: Ausrüsten, Essen, Verschieben), R Fallenlassen = ESRPG
  ; TryDropItemFromSlot (ganzer Stapel, wie Strg+Rechtsklick); ohne markierten Platz keine Wirkung
  (bind s (CallFunction|MarkedSlot))
  (if ${VALID("s")}
    (bind data (Class|UIItemSlot|GetItemData :self s))
    (if (ItemsLibrary|State|ItemIsValid :Item data)
      (if Drop
        (Interfaces|BPIPlayer|ItemsAndResources|TryDropItemFromSlotBPI(Message) :self ${OWNER} :FromContainer (Class|UIItemSlot|GetContainer :self s) :FromSlot (Class|UIItemSlot|GetSlotNumber :self s) :FromSlotType (Class|UIItemSlot|GetItemSlotType :self s) :Amount (ItemsLibrary|Property|GetItemAmount :Item data))
        (else
          (Interfaces|BPIPlayer|ItemsAndResources|QuickActionContainerSlotBPI(Message) :self ${OWNER} :Container (Class|UIItemSlot|GetContainer :self s) :Slot (Class|UIItemSlot|GetSlotNumber :self s)))))))`);
  await ensureFn(WBP, "CraftAmount");
  await writeFn(WBP, "CraftAmount", `(fn CraftAmount (Limit)
  ; Aufträge zum gewählten Rezept: so oft wie Material reicht (Inventar + Fach der Station), höchstens Limit (ESRPG StartCrafting)
  (bind (bp valid) (CallFunction|SelectedRecipe))
  (if valid
    (bind (rid rname rdesc ricon results required rtime rxp rtags) (Utilities|Struct|BreakSTRBlueprint bp))
    (bind inv (Container|Items|GetItemList :self ${BPI("GetInventoryContainer", OWNER)}))
    (bind station (CallFunction|StationContainer))
    (Variables|Default|SetTmpInt Limit)
    ; 10.10.: ohne Station nur das Inventar – „select“ wertet beide Seiten aus, GetItemList auf leerem Fach warf „Accessed None“
    (if ${VALID("station")}
      (for r required
        (bind (handle amount charges dur decay) (Utilities|Struct|BreakSTRItem r))
        (bind (table rowName) (Utilities|Struct|BreakDataTableRowHandle handle))
        (bind (have found) (Utilities|Map|Find inv rowName))
        (bind (more found2) (Utilities|Map|Find (Container|Items|GetItemList :self station) rowName))
        (Variables|Default|SetTmpInt (Math|Integer|Min(Integer) ${HV("TmpInt")} (/ (+ have more) (Math|Integer|Max(Integer) amount 1)))))
      (else
        (for r required
          (bind (handle amount charges dur decay) (Utilities|Struct|BreakSTRItem r))
          (bind (table rowName) (Utilities|Struct|BreakDataTableRowHandle handle))
          (bind (have found) (Utilities|Map|Find inv rowName))
          (Variables|Default|SetTmpInt (Math|Integer|Min(Integer) ${HV("TmpInt")} (/ have (Math|Integer|Max(Integer) amount 1)))))))
    (if (> ${HV("TmpInt")} 0)
      (Interfaces|BPIPlayer|ItemsAndResources|StartCraftingBPI(Message) :self ${OWNER} :Blueprint bp :Amount ${HV("TmpInt")}))))`);
  await ensureFn(WBP, "RepairAllAtBench");
  await ensureFn(WBP, "ToggleGroup");
  await writeFn(WBP, "WindowAction", `(fn WindowAction (Action)
  ; Knöpfe der Fenster (WBP_AshActionButton, Kreuz, Reiter, Zeilen) und Fenster-Tasten
  (bind a (Utilities|String|ToString(Name) Action))
  ; Fix-Runde 1: nach einem Knopf-Klick Tastaturfokus zurück aufs HUD (Enter/Esc der Zerstören-Rückfrage, Q/E, R, F)
  (Widget|SetKeyboardFocus :self self)
  (if (Utilities|String|StartsWith :SourceString a :InPrefix "Ring")
    (CallFunction|OpenRing :Index (Utilities|String|StringToInteger (Utilities|String|RightChop :SourceString a :Count 4)))
    (elif (Utilities|String|EqualExactly(String) a "Destroy")
      (CallFunction|AskDestroy)
    (elif (Utilities|String|EqualExactly(String) a "Make")
      (CallFunction|CraftSelected)
    (elif (Utilities|String|EqualExactly(String) a "Repair")
      (CallFunction|RepairPicked)
    (elif (Utilities|String|EqualExactly(String) a "RepairAll")
      (CallFunction|RepairAllAtBench)
    (elif (Utilities|String|StartsWith :SourceString a :InPrefix "Grp")
      (CallFunction|ToggleGroup :Index (Utilities|String|StringToInteger (Utilities|String|RightChop :SourceString a :Count 3)))
    (elif (Utilities|String|StartsWith :SourceString a :InPrefix "Amt")
      (Variables|Default|SetCraftCount (Math|Integer|Clamp(Integer) (+ ${HV("CraftCount")} (select (Utilities|String|EqualExactly(String) a "AmtUp") 1 -1)) 1 99))
    (elif (Utilities|String|EqualExactly(String) a "Sort")
      (CallFunction|SortInventory)
    (elif (Utilities|String|EqualExactly(String) a "Close")
    (CallFunction|CloseCurrent)
    (elif (Utilities|String|StartsWith :SourceString a :InPrefix "Tab")
      (bind frame (CallFunction|FrameOf :Window ${HV("OpenWindow")}))
      (Class|WBPAshWindowFrame|SetTab :self frame :Index (Utilities|String|StringToInteger (Utilities|String|RightChop :SourceString a :Count 3)))
      (elif (or (Utilities|String|EqualExactly(String) a "Use") (Utilities|String|EqualExactly(String) a "Drop"))
        (CallFunction|InvAction :Drop (Utilities|String|EqualExactly(String) a "Drop"))
        (elif (Utilities|String|EqualExactly(String) a "Craft")
          (Variables|Default|SetCraftView true)
          (CallFunction|SetWindow :Window ${WLIT("Herstellen")})
          (elif (Utilities|String|EqualExactly(String) a "Pin")
            (bind (bp valid) (CallFunction|SelectedRecipe))
            (bind (rid rname rdesc ricon results required rtime rxp rtags) (Utilities|Struct|BreakSTRBlueprint bp))
            (if valid
              (CallFunction|PinRecipe :Row rid))
            (elif (Utilities|String|EqualExactly(String) a "Track")
              (CallFunction|ToggleTrack)
              (elif (Utilities|String|EqualExactly(String) a "OnMap")
                (CallFunction|OpenWindowByKey :Window ${WLIT("Karte")})
                (elif (Utilities|String|EqualExactly(String) a "CraftAll")
                  (CallFunction|CraftAmount :Limit 999)
                  (elif (Utilities|String|EqualExactly(String) a "CraftTen")
                    (CallFunction|CraftAmount :Limit 10)
                    (elif (Utilities|String|EqualExactly(String) a "CraftClear")
                      (for i (range (Utilities|Array|Length (Class|UICraftingQueue|GetQueueBlueprintWidgets :self ${UIHUD("CraftingQueue")})))
                        (Interfaces|BPIPlayer|ItemsAndResources|CancelCraftingBPI(Message) :self ${OWNER} :IndexInQueue 0)))))))))))))))))))))`);
  await writeFn(WBP, "RepairAllAtBench", `(fn RepairAllAtBench ()
  ; Knopf „Alles reparieren“ im Stationskasten (Fassung 3): wie der frühere Werkbank-Knopf (WBP_AshWorkbenchContainer.AshRepairAllClicked)
  (bind wbc (Utilities|Casting|CastToWBP_AshWorkbenchContainer :Object (Variables|State|GetLootContainerWidget))
    (:then
      (Class|WBPAshWorkbenchContainer|AshRepairAllClicked :self wbc))
    (:CastFailed)))`);
  await ensureFn(WBP, "ToggleTrack");
  await writeFn(WBP, "ToggleTrack", `(fn ToggleTrack ()
  ; Verfolgen der gewählten laufenden Quest umschalten (ESRPG BPI UpdateQuestTrackingState, wie das Häkchen im ESRPG-Tagebuch)
  (bind sel (Class|WBPAshQuestList|GetSelected :self ${HV("QuestList")}))
  (for n (Interfaces|BPIPlayer|HUD|GetJournalNotesBPI(Message) :self ${OWNER})
    (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote n))
    (if (and (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) nid) (Utilities|String|ToString(Name) sel)) (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator0")))
      (Interfaces|BPIPlayer|Gameplay|UpdateQuestTrackingStateBPI(Message) :self ${OWNER} :QuestNoteID nid :QuestIsTracked (not ntrack)))))`);
  await writeFn(WBP, "WindowKey", `(fn WindowKey (Action)
  ; Fußzeilen-Tasten (KeyActions 8 Enter, 9 R, 10 F, 12 Entf) im passenden Fenster; sonst nicht behandelt (geht an ESRPG)
  (bind inv ${IS(HV("OpenWindow"), WLIT("Inventar"))})
  (bind craft ${IS(HV("OpenWindow"), WLIT("Herstellen"))})
  (bind journal ${IS(HV("OpenWindow"), WLIT("Tagebuch"))})
  (if (and (== Action 8) inv)
    (CallFunction|InvAction :Drop false)
    (return true)
    (elif (and (== Action 8) craft)
      (CallFunction|CraftSelected)
      (return true)
      (elif (and (== Action 9) inv)
        (CallFunction|InvAction :Drop true)
        (return true)
        (elif (and (== Action 9) (and craft ${HV("AtBench")}))
          (CallFunction|RepairPicked)
          (return true)
        (elif (and (== Action 10) inv)
          (CallFunction|SortInventory)
          (return true)
          (elif (and (== Action 10) craft)
            (CallFunction|WindowAction :Action "Pin")
            (return true)
            (elif (and (== Action 10) journal)
              (CallFunction|ToggleTrack)
              (return true)
              (elif (and (== Action 12) inv)
                (CallFunction|AskDestroy)
                (return true)
                (else
                  (return false)))))))))))`);
  await ensureFn(WBP, "CraftSelected");
  await writeFn(WBP, "CraftSelected", `(fn CraftSelected ()
  ; Enter / Knopf Herstellen = ESRPG StartCrafting mit der Menge aus dem Rezept rechts (CraftCount, −/+)
  (bind (bp valid) (CallFunction|SelectedRecipe))
  (if valid
    (Interfaces|BPIPlayer|ItemsAndResources|StartCraftingBPI(Message) :self ${OWNER} :Blueprint bp :Amount (Math|Integer|Max(Integer) ${HV("CraftCount")} 1))))`);
  await writeFn(WBP, "NextTab", `(fn NextTab (Dir)
  ; Q (−1) / E (+1): erst die Reiter des Rahmens (an Stationen Herstellen ↔ Reparieren/Lager), sonst der Fenster-Ring (Nacharbeit
  ; 08.10.: Inventar · Herstellen · Berufe · Fertigkeiten · Tagebuch · Karte · Zauberbuch; die Karte nur, wenn ESRPG sie freigibt)
  (bind f (CallFunction|FrameOf :Window ${HV("OpenWindow")}))
  (Variables|Default|SetTmpFlag false)
  (if ${VALID("f")}
    (bind tabbed (Class|WBPAshWindowFrame|NextTab :self f :Dir Dir))
    (Variables|Default|SetTmpFlag tabbed))
  (bind idx ${RINGIDX(HV("OpenWindow"))})
  (if (or ${HV("TmpFlag")} (< idx 0))
    (return ${HV("TmpFlag")})
    (else
      (Variables|Default|SetTmpInt (Math|Integer|%(Integer) (+ (+ idx Dir) 7) 7))
      (if (and (== ${HV("TmpInt")} 5) (not (Variables|State|GetMapEnabled)))
        (Variables|Default|SetTmpInt (Math|Integer|%(Integer) (+ (+ ${HV("TmpInt")} Dir) 7) 7)))
      (CallFunction|OpenRing :Index ${HV("TmpInt")})
      (return true))))`);
  await writeFn(WBP, "HandleKey", `(fn HandleKey (Key)
  ; Tasten bei offenem Fenster (S7even 07.10., Tabelle KeyActions): Esc und Tab schließen (Tab wie ESRPG ToggleHUD), Q/E Reiter
  ; (nie Emote-Menü), I/K/J/M eigenes Fenster zu oder wechseln, Pfeiltasten geschluckt; seit Task 4 Enter/R/F/C als Fußzeilen-Tasten
  ; (WindowKey, nur im passenden Fenster). Ohne offenes Fenster und bei offenem Chat bleibt jede Taste beim Spiel bzw. beim Chat.
  ; Aktionsnummern (setup_hud_shell.py/setup_windows.py KEY_ACTIONS): 0 schließen, 1 Reiter zurück, 2 Reiter vor, 3–6
  ; Inventar/Fertigkeiten/Tagebuch/Karte, 7 schlucken, 8 Enter, 9 R, 10 F, 11 C
  ; Nacharbeit 08.10.: offene Zerstören-Rückfrage nimmt jede Taste (Leer ja, Esc/Tab nein, Fix-Runde 2); im Suchfeld der Filterzeile gehen die
  ; Tasten an das Feld (Enter/Esc geben den Fokus ans HUD zurück); K öffnet die Ring-Seite Fertigkeiten
  (bind (action found) (Utilities|Map|Find (Variables|Default|GetKeyActions) Key))
  (if (or (or ${IS(HV("OpenWindow"), WLIT("None"))} (not found)) (Variables|State|GetChatIsOpen))
    (return false)
    (elif (Widget|IsVisible :self ${HV("ConfirmBox")})
      (if (or (== action 13) (== action 0))
        (CallFunction|ConfirmDestroy :Yes (== action 13)))
      (return true)
    (elif (or (Widget|HasKeyboardFocus :self (Class|WBPAshInvFilter|GetSearchText :self ${HV("InvFilter")})) (Widget|HasKeyboardFocus :self (Class|WBPAshInvFilter|GetSearchText :self ${HV("CraftFilter")})))
      (if (or (== action 8) (== action 0))
        (Widget|SetKeyboardFocus :self self)
        (return true)
        (else
          (return false)))
    (else
      (if (== action 4)
        (Variables|Default|SetAshPage ${WLIT("Fertigkeiten")}))
      (switch int action
        (:0
          (CallFunction|OpenWindowByKey :Window ${HV("OpenWindow")})
          (return true))
        (:1
          (bind back (CallFunction|NextTab :Dir -1))
          (return true))
        (:2
          (bind next (CallFunction|NextTab :Dir 1))
          (return true))
        ${["Inventar", "Fertigkeiten", "Tagebuch", "Karte"].map((n, i) => `(:${i + 3}
          (CallFunction|OpenWindowByKey :Window "${W(n)}")
          (return true))`).join("\n        ")}
        (:7
          (return true))
        (:Default
          (bind handled (CallFunction|WindowKey :Action action))
          (return handled))))))))`);
  await writeFn(WBP, "Sweep", `(fn Sweep ()
  ; alle 0,25 s bei offenem Fenster: Fenster-Teil (SweepWindow); Läufe zählen. Tooltips und Meldungsfenster färbte der Sweep früher
  ; um (GetAllWidgetsOfClass je Klasse) – seit 10.10. sind die ESRPG-Vorlagen selbst in Ash-Optik (Tools/restyle_esrpg_templates.mjs)
  (Variables|Default|SetSweepRuns (+ (Variables|Default|GetSweepRuns) 1))
  (CallFunction|SweepWindow))`);
  await writeFn(WBP, "SweepWindow", `(fn SweepWindow ()
  ; Fenster-Teil des Sweeps: Kopfzeile, Inventar (Tönung, markierter Platz, Werte), Tagebuch (Liste, Detail), Karte (Marken),
  ; Herstellen (Gruppen, Statuszeilen, Werte, Station, Anheften)
  (switch Utilities|FlowControl|Switch|SwitchonE_AshWindow ${HV("OpenWindow")}
    (:${W("Inventar")}
      (CallFunction|StyleInventorySlots)
      (CallFunction|FilterSlots :On true)
      ; Fix-Runde 2: offene Rückfrage holt sich den Fokus zurück (falls ein Klick ihn genommen hat)
      (if (and (Widget|IsVisible :self ${HV("ConfirmBox")}) (not (Widget|HasKeyboardFocus :self ${HV("ConfirmBox")})))
        (Widget|SetKeyboardFocus :self ${HV("ConfirmBox")}))
      (Class|WBPAshCharacterValues|Refresh :self ${HV("Values")})
      (CallFunction|RefreshWeight))
    (:${W("Tagebuch")}
      (Class|WBPAshQuestList|Refresh :self ${HV("QuestList")})
      (CallFunction|RefreshQuestDetail))
    (:${W("Karte")}
      (Class|WBPAshMapView|Refresh :self ${HV("MapView")}))
    (:${W("Berufe")}
      ; Fix-Runde 1: Erfahrung kommt erst, wenn der Auftrag fertig ist (oft nach dem Wechsel hierher) – Zeilen und Karte frisch halten
      (bind pw (Utilities|Casting|CastToWBP_AshSkillsWindow :Object ${HV("ProfWidget")})
        (:then
          (Class|WBPAshSkillsWindow|Refresh :self pw)
          (Class|WBPAshSkillsWindow|Select :self pw :Index (Class|WBPAshSkillsWindow|GetSel :self pw)))
        (:CastFailed)))
    (:${W("Herstellen")}
      ; erst das Rezept (ReqIDs), dann die Fächer (grüne Zutaten im selben Durchlauf)
      (CallFunction|CollectStationSlots)
      (CallFunction|RefreshWeight)
      (CallFunction|RefreshCrafting)
      (CallFunction|StyleInventorySlots)
      (CallFunction|StyleSlotList :Slots ${HV("StationSlots")} :Green false))))`);
  await writeFn(WBP, "RefreshWeight", `(fn RefreshWeight ()
  ; Gewichtsleiste „23 / 300“ (Text des ESRPG-Inventars, Dezimalkomma) und Münzen – unter dem Inventar-Raster bzw. im Rucksack-Kasten
  (bind wt (Widget|GetText(Text) :self (Class|UIInventory|GetWeightText :self ${INV})))
  (Widget|SetText(Text) :self ${HV("WeightLine")} :InText wt)
  (Widget|SetText(Text) :self ${HV("CoinLine")} :InText (Widget|GetText(Text) :self (Class|UIInventory|GetCoinsText :self ${INV})))
  (bind (wl wr wok) (Utilities|String|Split :SourceString ${STR("wt")} :InStr " / "))
  ; ponytail: Tausenderpunkte (ab 1000) liest StringToFloat falsch; Traglast liegt im Slice weit darunter
  ${SCALAR(HV("WeightMID"), "Fill", RATIO('(Utilities|String|StringToFloat (Utilities|String|Replace :SourceString wl :From "," :To "."))', '(Utilities|String|StringToFloat (Utilities|String|Replace :SourceString wr :From "," :To "."))'))})`);
  await ensureFn(WBP, "RefreshQuestDetail");
  await writeFn(WBP, "RefreshQuestDetail", `(fn RefreshQuestDetail ()
  ; Kennzeile „Gruppe · Status“ (Kapitel/Belohnung aus DT_AshQuestInfo, Paket 12; bis dahin Platzhalter), Knopf Verfolgen/Nicht
  ; verfolgen nur bei laufenden Quests
  (bind sel (Class|WBPAshQuestList|GetSelected :self ${HV("QuestList")}))
  (bind detail ${HV("QuestDetail")})
  (Variables|Default|SetTmpFlag false)
  (for n (Interfaces|BPIPlayer|HUD|GetJournalNotesBPI(Message) :self ${OWNER})
    (bind (nid ntype nname ntext nprog ntrack) (Utilities|Struct|BreakSTRJournalNote n))
    (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) nid) (Utilities|String|ToString(Name) sel))
      (Variables|Default|SetTmpFlag true)
      (bind group (select (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator0")) (Class|WBPAshQuestList|GroupOf :self ${HV("QuestList")} :ID nid) (select (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator3")) ${ST("grp_notes")} ${ST("grp_done")})))
      (bind status (select (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator0")) ${ST("st_active")} (select (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator1")) ${ST("st_done")} (select (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator2")) ${ST("st_failed")} ${TXT('""')}))))
      (Class|WBPAshQuestDetail|SetQuest :self detail :Kind ${TXT(`(select (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator3")) ${STR("group")} ${CAT(STR("group"), '" · "', STR("status"))})`)} :Reward ${ST("journal_reward_none")} :Tracked ntrack :Valid true)
      ${VIS(HV("TrackButton"), `(select (Utilities|Enum|Equal(Enum) ntype (Utilities|Enum|LiteralenumE_JournalNoteType "NewEnumerator0")) "Visible" "Collapsed")`)}
      (Widget|SetText(Text) :self (Class|WBPAshActionButton|GetLabelText :self ${HV("TrackButton")}) :InText ${UP(`(select ntrack ${ST("journal_untrack")} ${ST("key_track")})`)})))
  (if (not ${HV("TmpFlag")})
    (Class|WBPAshQuestDetail|SetQuest :self detail :Kind ${TXT('""')} :Reward ${TXT('""')} :Tracked false :Valid false)))`);
  await writeFn(WBP, "RefreshHeader", `(fn RefreshHeader ()
  ; Kopfzeile des offenen Rahmens: Gewicht und Münzen (Texte des ESRPG-Inventars), Beruf mit der meisten Erfahrung, im Tagebuch
  ; „Tag 3 · 19:40“ (Wettermanager)
  (bind f (CallFunction|FrameOf :Window ${HV("OpenWindow")}))
  (if ${VALID("f")}
    (bind mgr (Class|BFLAshWorld|GetWeatherManager))
    (bind extra (select (and ${IS(HV("OpenWindow"), WLIT("Tagebuch"))} ${VALID("mgr")})
      ${TXT(FMT("journal_day", "(Utilities|String|ToString(Integer) (Class|BPAshWeatherManager|GetDayCount :self mgr))", "(CallFunction|ClockOf :Hours (Class|BPAshWeatherManager|GetTimeOfDay :self mgr))"))}
      ${TXT('""')}))
    (CallFunction|HeaderProfession :Frame f :Extra extra)))`);
  await ensureFn(WBP, "ClockOf");
  await writeFn(WBP, "ClockOf", `(fn ClockOf (Hours)
  ; 19.67 -> „19:40“
  (bind h (Math|Float|Floor Hours))
  (bind m (Math|Float|Floor (* (- Hours (Math|Conversions|ToFloat(Integer) h)) 60.0)))
  (return ${CAT("(Utilities|String|ToString(Integer) h)", '(select (< m 10) ":0" ":")', "(Utilities|String|ToString(Integer) m)")}))`);
  await ensureFn(WBP, "HeaderProfession");
  await writeFn(WBP, "HeaderProfession", `(fn HeaderProfession (Frame Extra)
  (bind weight (Widget|GetText(Text) :self (Class|UIInventory|GetWeightText :self ${INV})))
  (bind coins (Widget|GetText(Text) :self (Class|UIInventory|GetCoinsText :self ${INV})))
  (bind prof (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass ${PROF_C}))
    (:then
      (bind (l0 f0 x0 n0) (Class|ACAshProfessions|GetProgress :self prof :Index 0))
      (bind (l1 f1 x1 n1) (Class|ACAshProfessions|GetProgress :self prof :Index 1))
      (bind (l2 f2 x2 n2) (Class|ACAshProfessions|GetProgress :self prof :Index 2))
      (bind best (select (and (> x1 x0) (>= x1 x2)) 1 (select (and (> x2 x0) (> x2 x1)) 2 0)))
      (bind (lv fr xp nx) (Class|ACAshProfessions|GetProgress :self prof :Index best))
      (bind pname (Utilities|Array|Get(acopy) (Class|ACAshProfessions|GetProfessionNames :self prof) best))
      (Class|WBPAshWindowFrame|SetHeader :self Frame :Weight weight :Coins coins :ProfName ${STK(CAT('"prof_"', "(Utilities|String|ToString(Name) pname)"))} :Level lv :Fraction fr :Extra Extra))
    (:CastFailed
      (Class|WBPAshWindowFrame|SetHeader :self Frame :Weight weight :Coins coins :ProfName ${TXT('""')} :Level 0 :Fraction 0.0 :Extra Extra))))`);
  await writeFn(WBP, "StyleInventorySlots", `(fn StyleInventorySlots ()
  ; Inventar-Fächer in Ash-Optik (StyleSlotList; im Herstellen Zutaten des gewählten Rezepts grün); überfahrener Platz = markiert (Enter/R)
  (bind slots ${SLOTS_INV})
  (CallFunction|StyleSlotList :Slots slots :Green ${IS(HV("OpenWindow"), WLIT("Herstellen"))})
  (for s slots
    (if (Widget|IsHovered :self (Class|UIItemSlot|GetButtonItem :self s))
      (Variables|Default|SetMarked s))))`);
  await writeFn(WBP, "StyleSlotList", `(fn StyleSlotList (Slots Green)
  ; Fächer: Bauteil-Tönung (BFL_AshUI.StyleSlot setzt den Hintergrund jedes Mal neu), Symbol 25 % kleiner, gewähltes Fach Goldrahmen
  ; (Fix-Runde 1); Green: Zutaten des gewählten Rezepts (ReqIDs, RefreshSelected) grün umrandet (Herstellen Fassung 2)
  ; ponytail: Grün = Goldrahmen-Pinsel mit Farbfaktor (kein eigener Pinsel); eigener Pinsel GoodFrame, wenn der Ton nicht passt
  (for s Slots
    (Class|BFLAshUI|StyleSlot :Slot s)
    (Widget|Transform|SetRenderScale :self (Class|UIItemSlot|GetIcon :self s) :Scale ${V2("0.75", "0.75")})
    ; ESRPG setzt beim Aktualisieren eines Fachs die eigene Schrift auf die Mengenzahl zurück -> wieder Ash-Schrift
    (bind amt (Class|UIItemSlot|GetAmount :self s))
    (bind (fobj fmat foutline typeface size spacing skew mono stencil monoWidth) (Utilities|Struct|BreakSlateFontInfo (Class|Text|GetFont :self amt)))
    (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName :Object fobj) "F_ESRPG__RU_EN__Font")
      (Class|BFLAshUI|RestyleText :Text amt))
    (bind data (Class|UIItemSlot|GetItemData :self s))
    (bind valid (ItemsLibrary|State|ItemIsValid :Item data))
    (bind picked (and valid (Utilities|Operators|Equal(==) s ${HV("PickedSlot")})))
    (bind green (and (and Green valid) (>= (Utilities|Array|FindItem ${HV("ReqIDs")} (ItemsLibrary|Property|GetItemID :Item data)) 0)))
    (if (or picked green)
      (bind back (Utilities|Casting|CastToImage :Object (Widget|Panel|GetChildAt :self (Widget|GetParent :self (Class|UIItemSlot|GetItemOverlay :self s)) :Index 0))
        (:then
          (Class|Image|SetBrush :self back :Brush ${BRUSH("GoldFrame")})
          (Class|Image|SetColorandOpacity :self back :ColorAndOpacity (Math|Color|SelectColor :A (Math|Color|LinearColorWhite) :B "(R=0.22,G=1.31,B=1.81,A=1.0)" :bPickA picked)))
        (:CastFailed)))))`);
  await writeFn(WBP, "CollectStationSlots", `(fn CollectStationSlots ()
  ; Fächer des Fachs der offenen Station (alle ESRPG-Fach-Widgets, deren Behälter das Stations-Fach ist) – für Auswahl und Stil
  (Utilities|Array|Clear ${HV("StationSlots")})
  (bind station (CallFunction|StationContainer))
  (if ${VALID("station")}
    (for s (Widget|GetAllWidgetsOfClass :WidgetClass "${UIDIR}/Elements/UI_ItemSlot.UI_ItemSlot_C" :TopLevelOnly false)
      (if (Utilities|Operators|Equal(==) (Class|UIItemSlot|GetContainer :self s) station)
        (Utilities|Array|Add ${HV("StationSlots")} s)))))`);
  const REP = (k, ...a) => TXT(FMT(k, ...a));
  await writeFn(WBP, "RepairInfo", `(fn RepairInfo ()
  ; Reparieren an der Werkbank (Rechnung wie WBP_AshWorkbenchContainer / AC_AshProfessions): gewähltes Fach im Stationskasten ->
  ; Tooltip-Text (Kosten bzw. was fehlt) und ob der Knopf etwas anstoßen kann (Material prüft der Server noch einmal)
  (bind s ${HV("PickedSlot")})
  (bind station (CallFunction|StationContainer))
  (if (and ${HV("AtBench")} (and ${VALID("s")} ${VALID("station")}))
    (if (Utilities|Operators|Equal(==) (Class|UIItemSlot|GetContainer :self s) station)
      (bind item (Class|UIItemSlot|GetItemData :self s))
      (bind dur (ItemsLibrary|Property|GetItemDurability :Item item))
      (bind mx (ItemsLibrary|Property|GetItemMaxDurability :Item item))
      (bind name ${STR("(ItemsLibrary|Property|GetItemName :Item item)")})
      (if (not (ItemsLibrary|State|ItemIsValid :Item item))
        (return ${ST("rep_pick")} false)
        (elif (or (not (ItemsLibrary|State|ItemIsRepairable :Item item)) (or (<= mx 0.0) (>= dur mx)))
          (return ${REP("rep_whole", "name")} false)
          (else
            (bind ap (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass ${PROF_C}))
              (:then
                (bind ok (Class|ACAshProfessions|GetRepairCost :self ap :ItemID (ItemsLibrary|Property|GetItemID :Item item) :Fraction (- 1.0 (/ dur mx))))
                (bind cost (Class|ACAshProfessions|CostText :self ap))
                (bind miss (Class|ACAshProfessions|MissingText :self ap :Station station :Inv ${BPI("GetInventoryContainer", OWNER)}))
                (if (not ok)
                  (return ${REP("rep_cannot", "name")} false)
                  (elif (Utilities|String|IsEmpty miss)
                    (return ${REP("rep_cost", "name", "cost")} true)
                    (else
                      (return ${REP("rep_missing", "name", "cost", "miss")} true)))))
              (:CastFailed
                (return ${ST("rep_pick")} false))))))
      (else
        (return ${ST("rep_pick")} false)))
    (else
      (return ${ST("rep_pick")} false))))`);
  await writeFn(WBP, "RepairPicked", `(fn RepairPicked ()
  ; Knopf/Taste R an der Werkbank: gewähltes Werkbank-Fach reparieren (AC_AshProfessions.RequestRepairSlot -> Server), sonst Hinweis
  (bind (info ok) (CallFunction|RepairInfo))
  (if ok
    (bind ap (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass ${PROF_C}))
      (:then
        (Class|ACAshProfessions|RequestRepairSlot :self ap :Slot (Class|UIItemSlot|GetSlotNumber :self ${HV("PickedSlot")})))
      (:CastFailed))
    (else
      (Other|AddEventMessage :Text info :TextColor (Math|Color|LinearColorWhite)))))`);
  await writeFn(WBP, "StationFuel", `(fn StationFuel ()
  ; Brennstoffzeile am Lagerfeuer: Name, Menge und geschätzte Restdauer (Menge × Brennzeit je Stück aus BP_FuelGeneratorComponent,
  ; FuelCycle) aus den beiden ESRPG-Brennstoff-Fächern; andere Stationen nur „Brennstoff“
  ; ponytail: Schätzung ohne den laufenden Zyklus (ESRPG-Zeitgeber privat) – genau, wenn ESRPG die Restzeit freigibt
  (bind fire (Utilities|Casting|CastToUI_Container_Campfire :Object (Variables|State|GetLootContainerWidget))
    (:then
      (bind d1 (Class|UIItemSlot|GetItemData :self (Class|UIContainerCampfire|GetFuelItemSlot1 :self fire)))
      (bind d2 (Class|UIItemSlot|GetItemData :self (Class|UIContainerCampfire|GetFuelItemSlot2 :self fire)))
      (bind v1 (ItemsLibrary|State|ItemIsValid :Item d1))
      (bind v2 (ItemsLibrary|State|ItemIsValid :Item d2))
      (bind n (+ (select v1 (ItemsLibrary|Property|GetItemAmount :Item d1) 0) (select v2 (ItemsLibrary|Property|GetItemAmount :Item d2) 0)))
      (bind cycle (CallFunction|FuelCycle :ItemID (select v1 (ItemsLibrary|Property|GetItemID :Item d1) (ItemsLibrary|Property|GetItemID :Item d2))))
      (bind mins ${ISTR("(Math|Float|Ceil (/ (* (Math|Conversions|ToFloat(Integer) n) cycle) 60.0))")})
      (if v1
        (return ${TXT(FMT("craft_fuel_est", STR("(ItemsLibrary|Property|GetItemName :Item d1)"), ISTR("n"), "mins"))})
        (elif v2
          (return ${TXT(FMT("craft_fuel_est", STR("(ItemsLibrary|Property|GetItemName :Item d2)"), ISTR("n"), "mins"))})
          (else
            (return ${ST("craft_fuel_none")})))))
    (:CastFailed
      (return ${ST("craft_fuel")}))))`);
  await writeFn(WBP, "FuelCycle", `(fn FuelCycle (ItemID)
  ; Brennzeit je Stück (s) an der offenen Station: BP_FuelGeneratorComponent Kohle / Flüssig / Holz / Laub nach dem Gegenstands-Namen
  ; ponytail: Brennstoff-Art über den Zeilennamen (Coal, Oil/Fuel, Wood/Log/Plank/Stick, sonst Laub) – ESRPG ordnet sie intern zu
  (bind sc (CallFunction|StationContainer))
  (if ${VALID("sc")}
    (bind fuel (Utilities|Casting|CastToBP_FuelGeneratorComponent :Object (Actor|GetComponentbyClass :self (Components|GetOwner :self sc) :ComponentClass ${FUEL_C}))
      (:then
        (bind id (Utilities|String|ToString(Name) ItemID))
        (return (select ${HAS("id", ["Coal"])} (Class|BPFuelGeneratorComponent|GetCoalCycleTime :self fuel)
          (select ${HAS("id", ["Oil", "Fuel"])} (Class|BPFuelGeneratorComponent|GetLiquidFuelCycleTime :self fuel)
          (select ${HAS("id", ["Wood", "Log", "Plank", "Stick"])} (Class|BPFuelGeneratorComponent|GetWoodCycleTime :self fuel)
          (Class|BPFuelGeneratorComponent|GetFoliageCycleTime :self fuel))))))
      (:CastFailed
        (return 0.0)))
    (else
      (return 0.0))))`);
  await writeFn(WBP, "RecipeCategory", `(fn RecipeCategory (Recipe)
  ; Filter-Kategorie eines Rezepts (Filterzeile im Herstellen, WBP_AshInvFilter.SetCraftMode): 1 Werkzeug, 2 Waffen, 3 Kleidung,
  ; 4 Überleben, 5 Material, 6 Bauteile (Fundamente, Wände, Dächer, Türen/Fenster, Einrichtung), 7 Stationen
  (bind g (CallFunction|GroupOf :Recipe Recipe))
  (return (select (<= g 4) (+ g 1) (select (== g 9) 7 6))))`);
  await writeFn(WBP, "FilterSlots", `(fn FilterSlots (On)
  ; Filterzeile (WBP_AshInvFilter): nicht passende Fächer 25 % Deckkraft, passende voll; außerhalb des Inventars alle voll
  (for s ${SLOTS_INV}
    (Variables|Default|SetTmpFlag2 true)
    (if (and On ${VALID(HV("InvFilter"))})
      (bind ok (Class|WBPAshInvFilter|Matches :self ${HV("InvFilter")} :Item (Class|UIItemSlot|GetItemData :self s)))
      (Variables|Default|SetTmpFlag2 ok))
    (Widget|SetRenderOpacity :self s :InOpacity (select ${HV("TmpFlag2")} 1.0 0.25))))`);
  await writeFn(WBP, "SortKey", `(fn SortKey (Slot)
  ; Sortierschlüssel eines Fachs: Kategorie (BFL_AshUI.ItemCategory), dann die ersten vier Buchstaben des Namens; leer = ganz hinten
  ; ponytail: Name nur über vier Zeichen (Zeichencode, Umlaute hinter z) – reicht für die Slice-Gegenstände
  (bind data (Class|UIItemSlot|GetItemData :self Slot))
  (if (ItemsLibrary|State|ItemIsValid :Item data)
    (bind n (Utilities|String|Append (Utilities|String|ToLower ${STR("(ItemsLibrary|Property|GetItemName :Item data)")}) "    "))
    (bind c0 (Math|Conversions|ToFloat(Integer) (Math|Integer|Min(Integer) (Utilities|String|GetCharacterasNumber :SourceString n :Index 0) 255)))
    (bind c1 (Math|Conversions|ToFloat(Integer) (Math|Integer|Min(Integer) (Utilities|String|GetCharacterasNumber :SourceString n :Index 1) 255)))
    (bind c2 (Math|Conversions|ToFloat(Integer) (Math|Integer|Min(Integer) (Utilities|String|GetCharacterasNumber :SourceString n :Index 2) 255)))
    (bind c3 (Math|Conversions|ToFloat(Integer) (Math|Integer|Min(Integer) (Utilities|String|GetCharacterasNumber :SourceString n :Index 3) 255)))
    (return (+ (* (Math|Conversions|ToFloat(Integer) (Class|BFLAshUI|ItemCategory :Item data)) 4294967296.0) (+ (* c0 16777216.0) (+ (* c1 65536.0) (+ (* c2 256.0) c3)))))
    (else
      (return 1000000000000.0))))`);
  await writeFn(WBP, "SortInventory", `(fn SortInventory ()
  ; Sortieren (Knopf, Taste F): nach Kategorie, dann Name; Stapel bleiben (gleiche Gegenstände werden nie aufeinander gezogen).
  ; Auswahl-Sortierung über ESRPG TryMoveItemToContainerSlot (Server-Befehl, tauscht verschiedene Gegenstände); die Tausche werden
  ; hier nachgespielt, damit jeder Befehl vom Stand nach dem vorigen ausgeht (zuverlässige Befehle kommen in Reihenfolge an)
  (bind slots ${SLOTS_INV})
  (Utilities|Array|Clear ${HV("SortKeys")})
  (Utilities|Array|Clear ${HV("SortAmounts")})
  (for s slots
    (bind key (CallFunction|SortKey :Slot s))
    (Utilities|Array|Add ${HV("SortKeys")} key)
    (Utilities|Array|Add ${HV("SortAmounts")} (ItemsLibrary|Property|GetItemAmount :Item (Class|UIItemSlot|GetItemData :self s))))
  (bind n (Utilities|Array|Length slots))
  (for i (range n)
    (Variables|Default|SetTmpInt i)
    (for j (range (+ i 1) n)
      (if (< (Utilities|Array|Get(acopy) ${HV("SortKeys")} j) (Utilities|Array|Get(acopy) ${HV("SortKeys")} ${HV("TmpInt")}))
        (Variables|Default|SetTmpInt j)))
    (if (< (Utilities|Array|Get(acopy) ${HV("SortKeys")} ${HV("TmpInt")}) (Utilities|Array|Get(acopy) ${HV("SortKeys")} i))
      (bind from (Utilities|Array|Get(acopy) slots ${HV("TmpInt")}))
      (bind to (Utilities|Array|Get(acopy) slots i))
      (Interfaces|BPIPlayer|ItemsAndResources|TryMoveItemToContainerSlotBPI(Message) :self ${OWNER} :FromContainer (Class|UIItemSlot|GetContainer :self from) :FromSlot (Class|UIItemSlot|GetSlotNumber :self from) :FromSlotType (Class|UIItemSlot|GetItemSlotType :self from) :ToContainer (Class|UIItemSlot|GetContainer :self to) :ToSlot (Class|UIItemSlot|GetSlotNumber :self to) :Amount (Utilities|Array|Get(acopy) ${HV("SortAmounts")} ${HV("TmpInt")}))
      (Utilities|Array|SwapArrayElements :TargetArray ${HV("SortKeys")} :FirstIndex i :SecondIndex ${HV("TmpInt")})
      (Utilities|Array|SwapArrayElements :TargetArray ${HV("SortAmounts")} :FirstIndex i :SecondIndex ${HV("TmpInt")}))))`);
  await writeFn(WBP, "AskDestroy", `(fn AskDestroy ()
  ; Zerstören (Knopf, Taste Entf) auf den markierten Platz: Rückfrage „Wirklich zerstören? Steinaxt“; Enter ja, Esc nein (HandleKey)
  ; Fix-Runde 2: Fächer der Schnellleiste werden abgelehnt (ESRPG-Schnellleiste ist ein eigener Behälter); die Rückfrage bekommt den
  ; Tastaturfokus (Leer ja, Esc nein, alles andere verbraucht sie)
  (bind s (CallFunction|MarkedSlot))
  (if ${VALID("s")}
    (if ${ITEM_OK("s")}
      (if (Utilities|Operators|NotEqual(!=) (Class|UIItemSlot|GetContainer :self s) ${BPI("GetInventoryContainer", OWNER)})
        (Other|AddEventMessage :Text ${ST("inv_destroy_hotbar")} :TextColor (Math|Color|LinearColorWhite))
        (else
          (Variables|Default|SetConfirmSlot s)
          (bind box (Utilities|Casting|CastToWBP_AshConfirm :Object ${HV("ConfirmBox")})
            (:then
              (Class|WBPAshConfirm|SetMessage :self box :Message ${TXT(FMT("inv_destroy_ask", STR("(ItemsLibrary|Property|GetItemName :Item (Class|UIItemSlot|GetItemData :self s))")))})
              ${VIS("box", "Visible")}
              (Widget|SetKeyboardFocus :self box)
              (Widget|SetUserFocus :self box :PlayerController ${OWNER}))
            (:CastFailed)))))))`);
  await writeFn(WBP, "ConfirmDestroy", `(fn ConfirmDestroy (Yes)
  ; Antwort auf die Rückfrage: ja = Stapel des Platzes über den Server entfernen (AC_AshInventory an der eigenen Figur); Fokus zurück
  ${VIS(HV("ConfirmBox"), "Collapsed")}
  (Widget|SetKeyboardFocus :self self)
  (bind s ${HV("ConfirmSlot")})
  (if (and Yes ${VALID("s")})
    (if ${ITEM_OK("s")}
      (bind inv (Utilities|Casting|CastToAC_AshInventory :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass "/Game/Ash/Items/AC_AshInventory.AC_AshInventory_C"))
        (:then
          (Class|ACAshInventory|RequestDestroy :self inv :Slot (Class|UIItemSlot|GetSlotNumber :self s)))
        (:CastFailed)))))`);
  await writeFn(WBP, "ConfirmKey", `(fn ConfirmKey (Key)
  ; Taste aus der Zerstören-Rückfrage (WBP_AshConfirm): Leer bestätigt, Esc/Tab bricht ab, alles andere nichts
  (bind (action found) (Utilities|Map|Find (Variables|Default|GetKeyActions) Key))
  (if (and found (or (== action 13) (== action 0)))
    (CallFunction|ConfirmDestroy :Yes (== action 13))))`);
  await writeFn(WBP, "AshTestRing", `(fn AshTestRing (Index)
  ; nur Prüfung und Bilder (ke * AshTestRing 2): Ring-Reiter Index öffnen wie mit Q/E – über einen Zeitgeber (Server-Befehle aus
  ; Python kommen sonst nicht an)
  (Variables|Default|SetRingTest Index)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshTestRingNow" :Time 0.05 :bLooping false))`);
  await writeFn(WBP, "AshTestRingNow", `(fn AshTestRingNow ()
  (CallFunction|OpenRing :Index ${HV("RingTest")}))`);
  await writeFn(WBP, "AshTestDestroy", `(fn AshTestDestroy (Slot)
  ; nur Prüfung (Mitspieler-Welt): Zerstören des Inventar-Platzes Slot wie nach „Enter“ in der Rückfrage – über einen Zeitgeber, damit
  ; die Server-Befehle von AC_AshInventory aus dem Netz-Zusammenhang der Welt gehen
  (Variables|Default|SetTestSlot Slot)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshTestDestroyNow" :Time 0.05 :bLooping false))`);
  await writeFn(WBP, "AshTestDestroyNow", `(fn AshTestDestroyNow ()
  (bind inv (Utilities|Casting|CastToAC_AshInventory :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass "/Game/Ash/Items/AC_AshInventory.AC_AshInventory_C"))
    (:then
      (Class|ACAshInventory|RequestDestroy :self inv :Slot ${HV("TestSlot")}))
    (:CastFailed)))`);
  await ensureFn(WBP, "RefreshCrafting");
  await writeFn(WBP, "RefreshCrafting", `(fn RefreshCrafting ()
  ; Herstellen alle 0,25 s: Bestände (Inventar + Fach) einmal lesen, Gruppenköpfe, Statuszeilen, Werte, Station, Anheften
  (bind invC ${BPI("GetInventoryContainer", OWNER)})
  (Variables|Default|SetInvItems (Container|Items|GetItemList :self invC))
  (bind station (CallFunction|StationContainer))
  (if ${VALID("station")}
    (Variables|Default|SetStationItems (Container|Items|GetItemList :self station))
    (else
      (Utilities|Map|Clear ${HV("StationItems")})))
  ; Rezeptzeilen: Stil, dann Filterzeile/Suche (WBP_AshInvFilter.MatchesCat) – vor den Gruppenköpfen, die sichtbare Einträge brauchen
  (for w (Widget|Panel|GetAllChildren :self (Class|UICraftingList|GetBlueprintsBox :self ${UIHUD("CraftingList")}))
    (bind e (Utilities|Casting|CastToUI_Blueprint :Object w)
      (:then
        (CallFunction|StyleRecipe :Entry e)
        (bind bp (Class|UIBlueprint|GetBlueprint :self e))
        (bind (rid rname rdesc ricon results required rtime rxp rtags) (Utilities|Struct|BreakSTRBlueprint bp))
        (bind cat (CallFunction|RecipeCategory :Recipe bp))
        (bind ok (Class|WBPAshInvFilter|MatchesCat :self ${HV("CraftFilter")} :Cat cat :Name ${STR("rname")}))
        ${VIS("e", `(select ok "Visible" "Collapsed")`)})
      (:CastFailed)))
  (CallFunction|RegroupRecipes)
  ; Warteschlange: Felder 56 px (ESRPG 100)
  (for q (Class|UICraftingQueue|GetQueueBlueprintWidgets :self ${UIHUD("CraftingQueue")})
    (Layout|SizeBox|SetWidthOverride :self (Class|UIQueueBlueprint|GetBlueprintSizeBox :self q) :InWidthOverride 56.0)
    (Layout|SizeBox|SetHeightOverride :self (Class|UIQueueBlueprint|GetBlueprintSizeBox :self q) :InHeightOverride 56.0))
  (CallFunction|RefreshSelected))`);
  await ensureFn(WBP, "RefreshSelected");
  const RP = n => `(Class|WBPAshRecipePanel|Get${n} :self p)`;
  await writeFn(WBP, "RefreshSelected", `(fn RefreshSelected ()
  ; Rezept rechts (WBP_AshRecipePanel, Herstellen Fassung 2): Bild (Ergebnis), Name, Art · Qualität, Beschreibung, Zutaten „Vorrat /
  ; Bedarf“ (Inventar + Fach der Station, Bedarf × Menge, grün wenn genug; ReqIDs für die grünen Rucksack-Fächer), Menge, Dauer,
  ; Werte; Knopf Anheften/Lösen; Reparieren (Werkbank) mit Kosten-Tooltip; Warteschlange „Werkbank · 1 läuft“; Stationskasten
  (bind p ${HV("RecipePanel")})
  (bind sbox ${HV("StationBox")})
  (Class|WBPAshStationBox|Refresh :self sbox)
  (bind fuelText (CallFunction|StationFuel))
  (Class|WBPAshStationBox|SetFuelText :self sbox :Label fuelText)
  (bind (bp valid) (CallFunction|SelectedRecipe))
  (bind (rid rname rdesc ricon results required rtime rxp rtags) (Utilities|Struct|BreakSTRBlueprint bp))
  (if (not (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) rid) (Utilities|String|ToString(Name) ${HV("LastRecipe")})))
    (Variables|Default|SetLastRecipe rid)
    (Variables|Default|SetCraftCount 1))
  (bind count (Math|Integer|Max(Integer) ${HV("CraftCount")} 1))
  (Utilities|Array|Clear ${HV("ReqIDs")})
  (Widget|SetText(Text) :self ${RP("AmountText")} :InText ${TXT(ISTR("count"))})
  (if valid
    (Widget|SetText(Text) :self ${RP("NameText")} :InText rname)
    (Widget|SetText(Text) :self ${RP("DescText")} :InText rdesc)
    (bind g (CallFunction|GroupOf :Recipe bp))
    (bind gut (Utilities|String|EndsWith :SourceString (Utilities|String|ToString(Name) rid) :InSuffix "_Gut"))
    (bind meister (Utilities|String|EndsWith :SourceString (Utilities|String|ToString(Name) rid) :InSuffix "_Meister"))
    (bind quality (select meister ${ST("qual_master")} (select gut ${ST("qual_good")} ${ST("qual_simple")})))
    (Widget|SetText(Text) :self ${RP("TypeText")} :InText ${UP(TXT(CAT(STR("(Utilities|Array|Get(acopy) " + HV("Groups") + " g)"), '" · "', STR("quality"))))})
    (bind secs (Math|Float|Round (* rtime (Math|Conversions|ToFloat(Integer) count))))
    (bind sec (Math|Integer|%(Integer) secs 60))
    (Widget|SetText(Text) :self ${RP("DurText")} :InText ${TXT(CAT(ISTR("(/ secs 60)"), '(select (< sec 10) ":0" ":")', ISTR("sec")))})
    (Class|WBPAshItemValues|ShowRecipe :self ${HV("ItemValues")} :Recipe bp)
    (if (> (Utilities|Array|Length results) 0)
      (bind (handle amount charges dur decay) (Utilities|Struct|BreakSTRItem (Utilities|Array|Get(acopy) results 0)))
      ${SETTEX(RP("Icon"), "(ItemsLibrary|Property|GetItemIcon (ItemsLibrary|Utility|MakeItems|MakeItemByHandle :ItemHandle handle))")})
    (else
      (Widget|SetText(Text) :self ${RP("NameText")} :InText ${TXT('""')})
      (Widget|SetText(Text) :self ${RP("TypeText")} :InText ${TXT('""')})
      (Widget|SetText(Text) :self ${RP("DescText")} :InText ${TXT('""')})))
  (bind n (select valid (Utilities|Array|Length required) 0))
  (for i (range 6)
    (if (< i n)
      (bind (h a c du de) (Utilities|Struct|BreakSTRItem (Utilities|Array|Get(acopy) required i)))
      (bind (table row) (Utilities|Struct|BreakDataTableRowHandle h))
      (bind (have f1) (Utilities|Map|Find ${HV("InvItems")} row))
      (bind (more f2) (Utilities|Map|Find ${HV("StationItems")} row))
      (bind total (+ have more))
      (bind need (* a count))
      (bind item (ItemsLibrary|Utility|MakeItems|MakeItemByHandle :ItemHandle h))
      (Utilities|Array|Add ${HV("ReqIDs")} row)
      (Class|WBPAshRecipePanel|SetRow :self p :Index i :Icon (ItemsLibrary|Property|GetItemIcon item) :Name (ItemsLibrary|Property|GetItemName :Item item) :Value ${TXT(CAT(ISTR("total"), '" / "', ISTR("need")))} :Ok (>= total need) :Show true)
      (else
        (Class|WBPAshRecipePanel|SetRow :self p :Index i :Ok false :Show false))))
  ; Reparieren (nur an der Werkbank sichtbar, LayoutCrafting): Kosten bzw. Hinweis als Tooltip, halbe Deckkraft ohne gültige Wahl
  (bind (rinfo rok) (CallFunction|RepairInfo))
  ${TIP(HV("RepairButton"), "rinfo")}
  (Widget|SetRenderOpacity :self ${HV("RepairButton")} :InOpacity (select rok 1.0 0.5))
  (Widget|SetText(Text) :self ${RP("QueueInfo")} :InText ${TXT(FMT("craft_running", STR("(Class|WBPAshStationBox|GetStationTitle :self sbox)"), ISTR("(Utilities|Array|Length (Class|UICraftingQueue|GetQueueBlueprintWidgets :self " + UIHUD("CraftingQueue") + "))")))})
  (bind pinned (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) (Class|WBPAshPinnedRecipe|GetPinnedRow :self ${HV("WBPAshPinnedRecipe")})) (Utilities|String|ToString(Name) rid)))
  (Widget|SetText(Text) :self (Class|WBPAshActionButton|GetLabelText :self ${HV("PinButton")}) :InText ${UP(`(select (and valid pinned) ${ST("key_unpin")} ${ST("key_pin")})`)}))`);
  await writeFn(WBP, "GroupOf", `(fn GroupOf (Recipe)
  ; Gruppe eines Rezepts nach dem Ergebnis (DT_Items über ESRPG ItemsLibrary): 0 Werkzeug, 1 Waffen, 2 Kleidung, 3 Überleben,
  ; 4 Material, Bauteile nach Zeilenname: 5 Fundamente, 6 Wände, 7 Dächer, 8 Türen und Fenster, 9 Stationen, 10 Einrichtung,
  ; 11 Treppen und Rampen, 12 Kleinteile (Kleinteile vor Treppen: Treppengeländer)
  (bind (rid rname rdesc ricon results required rtime rxp rtags) (Utilities|Struct|BreakSTRBlueprint Recipe))
  (if (== (Utilities|Array|Length results) 0)
    (return 4)
    (else
      (bind (handle amount charges dur decay) (Utilities|Struct|BreakSTRItem (Utilities|Array|Get(acopy) results 0)))
      (bind (table rowName) (Utilities|Struct|BreakDataTableRowHandle handle))
      (bind n (Utilities|String|ToString(Name) rowName))
      (bind item (ItemsLibrary|Utility|MakeItems|MakeItemByHandle :ItemHandle handle))
      (if (ItemsLibrary|State|ItemIsBuilding :Item item)
        (return (select ${HAS("n", ["Door", "Window"])} 8 (select ${HAS("n", ["Railing", "Fence", "Pillar", "Brace", "Border", "Thatch", "Timber"])} 12
          (select ${HAS("n", ["Decoration", "Torch"])} 10 (select ${HAS("n", ["Stairs", "Ramp"])} 11 (select ${HAS("n", ["Foundation"])} 5
          (select ${HAS("n", ["Wall"])} 6 (select ${HAS("n", ["Ceiling", "Roof"])} 7
          (select ${HAS("n", ["Campfire", "Workbench", "Furnace", "Mortar", "MillStone", "Chest", "Totem", "Flag", "Cauldron", "Anvil", "Bed"])} 9 10)))))))))
        (elif (ItemsLibrary|State|ItemIsTool :Item item)
          (return 0)
          (elif (ItemsLibrary|State|ItemIsWeapon :Item item)
            (return 1)
            (elif (ItemsLibrary|State|ItemIsEquipment :Item item)
              (return 2)
              (elif (or (ItemsLibrary|State|ItemIsConsumable :Item item) (ItemsLibrary|State|ItemIsFuel :Item item))
                (return 3)
                (else
                  (return 4))))))))))`);
  await writeFn(WBP, "RegroupRecipes", `(fn RegroupRecipes ()
  ; Gruppenköpfe in der ESRPG-Rezeptliste (BlueprintsBox): nach jedem Listen-Aufbau (Anzahl geändert oder erster Eintrag ohne Kopf)
  ; stabil nach Gruppe geordnet, ESRPG-Reihenfolge innerhalb der Gruppe bleibt; Köpfe ohne sichtbare Einträge (ESRPG-Filter) weg
  (bind box (Class|UICraftingList|GetBlueprintsBox :self ${UIHUD("CraftingList")}))
  (bind kids (Widget|Panel|GetAllChildren :self box))
  (Variables|Default|SetTmpCount 0)
  (for k kids
    (if (Utilities|ClassIsChildOf :TestClass (Utilities|GetClass k) :ParentClass "${UIDIR}/Elements/UI_Blueprint.UI_Blueprint_C")
      (Variables|Default|SetTmpCount (+ ${HV("TmpCount")} 1))))
  (bind firstIsEntry (and (> (Utilities|Array|Length kids) 0) (Utilities|ClassIsChildOf :TestClass (Utilities|GetClass (Utilities|Array|Get(acopy) kids 0)) :ParentClass "${UIDIR}/Elements/UI_Blueprint.UI_Blueprint_C")))
  (if (or firstIsEntry (!= ${HV("TmpCount")} ${HV("RecipeCount")}))
    (Variables|Default|SetRecipeCount ${HV("TmpCount")})
    (Utilities|Array|Clear ${HV("Sorted")})
    (for g (range ${GROUPS.length})
      (Variables|Default|SetTmpFlag false)
      (for k kids
        (bind e (Utilities|Casting|CastToUI_Blueprint :Object k)
          (:then
            (bind grp (CallFunction|GroupOf :Recipe (Class|UIBlueprint|GetBlueprint :self e)))
            (if (== grp g)
              (if (not ${HV("TmpFlag")})
                (Variables|Default|SetTmpFlag true)
                (bind h (UserInterface|CreateWidget :Class "${CLS("WBP_AshGroupHeader")}" :OwningPlayer ${OWNER}))
                (Class|WBPAshGroupHeader|Setup :self h :Title (Utilities|Array|Get(acopy) ${HV("Groups")} g))
                (Class|WBPAshGroupHeader|SetGroup :self h :Group g)
                (Utilities|Array|Add ${HV("Sorted")} h))
              (Utilities|Array|Add ${HV("Sorted")} e)))
          (:CastFailed))))
    (Widget|Panel|ClearChildren :self box)
    (for w ${HV("Sorted")}
      (Widget|Panel|AddChild :self box :Content w)))
  ; Köpfe nur, wenn ein Eintrag ihrer Gruppe sichtbar ist (rückwärts: Eintrag sichtbar -> Kopf davor sichtbar)
  (Variables|Default|SetTmpFlag false)
  (bind all (Widget|Panel|GetAllChildren :self box))
  (for i (range (Utilities|Array|Length all))
    (bind w (Utilities|Array|Get(acopy) all (- (- (Utilities|Array|Length all) 1) i)))
    (if (Utilities|ClassIsChildOf :TestClass (Utilities|GetClass w) :ParentClass "${CLS("WBP_AshGroupHeader")}")
      ${VIS("w", `(select ${HV("TmpFlag")} "Visible" "Collapsed")`)}
      (Variables|Default|SetTmpFlag false)
      (else
        (if (Widget|IsVisible :self w)
          (Variables|Default|SetTmpFlag true)))))
  ; zugeklappte Gruppen (09.10.): vorwärts, jeder Kopf setzt den Zustand seiner Gruppe, Einträge darunter werden ausgeblendet
  ; (der Filter oben macht sie bei jedem Durchlauf erst wieder sichtbar)
  (Variables|Default|SetTmpFlag2 false)
  (for w all
    (bind hdr (Utilities|Casting|CastToWBP_AshGroupHeader :Object w)
      (:then
        (bind shut (Utilities|Array|ContainsItem ${HV("CollapsedGroups")} (Class|WBPAshGroupHeader|GetGroup :self hdr)))
        (Variables|Default|SetTmpFlag2 shut)
        (Class|WBPAshGroupHeader|SetOpen :self hdr :On (not shut)))
      (:CastFailed
        (if ${HV("TmpFlag2")}
          ${VIS("w", "Collapsed")})))))`);
  await ensureFn(WBP, "ToggleGroup");
  await writeFn(WBP, "ToggleGroup", `(fn ToggleGroup (Index)
  ; Rezeptgruppe zu- bzw. aufklappen (Klick auf den Gruppenkopf), Liste sofort neu
  (if (Utilities|Array|ContainsItem ${HV("CollapsedGroups")} Index)
    (Utilities|Array|RemoveItem ${HV("CollapsedGroups")} Index)
    (else
      (Utilities|Array|AddUnique ${HV("CollapsedGroups")} Index)))
  (CallFunction|RefreshCrafting))`);
  await writeFn(WBP, "RecipeStatus", `(fn RecipeStatus (Recipe)
  ; Statuszeile: „ab Holz Stufe 2“ (Berufsstufe aus AC_AshProfessions zu niedrig, Zeile gedimmt), sonst grün „Alle Teile da“, wenn
  ; Inventar und Fach der Station zusammen reichen (Ash mischt seit 09.10.: AC_AshProfessions.MixIngredients legt Fehlendes aus
  ; dem Inventar ins Fach), sonst rot „Leder fehlt 1“ (erste fehlende Zutat, Inventar + Fach gezählt)
  (bind (rid rname rdesc ricon results required rtime rxp rtags) (Utilities|Struct|BreakSTRBlueprint Recipe))
  (Variables|Default|SetTmpText ${TXT('""')})
  (Variables|Default|SetTmpFlag true)
  (for r required
    (bind (handle amount charges dur decay) (Utilities|Struct|BreakSTRItem r))
    (bind (table rowName) (Utilities|Struct|BreakDataTableRowHandle handle))
    (bind (have found) (Utilities|Map|Find ${HV("InvItems")} rowName))
    (bind (more found2) (Utilities|Map|Find ${HV("StationItems")} rowName))
    (bind total (+ have more))
    (if (< total amount)
      (Variables|Default|SetTmpFlag false)
      (if (Utilities|Text|TextIsEmpty ${HV("TmpText")})
        (Variables|Default|SetTmpText ${TXT(FMT("craft_missing", STR("(ItemsLibrary|Property|GetItemName :Item (ItemsLibrary|Utility|MakeItems|MakeItemByHandle :ItemHandle handle))"), "(Utilities|String|ToString(Integer) (- amount total))"))}))))
  (bind ok ${HV("TmpFlag")})
  (bind prof (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass ${PROF_C}))
    (:then
      (bind ri (Utilities|Array|FindItem (Class|ACAshProfessions|GetRecipeNames :self prof) rid))
      (bind need (select (>= ri 0) (Utilities|Array|Get(acopy) (Class|ACAshProfessions|GetRecipeLevel :self prof) (Math|Integer|Max(Integer) ri 0)) 0))
      (bind pname (select (>= ri 0) (Utilities|Array|Get(acopy) (Class|ACAshProfessions|GetRecipeProfession :self prof) (Math|Integer|Max(Integer) ri 0)) (Utilities|Array|Get(acopy) (Class|ACAshProfessions|GetProfessionNames :self prof) 0)))
      (if (< (Class|ACAshProfessions|GetLevel :self prof :Profession pname) need)
        (return ${TXT(FMT("craft_locked", "(Utilities|String|ToString(Name) pname)", "(Utilities|String|ToString(Integer) need)"))} false true)
        (else
          (return (select ok ${ST("craft_ok")} ${HV("TmpText")}) ok false))))
    (:CastFailed
      (return (select ok ${ST("craft_ok")} ${HV("TmpText")}) ok false))))`);
  await ensureFn(WBP, "AshCheckRecipe");
  await writeFn(WBP, "AshCheckRecipe", `(fn AshCheckRecipe (Entry)
  ; nur Prüfung (check_windows.py): ESRPG CheckRequiredItems des Rezepts auf das Inventar, an der Station auch auf das Fach
  (bind (rid rname rdesc ricon results required rtime rxp rtags) (Utilities|Struct|BreakSTRBlueprint (Class|UIBlueprint|GetBlueprint :self Entry)))
  (bind station (CallFunction|StationContainer))
  (bind inInv (Container|Items|CheckRequiredItems :self ${BPI("GetInventoryContainer", OWNER)} :RequiredItems required))
  (if ${VALID("station")}
    (return (or inInv (Container|Items|CheckRequiredItems :self station :RequiredItems required)))
    (else
      (return inInv))))`);
  await writeFn(WBP, "StyleRecipe", `(fn StyleRecipe (Entry)
  ; Rezeptzeile (UI_Blueprint): Symbolkasten 50 px (Bauteile getönt), Name 17 px, Statuszeile grün/rot statt der ESRPG-Zutatenliste,
  ; rechts Qualität (Einfach/Gut/Meisterhaft aus dem Rezeptnamen _Gut/_Meister); gesperrte Zeilen gedimmt
  ${STYLE}
  (bind bp (Class|UIBlueprint|GetBlueprint :self Entry))
  (bind (rid rname rdesc ricon results required rtime rxp rtags) (Utilities|Struct|BreakSTRBlueprint bp))
  (bind (status ok locked) (CallFunction|RecipeStatus :Recipe bp))
  (bind req (Class|UIBlueprint|GetRequiredItemsText :self Entry))
  (Widget|SetText(Text) :self req :InText status)
  (Class|BFLAshUI|StyleText :Text req :Role "${ROLE.Fliess}" :SizePx 15.0 :Color (Math|Color|SelectColor :A sGoodQuality :B (select locked sTextDim sRed) :bPickA ok))
  (Class|BFLAshUI|StyleText :Text (Class|UIBlueprint|GetBlueprintNameText :self Entry) :Role "${ROLE.Fliess}" :SizePx 17.0 :Color sText)
  (Widget|SetRenderOpacity :self Entry :InOpacity (select locked 0.5 1.0))
  (bind icon (Class|UIBlueprint|GetIcon :self Entry))
  (bind iconParent (Widget|GetParent :self icon))
  (Variables|Default|SetTmpInt 0)
  (if (> (Utilities|Array|Length results) 0)
    (bind (handle amount charges dur decay) (Utilities|Struct|BreakSTRItem (Utilities|Array|Get(acopy) results 0)))
    (bind (table rowName) (Utilities|Struct|BreakDataTableRowHandle handle))
    (Variables|Default|SetTmpInt (Class|BFLAshUI|BuildTint :ItemRow rowName)))
  (bind kind ${HV("TmpInt")})
  (bind box (Utilities|Casting|CastToSizeBox :Object iconParent)
    (:then
      ; erster Durchlauf: Symbol in ein Overlay mit Tönungsbild, Kasten 50 px, Qualität rechts
      (Layout|SizeBox|SetWidthOverride :self box :InWidthOverride 50.0)
      (Layout|SizeBox|SetHeightOverride :self box :InHeightOverride 50.0)
      (Widget|RemovefromParent :self icon)
      (bind ov (Game|ConstructObjectfromClass :Class "/Script/UMG.Overlay" :self (Game|GetGameInstance)))
      (bind tint (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self (Game|GetGameInstance)))
      (Widget|Panel|AddChild :self ov :Content tint)
      (Widget|Panel|AddChild :self ov :Content icon)
      (Widget|Panel|AddChild :self box :Content ov)
      (bind quality (Game|ConstructObjectfromClass :Class "/Script/UMG.TextBlock" :self (Game|GetGameInstance)))
      (bind gut (Utilities|String|EndsWith :SourceString (Utilities|String|ToString(Name) rid) :InSuffix "_Gut"))
      (bind meister (Utilities|String|EndsWith :SourceString (Utilities|String|ToString(Name) rid) :InSuffix "_Meister"))
      (Widget|SetText(Text) :self quality :InText (select meister ${ST("qual_master")} (select gut ${ST("qual_good")} ${ST("qual_simple")})))
      (Class|BFLAshUI|StyleText :Text quality :Role "${ROLE.Fliess}" :SizePx 15.0 :Color (select meister sGold (select gut sGoodQuality sTextDim)))
      (Widget|Panel|AddChild :self (Widget|GetParent :self box) :Content quality)
      (bind qs (Slot|SlotasHorizontalBoxSlot :Widget quality))
      (Layout|HorizontalBoxSlot|SetVerticalAlignment :self qs :InVerticalAlignment "VAlign_Center")
      (Layout|HorizontalBoxSlot|SetPadding :self qs :InPadding (Utilities|Struct|MakeMargin 10.0 0.0 6.0 0.0))
      (CallFunction|TintIcon :Tint tint :Kind kind))
    (:CastFailed
      (CallFunction|TintIcon :Tint (Widget|Panel|GetChildAt :self iconParent :Index 0) :Kind kind))))`);
  await ensureFn(WBP, "TintIcon");
  await writeFn(WBP, "TintIcon", `(fn TintIcon (Tint Kind)
  (bind img (Utilities|Casting|CastToImage :Object Tint)
    (:then
      (switch int Kind
        (:0
          ${VIS("img", "Collapsed")})
        (:1
          (Class|Image|SetBrush :self img :Brush (Class|BFLAshUI|GetBrush :Name "TintWood"))
          (Class|Image|SetColorandOpacity :self img :ColorAndOpacity "(R=1.0,G=1.0,B=1.0,A=0.6)")
          ${VIS("img", "HitTestInvisible")})
        (:2
          (Class|Image|SetBrush :self img :Brush (Class|BFLAshUI|GetBrush :Name "TintStone"))
          (Class|Image|SetColorandOpacity :self img :ColorAndOpacity "(R=1.0,G=1.0,B=1.0,A=0.6)")
          ${VIS("img", "HitTestInvisible")})
        (:Default)))
    (:CastFailed)))`);
  await writeFn(WBP, "AshStyleWindows", `(fn AshStyleWindows ()
  ; ESRPG-Teile der Fenster in Ash-Optik (BFL_AshUI.Restyle), danach eigene Schriften: Notiz-Titel Gold, Erzähltext Cormorant 24,
  ; Ziele 19, Rezeptname Oswald 25, Rezeptbild 154; Behälter-Fenster (auch WBP_AshWorkbench/Well/WaterStorageContainer) mit Titel
  ${STYLE}
  ${["InventoryContainer", "CraftingList", "SelectedBlueprintInfo", "CraftingQueue"].map(n => `(CallFunction|Restyle :Root ${UIHUD(n)} :Scope "${SCOPE_WIN}")`).join("\n  ")}
  (bind chr ${UIHUD("CharacterInformation")})
  ${EQUIP.map(e => `(CallFunction|Restyle :Root (Class|UICharacter|Get${e} :self chr) :Scope "${SCOPE_WIN}")`).join("\n  ")}
  (bind journal ${UIHUD("Journal")})
  (CallFunction|Restyle :Root (Class|UIJournal|GetJournalNoteInformationBox :self journal) :Scope "${SCOPE_WIN}")
  (CallFunction|Restyle :Root (Class|UIJournal|GetQuestProgressText :self journal) :Scope "${SCOPE_WIN}")
  ${STYLE_TEXT("(Class|UIJournal|GetNoteName :self journal)", "Titel", "22.0", "sGold")}
  ${STYLE_TEXT("(Class|UIJournal|GetNoteText :self journal)", "Erzaehl", "24.0", "sText")}
  ${STYLE_TEXT("(Class|UIJournal|GetQuestProgressText :self journal)", "Fliess", "19.0", "sText")}
  (Class|TextLayoutWidget|SetJustification :self (Class|UIJournal|GetQuestProgressText :self journal) :Justification "Left")
  ${STYLE_TEXT(`(Class|UISelectedBlueprintInfo|GetSelectedBlueprintName :self ${SBI})`, "Titel", "21.0", "sText")}
  (Class|TextLayoutWidget|SetAutoWrapText :self (Class|UISelectedBlueprintInfo|GetSelectedBlueprintName :self ${SBI}) :AutoWrapText true)
  (bind reqLabel (Utilities|Casting|CastToTextBlock :Object (Widget|Panel|GetChildAt :self (Widget|GetParent :self (Class|UISelectedBlueprintInfo|GetRequiredItemsBox :self ${SBI})) :Index 0))
    (:then
      (Class|TextLayoutWidget|SetAutoWrapText :self reqLabel :AutoWrapText true)
      (CallFunction|ContainerTitleOf))
    (:CastFailed
      (CallFunction|ContainerTitleOf))))`);
  await writeFn(WBP, "ContainerTitleOf", `(fn ContainerTitleOf ()
  ; Behälter-Fenster der Station/Truhe restylen und betiteln (eigene Funktion: der Cast davor beendet den Ablauf)
  ${STYLE}
  (bind container (Variables|State|GetLootContainerWidget))
  (if ${VALID("container")}
    (CallFunction|Restyle :Root container :Scope "${SCOPE_WIN}")
    (CallFunction|ContainerTitle :Container container)))`);

  await ensureFn(WBP, "ContainerTitle");
  await writeFn(WBP, "ContainerTitle", `(fn ContainerTitle (Container)
  ; Titel der Ash-Fach-Fenster aus ST_Ash_UI (erstes Textfeld unter der Wurzel: SizeBox > Border > VerticalBox > [HorizontalBox >] Text)
  (bind cname (Utilities|GetObjectName :Object Container))
  (bind key (select (Utilities|String|Contains :SearchIn cname :Substring "AshWorkbench") "win_workbench" (select (Utilities|String|Contains :SearchIn cname :Substring "AshWell") "st_well" (select (Utilities|String|Contains :SearchIn cname :Substring "AshWaterStorage") "st_waterstorage" ""))))
  (if (not (Utilities|String|IsEmpty key))
    (bind root (Class|BFLAshUI|FindRoot :Widget (Class|BFLAshUI|EntryOf :UserWidget Container)))
    (Variables|Default|SetTmpHeader root)
    (for i (range 5)
      (bind p (Utilities|Casting|CastToPanelWidget :Object ${HV("TmpHeader")})
        (:then
          (if (Widget|Panel|HasAnyChildren :self p)
            (Variables|Default|SetTmpHeader (Widget|Panel|GetChildAt :self p :Index 0))))
        (:CastFailed)))
    (bind t (Utilities|Casting|CastToTextBlock :Object ${HV("TmpHeader")})
      (:then
        (Widget|SetText(Text) :self t :InText ${UP(STK("key"))}))
      (:CastFailed))))`);
  await writeFn(WBP, "AshAfterContainers", `(fn AshAfterContainers ()
  ; nach InitPlayerContainers (BP_AshHUD): ESRPG hat die Fächer von Inventar und Schnellleiste neu angelegt -> Stil, Anordnung der
  ; Schnellleiste, Bauteil-Tönung
  (Utilities|Array|Clear (Variables|Default|GetSeen))
  (Utilities|Array|Clear (Variables|Default|GetSeenWindow))
  (CallFunction|AshStyleHUD)
  (CallFunction|AshStyleWindows)
  (CallFunction|ArrangeHotbar)
  (CallFunction|HotbarTint))`);
  // Marked (markierter Inventar-Platz) instanz-editierbar, damit die Prüfung ihn setzen kann (wie PinnedRow in Task 3)
  await call("set_variable_instance_editable", { blueprint: { refPath: WBP }, variable_name: "Marked", instance_editable: true });
  await call("set_variable_instance_editable", { blueprint: { refPath: WBP }, variable_name: "PickedSlot", instance_editable: true });
  await writeFn(WBP, "AshTestEnableMap", `(fn AshTestEnableMap ()
  ; nur Prüfung und Bilder: Karte auf Karten ohne ESRPG-Kartenvolumen (L_AshTests) freischalten – Manager und HUD, nur lokal
  ; (ESRPG OpenMap_Client öffnet nur mit MapEnabled)
  (Variables|State|SetMapEnabled true)
  (bind pc (Utilities|Casting|CastToBP_PlayerController :Object ${OWNER})
    (:then
      (Class|BPPlayerManagerComponent|SetMapEnabled :self (Class|BPPlayerController|GetManagerComponent :self pc) :MapEnabled true))
    (:CastFailed)))`);
  await writeFn(WBP, "AshTestQuest", `(fn AshTestQuest ()
  ; nur Prüfung: ESRPG-Demo-Quest „Training“ starten (über einen Zeitgeber, aus Python gerufene Abläufe mit RPCs kommen sonst nicht an)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshTestQuestNow" :Time 0.05 :bLooping false))`);
  await writeFn(WBP, "AshTestQuestNow", `(fn AshTestQuestNow ()
  (bind pc (Utilities|Casting|CastToBP_PlayerController :Object ${OWNER})
    (:then
      (Class|BPPlayerManagerComponent|StartQuest(Server) :self (Class|BPPlayerController|GetManagerComponent :self pc) :QuestClass "/Game/EasySurvivalRPG/Blueprints/Quests/Demo/BP_Quest_Training.BP_Quest_Training_C"))
    (:CastFailed)))`);
  await compile(WBP);
}

// ---------- 5) AC_AshInventory: Zerstören über den Server (Nacharbeit 08.10.) ----------
// ESRPG hat keinen Server-Befehl zum Entfernen eines Platzes (RemoveRequiredItems_Server ist eine Server-Funktion, kein Befehl).
// Server-Befehle ohne Angaben (die DSL legt keine Ereignis-Parameter an) tragen den Platz als Zähler hinüber – wie
// AC_AshProfessions RequestRepairSlot. „Run on Server“ (Reliable) danach je Ereignis mit Tools/ash_rpc.mjs.
const INVC = "/Game/Ash/Items/AC_AshInventory.AC_AshInventory";
if (step("inventory")) {
  const graph = { refPath: `${INVC}:EventGraph` };
  const EVENTS = [["ServerPickReset", "PickReset"], ["ServerPickInc", "PickInc"], ["ServerDestroyPick", "DestroyPicked"]];
  // Ereignis-Graph nur beim ersten Mal (das Server-Kennzeichen ginge beim Neuschreiben verloren)
  if (!(await call("find_nodes", { graph, title: "ServerDestroyPick" })).length) {
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    for (const [ev] of EVENTS) await call("add_event", { blueprint: { refPath: INVC }, event_name: ev, position: { x: 0, y: 400 + 200 * EVENTS.findIndex(e => e[0] === ev) } });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  ; Bauteil repliziert (Server-Befehle ServerPickReset/ServerPickInc/ServerDestroyPick)
  (Components|SetIsReplicated :ShouldReplicate true))

${EVENTS.map(([ev, fn]) => `(event Custom|${ev}
  (CallFunction|${fn}))`).join("\n\n")}` });
    console.log(`${TAG} AC_AshInventory: Ereignisse neu – jetzt je Ereignis node Tools/ash_rpc.mjs /Game/Ash/Items/AC_AshInventory ${EVENTS.map(e => e[0]).join(" / ")}`);
  }
  await writeFn(INVC, "PickReset", `(fn PickReset ()
  (Variables|Default|SetPick 0))`);
  await writeFn(INVC, "PickInc", `(fn PickInc ()
  (Variables|Default|SetPick (+ (Variables|Default|GetPick) 1)))`);
  await writeFn(INVC, "DestroyPicked", `(fn DestroyPicked ()
  ; Server: Stapel im Inventar-Platz Pick der eigenen Figur entfernen (ESRPG RemoveAmountFromSlot – wie Fallenlassen, nur ohne
  ; Gegenstand in der Welt; der Behälter meldet die Änderung an den Besitzer)
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      (bind inv (Class|BPCharacterPlayer|GetInventoryContainer :self ch))
      (bind item (Container|Items|GetItem :self inv :Slot (Variables|Default|GetPick)))
      (if (ItemsLibrary|State|ItemIsValid :Item item)
        (Container|Items|RemoveAmountFromSlot :self inv :Slot (Variables|Default|GetPick) :Amount (ItemsLibrary|Property|GetItemAmount :Item item))))
    (:CastFailed)))`);
  await writeFn(INVC, "RequestDestroy", `(fn RequestDestroy (Slot)
  ; vom HUD (Rückfrage „Wirklich zerstören?“ mit Enter bestätigt): Platz als Zähler an den Server, dann ServerDestroyPick
  ; (zuverlässige Server-Befehle desselben Bauteils kommen in Reihenfolge an)
  (CallFunction|ServerPickReset)
  (for i (range Slot)
    (CallFunction|ServerPickInc))
  (CallFunction|ServerDestroyPick))`);
  await compile(INVC);
}

// ---------- 6) Fenster-Ring: Funktionen mit Teilen von Task 5 (SkillsWidget, SpellList, AshWindowOpen) – nach add_windows2.mjs ----------
if (step("ring")) {
  const OPEN = HV("OpenWindow");
  const PAGE = w => `(Variables|Default|SetAshPage ${WLIT(w)})
        (if (not (Variables|Default|GetAshWindowOpen))
          (CallFunction|CloseCurrent)
          (Variables|Default|SetAshWindowOpen true))`;
  await writeFn(WBP, "OpenRing", `(fn OpenRing (Index)
  ; Fenster-Ring (Q/E, Klick auf einen Ring-Reiter; Nacharbeit 08.10.): 0 Inventar, 1 Herstellen an der Figur, 2 Berufe,
  ; 3 Fertigkeiten, 4 Tagebuch, 5 Karte, 6 Zauberbuch. ESRPG-Fenster über OpenWindowByKey (Schließen + Öffnen als Server-Befehle),
  ; Ash-Seiten über AshWindowOpen (Task 5) + AshPage (WatchWindows); Inventar ↔ Herstellen nur über CraftView (Inventar bleibt offen)
  ; Fix-Runde 1: verlässt man Herstellen an einer Station über den Ring, öffnet Herstellen die Station wieder (ESRPG-Interaktion
  ; TryInteract(Server) am Controller, wie die Taste E), solange kein Fenster ganz zu war (StationRing; bei offenem Fenster läuft die
  ; Figur nicht weg, darum keine Abstandsprüfung)
  (bind invOpen (and (Variables|State|GetInventoryIsOpen) (not (Variables|State|GetContainerIsOpen))))
  (bind fromStation (and ${IS(OPEN, WLIT("Herstellen"))} (Variables|State|GetContainerIsOpen)))
  (bind last ${HV("LastStation")})
  (bind near ${VALID("last")})
  ; Wert festhalten: reine Knoten werden erst beim Gebrauch ausgewertet – nach SetStationRing wäre er schon falsch
  (Variables|Default|SetRingBack (and (== Index 1) (and ${HV("StationRing")} near)))
  (bind back ${HV("RingBack")})
  (if (!= Index ${RINGIDX(OPEN)})
    (Variables|Default|SetStationRing (or fromStation (and ${HV("StationRing")} (!= Index 1))))
    ; CraftView nur für Herstellen (sonst öffnete das nächste Inventar wieder als Herstellen)
    (Variables|Default|SetCraftView (and (== Index 1) (not back)))
    (switch int Index
      (:0
        (Variables|Default|SetAshWindowOpen false)
        (if (not invOpen)
          (CallFunction|OpenWindowByKey :Window ${WLIT("Inventar")})))
      (:1
        (Variables|Default|SetAshWindowOpen false)
        (if back
          (bind ic (Utilities|Casting|CastToBP_InteractionComponent :Object (Actor|GetComponentbyClass :self ${OWNER} :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_InteractionComponent.BP_InteractionComponent_C"))
            (:then
              ; offenes ESRPG-Fenster (Tagebuch, Karte) erst zu; eine Ash-Seite (Berufe …) braucht das nicht
              (if (not (or ${IS(OPEN, WLIT("None"))} ${ASHPAGE(OPEN)}))
                (CallFunction|CloseCurrent))
              (Class|BPInteractionComponent|TryInteract(Server) :self ic :Release true :TargetActor last))
            (:CastFailed))
          (elif (not invOpen)
            (CallFunction|OpenWindowByKey :Window ${WLIT("Inventar")}))))
      (:2
        ${PAGE("Berufe")})
      (:3
        ${PAGE("Fertigkeiten")})
      (:4
        (Variables|Default|SetAshWindowOpen false)
        (CallFunction|OpenWindowByKey :Window ${WLIT("Tagebuch")}))
      (:5
        (Variables|Default|SetAshWindowOpen false)
        (CallFunction|OpenWindowByKey :Window ${WLIT("Karte")}))
      (:6
        ${PAGE("Zauberbuch")})
      (:Default))))`);
  const SK = n => `(Class|WBPAshSkillsWindow|Get${n} :self sk)`;
  await writeFn(WBP, "PrepSkills", `(fn PrepSkills (Widget Prof)
  ; WBP_AshSkillsWindow (Task 5) als Rahmen-Seite: eigener Schleier, Kasten, Titel und Fußzeile aus (Ring und Fußzeile zeigt der
  ; Rahmen); Fertigkeiten ohne den Berufe-Block, Berufe nur mit den drei Berufen (Zeilen 3–5)
  (bind sk (Utilities|Casting|CastToWBP_AshSkillsWindow :Object Widget)
    (:then
      ${["Shade", "TitleText", "Footer", "GroupText"].map(n => VIS(SK(n), "Collapsed")).join("\n      ")}
      ${VIS(`(Widget|GetParent :self ${SK("GLine")})`, "Collapsed")}
      (Appearance|SetBrushColor :self ${SK("Panel")} :InBrushColor "(R=0.0,G=0.0,B=0.0,A=0.0)")
      (Layout|OverlaySlot|SetPadding :self (Slot|SlotasOverlaySlot :Widget ${SK("Panel")}) :InPadding (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))
      ${[0, 1, 2].map(i => VIS(SK(`RowBtn${i}`), `(select Prof "Collapsed" "Visible")`)).join("\n      ")}
      ${[3, 4, 5].map(i => VIS(SK(`RowBtn${i}`), `(select Prof "Visible" "Collapsed")`)).join("\n      ")})
    (:CastFailed)))`);
  await writeFn(WBP, "AshPages", `(fn AshPages (Window)
  ; Ash-Seiten im Rahmen (LayoutWindow): Fertigkeiten = WBP_AshSkillsWindow von Task 5 (AshSync blendet es ein) ohne Berufe-Block,
  ; Berufe = zweites WBP_AshSkillsWindow nur mit den drei Berufen, Zauberbuch = WBP_AshSpellList (Task 5); Mauszeiger frei
  (bind pc ${OWNER})
  (Class|PlayerController|SetShowMouseCursor :self pc :bShowMouseCursor true)
  (Input|SetInputModeGameAndUI :PlayerController pc)
  (Widget|SetKeyboardFocus :self self)
  (switch Utilities|FlowControl|Switch|SwitchonE_AshWindow Window
    (:${W("Fertigkeiten")}
      (bind skills (Variables|Default|GetSkillsWidget))
      (if ${VALID("skills")}
        (CallFunction|Fill :Holder (Class|WBPAshWindowFrame|GetMid :self ${HV("FrameSkills")}) :Content skills)
        (CallFunction|PrepSkills :Widget skills :Prof false)
        (Class|WBPAshSkillsWindow|Select :self skills :Index 0)))
    (:${W("Berufe")}
      (if (not ${VALID(HV("ProfWidget"))})
        (bind pw (UserInterface|CreateWidget :Class "${CLS("WBP_AshSkillsWindow")}" :OwningPlayer pc))
        (Variables|Default|SetProfWidget pw))
      (CallFunction|Fill :Holder (Class|WBPAshWindowFrame|GetMid :self ${HV("FrameProf")}) :Content ${HV("ProfWidget")})
      (CallFunction|PrepSkills :Widget ${HV("ProfWidget")} :Prof true)
      (bind prof (Utilities|Casting|CastToWBP_AshSkillsWindow :Object ${HV("ProfWidget")})
        (:then
          (Class|WBPAshSkillsWindow|Refresh :self prof)
          (Class|WBPAshSkillsWindow|Select :self prof :Index 3))
        (:CastFailed)))
    (:${W("Zauberbuch")}
      (Variables|Default|SetAshSpellPlaced true)
      (bind spells (Variables|Default|GetSpellList))
      (if ${VALID("spells")}
        (CallFunction|Fill :Holder (Class|WBPAshWindowFrame|GetMid :self ${HV("FrameSpells")}) :Content spells)
        (Class|WBPAshSpellList|Refresh :self spells)
        ; eigene Fußzeile der Liste aus (der Rahmen zeigt Q/E · Esc)
        ${VIS("(Class|WBPAshSpellList|GetFooter :self spells)", "Collapsed")}))))`);
  await writeFn(WBP, "WatchWindows", `(fn WatchWindows ()
  ; alle 0,1 s (AshBuild): Wechsel des offenen Fensters an SetWindow melden. Task 5 liefert für jedes Ash-Fenster (AshWindowOpen)
  ; „Fertigkeiten“; welche Ring-Seite es ist, sagt AshPage (Nacharbeit 08.10.). Geht ein ESRPG-Fenster auf, während eine Ash-Seite
  ; offen ist, gibt die Ash-Seite ab; schließt Berufe/Zauberbuch, gehen Mauszeiger und Eingabe zurück ans Spiel (Fertigkeiten: AshSync)
  (bind raw (CallFunction|CurrentWindow))
  (bind cur ${OPEN})
  (bind ashRaw ${IS("raw", WLIT("Fertigkeiten"))})
  (if (and (and (Variables|Default|GetAshWindowOpen) ${ASHPAGE("cur")}) (and (not ashRaw) (not ${IS("raw", WLIT("None"))})))
    (Variables|Default|SetAshWindowOpen false))
  (bind now (select (and ashRaw (not ${IS(HV("AshPage"), WLIT("None"))})) ${HV("AshPage")} raw))
  (if (Utilities|Enum|NotEqual(Enum) now cur)
    (if ${IS("now", WLIT("None"))}
      (Variables|Default|SetAshPage ${WLIT("Fertigkeiten")})
      (if (or ${IS("cur", WLIT("Berufe"))} ${IS("cur", WLIT("Zauberbuch"))})
        (Class|PlayerController|SetShowMouseCursor :self ${OWNER} :bShowMouseCursor false)
        (Input|SetInputModeGameOnly :PlayerController ${OWNER})))
    (CallFunction|SetWindow :Window now)))`);
  await compile(WBP);
}

// ---------- 7) E_AshWindow: Glieder Berufe (11) und Zauberbuch (12) anhängen (Nacharbeit 08.10.) ----------
// Python und die Blueprint-Werkzeuge legen keine Glieder an: Editor-Oberfläche wie Tools/add_ui_style.mjs ensureEnum (dort steht die
// volle Liste; vorhandene Glieder bleiben in ihrer Reihenfolge, interne Namen NewEnumerator11/12)
if (step("enum")) {
  const SLATE = "SlateInspectorToolset.SlateInspectorToolset";
  const slate = (tool, args) => call(tool, args, SLATE);
  const refOf = l => (l.match(/\[ref=([a-z]+\d+)\]/) || [])[1];
  const label = l => (l.match(/^\s*\w+ "([^"]*)"/) || [])[1];
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const lines = async () => {
    const all = String(await slate("Snapshot", { ref: "", maxDepth: 120 })).split(/\r?\n/);
    const i = all.findIndex(l => l.startsWith('window "E_AshWindow"'));
    if (i < 0) return [];
    const j = all.findIndex((l, k) => k > i && l.startsWith("window"));
    return all.slice(i, j < 0 ? undefined : j);
  };
  const rows = async () => { const w = await lines(); return w.flatMap((l, i) => l.includes('text "Display Name"') && /^\s*textbox/.test(w[i + 1]) ? [{ text: label(w[i + 1]), ref: refOf(w[i + 1]) }] : []); };
  const until = async (ok, what, act) => {
    for (let t = 0; t < 30; t++) { if (act && t % 10 === 0) await act(); await sleep(200); const v = await rows(); if (ok(v)) return v; }
    throw new Error(`${TAG}: ${what} kommt in der Oberfläche nicht an`);
  };
  editorPy(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("${TAG}: Play läuft")
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([unreal.load_asset("/Game/Ash/Core/E_AshWindow")])
`, "enum_open");
  execFileSync("powershell", ["-NoProfile", "-File", "G:/Game/Tools/editor_foreground.ps1"]);
  await slate("Observe", { ref: "", maxDepth: 120 });
  let r = await until(x => x.length >= 11, "Enum-Editor E_AshWindow");
  const have = r.map(x => x.text);
  if (WINDOWS.slice(0, 11).some((n, i) => have[i] !== n)) throw new Error(`${TAG}: E_AshWindow weicht ab (${have.join(", ")}) – nichts geändert`);
  while (r.length < WINDOWS.length) {
    const n = r.length;
    const add = refOf((await lines()).find(l => l.includes('button "Add Enumerator"')));
    r = await until(x => x.length > n, "Add Enumerator", () => slate("Click", { ref: add }));
  }
  for (let i = 11; i < WINDOWS.length; i++) {
    if (r[i].text !== WINDOWS[i]) r = await until(x => x[i].text === WINDOWS[i], `Name ${WINDOWS[i]}`, async () => slate("Type", { ref: (await rows())[i].ref, text: "\b".repeat(60) + WINDOWS[i], submit: true }));
  }
  console.log(`${TAG} E_AshWindow: ${r.map(x => x.text).join(", ")}`);
  console.log(editorPy(`import unreal
e = unreal.load_asset("/Game/Ash/Core/E_AshWindow")
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(e)
e.modify()
print("${TAG} E_AshWindow gespeichert:", unreal.EditorAssetLibrary.save_loaded_asset(e, only_if_is_dirty=False))
`, "enum_save").trim());
}

console.log(`${TAG} fertig`);
writeFileSync("G:/Game/Ash/Saved/ash_windows_save.txt", [...SAVE].join(";"));
console.log(editorPy("exec(open('G:/Game/Tools/setup_windows.py', encoding='utf-8').read())", "save").trim().split(/\r?\n/).pop());

// Wiederaufbau-Folge (09.10.): add_windows2 --fix1 überschreibt CurrentWindow/OpenWindowByKey mit der Fassung samt Fertigkeiten und
// Berufen, der Schritt ring baut darauf auf. Wer hier CurrentWindow neu schreibt, verliert beides – also die Folge gleich nachziehen.
if (WROTE.has("CurrentWindow") && !process.env.NOCHAIN) {
  for (const args of [["Tools/add_windows2.mjs", "--phaseB", "--hud", "--fix1"], ["Tools/add_windows.mjs", "ring"]]) {
    console.log(`${TAG} Folge: node ${args.join(" ")}`);
    execFileSync("node", args, { cwd: "G:/Game", stdio: "inherit", env: { ...process.env, MSYS_NO_PATHCONV: "1", NOCHAIN: "1", ONLYFN: "" } });
  }
}
