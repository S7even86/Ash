// Interface Task 5 (Paket 13), Fenster Teil 2 – Bauplan der eigenständigen Fenster-Widgets (Phase A): Fertigkeiten, Dialograhmen,
// Abstimmung, Vision, Tod (Kind UI_DeathMenu + Bildschirm), Am Boden, Setz-Hinweis, Hammer-Menü, Kiste/Beute, Handel,
// Zauberbuch (Liste + Karte, Daten in ST_AshSpellInfo aus Tools/ash_tables/ash_spell_info.csv).
// Dieses Skript schreibt nur den Plan (Elemente + Blueprint-DSL) nach Ash/Saved/ash_windows2_plan.json und führt ihn mit
// Tools/setup_windows2.py in EINEM Editor-Python-Lauf aus (MCP-Einzelaufrufe waren mit drei parallelen Tasks zu langsam).
// Aufruf (Editor offen, kein Play, Editor-Oberfläche Englisch): node Tools/add_windows2.mjs [Widget ...]   (ohne Angabe alle)
// Phase B (Verdrahtung in WBP_AshHUD/BP_AshHUD/BFL_AshUI, erst nach Datei hud-frei) steht NICHT hier.
// Farben, Pinsel, Schriften nur aus DT_AshUiStyle/BFL_AshUI (Task 1); Texte aus ST_Ash_UI (Zeilen w2_* in ash_ui_strings.csv).
import { execFileSync } from "node:child_process";
import { writeFileSync } from "node:fs";

const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";
const TAG = "ASH-WIN2";
const ONLY = process.argv.slice(2);   // Widget-Namen; --phaseB zusätzlich Phase B (siehe unten)

// ---------- Pfade, Pin-Typen ----------
const WINDIR = "/Game/Ash/UI/Windows";
const CLS = n => `${WINDIR}/${n}.${n}_C`;
const ST_ID = "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI";
const SP_ID = "/Game/Ash/Core/Localization/ST_AshSpellInfo.ST_AshSpellInfo";
const ESRPG_UI = "/Game/EasySurvivalRPG/Blueprints/UserInterface";
const ICON = n => `"/Game/Ash/UI/Icons/T_AshIcon_UI_${n}.T_AshIcon_UI_${n}"`;
const PROF_C = `"/Game/Ash/Systems/Crafting/AC_AshProfessions.AC_AshProfessions_C"`;
const BUILD_C = `"/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent.BP_BuildingComponent_C"`;
const DT_ITEMS = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items";
const DT_BUILD = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects.DT_BuildingObjects";
const BOOL = '(PinCategory="bool")', INT = '(PinCategory="int")', FLOAT = '(PinCategory="real",PinSubCategory="double")';
const TEXT = '(PinCategory="text")', NAME = '(PinCategory="name")', STRING = '(PinCategory="string")';
const arr = t => t.slice(0, -1) + ",ContainerType=Array)";
const obj = c => `(PinCategory="object",PinSubCategoryObject="${c}")`;
const W = c => obj(`/Script/UMG.${c}`);

// ---------- DSL-Bausteine (wie Tools/add_windows.mjs) ----------
const ROLE = { Titel: "NewEnumerator0", Fliess: "NewEnumerator1", FliessFett: "NewEnumerator2", Erzaehl: "NewEnumerator3" };
const STYLE_FIELDS = ["Text", "TextDim", "Gold", "Health", "Stamina", "Hunger", "Thirst", "Warmth", "Cold", "XP", "GoodQuality", "Red", "Box",
  "Window", "WindowOpaque", "Tooltip", "Line", "LineSoft", "BuildWood", "BuildStone", "BaseFontPx", "MinFontPx", "EsrpgFrameTextures", "Brushes", "BrushMarginPx"];
const STYLE = `(bind style (Class|BFLAshUI|GetStyle))
  (bind (${STYLE_FIELDS.map(f => "s" + f).join(" ")}) (Utilities|Struct|BreakSAshUiStyle style))`;
const ST = key => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key "${key}")`;
const SPK = keyExpr => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${SP_ID}" :Key ${keyExpr})`;
const STK = keyExpr => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key ${keyExpr})`;
const STR = t => `(Utilities|String|ToString(Text) ${t})`;
const TXT = s => `(Utilities|Text|ToText(String) ${s})`;
const CAT = (...p) => p.reduce((a, b) => `(Utilities|String|Append ${a} ${b})`);
const INT_S = f => `(Utilities|String|ToString(Integer) (Math|Float|Round ${f}))`;
const ISTR = i => `(Utilities|String|ToString(Integer) ${i})`;
const FMT = (key, ...args) => args.reduce((acc, a, i) => `(Utilities|String|Replace :SourceString ${acc} :From "{${i}}" :To ${a})`, STR(ST(key)));
const UP = t => `(Utilities|Text|TexttoUpper ${t})`;
const STYLE_TEXT = (t, role, px, color) => `(Class|BFLAshUI|StyleText :Text ${t} :Role "${ROLE[role]}" :SizePx ${px} :Color ${color})`;
const BRUSH = n => `(Class|BFLAshUI|GetBrush :Name "${n}")`;
const SETBRUSH = (img, n) => `(Class|Image|SetBrush :self ${img} :Brush ${BRUSH(n)})`;
const SETTEX = (img, tex) => `(Class|BFLAshUI|SetImageTexture :Image ${img} :Texture ${tex})`;
const BORDERBRUSH = (b, n) => `(Appearance|SetBrush :self ${b} :InBrush ${BRUSH(n)})`;
const TINT = (img, c) => `(Class|Image|SetColorandOpacity :self ${img} :ColorAndOpacity ${c})`;
const TEXTCOLOR = (t, c) => `(Class|Text|SetColorandOpacity :self ${t} :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor ${c} :ColorUseRule "UseColor_Specified"))`;
const VISLIT = v => `(Utilities|Enum|LiteralenumESlateVisibility "${v}")`;
const VIS = (w, v) => `(Widget|SetVisibility :self ${w} :InVisibility "${v}")`;
const VISIF = (w, cond, on = "SelfHitTestInvisible", off = "Collapsed") => `(Widget|SetVisibility :self ${w} :InVisibility (select ${cond} ${VISLIT(on)} ${VISLIT(off)}))`;
const OPACITY = (w, o) => `(Widget|SetRenderOpacity :self ${w} :InOpacity ${o})`;
const SETTEXT = (w, t) => `(Widget|SetText(Text) :self ${w} :InText ${t})`;
const CLAMP01 = x => `(Math|Float|Clamp(Float) ${x} 0.0 1.0)`;
const MIN = (a, b) => `(Math|Float|Min(Float) ${a} ${b})`;
const MAX = (a, b) => `(Math|Float|Max(Float) ${a} ${b})`;
const V = n => `(Variables|Default|Get${n})`;
const SETV = (n, v) => `(Variables|Default|Set${n} ${v})`;
const E = (bp, n) => `(Variables|${bp}|Get${n})`;
const TIMER = (fn, t) => `(Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "${fn}" :Time ${t} :bLooping true)`;
const UNTIMER = fn => `(Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "${fn}")`;
const BAR = (bar, pct, color) => `(Class|BFLAshUI|RestyleBar :Bar ${bar})
  (Progress|SetPercent :self ${bar} :InPercent ${pct})
  (Progress|SetFillColorandOpacity :self ${bar} :InColor ${color})`;
const KEYHINT = (box, key, verb) => `(Widget|AddChildtoHorizontalBox :self ${box} :Content (Class|BFLAshUI|MakeKeyHint :Key ${key} :Verb ${verb}))`;
// Soft-Prüfung: Komponente eines späteren Pakets am Actor per Klassenname suchen (kein harter Verweis); setzt die Variable flag
const FINDCOMP = (actor, cls, flag) => `${SETV(flag, "false")}
  (for c (Actor|GetComponentsByClass :self ${actor} :ComponentClass "/Script/Engine.ActorComponent")
    (if (> (Utilities|String|FindSubstring :SearchIn (Utilities|GetObjectName c) :Substring "${cls}") -1) ${SETV(flag, "true")}))`;

// ---------- Elemente ----------
const SIZE = (w, h) => ({ ...(w !== null ? { widthOverride: w, bOverride_WidthOverride: true } : {}), ...(h !== null ? { heightOverride: h, bOverride_HeightOverride: true } : {}) });
const MINW = w => ({ minDesiredWidth: w, bOverride_MinDesiredWidth: true });
const FILL = { horizontalAlignment: "HAlign_Fill", verticalAlignment: "VAlign_Fill" };
const CENTER = { horizontalAlignment: "HAlign_Center", verticalAlignment: "VAlign_Center" };
const HC = { horizontalAlignment: "HAlign_Center" };
const PAD = (l, t, r, b, extra = {}) => ({ padding: { left: l, top: t, right: r, bottom: b }, ...extra });
const MID_V = { verticalAlignment: "VAlign_Center" };
const GROW = { size: { value: 1.0, sizeRule: "Fill" } };
const FILLN = v => ({ size: { value: v, sizeRule: "Fill" } });
const NOHIT = { visibility: "SelfHitTestInvisible" };
const DECO = { visibility: "HitTestInvisible" };
const HIDE = { visibility: "Collapsed" };
const AT = (h, v, l = 0, t = 0, r = 0, b = 0) => ({ horizontalAlignment: `HAlign_${h}`, verticalAlignment: `VAlign_${v}`, padding: { left: l, top: t, right: r, bottom: b } });
const T = (name, parent, text, slot = null, extra = {}) => ["TextBlock", name, parent, { text, ...DECO, ...extra }, slot, true];
const IMG = (name, parent, slot = FILL) => ["Image", name, parent, DECO, slot, true];
const corners = (parent, inset = 0) => [["TL", "Left", "Top", 1, 1], ["TR", "Right", "Top", -1, 1], ["BL", "Left", "Bottom", 1, -1], ["BR", "Right", "Bottom", -1, -1]]
  .map(([c, h, v, sx, sy]) => ["Image", `${parent}Corner${c}`, parent, { ...DECO, renderTransform: { scale: { x: sx, y: sy } }, renderTransformPivot: { x: 0.5, y: 0.5 } },
    AT(h, v, inset, inset, inset, inset), true]);
const CORNER_STYLE = parent => ["TL", "TR", "BL", "BR"].map(c => SETBRUSH(V(`${parent}Corner${c}`), "Corner")).join("\n  ");
const BOX = (name, parent, slot, padding = 22) => [["Border", name, parent, { ...NOHIT, padding: { left: 0, top: 0, right: 0, bottom: 0 } }, slot, true],
  ["Overlay", `${name}Stack`, name, NOHIT, FILL], ["VerticalBox", `${name}Col`, `${name}Stack`, NOHIT, PAD(padding, padding - 4, padding, padding - 4, FILL), true],
  ...corners(`${name}Stack`)];
const BOX_STYLE = name => `${BORDERBRUSH(V(name), "Box")}
  ${CORNER_STYLE(`${name}Stack`)}`;
const BTN = (name, parent, text, slot = null) => [["Button", name, parent, null, slot, true], T(`${name}Text`, name, text, CENTER)];

const assets = [];
// Designer-Elemente heißen in der DSL Variables|<Widget>|GetX, eigene Variablen Variables|Default|GetX: V() schreibt Default,
// add() setzt für Elemente des Baums die Widget-Kategorie ein
const add = a => {
  const only = ONLY.filter(x => !x.startsWith("--"));
  if (only.length && !only.includes(a.name)) return;
  const els = new Set((a.tree || []).filter(e => e[5]).map(e => e[1]));
  const fix = code => code && code.replace(/\(Variables\|Default\|(Get|Set)([A-Za-z0-9_]+)/g, (m, gs, n) => els.has(n) ? `(Variables|${a.name}|${gs}${n}` : m);
  a.graphs = (a.graphs || []).map(([n, c]) => [n, fix(c)]);
  a.eventgraph = fix(a.eventgraph);
  assets.push(a);
};

// ======================================================================================================================
// Fertigkeiten (§7): eine Seite, links 3 Fertigkeiten (Paket 9, bis dahin gedimmt) + Gruppenkopf „Berufe“ + 3 Berufe
// (AC_AshProfessions), rechts Karte mit Eckmarken; Fußzeile „Esc Zurück“. Öffnen über K (Phase B, WBP_AshHUD).
{
  const B = "WBP_AshSkillsWindow";
  const row = i => [["Button", `RowBtn${i}`, "Left", null, PAD(0, 4, 0, 4), true],
    ["HorizontalBox", `Row${i}`, `RowBtn${i}`, DECO, FILL],
    ["SizeBox", `IconBox${i}`, `Row${i}`, { ...SIZE(50, 50), ...DECO }, MID_V], ["Border", `IconBack${i}`, `IconBox${i}`, { ...DECO, padding: { left: 9, top: 9, right: 9, bottom: 9 } }, null, true],
    ["Image", `Icon${i}`, `IconBack${i}`, DECO, FILL, true],
    ["VerticalBox", `Txt${i}`, `Row${i}`, DECO, { ...PAD(14, 0, 14, 0, MID_V), ...GROW }],
    T(`Name${i}`, `Txt${i}`, "Name"), T(`Next${i}`, `Txt${i}`, "nächster Vorteil"),
    ["SizeBox", `BarBox${i}`, `Txt${i}`, { ...SIZE(230, 12), ...DECO }, PAD(0, 6, 0, 0)], ["ProgressBar", `Bar${i}`, `BarBox${i}`, { ...DECO, percent: 0 }, null, true],
    T(`Lv${i}`, `Row${i}`, "1", MID_V)];
  const tree = [["Overlay", "Root", null, NOHIT], IMG("Shade", "Root"),
    ["Border", "Panel", "Root", { ...NOHIT, padding: { left: 0, top: 0, right: 0, bottom: 0 } }, PAD(58, 42, 58, 42, FILL), true],
    ["VerticalBox", "Body", "Panel", NOHIT, FILL],
    T("TitleText", "Body", "FERTIGKEITEN", PAD(0, 24, 0, 22, HC)),
    ["HorizontalBox", "Cols", "Body", NOHIT, { ...PAD(77, 0, 77, 0), ...GROW }],
    ["VerticalBox", "Left", "Cols", NOHIT, FILLN(1.3), true],
    ...row(0), ...row(1), ...row(2),
    T("GroupText", "Left", "BERUFE", PAD(0, 18, 0, 4)), ["SizeBox", "GLineBox", "Left", { ...SIZE(null, 1), ...DECO }, PAD(0, 0, 0, 8)], IMG("GLine", "GLineBox", null),
    ...row(3), ...row(4), ...row(5),
    ...BOX("Card", "Cols", { ...FILLN(1.0), ...PAD(36, 0, 0, 0) }, 30),
    T("CardTitle", "CardCol", "Name"), T("CardLine", "CardCol", "", PAD(0, 10, 0, 0), { autoWrapText: true }),
    ["VerticalBox", "Perks", "CardCol", NOHIT, PAD(0, 22, 0, 0), true],
    ...[0, 1].flatMap(k => [["HorizontalBox", `Perk${k}`, "Perks", DECO, PAD(0, 6, 0, 6), true],
      ["SizeBox", `PerkIconBox${k}`, `Perk${k}`, { ...SIZE(22, 22), ...DECO }, MID_V], IMG(`PerkIcon${k}`, `PerkIconBox${k}`, null),
      T(`PerkText${k}`, `Perk${k}`, "Vorteil", PAD(12, 0, 0, 0, MID_V), { autoWrapText: true })]),
    ["HorizontalBox", "Footer", "Body", NOHIT, PAD(0, 12, 28, 16, { horizontalAlignment: "HAlign_Right" }), true]];
  const SKILLS = ["w2_skill_melee", "w2_skill_ranged", "w2_skill_magic"];
  const rowStyle = i => `${BORDERBRUSH(V(`IconBack${i}`), "Box")}
  (Class|BFLAshUI|RestyleButton :Button ${V(`RowBtn${i}`)})
  ${STYLE_TEXT(V(`Name${i}`), "Fliess", "19.0", "sText")}
  ${STYLE_TEXT(V(`Next${i}`), "Fliess", "15.0", "sTextDim")}
  ${STYLE_TEXT(V(`Lv${i}`), "Titel", "27.0", "sGold")}`;
  add({
    name: B, vars: [["Sel", INT], ["SkillsFound", BOOL]],
    funcs: [["Refresh", false, [], []], ["Select", false, [["Index", INT]], []], ...[0, 1, 2, 3, 4, 5].map(i => [`Sel${i}`, false, [], []])],
    tree, clicks: [0, 1, 2, 3, 4, 5].map(i => [`RowBtn${i}`, `Sel${i}`]),
    graphs: [
      ...[0, 1, 2, 3, 4, 5].map(i => [`Sel${i}`, `(fn Sel${i} () (CallFunction|Select :Index ${i}))`]),
      ["Refresh", `(fn Refresh ()
  ; Fertigkeiten-Zeilen: AC_AshSkills (Paket 9) per Soft-Prüfung (Komponente mit Tag AshSkills); fehlt sie, gedimmt „kommt mit Paket 9“.
  ; Berufe-Zeilen aus AC_AshProfessions.GetProgress (Stufe, Anteil, Erfahrung, nächste Schwelle) und GetProfessionNames.
  ${STYLE}
  (bind pawn (Player|GetOwningPlayerPawn))
  ${FINDCOMP("pawn", "AC_AshSkills", "SkillsFound")}
  ${SKILLS.map((k, i) => `${SETTEXT(V(`Name${i}`), ST(k))}
  ${SETTEXT(V(`Next${i}`), ST("w2_skill_later"))}
  ${SETTEXT(V(`Lv${i}`), TXT('"–"'))}
  ${BAR(V(`Bar${i}`), "0.0", "sStamina")}
  ${SETTEX(V(`Icon${i}`), ICON("Schloss"))}
  ${TINT(V(`Icon${i}`), "sTextDim")}
  ${OPACITY(V(`RowBtn${i}`), "0.5")}`).join("\n  ")}
  (bind prof (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self pawn :ComponentClass ${PROF_C}))
    (:then
      (bind names (Class|ACAshProfessions|GetProfessionNames :self prof))
      ${[0, 1, 2].map(k => `(bind (l${k} f${k} x${k} n${k}) (Class|ACAshProfessions|GetProgress :self prof :Index ${k}))
      ${SETTEXT(V(`Name${k + 3}`), STK(CAT('"prof_"', `(Utilities|String|ToString(Name) (Utilities|Array|Get(acopy) names ${k}))`)))}
      ${SETTEXT(V(`Lv${k + 3}`), TXT(ISTR(`l${k}`)))}
      ${SETTEXT(V(`Next${k + 3}`), TXT(FMT("prof_next", INT_S(`(* f${k} 100.0)`))))}
      ${BAR(V(`Bar${k + 3}`), `f${k}`, "sXP")}
      ${SETTEX(V(`Icon${k + 3}`), ICON("Haken"))}
      ${TINT(V(`Icon${k + 3}`), "sXP")}`).join("\n      ")})
    (:CastFailed)))`],
      ["Select", `(fn Select (Index)
  ; Karte rechts: Fertigkeit (Paket 9: Text „kommt mit Paket 9“) oder Beruf (Stufe von 10, Erfahrung, Quelle, zwei Vorteilskästen)
  ${STYLE}
  ${SETV("Sel", "Index")}
  ${[0, 1, 2, 3, 4, 5].map(i => OPACITY(V(`IconBack${i}`), `(select (== Index ${i}) 1.0 0.55)`)).join("\n  ")}
  (if (< Index 3)
    ${SETTEXT(V("CardTitle"), STK(`(select (== Index 0) "${SKILLS[0]}" (select (== Index 1) "${SKILLS[1]}" "${SKILLS[2]}"))`))}
    ${SETTEXT(V("CardLine"), ST("msg_skills_later"))}
    ${VIS(V("Perks"), "Collapsed")}
    (else
      (bind prof (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass ${PROF_C}))
        (:then
          (bind (lv fr xp nx) (Class|ACAshProfessions|GetProgress :self prof :Index (- Index 3)))
          ${SETTEXT(V("CardTitle"), STK(CAT('"prof_"', "(Utilities|String|ToString(Name) (Utilities|Array|Get(acopy) (Class|ACAshProfessions|GetProfessionNames :self prof) (- Index 3)))")))}
          ${SETTEXT(V("CardLine"), TXT(FMT("w2_card_line", ISTR("lv"), INT_S("xp"), INT_S("nx"), STR(ST("w2_grows_craft")))))}
          ${VIS(V("Perks"), "SelfHitTestInvisible")}
          ${SETTEX(V("PerkIcon0"), ICON("Haken"))}
          ${TINT(V("PerkIcon0"), "sGoodQuality")}
          ${SETTEXT(V("PerkText0"), TXT(FMT("w2_perk_reached", ISTR("lv"))))}
          ${SETTEX(V("PerkIcon1"), ICON("Schloss"))}
          ${TINT(V("PerkIcon1"), "sTextDim")}
          ${SETTEXT(V("PerkText1"), TXT(FMT("w2_perk_next", ISTR("(+ lv 1)"))))}
          ${OPACITY(V("Perk1"), "0.5")})
        (:CastFailed)))))`]],
    eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${BORDERBRUSH(V("Panel"), "Window")}
  ${SETBRUSH(V("Shade"), "Band")}
  ${OPACITY(V("Shade"), "0.4")}
  ${SETBRUSH(V("GLine"), "Line")}
  ${BOX_STYLE("Card")}
  ${SETTEXT(V("TitleText"), UP(ST("win_skills")))}
  ${STYLE_TEXT(V("TitleText"), "Titel", "31.0", "sText")}
  ${SETTEXT(V("GroupText"), UP(ST("w2_professions")))}
  ${STYLE_TEXT(V("GroupText"), "Titel", "17.0", "sGold")}
  ${STYLE_TEXT(V("CardTitle"), "Titel", "29.0", "sText")}
  ${STYLE_TEXT(V("CardLine"), "Fliess", "17.0", "sTextDim")}
  ${STYLE_TEXT(V("PerkText0"), "Fliess", "17.0", "sText")}
  ${STYLE_TEXT(V("PerkText1"), "Fliess", "17.0", "sText")}
  ${[0, 1, 2, 3, 4, 5].map(rowStyle).join("\n  ")}
  (Widget|Panel|ClearChildren :self ${V("Footer")})
  ${KEYHINT(V("Footer"), TXT('"Esc"'), ST("key_back"))}
  (CallFunction|Refresh)
  (CallFunction|Select :Index 3))`,
  });
}

// ======================================================================================================================
// Dialograhmen (§8): Balken oben/unten je 86 px (Band), Welt nur 60 % (Schleier 40 %, kein Blur), Etikett „Abstimmung“.
add({
  name: "WBP_AshDialogueFrame", vars: [], funcs: [["SetVote", false, [["On", BOOL]], []]],
  tree: [["Overlay", "Root", null, DECO], IMG("Dim", "Root"),
    ["SizeBox", "TopBox", "Root", { ...SIZE(null, 86), ...DECO }, AT("Fill", "Top")], IMG("TopBar", "TopBox", null),
    ["SizeBox", "BotBox", "Root", { ...SIZE(null, 86), ...DECO }, AT("Fill", "Bottom")], IMG("BotBar", "BotBox", null),
    ["Border", "VoteTag", "Root", { ...DECO, ...HIDE, padding: { left: 12, top: 4, right: 12, bottom: 4 } }, AT("Right", "Bottom", 0, 0, 115, 330), true],
    T("VoteText", "VoteTag", "ABSTIMMUNG")],
  graphs: [["SetVote", `(fn SetVote (On) ${VISIF(V("VoteTag"), "On", "HitTestInvisible")})`]],
  eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${TINT(V("Dim"), "(Math|Color|LinearColorBlack)")}
  ${OPACITY(V("Dim"), "0.4")}
  ${TINT(V("TopBar"), "(Math|Color|LinearColorBlack)")}
  ${TINT(V("BotBar"), "(Math|Color|LinearColorBlack)")}
  ${BORDERBRUSH(V("VoteTag"), "Box")}
  ${SETTEXT(V("VoteText"), UP(ST("w2_vote_label")))}
  ${STYLE_TEXT(V("VoteText"), "Titel", "15.0", "sGold")})`,
});

// ======================================================================================================================
// Abstimmung (§8): Kasten oben rechts (58 px vom Rand, ≥ 384 px, Eckmarken); ShowVote(Question, Options, EndTime, Votes) –
// EndTime in Server-Weltzeit (GameState), Votes je Spieler in PlayerArray-Reihenfolge (-1 offen, 0 dafür, 1 dagegen);
// Knöpfe rufen den Dispatcher OnVoteButton(Index) (Paket 12: AC_AshVote.CastVote). Mauszeiger frei, solange offen.
{
  const B = "WBP_AshVote";
  add({
    name: B, vars: [["EndTime", FLOAT], ["Span", FLOAT], ["Votes", arr(INT)], ["Options", arr(TEXT)], ["Open", BOOL], ["Tmp", INT], ["PrevCursor", BOOL]],
    dispatchers: [["OnVoteButton", [["Index", "int"]]]],
    funcs: [["ShowVote", false, [["Question", TEXT], ["NewOptions", arr(TEXT)], ["NewEndTime", FLOAT], ["NewVotes", arr(INT)]], []],
      ["UpdateRows", false, [], []], ["Step", false, [], []], ["HideVote", false, [], []], ["ClickA", false, [], []], ["ClickB", false, [], []]],
    tree: [["Overlay", "Root", null, NOHIT],
      ["SizeBox", "BoxSize", "Root", { ...MINW(384), ...NOHIT }, AT("Right", "Top", 0, 150, 58, 0)],
      ...BOX("Box", "BoxSize", FILL),
      T("Title", "BoxCol", "ABSTIMMUNG · EINSTIMMIG"), T("Question", "BoxCol", "Frage", PAD(0, 8, 0, 0), { autoWrapText: true }),
      ["VerticalBox", "Rows", "BoxCol", DECO, PAD(0, 10, 0, 10), true],
      ...[0, 1, 2, 3].map(i => T(`Row${i}`, "Rows", "Spieler", PAD(0, 2, 0, 2))),
      ["HorizontalBox", "TimeRow", "BoxCol", DECO],
      ["SizeBox", "GlassBox", "TimeRow", { ...SIZE(22, 22), ...DECO }, MID_V], IMG("Glass", "GlassBox", null),
      ["SizeBox", "TimeBarBox", "TimeRow", { ...SIZE(170, 8), ...DECO }, PAD(10, 0, 10, 0, MID_V)], ["ProgressBar", "TimeBar", "TimeBarBox", { ...DECO, percent: 1 }, null, true],
      T("TimeText", "TimeRow", "noch 0 s", MID_V),
      T("Hint", "BoxCol", "Hinweis", PAD(0, 10, 0, 12), { autoWrapText: true }),
      ["HorizontalBox", "Btns", "BoxCol", NOHIT],
      ...BTN("BtnA", "Btns", "Ja", GROW), ...BTN("BtnB", "Btns", "Nein", { ...GROW, ...PAD(12, 0, 0, 0) })],
    clicks: [["BtnA", "ClickA"], ["BtnB", "ClickB"]],
    graphs: [
      ["ShowVote", `(fn ShowVote (Question NewOptions NewEndTime NewVotes)
  ${SETV("Options", "NewOptions")}
  ${SETV("Votes", "NewVotes")}
  ${SETV("EndTime", "NewEndTime")}
  ${SETTEXT(V("Question"), "Question")}
  (if (> (Utilities|Array|Length NewOptions) 1)
    ${SETTEXT(V("BtnAText"), "(Utilities|Array|Get(acopy) NewOptions 0)")}
    ${SETTEXT(V("BtnBText"), "(Utilities|Array|Get(acopy) NewOptions 1)")})
  (CallFunction|UpdateRows)
  ${VIS("self", "SelfHitTestInvisible")}
  (if (not ${V("Open")})
    ${SETV("Open", "true")}
    ${SETV("Span", MAX(`(- NewEndTime (GameState|GetServerWorldTimeSeconds (Game|GetGameState)))`, "1.0"))}
    ; vorherigen Mauszeiger merken; nur wenn er aus war, wird er an- und beim Schließen wieder ausgeschaltet
    ${SETV("PrevCursor", "(Class|PlayerController|GetShowMouseCursor :self (Widget|GetOwningPlayer))")}
    (if (not ${V("PrevCursor")})
      (Class|PlayerController|SetShowMouseCursor :self (Widget|GetOwningPlayer) :bShowMouseCursor true)
      (Input|SetInputModeGameAndUI :PlayerController (Widget|GetOwningPlayer)))
    ${TIMER("Step", "0.25")})
  (CallFunction|Step))`],
      ["UpdateRows", `(fn UpdateRows ()
  ; eine Zeile je verbundenem Spieler (bis 4): Name · dafür (grün) / dagegen (rot) / offen (grau)
  ${STYLE}
  (bind players (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState)))
  (bind nv (Utilities|Array|Length ${V("Votes")}))
  ${[0, 1, 2, 3].map(i => `(if (< ${i} (Utilities|Array|Length players))
    ${SETV("Tmp", "-1")}
    (if (< ${i} nv) ${SETV("Tmp", `(Utilities|Array|Get(acopy) ${V("Votes")} ${i})`)})
    (bind v${i} ${V("Tmp")})
    ${SETTEXT(V(`Row${i}`), TXT(CAT(`(PlayerState|GetPlayerName :self (Utilities|Array|Get(acopy) players ${i}))`, '" · "',
      `(select (== v${i} 0) ${STR(ST("w2_vote_yes"))} (select (== v${i} 1) ${STR(ST("w2_vote_no"))} ${STR(ST("w2_vote_open"))}))`)))}
    ${TEXTCOLOR(V(`Row${i}`), `(select (== v${i} 0) sGoodQuality (select (== v${i} 1) sRed sTextDim))`)}
    ${VIS(V(`Row${i}`), "HitTestInvisible")}
    (else ${VIS(V(`Row${i}`), "Collapsed")}))`).join("\n  ")})`],
      ["Step", `(fn Step ()
  (bind left (- ${V("EndTime")} (GameState|GetServerWorldTimeSeconds (Game|GetGameState))))
  ${SETTEXT(V("TimeText"), TXT(FMT("w2_vote_left", INT_S(MAX("left", "0.0")))))}
  (Progress|SetPercent :self ${V("TimeBar")} :InPercent ${CLAMP01(`(/ left ${V("Span")})`)})
  (if (<= left 0.0) (CallFunction|HideVote)))`],
      ["HideVote", `(fn HideVote ()
  ${UNTIMER("Step")}
  ${VIS("self", "Collapsed")}
  (if ${V("Open")}
    ${SETV("Open", "false")}
    (if (not ${V("PrevCursor")})
      (Class|PlayerController|SetShowMouseCursor :self (Widget|GetOwningPlayer) :bShowMouseCursor false)
      (Input|SetInputModeGameOnly :PlayerController (Widget|GetOwningPlayer)))))`],
      ["ClickA", `(fn ClickA () (Default|CallOnVoteButton :Index 0))`],
      ["ClickB", `(fn ClickB () (Default|CallOnVoteButton :Index 1))`]],
    eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${BOX_STYLE("Box")}
  ${SETTEXT(V("Title"), UP(ST("w2_vote_title")))}
  ${STYLE_TEXT(V("Title"), "Titel", "17.0", "sGold")}
  ${STYLE_TEXT(V("Question"), "Fliess", "19.0", "sText")}
  ${[0, 1, 2, 3].map(i => STYLE_TEXT(V(`Row${i}`), "Fliess", "17.0", "sText")).join("\n  ")}
  ${SETTEX(V("Glass"), ICON("Sanduhr"))}
  ${TINT(V("Glass"), "sGold")}
  (Class|BFLAshUI|RestyleBar :Bar ${V("TimeBar")})
  (Progress|SetFillColorandOpacity :self ${V("TimeBar")} :InColor sGold)
  ${STYLE_TEXT(V("TimeText"), "Fliess", "15.0", "sTextDim")}
  ${SETTEXT(V("Hint"), ST("w2_vote_hint"))}
  ${STYLE_TEXT(V("Hint"), "Fliess", "15.0", "sTextDim")}
  (Class|BFLAshUI|RestyleButton :Button ${V("BtnA")})
  (Class|BFLAshUI|RestyleButton :Button ${V("BtnB")})
  ${STYLE_TEXT(V("BtnAText"), "Titel", "17.0", "sGold")}
  ${STYLE_TEXT(V("BtnBText"), "Titel", "17.0", "sText")}
  ${VIS("self", "Collapsed")})`,
  });
}

// ======================================================================================================================
// Vision (§18a): Balken je 86 px, 1 s schwarz einblenden, Fragmente nacheinander unten Mitte (Cormorant 29 px, Schatten) je 1 s
// ein/aus, am Ende 1,5 s ausblenden. Show(NewFragments, NewSeconds); Ablauf über einen 0,05-s-Zeitgeber (kein Tick).
add({
  name: "WBP_AshVisionText", vars: [["Fragments", arr(TEXT)], ["Seconds", FLOAT], ["Elapsed", FLOAT], ["Playing", BOOL], ["StartTime", FLOAT]],
  funcs: [["Show", false, [["NewFragments", arr(TEXT)], ["NewSeconds", FLOAT]], []], ["Step", false, [], []]],
  tree: [["Overlay", "Root", null, DECO], IMG("Black", "Root"),
    ["SizeBox", "TopBox", "Root", { ...SIZE(null, 86), ...DECO }, AT("Fill", "Top")], IMG("TopBar", "TopBox", null),
    ["SizeBox", "BotBox", "Root", { ...SIZE(null, 86), ...DECO }, AT("Fill", "Bottom")], IMG("BotBar", "BotBox", null),
    T("Frag", "Root", "", AT("Center", "Bottom", 0, 0, 0, 150), { justification: "Center", autoWrapText: true })],
  graphs: [
    ["Show", `(fn Show (NewFragments NewSeconds)
  ${SETV("Fragments", "NewFragments")}
  ${SETV("Seconds", MAX("NewSeconds", "3.0"))}
  ${SETV("Elapsed", "0.0")}
  ${SETV("StartTime", "(Utilities|Time|GetRealTimeSeconds)")}
  ${SETV("Playing", "true")}
  ${OPACITY("self", "1.0")}
  ${OPACITY(V("Frag"), "0.0")}
  ${VIS("self", "HitTestInvisible")}
  ${TIMER("Step", "0.05")})`],
    ["Step", `(fn Step ()
  ; t: vergangene Spielzeit; Fragment k = Abschnitt (t-1)/per, Deckkraft = min(lokal, per-lokal) begrenzt auf 0..1 (je 1 s ein/aus)
  ${SETV("Elapsed", `(- (Utilities|Time|GetRealTimeSeconds) ${V("StartTime")})`)}
  (bind t ${V("Elapsed")})
  (bind nf ${MAX(`(Utilities|Array|Length ${V("Fragments")})`, "1.0")})
  (bind per (/ ${MAX(`(- ${V("Seconds")} 2.5)`, "0.5")} nf))
  ${OPACITY(V("Black"), CLAMP01("(- 1.0 t)"))}
  (bind k (Math|Float|Round (Math|Float|Clamp(Float) (- (/ (- t 1.0) per) 0.5) 0.0 (- nf 1.0))))
  (bind loc (- (- t 1.0) (* per k)))
  (if (> (Utilities|Array|Length ${V("Fragments")}) 0)
    ${SETTEXT(V("Frag"), `(Utilities|Array|Get(acopy) ${V("Fragments")} k)`)})
  ${OPACITY(V("Frag"), `(select (< t 1.0) 0.0 ${CLAMP01(MIN("loc", "(- per loc)"))})`)}
  ${OPACITY("self", `(- 1.0 ${CLAMP01(`(/ (- t (- ${V("Seconds")} 1.5)) 1.5)`)})`)}
  (if (>= t ${V("Seconds")})
    ${UNTIMER("Step")}
    ${SETV("Playing", "false")}
    ${VIS("self", "Collapsed")}))`]],
  eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${TINT(V("Black"), "(Math|Color|LinearColorBlack)")}
  ${TINT(V("TopBar"), "(Math|Color|LinearColorBlack)")}
  ${TINT(V("BotBar"), "(Math|Color|LinearColorBlack)")}
  ${STYLE_TEXT(V("Frag"), "Erzaehl", "29.0", "sText")}
  (Appearance|SetShadowOffset :self ${V("Frag")} :InShadowOffset (Math|Vector2D|MakeVector2D 1.5 1.5))
  ${VIS("self", "Collapsed")})`,
});

// ======================================================================================================================
// Tod (§12): WBP_AshDeathScreen (eigene Elemente) + WBP_AshDeathMenu (Kind UI_DeathMenu, für BP_AshHUD.DeathMenuWidgetClass):
// beim Initialisieren werden die ESRPG-Elemente ausgeblendet und der Bildschirm darübergelegt. Ablauf: 0 s Band 269 px
// (Oberkante 34 %), 0,5 s „GEFALLEN“, 1,5 s Grab-/Aufwachzeile, 3 s Knopf „Aufwachen · …“ mit „in 10 s“, nach Ablauf
// ESRPG-Respawn (Respawn_BPI wie der ESRPG-Knopf). Entsättigung: eigener PostProcess (BP_AshDeathDesaturate, ColorSaturation
// 0,2) am Kameramanager, 0,5 s einblenden, beim Respawn/Schließen entfernt – AC_AshCameraMode bleibt unberührt.
add({
  name: "WBP_AshDeathScreen", vars: [["Elapsed", FLOAT], ["StartTime", FLOAT], ["Host", W("UserWidget")], ["PP", obj("/Script/Engine.PostProcessComponent")], ["Done", BOOL]],
  funcs: [["AshWakeTexts", false, [], []], ["Begin", false, [], []], ["Step", false, [], []], ["Respawn", false, [], []], ["Cleanup", false, [], []], ["AddBlend", false, [["Weight", FLOAT]], []]],
  tree: [["Overlay", "Root", null, NOHIT],
    ["VerticalBox", "Col", "Root", NOHIT, FILL],
    ["Spacer", "TopSpace", "Col", null, FILLN(0.34)],
    ["SizeBox", "BandBox", "Col", { ...SIZE(null, 269), ...DECO }, { size: { value: 1, sizeRule: "Automatic" } }],
    ["Border", "Band", "BandBox", { ...DECO, padding: { left: 0, top: 0, right: 0, bottom: 0 } }, null, true],
    ["VerticalBox", "BandCol", "Band", DECO, CENTER],
    T("Title", "BandCol", "GEFALLEN", HC, { justification: "Center" }),
    T("GraveLine", "BandCol", "", PAD(0, 16, 0, 0, HC), { justification: "Center" }),
    T("WakeLine", "BandCol", "", PAD(0, 4, 0, 0, HC), { justification: "Center" }),
    ["VerticalBox", "Below", "Col", NOHIT, PAD(0, 26, 0, 0, HC), true],
    ["Button", "WakeBtn", "Below", null, HC, true], ["HorizontalBox", "WakeRow", "WakeBtn", DECO, CENTER],
    T("WakeText", "WakeRow", "Aufwachen", MID_V), T("CountText", "WakeRow", "in 10 s", PAD(14, 0, 0, 0, MID_V)),
    T("ElseLine", "Below", "", PAD(0, 10, 0, 0, HC), { justification: "Center" }),
    ["Spacer", "RestSpace", "Col", null, FILLN(0.66)],
    T("FootLine", "Root", "", AT("Left", "Bottom", 58, 0, 0, 42))],
  clicks: [["WakeBtn", "Respawn"]],
  graphs: [
    ["AshWakeTexts", `(fn AshWakeTexts ()
  ; Paket 7e: Aufwachpunkt aus BP_AshPlayerState (repliziert): 0 Startpunkt, 1 Bett, 2 Schlafrolle; Ort über DT_AshPlaces
  (bind ps (Utilities|Casting|CastToBP_AshPlayerState :Object (Class|Controller|GetPlayerState :self (Widget|GetOwningPlayer)))
    (:then
      (bind kind (Class|BPAshPlayerState|GetAshWakeKind :self ps))
      (bind place (Class|BFLAshUI|GetPlaceName :Location (Class|BPAshPlayerState|GetAshWakeLocation :self ps)))
      ; select hat in dieser DSL nur zwei Zweige (wahr zuerst): 0 Startpunkt, 1 Bett, 2 Schlafrolle
      (bind what (select (== kind 0) ${STR(ST("w2_start"))} (select (== kind 1) ${STR(ST("w2_bed"))} ${STR(ST("w2_bedroll"))})))
      ${SETTEXT(V("WakeLine"), `(select (== kind 0) ${ST("w2_dead_wake_start")} (select (== kind 1) ${ST("w2_dead_wake_bed")} ${ST("w2_dead_wake")}))`)}
      ; Review 7e: am Startpunkt kein Ortsname – AshWakeLocation zeigt dann noch auf den alten Schlafplatz
      ${SETTEXT(V("WakeText"), TXT(FMT("w2_dead_btn", "what")))}
      ${SETTEXT(V("ElseLine"), TXT(FMT("w2_dead_else", STR(ST("w2_start")))))}
      ${VISIF(V("ElseLine"), "(> kind 0)", "HitTestInvisible")})
    (:CastFailed)))`],
    // ACHTUNG: ab Paket 7e schreibt Tools/add_tod_grab.mjs anzeige AshWakeTexts/Begin/Step dieses Widgets neu (aus diesem Text) –
    // nach einem Lauf hier add_tod_grab.mjs anzeige wiederholen
    ["Begin", `(fn Begin ()
  ${STYLE}
  ${BORDERBRUSH(V("Band"), "Band")}
  ${SETTEXT(V("Title"), ST("w2_dead_title"))}
  ${STYLE_TEXT(V("Title"), "Titel", "95.0", "sRed")}
  (Appearance|SetShadowColorandOpacity :self ${V("Title")} :InShadowColorAndOpacity sRed)
  (Appearance|SetShadowOffset :self ${V("Title")} :InShadowOffset (Math|Vector2D|MakeVector2D 0.0 0.0))
  ; Ort des Todes (= Grab) über DT_AshPlaces; Aufwachen laut BP_AshPlayerState (Paket 7e, AshWakeTexts)
  (bind place (Class|BFLAshUI|GetPlaceName :Location (Transformation|GetActorLocation (Player|GetOwningPlayerPawn))))
  ${SETTEXT(V("GraveLine"), TXT(FMT("w2_dead_grave", STR("place"))))}
  ${STYLE_TEXT(V("GraveLine"), "Fliess", "21.0", "sText")}
  (CallFunction|AshWakeTexts)
  ${STYLE_TEXT(V("WakeLine"), "Fliess", "19.0", "sTextDim")}
  ${STYLE_TEXT(V("WakeText"), "Titel", "21.0", "sGold")}
  ${STYLE_TEXT(V("CountText"), "Fliess", "17.0", "sTextDim")}
  (Class|BFLAshUI|RestyleButton :Button ${V("WakeBtn")})
  ${STYLE_TEXT(V("ElseLine"), "Fliess", "15.0", "sTextDim")}
  ${SETTEXT(V("FootLine"), ST("w2_dead_foot"))}
  ${STYLE_TEXT(V("FootLine"), "Fliess", "15.0", "sTextDim")}
  ${OPACITY(V("Title"), "0.0")}
  ${OPACITY(V("GraveLine"), "0.0")}
  ${OPACITY(V("WakeLine"), "0.0")}
  ${OPACITY(V("Below"), "0.0")}
  ${SETV("Elapsed", "0.0")}
  ${SETV("StartTime", "(Utilities|Time|GetRealTimeSeconds)")}
  ${SETV("Done", "false")}
  ; Entsättigung: eigener unbegrenzter PostProcess am Kameramanager mit M_AshDeathDesaturate (Gewicht 0 -> 1 in 0,5 s). Der
  ; Kameramanager hat sonst keinen PostProcess; einer wird angelegt und bei jedem Tod wiederverwendet (DestroyComponent darf nur
  ; der Besitzer-Actor, darum beim Schließen nur Gewicht 0)
  (bind cm (Game|GetPlayerCameraManager :PlayerIndex 0))
  (bind found (Actor|GetComponentbyClass :self cm :ComponentClass "/Script/Engine.PostProcessComponent"))
  (if (Utilities|IsValidClass (Utilities|GetClass found))
    (bind c1 (Utilities|Casting|CastToPostProcessComponent :Object found)
      (:then
        ${SETV("PP", "c1")}
        (Class|PostProcessComponent|SetUnbound :self c1 :bUnbound true)
        (CallFunction|AddBlend :Weight 0.0))
      (:CastFailed))
    (else
      (bind pc (Game|AddComponentbyClass :self cm :Class "/Script/Engine.PostProcessComponent"))
      (bind c2 (Utilities|Casting|CastToPostProcessComponent :Object pc)
        (:then
          ${SETV("PP", "c2")}
          (Class|PostProcessComponent|SetUnbound :self c2 :bUnbound true)
          (CallFunction|AddBlend :Weight 0.0))
        (:CastFailed)))))`],
    ["Step", `(fn Step ()
  ${SETV("Elapsed", `(- (Utilities|Time|GetRealTimeSeconds) ${V("StartTime")})`)}
  (bind t ${V("Elapsed")})
  (if (< t 3.0) (CallFunction|AshWakeTexts))
  ${OPACITY(V("Title"), CLAMP01("(/ (- t 0.5) 0.4)"))}
  ${OPACITY(V("GraveLine"), CLAMP01("(/ (- t 1.5) 0.4)"))}
  ${OPACITY(V("WakeLine"), CLAMP01("(/ (- t 1.5) 0.4)"))}
  ${OPACITY(V("Below"), CLAMP01("(/ (- t 3.0) 0.4)"))}
  ${SETTEXT(V("CountText"), TXT(FMT("w2_dead_in", `(Utilities|String|ToString(Integer) (Math|Float|Round (Math|Float|Clamp(Float) (+ (- 13.0 t) 0.49) 0.0 10.0)))`)))}
  (if (Utilities|IsValidClass (Utilities|GetClass ${V("PP")}))
    (CallFunction|AddBlend :Weight ${CLAMP01("(/ t 0.5)")}))
  (if (and (>= t 13.0) (not ${V("Done")}))
    (CallFunction|Respawn)))`],
    ["Respawn", `(fn Respawn ()
  ; wie der ESRPG-Knopf BtnRespawn: Respawn_BPI am eigenen PlayerController, Todesmenü schließen
  (if (not ${V("Done")})
    ${SETV("Done", "true")}
    (CallFunction|Cleanup)
    (Interfaces|BPIPlayer|CharacterAndAttributes|RespawnBPI(Message) :self (Widget|GetOwningPlayer))
    ; nur das Menü entfernen: der Bildschirm hängt als Kind darin und muss beim nächsten Tod mit ihm zurückkommen (fz12).
    ; ponytail: liegt der Bildschirm ausnahmsweise selbst im Viewport (Menü-Wurzel kein Canvas), fehlt er ab dem zweiten Tod
    (if (Utilities|IsValidClass (Utilities|GetClass ${V("Host")}))
      (Widget|RemovefromParent :self ${V("Host")}))
    (if (not (Utilities|IsValidClass (Utilities|GetClass (Widget|GetParent :self self))))
      (Widget|RemovefromParent :self self))))`],
    ["Cleanup", `(fn Cleanup ()
  ${UNTIMER("Step")}
  (if (Utilities|IsValidClass (Utilities|GetClass ${V("PP")}))
    (CallFunction|AddBlend :Weight 0.0)))`]],
  eventgraph: `(event UserInterface|EventConstruct
  (CallFunction|Begin)
  ${TIMER("Step", "0.05")})

(event UserInterface|EventDestruct
  (CallFunction|Cleanup))`,
});
add({
  name: "WBP_AshDeathMenu", parent: `${ESRPG_UI}/Menus/UI_DeathMenu.UI_DeathMenu_C`,
  vars: [["Screen", obj(CLS("WBP_AshDeathScreen"))]], funcs: [["AshBuild", false, [], []]],
  graphs: [["AshBuild", `(fn AshBuild ()
  ; Weg A (Entscheidung 0008): ESRPG-Elemente bleiben im Baum (Knöpfe, Animation), werden ausgeblendet; der Ash-Bildschirm liegt
  ; vollflächig im Wurzel-Canvas (ist die Wurzel kein Canvas: eigener Viewport-Eintrag, das ESRPG-Menü selbst wird eingeklappt,
  ; damit seine Knöpfe Hauptmenü/Beenden nicht unsichtbar klickbar bleiben). Nur einmal je Menü (OnInitialized): ESRPG
  ; BP_HUD_Game.CreateDeathMenu legt beim nächsten Tod DASSELBE Menü wieder in den Viewport; der Bildschirm bleibt dann als Kind
  ; im Canvas und startet über sein eigenes EventConstruct neu (Respawn entfernt nur das Menü, Abnahme fz12 09.10.). Wurzel über FindRoot(BtnRespawn): EntryOf kennt UI_DeathMenu nicht,
  ; darum lief bis 09.10. immer der Viewport-Weg
  (bind scr (UserInterface|CreateWidget :Class "${CLS("WBP_AshDeathScreen")}" :OwningPlayer (Widget|GetOwningPlayer)))
  (Class|WBPAshDeathScreen|SetHost :self scr :Host self)
  ${SETV("Screen", "scr")}
  (bind root (Utilities|Casting|CastToCanvasPanel :Object (Class|BFLAshUI|FindRoot :Widget (Variables|UI_DeathMenu|GetBtnRespawn)))
    (:then
      (for c (Widget|Panel|GetAllChildren :self root)
        ${VIS("c", "Collapsed")})
      (bind sl (CanvasPanel|AddChildtoCanvas :self root :Content scr))
      (Layout|CanvasSlot|SetAnchors :self sl :InAnchors (Utilities|Struct|MakeAnchors :Minimum (Math|Vector2D|MakeVector2D 0.0 0.0) :Maximum (Math|Vector2D|MakeVector2D 1.0 1.0)))
      (Layout|CanvasSlot|SetOffsets :self sl :InOffset (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0)))
    (:CastFailed
      (UserInterface|Viewport|AddtoViewport :self scr :ZOrder 60)
      ${VIS("self", "Collapsed")})))`]],
  eventgraph: `(event UserInterface|EventOnInitialized
  (CallFunction|AshBuild))`,
});

// ======================================================================================================================
// Am Boden (§12, Paket 7e): Mitte unten „noch 24 s“ + „Ein Mitspieler kann dich aufhelfen (E halten)“ + Fortschritt des Helfers.
// Ohne AC_AshDowned (Komponente mit Tag AshDowned) nie sichtbar; 7e ruft ShowDowned(Seconds, Progress) / HideDowned.
add({
  name: "WBP_AshDowned", vars: [["Active", BOOL], ["Found", BOOL]],
  funcs: [["ShowDowned", false, [["Seconds", FLOAT], ["Progress", FLOAT]], []], ["ShowHelping", false, [["Progress", FLOAT]], []], ["ShowGivingUp", false, [["Progress", FLOAT]], []], ["HideDowned", false, [], []], ["Watch", false, [], []]],
  tree: [["Overlay", "Root", null, DECO], ...BOX("Box", "Root", AT("Center", "Bottom", 0, 0, 0, 230), 18),
    T("TimeText", "BoxCol", "noch 24 s", HC, { justification: "Center" }), T("HelpText", "BoxCol", "", PAD(0, 6, 0, 8, HC), { justification: "Center" }),
    ["SizeBox", "HelpBarBox", "BoxCol", { ...SIZE(300, 8), ...DECO }, HC], ["ProgressBar", "HelpBar", "HelpBarBox", { ...DECO, percent: 0 }, null, true]],
  graphs: [
    ["ShowDowned", `(fn ShowDowned (Seconds Progress)
  ${SETV("Active", "true")}
  ${SETTEXT(V("TimeText"), TXT(FMT("w2_vote_left", INT_S(MAX("Seconds", "0.0")))))}
  ${SETTEXT(V("HelpText"), ST("w2_downed_help2"))}
  (Progress|SetPercent :self ${V("HelpBar")} :InPercent ${CLAMP01("Progress")})
  ${VIS("self", "HitTestInvisible")})`],
    ["ShowHelping", `(fn ShowHelping (Progress)
  ; Handtest S7even 10.10.: der Helfer sah nicht, dass er gerade aufhilft -> derselbe Kasten mit „Aufhelfen …“ und Balken
  ${SETV("Active", "true")}
  ${SETTEXT(V("TimeText"), ST("w2_reviving"))}
  ${SETTEXT(V("HelpText"), ST("w2_reviving_help"))}
  (Progress|SetPercent :self ${V("HelpBar")} :InPercent ${CLAMP01("Progress")})
  ${VIS("self", "HitTestInvisible")})`],
    ["ShowGivingUp", `(fn ShowGivingUp (Progress)
  ; Handtest S7even 11.10.: beim Aufgeben (Leertaste halten) derselbe Balken wie beim Aufhelfen
  ${SETV("Active", "true")}
  ${SETTEXT(V("TimeText"), ST("w2_giving_up"))}
  ${SETTEXT(V("HelpText"), ST("w2_giving_up_help"))}
  (Progress|SetPercent :self ${V("HelpBar")} :InPercent ${CLAMP01("Progress")})
  ${VIS("self", "HitTestInvisible")})`],
    ["HideDowned", `(fn HideDowned () ${SETV("Active", "false")} ${VIS("self", "Collapsed")})`],
    // ACHTUNG: ab Paket 7e schreibt Tools/add_tod_grab.mjs anzeige Watch neu (aus diesem Text) und stellt den Takt auf 0,1 s –
    // nach einem Lauf hier add_tod_grab.mjs anzeige wiederholen
    ["Watch", `(fn Watch ()
  ; Paket 7e: liest AC_AshDowned der eigenen Figur (repliziert: bDowned, DownedStart = Serverzeit, ReviveProgress)
  (bind dn (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass "/Game/Ash/Systems/Combat/AC_AshDowned.AC_AshDowned_C"))
    (:then
      (if (Class|ACAshDowned|GetDowned :self dn)
        (bind left (- (Class|ACAshDowned|GetDownedSeconds :self dn) (- (GameState|GetServerWorldTimeSeconds :self (Game|GetGameState)) (Class|ACAshDowned|GetDownedStart :self dn))))
        (bind held (Class|ACAshDowned|GetGiveUpHeld :self dn))
        (if (and (> held 0.0) (< held 100.0))
          (CallFunction|ShowGivingUp :Progress (/ held (Math|Float|Max(Float) (Class|ACAshDowned|GetGiveUpSeconds :self dn) 0.1)))
          (else
            (CallFunction|ShowDowned :Seconds left :Progress (Class|ACAshDowned|GetReviveProgress :self dn))))
        (else
          ; Helfer (Handtest 10.10.): hat die eigene Figur in den letzten 0,4 s einen Liegenden angestupst -> dessen Fortschritt zeigen
          (bind tgt (Class|ACAshDowned|GetHelpTarget :self dn))
          (if (and (Utilities|IsValidClass (Utilities|GetClass tgt))
                   (< (- (Utilities|Time|GetGameTimeinSeconds) (Class|ACAshDowned|GetHelpSeen :self dn)) 0.4))
            (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self tgt :ComponentClass "/Game/Ash/Systems/Combat/AC_AshDowned.AC_AshDowned_C")
              (:then
                (bind tdn (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self tgt :ComponentClass "/Game/Ash/Systems/Combat/AC_AshDowned.AC_AshDowned_C")))
                (CallFunction|ShowHelping :Progress (Class|ACAshDowned|GetReviveProgress :self tdn)))
              (:CastFailed
                (CallFunction|HideDowned)))
            (else
              (CallFunction|HideDowned))))))
    (:CastFailed
      (CallFunction|HideDowned))))`]],
  eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${BOX_STYLE("Box")}
  ${STYLE_TEXT(V("TimeText"), "Titel", "27.0", "sRed")}
  ${SETTEXT(V("HelpText"), ST("w2_downed_help"))}
  ${STYLE_TEXT(V("HelpText"), "Fliess", "17.0", "sText")}
  (Class|BFLAshUI|RestyleBar :Bar ${V("HelpBar")})
  (Progress|SetFillColorandOpacity :self ${V("HelpBar")} :InColor sXP)
  (CallFunction|HideDowned)
  ${TIMER("Watch", "0.1")})`,
});

// ======================================================================================================================
// Setz-Hinweis (§10): nur während der ESRPG-Platzierung (BP_BuildingComponent.BuildingObject gültig): Name des Teils,
// „noch n im Stapel“, Tasten Klick Setzen · Mausrad Drehen · Esc Abbrechen (ESRPG: HotbarMainAction = linke Maustaste,
// BuildingInput = Mausrad; Abnahme fz7 09.10.); Flaggen-Zeile rot nur mit CanBuildHere (Paket 8, Soft).
add({
  name: "WBP_AshPlaceHint", vars: [["FlagBlocked", BOOL]],
  funcs: [["Refresh", false, [], []], ["SetInfo", false, [["PartName", TEXT], ["Count", INT], ["Blocked", BOOL]], []]],
  tree: [["Overlay", "Root", null, DECO], ...BOX("Box", "Root", AT("Center", "Bottom", 0, 0, 0, 190), 16),
    T("NameText", "BoxCol", "Bauteil", HC, { justification: "Center" }), T("StackText", "BoxCol", "", PAD(0, 2, 0, 8, HC), { justification: "Center" }),
    ["HorizontalBox", "Keys", "BoxCol", DECO, HC, true],
    T("FlagText", "BoxCol", "", PAD(0, 8, 0, 0, HC), { justification: "Center", visibility: "Collapsed" })],
  graphs: [
    ["SetInfo", `(fn SetInfo (PartName Count Blocked)
  ${SETTEXT(V("NameText"), UP("PartName"))}
  ${SETTEXT(V("StackText"), TXT(FMT("w2_place_stack", ISTR("Count"))))}
  ${VISIF(V("StackText"), "(>= Count 0)", "HitTestInvisible")}
  ${SETV("FlagBlocked", "Blocked")}
  ${VISIF(V("FlagText"), "Blocked", "HitTestInvisible")})`],
    ["Refresh", `(fn Refresh ()
  ; ESRPG-Platzierung: Bauteil am Mauszeiger = BuildingObject der BuildingComponent (am PlayerController); Name aus der
  ; Spalte Name der Bauzeile (DT_BuildingObjects) – 28.10. Handtest: vorher Zeilenname (BUILDING_ASH_PRIM_DOORFRAME)
  (bind bc (Utilities|Casting|CastToBP_BuildingComponent :Object (Actor|GetComponentbyClass :self (Widget|GetOwningPlayer) :ComponentClass ${BUILD_C}))
    (:then
      (bind obj (BuildingComponent|Other|GetBuildingObject :self bc))
      (if (Utilities|IsValidClass (Utilities|GetClass obj))
        (bind (dtbl row) (Utilities|Struct|BreakDataTableRowHandle (Class|BPBuildingBaseObject|GetBuildingObjectHandle obj)))
        (bind info (Utilities|GetDataTableRow :DataTable "${DT_BUILD}" :RowName row)
          (:then
            (bind (bHandle bName bClass bIcon bDesc bMesh bDestr bDur bDmg bSockets bCorr bBp bUpObj bUpBp bRepBp bRepF bRot bHandles)
              (Utilities|Struct|BreakSTRBuildingObjectSettings info))
            ${SETTEXT(V("NameText"), UP("bName"))}
            ${VIS("self", "HitTestInvisible")})
          (:RowNotFound
            ${SETTEXT(V("NameText"), UP(TXT("(Utilities|String|ToString(Name) row)")))}
            ${VIS("self", "HitTestInvisible")}))
        (else ${VIS("self", "Collapsed")})))
    (:CastFailed ${VIS("self", "Collapsed")})))`]],
  eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${BOX_STYLE("Box")}
  ${STYLE_TEXT(V("NameText"), "Titel", "21.0", "sText")}
  ${STYLE_TEXT(V("StackText"), "Fliess", "15.0", "sTextDim")}
  ${SETTEXT(V("FlagText"), ST("w2_place_flag"))}
  ${STYLE_TEXT(V("FlagText"), "Fliess", "15.0", "sRed")}
  (Widget|Panel|ClearChildren :self ${V("Keys")})
  ${KEYHINT(V("Keys"), ST("key_name_click"), ST("key_place"))}
  ${KEYHINT(V("Keys"), ST("key_name_wheel"), ST("key_rotate"))}
  ${KEYHINT(V("Keys"), TXT('"Esc"'), ST("w2_key_cancel"))}
  ${VIS("self", "Collapsed")}
  ${TIMER("Refresh", "0.1")})`,
});

// ======================================================================================================================
// Hammer-Menü (§10): Kasten mit Aufheben · Zerstören · Aufwerten · Reparieren (Tastenhinweise) und „gibt zurück: …“ aus dem
// Rückgabe-Rezept (BP_BuildingComponent.AshRefundRows/AshRefundRecipes, Chat „Tests“). Liegt über dem ESRPG-UI_MalletMenu
// (Phase B blendet es mit MalletMenuIsOpen ein und setzt SetTarget).
add({
  name: "WBP_AshMalletMenu", vars: [],
  funcs: [["SetTarget", false, [["PartName", TEXT], ["Refund", TEXT]], []], ["MakeLine", false, [["Text", TEXT]], [["Line", W("TextBlock")]]]],
  tree: [["Overlay", "Root", null, DECO], ...BOX("Box", "Root", AT("Center", "Center", 420, 0, 0, 0), 20),
    T("NameText", "BoxCol", "Bauteil"), ["VerticalBox", "Acts", "BoxCol", DECO, PAD(0, 10, 0, 10), true],
    ...[0, 1, 2, 3].map(i => ["HorizontalBox", `Act${i}`, "Acts", DECO, PAD(0, 3, 0, 3), true]),
    T("RefundText", "BoxCol", "", null, { autoWrapText: true })],
  graphs: [["MakeLine", `(fn MakeLine (Text)
  ; Mausfeld-Beschriftung wie im ESRPG-Hammermenü (keine eigenen Tasten)
  ${STYLE}
  (bind t (Game|ConstructObjectfromClass :Class "/Script/UMG.TextBlock" :self (Game|GetGameInstance)))
  (Widget|SetText(Text) :self t :InText Text)
  ${STYLE_TEXT("t", "Fliess", "17.0", "sText")}
  (return t))`], ["SetTarget", `(fn SetTarget (PartName Refund)
  ${SETTEXT(V("NameText"), UP("PartName"))}
  ${SETTEXT(V("RefundText"), TXT(FMT("w2_mallet_refund", STR("Refund"))))}
  ${VISIF(V("RefundText"), `(> (Utilities|String|Len ${STR("Refund")}) 0)`, "HitTestInvisible")})`]],
  eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${BOX_STYLE("Box")}
  ${STYLE_TEXT(V("NameText"), "Titel", "21.0", "sText")}
  ${STYLE_TEXT(V("RefundText"), "Fliess", "17.0", "sGold")}
  ${["w2_mallet_pickup", "w2_mallet_destroy", "key_rotate", "w2_mallet_upgrade"].map((k, i) =>
    `(Widget|Panel|ClearChildren :self ${V(`Act${i}`)})
  (bind t${i} (CallFunction|MakeLine :Text ${ST(k)}))
  (Widget|AddChildtoHorizontalBox :self ${V(`Act${i}`)} :Content t${i})`).join("\n  ")})`,
});

// ======================================================================================================================
// Kiste und Beute (§11): links „Rucksack“ + Gewicht + Raster (Slot) + Sortieren, Mitte Tauschknopf (Hex), rechts Behältername
// + Restzeit (nur DestroyTime > 0) + Raster (Slot) + „Alles nehmen“ gold (ESRPG TakeAllFromContainer). Raster hängt Phase B um.
add({
  name: "WBP_AshLootFrame", vars: [["Container", obj("/Script/Engine.Actor")]],
  funcs: [["Setup", false, [["ContainerName", TEXT], ["Grave", BOOL], ["RestSeconds", FLOAT]], []], ["TakeAll", false, [], []]],
  tree: [["Overlay", "Root", null, NOHIT], IMG("Shade", "Root"),
    ["HorizontalBox", "Cols", "Root", NOHIT, PAD(77, 120, 77, 120, FILL)],
    ...BOX("LeftBox", "Cols", GROW, 22),
    ["HorizontalBox", "LeftHead", "LeftBoxCol", NOHIT], T("LeftTitle", "LeftHead", "RUCKSACK", GROW), T("WeightText", "LeftHead", "", MID_V),
    ["NamedSlot", "LeftSlot", "LeftBoxCol", NOHIT, { ...PAD(0, 12, 0, 12), ...GROW }, true],
    ["HorizontalBox", "LeftBtns", "LeftBoxCol", NOHIT], ...BTN("BtnStoreAll", "LeftBtns", "Alles einlagern"), ...BTN("BtnSort", "LeftBtns", "Sortieren", PAD(12, 0, 0, 0)),
    ["SizeBox", "SwapBox", "Cols", { ...SIZE(58, 58), ...NOHIT }, PAD(18, 0, 18, 0, MID_V)], ["Button", "BtnSwap", "SwapBox", null, null, true], IMG("SwapIcon", "BtnSwap", PAD(10, 10, 10, 10, FILL)),
    ...BOX("RightBox", "Cols", GROW, 22),
    ["HorizontalBox", "RightHead", "RightBoxCol", NOHIT], T("RightTitle", "RightHead", "TRUHE", GROW), T("RestText", "RightHead", "", MID_V),
    T("GraveHead", "RightBoxCol", "", null, { visibility: "Collapsed" }),
    ["NamedSlot", "RightSlot", "RightBoxCol", NOHIT, { ...PAD(0, 12, 0, 12), ...GROW }, true],
    ["HorizontalBox", "RightBtns", "RightBoxCol", NOHIT, { horizontalAlignment: "HAlign_Right" }], ...BTN("BtnTakeAll", "RightBtns", "Alles nehmen")],
  clicks: [["BtnTakeAll", "TakeAll"]],
  graphs: [
    ["Setup", `(fn Setup (ContainerName Grave RestSeconds)
  ${SETTEXT(V("RightTitle"), UP("ContainerName"))}
  ${SETTEXT(V("GraveHead"), ST("w2_loot_grave_head"))}
  ${VISIF(V("GraveHead"), "Grave", "HitTestInvisible")}
  ${SETTEXT(V("RestText"), TXT(FMT("w2_loot_rest", INT_S("(/ RestSeconds 60.0)"))))}
  ${VISIF(V("RestText"), "(> RestSeconds 0.0)", "HitTestInvisible")})`],
    ["TakeAll", `(fn TakeAll ()
  ; ESRPG-Transfer: TakeAllFromContainer am PlayerController (Server-RPC im PlayerManager)
  (Interfaces|BPIPlayer|ItemsAndResources|TakeAllfromContainerBPI(Message) :self (Widget|GetOwningPlayer)))`]],
  eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${SETBRUSH(V("Shade"), "Band")}
  ${OPACITY(V("Shade"), "0.4")}
  ${BOX_STYLE("LeftBox")}
  ${BOX_STYLE("RightBox")}
  ${SETTEXT(V("LeftTitle"), UP(ST("tab_backpack")))}
  ${STYLE_TEXT(V("LeftTitle"), "Titel", "21.0", "sText")}
  ${STYLE_TEXT(V("WeightText"), "Fliess", "15.0", "sTextDim")}
  ${STYLE_TEXT(V("RightTitle"), "Titel", "21.0", "sText")}
  ${STYLE_TEXT(V("RestText"), "Fliess", "15.0", "sTextDim")}
  ${STYLE_TEXT(V("GraveHead"), "Fliess", "15.0", "sTextDim")}
  ${SETTEXT(V("BtnStoreAllText"), ST("w2_loot_store_all"))}
  ${SETTEXT(V("BtnSortText"), ST("key_sort"))}
  ${SETTEXT(V("BtnTakeAllText"), ST("key_take_all"))}
  ${["BtnStoreAll", "BtnSort", "BtnTakeAll", "BtnSwap"].map(b => `(Class|BFLAshUI|RestyleButton :Button ${V(b)})`).join("\n  ")}
  ${STYLE_TEXT(V("BtnStoreAllText"), "Titel", "17.0", "sText")}
  ${STYLE_TEXT(V("BtnSortText"), "Titel", "17.0", "sText")}
  ${STYLE_TEXT(V("BtnTakeAllText"), "Titel", "17.0", "sGold")}
  ${SETBRUSH(V("SwapIcon"), "Hex")}
  ${TINT(V("SwapIcon"), "sGold")}
  ; „Alles einlagern“ und Tausch brauchen eine ESRPG-Funktion je Stapel bzw. einen markierten Stapel (Phase B) – bis dahin aus
  ${VIS(V("BtnStoreAll"), "Collapsed")}
  ${VIS(V("BtnSwap"), "Collapsed")}
  (CallFunction|Setup :ContainerName ${ST("w2_chest")} :Grave false :RestSeconds 0.0))`,
});

// ======================================================================================================================
// Handel (§9): links eigenes Raster (Slot), rechts Kasten mit Eckmarken: Münzen links, „Name · Händler“ rechts, Händlerraster (Slot);
// Fußzeile „Leer Verkaufen · Enter Kaufen · F Sortieren · Esc Zurück“. ESRPG UI_TradeList hängt Phase B in TradeSlot.
add({
  name: "WBP_AshTradeFrame", vars: [],
  funcs: [["Setup", false, [["TraderName", TEXT], ["Coins", INT]], []]],
  tree: [["Overlay", "Root", null, NOHIT], IMG("Shade", "Root"),
    ["VerticalBox", "Body", "Root", NOHIT, PAD(77, 90, 77, 42, FILL)],
    T("TitleText", "Body", "HANDEL", PAD(0, 0, 0, 18, HC)),
    ["HorizontalBox", "Cols", "Body", NOHIT, GROW],
    ["NamedSlot", "OwnSlot", "Cols", NOHIT, GROW, true],
    ...BOX("TradeBox", "Cols", { ...GROW, ...PAD(36, 0, 0, 0) }, 22),
    ["HorizontalBox", "TradeHead", "TradeBoxCol", NOHIT],
    ["SizeBox", "CoinBox", "TradeHead", { ...SIZE(22, 22), ...DECO }, MID_V], IMG("CoinIcon", "CoinBox", null),
    T("CoinText", "TradeHead", "0", { ...PAD(8, 0, 0, 0, MID_V), ...GROW }), T("NameText", "TradeHead", "Händler", MID_V),
    ["NamedSlot", "TradeSlot", "TradeBoxCol", NOHIT, { ...PAD(0, 12, 0, 0), ...GROW }, true],
    ["HorizontalBox", "Footer", "Body", NOHIT, PAD(0, 12, 0, 0, { horizontalAlignment: "HAlign_Right" }), true]],
  graphs: [["Setup", `(fn Setup (TraderName Coins)
  ${SETTEXT(V("NameText"), TXT(CAT(STR("TraderName"), '" · "', STR(ST("w2_trade_role")))))}
  ${SETTEXT(V("CoinText"), TXT(ISTR("Coins")))})`]],
  eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${SETBRUSH(V("Shade"), "Band")}
  ${OPACITY(V("Shade"), "0.4")}
  ${BOX_STYLE("TradeBox")}
  ${SETTEXT(V("TitleText"), UP(ST("win_trade")))}
  ${STYLE_TEXT(V("TitleText"), "Titel", "31.0", "sText")}
  ${SETTEX(V("CoinIcon"), ICON("Muenze"))}
  ${TINT(V("CoinIcon"), "sGold")}
  ${STYLE_TEXT(V("CoinText"), "Titel", "21.0", "sGold")}
  ${STYLE_TEXT(V("NameText"), "Fliess", "19.0", "sText")}
  (Widget|Panel|ClearChildren :self ${V("Footer")})
  ${KEYHINT(V("Footer"), ST("key_name_space"), ST("key_sell"))}
  ${KEYHINT(V("Footer"), TXT('"Enter"'), ST("key_buy"))}
  ${KEYHINT(V("Footer"), TXT('"F"'), ST("key_sort"))}
  ${KEYHINT(V("Footer"), TXT('"Esc"'), ST("key_back"))})`,
});

// ======================================================================================================================
// Zauberbuch (§13): WBP_AshSpellList (768 px: Spalten Zauber · Stufe · Welt-Mana · Dauer, 3 Gruppen Gold, bekannte mit Siegel,
// unbekannte gedimmt mit Schloss) + WBP_AshSpellCard (Eckmarken, ≥ 461 px, Siegel im Ring 134 px, Name, zwei Sätze, Tabelle,
// Knopf „Auf Platz 6 legen“). Daten: ST_AshSpellInfo (<SpellID>.<Feld>, _ids) aus Tools/ash_tables/ash_spell_info.csv.
// Reihenfolge der CSV = Anzeige; Gruppenköpfe stehen vor Zeile 0, 2, 4. Heilung = ESRPG DT_Items_Abilities Spell_Healing ->
// DT_Abilities Ability_Healing (Manakosten 10) -> DT_StatusEffects Effect_Healing (5 % Leben/s, 5 s), am 08.10. ausgelesen.
add({
  name: "WBP_AshSpellCard", vars: [["SpellID", STRING]],
  funcs: [["ShowSpell", false, [["ID", STRING]], []]],
  tree: [["SizeBox", "Size", null, { ...MINW(461), ...NOHIT }], ...BOX("Card", "Size", FILL, 28),
    ["SizeBox", "RingBox", "CardCol", { ...SIZE(134, 134), ...DECO }, HC], ["Overlay", "RingStack", "RingBox", DECO],
    IMG("Ring", "RingStack"), IMG("Sigil", "RingStack", PAD(28, 28, 28, 28, FILL)),
    T("NameText", "CardCol", "Zauber", PAD(0, 14, 0, 6, HC), { justification: "Center" }),
    T("DescText", "CardCol", "", PAD(0, 0, 0, 14), { autoWrapText: true }),
    ...["Level", "Mana", "Effect", "Draw", "Found"].flatMap(k => [["HorizontalBox", `R${k}`, "CardCol", DECO, PAD(0, 3, 0, 3)],
      T(`L${k}`, `R${k}`, k, GROW), T(`V${k}`, `R${k}`, "–", null, { justification: "Right" })]),
    ...BTN("BtnSlot", "CardCol", "Auf Platz 6 legen", PAD(0, 16, 0, 0, HC))],
  graphs: [["ShowSpell", `(fn ShowSpell (ID)
  ${STYLE}
  ${SETV("SpellID", "ID")}
  (bind known (> (Utilities|String|FindSubstring :SearchIn ${STR(SPK(CAT("ID", '".Known"')))} :Substring "true") -1))
  ${SETTEXT(V("NameText"), SPK(CAT("ID", '".Name"')))}
  ${SETTEXT(V("DescText"), SPK(CAT("ID", '".Desc"')))}
  ${SETTEXT(V("VLevel"), SPK(CAT("ID", '".Level"')))}
  ${SETTEXT(V("VMana"), SPK(CAT("ID", '".WorldMana"')))}
  ${SETTEXT(V("VEffect"), SPK(CAT("ID", '".Effect"')))}
  ${SETTEXT(V("VDraw"), SPK(CAT("ID", '".Draw"')))}
  ${SETTEXT(V("VFound"), SPK(CAT("ID", '".FoundAt"')))}
  (if known
    ${SETBRUSH(V("Sigil"), "Medallion")}
    ${TINT(V("Sigil"), "sText")}
    (else
      ${SETTEX(V("Sigil"), ICON("Schloss"))}
      ${TINT(V("Sigil"), "sTextDim")}))
  ${OPACITY(V("Card"), "(select known 1.0 0.7)")}
  ; „Auf Platz 6 legen“: ESRPG weist Fähigkeiten über UI_SpellBook/UI_AbilityItemSlot per Ziehen zu; eine Zuweisungsfunktion gibt
  ; es nicht -> Knopf bleibt aus (Paket 10)
  ${VIS(V("BtnSlot"), "Collapsed")})`]],
  eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${BOX_STYLE("Card")}
  ${SETBRUSH(V("Ring"), "Ring")}
  ${TINT(V("Ring"), "sGold")}
  ${STYLE_TEXT(V("NameText"), "Titel", "29.0", "sText")}
  ${STYLE_TEXT(V("DescText"), "Erzaehl", "19.0", "sText")}
  ${[["Level", "w2_col_level"], ["Mana", "w2_col_mana"], ["Effect", "w2_effect"], ["Draw", "w2_draw"], ["Found", "w2_found"]].map(([k, s]) =>
    `${SETTEXT(V(`L${k}`), ST(s))}
  ${STYLE_TEXT(V(`L${k}`), "Fliess", "15.0", "sTextDim")}
  ${STYLE_TEXT(V(`V${k}`), "Fliess", "15.0", "sText")}`).join("\n  ")}
  ${SETTEXT(V("BtnSlotText"), ST("w2_to_slot"))}
  ${STYLE_TEXT(V("BtnSlotText"), "Titel", "17.0", "sGold")}
  (Class|BFLAshUI|RestyleButton :Button ${V("BtnSlot")}))`,
});
{
  const rows = [0, 1, 2, 3, 4, 5];
  const head = (k, parent) => T(`Group${k}`, parent, "GRUPPE", PAD(0, k ? 16 : 0, 0, 4));
  const row = i => [["Button", `RowBtn${i}`, "Rows", null, PAD(0, 2, 0, 2), true], ["HorizontalBox", `Row${i}`, `RowBtn${i}`, DECO, FILL, true],
    ["SizeBox", `IconBox${i}`, `Row${i}`, { ...SIZE(26, 26), ...DECO }, MID_V], IMG(`Icon${i}`, `IconBox${i}`, null),
    T(`Name${i}`, `Row${i}`, "Zauber", { ...PAD(12, 0, 0, 0, MID_V), ...GROW }),
    ["SizeBox", `LvBox${i}`, `Row${i}`, { ...SIZE(90, null), ...DECO }, MID_V], T(`Lv${i}`, `LvBox${i}`, "–"),
    ["SizeBox", `ManaBox${i}`, `Row${i}`, { ...SIZE(130, null), ...DECO }, MID_V], T(`Mana${i}`, `ManaBox${i}`, "–"),
    ["SizeBox", `DurBox${i}`, `Row${i}`, { ...SIZE(110, null), ...DECO }, MID_V], T(`Dur${i}`, `DurBox${i}`, "–")];
  add({
    name: "WBP_AshSpellList", vars: [["Ids", arr(STRING)], ["Sel", INT]],
    funcs: [["Refresh", false, [], []], ["Select", false, [["Index", INT]], []], ...rows.map(i => [`Sel${i}`, false, [], []])],
    tree: [["HorizontalBox", "Root", null, NOHIT],
      ["SizeBox", "ListBox", "Root", { ...SIZE(768, null), ...NOHIT }, PAD(0, 0, 36, 0)],
      ["VerticalBox", "Rows", "ListBox", NOHIT, null, true],
      ["HorizontalBox", "Cols", "Rows", DECO, PAD(38, 0, 0, 8)],
      T("ColName", "Cols", "ZAUBER", GROW), ["SizeBox", "ColLvBox", "Cols", { ...SIZE(90, null), ...DECO }], T("ColLv", "ColLvBox", "STUFE"),
      ["SizeBox", "ColManaBox", "Cols", { ...SIZE(130, null), ...DECO }], T("ColMana", "ColManaBox", "WELT-MANA"),
      ["SizeBox", "ColDurBox", "Cols", { ...SIZE(110, null), ...DECO }], T("ColDur", "ColDurBox", "DAUER"),
      head(0, "Rows"), ...row(0), ...row(1), head(1, "Rows"), ...row(2), ...row(3), head(2, "Rows"), ...row(4), ...row(5),
      ["NamedSlot", "BookSlot", "Rows", { visibility: "Collapsed" }, PAD(0, 12, 0, 0), true],
      ["SizeBox", "CardBox", "Root", { ...SIZE(520, null), ...NOHIT }, null],
      ["/Game/Ash/UI/Windows/WBP_AshSpellCard.WBP_AshSpellCard_C", "Card", "CardBox", null, null, true],
      ["HorizontalBox", "Footer", "Rows", NOHIT, PAD(0, 18, 0, 0), true]],
    clicks: rows.map(i => [`RowBtn${i}`, `Sel${i}`]),
    graphs: [
      ...rows.map(i => [`Sel${i}`, `(fn Sel${i} () (CallFunction|Select :Index ${i}))`]),
      ["Refresh", `(fn Refresh ()
  ; Zeilen aus ST_AshSpellInfo; bekannt = Known „true“ (Paket 10: gelernte ESRPG-Fähigkeit aus UI_SpellBook/GetAbilityItemSlots)
  ${STYLE}
  ${SETV("Ids", `(Utilities|String|ParseIntoArray :SourceString ${STR(SPK('"_ids"'))} :Delimiter "," :CullEmptyStrings true)`)}
  (bind n (Utilities|Array|Length ${V("Ids")}))
  ${rows.map(i => `(if (< ${i} n)
    (bind id${i} (Utilities|Array|Get(acopy) ${V("Ids")} ${i}))
    (bind known${i} (> (Utilities|String|FindSubstring :SearchIn ${STR(SPK(CAT(`id${i}`, '".Known"')))} :Substring "true") -1))
    ${SETTEXT(V(`Name${i}`), SPK(CAT(`id${i}`, '".Name"')))}
    ${SETTEXT(V(`Lv${i}`), SPK(CAT(`id${i}`, '".Level"')))}
    ${SETTEXT(V(`Mana${i}`), SPK(CAT(`id${i}`, '".WorldMana"')))}
    ${SETTEXT(V(`Dur${i}`), SPK(CAT(`id${i}`, '".Duration"')))}
    (if known${i}
      ${SETBRUSH(V(`Icon${i}`), "Medallion")}
      ${TINT(V(`Icon${i}`), "sGold")}
      (else
        ${SETTEX(V(`Icon${i}`), ICON("Schloss"))}
        ${TINT(V(`Icon${i}`), "sTextDim")}))
    ${OPACITY(V(`Row${i}`), `(select known${i} 1.0 0.5)`)}
    ${VIS(V(`RowBtn${i}`), "Visible")}
    (else ${VIS(V(`RowBtn${i}`), "Collapsed")}))`).join("\n  ")}
  ${[0, 1, 2].map(k => `(if (< ${k * 2} n)
    ${SETTEXT(V(`Group${k}`), UP(SPK(CAT(`(Utilities|Array|Get(acopy) ${V("Ids")} ${k * 2})`, '".Group"'))))})`).join("\n  ")})`],
      ["Select", `(fn Select (Index)
  ${STYLE}
  ${SETV("Sel", "Index")}
  ${rows.map(i => TEXTCOLOR(V(`Name${i}`), `(select (== Index ${i}) sGold sText)`)).join("\n  ")}
  (if (< Index (Utilities|Array|Length ${V("Ids")}))
    (Class|WBPAshSpellCard|ShowSpell :self ${V("Card")} :ID (Utilities|Array|Get(acopy) ${V("Ids")} Index))))`]],
    eventgraph: `(event UserInterface|EventConstruct
  ${STYLE}
  ${[["ColName", "w2_col_spell"], ["ColLv", "w2_col_level"], ["ColMana", "w2_col_mana"], ["ColDur", "w2_col_dur"]].map(([w, s]) =>
    `${SETTEXT(V(w), UP(ST(s)))}
  ${STYLE_TEXT(V(w), "Titel", "15.0", "sTextDim")}`).join("\n  ")}
  ${[0, 1, 2].map(k => STYLE_TEXT(V(`Group${k}`), "Titel", "17.0", "sGold")).join("\n  ")}
  ${rows.map(i => `(Class|BFLAshUI|RestyleButton :Button ${V(`RowBtn${i}`)})
  ${STYLE_TEXT(V(`Name${i}`), "Fliess", "19.0", "sText")}
  ${STYLE_TEXT(V(`Lv${i}`), "Fliess", "17.0", "sTextDim")}
  ${STYLE_TEXT(V(`Mana${i}`), "Fliess", "17.0", "sTextDim")}
  ${STYLE_TEXT(V(`Dur${i}`), "Fliess", "17.0", "sTextDim")}`).join("\n  ")}
  (Widget|Panel|ClearChildren :self ${V("Footer")})
  ${KEYHINT(V("Footer"), TXT('"Esc"'), ST("key_back"))}
  (CallFunction|Refresh)
  (CallFunction|Select :Index 0))`,
  });
}

// ---------- Plan schreiben und im Editor ausführen ----------
// Phase B (--phaseB, nur mit hud-frei): Bedingungstext für Dialog-Antworten (Regel 0006), in BFL_AshUI angehängt, damit Paket 12
// ihn nutzen kann: SKILL.<Name>.<Stufe> -> „NAHKAMPF 3“, ITEM.<Zeile>.<n> -> Gegenstand (Zeilenname ohne „Ash_“), sonst leer
const DESCRIBE = `(fn DescribeCondition (ConditionsID)
  (bind parts (Utilities|String|ParseIntoArray :SourceString ConditionsID :Delimiter "." :CullEmptyStrings true))
  (if (< (Utilities|Array|Length parts) 3)
    (return ${TXT('""')}))
  (bind kind (Utilities|Array|Get(acopy) parts 0))
  (bind name (Utilities|Array|Get(acopy) parts 1))
  (if (> (Utilities|String|FindSubstring :SearchIn kind :Substring "SKILL") -1)
    (return ${UP(TXT(CAT(STR(STK(CAT('"w2_skill_"', "(Utilities|String|ToLower name)"))), '" "', "(Utilities|Array|Get(acopy) parts 2)")))}))
  (if (> (Utilities|String|FindSubstring :SearchIn kind :Substring "ITEM") -1)
    (return ${UP(TXT('(Utilities|String|Replace :SourceString name :From "Ash_" :To "")'))}))
  (return ${TXT('""')}))`;
// Phase B in WBP_AshHUD: nur NEUE Funktionen, Variablen und Konsolen-Ereignisse (keine Task-4-Funktion wird neu geschrieben).
// ShowVision(Fragments, Seconds): Paket 10 ruft es über VisionStart; HUD aus (SetCinematic) während der Vision, danach Meldung.
const MGR = `(Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self (Widget|GetOwningPlayer) :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent.BP_PlayerManagerComponent_C"))`;
const HUD_PLAN = {
  vars: [["VisionWidget", obj(CLS("WBP_AshVisionText"))], ["VoteWidget", obj(CLS("WBP_AshVote"))], ["AshTmpTexts", arr(TEXT)], ["AshTmpInts", arr(INT)]],
  funcs: [["ShowVision", false, [["Fragments", arr(TEXT)], ["Seconds", FLOAT]], []], ["VisionEnd", false, [], []],
    ["ShowVoteBox", false, [["Question", TEXT], ["Options", arr(TEXT)], ["EndTime", FLOAT], ["Votes", arr(INT)]], []],
    ["AshTestVisionRun", false, [], []], ["AshTestVoteRun", false, [], []]],
  events: [["AshTestVision", "AshTestVisionRun"], ["AshTestVote", "AshTestVoteRun"]],
  graphs: [
    ["ShowVision", `(fn ShowVision (Fragments Seconds)
  (bind vw (UserInterface|CreateWidget :Class "${CLS("WBP_AshVisionText")}" :OwningPlayer (Widget|GetOwningPlayer)))
  (Variables|Default|SetVisionWidget vw)
  (UserInterface|Viewport|AddtoViewport :self vw :ZOrder 70)
  (Class|WBPAshVisionText|Show :self vw :NewFragments Fragments :NewSeconds Seconds)
  (CallFunction|SetCinematic :On true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "VisionEnd" :Time Seconds :bLooping false))`],
    ["VisionEnd", `(fn VisionEnd ()
  (CallFunction|SetCinematic :On false)
  (if (Utilities|IsValidClass (Utilities|GetClass (Variables|Default|GetVisionWidget)))
    (Widget|RemovefromParent :self (Variables|Default|GetVisionWidget)))
  (bind manager ${MGR}
    (:then
      (Class|BPPlayerManagerComponent|AddEventMessage(Client) :self manager :Text ${ST("msg_journal_new")} :TextColor (Math|Color|LinearColorWhite)))
    (:CastFailed)))`],
    ["ShowVoteBox", `(fn ShowVoteBox (Question Options EndTime Votes)
  ; Abstimmungskasten (Paket 12 ruft es aus AC_AshVote; ein Kasten je Spieler, wiederverwendet)
  (if (not (Utilities|IsValidClass (Utilities|GetClass (Variables|Default|GetVoteWidget))))
    (bind vb (UserInterface|CreateWidget :Class "${CLS("WBP_AshVote")}" :OwningPlayer (Widget|GetOwningPlayer)))
    (Variables|Default|SetVoteWidget vb)
    (UserInterface|Viewport|AddtoViewport :self vb :ZOrder 65))
  (Class|WBPAshVote|ShowVote :self (Variables|Default|GetVoteWidget) :Question Question :NewOptions Options :NewEndTime EndTime :NewVotes Votes))`],
    ["AshTestVisionRun", `(fn AshTestVisionRun ()
  ; Konsole „ke * AshTestVision“: Vorführung mit drei Fragmenten, 12 s
  (Utilities|Array|Clear (Variables|Default|GetAshTmpTexts))
  ${['"Asche fällt wie Schnee."', '"Ein Siegel bricht."', '"Jemand ruft deinen Namen."'].map(t => `(Utilities|Array|Add (Variables|Default|GetAshTmpTexts) ${TXT(t)})`).join("\n  ")}
  (CallFunction|ShowVision :Fragments (Variables|Default|GetAshTmpTexts) :Seconds 12.0))`],
    ["AshTestVoteRun", `(fn AshTestVoteRun ()
  ; Konsole „ke * AshTestVote“: Vorführung, 42 s, erster Spieler dafür
  (Utilities|Array|Clear (Variables|Default|GetAshTmpTexts))
  (Utilities|Array|Add (Variables|Default|GetAshTmpTexts) ${TXT('"Ja"')})
  (Utilities|Array|Add (Variables|Default|GetAshTmpTexts) ${TXT('"Nein"')})
  (Utilities|Array|Clear (Variables|Default|GetAshTmpInts))
  (Utilities|Array|Add (Variables|Default|GetAshTmpInts) 0)
  (CallFunction|ShowVoteBox :Question ${TXT('"Weiterziehen zum Fort?"')} :Options (Variables|Default|GetAshTmpTexts)
    :EndTime (+ (GameState|GetServerWorldTimeSeconds (Game|GetGameState)) 42.0) :Votes (Variables|Default|GetAshTmpInts)))`]],
};
// ---------- Fix-Runde 1 (Phase B): Fertigkeiten-Fenster, Zauberbuch-Reiter, Setz-Hinweis/Am-Boden/Hammer im HUD, Schläfer-Meldung ----
// Neue Funktionen AshSync (aus CurrentWindow, 0,1 s), AshBuild2, AshBindKeys, OnSkillsKey, AshSleepNote. Einschübe (je eine Zeile):
//   CurrentWindow: (CallFunction|AshSync) am Anfang; else-Zweig liefert Fertigkeiten, solange AshWindowOpen
//   OpenWindowByKey: im Schließen-Zweig AshWindowOpen = false
//   OpenSkills (Platzhalter aus Task 2 „Paket 9 verdrahtet hier das Öffnen“): öffnet jetzt das Ash-Fenster
const WL = n => `(Utilities|Enum|LiteralenumE_AshWindow "NewEnumerator${["None", "Inventar", "Fertigkeiten", "Tagebuch", "Karte", "Herstellen", "Handel", "Bauen", "Beute", "Dialog", "Einstellungen", "Berufe", "Zauberbuch"].indexOf(n)}")`;
const OPENW = "(Variables|Default|GetOpenWindow)";
const ISW = n => `(Utilities|Enum|Equal(Enum) ${OPENW} ${WL(n)})`;
const CANVAS_ADD = (w, z) => `(bind sl_${w} (CanvasPanel|AddChildtoCanvas :self (Variables|Default|GetHudCanvas) :Content ${w}))
  (Layout|CanvasSlot|SetAnchors :self sl_${w} :InAnchors (Utilities|Struct|MakeAnchors :Minimum (Math|Vector2D|MakeVector2D 0.0 0.0) :Maximum (Math|Vector2D|MakeVector2D 1.0 1.0)))
  (Layout|CanvasSlot|SetOffsets :self sl_${w} :InOffset (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))
  (Layout|CanvasSlot|SetZOrder :self sl_${w} :InZOrder ${z})`;
const CURRENT_WINDOW = sync => `(fn CurrentWindow ()
  ; offenes Fenster aus den ESRPG-Zuständen (UI_HUD, Kategorie State); Fertigkeiten ist ein Ash-Fenster (AshWindowOpen, Task 5)
  ${sync ? "(CallFunction|AshSync)" : ""}
  (if (Variables|State|GetDialogueIsOpen)
    (return ${WL("Dialog")})
    (elif (Variables|State|GetTradeIsOpen)
      (return ${WL("Handel")})
      (elif (and (Variables|State|GetContainerIsOpen) (Variables|State|GetCraftingIsOpen))
        (return ${WL("Herstellen")})
        (elif (Variables|State|GetContainerIsOpen)
          (return ${WL("Beute")})
          (elif (Variables|State|GetInventoryIsOpen)
            (return (select (Variables|Default|GetCraftView) ${WL("Herstellen")} ${WL("Inventar")}))
            (elif (Variables|State|GetJournalIsOpen)
              (return ${WL("Tagebuch")})
              (elif (and (Variables|State|GetMapIsOpen) (Variables|State|GetMapEnabled))
                (return ${WL("Karte")})
                (else
                  (return ${sync ? `(select (Variables|Default|GetAshWindowOpen) ${WL("Fertigkeiten")} ${WL("None")})` : WL("None")}))))))))))`;
const OPEN_BY_KEY = ins => `(fn OpenWindowByKey (Window)
  ; Fenstertaste bei offenem Fenster: das eigene Fenster schließt, ein anderes wechselt – wie ESRPG bei I/J/M
  (if (Utilities|Enum|Equal(Enum) Window ${OPENW})
    ${ins ? "(Variables|Default|SetAshWindowOpen false)" : ""}
    (Interfaces|BPIPlayer|HUD|CloseHUDBPI(Message) :self (Widget|GetOwningPlayer))
    (else
      (switch Utilities|FlowControl|Switch|SwitchonE_AshWindow Window
        (:NewEnumerator1
          (CallFunction|CloseCurrent)
          (Interfaces|BPIPlayer|Interactions|OpenInventoryBPI(Message) :self (Widget|GetOwningPlayer)))
        (:NewEnumerator2
          (CallFunction|OpenSkills))
        (:NewEnumerator3
          (CallFunction|CloseCurrent)
          (Interfaces|BPIPlayer|HUD|OpenJournalBPI(Message) :self (Widget|GetOwningPlayer)))
        (:NewEnumerator4
          (CallFunction|CloseCurrent)
          (Interfaces|BPIPlayer|HUD|OpenMapBPI(Message) :self (Widget|GetOwningPlayer)))))))`;
const SV = v => `(Variables|Default|Get${v})`;
const VALIDV = v => `(Utilities|IsValidClass (Utilities|GetClass ${SV(v)}))`;
const FIX1 = {
  vars: [["AshWindowOpen", BOOL], ["AshSpellPlaced", BOOL], ["AshSkillsShown", BOOL], ["AshKeysBound", BOOL], ["AshBuilt2", BOOL], ["AshSleepSeen", INT],
    ["SkillsWidget", obj(CLS("WBP_AshSkillsWindow"))], ["SpellList", obj(CLS("WBP_AshSpellList"))], ["PlaceHint", obj(CLS("WBP_AshPlaceHint"))],
    ["DownedWidget", obj(CLS("WBP_AshDowned"))], ["MalletWidget", obj(CLS("WBP_AshMalletMenu"))]],
  funcs: ["AshSync", "AshBuild2", "AshBindKeys", "OnSkillsKey", "AshSleepNote"],
  graphs: [
    ["OnSkillsKey", `(fn OnSkillsKey ()
  ; Taste K ohne offenes Fenster (Action AshSkills; mit offenem Fenster nimmt HandleKey die Taste)
  (CallFunction|OpenWindowByKey :Window ${WL("Fertigkeiten")}))`],
    ["AshBindKeys", `(fn AshBindKeys ()
  (Variables|Default|SetAshKeysBound true)
  (Input|ListenforInputAction :ActionName "AshSkills" :EventType "IE_Pressed" :bConsume false :Callback (EventDispatchers|CreateEvent)))`],
    ["AshBuild2", `(fn AshBuild2 ()
  ; einmal je HUD: Fertigkeiten-Fenster, Setz-Hinweis, Am-Boden, Hammer-Kasten in die HUD-Leinwand; Zauberbuch in Reiter 2 des
  ; Inventar-Rahmens (Task 4: FrameInv, Seite 1 = P1Left/P1Right; P1Left mit dem Platzhalter wird eingeklappt)
  (Variables|Default|SetAshBuilt2 true)
  (bind pc (Widget|GetOwningPlayer))
  (bind sk (UserInterface|CreateWidget :Class "${CLS("WBP_AshSkillsWindow")}" :OwningPlayer pc))
  (Variables|Default|SetSkillsWidget sk)
  ${CANVAS_ADD("sk", 1)}
  ${VIS("sk", "Collapsed")}
  (bind ph (UserInterface|CreateWidget :Class "${CLS("WBP_AshPlaceHint")}" :OwningPlayer pc))
  (Variables|Default|SetPlaceHint ph)
  ${CANVAS_ADD("ph", 0)}
  (bind dw (UserInterface|CreateWidget :Class "${CLS("WBP_AshDowned")}" :OwningPlayer pc))
  (Variables|Default|SetDownedWidget dw)
  ${CANVAS_ADD("dw", 0)}
  (bind mw (UserInterface|CreateWidget :Class "${CLS("WBP_AshMalletMenu")}" :OwningPlayer pc))
  (Variables|Default|SetMalletWidget mw)
  ${CANVAS_ADD("mw", 0)}
  ${VIS("mw", "Collapsed")}
  (bind sp (UserInterface|CreateWidget :Class "${CLS("WBP_AshSpellList")}" :OwningPlayer pc))
  (Variables|Default|SetSpellList sp))`],
    ["AshSleepNote", `(fn AshSleepNote ()
  ; Meldung „Mara schläft · 1 von 3“ bei allen, sobald die Schläferliste (BP_AshGameState, Paket 6) wächst
  (bind gs (Utilities|Casting|CastToBP_AshGameState :Object (Game|GetGameState))
    (:then
      (bind sleepers (Class|BPAshGameState|GetSleepingPlayers :self gs))
      (bind n (Utilities|Array|Length sleepers))
      (if (> n ${SV("AshSleepSeen")})
        (bind ps (Utilities|Array|Get(acopy) sleepers (- n 1)))
        (Other|AddEventMessage :Text ${TXT(CAT("(PlayerState|GetPlayerName :self ps)", '" "', FMT("msg_sleeping", ISTR("n"), ISTR("(Utilities|Array|Length (Class|GameStateBase|GetPlayerArray :self gs))"))))}
          :TextColor (Math|Color|LinearColorWhite)))
      (Variables|Default|SetAshSleepSeen n))
    (:CastFailed)))`],
    ["AshSync", `(fn AshSync ()
  ; alle 0,1 s aus CurrentWindow: einmal aufbauen, Taste K binden, Fertigkeiten-Fenster dem offenen Fenster folgen lassen (HUD aus,
  ; Mauszeiger frei), Hammer-Kasten mit dem ESRPG-Hammermenü, Schläfer-Meldung
  (if (not ${SV("AshBuilt2")})
    (if ${VALIDV("HudCanvas")}
      (CallFunction|AshBuild2)))
  (if (not ${SV("AshKeysBound")})
    (CallFunction|AshBindKeys))
  ; Zauberbuch in Reiter 2 des Inventar-Rahmens, sobald Task 4 die Rahmen angelegt hat (EnsureFrames beim ersten Fenster)
  (if (and (not ${SV("AshSpellPlaced")}) (and ${VALIDV("FrameInv")} ${VALIDV("SpellList")}))
    (Variables|Default|SetAshSpellPlaced true)
    (CallFunction|Fill :Holder (Class|WBPAshWindowFrame|GetP1Right :self ${SV("FrameInv")}) :Content ${SV("SpellList")})
    ${VIS(`(Class|WBPAshWindowFrame|GetP1LeftBox :self ${SV("FrameInv")})`, "Collapsed")})
  (bind pc (Widget|GetOwningPlayer))
  (bind isSkills ${ISW("Fertigkeiten")})
  ; ein ESRPG-Fenster öffnet sich, während Fertigkeiten offen ist -> das Ash-Fenster gibt ab
  (if (and isSkills (or (or (Variables|State|GetInventoryIsOpen) (Variables|State|GetJournalIsOpen)) (or (Variables|State|GetMapIsOpen) (Variables|State|GetContainerIsOpen))))
    (Variables|Default|SetAshWindowOpen false))
  (if (and ${VALIDV("SkillsWidget")} (and isSkills (not ${SV("AshSkillsShown")})))
    (Variables|Default|SetAshSkillsShown true)
    (Class|WBPAshSkillsWindow|Refresh :self ${SV("SkillsWidget")})
    ${VIS(SV("SkillsWidget"), "Visible")}
    (CallFunction|SetCinematic :On true)
    (Class|PlayerController|SetShowMouseCursor :self pc :bShowMouseCursor true)
    (Input|SetInputModeGameAndUI :PlayerController pc)
    (Widget|SetKeyboardFocus :self self))
  (if (and ${VALIDV("SkillsWidget")} (and (not isSkills) ${SV("AshSkillsShown")}))
    (Variables|Default|SetAshSkillsShown false)
    ${VIS(SV("SkillsWidget"), "Collapsed")}
    (if ${ISW("None")}
      (CallFunction|SetCinematic :On false)
      (Class|PlayerController|SetShowMouseCursor :self pc :bShowMouseCursor false)
      (Input|SetInputModeGameOnly :PlayerController pc)))
  (if ${VALIDV("MalletWidget")}
    ${VISIF(SV("MalletWidget"), "(Variables|State|GetMalletMenuIsOpen)", "HitTestInvisible")})
  (CallFunction|AshSleepNote))`],
    ["OpenSkills", `(fn OpenSkills ()
  ; Fertigkeiten (Task 5): Ash-Fenster ohne ESRPG-Zustand – offenes ESRPG-Fenster schließen, AshWindowOpen setzen; CurrentWindow
  ; liefert dann Fertigkeiten, AshSync zeigt WBP_AshSkillsWindow
  (CallFunction|CloseCurrent)
  (Variables|Default|SetAshWindowOpen true))`],
    ["OpenWindowByKey", OPEN_BY_KEY(true)],
    ["CurrentWindow", CURRENT_WINDOW(true)]],
  restore: { CurrentWindow: CURRENT_WINDOW(false), OpenWindowByKey: OPEN_BY_KEY(false) },
  bindKey: ["AshBindKeys", "OnSkillsKey"],
};
const plan = { fix1: ONLY.includes("--fix1") ? FIX1 : null, only: ONLY.filter(x => !x.startsWith("--")), phaseB: ONLY.includes("--phaseB"), hud: ONLY.includes("--hud") ? HUD_PLAN : null,
  describeCondition: DESCRIBE, assets };
writeFileSync("G:/Game/Ash/Saved/ash_windows2_plan.json", JSON.stringify(plan, null, 1));
console.log(`${TAG} Plan: ${assets.map(a => a.name).join(", ")}`);
if (process.env.PLAN_ONLY) process.exit(0);
let out = "";
for (let i = 0; i < 6; i++) {
  try { out = execFileSync(PY, ["G:/Game/Tools/ue_remote.py", "G:/Game/Tools/setup_windows2.py", "--project", "Ash", "--timeout", "900"], { maxBuffer: 1 << 26 }).toString(); break; }
  catch (e) { out = (e.stdout || "").toString() + (e.stderr || "").toString(); if (/ERGEBNIS|Skript fehlgeschlagen/.test(out)) break; console.log(`${TAG} Editor nicht erreichbar, neuer Versuch ${i + 1}`); }
}
console.log(out.split(/\r?\n/).filter(l => l.includes(TAG) || /Error|Fehler|Traceback/.test(l)).join("\n"));
