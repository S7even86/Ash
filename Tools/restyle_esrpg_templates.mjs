// ESRPG-Vorlagen fest in Ash-Optik (10.10.2026, Nachtest Block 6): Tooltips blitzten kurz in ESRPG-Optik auf (der HUD-Sweep färbt
// erst bis zu 0,25 s später um), Ja/Nein-Rückfrage, Ladebildschirm und Spielstand-Listen blieben ganz alt (Pause/Menü/Laden: kein
// Sweep). Statt zur Laufzeit stellt dieses Skript die Vorlagen selbst um – dieselben Regeln wie BFL_AshUI.Restyle (add_ui_style.mjs):
//   Text: ESRPG-Schrift -> Ash-Rolle (ab 24 px oder Versalien Oswald, „Bold“ Source Sans 600, sonst Source Sans 400), Größe bleibt
//         (mindestens 15), Farbe nur bei UseColor_Specified (Weiß -> Text, Grau -> TextDim, ESRPG-Orange -> Gold), Schatten (0,1) schwarz.
//   Border/Image mit ESRPG-Rahmen-Textur -> Ash-Pinsel Window; Knöpfe -> Btn/BtnHover/BtnPressed.
//   Dazu je Vorlage Sonderfälle (EXTRA): Rückfrage deckend (WindowOpaque), Ladebildschirm-Texte deutsch, untere Leiste halb durchsichtig.
// ESRPG-Originale (Entscheidung 0009: eingefroren, Änderungen in docs/esrpg-changes.md). Sicherung vorher: Ash/Saved/VendorBackup/.
// Nachtrag 28.10. (Prüfung Texte und Schrift): 16 weitere Vorlagen, die im Spiel alt blieben (Welt-Anzeigen über Figuren/Ställen,
// Schadenszahlen, Fenster ohne SetWindow wie Emote-Menü/Codeschloss/Chat, nachträglich erzeugte Einträge, Koop-Sitzungszeilen, Dialog),
// dazu Schrift-Variablen mit ESRPG-Standard (FONT_VARS: UI_Button.TextFont setzt BtnLabel bei jedem Aufbau zurück).
// Aufruf (Editor offen, kein Play): MSYS_NO_PATHCONV=1 node Tools/restyle_esrpg_templates.mjs [--dry] [--nur=UI_A,UI_B]
//   --nur: nur diese Vorlagen (andere Chats haben z. B. UI_MainMenu/UI_LoadingScreen offen; deren Stand nicht mitspeichern)
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";

const url = "http://127.0.0.1:8000/mcp";
const UMG = "UMGToolSet.UMGToolSet", OT = "editor_toolset.toolsets.object.ObjectTools";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";
const TAG = "ASH-TPL";
const DRY = process.argv.includes("--dry");
const UI = "/Game/EasySurvivalRPG/Blueprints/UserInterface";
const TEMPLATES = ["Elements/UI_ItemToolTip", "Elements/UI_DescriptionToolTip", "Elements/UI_ToolTip", "Elements/UI_SkillToolTip",
  "Elements/UI_AbilityItemToolTip", "Elements/UI_StatusEffectToolTip", "Elements/UI_Button", "Elements/UI_GameSave",
  "Menus/UI_MessageBox", "Menus/UI_LoadGameMenu", "Menus/UI_SaveGameMenu", "Menus/UI_PauseMenu", "HUD/UI_LoadingScreen",
  // 28.10.
  "World/UI_FloatingText", "World/UI_WorldCharacterState", "World/UI_WorldProgressState", "HUD/UI_EmoteMenu", "HUD/UI_InteractionSwitcher",
  "HUD/UI_Codelock", "HUD/UI_MalletMenu", "HUD/UI_Chat", "Elements/UI_ChatMessage", "Elements/UI_QueueBlueprint", "Elements/UI_Value",
  "Elements/UI_RequiredItem", "Elements/UI_Session", "Menus/UI_SessionsMenu", "HUD/UI_Dialogue", "Elements/UI_DialogueReply"];
// nur Schrift-Variablen eingebauter Knöpfe/Werte umstellen (Fenster, die der HUD-Sweep beim Öffnen färbt; sonst nichts anfassen)
// (alle Fenster mit eingebauten UI_Button/UI_Value außer UI_MainMenu, das andere Chats offen haben)
const VAR_ONLY = ["Elements/UI_ItemSlot", "HUD/UI_Character", "HUD/UI_Container_Campfire", "HUD/UI_Container_CompostBin",
  "HUD/UI_Container_Furnace", "HUD/UI_HUD", "HUD/UI_Journal", "HUD/UI_LootContainer", "HUD/UI_Container_Fringe",
  "HUD/UI_Container_MillStone", "HUD/UI_Container_WaterStorage", "HUD/UI_SelectedBlueprintInfo", "HUD/UI_SelectedTradingItemInfo",
  "Elements/UI_AttributeValue", "Elements/UI_JournalNote", "Elements/UI_SkillSlot", "Elements/UI_StatusEffect", "Menus/UI_DeathMenu",
  "Menus/UI_AudioSettings", "Menus/UI_GameSettings", "Menus/UI_GraphicSettings", "Menus/UI_InputSettings"];
const NUR = process.argv.find(a => a.startsWith("--nur="))?.slice(6).split(",");
const RUN = [...TEMPLATES, ...VAR_ONLY].filter(t => !NUR || NUR.includes(t.split("/")[1]));
// Schrift-Variablen (Klassen-Standard und je eingebautem Exemplar), die zur Laufzeit per SetFont auf ein Textfeld kommen;
// „auto“ = Rolle wie bei Textfeldern (ab 24 px Oswald, „Bold“ Source Sans 600, sonst Source Sans 400)
const FONT_VARS = { UI_Button: { TextFont: "Titel" }, UI_Value: { NameTextFont: "auto", ValueTextFont: "auto" } };
const roleOf = (f, role) => role !== "auto" ? role : (f.size || 0) >= 24 ? "Titel" : /Bold/.test(f.typefaceFontName) ? "FliessFett" : "Fliess";
const FRAMES = ["T_UI_Button_001", "T_UI_Button_002", "T_UI_Button_LongFrame_001"];   // DT_AshUiStyle.EsrpgFrameTextures
const FONT = { Titel: ["F_AshOswald", "Regular"], Fliess: ["F_AshSourceSans", "Regular"], FliessFett: ["F_AshSourceSans", "Bold"] };
const MIN_PX = 15;
// sRGB -> linear wie setup_ui_style.py
const lin = c => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const hex = h => { const n = parseInt(h.slice(1), 16); return { r: lin((n >> 16 & 255) / 255), g: lin((n >> 8 & 255) / 255), b: lin((n & 255) / 255), a: 1 }; };
const COL = { Text: hex("#EFE9DC"), TextDim: hex("#C9C2B4"), Gold: hex("#D9A84A") };
const SIZE = { Window: [128, 128, 8], WindowOpaque: [128, 128, 8], Btn: [96, 56, 12], BtnHover: [96, 56, 12], BtnPressed: [96, 56, 12] };
const brush = n => {   // wie BFL_AshUI.GetBrush: halbe Texturgröße, 9-Slice-Rand
  const [w, h, px] = SIZE[n];
  return { imageSize: { x: w / 2, y: h / 2 }, drawAs: "Box", margin: { left: px / w, top: px / h, right: px / w, bottom: px / h },
    tintColor: { specifiedColor: { r: 1, g: 1, b: 1, a: 1 }, colorUseRule: "UseColor_Specified" },
    resourceObject: { refPath: `/Game/Ash/UI/Style/Brushes/T_AshUI_${n}.T_AshUI_${n}` } };
};
const EXTRA = {
  "Menus/UI_MessageBox": { MessageBorder: { background: brush("WindowOpaque"), brushColor: { r: 1, g: 1, b: 1, a: 1 } } },
  // Speichern/Laden im Pausemenü (S7even 10.10.: „MENU“, „SAVE GAME“, „BACK“ noch alt); der ESRPG-Titel des Pausemenüs ist unnötig,
  // das Ash-Band daneben trägt den Titel
  "Menus/UI_SaveGameMenu": { BtnSave: { text: "Speichern" }, BtnBack: { text: "Zurück" } },
  "Menus/UI_LoadGameMenu": { BtnLoad: { text: "Laden" }, BtnBack: { text: "Zurück" } },
  "Menus/UI_PauseMenu": { TextBlock_0: { visibility: "Collapsed" }, MenuBorder: { background: brush("WindowOpaque"), brushColor: { r: 1, g: 1, b: 1, a: 1 } } },
  "HUD/UI_LoadingScreen": { TextBlock_2: { text: "Tipp:" }, TextBlock_0: { text: "Lädt …" },
    // untere Leiste: Pinsel zeichnet nichts (ESRPGs Einblend-Animation setzt die Farbe zurück auf deckend), Bild läuft bis unten;
    // nur hinter der Textzeile ein leichter Schatten
    LowerBarBorder: { background: { drawAs: "NoDrawType" } }, TipBorder: { brushColor: { r: 0, g: 0, b: 0, a: 0.45 } } },
};

async function rpc(body, session) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const text = await r.text(); const m = text.match(/data: (.*)/);
  return { session: r.headers.get("mcp-session-id"), json: JSON.parse(m ? m[1] : text) };
}
const init = await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "ash-cli", version: "1" } } });
await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", "mcp-session-id": init.session }, body: JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) });
let id = 10;
async function call(tool, args, toolset) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: toolset, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const getp = async (ref, props) => JSON.parse(await call("get_properties", { instance: ref, properties: props }, OT));
const setp = async (ref, values, why) => {
  console.log(`${TAG} ${DRY ? "(Probe) " : ""}${ref.refPath.split(":WidgetTree.").pop()}: ${why}`);
  if (!DRY) await call("set_properties", { instance: ref, values: JSON.stringify(values) }, OT);
};
const tmp = mkdtempSync(`${tmpdir()}/ash-tpl-`);
const editorPy = (code, name) => { const f = `${tmp}/${name}.py`; writeFileSync(f, code); return execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "300"]).toString(); };

console.log(editorPy(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("${TAG}: Play läuft")
print("${TAG} kein Play")`, "guard").trim().split(/\r?\n/).pop());

const near = (a, b) => Math.abs(a - b) < 0.01;
for (const t of RUN) {
  const W = `${UI}/${t}.${t.split("/")[1]}`;
  console.log(`${TAG} --- ${t}`);
  const desc = await call("GetWidgetDescription", { widgetBlueprint: { refPath: W }, maxDepth: 30 }, UMG);
  for (const w of desc.widgets) {
    if (w.bInherited) continue;
    const cls = w.widgetClassPath.refPath.split(".").pop(), ref = w.widget, name = w.widgetName;
    const fv = FONT_VARS[cls.replace(/_C$/, "")];
    if (fv) {   // eingebauter Knopf/Wert: je Exemplar überschriebene Schrift-Variable
      const p = await getp(ref, Object.keys(fv)), v = {};
      for (const [k, role] of Object.entries(fv)) {
        const f = p[k];
        if (!/F_ESRPG/.test(f?.fontObject?.refPath ?? "")) continue;
        const [fam, face] = FONT[roleOf(f, role)];
        v[k] = { ...f, fontObject: { refPath: `/Game/Ash/UI/Style/${fam}.${fam}` }, typefaceFontName: face, size: Math.max(f.size || 0, MIN_PX) };
      }
      if (Object.keys(v).length) await setp(ref, v, `Schrift-Variablen ${Object.keys(v).join(", ")}`);
    }
    if (VAR_ONLY.includes(t)) continue;
    if (cls === "TextBlock") {
      const p = await getp(ref, ["font", "colorAndOpacity", "text"]);
      const f = p.font, size = Math.max(f.size || 0, MIN_PX);
      if (!/F_ESRPG/.test(f.fontObject?.refPath ?? "")) continue;
      const str = typeof p.text === "string" ? p.text : JSON.stringify(p.text);
      const upper = str === str.toUpperCase() && str !== str.toLowerCase();
      const role = size >= 24 || upper ? "Titel" : /Bold/.test(f.typefaceFontName) ? "FliessFett" : "Fliess";
      const [fam, face] = FONT[role];
      const v = { font: { ...f, fontObject: { refPath: `/Game/Ash/UI/Style/${fam}.${fam}` }, typefaceFontName: face, size },
        shadowOffset: { x: 0, y: 1 }, shadowColorAndOpacity: { r: 0, g: 0, b: 0, a: 1 } };
      const c = p.colorAndOpacity;
      if (c?.colorUseRule === "UseColor_Specified") {
        const { r, g, b } = c.specifiedColor;
        const white = r >= 0.93 && g >= 0.93 && b >= 0.93, grey = near(r, g) && near(g, b) && r >= 0.188 && r <= 0.578;
        const orange = r > 0.9 && g > 0.3 && g < 0.7 && b < 0.1;   // ESRPG-Hervorhebung (1, 0.5, 0)
        const to = white ? COL.Text : grey ? COL.TextDim : orange ? COL.Gold : null;
        if (to) v.colorAndOpacity = { specifiedColor: to, colorUseRule: "UseColor_Specified" };
      }
      await setp(ref, v, `${role} ${size}px${v.colorAndOpacity ? " + Farbe" : ""}`);
    } else if (cls === "Border" || cls === "Image") {
      const key = cls === "Border" ? "background" : "brush";
      const res = (await getp(ref, [key]))[key]?.resourceObject?.refPath ?? "";
      if (FRAMES.some(fr => res.includes(fr)))
        await setp(ref, { [key]: brush("Window"), [cls === "Border" ? "brushColor" : "colorAndOpacity"]: { r: 1, g: 1, b: 1, a: 1 } }, "ESRPG-Rahmen -> Window");
    } else if (cls === "EditableTextBox") {
      const st = (await getp(ref, ["widgetStyle"])).widgetStyle;
      const f = st.textStyle?.font;
      if (/F_ESRPG/.test(f?.fontObject?.refPath ?? ""))
        await setp(ref, { widgetStyle: { ...st, textStyle: { ...st.textStyle, font: { ...f, fontObject: { refPath: "/Game/Ash/UI/Style/F_AshSourceSans.F_AshSourceSans" }, typefaceFontName: "Regular", size: Math.max(f.size || 0, MIN_PX) } } } }, "Eingabefeld -> Source Sans");
    } else if (cls === "Button") {
      const st = (await getp(ref, ["widgetStyle"])).widgetStyle;
      await setp(ref, { widgetStyle: { ...st, normal: brush("Btn"), hovered: brush("BtnHover"), pressed: brush("BtnPressed") } }, "Knopf -> Btn/BtnHover/BtnPressed");
    }
    if (EXTRA[t]?.[name]) await setp(ref, EXTRA[t][name], `Sonderfall ${Object.keys(EXTRA[t][name]).join(", ")}`);
  }
  if (!DRY) await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: W } }, UMG);
}
const vars = Object.fromEntries(RUN.filter(t => FONT_VARS[t.split("/")[1]]).map(t => [`${UI}/${t}`, FONT_VARS[t.split("/")[1]]]));
if (Object.keys(vars).length) console.log(editorPy(`import unreal
FONT = ${JSON.stringify(FONT)}
for p, vs in ${JSON.stringify(vars)}.items():
    cdo = unreal.get_default_object(unreal.load_asset(p).generated_class())
    for v, role in vs.items():
        f = cdo.get_editor_property(v)
        alt = f.font_object.get_path_name() if f.font_object else "-"
        if "F_ESRPG" not in alt:
            print("${TAG}", p.rsplit("/", 1)[1], v, "schon", alt)
            continue
        if role == "auto":
            role = "Titel" if f.size >= 24 else ("FliessFett" if "Bold" in str(f.typeface_font_name) else "Fliess")
        fam, face = FONT[role]
        f.font_object = unreal.load_asset("/Game/Ash/UI/Style/" + fam)
        f.typeface_font_name = face
        f.size = max(f.size, ${MIN_PX})
        if ${DRY ? "False" : "True"}:
            cdo.set_editor_property(v, f)
            cdo.modify()
        print("${TAG}", "(Probe)" if ${DRY ? "True" : "False"} else "", p.rsplit("/", 1)[1], v, alt, "->", fam, face, f.size)`, "fontvars").trim());
if (!DRY) console.log(editorPy(`import unreal
for p in ${JSON.stringify(RUN.map(t => `${UI}/${t}`))}:
    print("${TAG} gespeichert", p.rsplit("/", 1)[1], unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=True))`, "save").trim());
console.log(`${TAG} fertig${DRY ? " (Probe, nichts geändert)" : ""}`);
