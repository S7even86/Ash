// Charakter-Erstellung (Plan Teil 1, Aufgabe 5): die Figurwahl WBP_AshCharacterPick wird zur Figur-Erstellung.
// Rechts neben den Kacheln (Mann/Frau = Geschlecht, Frau bis zum Frauen-Abend gesperrt) acht Zeilen „‹ Name  Wert ›“ (Kopf, Hautton, Haar,
// Haarfarbe, Bart, Bartfarbe, Brauen, Augen) und Knöpfe Drehen ‹ ›, Gesicht/Ganz, Zufall. Vorschau = ESRPGs Vorschau-Figur
// (CreateDefaultPreviewCharacter setzt BP_AshPlayerCharacter auf FigurPlatz in L_AshMainMenu, Tools/setup_figur.py buehne); das Fenster
// blendet das Siegelbild aus, schaltet die Sicht auf CamFigur und schreibt die Wahl als ESRPG-Zahlen in UI_MainMenu
// (Class|UIMainMenu|Set…Index + UpdateCharacterCustomisation) – denselben Weg nimmt „Ins Tal“ (GetNewPlayerData). Figur-Datei über
// AC_AshFigur der Vorschau-Figur (LadeFigurDatei beim Öffnen, SpeichereFigurDatei bei Ins Tal).
// Teile: widgets | funktionen | gesicht (nur FigurGesicht) | ac (NameVon in AC_AshFigur) | alles.  Danach: ue_remote.py "Tools/setup_figur.py speichern_menu".
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_figur_menu.mjs alles [--only Fn1,Fn2]   (Editor offen, kein Play, Englisch)
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const UMG = "UMGToolSet.UMGToolSet";
const OT = "editor_toolset.toolsets.object.ObjectTools";
const TAG = "ASH-FIGURMENU";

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
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
const ONLY = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1].split(",") : null;
const STEPS = process.argv.slice(2).filter(a => !a.startsWith("--") && a !== (ONLY || []).join(","));
const step = s => STEPS.includes(s) || STEPS.includes("alles");

async function ensureFn(bp, name, params) {
  if ((await graphNames(bp)).includes(name)) return;
  const graph = await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
  for (const [pn, pt, dir, container] of params) {
    const input_param = dir !== "out";
    const container_type = container ?? null;
    if (typeof pt === "string") await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param, container_type });
    else if (pt.class) await call("add_object_function_param", { graph, param_name: pn, object_class: { refPath: pt.class }, input_param, container_type });
    else await call("add_struct_function_param", { graph, param_name: pn, struct_type: pt, input_param, container_type });
  }
}
async function writeFn(bp, name, params, code) {
  if (ONLY && !ONLY.includes(name)) return;
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`${TAG} Funktion ${name} geschrieben`);
}
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    const container_type = opt.container ?? null;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type });
    else if (type.class) await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type });
    else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type });
    console.log(`${TAG} Variable ${bp.split(".").pop()}.${name}`);
  }
}
const compile = async bp => call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
// Designer-Elemente (Muster add_menus.mjs build)
const tree = async wbp => (await call("GetWidgets", { widgetBlueprint: { refPath: wbp } }, UMG)).widgets;
async function build(wbp, spec) {
  let ws = await tree(wbp);
  const find = n => ws.find(w => w.widgetName === n);
  for (const [cls, name, parent, props, slot, isVar] of spec) {
    if (!find(name)) {
      const klass = cls.startsWith("/") ? cls : `/Script/UMG.${cls}`;
      await call("AddWidget", { widgetBlueprint: { refPath: wbp }, widgetClass: { refPath: klass }, widgetDisplayName: name, ...(parent ? { parentWidget: find(parent).widget } : {}) }, UMG);
      ws = await tree(wbp);
    }
    const w = find(name);
    if (!w) throw new Error(`${TAG}: ${name} in ${wbp} nicht angelegt`);
    if (props) await call("set_properties", { instance: w.widget, values: JSON.stringify(props) }, OT);
    if (slot && w.slot && w.slot !== "None") await call("set_properties", { instance: w.slot, values: JSON.stringify(slot) }, OT);
    if (isVar && !w.bIsVariable) await call("ToggleWidgetAsVariable", { widgetBlueprint: { refPath: wbp }, widget: w.widget, bIsVariable: true }, UMG);
  }
  await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: wbp } }, UMG);
  console.log(`${TAG} Elemente ${wbp.split(".").pop()}`);
}
// Knopf-Ereignis -> Funktion (Muster add_menus.mjs bindEv)
async function bindEv(bp, widget, fn, ev = "OnClicked", cls = "/Script/UMG.Button") {
  const eg = { refPath: `${bp}:EventGraph` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const spaced = ev.replace(/([a-z])([A-Z])/g, "$1 $2");
  const match = i => { const s = JSON.stringify(i); return s.includes(widget) && (s.includes(ev) || s.includes(spaced)); };
  let evNode = null, ei = null;
  const scan = async () => {
    for (const n of (await call("find_nodes", { graph: eg, title: "" })).filter(n => /ComponentBoundEvent/.test(n.refPath))) {
      const i = await info(n);
      if (match(i)) { evNode = n; ei = i; }
    }
  };
  await scan();
  if (!evNode) {
    await call("BindToEventProperty", { widgetBlueprint: { refPath: bp }, eventName: ev, propertyName: widget, propertyClass: { refPath: cls } }, UMG);
    await scan();
  }
  if (!evNode) throw new Error(`${TAG}: ${ev}(${widget}) in ${bp} nicht angelegt`);
  const then = ei.output_pins.findIndex(p => p.name === "then");
  if (ei.output_pins[then].connected_pins?.length) return;
  const fnNode = await call("create_node", { graph: eg, type_id: `CallFunction|${fn}`, pos: { x: 500, y: 300 } });
  const fi = await info(fnNode);
  await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: then, node: evNode },
    input_pin: { direction: "EGPD_Input", index_id: fi.input_pins.findIndex(p => p.name === "execute"), node: fnNode } });
  console.log(`${TAG} ${ev}(${widget}) -> ${fn}`);
}

// ---------- Pfade und DSL-Bausteine (wie add_menus.mjs) ----------
const MENUDIR = "/Game/Ash/UI/Menus";
const B = `${MENUDIR}/WBP_AshCharacterPick.WBP_AshCharacterPick`;
const AC = "/Game/Ash/Characters/Player/Figur/AC_AshFigur.AC_AshFigur";
const AC_C = `${AC}_C`;
const ROLE = { Titel: "NewEnumerator0", Fliess: "NewEnumerator1", FliessFett: "NewEnumerator2", Erzaehl: "NewEnumerator3" };
const STYLE_FIELDS = ["Text", "TextDim", "Gold", "Health", "Stamina", "Hunger", "Thirst", "Warmth", "Cold", "XP", "GoodQuality", "Red", "Box",
  "Window", "WindowOpaque", "Tooltip", "Line", "LineSoft", "BuildWood", "BuildStone", "BaseFontPx", "MinFontPx", "EsrpgFrameTextures", "Brushes", "BrushMarginPx"];
const STYLE = `(bind style (Class|BFLAshUI|GetStyle))
  (bind (${STYLE_FIELDS.map(f => "s" + f).join(" ")}) (Utilities|Struct|BreakSAshUiStyle style))`;
const STYLE_TEXT = (t, role, px, color) => `(Class|BFLAshUI|StyleText :Text ${t} :Role "${ROLE[role]}" :SizePx ${px} :Color ${color})`;
const TXT = s => `(Utilities|Text|ToText(String) ${s})`;
// Zweisprachig (26.10.): Texte aus der Zeichenketten-Tabelle ST_Ash_UI (Schlüssel aus Tools/figur_texte.py), Übersetzung über Game.po
const ST_ID = "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI";
const ST = key => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key "${key}")`;
const STK = keyExpr => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key ${keyExpr})`;
const E = n => `(Variables|WBP_AshCharacterPick|Get${n})`;
const HV = n => `(Variables|Default|Get${n})`;
const SETV = (n, v) => `(Variables|Default|Set${n} ${v})`;
const VALID = x => `(Utilities|IsValidClass (Utilities|GetClass ${x}))`;
const OK = x => `(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName ${x}) "None")`;
const VISLIT = v => `(Utilities|Enum|LiteralenumESlateVisibility "${v}")`;
const CLEARBTN = b => `(Button|Appearance|SetBackgroundColor :self ${b} :InBackgroundColor "(R=1.0,G=1.0,B=1.0,A=0.0)")`;
const MENU = HV("Menu");
const STEAM = `(GameLibrary|Utility|GetNetworkedPlayerName :PlayerController (Widget|GetOwningPlayer))`;
const STR = t => `(Utilities|String|ToString(Text) ${t})`;
const CAT = (...p) => p.reduce((a, b) => `(Utilities|String|Append ${a} ${b})`);
const ISTR = i => `(Utilities|String|ToString(Integer) ${i})`;
const FMT = (key, ...args) => args.reduce((acc, a, i) => `(Utilities|String|Replace :SourceString ${acc} :From "{${i}}" :To ${a})`, STR(ST(key)));
const PAUSE = `${MENUDIR}/WBP_AshPauseMenu.WBP_AshPauseMenu`;
// Vorschau-Figur (ESRPG CharacterReference) und ihr Figur-Bauteil
const VORSCHAU = `(Class|UIMainMenu|GetCharacterReference :self ${MENU})`;
const AC_OF = ch => `(Utilities|Casting|CastToAC_AshFigur :Object (Actor|GetComponentbyClass :self ${ch} :ComponentClass "${AC_C}"))`;
const ZEILEN = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augen", "Narbe", "Taetowierung", "Sommersprossen", "Alter", "Schmutz",  // Teil 2: 8–12
  "Taetowierung2", "Taetowierung3", "Tattoofarbe", "Tattoofarbe2", "Tattoofarbe3"];  // 27.10.: 13–17, drei Tattoos je mit Farbe
const LISTE = ["KopfZeilen", "HauttonZeilen", "HaarZeilen", "HaarfarbeZeilen", "BartZeilen", "HaarfarbeZeilen", "BrauenZeilen", "AugenZeilen", "NarbeZeilen", "TaetowierungZeilen", "SommersprossenZeilen", "AlterZeilen", "SchmutzZeilen",
  "TaetowierungZeilen", "TaetowierungZeilen", "TattoofarbeZeilen", "TattoofarbeZeilen", "TattoofarbeZeilen"];
const LABEL = ["KOPF", "HAUT", "HAAR", "HAARFARBE", "BART", "BARTFARBE", "BRAUEN", "AUGEN", "NARBE", "TÄTOWIERUNG", "SOMMERSPROSSEN", "ALTER", "SCHMUTZ", "TÄTOWIERUNG 2", "TÄTOWIERUNG 3", "FARBE", "FARBE", "FARBE"];
// Reiter (S7even 27.10. „nicht alles so voll“): 0 KÖRPER, 1 HAAR, 2 ZEICHEN; Zeilen je Reiter in Anzeigereihenfolge, "G" = Geschlecht
const REITER = [["G", 0, 1, 7, 11], [2, 3, 4, 5, 6], [8, 9, 15, 13, 16, 14, 17, 10, 12]];
const REITER_KEY = ["fig_reiter_koerper", "fig_reiter_haar", "fig_reiter_zeichen"];
const PAD = (l, t, r, b, extra = {}) => ({ padding: { left: l, top: t, right: r, bottom: b }, ...extra });
const DECO = { visibility: "HitTestInvisible" };
const NOHIT = { visibility: "SelfHitTestInvisible" };
const MID_V = { verticalAlignment: "VAlign_Center" };
const GROW = { size: { value: 1.0, sizeRule: "Fill" } };
const SIZE = (w, h) => ({ ...(w !== null ? { widthOverride: w, bOverride_WidthOverride: true } : {}), ...(h !== null ? { heightOverride: h, bOverride_HeightOverride: true } : {}) });

if (step("widgets")) {
  // Teil 2 (26.10.): die Geschlechts-Zeile hieß FRow8; Zeile 8 ist jetzt NARBE. Alte Geschlechts-Elemente einmalig auf *G umbenennen.
  {
    const ws0 = await tree(B); const W0 = n => ws0.find(w => w.widgetName === n);
    if (W0("FRow8") && !W0("FRowG") && W0("FLabel8")) {
      for (const n of ["FRow8", "FPrev8", "FPrevText8", "FLabel8", "FLabelBox8", "FVal8", "FNext8", "FNextText8"])
        await call("RenameWidget", { widgetBlueprint: { refPath: B }, widget: W0(n).widget, newDisplayName: n.replace(/8$/, "G") }, UMG);
      console.log(`${TAG} Geschlechts-Zeile umbenannt (FRow8 -> FRowG)`);
    }
  }
  // Kasten breiter (883 -> 1240), rechts neben den Kacheln die Zeilen-Spalte, darunter die Knöpfe
  await build(B, [
    // Aussehen 26.10. (S7even „bauen wir erstmal das Aussehen“): schmaler Kasten links, Figur frei rechts; die großen Kacheln sind zu,
    // das Geschlecht ist die erste Zeile. FigurInit schiebt den Kasten nach links (ShowSub zentriert ihn).
    ["SizeBox", "Box", "Frame", SIZE(520, null)],
    ["Button", "Tile0", "Tiles", { visibility: "Collapsed" }],
    ["Button", "Tile1", "Tiles", { visibility: "Collapsed" }],
    ["VerticalBox", "FigurCol", "Tiles", NOHIT, PAD(0, 0, 0, 0, { ...MID_V, ...GROW })],
    ["HorizontalBox", "FReiter", "FigurCol", NOHIT, PAD(0, 0, 0, 14)],
    ...REITER.map((r, k) => [
      ["Button", `FReiter${k}`, "FReiter", null, PAD(0, 0, 10, 0), true],
      ["TextBlock", `FReiterText${k}`, `FReiter${k}`, { text: REITER_KEY[k], ...DECO }, PAD(14, 6, 14, 6), true]]).flat(),
    ["HorizontalBox", "FRowG", "FigurCol", NOHIT, PAD(0, 2, 0, 6), true],
    ["Button", "FPrevG", "FRowG", null, MID_V, true],
    ["TextBlock", "FPrevTextG", "FPrevG", { text: "‹", ...DECO }, PAD(10, 2, 10, 2), true],
    ["TextBlock", "FLabelG", "FRowG", { text: "GESCHLECHT", ...DECO }, PAD(10, 0, 10, 0, MID_V), true],
    ["SizeBox", "FLabelBoxG", "FRowG", { ...SIZE(150, null), ...DECO }, MID_V],
    ["TextBlock", "FValG", "FRowG", { text: "MANN", ...DECO }, PAD(10, 0, 10, 0, { ...MID_V, ...GROW }), true],
    ["Button", "FNextG", "FRowG", null, MID_V, true],
    ["TextBlock", "FNextTextG", "FNextG", { text: "›", ...DECO }, PAD(10, 2, 10, 2), true],
    ...ZEILEN.map((z, i) => [
      ["HorizontalBox", `FRow${i}`, "FigurCol", NOHIT, PAD(0, 1, 0, 1), true],
      ["Button", `FPrev${i}`, `FRow${i}`, null, MID_V, true],
      ["TextBlock", `FPrevText${i}`, `FPrev${i}`, { text: "‹", ...DECO }, PAD(10, 0, 10, 0), true],
      ["TextBlock", `FLabel${i}`, `FRow${i}`, { text: LABEL[i], ...DECO }, PAD(10, 0, 10, 0, MID_V), true],
      ["SizeBox", `FLabelBox${i}`, `FRow${i}`, { ...SIZE(150, null), ...DECO }, MID_V],
      ["TextBlock", `FVal${i}`, `FRow${i}`, { text: "", ...DECO }, PAD(10, 0, 10, 0, { ...MID_V, ...GROW }), true],
      ["Button", `FNext${i}`, `FRow${i}`, null, MID_V, true],
      ["TextBlock", `FNextText${i}`, `FNext${i}`, { text: "›", ...DECO }, PAD(10, 0, 10, 0), true]]).flat(),
    // Name (26.10.): Feld unter den Zeilen; leer = Steam-Name (Hinweistext). Schrift/Hintergrund setzt setup_figur.py namensfeld.
    ["HorizontalBox", "FRowN", "FigurCol", NOHIT, PAD(0, 6, 0, 2)],
    ["SizeBox", "FLabelBoxN", "FRowN", { ...SIZE(150, null), ...DECO }, MID_V],
    ["TextBlock", "FLabelN", "FLabelBoxN", { text: "NAME", ...DECO }, PAD(10, 0, 10, 0, MID_V), true],
    ["EditableTextBox", "NameFeld", "FRowN", { minimumDesiredWidth: 200.0 }, PAD(10, 0, 10, 0, { ...MID_V, ...GROW }), true],
    ["HorizontalBox", "FigurBtns", "FigurCol", NOHIT, PAD(0, 8, 0, 0)],
    ...[["FDreheL", "‹ DREHEN"], ["FDreheR", "DREHEN ›"], ["FGesicht", "GESICHT"], ["FZufall", "ZUFALL"]].map(([n, t]) => [
      ["Button", n, "FigurBtns", null, PAD(0, 0, 10, 0), true],
      ["TextBlock", `${n}Text`, n, { text: t, ...DECO }, PAD(14, 6, 14, 6), true]]).flat()]);
  // Reihenfolge (26.10.): Geschlecht als erste Zeile; der Spielername rückt unter den Titel, im schmalen Kasten überlappte er ihn
  const ws = await tree(B);
  const W = n => ws.find(w => w.widgetName === n).widget;
  await call("MoveWidget", { widgetBlueprint: { refPath: B }, widget: W("FRowG"), newParent: W("FigurCol"), childIndex: 0 }, UMG);
  await call("MoveWidget", { widgetBlueprint: { refPath: B }, widget: W("FigurBtns"), newParent: W("FigurCol"), childIndex: 99 }, UMG);   // Knöpfe unter die Zeilen (Teil 2 hängt neue Zeilen hinten an)
  await call("MoveWidget", { widgetBlueprint: { refPath: B }, widget: W("PlayerText"), newParent: W("Root"), childIndex: 1 }, UMG);
  // Pfeile direkt am Wert (S7even 26.10. abends: „‹ MANN ›“ statt Pfeil links neben der Beschriftung). Zeilenfolge je Zeile:
  // Beschriftung im 150-px-Kasten, dann ‹, Wert (zentriert), ›. Jedes Element wird der Reihe nach ans Ende gehängt (eindeutig, egal wie
  // MoveWidget den Index zählt).
  for (const i of [...ZEILEN.keys(), "G"]) {
    let ws3 = await tree(B); const W3 = n => ws3.find(w => w.widgetName === n);
    if (!String(JSON.stringify(W3(`FLabel${i}`).parent)).includes(`FLabelBox${i}`))
      await call("MoveWidget", { widgetBlueprint: { refPath: B }, widget: W3(`FLabel${i}`).widget, newParent: W3(`FLabelBox${i}`).widget, childIndex: 0 }, UMG);
    for (const n of [`FLabelBox${i}`, `FPrev${i}`, `FVal${i}`, `FNext${i}`]) {
      ws3 = await tree(B);
      await call("MoveWidget", { widgetBlueprint: { refPath: B }, widget: W3(n).widget, newParent: W3(`FRow${i}`).widget, childIndex: 9 }, UMG);
    }
    await call("set_properties", { instance: W3(`FVal${i}`).widget, values: JSON.stringify({ justification: "Center" }) }, OT);
  }
  // 27.10.: Reiterleiste, dann die Zeilen in Reiter-Reihenfolge (Tattoo 1/2/3 je mit ihrer Farbe darunter), dann Name und Knöpfe.
  // Jedes Element ans Ende hängen.
  for (const n of ["FReiter", ...REITER.flat().map(i => `FRow${i}`), "FRowN", "FigurBtns"]) {
    const ws4 = await tree(B); const W4 = x => ws4.find(w => w.widgetName === x);
    await call("MoveWidget", { widgetBlueprint: { refPath: B }, widget: W4(n).widget, newParent: W4("FigurCol").widget, childIndex: 99 }, UMG);
  }
  await build(B, [["HorizontalBox", "Head", "Root", NOHIT, PAD(0, 0, 0, 2)], ["TextBlock", "PlayerText", "Root", null, PAD(0, 0, 0, 16)]]);
}

if (step("ac")) {
  // Anzeigename einer Zeile (Teil oder Farbe) aus den Listen des Bauteils
  const L = n => `(Variables|Ash|Figur|Listen|Get${n})`;
  await writeFn(AC, "NameVon", [["Zeile", "name"], ["Name", "string", "out"]], `(fn NameVon (Zeile)
  (bind i (Utilities|Array|FindItem ${L("TeileZeile")} Zeile))
  (if (>= i 0)
    (return (Utilities|Array|Get(acopy) ${L("TeileName")} i)))
  (bind j (Utilities|Array|FindItem ${L("FarbenZeile")} Zeile))
  (if (>= j 0)
    (return (Utilities|Array|Get(acopy) ${L("FarbenName")} j)))
  (return "–"))`);
  // Liste je Fenster-Zeile (0 Kopf … 7 Augen)
  await writeFn(AC, "ListeVon", [["Zeile", "int"], ["Liste", "name", "out", "ARRAY"]], `(fn ListeVon (Zeile)
  (switch int Zeile
    ${LISTE.map((l, i) => `(:${i} (return ${L(l)}))`).join("\n    ")}
    (:Default (return ${L("KopfZeilen")}))))`);
  await compile(AC);
  // Spielfigur: ihr Figur-Bauteil als Funktion (Casts/Klassen-Literale in der Bauteil-Suche aus dem Fenster heraus liefen ins Leere)
  const PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  await writeFn(PLAYER, "AshFigurBauteil", [["AC", { class: AC_C }, "out"]], `(fn AshFigurBauteil ()
  (return (Variables|Default|GetAshFigur)))`);
  await compile(PLAYER);
}

if (step("funktionen")) {
  await ensureVars(B, [["FigurWahl", "name", { container: "ARRAY" }], ["FigurBereit", "bool"], ["FigurGesichtAn", "bool"], ["FigurReiterAn", "int"]]);
  await writeFn(B, "FigurAC", [["AC", { class: AC_C }, "out"]], `(fn FigurAC ()
  ; Figur-Bauteil der ESRPG-Vorschau-Figur (CreateDefaultPreviewCharacter läuft vor Setup) über die Spielfigur-Funktion AshFigurBauteil
  ; Funktionen mit Ablauf-Pin immer erst binden: inline im Ausdruck schneidet der Compiler sie ab („pruned because its Exec pin is not connected“)
  (bind ch (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ${VORSCHAU}))
  (if ${OK("ch")}
    (bind ac (Class|BPAshPlayerCharacter|AshFigurBauteil :self ch))
    (return ac))
  (return))`);
  await writeFn(B, "FigurAnzeigen", [], `(fn FigurAnzeigen ()
  (bind ac (CallFunction|FigurAC))
  (if ${OK("ac")}
    ${ZEILEN.map((z, i) => `(Widget|SetText(Text) :self ${E(`FVal${i}`)} :InText ${STK(`(Utilities|String|Append "figv_" (Utilities|String|ToString(Name) (Utilities|Array|Get(acopy) ${HV("FigurWahl")} ${i})))`)})`).join("\n    ")}))`);
  await writeFn(B, "FigurName", [["Name", "string", "out"]], `(fn FigurName ()
  ; Name aus dem Feld: Leerzeichen weg, höchstens 16 Zeichen; leer = Steam-Name (ESRPG)
  (bind t (Utilities|String|Left (Utilities|String|TrimTrailing (Utilities|String|Trim (Utilities|String|ToString(Text) (Widget|GetText(TextBox) :self ${E("NameFeld")})))) 16))
  (return (select (> (Utilities|String|Len t) 0) t ${STEAM})))`);
  await writeFn(B, "FigurAnwenden", [], `(fn FigurAnwenden ()
  ; Wahl -> ESRPG-Zahlen ins Hauptmenü (GetNewPlayerData nimmt sie mit ins Spiel) und sofort auf die Vorschau-Figur
  (bind ac (CallFunction|FigurAC))
  (if ${OK("ac")}
    (bind (h hc pc sc) (Class|ACAshFigur|Kodieren :self ac :W ${HV("FigurWahl")}))
    (Class|UIMainMenu|SetHairTypeIndex :self ${MENU} :HairTypeIndex h)
    (Class|UIMainMenu|SetHairColorIndex :self ${MENU} :HairColorIndex hc)
    (Class|UIMainMenu|SetPantsColorIndex :self ${MENU} :PantsColorIndex pc)
    (Class|UIMainMenu|SetSkinColorIndex :self ${MENU} :SkinColorIndex sc)
    (CharacterSettings|UpdateCharacterCustomisation :self ${MENU})
    (Class|ACAshFigur|Dekodieren :self ac :H h :HC hc :PC pc :SC sc)
    ; Teil 2: die volle Wahl (13 Felder) direkt auf die Vorschau-Figur, die vier Zahlen tragen nur die ersten acht
    (Class|ACAshFigur|SetzeFigurLokal :self ac :NeueWahl ${HV("FigurWahl")} :NeuerName (CallFunction|FigurName))))`);
}
if (step("startgame")) {
  // Hauptmenü StartGame (Einzelspieler „Ins Tal“): Ladebildschirm vorher anlegen, sonst öffnet ESRPG die Karte nie (Befund 26.10., Ins-Tal-Prüfung).
  // Gleicher Text wie in Tools/add_menus.mjs; hier als eigener Schritt, weil add_menus.mjs „menus“ auch das Figur-Fenster überschreiben würde.
  const MM = `${MENUDIR}/WBP_AshMainMenu.WBP_AshMainMenu`;
  await writeFn(MM, "StartGame", [], `(fn StartGame ()
  (bind ls0 (Interfaces|BPIGameInstance|Game|AddLoadingScreenBPI(Message) :self (Game|GetGameInstance) :PlayShowAnimation false :AnimationSpeed 1.0))
  (Interfaces|BPIGameInstance|SaveAndLoad|CreateNewGameSaveSlotBPI(Message) :self (Game|GetGameInstance) :SlotName "New Game" :IsMultiplayer false :NewPlayerData (CharacterSettings|GetNewPlayerData))
  (Interfaces|BPIGameInstance|LevelTransitions|StartNewGameBPI(Message) :self (Game|GetGameInstance) :IsMultiplayer false))`);
  await compile(MM);
  console.log(`${TAG} StartGame geschrieben`);
}
if (step("funktionen") || step("gesicht")) {
  // Gesichtskamera 26.10.: seitlicher Versatz Y -30 bei 95 cm Abstand und 30° Sichtfeld warf den Kopf aus dem Bild (S7even: „man sieht den
  // Char nicht, bis man auf Ganz schaltet“). Gemessen im Play: Kopfknochen z 72, Figur -97…87 (Vorschau-Actor am Ursprung, Mesh -97).
  // Jetzt Gesicht (-150, -16, 84), ganze Figur (-420, -110, 10): Kopf bzw. Figur rechts der Bildmitte neben dem Kasten, bei 16:9 ganz im Bild.
  await writeFn(B, "FigurGesicht", [["An", "bool"]], `(fn FigurGesicht (An)
  ; Kamera CamFigur: Gesicht (nah) oder ganze Figur
  ${SETV("FigurGesichtAn", "An")}
  (bind cam (Actor|GetActorOfClass :ActorClass "/Script/Engine.CameraActor"))
  (if ${OK("cam")}
    (Transformation|SetActorLocation :self cam :NewLocation (select An (Math|Vector|MakeVector :X -150.0 :Y -16.0 :Z 84.0) (Math|Vector|MakeVector :X -420.0 :Y -110.0 :Z 10.0)) :bSweep false :bTeleport true)
    (Class|CameraComponent|SetFieldOfView :self (Class|CameraActor|GetCameraComponent :self cam) :FieldOfView (select An 30.0 50.0))
    (Widget|SetText(Text) :self ${E("FGesichtText")} :InText (select An ${ST("fig_ganz")} ${ST("fig_gesicht")}))))`);
  await compile(B);
}
if (step("funktionen")) {
  await writeFn(B, "FigurWechsel", [["Zeile", "int"], ["Richtung", "int"]], `(fn FigurWechsel (Zeile Richtung)
  ; Zeile ‹ › : nächsten/vorigen Eintrag der Liste wählen (mit Umlauf), anwenden, anzeigen; Gesichts-Zeilen zoomen aufs Gesicht
  (bind ac (CallFunction|FigurAC))
  (if (and ${OK("ac")} (< Zeile ${ZEILEN.length}))
    (bind liste (Class|ACAshFigur|ListeVon :self ac :Zeile Zeile))
    (bind n (Utilities|Array|Length liste))
    (if (> n 0)
      (bind i (Math|Integer|Max(Integer) (Utilities|Array|FindItem liste (Utilities|Array|Get(acopy) ${HV("FigurWahl")} Zeile)) 0))
      (bind j (+ i Richtung))
      (bind k (select (< j 0) (- n 1) (select (>= j n) 0 j)))
      (Utilities|Array|SetArrayElem :TargetArray ${HV("FigurWahl")} :Index Zeile :Item (Utilities|Array|Get(acopy) liste k) :bSizeToFit true)
      (CallFunction|FigurAnwenden)
      (CallFunction|FigurAnzeigen)
      ; Kamera: Hautton = ganze Figur; Tätowierung (Arme), Alter, Schmutz (Körper) lassen sie stehen (S7even 27.10.); sonst Gesicht
      (if (not (or (== Zeile 9) (or (== Zeile 11) (>= Zeile 12))))
        (CallFunction|FigurGesicht :An (!= Zeile 1))))))`);
  await writeFn(B, "FigurZufall", [], `(fn FigurZufall ()
  (bind ac (CallFunction|FigurAC))
  (if ${OK("ac")}
    ${ZEILEN.map((z, i) => `(bind l${i} (Class|ACAshFigur|ListeVon :self ac :Zeile ${i}))
    (Utilities|Array|SetArrayElem :TargetArray ${HV("FigurWahl")} :Index ${i} :Item (Utilities|Array|Get(acopy) l${i} ${i === 13 || i === 14 ? `(select (== (Math|Random|RandomIntegerinRange 0 3) 0) (Math|Random|RandomIntegerinRange 0 (- (Utilities|Array|Length l${i}) 1)) 0)` : `(Math|Random|RandomIntegerinRange 0 (- (Utilities|Array|Length l${i}) 1))`}) :bSizeToFit true)`).join("\n    ")}
    (CallFunction|FigurAnwenden)
    (CallFunction|FigurAnzeigen)
    (CallFunction|FigurGesicht :An false)))`);
  await writeFn(B, "FigurDrehe", [["Delta", "float"]], `(fn FigurDrehe (Delta)
  (bind ch ${VORSCHAU})
  (if ${OK("ch")}
    (Transformation|AddActorWorldRotation :self ch :DeltaRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw Delta) :bSweep false :bTeleport true)))`);
  await ensureFn(B, "FigurReiter", [["Index", "int"]]);   // FigurInit ruft sie, sie wird erst danach geschrieben
  await writeFn(B, "FigurInit", [], `(fn FigurInit ()
  ; einmal nach Setup/Choose: Siegelbild weg, Sicht auf CamFigur, Figur-Datei laden (sonst Standard = 8 leere Namen), anwenden, anzeigen
  ${SETV("FigurBereit", "true")}
  ${STYLE}
  ${ZEILEN.map((z, i) => `${CLEARBTN(E(`FPrev${i}`))}
  ${CLEARBTN(E(`FNext${i}`))}
  ${STYLE_TEXT(E(`FPrevText${i}`), "Titel", "23.0", "sTextDim")}
  ${STYLE_TEXT(E(`FNextText${i}`), "Titel", "23.0", "sTextDim")}
  ${STYLE_TEXT(E(`FLabel${i}`), "Fliess", "17.0", "sText")}
  ${STYLE_TEXT(E(`FVal${i}`), "FliessFett", "19.0", "sGold")}`).join("\n  ")}
  ${["FDreheL", "FDreheR", "FGesicht", "FZufall"].map(n => `${STYLE_TEXT(E(`${n}Text`), "Titel", "17.0", "sText")}
  (Class|BFLAshUI|RestyleButton :Button ${E(n)})`).join("\n  ")}
  ${STYLE_TEXT(E("FLabelN"), "Fliess", "17.0", "sText")}
  ${REITER.map((r, k) => `(Class|BFLAshUI|RestyleButton :Button ${E(`FReiter${k}`)})
  (Widget|SetText(Text) :self ${E(`FReiterText${k}`)} :InText ${ST(REITER_KEY[k])})`).join("\n  ")}
  (Widget|SetHintText(TextBox) :self ${E("NameFeld")} :InText ${TXT(STEAM)})
  (Widget|SetIsEnabled :self ${E("Tile1")} :bInIsEnabled false)
  ${CLEARBTN(E("FPrevG"))}
  ${CLEARBTN(E("FNextG"))}
  ${STYLE_TEXT(E("FPrevTextG"), "Titel", "23.0", "sTextDim")}
  ${STYLE_TEXT(E("FNextTextG"), "Titel", "23.0", "sTextDim")}
  ${STYLE_TEXT(E("FLabelG"), "Fliess", "17.0", "sText")}
  ${STYLE_TEXT(E("FValG"), "FliessFett", "19.0", "sGold")}
  (Widget|SetText(Text) :self ${E("FValG")} :InText ${ST("fig_mann")})
  (Widget|SetText(Text) :self ${E("FLabelG")} :InText ${ST("fig_geschlecht")})
  ${ZEILEN.map((z, i) => `(Widget|SetText(Text) :self ${E(`FLabel${i}`)} :InText ${ST(`fig_${z.toLowerCase()}`)})`).join("\n  ")}
  (Widget|SetText(Text) :self ${E("FDreheLText")} :InText ${ST("fig_drehen_l")})
  (Widget|SetText(Text) :self ${E("FDreheRText")} :InText ${ST("fig_drehen_r")})
  (Widget|SetText(Text) :self ${E("FZufallText")} :InText ${ST("fig_zufall")})
  ; Kasten nach links, die Figur steht rechts davon frei (ShowSub zentriert den Kasten; Feintuning je Auflösung später)
  (Widget|Transform|SetRenderTranslation :self ${E("Frame")} :Translation (Math|Vector2D|MakeVector2D -560.0 0.0))
  (bind band (Class|WBPAshMainMenu|GetBand :self ${MENU}))
  (Widget|SetVisibility :self (Class|WBPAshMenuBand|GetBg :self band) :InVisibility ${VISLIT("Collapsed")})
  (Widget|SetVisibility :self (Class|WBPAshMenuBand|GetVignette :self band) :InVisibility ${VISLIT("Collapsed")})
  (bind cam (Actor|GetActorOfClass :ActorClass "/Script/Engine.CameraActor"))
  (if ${OK("cam")}
    (Game|Player|SetViewTargetwithBlend :self (Widget|GetOwningPlayer) :NewViewTarget cam :BlendTime 0.4 :BlendFunc "VTBlend_Cubic" :BlendExp 2.0 :bLockOutgoing false))
  (Utilities|Array|Clear ${HV("FigurWahl")})
  (bind ac (CallFunction|FigurAC))
  (if ${OK("ac")}
    ; Standard = erster Eintrag jeder Liste (Index 0), damit die Zeilen von Anfang an Namen zeigen
    ${ZEILEN.map((z, i) => `(bind s${i} (Class|ACAshFigur|ListeVon :self ac :Zeile ${i}))
    (Utilities|Array|Add ${HV("FigurWahl")} (Utilities|Array|Get(acopy) s${i} 0))`).join("\n    ")}
    (bind (w name gefunden) (Class|ACAshFigur|LadeFigurDatei :self ac))
    (if (and gefunden (>= (Utilities|Array|Length w) 8))
      ${SETV("FigurWahl", "w")}
      (Widget|SetText(TextBox) :self ${E("NameFeld")} :InText ${TXT("name")})
      ; fehlende oder unbekannte Einträge (Dateien aus Teil 1 mit 8 Feldern, Prüf-Dateien mit „None“) auf den ersten Listeneintrag setzen,
      ; sonst zeigt die Zeile „MISSING STRING TABLE ENTRY“ (26.10.)
      ${ZEILEN.map((z, i) => `(if (or (< (Utilities|Array|Length ${HV("FigurWahl")}) ${i + 1}) (< (Utilities|Array|FindItem s${i} (Utilities|Array|Get(acopy) ${HV("FigurWahl")} ${i})) 0))
        (Utilities|Array|SetArrayElem :TargetArray ${HV("FigurWahl")} :Index ${i} :Item (Utilities|Array|Get(acopy) s${i} 0) :bSizeToFit true))`).join("\n      ")}))
  (CallFunction|FigurAnwenden)
  (CallFunction|FigurAnzeigen)
  (CallFunction|FigurReiter :Index 0))`);
  // Reiter: nur die Zeilen des gewählten Reiters zeigen, Reiter-Schrift hell/gedämpft; HAAR = Gesicht, sonst ganze Figur
  await writeFn(B, "FigurReiter", [["Index", "int"]], `(fn FigurReiter (Index)
  ${SETV("FigurReiterAn", "Index")}
  ${STYLE}
  ${REITER.map((r, k) => `${STYLE_TEXT(E(`FReiterText${k}`), "Titel", "17.0", `(select (== Index ${k}) sGold sTextDim)`)}
  ${r.map(i => `(Widget|SetVisibility :self ${E(`FRow${i}`)} :InVisibility (select (== Index ${k}) ${VISLIT("SelfHitTestInvisible")} ${VISLIT("Collapsed")}))`).join("\n  ")}`).join("\n  ")}
  (CallFunction|FigurGesicht :An (== Index 1)))`);
  // Choose (aus add_menus.mjs, unverändert) + einmaliges FigurInit; Setup ruft Choose 0 am Ende
  await writeFn(B, "Choose", [], `(fn Choose (Index)
  ; gewählte Kachel Goldrahmen; Klasse = Eintrag Index aus PlayerCharacterClasses (ESRPG ClassIndex + Vorschau)
  ${SETV("Sel", "Index")}
  (Widget|SetVisibility :self ${E("TileFrame0")} :InVisibility (select (== Index 0) ${VISLIT("HitTestInvisible")} ${VISLIT("Hidden")}))
  (Widget|SetVisibility :self ${E("TileFrame1")} :InVisibility (select (== Index 1) ${VISLIT("HitTestInvisible")} ${VISLIT("Hidden")}))
  (if ${VALID(MENU)}
    (Class|WBPAshMainMenu|PickClass :self ${MENU} :Index Index))
  (if (not ${HV("FigurBereit")})
    (CallFunction|FigurInit))
  ; Drehen mit der Maus braucht Mausklicks beim Spieler-Controller: im Hauptmenü gilt „nur Oberfläche“, dort kommt die linke
  ; Maustaste nie an (S7even 27.10. „drehen mit maus geht nicht“). Solange das Fenster offen ist: Spiel und Oberfläche, Zeiger bleibt.
  (Input|SetInputModeGameAndUI (Widget|GetOwningPlayer) :bHideCursorDuringCapture false))`);
  // Zurück: Siegelbild und Sicht zurück; Ins Tal/Beitreten: Figur-Datei schreiben, dann wie bisher
  await writeFn(B, "ClickBack", [], `(fn ClickBack ()
  (Input|SetInputModeUIOnly (Widget|GetOwningPlayer))
  (if ${VALID(MENU)}
    (bind band (Class|WBPAshMainMenu|GetBand :self ${MENU}))
    (Widget|SetVisibility :self (Class|WBPAshMenuBand|GetBg :self band) :InVisibility ${VISLIT("HitTestInvisible")})
    (Widget|SetVisibility :self (Class|WBPAshMenuBand|GetVignette :self band) :InVisibility ${VISLIT("HitTestInvisible")})
    (Game|Player|SetViewTargetwithBlend :self (Widget|GetOwningPlayer) :NewViewTarget (Pawn|GetControlledPawn :self (Widget|GetOwningPlayer)) :BlendTime 0.3 :BlendFunc "VTBlend_Cubic" :BlendExp 2.0 :bLockOutgoing false)
    (Class|WBPAshMainMenu|CloseSub :self ${MENU})))`);
  await writeFn(B, "ClickGo", [], `(fn ClickGo ()
  (bind ac (CallFunction|FigurAC))
  (if ${OK("ac")}
    (Class|ACAshFigur|SpeichereFigurDatei :self ac :W ${HV("FigurWahl")} :Name (CallFunction|FigurName)))
  (if ${VALID(MENU)}
    (if ${HV("Host")}
      (Class|WBPAshMainMenu|HostWorld :self ${MENU})
      (else
        (Class|WBPAshMainMenu|StartGame :self ${MENU})))))`);
  // Knöpfe der Zeilen: je ein Mini-Funktion (bindEv kann nur parameterlose Aufrufe)
  for (let i = 0; i < ZEILEN.length; i++) {
    await writeFn(B, `FPrevClick${i}`, [], `(fn FPrevClick${i} ()
  (CallFunction|FigurWechsel :Zeile ${i} :Richtung -1))`);
    await writeFn(B, `FNextClick${i}`, [], `(fn FNextClick${i} ()
  (CallFunction|FigurWechsel :Zeile ${i} :Richtung 1))`);
  }
  await writeFn(B, "FDreheLClick", [], `(fn FDreheLClick ()
  (CallFunction|FigurDrehe :Delta -30.0))`);
  await writeFn(B, "FDreheRClick", [], `(fn FDreheRClick ()
  (CallFunction|FigurDrehe :Delta 30.0))`);
  for (let k = 0; k < REITER.length; k++)
    await writeFn(B, `FReiterClick${k}`, [], `(fn FReiterClick${k} ()
  (CallFunction|FigurReiter :Index ${k}))`);
  await writeFn(B, "FGesichtClick", [], `(fn FGesichtClick ()
  (CallFunction|FigurGesicht :An (not ${HV("FigurGesichtAn")})))`);
  await compile(B);
  const binds = [["FDreheL", "FDreheLClick"], ["FDreheR", "FDreheRClick"], ["FGesicht", "FGesichtClick"], ["FZufall", "FigurZufall"]];
  // Geschlechts-Zeile: Pfeile ohne Wirkung (Zeile 99 wird von FigurWechsel ignoriert), bis die Frau kommt
  await writeFn(B, "FPrevClickG", [], `(fn FPrevClickG ()
  (CallFunction|FigurWechsel :Zeile 99 :Richtung -1))`);
  await writeFn(B, "FNextClickG", [], `(fn FNextClickG ()
  (CallFunction|FigurWechsel :Zeile 99 :Richtung 1))`);
  for (let i = 0; i < ZEILEN.length; i++) binds.push([`FPrev${i}`, `FPrevClick${i}`], [`FNext${i}`, `FNextClick${i}`]);
  binds.push(["FPrevG", "FPrevClickG"], ["FNextG", "FNextClickG"]);
  for (let k = 0; k < REITER.length; k++) binds.push([`FReiter${k}`, `FReiterClick${k}`]);
  for (const [w, f] of binds) await bindEv(B, w, f);
  await compile(B);
  console.log(`${TAG} funktionen fertig`);
}
if (step("spielerliste")) {
  // Pausemenü, Gruppe: gewählter Figur-Name statt Steam-Name, wenn die Figur einen hat (Spiegel von add_menus.mjs RefreshGroup, 26.10.)
  await writeFn(PAUSE, "RefreshGroup", [], `(fn RefreshGroup ()
  ; Gruppe · n von m: Name, Host-Zeichen, Ort (BFL_AshUI.GetPlaceName); freie Plätze bis zur Spielerzahl der Welt
  ; (BP_AshGameState.AshMaxPlayers, vom Host gesetzt; 0 = unbekannt -> 4). Name: AC_AshFigur.FigurName, sonst Steam-Name (26.10.)
  (Utilities|Array|Clear ${HV("GroupText")})
  (bind players (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState)))
  (Variables|Default|SetTmpMax 4)
  (for i (range (Utilities|Array|Length players))
    (bind ps (Utilities|Array|Get(acopy) players i))
    (bind pawn (PlayerState|GetPawn :self ps))
    (bind fig (select ${VALID("pawn")} (Class|ACAshFigur|GetFigurName :self ${AC_OF("pawn")}) ""))
    (bind name (select (> (Utilities|String|Len fig) 0) fig (PlayerState|GetPlayerName :self ps)))
    (bind who ${CAT("name", `(select (== i 0) ${CAT('" · "', STR(ST("me_host")))} "")`)})
    (if ${VALID("pawn")}
      (Utilities|Array|Add ${HV("GroupText")} ${TXT(CAT("who", '"  —  "', STR("(Class|BFLAshUI|GetPlaceName :Location (Transformation|GetActorLocation :self pawn))")))})
      (else
        (Utilities|Array|Add ${HV("GroupText")} ${TXT("who")}))))
  ; Spielerzahl zuletzt (der Typ-Test verzweigt; danach darf nichts mehr folgen)
  (bind gs (Utilities|Casting|CastToBP_AshGameState :Object (Game|GetGameState))
    (:then
      (if (> (Class|BPAshGameState|GetAshMaxPlayers :self gs) 0)
        (Variables|Default|SetTmpMax (Class|BPAshGameState|GetAshMaxPlayers :self gs)))
      (for j (range (Utilities|Array|Length players) (Variables|Default|GetTmpMax))
        (Utilities|Array|Add ${HV("GroupText")} ${ST("me_free")}))
      (Class|WBPAshMenuBand|SetGroup :self ${HV("Band")} :Rows ${HV("GroupText")} :Title ${TXT(FMT("me_group_n", ISTR("(Utilities|Array|Length players)"), ISTR("(Variables|Default|GetTmpMax)")))}))
    (:CastFailed)))`);
  await compile(PAUSE);
  console.log(`${TAG} spielerliste fertig`);
}
if (step("maus")) {
  // Figur mit gedrückter linker Maustaste drehen (rechte Bildhälfte, dort steht die Figur; links liegt der Rahmen)
  await ensureVars(B, [["MausX", "float"], ["MausAn", "bool"]]);
  const eg = { refPath: `${B}:EventGraph` };
  const keep = new Set();
  for (const n of await call("find_nodes", { graph: eg, title: "" })) {
    if (/ComponentBoundEvent/.test(n.refPath)) {
      keep.add(n.refPath);
      for (const p of (await call("get_node_infos", { nodes: [n] }))[0].output_pins) for (const c of p.connected_pins ?? []) keep.add(c.node.refPath);
    }
  }
  for (const n of await call("find_nodes", { graph: eg, title: "" })) if (!keep.has(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: eg, code: `(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind pc (Widget|GetOwningPlayer))
  (if ${OK("pc")}
    (bind (mx my ok) (Game|Player|GetMousePosition :self pc))
    (bind down (Game|Player|IsInputKeyDown :self pc :Key "LeftMouseButton"))
    (bind (vx vy) (Math|Vector2D|BreakVector2D (Viewport|GetViewportSize)))
    (if (and down (and ${HV("MausAn")} (> mx (* vx 0.5))))
      (CallFunction|FigurDrehe :Delta (* (- mx ${HV("MausX")}) 0.5)))
    ${SETV("MausAn", "down")}
    ${SETV("MausX", "mx")}))` });
  await compile(B);
  console.log(`${TAG} maus fertig`);
}
console.log(`${TAG} fertig`);
