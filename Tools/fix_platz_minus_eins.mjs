// Warnungen beim Play-Start und bei jedem Wegstecken (01.11., Liste Bugs): Platz −1 heißt „nichts in der Hand“ (esrpg-changes 12.10.), ESRPG liest die Liste
// damit trotzdem. Beide Funktionen fragen jetzt vorher IsValidIndex, die Folgen bleiben gleich:
//   UI_HUD.HotbarSlotSelected: ungültig -> SelectedHotbarSlot leer (wie bisher, nur ohne Lesen außerhalb der Liste)
//   BP_HotbarComponent.SelectHotbarSlot: ungültig -> OnSelectedItemChanged mit leerem Gegenstand (wie bisher)
//   BP_HotbarComponent.GetSelectedItem: ungültig -> Item bleibt leer, ohne GetItem
//   UI_HUD.BlockHotbarSlot: ungültig -> nichts (wie bisher, IsValid fing es ab, nur ohne Lesen außerhalb der Liste)
// BP_ContainerComponent.GetItem bleibt unverändert.
// Wiederholbar. Aufruf: node Tools/fix_platz_minus_eins.mjs   (Editor offen, kein Play, Oberfläche Englisch; speichert nicht, das macht der Aufrufer gezielt)
import { execFileSync } from "node:child_process";
const T = "editor_toolset.toolsets.blueprint.BlueprintTools";
const env = { ...process.env, MSYS_NO_PATHCONV: "1", MCP_MAX: "400000" };
const call = (tool, args) => {
  const o = JSON.parse(execFileSync("node", ["G:/Game/Tools/mcp_call.mjs", T, tool, JSON.stringify(args)], { env, encoding: "utf8", maxBuffer: 1e8 }));
  if (o.isError) throw new Error(`${tool}: ${o.content[0].text}`);
  return JSON.parse(o.content[0].text).returnValue;
};
const info = n => call("get_node_infos", { nodes: [n] })[0];
const alle = graph => call("find_nodes", { graph, title: "" }).map(n => [n, info(n)]);
const aus = (n, i, name) => ({ direction: "EGPD_Output", index_id: i.output_pins.findIndex(p => p.name === name), node: n });
const ein = (n, i, name) => ({ direction: "EGPD_Input", index_id: i.input_pins.findIndex(p => p.name === name), node: n });
const neu = (graph, type_id, x, y) => { const n = call("create_node", { graph, type_id, pos: { x, y } }); return [n, info(n)]; };
const name = i => (i.type_id ?? "").split("|").pop();
const finde = (k, t) => k.find(([, i]) => name(i) === t);

// gemeinsam: IsValidIndex(Liste, Platz) + Weiche vor dem Lese-Knoten
function weiche(graph, listeN, listeI, listePin, entry, ei, platzPin, x, y) {
  const [iv, ivi] = neu(graph, "Utilities|Array|IsValidIndex", x, y + 160);
  const [br, bri] = neu(graph, "Utilities|FlowControl|Branch", x + 260, y);
  call("connect_pins", { output_pin: aus(listeN, listeI, listePin), input_pin: { direction: "EGPD_Input", index_id: 0, node: iv } });
  const iv2 = info(iv);
  call("connect_pins", { output_pin: aus(entry, ei, platzPin), input_pin: ein(iv, iv2, "IndexToTest") });
  call("connect_pins", { output_pin: aus(iv, info(iv), "ReturnValue"), input_pin: ein(br, bri, "Condition") });
  return [br, info(br)];
}

{
  const BP = "/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/UI_HUD.UI_HUD";
  const graph = { refPath: `${BP}:HotbarSlotSelected` };
  const k = alle(graph);
  if (k.some(([, i]) => name(i) === "IsValidIndex")) console.log("ASH-PLATZ UI_HUD schon abgesichert");
  else {
    const [entry, ei] = k.find(([n]) => /FunctionEntry/.test(n.refPath));
    const [setz, si] = finde(k, "SetSelectedHotbarSlot");
    const [liste, li] = finde(k, "GetItemSlots");
    const vorher = si.input_pins.find(p => p.name === "execute").connected_pins;
    const [br, bri] = weiche(graph, liste, li, "ItemSlots", entry, ei, "HotbarSlot", 700, 500);
    for (const v of vorher) {
      call("break_pins", { output_pin: v, input_pin: ein(setz, si, "execute") });
      call("connect_pins", { output_pin: v, input_pin: ein(br, bri, "execute") });
    }
    call("connect_pins", { output_pin: aus(br, bri, "then"), input_pin: ein(setz, si, "execute") });
    const [leer, lei] = neu(graph, "Variables|State|SetSelectedHotbarSlot", 1000, 760);
    call("connect_pins", { output_pin: aus(br, bri, "else"), input_pin: ein(leer, lei, "execute") });
    call("compile_blueprint", { blueprint: { refPath: BP }, warnings_as_errors: false });
    console.log("ASH-PLATZ UI_HUD.HotbarSlotSelected abgesichert");
  }
}
{
  const BP = "/Game/EasySurvivalRPG/Blueprints/Components/BP_HotbarComponent.BP_HotbarComponent";
  const graph = { refPath: `${BP}:SelectHotbarSlot` };
  const k = alle(graph);
  if (k.some(([, i]) => name(i) === "IsValidIndex")) console.log("ASH-PLATZ BP_HotbarComponent schon abgesichert");
  else {
    const [entry, ei] = k.find(([n]) => /FunctionEntry/.test(n.refPath));
    const [setz, si] = finde(k, "SetSelectedItemSlot");
    const [ruf, ri] = finde(k, "CallOnSelectedItemChanged");
    const [liste, li] = finde(k, "GetItems");
    const [br, bri] = weiche(graph, liste, li, "Items", entry, ei, "Slot", 500, 400);
    call("break_pins", { output_pin: aus(setz, si, "then"), input_pin: ein(ruf, ri, "execute") });
    call("connect_pins", { output_pin: aus(setz, si, "then"), input_pin: ein(br, bri, "execute") });
    call("connect_pins", { output_pin: aus(br, bri, "then"), input_pin: ein(ruf, ri, "execute") });
    const [leer, lei] = neu(graph, "Bindings|CallOnSelectedItemChanged", 1000, 620);
    call("connect_pins", { output_pin: aus(br, bri, "else"), input_pin: ein(leer, lei, "execute") });
    call("connect_pins", { output_pin: aus(setz, si, "Output_Get"), input_pin: ein(leer, lei, "Slot") });
    call("compile_blueprint", { blueprint: { refPath: BP }, warnings_as_errors: false });
    console.log("ASH-PLATZ BP_HotbarComponent.SelectHotbarSlot abgesichert");
  }
}
{
  const BP = "/Game/EasySurvivalRPG/Blueprints/Components/BP_HotbarComponent.BP_HotbarComponent";
  const graph = { refPath: `${BP}:GetSelectedItem` };
  const k = alle(graph);
  if (k.some(([, i]) => name(i) === "IsValidIndex")) console.log("ASH-PLATZ GetSelectedItem schon abgesichert");
  else {
    const [entry, ei] = k.find(([n]) => /FunctionEntry/.test(n.refPath));
    const [ret, ri] = k.find(([n]) => /FunctionResult/.test(n.refPath));
    const [platz, pi] = finde(k, "GetSelectedItemSlot");
    // Items ist geerbt, die Kategorie steht nicht im Knoten: bekannte Schreibweisen durchgehen
    const art = ["Variables|Items|GetItems", "Variables|Container|GetItems", "Variables|Default|GetItems", "Variables|State|GetItems", "Variables|BP_ContainerComponent|GetItems"]
      .find(t => { try { call("delete_node", { node: call("create_node", { graph, type_id: t, pos: { x: 200, y: 500 } }) }); return true; } catch { return false; } });
    if (!art) throw new Error("Lese-Knoten für Items nicht gefunden");
    const [liste, li] = neu(graph, art, 200, 500);
    const [br, bri] = weiche(graph, liste, li, "Items", platz, pi, "SelectedItemSlot", 300, 300);
    // else bleibt offen: ohne Rückgabe-Pfad bleibt Item leer (eine zweite Rückgabe lässt sich per create_node nicht anlegen)
    call("break_pins", { output_pin: aus(entry, ei, "then"), input_pin: ein(ret, ri, "execute") });
    call("connect_pins", { output_pin: aus(entry, ei, "then"), input_pin: ein(br, bri, "execute") });
    call("connect_pins", { output_pin: aus(br, bri, "then"), input_pin: ein(ret, ri, "execute") });
    call("compile_blueprint", { blueprint: { refPath: BP }, warnings_as_errors: false });
    console.log("ASH-PLATZ BP_HotbarComponent.GetSelectedItem abgesichert");
  }
}
{
  const BP = "/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/UI_HUD.UI_HUD";
  const graph = { refPath: `${BP}:BlockHotbarSlot` };
  const k = alle(graph);
  if (k.some(([, i]) => name(i) === "IsValidIndex")) console.log("ASH-PLATZ BlockHotbarSlot schon abgesichert");
  else {
    const [entry, ei] = k.find(([n]) => /FunctionEntry/.test(n.refPath));
    const [pruef, pri] = finde(k, "IsValid");
    const [liste, li] = finde(k, "GetItemSlots");
    const [br, bri] = weiche(graph, liste, li, "ItemSlots", entry, ei, "HotbarSlot", 300, 500);
    call("break_pins", { output_pin: aus(entry, ei, "then"), input_pin: ein(pruef, pri, "exec") });
    call("connect_pins", { output_pin: aus(entry, ei, "then"), input_pin: ein(br, bri, "execute") });
    call("connect_pins", { output_pin: aus(br, bri, "then"), input_pin: ein(pruef, pri, "exec") });
    call("compile_blueprint", { blueprint: { refPath: BP }, warnings_as_errors: false });
    console.log("ASH-PLATZ UI_HUD.BlockHotbarSlot abgesichert");
  }
}
