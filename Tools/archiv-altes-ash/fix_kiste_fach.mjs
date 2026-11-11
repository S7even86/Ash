// Kisten-Fenster leer nach Mörser-Kindern (S7even 02.11.): Diese Stationen nutzen dasselbe Fach UI_LootContainer wie die Kisten. LayoutCrafting hängt es in den
// Stationskasten, und ESRPG OpenContainer verwendet ein Fach gleicher Klasse weiter, ohne es umzuhängen: Die Kiste füllte das Fach im versteckten Kasten.
// LootHome ersetzt es im Fenster Beute durch ein neues Fach am ESRPG-Platz (neu, weil FitStation die Titelzeile und die feste Höhe des alten Fachs entfernt hat).
// Steht auch in add_windows.mjs. Wiederholbar. Aufruf: node Tools/fix_kiste_fach.mjs   (Editor offen, kein Play, danach WBP_AshHUD speichern)
import { execFileSync } from "node:child_process";
const T = "editor_toolset.toolsets.blueprint.BlueprintTools";
const env = { ...process.env, MSYS_NO_PATHCONV: "1", MCP_MAX: "400000" };
const call = (tool, args) => {
  const o = JSON.parse(execFileSync("node", ["G:/Game/Tools/mcp_call.mjs", T, tool, JSON.stringify(args)], { env, encoding: "utf8", maxBuffer: 1e8 }));
  if (o.isError) throw new Error(`${tool}: ${o.content[0].text}`);
  return JSON.parse(o.content[0].text).returnValue;
};
const W = "/Game/Ash/UI/WBP_AshHUD.WBP_AshHUD";
const schreibe = (name, code) => {
  const graph = { refPath: `${W}:${name}` };
  for (const n of call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) call("delete_node", { node: n });
  call("write_graph_dsl", { graph, code });
};
if (!call("list_graphs", { blueprint: { refPath: W } }).some(g => g.refPath.endsWith(":LootHome"))) call("add_function_graph", { blueprint: { refPath: W }, graph_name: "LootHome" });
schreibe("LootHome", `(fn LootHome ()
  ; Fenster Beute: Hängt das Fach der Kiste noch im Stationskasten (Mörser-Kinder nutzen dieselbe Klasse), neues Fach am ESRPG-Platz
  (bind alt (Utilities|Casting|CastToUI_LootContainer :Object (Variables|State|GetLootContainerWidget))
    (:then
      (if (and (and (Variables|State|GetContainerIsOpen) (not (Variables|State|GetCraftingIsOpen))) (Utilities|Operators|NotEqual(!=) (Widget|GetParent :self alt) (Variables|UI_HUD|GetLootContainerWidgetBox)))
        (bind fach (Class|UILootContainer|GetContainerComponent :self alt))
        (Widget|RemovefromParent :self alt)
        (bind neu (UserInterface|CreateWidget :Class (Utilities|GetClass alt) :OwningPlayer (Widget|GetOwningPlayer)))
        (Variables|State|SetLootContainerWidget neu)
        (Widget|Panel|AddChild :self (Variables|UI_HUD|GetLootContainerWidgetBox) :Content neu)
        (Interfaces|BPIUIContainer|InitContainerWidgetBPI(Message) :self neu :Container fach)
        (CallFunction|ContainerTitleOf)))
    (:CastFailed)))`);
const inv = "(Variables|UI_HUD|GetInventoryContainer)";
schreibe("InvHome", `(fn InvHome ()
  (bind inv ${inv})
  (if (Utilities|Operators|NotEqual(!=) (Widget|GetParent :self inv) (Variables|Default|GetHudCanvas))
    (Widget|RemovefromParent :self inv)
    (bind s (CanvasPanel|AddChildtoCanvas :self (Variables|Default|GetHudCanvas) :Content inv))
    (Layout|CanvasSlot|SetLayout :self s :InLayoutData (Variables|Default|GetInvLayout))
    (Layout|CanvasSlot|SetZOrder :self s :InZOrder (Variables|Default|GetInvZ))
    (CallFunction|SetSlotColumns :Box (Class|UIInventory|GetItemSlotsBox :self inv) :Columns 6)
    (Widget|SetVisibility :self (Widget|GetParent :self (Class|UIInventory|GetCoinsText :self inv)) :InVisibility "SelfHitTestInvisible")
    (Widget|SetVisibility :self (Widget|GetParent :self (Class|UIInventory|GetWeightText :self inv)) :InVisibility "SelfHitTestInvisible")
    (CallFunction|UnfitInventory))
  (CallFunction|LootHome))`);
call("compile_blueprint", { blueprint: { refPath: W }, warnings_as_errors: false });
console.log("ASH-KISTEFACH LootHome:\n" + call("read_graph_dsl", { graph: { refPath: `${W}:LootHome` } }));
console.log("ASH-KISTEFACH InvHome:\n" + call("read_graph_dsl", { graph: { refPath: `${W}:InvHome` } }));
