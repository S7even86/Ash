// Grafik-Einstellung „Lumen-Beleuchtung: Aus/An“ (02.10.2026). Blueprint-DSL über MCP.
// Ablauf: Tools/setup_lumen_option.py → dieses Skript (MSYS_NO_PATHCONV=1 node Tools/add_lumen_option.mjs) → setup_lumen_option.py.
//   BP_AshSettingsSave (Slot „AshSettings“): LumenOff – Einstellung je Rechner, unabhängig vom Spielstand.
// Interface Task 3 (07.10.): BP_AshGameState.ApplyLocalSettings wendet zusätzlich die HUD-Dichte an (Tools/add_hud.mjs) – danach add_hud.mjs ausführen.
//   BFL_AshSettings: LoadSettings, IsLumenOn, ApplyLumen (Konsolen-Schalter r.Lumen.DiffuseIndirect.Allow /
//     r.Lumen.Reflections.Allow), SetLumenOn (merkt + schaltet), ApplySavedSettings (beim Start: nur „aus“ wird gesetzt,
//     „an“ lässt die Engine-Vorgabe unangetastet).
//   WBP_AshLumenOption: Zeile im Stil der ESRPG-Zeile „Volumetric fog“, gilt sofort beim Auswählen.
//   UI_GraphicSettings (ESRPG): die Zeile als letztes Kind von VerticalBox_1 (docs/esrpg-changes.md).
//   BP_AshGameState: BeginPlay → ApplySavedSettings (jeder Rechner, auch Mitspieler).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const UMG = "UMGToolSet.UMGToolSet";
const OT = "editor_toolset.toolsets.object.ObjectTools";
const SAVE = "/Game/Ash/Core/BP_AshSettingsSave.BP_AshSettingsSave";
const BFL = "/Game/Ash/Core/BFL_AshSettings.BFL_AshSettings";
const OPT = "/Game/Ash/UI/WBP_AshLumenOption.WBP_AshLumenOption";
const MENU = "/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_GraphicSettings.UI_GraphicSettings";
const GAMESTATE = "/Game/Ash/Core/BP_AshGameState.BP_AshGameState";
const SLOT = "AshSettings";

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
async function ensureFn(bp, name, params) {
  if ((await graphNames(bp)).includes(name)) return;
  const graph = await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
  for (const [pn, pt, dir] of params) {
    const input_param = dir !== "out";
    if (typeof pt === "string") await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param });
    else await call("add_object_function_param", { graph, param_name: pn, object_class: { refPath: pt.class }, input_param });
  }
}
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-LUMENOPT Funktion ${bp.split(".").pop()}.${name} geschrieben`);
}
const compile = async (bp, strict = true) => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: strict }); console.log(`ASH-LUMENOPT ${bp.split(".").pop()} kompiliert`); };
const copyProps = async (from, to, names) => {
  for (const n of names) {
    let v;
    try { v = await call("get_properties", { instance: from, properties: [n] }, OT); } catch (e) { console.log(`ASH-LUMENOPT ${n} nicht lesbar: ${e.message.slice(0, 120)}`); continue; }
    await call("set_properties", { instance: to, values: typeof v === "string" ? v : JSON.stringify(v) }, OT);
  }
};

// ---------- 1) Einstellungs-Spielstand ----------
if (!(await call("list_variables", { blueprint: { refPath: SAVE } })).includes("LumenOff"))
  await call("add_variable", { blueprint: { refPath: SAVE }, name: "LumenOff", type_name: "bool", container_type: null });
await compile(SAVE);

// ---------- 2) Funktionsbibliothek ----------
const SAVE_C = `${SAVE}_C`;
await writeFn(BFL, "LoadSettings", [["Settings", { class: SAVE_C }, "out"]], `(fn LoadSettings ()
  ; Gemerkte Einstellungen dieses Rechners (Slot "${SLOT}"); fehlt der Slot, ein neuer Satz mit Vorgaben (Lumen an).
  (if (SaveGame|DoesSaveGameExist :SlotName "${SLOT}" :UserIndex 0)
    (bind loaded (Utilities|Casting|CastToBP_AshSettingsSave :Object (SaveGame|LoadGamefromSlot :SlotName "${SLOT}" :UserIndex 0))
      (:then
        (return loaded))
      (:CastFailed)))
  (bind fresh (Utilities|Casting|CastToBP_AshSettingsSave :Object (SaveGame|CreateSaveGameObject :SaveGameClass "${SAVE_C}"))
    (:then
      (return fresh))
    (:CastFailed)))`);
await compile(BFL, false);
await writeFn(BFL, "IsLumenOn", [["bOn", "bool", "out"]], `(fn IsLumenOn ()
  (bind settings (CallFunction|LoadSettings))
  (return (not (Class|BPAshSettingsSave|GetLumenOff :self settings))))`);
await writeFn(BFL, "ApplyLumen", [["bOn", "bool"]], `(fn ApplyLumen (bOn)
  ; Lumen-Beleuchtung und -Spiegelungen erlauben oder sperren (wirkt sofort, auch auf DVS, das Lumen anfordert)
  (if bOn
    (Development|ExecuteConsoleCommand :Command "r.Lumen.DiffuseIndirect.Allow 1")
    (Development|ExecuteConsoleCommand :Command "r.Lumen.Reflections.Allow 1")
    (else
      (Development|ExecuteConsoleCommand :Command "r.Lumen.DiffuseIndirect.Allow 0")
      (Development|ExecuteConsoleCommand :Command "r.Lumen.Reflections.Allow 0"))))`);
await writeFn(BFL, "SetLumenOn", [["bOn", "bool"]], `(fn SetLumenOn (bOn)
  ; Menü: merken und sofort schalten
  (bind settings (CallFunction|LoadSettings))
  (Class|BPAshSettingsSave|SetLumenOff :self settings :LumenOff (not bOn))
  (SaveGame|SaveGametoSlot :SaveGameObject settings :SlotName "${SLOT}" :UserIndex 0)
  (CallFunction|ApplyLumen :bOn bOn))`);
await writeFn(BFL, "ApplySavedSettings", [], `(fn ApplySavedSettings ()
  ; Spielstart (BP_AshGameState.BeginPlay, jeder Rechner): nur ein gemerktes "aus" anwenden
  (if (not (CallFunction|IsLumenOn))
    (CallFunction|ApplyLumen :bOn false)))`);
await compile(BFL);

// ---------- 3) Menüzeile WBP_AshLumenOption ----------
const W = `${MENU}:WidgetTree`;
{
  const tree = await call("GetWidgets", { widgetBlueprint: { refPath: OPT } }, UMG);
  const find = n => tree.widgets.find(w => w.widgetName === n);
  const add = async (cls, name, parent) => find(name) ?? await call("AddWidget", { widgetBlueprint: { refPath: OPT }, widgetClass: { refPath: cls }, widgetDisplayName: name, parentWidget: parent }, UMG);
  const row = await add("/Script/UMG.Border", "Row", null);
  const line = await add("/Script/UMG.HorizontalBox", "Line", row.widget);
  const label = await add("/Script/UMG.TextBlock", "Label", line.widget);
  const combo = await add("/Script/UMG.ComboBoxString", "CbLumen", line.widget);
  await call("ToggleWidgetAsVariable", { widgetBlueprint: { refPath: OPT }, widget: combo.widget, bIsVariable: true }, UMG);
  await copyProps({ refPath: `${W}.Border_10` }, row.widget, ["brushColor", "padding", "background"]);
  await copyProps({ refPath: `${W}.TextBlock_10` }, label.widget, ["font", "colorAndOpacity"]);
  await call("set_properties", { instance: label.widget, values: JSON.stringify({ text: "Lumen-Beleuchtung" }) }, OT);
  await copyProps({ refPath: `${W}.CbVolumetricFog` }, combo.widget, ["widgetStyle", "itemStyle", "font", "foregroundColor", "bIsFocusable", "contentPadding", "maxListHeight"]);
  await copyProps({ refPath: `${W}.Border_10.BorderSlot_1` }, line.slot, ["padding"]);
  await copyProps({ refPath: `${W}.HorizontalBox_10.HorizontalBoxSlot_0` }, label.slot, ["size", "horizontalAlignment", "verticalAlignment", "padding"]);
  await copyProps({ refPath: `${W}.HorizontalBox_10.HorizontalBoxSlot_1` }, combo.slot, ["size", "horizontalAlignment", "verticalAlignment", "padding"]);
  await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: OPT } }, UMG);
  await call("set_properties", { instance: combo.widget, values: JSON.stringify({ defaultOptions: ["Aus", "An"] }) }, OT);
  await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: OPT } }, UMG);
}

// ---------- 4) Logik der Menüzeile ----------
// Das gebundene Ereignis OnSelectionChanged(CbLumen) legt nur BindToEventProperty an (die DSL kann es nicht erzeugen,
// aber ergänzen). "ComboBox|SetSelectedOption" gibt es für ComboBoxKey und ComboBoxString unter gleichem Namen; die DSL
// nimmt ComboBoxKey -> diesen einen Knoten von Hand mit declaring_class anlegen und verdrahten.
{
  const graph = { refPath: `${OPT}:EventGraph` };
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/K2Node_ComponentBoundEvent/.test(n.refPath)) await call("delete_node", { node: n });
  if (!(await call("find_nodes", { graph, title: "" })).length)
    await call("BindToEventProperty", { widgetBlueprint: { refPath: OPT }, eventName: "OnSelectionChanged", propertyName: "CbLumen", propertyClass: { refPath: "/Script/UMG.ComboBoxString" } }, UMG);
  await call("write_graph_dsl", { graph, code: `(event UserInterface|EventConstruct
  ; Anzeige = gemerkte Einstellung (Optionen "Aus"/"An" stehen fest im Widget)
  (bind on (Class|BFLAshSettings|IsLumenOn)))

(event OnSelectionChanged(CbLumen) (SelectedItem SelectionType)
  ; gilt sofort und wird gemerkt (ESRPG "Apply" nicht nötig); das Setzen beim Öffnen speichert nur denselben Wert
  (Class|BFLAshSettings|SetLumenOn :bOn (Utilities|String|EqualExactly(String) SelectedItem "An")))` });
  const infos = await call("get_node_infos", { nodes: await call("find_nodes", { graph, title: "" }) });
  const isOn = infos.find(n => /IsLumenOn$/.test(n.type_id)).node;
  const sel = await call("create_node", { graph, type_id: "Utilities|String|SelectString", pos: { x: 600, y: 200 } });
  const get = await call("create_node", { graph, type_id: "Variables|WBP_AshLumenOption|GetCbLumen", pos: { x: 600, y: 100 } });
  const set = await call("create_node", { graph, type_id: "ComboBox|SetSelectedOption", pos: { x: 900, y: 0 }, declaring_class: { refPath: "/Script/UMG.ComboBoxString" } });
  const [ii, si, gi, ti] = [await info(isOn), await info(sel), await info(get), await info(set)];
  await call("set_pin_value", { pin: pin(sel, "in", idx(si.input_pins, "A")), value: "An" });
  await call("set_pin_value", { pin: pin(sel, "in", idx(si.input_pins, "B")), value: "Aus" });
  const link = (a, ai, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });
  await link(isOn, ii, "then", set, ti, "execute");
  await link(isOn, ii, ii.output_pins.find(p => /bOn/i.test(p.name)).name, sel, si, "bPickA");
  await link(sel, si, "ReturnValue", set, ti, "Option");
  await link(get, gi, gi.output_pins[0].name, set, ti, "self");
  await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: OPT } }, UMG);
  console.log("ASH-LUMENOPT WBP_AshLumenOption:", await call("read_graph_dsl", { graph }));
}

// ---------- 5) Zeile ins ESRPG-Grafikmenü ----------
{
  const tree = await call("GetWidgets", { widgetBlueprint: { refPath: MENU } }, UMG);
  if (!tree.widgets.find(w => w.widgetName === "AshLumenOption")) {
    const r = await call("AddWidget", { widgetBlueprint: { refPath: MENU }, widgetClass: { refPath: `${OPT}_C` }, widgetDisplayName: "AshLumenOption", parentWidget: { refPath: `${W}.VerticalBox_1` }, childIndex: -1 }, UMG);
    await copyProps({ refPath: `${W}.VerticalBox_1.VerticalBoxSlot_0` }, r.slot, ["padding", "size", "horizontalAlignment", "verticalAlignment"]);
    console.log("ASH-LUMENOPT Zeile im Grafikmenü eingefügt");
  }
  await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: MENU } }, UMG);
}

// ---------- 6) Spielstart: gemerkte Einstellung anwenden ----------
// Eigene Funktion ApplyLocalSettings (die BFL-Knoten kennt der Knoten-Katalog anderer Blueprints nicht, die DSL schon);
// der Ereignis-Graph wird nie per DSL neu geschrieben -> Aufruf hinter SpawnWeatherManager anhängen.
await writeFn(GAMESTATE, "ApplyLocalSettings", [], `(fn ApplyLocalSettings ()
  ; jeder Rechner (Host und Mitspieler): Grafik-Einstellungen aus dem Slot "${SLOT}"
  (Class|BFLAshSettings|ApplySavedSettings))`);
await compile(GAMESTATE, false);
{
  const graph = { refPath: `${GAMESTATE}:EventGraph` };
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
  const infos = await call("get_node_infos", { nodes: await call("find_nodes", { graph, title: "" }) });
  if (!infos.some(n => /ApplyLocalSettings$/.test(n.type_id))) {
    const spawn = infos.find(n => /SpawnWeatherManager$/.test(n.type_id));
    const fn = await call("create_node", { graph, type_id: "CallFunction|ApplyLocalSettings", pos: { x: 900, y: 0 } });
    const [fi] = await call("get_node_infos", { nodes: [fn] });
    await call("connect_pins", { output_pin: pin(spawn.node, "out", idx(spawn.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    console.log("ASH-LUMENOPT BP_AshGameState: BeginPlay -> SpawnWeatherManager -> ApplyLocalSettings");
  }
  await compile(GAMESTATE, false);
  console.log(await call("read_graph_dsl", { graph }));
}
