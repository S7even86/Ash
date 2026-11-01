// Stall-Fenster (S7even 1.11.): Tierbestand und Weidefläche in einem eigenen Feld mittig über den Fenstern. Anlegen und Speichern: Tools/add_stall_info.py
// AC_AshZucht.InfoBauen schreibt auf dem Server den Text, der Bestandteil „Huhn“ trägt ihn (repliziert); das Fenster liest ihn alle 0,5 s.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_stall_info.mjs   (Editor offen, kein Play)
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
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
const ZU = "/Game/Ash/Systems/Farming/AC_AshZucht.AC_AshZucht";
const W = "/Game/Ash/UI/WBP_AshStallContainer.WBP_AshStallContainer";
const D = n => `(Variables|Default|Get${n})`;
const INT = x => `(Utilities|String|ToString(Integer) ${x})`;
const APP = (...t) => t.reduceRight((b, a) => `(Utilities|String|Append ${a} ${b})`);
const graphs = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
async function fn(bp, name, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphs(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
  await call("write_graph_dsl", { graph, code });
}
const have = await call("list_variables", { blueprint: { refPath: ZU } });
for (const v of ["InfoText", "InfoWeide", "InfoTmp"]) if (!have.includes(v)) await call("add_variable", { blueprint: { refPath: ZU }, name: v, type_name: "string", container_type: null });
await call("set_variable_replication", { blueprint: { refPath: ZU }, variable_name: "InfoText", replication: "Replicated" });
if (!have.includes("InfoWarnung")) await call("add_variable", { blueprint: { refPath: ZU }, name: "InfoWarnung", type_name: "string", container_type: null });
if (!have.includes("InfoAnteil")) await call("add_variable", { blueprint: { refPath: ZU }, name: "InfoAnteil", type_name: "float", container_type: null });
for (const v of ["InfoWeide", "InfoWarnung", "InfoAnteil"]) await call("set_variable_replication", { blueprint: { refPath: ZU }, variable_name: v, replication: "Replicated" });

const NL = `"\n"`;
const ART = n => `(== ${D("Art")} (Utilities|Name|MakeLiteralName "${n}"))`;
if (!(await graphs(ZU)).includes("InfoZeile")) {
  const graph = await call("add_function_graph", { blueprint: { refPath: ZU }, graph_name: "InfoZeile" });
  await call("add_function_param", { graph, param_name: "S", param_type: "string", input_param: false });
}
await fn(ZU, "InfoZeile", `(fn InfoZeile ()
  ; eine Zeile Bestand dieser Art, leer ohne Tiere
  (if (<= (+ (+ ${D("Females")} ${D("Males")}) ${D("Young")}) 0)
    (return ""))
  (return ${APP(`(select ${ART("Huhn")} "Hühner" (select ${ART("Schwein")} "Schweine" (select ${ART("Rind")} "Rinder" (select ${ART("Schaf")} "Schafe" "Ziegen"))))`, '": "', INT(D("Females")), '" Weibchen, "', INT(D("Males")), '" Männchen, "', INT(D("Young")), '" Jungtiere"', NL)}))`);
await fn(ZU, "InfoBauen", `(fn InfoBauen ()
  ; läuft auf dem Server im Bestandteil „Huhn“, nach PlatzFrei (Gesamt und Belegt sind aktuell)
  (Variables|Default|SetInfoTmp "")
  (for k (Actor|GetComponentsByClass :self (Components|GetOwner) :ComponentClass "${ZU}_C")
    (Utilities|Casting|CastToAC_AshZucht :Object k
      (:then
        (bind z (Utilities|Casting|CastToAC_AshZucht :Object k))
        (bind zeile (CallFunction|InfoZeile :self z))
        (Variables|Default|SetInfoTmp (Utilities|String|Append ${D("InfoTmp")} zeile)))
      (:CastFailed)))
  (Variables|Default|SetInfoText (select (Utilities|String|IsEmpty ${D("InfoTmp")}) "Noch keine Tiere" (Utilities|String|TrimTrailing ${D("InfoTmp")})))
  (Variables|Default|SetInfoWeide ${APP('"Weidefläche: "', INT(`(Math|Float|Round ${D("Gesamt")})`), '" m², belegt "', INT(`(Math|Float|Round ${D("Belegt")})`), '" m²"')})
  (Variables|Default|SetInfoAnteil (Math|Float|SafeDivide ${D("Belegt")} ${D("Gesamt")}))
  (Variables|Default|SetInfoWarnung (select (not ${D("Geschlossen")}) "Gehege offen" (select (<= (Utilities|Array|Length ${D("Troege")}) 0) "Kein Trog im Gehege" (select (and (> ${D("Gesamt")} 0.0) (>= ${D("Belegt")} ${D("Gesamt")})) "Weide voll" "")))))`);
// vorhandene Anzeige unverändert, am Ende InfoBauen
await fn(ZU, "Anzeige", `(fn Anzeige ()
  (if (== (Variables|Default|GetArt) (Utilities|Name|MakeLiteralName "Huhn"))
    (CallFunction|PlatzFrei)
    (bind _astext_render_component (Utilities|Casting|CastToTextRenderComponent (Actor|GetComponentByClass (Components|GetOwner) "/Script/Engine.TextRenderComponent")))
    (Rendering|Components|TextRender|SetText _astext_render_component (Utilities|Text|ToText(String) (select (not (Variables|Default|GetGeschlossen)) "Gehege offen" (select (<= (Utilities|Array|Length (Variables|Default|GetTroege)) 0) "Kein Trog im Gehege" (Utilities|String|Append "Platz belegt: " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Variables|Default|GetBelegt))) (Utilities|String|Append " von " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round (Variables|Default|GetGesamt))) " m²"))))))))
    (CallFunction|InfoBauen)))`);
await call("compile_blueprint", { blueprint: { refPath: ZU }, warnings_as_errors: true });

const UMG = "UMGToolSet.UMGToolSet", OT = "editor_toolset.toolsets.object.ObjectTools";
const INFO = "/Game/Ash/UI/WBP_AshStallInfo.WBP_AshStallInfo";
const UI = async () => (await call("GetWidgets", { widgetBlueprint: { refPath: INFO } }, UMG)).widgets;
const alt = (await UI()).find(w => w.widgetName === "Zeile");
if (alt && alt.parent?.refPath?.endsWith(".Feld")) await call("RemoveWidget", { widgetBlueprint: { refPath: INFO }, widget: alt.widget }, UMG);   // alte Fassung: Text direkt im Rahmen
for (const [cls, name, eltern] of [["Border", "Feld"], ["VerticalBox", "Spalte", "Feld"], ["TextBlock", "Kopf", "Spalte"], ["SizeBox", "LinieBox", "Spalte"], ["Image", "Linie", "LinieBox"], ["TextBlock", "Zeile", "Spalte"], ["TextBlock", "Weide", "Spalte"], ["SizeBox", "BalkenBox", "Spalte"], ["ProgressBar", "Balken", "BalkenBox"], ["TextBlock", "Warnung", "Spalte"]]) {
  if (!(await UI()).some(w => w.widgetName === name)) await call("AddWidget", { widgetBlueprint: { refPath: INFO }, widgetClass: { refPath: `/Script/UMG.${cls}` }, widgetDisplayName: name, ...(eltern ? { parentWidget: { refPath: `${INFO}:WidgetTree.${eltern}` } } : {}) }, UMG);
  if (["Feld", "Kopf", "Linie", "Zeile", "Weide", "Balken", "Warnung"].includes(name)) await call("ToggleWidgetAsVariable", { widgetBlueprint: { refPath: INFO }, widget: { refPath: `${INFO}:WidgetTree.${name}` }, bIsVariable: true }, UMG);
}
const prop = (n, values) => call("set_properties", { instance: { refPath: `${INFO}:WidgetTree.${n}` }, values: JSON.stringify(values) }, OT);
await prop("Feld", { brushColor: { r: 1, g: 1, b: 1, a: 1 }, padding: { left: 40, top: 20, right: 40, bottom: 22 }, visibility: "HitTestInvisible" });
await prop("LinieBox", { heightOverride: 1, bOverride_HeightOverride: true });
await prop("BalkenBox", { heightOverride: 8, bOverride_HeightOverride: true });
for (const n of ["Kopf", "Zeile", "Weide", "Warnung"]) await prop(n, { justification: "Center" });
const SLOT = async (n, oben, unten) => call("set_properties", { instance: (await UI()).find(w => w.widgetName === n).slot, values: JSON.stringify({ padding: { left: 0, top: oben, right: 0, bottom: unten } }) }, OT);
await SLOT("LinieBox", 8, 12); await SLOT("Weide", 12, 0); await SLOT("BalkenBox", 8, 0); await SLOT("Warnung", 12, 0);
const STYLE_FIELDS = ["Text", "TextDim", "Gold", "Health", "Stamina", "Hunger", "Thirst", "Warmth", "Cold", "XP", "GoodQuality", "Red", "Box", "Window", "WindowOpaque", "Tooltip", "Line", "LineSoft", "BuildWood", "BuildStone", "BaseFontPx", "MinFontPx", "EsrpgFrameTextures", "Brushes", "BrushMarginPx"];
for (const n of await call("find_nodes", { graph: { refPath: `${INFO}:EventGraph` }, title: "" })) await call("delete_node", { node: n });
await call("compile_blueprint", { blueprint: { refPath: INFO }, warnings_as_errors: false });
await call("write_graph_dsl", { graph: { refPath: `${INFO}:EventGraph` }, code: `(event UserInterface|EventConstruct
  ; Stil wie die übrigen Fenster: Kasten Window, goldener Titel, feine Linie
  (bind style (Class|BFLAshUI|GetStyle))
  (bind (${STYLE_FIELDS.map(f => "s" + f).join(" ")}) (Utilities|Struct|BreakSAshUiStyle style))
  (Appearance|SetBrush :self (Variables|WBP_AshStallInfo|GetFeld) :InBrush (Class|BFLAshUI|GetBrush :Name "Window"))
  (Class|Image|SetColorandOpacity :self (Variables|WBP_AshStallInfo|GetLinie) :ColorAndOpacity sLineSoft)
  (Class|BFLAshUI|StyleText :Text (Variables|WBP_AshStallInfo|GetKopf) :Role "NewEnumerator0" :SizePx 24.0 :Color sGold)
  (Widget|SetText(Text) :self (Variables|WBP_AshStallInfo|GetKopf) :InText (Utilities|Text|ToText(String) "Tierbestand"))
  (Class|BFLAshUI|StyleText :Text (Variables|WBP_AshStallInfo|GetZeile) :Role "NewEnumerator1" :SizePx 19.0 :Color sText)
  (Class|BFLAshUI|StyleText :Text (Variables|WBP_AshStallInfo|GetWeide) :Role "NewEnumerator1" :SizePx 17.0 :Color sTextDim)
  (Class|BFLAshUI|StyleText :Text (Variables|WBP_AshStallInfo|GetWarnung) :Role "NewEnumerator2" :SizePx 18.0 :Color sRed)
  (Class|ProgressBar|SetFillColorandOpacity :self (Variables|WBP_AshStallInfo|GetBalken) :FillColorAndOpacity sGold)
  (Class|ProgressBar|SetStyle :self (Variables|WBP_AshStallInfo|GetBalken) :WidgetStyle (Utilities|Struct|MakeProgressBarStyle :BackgroundImage (Class|BFLAshUI|GetBrush :Name "BarBack") :FillImage (Class|BFLAshUI|GetBrush :Name "BarFill") :MarqueeImage (Class|BFLAshUI|GetBrush :Name "BarFill"))))` });
await call("compile_blueprint", { blueprint: { refPath: INFO }, warnings_as_errors: true });
const wv = await call("list_variables", { blueprint: { refPath: W } });
if (!wv.includes("InfoFenster")) await call("add_object_variable", { blueprint: { refPath: W }, name: "InfoFenster", object_class: { refPath: `${INFO}_C` }, container_type: null });
for (const v of ["InfoZeile", "InfoWeide", "InfoWarnung"]) if (!wv.includes(v)) await call("add_object_variable", { blueprint: { refPath: W }, name: v, object_class: { refPath: "/Script/UMG.TextBlock" }, container_type: null });
if (!wv.includes("InfoBalken")) await call("add_object_variable", { blueprint: { refPath: W }, name: "InfoBalken", object_class: { refPath: "/Script/UMG.ProgressBar" }, container_type: null });
for (const n of await call("find_nodes", { graph: { refPath: `${W}:EventGraph` }, title: "" })) await call("delete_node", { node: n });   // Graph gehört nur diesem Fenster
if (!wv.includes("Sichtbar")) await call("add_variable", { blueprint: { refPath: W }, name: "Sichtbar", type_name: "bool", container_type: null });
if (!wv.includes("Weiter")) await call("add_object_variable", { blueprint: { refPath: W }, name: "Weiter", object_class: { refPath: "/Script/UMG.Widget" }, container_type: null });
await fn(W, "FeldSchalten", `(fn FeldSchalten ()
  ; das HUD blendet das Fenster beim Schließen nur aus: sichtbar nur, solange alle Eltern sichtbar sind
  (Variables|Default|SetSichtbar (Widget|IsVisible :self self))
  (Variables|Default|SetWeiter (Widget|GetParent :self self))
  (for i (range 32)
    (Utilities|IsValid ${D("Weiter")}
      (:"Is Valid"
        (Variables|Default|SetSichtbar (and ${D("Sichtbar")} (Widget|IsVisible :self ${D("Weiter")})))
        (Variables|Default|SetWeiter (Widget|GetParent :self ${D("Weiter")})))
      (:"Is Not Valid")))
  (if ${D("Sichtbar")}
    (Widget|SetVisibility :self ${D("InfoFenster")} :InVisibility "HitTestInvisible")
    (else
      (Widget|SetVisibility :self ${D("InfoFenster")} :InVisibility "Collapsed"))))`);
if (!(await graphs(W)).includes("WarnungZeigen")) {
  const graph = await call("add_function_graph", { blueprint: { refPath: W }, graph_name: "WarnungZeigen" });
  await call("add_function_param", { graph, param_name: "Text", param_type: "string", input_param: true });
}
await fn(W, "WarnungZeigen", `(fn WarnungZeigen (Text)
  (Widget|SetText(Text) :self ${D("InfoWarnung")} :InText (Utilities|Text|ToText(String) Text))
  (if (Utilities|String|IsEmpty Text)
    (Widget|SetVisibility :self ${D("InfoWarnung")} :InVisibility "Collapsed")
    (else
      (Widget|SetVisibility :self ${D("InfoWarnung")} :InVisibility "HitTestInvisible"))))`);
await fn(W, "InfoLesen", `(fn InfoLesen ()
  (CallFunction|FeldSchalten)
  (Utilities|IsValid (Variables|State|GetContainerComponent)
    (:"Is Valid"
      (for k (Actor|GetComponentsByClass :self (Components|GetOwner :self (Variables|State|GetContainerComponent)) :ComponentClass "${ZU}_C")
        (Utilities|Casting|CastToAC_AshZucht :Object k
          (:then
            (bind z (Utilities|Casting|CastToAC_AshZucht :Object k))
            (if (== (Class|ACAshZucht|GetArt :self z) (Utilities|Name|MakeLiteralName "Huhn"))
              (Widget|SetText(Text) :self ${D("InfoZeile")} :InText (Utilities|Text|ToText(String) (Class|ACAshZucht|GetInfoText :self z)))
              (Widget|SetText(Text) :self ${D("InfoWeide")} :InText (Utilities|Text|ToText(String) (Class|ACAshZucht|GetInfoWeide :self z)))
              (Class|ProgressBar|SetPercent :self ${D("InfoBalken")} :Percent (Class|ACAshZucht|GetInfoAnteil :self z))
              (CallFunction|WarnungZeigen :Text (Class|ACAshZucht|GetInfoWarnung :self z))))
          (:CastFailed))))
    (:"Is Not Valid")))`);
await fn(W, "TitelSetzen", `(fn TitelSetzen ()
  ; Titel der Vorlage sagt „Fringe“. Wurzel SizeBox > Border > VerticalBox > erste Zeile > erstes Feld
  (bind p1 (Utilities|Casting|CastToPanelWidget :Object (Class|BFLAshUI|FindRoot :Widget (Variables|UI_Container_Fringe|GetItemSlotsBox)))
    (:then
      (bind p2 (Utilities|Casting|CastToPanelWidget :Object (Widget|Panel|GetChildAt :self p1 :Index 0))
        (:then
          (bind vb (Utilities|Casting|CastToPanelWidget :Object (Widget|Panel|GetChildAt :self p2 :Index 0))
            (:then
              (bind kopf (Utilities|Casting|CastToPanelWidget :Object (Widget|Panel|GetChildAt :self vb :Index 0))
                (:then
                  (bind titel (Utilities|Casting|CastToTextBlock :Object (Widget|Panel|GetChildAt :self kopf :Index 0))
                    (:then
                      (Widget|SetText(Text) :self titel :InText (Utilities|Text|ToText(String) "Stall")))
                    (:CastFailed)))
                (:CastFailed)))
            (:CastFailed)))
        (:CastFailed)))
    (:CastFailed)))`);
await call("write_graph_dsl", { graph: { refPath: `${W}:EventGraph` }, code: `(event UserInterface|EventConstruct
  ; eigenes Feld mittig über den Fenstern (S7even 1.11.), geht mit dem Stall-Fenster auf und zu
  (bind w (UserInterface|CreateWidget :Class "${INFO}_C" :OwningPlayer (Widget|GetOwningPlayer)))
  (Variables|Default|SetInfoFenster w)
  (Variables|Default|SetInfoZeile (Class|WBPAshStallInfo|GetZeile :self w))
  (Variables|Default|SetInfoWeide (Class|WBPAshStallInfo|GetWeide :self w))
  (Variables|Default|SetInfoBalken (Class|WBPAshStallInfo|GetBalken :self w))
  (Variables|Default|SetInfoWarnung (Class|WBPAshStallInfo|GetWarnung :self w))
  (UserInterface|Viewport|SetAnchorsinViewport :self w :Anchors (Utilities|Struct|MakeAnchors :Minimum (Math|Vector2D|MakeVector2D :X 0.5 :Y 0.3) :Maximum (Math|Vector2D|MakeVector2D :X 0.5 :Y 0.3)))
  (UserInterface|Viewport|SetAlignmentinViewport :self w :Alignment (Math|Vector2D|MakeVector2D :X 0.5 :Y 0.5))
  (UserInterface|Viewport|AddtoViewport :self w :ZOrder 5)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "InfoLesen" :Time 0.5 :bLooping true)
  (CallFunction|InfoLesen)
  (CallFunction|TitelSetzen))
(event UserInterface|EventDestruct
  (Utilities|IsValid (Variables|Default|GetInfoFenster)
    (:"Is Valid" (Widget|RemovefromParent :self (Variables|Default|GetInfoFenster)))
    (:"Is Not Valid")))` });
await call("compile_blueprint", { blueprint: { refPath: W }, warnings_as_errors: true });
console.log("ASH-STALLINFO Logik geschrieben");
