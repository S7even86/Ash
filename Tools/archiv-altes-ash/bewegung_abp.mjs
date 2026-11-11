// Kopf (rpc/call/info/pin/idx/link) aus gasp_bewegung.mjs.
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
  // harmlose Meldungen der Vorschaubild-Figur nach dem Kompilieren der Spielfigur (Lehre 14.10., Tools/add_kampf.mjs)
  if (res.json.result?.isError && c.split("\n").filter(Boolean).every(z => /Attempted to access TRASH_|Accessed None trying to read .*BP_AshPlayerCharacter/.test(z))) return null;
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const link = async (a, ao, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ao.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });

// Eigene Bewegung (Plan docs/superpowers/plans/2026-10-12-eigene-bewegung-survival-pack.md), Blueprint-Schritte per DSL.
// Aufruf (Ash-Editor offen, kein Play): node Tools/bewegung_abp.mjs <schritt>
// Bau-Reihenfolge: haltung_var, bewegung, ducken_weiche, fussik_aus (ABP_AshBewegung); haltung, einbau, reihenfolge_raus (Körper/Figur)
// Hilfen: lesen [bp], typen <filter> (G=Graph), dsl <graph-pfad>, wege <regex>, suche <bp> <titel>
const ABP = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshBewegung.ABP_AshBewegung";
const BODY = "/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH.ABP_AshPlayer_MH";
const step = process.argv[2];

async function lesen(bp = ABP) {
  const blueprint = { refPath: bp };
  console.log("VARS", JSON.stringify(await call("list_variables", { blueprint })));
  for (const g of ["EventGraph", "AnimGraph"]) {
    const nodes = await call("find_nodes", { graph: { refPath: `${bp}:${g}` }, title: "" });
    console.log(g, nodes.length, nodes.map(n => n.refPath.split(".").pop()).join(" "));
  }
  try { console.log(await call("read_graph_dsl", { graph: { refPath: `${bp}:EventGraph` } })); } catch (e) { console.log("DSL", e.message.slice(0, 300)); }
}

// Werte wie das Demo-ABP, Quelle Ash-Figur; Haltung aus dem Körper-ABP (eine Quelle: AshHaltung 0 bloß, 1 einhändig,
// 2 zweihändig, 3 ESRPG-Arme -> Beine wie bloß). Angriff/Rolle bleiben false (kommen als ESRPG-Montagen im Körper-ABP).
const AshUpdateCode = (haltung, extra = "") => `(fn AshUpdate ()
  (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)
    (:then
      (bind ch (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)))
      (bind cmc (Class|Character|GetCharacterMovement :self ch))
      (bind vel (Transformation|GetVelocity :self ch))
      (bind speed (Math|Vector|VectorLengthXY vel))
      (bind haltung ${haltung})
      (Variables|Default|SetVelocity vel)
      (Variables|Default|SetGroundSpeed(Length) speed)
      (Variables|Default|SetShouldMove (and (> speed 3.0) (> (Math|Vector|VectorLength (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self cmc)) 0.0)))
      (Variables|Default|SetDirection(Degree) (Animation|CalculateDirection :Velocity vel :BaseRotation (Transformation|GetActorRotation :self ch)))
      (Variables|Default|SetIsinAir (AI|Components|NavMovement|IsFalling :self cmc))
      (Variables|Default|SetIsRun (> speed 550.0))
      (Variables|Default|SetIsOneHanded (== haltung 1))
      (Variables|Default|SetIsTwoHanded (== haltung 2))
      ; 20.10. (Handtest Befund 2, check_bogen erstladen_diag): Haltung 4 (Bogen) gab CurrentWeapon 4 – im Paket undefiniert, die Hände sprangen
      ; im Bild des Ausrüstens 70 cm nach hinten-oben, bevor der Bogen-Zweig überblendet war. Mit Bogen gilt im Paket „bloß“ (0).
      (Variables|Default|SetCurrentWeapon (select (== haltung 3) 0 haltung))   ; 20.10. spät: Haltung-4-Umleitung wieder raus (brachte gegen den Sprung nichts)
      ${extra}
      (Variables|Default|SetAshIsCrouching (AI|Components|NavMovement|IsCrouching :self cmc)))))`;
async function bewegung() {
  const blueprint = { refPath: ABP };
  const vars = await call("list_variables", { blueprint });
  if (!vars.includes("AshIsCrouching")) await call("add_variable", { blueprint, name: "AshIsCrouching", type_name: "bool" });
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  if (!graphs.includes("AshUpdate")) await call("add_function_graph", { blueprint, graph_name: "AshUpdate" });
  const graph = { refPath: `${ABP}:AshUpdate` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: AshUpdateCode(`(Class|ABPAshPlayerMH|GetAshHaltung :self (Utilities|Casting|CastToABP_AshPlayer_MH :Object (Components|SkeletalMesh|GetAnimInstance :self (Animation|GetOwningComponent))))`) });
  // EventGraph: Demo-Logik weg; die Locomotion-Marken (setzen Is Locomotion für die Übergänge) bleiben
  const eg = { refPath: `${ABP}:EventGraph` };
  for (const n of await call("find_nodes", { graph: eg, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: eg, code: `(event EventBlueprintUpdateAnimation (DeltaTimeX)
  (CallFunction|AshUpdate))

` });
  // Marken-Ereignisse kennt die DSL nur über die volle Kennung -> erst anlegen, dann Rumpf per DSL in Hilfsfunktionen
  for (const [ev, val] of [["LocomotionTrue", "true"], ["LocomotionFalse", "false"]]) {
    const g = `Ash${ev}`;
    if (!(await call("list_graphs", { blueprint })).map(x => x.refPath.split(":").pop()).includes(g)) await call("add_function_graph", { blueprint, graph_name: g });
    const fg = { refPath: `${ABP}:${g}` };
    for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph: fg, code: `(fn ${g} ()
  (Variables|Default|SetIsLocomotion ${val}))` });
    const e = await call("create_node", { graph: eg, type_id: `AddAnimNotifyEvent|EventAnimNotify_${ev}`, pos: { x: 0, y: ev.endsWith("True") ? 300 : 500 } });
    const c = await call("create_node", { graph: eg, type_id: `CallFunction|${g}`, pos: { x: 400, y: ev.endsWith("True") ? 300 : 500 } });
    const [ei, ci] = await Promise.all([e, c].map(info));
    await link(e, ei, ei.output_pins.find(p => p.type_id === "exec" || /then/i.test(p.name)).name, c, ci, ci.input_pins.find(p => p.type_id === "exec" || /execute/i.test(p.name)).name);
  }
  for (const v of ["BP Third Person Character"]) if (vars.includes(v)) await call("delete_variable", { blueprint, name: v }).catch(e => console.log("delete_variable:", e.message.slice(0, 200)));
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW bewegung: EventGraph liest die Ash-Figur, kompiliert");
  console.log(await call("read_graph_dsl", { graph }));
  console.log(await call("read_graph_dsl", { graph: eg }));
}

// Ducken: zwischen Zustands-Maschine und Slot (Montagen + Fuß-Ausgleich wirken auch geduckt).
// Haltung über zwei Bool-Weichen (Is Two Handed / Is One Handed) statt BlendPosesByInt (bräuchte einen dritten Eingang).
async function ducken_weiche() {
  const blueprint = { refPath: ABP };
  const graph = { refPath: `${ABP}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const slot = nodes.find(n => /AnimGraphNode_Slot_0$/.test(n.refPath));
  const si = await info(slot);
  const fed = si.input_pins.find(p => p.name === "Source").connected_pins[0].node;
  if (/BlendListByBool/.test(fed.refPath)) { console.log("ASH-BEW ducken_weiche: schon eingebaut"); return; }
  const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  const crouch = await make("Animation|Blends|BlendPosesbybool", -500, 400);
  const two = await make("Animation|Blends|BlendPosesbybool", -900, 400);
  const one = await make("Animation|Blends|BlendPosesbybool", -1300, 500);
  const bs = {};
  for (const [h, y] of [["2H", 300], ["1H", 500], ["BH", 700]]) bs[h] = await make(`Animation|BlendSpaces|BlendspacePlayer'BS_AshDucken_${h}'`, -1800, y);
  const g = {};
  for (const v of ["AshIsCrouching", "IsTwoHanded", "IsOneHanded"]) g[v] = await make(`Variables|Default|Get${v}`, -1100, 200);
  const [ci, ti, oi] = await Promise.all([crouch, two, one].map(info));
  await link(fed, await info(fed), (await info(fed)).output_pins[0].name, crouch, ci, "BlendPose_1");   // falsch = stehend
  await link(two, ti, ti.output_pins[0].name, crouch, ci, "BlendPose_0");                               // wahr = geduckt
  await link(crouch, ci, ci.output_pins[0].name, slot, si, "Source");
  await link(bs["2H"], await info(bs["2H"]), (await info(bs["2H"])).output_pins[0].name, two, ti, "BlendPose_0");
  await link(one, oi, oi.output_pins[0].name, two, ti, "BlendPose_1");
  await link(bs["1H"], await info(bs["1H"]), (await info(bs["1H"])).output_pins[0].name, one, oi, "BlendPose_0");
  await link(bs["BH"], await info(bs["BH"]), (await info(bs["BH"])).output_pins[0].name, one, oi, "BlendPose_1");
  for (const [v, n, ni] of [["AshIsCrouching", crouch, ci], ["IsTwoHanded", two, ti], ["IsOneHanded", one, oi]])
    await link(g[v], await info(g[v]), (await info(g[v])).output_pins[0].name, n, ni, "bActiveValue");
  for (const h of ["2H", "1H", "BH"]) {
    const bi = await info(bs[h]);
    console.log("ASH-BEW BS-Pins", h, bi.input_pins.map(p => p.name).join(","));
    const dir = await make("Variables|Default|GetDirection(Degree)", -2200, 0);
    const spd = await make("Variables|Default|GetGroundSpeed(Length)", -2200, 100);
    await link(dir, await info(dir), (await info(dir)).output_pins[0].name, bs[h], bi, "X");
    await link(spd, await info(spd), (await info(spd)).output_pins[0].name, bs[h], bi, "Y");
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW ducken_weiche: eingebaut, kompiliert");
}

// Körper-ABP: AshHaltung jedes Bild aus ESRPGs Stance (Werte gelesen 12.10.: COMMON 0, SWORD 1, TOOL 2, STONE 7, SPEAR 8,
// TWO_HANDED 9, POLEARM 10, TORCH 16). 0 bloß, 1 einhändig, 2 zweihändig, 3 = ESRPG-Arme (Bogen, Schaufel, Essen, ...).
// AshFindPuppet behält Namen und Aufrufstelle, sucht aber keine Puppe mehr. Blocken/Zielen laufen in ESRPGs Haltungsschicht
// (Block-Schleife setzt IsBlocking) -> dann auch bei Haltung 1/2 die ESRPG-Arme (kampf_bew 12.10.).
const ONE = [1, 2, 7, 16], TWO = [8, 9, 10];
async function haltung() {
  const fg = { refPath: `${BODY}:AshFindPuppet` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  const eq = n => `(Utilities|Enum|Equal(Enum) (Variables|Default|GetStance) (Utilities|Enum|BytetoEnumE_Stance ${n}))`;
  const any = ns => ns.map(eq).reduce((a, b) => `(or ${a} ${b})`);   // DSL-or nimmt genau 2 Argumente
  await call("write_graph_dsl", { graph: fg, code: `(fn AshFindPuppet ()
  (Variables|Default|SetAshUseStanceLayer (Variables|Default|GetIsMontagePlaying))
  (Variables|Default|SetAshHaltung (select ${eq(0)} 0 (select ${any(ONE)} 1 (select ${any(TWO)} 2 3))))
  (Variables|Default|SetAshHasItem (or (== (Variables|Default|GetAshHaltung) 3) (or (Variables|Default|GetShouldBlocking) (Variables|Default|GetShouldAiming)))))` });
  await call("compile_blueprint", { blueprint: { refPath: BODY }, warnings_as_errors: false });
  console.log(await call("read_graph_dsl", { graph: fg }));
}

// Körper-ABP: RetargetPoseFromMesh (GASP-Puppe) raus, Linked Anim Graph ABP_AshBewegung speist den Zwischenspeicher
// 'GASPPose' (Name bleibt, damit Schwimm-Weiche/Arm-Schicht unverändert bleiben). Tag 'AshBewegung' setzt bewegung_setup.py tag.
async function einbau() {
  const graph = { refPath: `${BODY}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const rt = nodes.find(n => /RetargetPoseFromMesh/.test(n.refPath));
  if (!rt) { console.log("ASH-BEW einbau: schon eingebaut"); return; }
  const rti = await info(rt);
  const target = rti.output_pins[0].connected_pins[0].node;      // SaveCachedPose 'GASPPose'
  const ti = await info(target);
  for (const p of rti.input_pins) for (const c of p.connected_pins || []) if (!/AnimGraphNode/.test(c.node.refPath)) await call("delete_node", { node: c.node });
  await call("delete_node", { node: rt });
  const lag = await call("create_node", { graph, type_id: "Animation|LinkedAnimGraphs|ABP_AshBewegung-LinkedAnimGraph", pos: rti.position });
  const li = await info(lag);
  console.log("ASH-BEW Linked-Pins", li.input_pins.map(p => p.name).join(","), "->", target.refPath.split(".").pop());
  await link(lag, li, li.output_pins[0].name, target, ti, ti.input_pins[0].name);
  await call("compile_blueprint", { blueprint: { refPath: BODY }, warnings_as_errors: false });
  console.log("ASH-BEW einbau: Linked Anim Graph statt Puppe, kompiliert");
}

// AshGASPMove (Figur): nur den Puppen-Reihenfolge-Aufruf entfernen, Ausführungs-Kette dahinter schließen; Souls-Drehung bleibt.
const CHAR = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
async function reihenfolge_raus() {
  const graph = { refPath: `${CHAR}:AshGASPMove` };
  const nodes = await call("find_nodes", { graph, title: "" });
  let tick = null;
  for (const n of nodes) { const i = await info(n); if (/AddTickPrerequisiteComponent/.test(i.type_id)) tick = [n, i]; }
  if (!tick) { console.log("ASH-BEW reihenfolge_raus: schon entfernt"); return; }
  const [tn, ti] = tick;
  const execIn = ti.input_pins.find(p => p.type_id === "exec" || p.name === "execute").connected_pins?.[0];
  const execOut = ti.output_pins.find(p => p.type_id === "exec" || p.name === "then").connected_pins?.[0];
  for (const p of ti.input_pins) for (const c of p.connected_pins || []) {
    const ci = await info(c.node);
    if (/GASPPuppet/.test(ci.type_id)) await call("delete_node", { node: c.node });
  }
  await call("delete_node", { node: tn });
  if (execIn && execOut) await call("connect_pins", { output_pin: execIn, input_pin: execOut });
  await call("compile_blueprint", { blueprint: { refPath: CHAR }, warnings_as_errors: false });
  console.log("ASH-BEW reihenfolge_raus: entfernt, Kette", !!execIn, !!execOut);
}

// Fuß-Ausgleich des Pakets (Control Rig, tastet den Boden ab) überbrücken: Slot -> Ausgang direkt; Knoten bleibt liegen
async function fussik_aus() {
  const graph = { refPath: `${ABP}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const root = nodes.find(n => /AnimGraphNode_Root_0$/.test(n.refPath));
  const slot = nodes.find(n => /AnimGraphNode_Slot_0$/.test(n.refPath));
  const [ri, si] = await Promise.all([root, slot].map(info));
  if (/Slot_0$/.test(ri.input_pins[0].connected_pins?.[0]?.node?.refPath ?? "")) { console.log("ASH-BEW fussik_aus: schon überbrückt"); return; }
  await link(slot, si, si.output_pins[0].name, root, ri, ri.input_pins[0].name);
  await call("compile_blueprint", { blueprint: { refPath: ABP }, warnings_as_errors: false });
  console.log("ASH-BEW fussik_aus: Control Rig überbrückt");
}

// ---- Teilprojekt A: Jess-Schicht (Kopie von ABP_AshPlayer_MH): Eingang = Paket-Pose statt Linked Anim Graph;
// ESRPGs Haltungs-Schicht bei Montagen nur für Haltung 3 oder Montagen außerhalb der Paket-Kanäle (StateSlot/DefaultSlot/UpperBody),
// z. B. Jess-Werkzeuge im Kanal Shooting bis Teilprojekt B (sonst kein Treffer am Baum, 12.10.)
const SCHICHT = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshJessSchicht.ABP_AshJessSchicht";
// Paket-Haltung ohne ESRPG-Aufgabe: Ausgang = Paket-Pose (Eingang) unverändert; sonst legte der Blick-Versatz-Teil ESRPGs Haltungs-
// pose über die Arme (Fackel hing, Armdrehung wirkungslos, Handtest 12.10.)
async function schicht_direkt() {
  const graph = { refPath: `${SCHICHT}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const root = nodes.find(n => /AnimGraphNode_Root_0$/.test(n.refPath));
  const ri = await info(root);
  const src = ri.input_pins[0].connected_pins[0];
  const si = await info(src.node);
  if (/BlendListByBool/.test(src.node.refPath) && si.input_pins.some(p => p.name === "bActiveValue" && (p.connected_pins || []).length)) {
    const gv = await info(si.input_pins.find(p => p.name === "bActiveValue").connected_pins[0].node);
    if (/AshPaketDirekt/.test(gv.type_id)) {
      // Quelle muss 'MainPose' sein (hinter dem Kanal StateSlot), nicht 'GASPPose' (davor) – sonst fehlen Paket-Angriffe (12.10.)
      const cur = si.input_pins.find(p => p.name === "BlendPose_0").connected_pins[0].node;
      if (/GASPPose/.test((await info(cur)).type_id)) {
        await call("delete_node", { node: cur });
        const use = await call("create_node", { graph, type_id: "Animation|CachedPoses|Usecachedpose'MainPose'", pos: { x: 100, y: -300 } });
        const ui = await info(use);
        await link(use, ui, ui.output_pins[0].name, src.node, si, "BlendPose_0");
        console.log("ASH-BEW schicht_direkt: Quelle auf MainPose umgestellt");
      } else console.log("ASH-BEW schicht_direkt: schon eingebaut");
      return;
    }
  }
  const sw = await call("create_node", { graph, type_id: "Animation|Blends|BlendPosesbybool", pos: { x: 400, y: -200 } });
  const use = await call("create_node", { graph, type_id: "Animation|CachedPoses|Usecachedpose'MainPose'", pos: { x: 100, y: -300 } });
  const g = await call("create_node", { graph, type_id: "Variables|Default|GetAshPaketDirekt", pos: { x: 100, y: -400 } });
  const [swi, ui, gi] = await Promise.all([sw, use, g].map(info));
  await call("connect_pins", { output_pin: src, input_pin: pin(sw, "in", idx(swi.input_pins, "BlendPose_1")) });
  await link(use, ui, ui.output_pins[0].name, sw, swi, "BlendPose_0");
  await link(g, gi, gi.output_pins[0].name, sw, swi, "bActiveValue");
  await link(sw, swi, swi.output_pins[0].name, root, ri, ri.input_pins[0].name);
  console.log("ASH-BEW schicht_direkt: eingebaut vor dem Ausgang");
}

async function schicht() {
  const graph = { refPath: `${SCHICHT}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const lag = nodes.find(n => /LinkedAnimGraph/.test(n.refPath));
  if (lag) {
    const li = await info(lag);
    const target = li.output_pins[0].connected_pins[0].node;
    const ti = await info(target);
    await call("delete_node", { node: lag });
    const inp = await call("create_node", { graph, type_id: "Animation|LinkedAnimGraphs|InputPose", pos: li.position });
    const ii = await info(inp);
    await link(inp, ii, ii.output_pins[0].name, target, ti, ti.input_pins[0].name);
    console.log("ASH-BEW schicht: Eingang statt Linked Anim Graph ->", target.refPath.split(".").pop());
  }
  for (const v of ["AshFackel", "AshPaketDirekt"])
    if (!(await call("list_variables", { blueprint: { refPath: SCHICHT } })).includes(v))
      await call("add_variable", { blueprint: { refPath: SCHICHT }, name: v, type_name: "bool" });
  await schicht_haltung();
  await schicht_direkt();
  await call("compile_blueprint", { blueprint: { refPath: SCHICHT }, warnings_as_errors: false });
}

// Haltung der Jess-Schicht (eine Quelle für ABP_AshFigur). Bogen-Plan 13.10.: 4 = Bogen (Hand-Gegenstand ist ein BP_UsableItem_Bow) ->
// eigener Bogen-Satz in ABP_AshFigur, Jess reicht die Pose durch (auch beim Zielen; ESRPG-Ziel-Arme nur noch für Haltung 3).
async function schicht_haltung() {
  const fg = { refPath: `${SCHICHT}:AshFindPuppet` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  const eq = n => `(Utilities|Enum|Equal(Enum) (Variables|Default|GetStance) (Utilities|Enum|BytetoEnumE_Stance ${n}))`;
  const any = ns => ns.map(eq).reduce((a, b) => `(or ${a} ${b})`);
  // Typprüfung (Cast) behielt nach dem Wechsel aufs Schwert den alten Bogen (bogen_haltung_bew 13.10.) -> Name des Hand-Gegenstands
  // ponytail: Namensprüfung „Bow“ (BP_AshBow, BP_AshHunterBow, BP_AshLongbow, BP_AshLegendBow); neuer Bogen ohne „bow“ im Namen -> Liste/Klasse
  const bogen = `(Utilities|String|Contains (Utilities|GetObjectName (Class|BPCharacterPlayer|GetUsableItemActor :self (Utilities|Casting|CastToBP_Character_Player :Object (Animation|TryGetPawnOwner)))) "bow")`;
  await call("write_graph_dsl", { graph: fg, code: `(fn AshFindPuppet ()
  (Variables|Default|SetAshHaltung (select ${bogen} 4 (select ${eq(0)} 0 (select ${any(ONE)} 1 (select ${any(TWO)} 2 3)))))
  (Variables|Default|SetAshFackel ${eq(16)})
  (bind main (Components|SkeletalMesh|GetAnimInstance :self (Animation|GetOwningComponent)))
  (bind paket (or (or (Animation|Montage|IsSlotActive :self main :SlotNodeName "StateSlot") (Animation|Montage|IsSlotActive :self main :SlotNodeName "DefaultSlot")) (Animation|Montage|IsSlotActive :self main :SlotNodeName "UpperBody")))
  ; S7even 12.10. abends: aktive Montage statt „irgendeine spielt“ – beim Ausblenden eines Paket-Angriffs ist kein Kanal mehr aktiv, die
  ; Schicht schaltete 0,24 s auf ESRPGs Haltungspose (Ruck nach dem Schlag)
  (Variables|Default|SetAshUseStanceLayer (and (Animation|Montage|MontageIsActive :self main :Montage (Animation|Montage|GetCurrentActiveMontage :self main)) (or (== (Variables|Default|GetAshHaltung) 3) (not paket))))
  ; Kampf 14.10.: ohne Waffe (Haltung 0) blockt der Faustkampf mit eigener Oberkörper-Schleife (AC_AshKampf.BlockOptik) -> keine ESRPG-Arme
  (Variables|Default|SetAshHasItem (or (== (Variables|Default|GetAshHaltung) 3) (or (and (Variables|Default|GetShouldBlocking) (!= (Variables|Default|GetAshHaltung) 0)) (and (Variables|Default|GetShouldAiming) (!= (Variables|Default|GetAshHaltung) 4)))))
  (Variables|Default|SetAshPaketDirekt (and (and (!= (Variables|Default|GetAshHaltung) 3) (not (Variables|Default|GetAshHasItem))) (and (and (not (Variables|Default|GetAshUseStanceLayer)) (not (Variables|Default|GetIsSwimming))) (Variables|Default|GetIsAlive)))))` });
  await call("compile_blueprint", { blueprint: { refPath: SCHICHT }, warnings_as_errors: false });
  console.log(await call("read_graph_dsl", { graph: fg }));
}


// ---- Bogen (Plan docs/superpowers/plans/2026-10-13-bogen-animationen.md, Task 3) ----
// Weiche vor dem Zwischenspeicher 'AshVorOberkoerper': AshBogen -> eigener Bogen-Satz, sonst wie bisher.
// bereit: Beine BS_Ash_BowMocap_Stand/Cr, Oberkörper ab spine_01 Bow_Patrol_Act_Idle01 (Filter per bewegung_setup.py bogen_abp_namen);
// zielen: BS + AO_Ash_BowMocap_Stand (Zusatz im Mesh-Raum, Gier/Neigung aus AshBogenUpdate); Sprint: Bow_Sprint.
// ponytail: geduckt zielt mit AO_Ash_BowMocap_Stand (Zusatz ist Drehung, nahezu gleich) – AO_Ash_BowMocap_Crouch einhängen, wenn es geduckt schief aussieht
async function bogen_abp() {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const vars = await call("list_variables", { blueprint });
  for (const [v, t] of [["AshBogen", "bool"], ["AshBogenZiel", "bool"], ["AshBogenSprint", "bool"], ["AshBogenYaw", "float"], ["AshBogenPitch", "float"]])
    if (!vars.includes(v)) await call("add_variable", { blueprint, name: v, type_name: t });
  const save = (await call("find_nodes", { graph, title: "AshVorOberkoerper" })).find(n => /SaveCachedPose/.test(n.refPath));
  const svi = await info(save);
  const fed = svi.input_pins[0].connected_pins[0].node;
  const fi = await info(fed);
  const fertig = /BlendListByBool/.test(fed.refPath) && (await call("find_nodes", { graph, title: "A_Ash_BowMocap_Sprint" })).length > 0;
  if (!fertig) {
  let y = -3000;
  const make = async (type_id) => call("create_node", { graph, type_id, pos: { x: -2600, y: (y += 160) } });
  const out = async n => (await info(n)).output_pins[0].name;
  const get = async v => make(`Variables|Default|Get${v}`);
  const beine = async () => {   // geduckt/stehend
    const w = await make("Animation|Blends|BlendPosesbybool");
    for (const [h, p] of [["Cr", "BlendPose_0"], ["St", "BlendPose_1"]]) {
      const bs = await make(`Animation|BlendSpaces|BlendspacePlayer'BS_AshBogen_${h}'`);
      const bi = await info(bs);
      for (const [v, pinn] of [["Direction(Degree)", "X"], ["GroundSpeed(Length)", "Y"]]) { const g = await get(v); await link(g, await info(g), await out(g), bs, bi, pinn); }
      await link(bs, bi, bi.output_pins[0].name, w, await info(w), p);
    }
    const c = await get("AshIsCrouching");
    await link(c, await info(c), await out(c), w, await info(w), "bActiveValue");
    return w;
  };
  const bool = async (v, an, aus) => {   // wahr -> an, falsch -> aus
    const w = await make("Animation|Blends|BlendPosesbybool");
    const wi = await info(w);
    await link(an, await info(an), await out(an), w, wi, "BlendPose_0");
    await link(aus, await info(aus), await out(aus), w, wi, "BlendPose_1");
    const g = await get(v);
    await link(g, await info(g), await out(g), w, wi, "bActiveValue");
    return w;
  };
  // bereit
  const lbb = await make("Animation|Blends|Layeredblendperbone");
  const lbi = await info(lbb);
  const b1 = await beine();
  await link(b1, await info(b1), await out(b1), lbb, lbi, "BasePose");
  const act = await make("Animation|Sequences|Play'A_Ash_BowMocap_Patrol_Idle'");
  await link(act, await info(act), await out(act), lbb, lbi, lbi.input_pins.find(p => /BlendPoses/.test(p.name)).name);
  // zielen
  const add = await make("Animation|Blends|ApplyMeshSpaceAdditive");
  const ai = await info(add);
  console.log("ASH-BEW Zusatz-Pins", ai.input_pins.map(p => p.name).join(","));
  const b2 = await beine();
  await link(b2, await info(b2), await out(b2), add, ai, "Base");
  const ao = await make("Animation|BlendSpaces|BlendspacePlayer'AO_Ash_BowMocap_Stand'");
  const aoi = await info(ao);
  for (const [v, pinn] of [["AshBogenYaw", "X"], ["AshBogenPitch", "Y"]]) { const g = await get(v); await link(g, await info(g), await out(g), ao, aoi, pinn); }
  await link(ao, aoi, aoi.output_pins[0].name, add, ai, "Additive");
  const ziel = await bool("AshBogenZiel", add, lbb);
  const spr = await make("Animation|Sequences|Play'A_Ash_BowMocap_Sprint'");
  const sprint = await bool("AshBogenSprint", spr, ziel);
  // alter Weg bleibt der falsch-Eingang
  const haupt = await make("Animation|Blends|BlendPosesbybool");
  const hi = await info(haupt);
  await link(sprint, await info(sprint), await out(sprint), haupt, hi, "BlendPose_0");
  await link(fed, fi, fi.output_pins[0].name, haupt, hi, "BlendPose_1");
  const gb = await get("AshBogen");
  await link(gb, await info(gb), await out(gb), haupt, hi, "bActiveValue");
  await link(haupt, hi, hi.output_pins[0].name, save, svi, svi.input_pins[0].name);
  }
  // Review 13.10. (kritisch): der Bogen-Zweig umging den Montage-Kanal DefaultSlot (Slot_0 speist sonst den Zwischenspeicher) -> Rolle,
  // Sitzen usw. waren mit Bogen unsichtbar. Eigener DefaultSlot zwischen Bogen-Zweig und Haupt-Weiche (wiederholbar).
  {
    const sv = await info(save);
    const haupt = sv.input_pins[0].connected_pins[0].node;
    const hi = await info(haupt);
    const p0 = hi.input_pins.find(p => p.name === "BlendPose_0").connected_pins[0].node;
    if (!/AnimGraphNode_Slot/.test(p0.refPath)) {
      const slot = await call("create_node", { graph, type_id: "Animation|Montage|Slot'DefaultSlot'", pos: { x: -2300, y: -3200 } });
      const sli = await info(slot);
      await link(p0, await info(p0), (await info(p0)).output_pins[0].name, slot, sli, sli.input_pins[0].name);
      await link(slot, sli, sli.output_pins[0].name, haupt, await info(haupt), "BlendPose_0");
      console.log("ASH-BEW bogen_abp: DefaultSlot im Bogen-Zweig eingefügt");
    }
  }
  // Werte jedes Bild (eigene Funktion, EventGraph ruft sie nach AshUpdate)
  const fn = { refPath: `${FIGUR}:AshBogenUpdate` };
  if (!(await call("list_graphs", { blueprint })).some(g => g.refPath.endsWith(":AshBogenUpdate"))) await call("add_function_graph", { blueprint, graph_name: "AshBogenUpdate" });
  for (const n of await call("find_nodes", { graph: fn, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  const schicht = `(Utilities|Casting|CastToABP_AshJessSchicht :Object (Animation|LinkedAnimGraphs|GetLinkedAnimGraphInstancebyTag :InTag "AshJessSchicht"))`;
  await call("write_graph_dsl", { graph: fn, code: `(fn AshBogenUpdate ()
  (bind js ${schicht})
  ; Review 13.10.: in der Luft (Sprung/Fallen) gelten die Paket-Zustände, nicht der Bogen-Satz
  (Variables|Default|SetAshBogen (and (== (Class|ABPAshJessSchicht|GetAshHaltung :self js) 4) (not (Variables|Default|GetIsInAir))))
  (Variables|Default|SetAshBogenZiel (Class|ABPAshJessSchicht|GetShouldAiming :self js))
  (Variables|Default|SetAshBogenSprint (Class|ABPAshJessSchicht|GetIsSprinting :self js))
  (bind d (Math|Rotator|Delta(Rotator) (Pawn|GetBaseAimRotation :self (Animation|TryGetPawnOwner)) (Transformation|GetActorRotation :self (Animation|TryGetPawnOwner))))
  (bind (rr pp yy) (Math|Rotator|BreakRotator d))
  (Variables|Default|SetAshBogenPitch (Math|Float|ClampAngle pp -90.0 90.0))
  (Variables|Default|SetAshBogenYaw (Math|Float|ClampAngle yy -90.0 90.0)))` });
  const eg = { refPath: `${FIGUR}:EventGraph` };
  const egc = await call("read_graph_dsl", { graph: eg });
  if (!/AshBogenUpdate/.test(egc)) {
    // nur anhängen: Neuschreiben des EventGraph scheitert an den Animations-Ereignissen AnimNotify_Locomotion* (13.10.)
    const upd = (await call("find_nodes", { graph: eg, title: "AshUpdate" })).find(n => /CallFunction/.test(n.refPath));
    const ui = await info(upd);
    const tid = (await call("find_node_types", { graph: eg, type_id_filter: "AshBogenUpdate", context_pins: [] })).find(t => /AshBogenUpdate$/.test(t));
    const cb = await call("create_node", { graph: eg, type_id: tid, pos: { x: 600, y: 0 } });
    const cbi = await info(cb);
    await link(upd, ui, ui.output_pins.find(p => /then/i.test(p.name)).name, cb, cbi, cbi.input_pins.find(p => /execute/i.test(p.name)).name);
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log(await call("read_graph_dsl", { graph: eg }));
  console.log(await call("read_graph_dsl", { graph: fn }));
}

// ---- Grundbewegung GASP Task 2 (Plan docs/superpowers/plans/2026-10-13-grundbewegung-gasp.md)
// Vor AshVorOberkoerper: Weiche AshGASP (wahr = GASP-Zweig mit eigenem DefaultSlot, falsch = bisheriger Eingang inkl. Bogen-Zweig).
// GASP-Zweig: AshGASPSteht ? (Kette AshGASPP1..P6 -> Unterbrechung k, sonst Grundhaltung) : BS_Ash_Base_Move.
// Blendzeiten/Schleifen danach per Python: bewegung_setup.py gasp_abp_werte. Wiederholbar (erkennt den fertigen Zweig).
const GSTOPP = { run: [0.95, 1.28], walk: [1.45, 1.68], sprint: [0.75, 1.16] };   // Sprint später (S7even: Arme beim Abfangen übertrieben)   // Start/Ende der Stopp-Animationen; Start später = nur der letzte Schritt (S7even 14.10.)
// Task 8b: Start-Animationen (Reihenfolge = Wahl 1..10, wie bewegung_setup.py GSTART) und ihr Ende (gasp_start_werte, 14.10.)
const GSTART = ["Run_Start_F_Lfoot", "Run_Reface_Start_F_L_090", "Run_Reface_Start_F_R_090", "Run_Reface_Start_F_L_180", "Run_Reface_Start_F_R_180",
                "Walk_Start_F_Lfoot", "Walk_Reface_Start_F_L_090", "Walk_Reface_Start_F_R_090", "Walk_Reface_Start_F_L_180", "Walk_Reface_Start_F_R_180"];
const GSTART_ENDE = [0.67, 0.44, 0.47, 0.70, 0.68, 0.32, 0.42, 0.42, 0.54, 0.54];
// Einsatzpunkt je Start (S7even 14.10.: beim Joggen zu übertrieben -> Ausholen überspringen; Gehen von vorn)
const GSTART_ANFANG = [0.40, 0.25, 0.25, 0.40, 0.40, 0, 0, 0, 0, 0];   // 2. Runde: noch kürzer (S7even: „zu viel Animation“)
// Stufe 3 Neigung in Kurven (Stellknöpfe): volle Neigung ab GNEIG_RATE °/s Drehung bei Jogg-Tempo, weich mit GNEIG_TEMPO (FInterpTo)
// Stufe 3 Wenden: Einsatzpunkt im Run-Reface 180 (nur das Herumdrehen mit Abstoßen, Ende = GSTART_ENDE 4/5)
const GWENDE_ANFANG = 0.40;
// Stufe 3 Pivots (Seitwärts-Laufen: Anvisieren/Blocken/Ich-Sicht): Wahl 1..8 Rennen, 9..16 Gehen, Richtung vor der Umkehr wie
// bewegung_setup.py GPIVOT; Fenster [Einsatz, Ende] aus gasp_pivot_werte (14.10.)
// 14.10. S7even: Pivots verziehen mit Waffe den Körper (GASP-Beine + Waffen-Oberkörper) -> aus; Knoten bleiben, true schaltet wieder ein
const GPIVOT_AN = false;
const GPIVOT = ["F_B", "B_F", "LL_RL", "RR_LR", "FL_BR", "FR_BL", "BL_FR", "BR_FL"];
const GPIVOT_ZEIT = [[0.57, 1.41], [1.78, 2.62], [0.47, 1.31], [0.58, 1.42], [0.48, 1.32], [0.59, 1.43], [1.66, 2.49], [1.55, 2.38],
                     [2.65, 3.07], [2.77, 3.2], [2.47, 2.89], [2.35, 2.78], [2.69, 3.11], [2.72, 3.15], [1.18, 1.6], [2.52, 2.95]];
const GNEIG_RATE = 300.0, GNEIG_TEMPO = 6.0;   // 14.10. S7even: 120/8 probiert -> „vorher war es besser“, zurück auf 300/6
const GASP_LAENGE = [4.73, 5.30, 5.03, 7.80, 7.80, 6.93];   // M_Neutral_Stand_Idle_Break_v01..v06_MH (gemessen 13.10.)
async function gasp_abp() {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const vars = await call("list_variables", { blueprint });
  for (const [v, t] of [["AshGASP", "bool"], ["AshGASPSteht", "bool"], ["AshGASPPause", "int"], ["AshGASPLetzte", "int"], ["AshGASPRuhe", "float"],
                        ["AshGASPZiel", "float"], ["AshGASPPauseZeit", "float"], ["AshGASPR", "int"], ["AshGASPWurf", "int"],
                        ["AshGASPRuhig", "bool"], ["AshGASPNeu", "bool"], ["AshGASPEnde", "bool"], ["AshGASPOben", "float"], ["AshGASPStopp", "bool"], ["AshGASPStoppNeu", "bool"], ["AshGASPStoppAus", "bool"], ["AshGASPStoppLauf", "bool"],
                        ["AshGASPStoppZeit", "float"], ["AshGASPLetztTempo", "float"], ["AshGASPStoppSprint", "bool"], ["AshGASPStart", "bool"], ["AshGASPStartNeu", "bool"], ["AshGASPWarStand", "bool"],
                        ["AshGASPStartWahl", "int"], ["AshGASPStartWinkel", "float"], ["AshGASPStartZeit", "float"], ["AshGASPNeigung", "float"], ["AshGASPWendeNeu", "bool"], ["AshGASPAccWinkel", "float"], ["AshGASPPivot", "bool"], ["AshGASPPivotNeu", "bool"], ["AshGASPAltRichtung", "float"], ["AshGASPAltTempo", "float"], ["AshGASPPivotWahl", "int"], ["AshGASPPivotZeit", "float"],
                        ...Array.from({ length: 16 }, (_, k) => [`AshGASPV${k + 1}`, "bool"]), ["AshGASPGierRate", "float"], ["AshGASPAltGier", "float"],
                        ...[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(k => [`AshGASPS${k}`, "bool"]), ...[1, 2, 3, 4, 5, 6].map(k => [`AshGASPP${k}`, "bool"])])
    if (!vars.includes(v)) await call("add_variable", { blueprint, name: v, type_name: t });
  // Wartezeit von außen setzbar (Prüfung gstehen_bew überspringt die 8–15 s; S7even kann im Editor zusehen)
  await call("set_variable_instance_editable", { blueprint, variable_name: "AshGASPRuhe", instance_editable: true });
  const save = (await call("find_nodes", { graph, title: "AshVorOberkoerper" })).find(n => /SaveCachedPose/.test(n.refPath));
  const svi = await info(save);
  const fed = svi.input_pins[0].connected_pins[0].node;
  if ((await call("find_nodes", { graph, title: "BS_Ash_Base_Move" })).length === 0) {
    let y = -5200;
    const make = async (type_id) => call("create_node", { graph, type_id, pos: { x: -3000, y: (y += 160) } });
    const out = async n => (await info(n)).output_pins[0].name;
    const get = async v => make(`Variables|Default|Get${v}`);
    const bool = async (v, an, aus) => {   // wahr -> an, falsch -> aus
      const w = await make("Animation|Blends|BlendPosesbybool");
      const wi = await info(w);
      await link(an, await info(an), await out(an), w, wi, "BlendPose_0");
      await link(aus, await info(aus), await out(aus), w, wi, "BlendPose_1");
      const g = await get(v);
      await link(g, await info(g), await out(g), w, wi, "bActiveValue");
      return w;
    };
    let kette = await make("Animation|Sequences|Play'M_Neutral_Stand_Idle_Loop_MH'");
    for (const k of [6, 5, 4, 3, 2, 1]) kette = await bool(`AshGASPP${k}`, await make(`Animation|Sequences|Play'M_Neutral_Stand_Idle_Break_v0${k}_MH'`), kette);
    const bs = await make("Animation|BlendSpaces|BlendspacePlayer'BS_Ash_Base_Move'");
    const bi = await info(bs);
    for (const [v, pinn] of [["Direction(Degree)", "X"], ["GroundSpeed(Length)", "Y"]]) { const g = await get(v); await link(g, await info(g), await out(g), bs, bi, pinn); }
    const steht = await bool("AshGASPSteht", kette, bs);
    const slot = await make("Animation|Montage|Slot'DefaultSlot'");
    const sli = await info(slot);
    await link(steht, await info(steht), await out(steht), slot, sli, sli.input_pins[0].name);
    const fi = await info(fed);
    const haupt = await bool("AshGASP", slot, fed);
    await link(haupt, await info(haupt), await out(haupt), save, svi, svi.input_pins[0].name);
    console.log("ASH-BEW gasp_abp: Zweig gebaut, vorher gespeist von", fed.refPath.split(".").pop(), fi.type_id);
  }
  const fn = { refPath: `${FIGUR}:AshGASPUpdate` };
  if (!(await call("list_graphs", { blueprint })).some(g => g.refPath.endsWith(":AshGASPUpdate"))) await call("add_function_graph", { blueprint, graph_name: "AshGASPUpdate" });
  for (const n of await call("find_nodes", { graph: fn, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  const schicht = `(Utilities|Casting|CastToABP_AshJessSchicht :Object (Animation|LinkedAnimGraphs|GetLinkedAnimGraphInstancebyTag :InTag "AshJessSchicht"))`;
  const ash = `(Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Animation|TryGetPawnOwner))`;
  const laenge = GASP_LAENGE.reduceRight((acc, l, i) => `(select (== p ${i + 1}) ${l} ${acc})`, "1.0");
  const cmc = `(Class|Character|GetCharacterMovement :self (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)))`;
  const startAnfang = GSTART_ANFANG.reduceRight((acc, l, i) => `(select (== (Variables|Default|GetAshGASPStartWahl) ${i + 1}) ${l} ${acc})`, "0.0");
  const startEnde = GSTART_ENDE.reduceRight((acc, l, i) => `(select (== (Variables|Default|GetAshGASPStartWahl) ${i + 1}) ${l} ${acc})`, "0.5");
  const dg = "(Variables|Default|GetAshGASPAltRichtung)";   // Richtung vor der Umkehr = voriges Bild
  // Richtung vor der Umkehr -> 1 F, 2 B, 3 links, 4 rechts, 5 vorn-links, 6 vorn-rechts, 7 hinten-links, 8 hinten-rechts
  const pivotRichtung = `(select (< (Math|Float|Absolute(Float) ${dg}) 22.5) 1 (select (> (Math|Float|Absolute(Float) ${dg}) 157.5) 2
    (select (< ${dg} 0.0) (select (< ${dg} -112.5) 7 (select (< ${dg} -67.5) 3 5)) (select (> ${dg} 112.5) 8 (select (> ${dg} 67.5) 4 6)))))`;
  const pw = i => `(Variables|Default|GetAshGASPPivotWahl)`;
  const pivotEin = GPIVOT_ZEIT.reduceRight((acc, z, i) => `(select (== ${pw()} ${i + 1}) ${z[0]} ${acc})`, "0.0");
  const pivotAus = GPIVOT_ZEIT.reduceRight((acc, z, i) => `(select (== ${pw()} ${i + 1}) ${z[1]} ${acc})`, "1.0");
  // Reihenfolge zählt: reine Knoten (Zufall, Getter) rechnen je Set-Knoten neu -> Zwischenwerte zuerst in Variablen (13.10.)
  await call("write_graph_dsl", { graph: fn, code: `(fn AshGASPUpdate ()
  (bind h (Class|ABPAshJessSchicht|GetAshHaltung :self ${schicht}))
  ; Task 4: Beine GASP auch mit Einhand (1) / Zweihand (2); Oberkörper dann aus der Paket-Haltung (AshGASPOben 1)
  ; Task 5: geduckt ebenfalls GASP (BS_Ash_Base_Sneak)
  ; 14.10. S7even: mit Waffe + Seitwärts-Laufen (Blocken/Anvisieren, Drehart != 0) verdrehen GASPs 90°-Hüften den Waffen-Oberkörper
  ; -> dann Paket-Bewegung komplett (Beine + Oberkörper aus einem Guss)
  ; 14.10. abends (wasser_neu_bew): auch nicht im Wasser – sonst kippt GASP den Oberkörper beim Wassertreten 16° nach vorn
  (Variables|Default|SetAshGASP (and (and (<= h 2) (not (or (Variables|Default|GetIsinAir) (Movement|IsSwimming :self ${cmc})))) (or (== h 0) (== (Class|BPAshPlayerCharacter|GetAshGASPRotationMode :self ${ash}) 0))))
  (Variables|Default|SetAshGASPOben (select (> h 0) 1.0 0.0))
  (Variables|Default|SetAshGASPSteht (< (Variables|Default|GetGroundSpeed(Length)) 5.0))
  ; Unterbrechung nur im ruhigen Stand: GASP-Zweig, keine Ich-Sicht (Kamera am Kopf), keine Montage
  (Variables|Default|SetAshGASPRuhig (and (and (Variables|Default|GetAshGASPSteht) (and (Variables|Default|GetAshGASP) (and (== h 0) (not (Variables|Default|GetAshIsCrouching))))) (and (not (Class|ACAshCameraMode|GetFirstPerson :self (Class|BPAshPlayerCharacter|GetAshCameraMode :self ${ash}))) (not (Animation|Montage|IsAnyMontagePlaying)))))
  ; nie zweimal dieselbe: 1..5 ziehen und ab der letzten eins weiter; ohne letzte 1..6
  (Variables|Default|SetAshGASPR (Math|Random|RandomIntegerinRange 1 5))
  (Variables|Default|SetAshGASPWurf (select (> (Variables|Default|GetAshGASPLetzte) 0) (select (>= (Variables|Default|GetAshGASPR) (Variables|Default|GetAshGASPLetzte)) (+ (Variables|Default|GetAshGASPR) 1) (Variables|Default|GetAshGASPR)) (Math|Random|RandomIntegerinRange 1 6)))
  (Variables|Default|SetAshGASPRuhe (select (and (Variables|Default|GetAshGASPRuhig) (== (Variables|Default|GetAshGASPPause) 0)) (+ (Variables|Default|GetAshGASPRuhe) (Utilities|Time|GetWorldDeltaSeconds)) 0.0))
  (Variables|Default|SetAshGASPZiel (select (> (Variables|Default|GetAshGASPZiel) 0.0) (Variables|Default|GetAshGASPZiel) 10.0))
  (Variables|Default|SetAshGASPNeu (and (and (Variables|Default|GetAshGASPRuhig) (== (Variables|Default|GetAshGASPPause) 0)) (> (Variables|Default|GetAshGASPRuhe) (Variables|Default|GetAshGASPZiel))))
  (Variables|Default|SetAshGASPPauseZeit (select (> (Variables|Default|GetAshGASPPause) 0) (+ (Variables|Default|GetAshGASPPauseZeit) (Utilities|Time|GetWorldDeltaSeconds)) 0.0))
  (Variables|Default|SetAshGASPEnde (and (> (Variables|Default|GetAshGASPPause) 0) (> (Variables|Default|GetAshGASPPauseZeit) (- ${laenge.replaceAll("p ", "(Variables|Default|GetAshGASPPause) ")} 0.25))))
  (Variables|Default|SetAshGASPPause (select (Variables|Default|GetAshGASPNeu) (Variables|Default|GetAshGASPWurf) (select (or (Variables|Default|GetAshGASPEnde) (not (Variables|Default|GetAshGASPRuhig))) 0 (Variables|Default|GetAshGASPPause))))
  (Variables|Default|SetAshGASPLetzte (select (Variables|Default|GetAshGASPNeu) (Variables|Default|GetAshGASPWurf) (Variables|Default|GetAshGASPLetzte)))
  (Variables|Default|SetAshGASPPauseZeit (select (or (Variables|Default|GetAshGASPNeu) (== (Variables|Default|GetAshGASPPause) 0)) 0.0 (Variables|Default|GetAshGASPPauseZeit)))
  (Variables|Default|SetAshGASPRuhe (select (Variables|Default|GetAshGASPNeu) 0.0 (Variables|Default|GetAshGASPRuhe)))
  (Variables|Default|SetAshGASPZiel (select (Variables|Default|GetAshGASPNeu) (Math|Random|RandomFloatinRange 8.0 15.0) (Variables|Default|GetAshGASPZiel)))
  (Variables|Default|SetAshGASPP1 (== (Variables|Default|GetAshGASPPause) 1))
  (Variables|Default|SetAshGASPP2 (== (Variables|Default|GetAshGASPPause) 2))
  (Variables|Default|SetAshGASPP3 (== (Variables|Default|GetAshGASPPause) 3))
  (Variables|Default|SetAshGASPP4 (== (Variables|Default|GetAshGASPPause) 4))
  (Variables|Default|SetAshGASPP5 (== (Variables|Default|GetAshGASPPause) 5))
  (Variables|Default|SetAshGASPP6 (== (Variables|Default|GetAshGASPPause) 6))
  ; Task 8a Abbremsen: Eingabe weg nach Lauf > 150 -> Stopp-Animation ab GSTOPP-Start bis -Ende (bewegung_setup.py gasp_stopp_werte)
  (Variables|Default|SetAshGASPStoppAus (or (Variables|Default|GetShouldMove) (or (Variables|Default|GetIsinAir) (Variables|Default|GetAshIsCrouching))))
  (Variables|Default|SetAshGASPStoppNeu (and (and (not (Variables|Default|GetAshGASPStopp)) (not (Variables|Default|GetShouldMove))) (and (> (Variables|Default|GetAshGASPLetztTempo) 150.0) (and (Variables|Default|GetAshGASP) (== (Class|BPAshPlayerCharacter|GetAshGASPRotationMode :self ${ash}) 0)))))
  (Variables|Default|SetAshGASPStoppLauf (select (Variables|Default|GetAshGASPStoppNeu) (> (Variables|Default|GetAshGASPLetztTempo) 350.0) (Variables|Default|GetAshGASPStoppLauf)))
  (Variables|Default|SetAshGASPStoppSprint (select (Variables|Default|GetAshGASPStoppNeu) (> (Variables|Default|GetAshGASPLetztTempo) 620.0) (Variables|Default|GetAshGASPStoppSprint)))
  (Variables|Default|SetAshGASPStoppZeit (select (Variables|Default|GetAshGASPStoppNeu) (select (Variables|Default|GetAshGASPStoppSprint) ${GSTOPP.sprint[0]} (select (Variables|Default|GetAshGASPStoppLauf) ${GSTOPP.run[0]} ${GSTOPP.walk[0]})) (+ (Variables|Default|GetAshGASPStoppZeit) (Utilities|Time|GetWorldDeltaSeconds))))
  (Variables|Default|SetAshGASPStopp (and (or (Variables|Default|GetAshGASPStopp) (Variables|Default|GetAshGASPStoppNeu)) (and (not (Variables|Default|GetAshGASPStoppAus)) (< (Variables|Default|GetAshGASPStoppZeit) (select (Variables|Default|GetAshGASPStoppSprint) ${GSTOPP.sprint[1]} (select (Variables|Default|GetAshGASPStoppLauf) ${GSTOPP.run[1]} ${GSTOPP.walk[1]}))))))
  (Variables|Default|SetAshGASPLetztTempo (select (Variables|Default|GetShouldMove) (Variables|Default|GetGroundSpeed(Length)) 0.0))
  ; Task 8b Anlaufen: aus dem Stand losgehen -> Start-Animation je Winkel (Eingabe gegen Blickrichtung) und Gehen/Rennen
  ; nur beim Gehen (S7even 14.10.: beim Joggen auch gekürzt noch zu viel -> Joggen/Sprinten ohne Start-Animation)
  (Variables|Default|SetAshGASPAccWinkel (Animation|CalculateDirection :Velocity (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self ${cmc}) :BaseRotation (Transformation|GetActorRotation :self (Animation|TryGetPawnOwner))))
  ; Stufe 3 Wenden: im Joggen/Sprinten (normales Laufen, Drehart 0) Eingabe > 135° gegen die Blickrichtung -> Ende des Run-Reface 180
  (Variables|Default|SetAshGASPWendeNeu (and (and (and (Variables|Default|GetShouldMove) (> (Variables|Default|GetGroundSpeed(Length)) 300.0)) (> (Math|Float|Absolute(Float) (Variables|Default|GetAshGASPAccWinkel)) 135.0))
    (and (and (not (Variables|Default|GetAshGASPStart)) (Variables|Default|GetAshGASP)) (and (not (Variables|Default|GetAshIsCrouching)) (== (Class|BPAshPlayerCharacter|GetAshGASPRotationMode :self ${ash}) 0)))))
  (Variables|Default|SetAshGASPStartNeu (or (Variables|Default|GetAshGASPWendeNeu) (and (and (and (Variables|Default|GetShouldMove) (Variables|Default|GetAshGASPWarStand)) (and (< (Class|CharacterMovementComponent|GetMaxWalkSpeed :self ${cmc}) 300.0) (== (Class|BPAshPlayerCharacter|GetAshGASPRotationMode :self ${ash}) 0))) (and (not (Variables|Default|GetAshGASPStart)) (and (Variables|Default|GetAshGASP) (not (Variables|Default|GetAshIsCrouching)))))))
  (Variables|Default|SetAshGASPStartWinkel (select (Variables|Default|GetAshGASPStartNeu) (Variables|Default|GetAshGASPAccWinkel) (Variables|Default|GetAshGASPStartWinkel)))
  (Variables|Default|SetAshGASPStartWahl (select (Variables|Default|GetAshGASPStartNeu)
    (select (Variables|Default|GetAshGASPWendeNeu) (select (< (Variables|Default|GetAshGASPStartWinkel) 0.0) 4 5)
    (+ (select (< (Class|CharacterMovementComponent|GetMaxWalkSpeed :self ${cmc}) 300.0) 5 0)
       (select (< (Math|Float|Absolute(Float) (Variables|Default|GetAshGASPStartWinkel)) 45.0) 1
         (select (< (Math|Float|Absolute(Float) (Variables|Default|GetAshGASPStartWinkel)) 135.0) (select (< (Variables|Default|GetAshGASPStartWinkel) 0.0) 2 3) (select (< (Variables|Default|GetAshGASPStartWinkel) 0.0) 4 5)))))
    (Variables|Default|GetAshGASPStartWahl)))
  (Variables|Default|SetAshGASPStartZeit (select (Variables|Default|GetAshGASPStartNeu) (select (Variables|Default|GetAshGASPWendeNeu) ${GWENDE_ANFANG} ${startAnfang}) (+ (Variables|Default|GetAshGASPStartZeit) (Utilities|Time|GetWorldDeltaSeconds))))
  (Variables|Default|SetAshGASPStart (and (and (or (Variables|Default|GetAshGASPStart) (Variables|Default|GetAshGASPStartNeu)) (Variables|Default|GetShouldMove)) (and (not (Variables|Default|GetIsinAir)) (and (not (Variables|Default|GetAshIsCrouching)) (< (Variables|Default|GetAshGASPStartZeit) ${startEnde})))))
  ${[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(k => `(Variables|Default|SetAshGASPS${k} (== (Variables|Default|GetAshGASPStartWahl) ${k}))`).join("\n  ")}
  ; Stufe 3 Pivots: Seitwärts-Laufen (Drehart != 0), Eingabe > 135° gegen die Bewegungsrichtung -> GASP-Pivot je Richtung
  ; gegen die Richtung des VORIGEN Bildes prüfen: bei wenig Bildern/s kehrt die Bewegung in einem Bild um (14.10.)
  ${GPIVOT_AN ? `  (Variables|Default|SetAshGASPPivotNeu (and (and (and (Variables|Default|GetShouldMove) (> (Variables|Default|GetAshGASPAltTempo) 150.0))
      (> (Math|Float|Absolute(Float) (Math|Rotator|NormalizeAxis (- (Variables|Default|GetAshGASPAccWinkel) (Variables|Default|GetAshGASPAltRichtung)))) 135.0))
    (and (and (not (Variables|Default|GetAshGASPPivot)) (Variables|Default|GetAshGASP)) (and (not (Variables|Default|GetAshIsCrouching)) (!= (Class|BPAshPlayerCharacter|GetAshGASPRotationMode :self ${ash}) 0)))))` : "(Variables|Default|SetAshGASPPivotNeu false)"}
  (Variables|Default|SetAshGASPPivotWahl (select (Variables|Default|GetAshGASPPivotNeu) (+ (select (< (Variables|Default|GetAshGASPAltTempo) 300.0) 8 0) ${pivotRichtung}) (Variables|Default|GetAshGASPPivotWahl)))
  (Variables|Default|SetAshGASPPivotZeit (select (Variables|Default|GetAshGASPPivotNeu) ${pivotEin} (+ (Variables|Default|GetAshGASPPivotZeit) (Utilities|Time|GetWorldDeltaSeconds))))
  (Variables|Default|SetAshGASPPivot (and (and (or (Variables|Default|GetAshGASPPivot) (Variables|Default|GetAshGASPPivotNeu)) (Variables|Default|GetShouldMove)) (and (not (Variables|Default|GetIsinAir)) (and (not (Variables|Default|GetAshIsCrouching)) (< (Variables|Default|GetAshGASPPivotZeit) ${pivotAus})))))
  ${Array.from({ length: 16 }, (_, k) => `(Variables|Default|SetAshGASPV${k + 1} (== (Variables|Default|GetAshGASPPivotWahl) ${k + 1}))`).join("\n  ")}
  (Variables|Default|SetAshGASPWarStand (Variables|Default|GetAshGASPSteht))
  (Variables|Default|SetAshGASPAltRichtung (Variables|Default|GetDirection(Degree)))
  (Variables|Default|SetAshGASPAltTempo (Variables|Default|GetGroundSpeed(Length)))
  ; Stufe 3 Neigung in Kurven: Drehgeschwindigkeit der Figur (°/s) -> -1..1, nur normales Laufen (Drehart 0, nicht Anvisieren/Zielen/Blocken)
  (bind (gr gp gy) (Math|Rotator|BreakRotator (Transformation|GetActorRotation :self (Animation|TryGetPawnOwner))))
  (Variables|Default|SetAshGASPGierRate (select (> (Utilities|Time|GetWorldDeltaSeconds) 0.0001) (/ (Math|Rotator|NormalizeAxis (- gy (Variables|Default|GetAshGASPAltGier))) (Utilities|Time|GetWorldDeltaSeconds)) 0.0))
  (Variables|Default|SetAshGASPAltGier gy)
  (Variables|Default|SetAshGASPNeigung (Math|Interpolation|FInterpTo (Variables|Default|GetAshGASPNeigung)
    (select (and (and (Variables|Default|GetAshGASP) (== (Class|BPAshPlayerCharacter|GetAshGASPRotationMode :self ${ash}) 0)) (> (Variables|Default|GetGroundSpeed(Length)) 100.0))
      (Math|Float|Clamp(Float) (* (/ (Variables|Default|GetAshGASPGierRate) ${GNEIG_RATE}) (Math|Float|Clamp(Float) (/ (Variables|Default|GetGroundSpeed(Length)) 515.0) 0.0 1.4)) -1.0 1.0)
      0.0)
    (Utilities|Time|GetWorldDeltaSeconds) ${GNEIG_TEMPO})))` });
  const eg = { refPath: `${FIGUR}:EventGraph` };
  if (!/AshGASPUpdate/.test(await call("read_graph_dsl", { graph: eg }))) {
    // nur anhängen (EventGraph nicht neu schreiben): hinter AshBogenUpdate
    const prev = (await call("find_nodes", { graph: eg, title: "AshBogenUpdate" })).find(n => /CallFunction/.test(n.refPath));
    const pi = await info(prev);
    const tid = (await call("find_node_types", { graph: eg, type_id_filter: "AshGASPUpdate", context_pins: [] })).find(t => /AshGASPUpdate$/.test(t));
    const cb = await call("create_node", { graph: eg, type_id: tid, pos: { x: 900, y: 0 } });
    const cbi = await info(cb);
    await link(prev, pi, pi.output_pins.find(p => /then/i.test(p.name)).name, cb, cbi, cbi.input_pins.find(p => /execute/i.test(p.name)).name);
  }
  console.log(await call("compile_blueprint", { blueprint, warnings_as_errors: false }));
  console.log(await call("read_graph_dsl", { graph: fn }));
  // Knoten-Namen für bewegung_setup.py gasp_abp_werte (Python sieht keine Pins/Positionen): Weichen mit AshGASP*-Schalter + GASP-Sequenzen
  const namen = [];
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (!/BlendListByBool|SequencePlayer/.test(n.refPath)) continue;
    const i = await info(n);
    const sw = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    if (!(/SequencePlayer/.test(n.refPath) ? /M_Neutral_/.test(i.type_id) : sw && /GetAshGASP(Steht|P[1-6])?$/.test((await info(sw)).type_id))) continue;
    namen.push(n.refPath.split(".").pop());
    // Blendzeit 0,25 s an allen GASP-Weichen (Unterbrechung ein/aus, Stehen/Laufen, Zweig an/aus)
    // und Neustart der Unterbrechung beim Aktivieren (ChildUpdateMode; Python sieht das Feld nicht)
    if (/BlendListByBool/.test(n.refPath)) {
      const OT = "editor_toolset.toolsets.object.ObjectTools";
      for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(n, "in", idx(i.input_pins, b)), value: "0.250000" });
      const nd = JSON.parse(await call("get_properties", { instance: n, properties: ["Node"] }, OT)).Node;
      Object.assign(nd, { blendTime: [0.25, 0.25], childUpateMode: "ResetChildOnActivate" });
      await call("set_properties", { instance: n, values: JSON.stringify({ Node: nd }) }, OT);
    }
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const probe = JSON.parse(await call("get_properties", { instance: { refPath: `${FIGUR}:AnimGraph.${namen.find(x => /Bool/.test(x))}` }, properties: ["Node"] }, "editor_toolset.toolsets.object.ObjectTools")).Node;
  console.log("ASH-BEW gasp_abp Knoten", namen.length, "Probe", JSON.stringify(probe.blendTime), probe.childUpateMode);
}

// Task 4: Beine GASP mit Waffe. a: bisherigen Eingang in Zwischenspeicher (Name per Python gasp_beine), Layeredblendperbone zwischen
// GASP-Zweig und Haupt-Weiche (Gewicht AshGASPOben); b: zwei Abgriffe des Zwischenspeichers (Haupt-Weiche falsch + Oberkörper).
async function gasp_beine(teil) {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  let haupt, hi;
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (!/BlendListByBool/.test(n.refPath)) continue;
    const i = await info(n);
    const sw = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    const tid = sw ? (await info(sw)).type_id : "";
    if (/GetAshGASP$/.test(tid) || /^Variables\|Default\|GetAshGASP(\(|$)/.test(tid)) { haupt = n; hi = i; }
    else if (/GetAshGASP/.test(tid) && process.env.ZEIG) console.log("Weiche", tid);
  }
  if (!haupt) throw new Error("Haupt-Weiche AshGASP nicht gefunden");
  const quelle = name => hi.input_pins.find(p => p.name === name).connected_pins?.[0]?.node;
  const pos = { x: -2800, y: -5600 };
  if (teil === "a") {
    if (/LayeredBoneBlend/.test(quelle("BlendPose_0").refPath)) { console.log("ASH-BEW gasp_beine a: schon"); return; }
    const fed = quelle("BlendPose_1"), slot = quelle("BlendPose_0");
    const save = await call("create_node", { graph, type_id: "Animation|CachedPoses|NewSavecachedpose...", pos: { x: pos.x - 400, y: pos.y } });
    const svi = await info(save);
    await link(fed, await info(fed), (await info(fed)).output_pins[0].name, save, svi, svi.input_pins[0].name);
    const lbb = await call("create_node", { graph, type_id: "Animation|Blends|Layeredblendperbone", pos });
    const li = await info(lbb);
    await link(slot, await info(slot), (await info(slot)).output_pins[0].name, lbb, li, "BasePose");
    const g = await call("create_node", { graph, type_id: "Variables|Default|GetAshGASPOben", pos: { x: pos.x - 200, y: pos.y + 200 } });
    await link(g, await info(g), (await info(g)).output_pins[0].name, lbb, li, li.input_pins.find(p => /BlendWeights/.test(p.name)).name);
    await link(lbb, li, li.output_pins[0].name, haupt, hi, "BlendPose_0");
    (await import("node:fs")).writeFileSync("G:/Game/Ash/Saved/gasp_beine.json", JSON.stringify({ save: save.refPath.split(".").pop(), lbb: lbb.refPath.split(".").pop() }));
    console.log("ASH-BEW gasp_beine a", save.refPath.split(".").pop(), lbb.refPath.split(".").pop());
  } else {
    const lbb = quelle("BlendPose_0");
    const li = await info(lbb);
    const bp = li.input_pins.find(p => /BlendPoses/.test(p.name));
    if (!quelle("BlendPose_1")) {
      const u1 = await call("create_node", { graph, type_id: "Animation|CachedPoses|Usecachedpose'AshGASPAlt'", pos: { x: pos.x, y: pos.y + 400 } });
      await link(u1, await info(u1), (await info(u1)).output_pins[0].name, haupt, hi, "BlendPose_1");
    }
    if (!bp.connected_pins?.length) {
      const u2 = await call("create_node", { graph, type_id: "Animation|CachedPoses|Usecachedpose'AshGASPAlt'", pos: { x: pos.x - 200, y: pos.y + 300 } });
      await link(u2, await info(u2), (await info(u2)).output_pins[0].name, lbb, li, bp.name);
    }
    console.log("ASH-BEW gasp_beine b", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
  }
}

// Task 5: GASP-Schleichen. Im GASP-Zweig vor dem DefaultSlot: AshIsCrouching ? BS_Ash_Base_Sneak : bisheriger Steh/Lauf-Baum.
async function gasp_schleichen() {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  if ((await call("find_nodes", { graph, title: "BS_Ash_Base_Sneak" })).length) { console.log("ASH-BEW gasp_schleichen: schon"); return; }
  // Slot im GASP-Zweig: gespeist von der Weiche mit Schalter AshGASPSteht
  let slot, sli;
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (!/AnimGraphNode_Slot/.test(n.refPath)) continue;
    const i = await info(n);
    const src = i.input_pins[0].connected_pins?.[0]?.node;
    if (!src || !/BlendListByBool/.test(src.refPath)) continue;
    const sw = (await info(src)).input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    if (sw && /GetAshGASPSteht$/.test((await info(sw)).type_id)) { slot = n; sli = i; }
  }
  if (!slot) throw new Error("GASP-Slot nicht gefunden");
  const steht = sli.input_pins[0].connected_pins[0].node;
  const pos = { x: -3000, y: -5900 };
  const make = async (type_id, dy) => call("create_node", { graph, type_id, pos: { x: pos.x, y: pos.y + dy } });
  const out = async n => (await info(n)).output_pins[0].name;
  const bs = await make("Animation|BlendSpaces|BlendspacePlayer'BS_Ash_Base_Sneak'", 0);
  const bi = await info(bs);
  for (const [v, pinn, dy] of [["Direction(Degree)", "X", 80], ["GroundSpeed(Length)", "Y", 120]]) {
    const g = await make(`Variables|Default|Get${v}`, dy);
    await link(g, await info(g), await out(g), bs, bi, pinn);
  }
  const w = await make("Animation|Blends|BlendPosesbybool", 200);
  const wi = await info(w);
  await link(bs, bi, await out(bs), w, wi, "BlendPose_0");
  await link(steht, await info(steht), await out(steht), w, wi, "BlendPose_1");
  const c = await make("Variables|Default|GetAshIsCrouching", 260);
  await link(c, await info(c), await out(c), w, wi, "bActiveValue");
  for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(w, "in", idx(wi.input_pins, b)), value: "0.250000" });
  await link(w, await info(w), await out(w), slot, sli, sli.input_pins[0].name);
  console.log("ASH-BEW gasp_schleichen", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
}

// Task 8a: Abbremsen. Vor die Steh/Lauf-Weiche (Eingang „falsch“ der Ducken-Weiche): AshGASPStopp ? (AshGASPStoppLauf ? Run_Stop : Walk_Stop,
// beide als Auswerter mit Zeit AshGASPStoppZeit) : bisheriger Steh/Lauf-Baum.
async function gasp_stopp() {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  if ((await call("find_nodes", { graph, title: "M_Neutral_Run_Stop_F_Lfoot_MH" })).length) { console.log("ASH-BEW gasp_stopp: schon"); return; }
  let duck, di;
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (!/BlendListByBool/.test(n.refPath)) continue;
    const i = await info(n);
    const sw = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    const p0 = i.input_pins.find(p => p.name === "BlendPose_0")?.connected_pins?.[0]?.node;
    if (sw && /GetAshIsCrouching$/.test((await info(sw)).type_id) && p0 && /BlendSpacePlayer/.test(p0.refPath) && /Schleichen/.test((await info(p0)).type_id)) { duck = n; di = i; }
  }
  if (!duck) throw new Error("Ducken-Weiche des GASP-Zweigs nicht gefunden");
  const steht = di.input_pins.find(p => p.name === "BlendPose_1").connected_pins[0].node;
  const pos = { x: -3400, y: -6400 };
  let dy = 0;
  const make = async type_id => call("create_node", { graph, type_id, pos: { x: pos.x, y: pos.y + (dy += 120) } });
  const out = async n => (await info(n)).output_pins[0].name;
  const evals = [];
  for (const a of ["M_Neutral_Run_Stop_F_Lfoot_MH", "M_Neutral_Walk_Stop_F_Lfoot_MH"]) {
    const e = await make(`Animation|Sequences|Evaluate'${a}'`);
    const ei = await info(e);
    const g = await make("Variables|Default|GetAshGASPStoppZeit");
    await link(g, await info(g), await out(g), e, ei, "ExplicitTime");
    evals.push(e);
  }
  const bool = async (v, an, aus) => {
    const w = await make("Animation|Blends|BlendPosesbybool");
    const wi = await info(w);
    await link(an, await info(an), await out(an), w, wi, "BlendPose_0");
    await link(aus, await info(aus), await out(aus), w, wi, "BlendPose_1");
    const g = await make(`Variables|Default|Get${v}`);
    await link(g, await info(g), await out(g), w, wi, "bActiveValue");
    for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(w, "in", idx(wi.input_pins, b)), value: "0.200000" });
    return w;
  };
  const lauf = await bool("AshGASPStoppLauf", evals[0], evals[1]);
  const stopp = await bool("AshGASPStopp", lauf, steht);
  await link(stopp, await info(stopp), await out(stopp), duck, di, "BlendPose_1");
  console.log("ASH-BEW gasp_stopp", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
}

// Task 8a Nachtrag (S7even 14.10.: Sprint-Stopp passte nicht): eigener GASP-Sprint-Stopp vor der Lauf/Geh-Weiche des Stopp-Zweigs.
async function gasp_stopp_sprint() {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  if ((await call("find_nodes", { graph, title: "M_Neutral_Sprint_Stop_F_Lfoot_MH" })).length) { console.log("ASH-BEW gasp_stopp_sprint: schon"); return; }
  let stopp, si;
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (!/BlendListByBool/.test(n.refPath)) continue;
    const i = await info(n);
    const sw = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    if (sw && /GetAshGASPStopp$/.test((await info(sw)).type_id)) { stopp = n; si = i; }
  }
  if (!stopp) throw new Error("Stopp-Weiche fehlt (erst gasp_stopp)");
  const lauf = si.input_pins.find(p => p.name === "BlendPose_0").connected_pins[0].node;
  const pos = { x: -3700, y: -6600 };
  let dy = 0;
  const make = async type_id => call("create_node", { graph, type_id, pos: { x: pos.x, y: pos.y + (dy += 120) } });
  const out = async n => (await info(n)).output_pins[0].name;
  const e = await make("Animation|Sequences|Evaluate'M_Neutral_Sprint_Stop_F_Lfoot_MH'");
  const ei = await info(e);
  const g = await make("Variables|Default|GetAshGASPStoppZeit");
  await link(g, await info(g), await out(g), e, ei, "ExplicitTime");
  const w = await make("Animation|Blends|BlendPosesbybool");
  const wi = await info(w);
  await link(e, ei, await out(e), w, wi, "BlendPose_0");
  await link(lauf, await info(lauf), await out(lauf), w, wi, "BlendPose_1");
  const sg = await make("Variables|Default|GetAshGASPStoppSprint");
  await link(sg, await info(sg), await out(sg), w, wi, "bActiveValue");
  for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(w, "in", idx(wi.input_pins, b)), value: "0.200000" });
  await link(w, wi, await out(w), stopp, si, "BlendPose_0");
  console.log("ASH-BEW gasp_stopp_sprint", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
}

// Task 8b: Anlaufen. Vor die Stopp-Weiche (Eingang „falsch“ der Ducken-Weiche): AshGASPStart ? Kette AshGASPS1..10 (Auswerter, Zeit
// AshGASPStartZeit) : Stopp-/Steh-/Lauf-Baum.
async function gasp_start() {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  if ((await call("find_nodes", { graph, title: "M_Neutral_Run_Reface_Start_F_L_180_MH" })).length) { console.log("ASH-BEW gasp_start: schon"); return; }
  let duck, di;
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (!/BlendListByBool/.test(n.refPath)) continue;
    const i = await info(n);
    const sw = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    const p0 = i.input_pins.find(p => p.name === "BlendPose_0")?.connected_pins?.[0]?.node;
    if (sw && /GetAshIsCrouching$/.test((await info(sw)).type_id) && p0 && /BlendSpacePlayer/.test(p0.refPath) && /Schleichen/.test((await info(p0)).type_id)) { duck = n; di = i; }
  }
  if (!duck) throw new Error("Ducken-Weiche des GASP-Zweigs nicht gefunden");
  const rest = di.input_pins.find(p => p.name === "BlendPose_1").connected_pins[0].node;
  const pos = { x: -4200, y: -7400 };
  let dy = 0;
  const make = async type_id => call("create_node", { graph, type_id, pos: { x: pos.x, y: pos.y + (dy += 110) } });
  const out = async n => (await info(n)).output_pins[0].name;
  const bool = async (v, an, aus, zeit) => {
    const w = await make("Animation|Blends|BlendPosesbybool");
    const wi = await info(w);
    await link(an, await info(an), await out(an), w, wi, "BlendPose_0");
    await link(aus, await info(aus), await out(aus), w, wi, "BlendPose_1");
    const g = await make(`Variables|Default|Get${v}`);
    await link(g, await info(g), await out(g), w, wi, "bActiveValue");
    for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(w, "in", idx(wi.input_pins, b)), value: zeit });
    return w;
  };
  const evals = [];
  for (const a of GSTART) {
    const e = await make(`Animation|Sequences|Evaluate'M_Neutral_${a}_MH'`);
    const ei = await info(e);
    const g = await make("Variables|Default|GetAshGASPStartZeit");
    await link(g, await info(g), await out(g), e, ei, "ExplicitTime");
    evals.push(e);
  }
  // Kette: S1 ? e1 : (S2 ? e2 : ... (S10 ? e10 : e1)); innen ohne Blendzeit (Wahl wechselt nicht während des Starts)
  // Rückfall am Ende = eigener Auswerter (ein Posen-Ausgang darf nur einen Eingang speisen)
  let kette = await make(`Animation|Sequences|Evaluate'M_Neutral_${GSTART[0]}_MH'`);
  { const ki = await info(kette); const g = await make("Variables|Default|GetAshGASPStartZeit"); await link(g, await info(g), await out(g), kette, ki, "ExplicitTime"); }
  for (let k = 10; k >= 1; k--) kette = await bool(`AshGASPS${k}`, evals[k - 1], kette, "0.000000");
  const start = await bool("AshGASPStart", kette, rest, "0.200000");
  await link(start, await info(start), await out(start), duck, di, "BlendPose_1");
  console.log("ASH-BEW gasp_start", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
}

// Geh-Taste Y (S7even 14.10.: „wir brauchen eine Möglichkeit zu gehen“, Y umschalten). AshGehen (repliziert) über Server-Ereignisse
// AshServerGehen/AshServerJoggen („Run on Server“ danach mit Tools/ash_rpc.mjs); AshGehenTempo (jedes Bild, hinter AshDuckSprint in
// AshKomboLenken) setzt ESRPGs RunSpeed auf WalkSpeed bzw. das gemerkte Lauftempo – auf Server und Client gleich (Vorhersage).
async function gehen() {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const blueprint = { refPath: CHARB };
  const vars = await call("list_variables", { blueprint });
  if (!vars.includes("AshGehen")) await call("add_variable", { blueprint, name: "AshGehen", type_name: "bool" });
  await call("set_variable_replication", { blueprint, variable_name: "AshGehen", replication: "Replicated" });
  if (!vars.includes("AshLaufTempo")) await call("add_variable", { blueprint, name: "AshLaufTempo", type_name: "float" });
  const eg = { refPath: `${CHARB}:EventGraph` };
  let y = 6200;
  for (const [ev, val] of [["AshServerGehen", true], ["AshServerJoggen", false]]) {
    const vorhanden = (await call("find_nodes", { graph: eg, title: ev })).find(n => /CustomEvent/.test(n.refPath));
    if (vorhanden) { y += 250; continue; }
    const e = await call("add_event", { blueprint, event_name: ev, position: { x: 0, y } });
    const node = e?.refPath ? e : (await call("find_nodes", { graph: eg, title: ev })).find(n => /CustomEvent/.test(n.refPath));
    const ei = await info(node);
    const set = await call("create_node", { graph: eg, type_id: "Variables|Default|SetAshGehen", pos: { x: 300, y } });
    const si = await info(set);
    await call("set_pin_value", { pin: pin(set, "in", si.input_pins.findIndex(p => p.name === "AshGehen")), value: String(val) });
    await link(node, ei, "then", set, si, "execute");
    y += 250;
  }
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  for (const g of ["AshGehenTaste", "AshGehenTempo"]) if (!graphs.includes(g)) await call("add_function_graph", { blueprint, graph_name: g });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const code = {
    AshGehenTaste: `(fn AshGehenTaste ()
  (Variables|Default|SetAshGehen (not (Variables|Default|GetAshGehen)))
  (if (Variables|Default|GetAshGehen)
    (CallFunction|AshServerGehen)
    (else
      (CallFunction|AshServerJoggen))))`,
    AshGehenTempo: `(fn AshGehenTempo ()
  (Variables|Default|SetAshLaufTempo (select (> (Variables|Default|GetAshLaufTempo) 0.0) (Variables|Default|GetAshLaufTempo) (Variables|Settings|Base|GetRunSpeed)))
  (Variables|Settings|Base|SetRunSpeed (select (Variables|Default|GetAshGehen) (Variables|Settings|Base|GetWalkSpeed) (Variables|Default|GetAshLaufTempo))))`,
  };
  for (const [g, c] of Object.entries(code)) {
    const graph = { refPath: `${CHARB}:${g}` };
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: c });
  }
  // Taste Y -> AshGehenTaste
  const evs = [];
  for (const n of await call("find_nodes", { graph: eg, title: "" })) if (/InputKey/.test(n.refPath)) evs.push(await info(n));
  if (!evs.some(i => /KeyboardEvents\|Y$/.test(i.type_id))) {
    const ev = await call("create_node", { graph: eg, type_id: "Input|KeyboardEvents|Y", pos: { x: 0, y: 6800 } });
    const c = await call("create_node", { graph: eg, type_id: "CallFunction|AshGehenTaste", pos: { x: 300, y: 6800 } });
    await link(ev, await info(ev), "Pressed", c, await info(c), "execute");
  }
  // AshGehenTempo hinter AshDuckSprint (in AshKomboLenken, jedes Bild); nur anhängen
  const kl = { refPath: `${CHARB}:AshKomboLenken` };
  if (!/AshGehenTempo/.test(await call("read_graph_dsl", { graph: kl }))) {
    const prev = (await call("find_nodes", { graph: kl, title: "AshDuckSprint" })).find(n => /CallFunction/.test(n.refPath));
    const pi = await info(prev);
    const nxt = pi.output_pins.find(p => /then/i.test(p.name)).connected_pins?.[0];
    const c = await call("create_node", { graph: kl, type_id: "CallFunction|AshGehenTempo", pos: { x: 2400, y: 400 } });
    const ci = await info(c);
    await link(prev, pi, pi.output_pins.find(p => /then/i.test(p.name)).name, c, ci, "execute");
    if (nxt) { const ni = await info(nxt.node); await link(c, await info(c), (await info(c)).output_pins.find(p => /then/i.test(p.name)).name, nxt.node, ni, ni.input_pins.find(p => /execute/i.test(p.name)).name); }
  }
  console.log("ASH-BEW gehen", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
  console.log("ASH-BEW gehen: jetzt node Tools/ash_rpc.mjs /Game/Ash/Characters/Player/BP_AshPlayerCharacter AshServerGehen (und AshServerJoggen)");
}

// Stufe 3: Neigung als Zusatz über das Laufen: Lauf-Blend-Space -> ApplyAdditive(Zusatz = BS1D_Ash_Base_Lean, X = AshGASPNeigung) -> Steh/Lauf-Weiche
async function gasp_neigung() {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  if ((await call("find_nodes", { graph, title: "BS1D_Ash_Base_Lean" })).length) { console.log("ASH-BEW gasp_neigung: schon"); return; }
  let steht, si;
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (!/BlendListByBool/.test(n.refPath)) continue;
    const i = await info(n);
    const sw = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    if (sw && /GetAshGASPSteht$/.test((await info(sw)).type_id)) { steht = n; si = i; }
  }
  if (!steht) throw new Error("Steh/Lauf-Weiche fehlt");
  const lauf = si.input_pins.find(p => p.name === "BlendPose_1").connected_pins[0].node;
  if (!/BlendSpacePlayer/.test(lauf.refPath)) throw new Error("Eingang Laufen ist kein Blend Space: " + lauf.refPath);
  const pos = { x: -3600, y: -5000 };
  const add = await call("create_node", { graph, type_id: "Animation|Blends|ApplyAdditive", pos });
  const ai = await info(add);
  console.log("ASH-BEW ApplyAdditive-Pins", ai.input_pins.map(p => p.name).join(","));
  const bs = await call("create_node", { graph, type_id: "Animation|BlendSpaces|BlendspacePlayer'BS1D_Ash_Base_Lean'", pos: { x: pos.x - 300, y: pos.y + 150 } });
  const bi = await info(bs);
  const g = await call("create_node", { graph, type_id: "Variables|Default|GetAshGASPNeigung", pos: { x: pos.x - 500, y: pos.y + 150 } });
  await link(g, await info(g), (await info(g)).output_pins[0].name, bs, bi, "X");
  await link(lauf, await info(lauf), (await info(lauf)).output_pins[0].name, add, ai, ai.input_pins.find(p => /Base/.test(p.name)).name);
  await link(bs, bi, bi.output_pins[0].name, add, ai, ai.input_pins.find(p => /Additive/.test(p.name)).name);
  await link(add, ai, ai.output_pins[0].name, steht, si, "BlendPose_1");
  console.log("ASH-BEW gasp_neigung", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
}

// Stufe 3 Pivots: vor der Start-Weiche (Eingang „falsch“ der Ducken-Weiche): AshGASPPivot ? Kette AshGASPV1..16 (Auswerter, Zeit AshGASPPivotZeit)
async function gasp_pivot() {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  if ((await call("find_nodes", { graph, title: "M_Neutral_Run_Pivot_F_B_Lfoot_MH" })).length) { console.log("ASH-BEW gasp_pivot: schon"); return; }
  let duck, di;
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (!/BlendListByBool/.test(n.refPath)) continue;
    const i = await info(n);
    const sw = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    const p0 = i.input_pins.find(p => p.name === "BlendPose_0")?.connected_pins?.[0]?.node;
    if (sw && /GetAshIsCrouching$/.test((await info(sw)).type_id) && p0 && /BlendSpacePlayer/.test(p0.refPath) && /Schleichen/.test((await info(p0)).type_id)) { duck = n; di = i; }
  }
  if (!duck) throw new Error("Ducken-Weiche des GASP-Zweigs nicht gefunden");
  const rest = di.input_pins.find(p => p.name === "BlendPose_1").connected_pins[0].node;
  const pos = { x: -4800, y: -9400 };
  let dy = 0;
  const make = async type_id => call("create_node", { graph, type_id, pos: { x: pos.x, y: pos.y + (dy += 110) } });
  const out = async n => (await info(n)).output_pins[0].name;
  const evalNode = async name => {
    const e = await make(`Animation|Sequences|Evaluate'${name}'`);
    const ei = await info(e);
    const g = await make("Variables|Default|GetAshGASPPivotZeit");
    await link(g, await info(g), await out(g), e, ei, "ExplicitTime");
    return e;
  };
  const bool = async (v, an, aus, zeit) => {
    const w = await make("Animation|Blends|BlendPosesbybool");
    const wi = await info(w);
    await link(an, await info(an), await out(an), w, wi, "BlendPose_0");
    await link(aus, await info(aus), await out(aus), w, wi, "BlendPose_1");
    const g = await make(`Variables|Default|Get${v}`);
    await link(g, await info(g), await out(g), w, wi, "bActiveValue");
    for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(w, "in", idx(wi.input_pins, b)), value: zeit });
    return w;
  };
  const namen = ["Run", "Walk"].flatMap(g => GPIVOT.map(d => `M_Neutral_${g}_Pivot_${d}_Lfoot_MH`));
  let kette = await evalNode(namen[0]);   // Rückfall (eigener Knoten)
  for (let k = 16; k >= 1; k--) kette = await bool(`AshGASPV${k}`, await evalNode(namen[k - 1]), kette, "0.000000");
  const piv = await bool("AshGASPPivot", kette, rest, "0.150000");
  await link(piv, await info(piv), await out(piv), duck, di, "BlendPose_1");
  console.log("ASH-BEW gasp_pivot", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
}

// Abschlussprüfung 14.10. (Fund 2): gasp_abp hatte Blendzeit 0,25 + „Reset Child on Activate“ auf alle GASP-Weichen gesetzt.
// Soll: Ketten-Weichen S/V 0,0, Start/Stopp 0,2, Pivot 0,15 – ohne Neustart beim Aktivieren (sonst springt der Lauf-Rhythmus).
async function gasp_blendzeiten() {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const OT = "editor_toolset.toolsets.object.ObjectTools";
  const SOLL = [[/GetAshGASP[SV]\d+$/, 0.0], [/GetAshGASPStart$/, 0.2], [/GetAshGASPStopp(Lauf|Sprint)?$/, 0.2], [/GetAshGASPPivot$/, 0.15]];
  const n = {};
  for (const node of await call("find_nodes", { graph, title: "" })) {
    if (!/BlendListByBool/.test(node.refPath)) continue;
    const i = await info(node);
    const sw = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    if (!sw) continue;
    const tid = (await info(sw)).type_id;
    const hit = SOLL.find(([rx]) => rx.test(tid));
    if (!hit) continue;
    const t = hit[1];
    for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(node, "in", idx(i.input_pins, b)), value: t.toFixed(6) });
    const nd = JSON.parse(await call("get_properties", { instance: node, properties: ["Node"] }, OT)).Node;
    Object.assign(nd, { blendTime: [t, t], childUpateMode: "Default" });
    await call("set_properties", { instance: node, values: JSON.stringify({ Node: nd }) }, OT);
    n[t] = (n[t] || 0) + 1;
  }
  console.log("ASH-BEW gasp_blendzeiten", JSON.stringify(n), JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
}

// ---- Teilprojekt A: ABP_AshFigur (Kopie von ABP_AshBewegung) wird Chef.
// figur1: Paket-Kette -> Zwischenspeicher -> Oberkörper-Kanal (LayeredBoneBlend, Kanal UpperBody) -> Jess-Schicht (Linked) -> Ausgang
// (Namen/Filter/Tag danach per Python figur_namen), figur2: beide Abgriffe des Zwischenspeichers + AshUpdate liest die Haltung aus der Schicht
const FIGUR = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
async function figur1() {
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  if (nodes.some(n => /LinkedAnimGraph/.test(n.refPath))) { console.log("ASH-BEW figur1: schon eingebaut"); return; }
  const root = nodes.find(n => /AnimGraphNode_Root_0$/.test(n.refPath));
  const ri = await info(root);
  const fed = ri.input_pins[0].connected_pins[0].node;
  const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  const save = await make("Animation|CachedPoses|NewSavecachedpose...", 300, 0);
  const lbb = await make("Animation|Blends|Layeredblendperbone", 900, 0);
  const slot = await make("Animation|Montage|Slot'DefaultSlot'", 650, 200);
  const lag = await make("Animation|LinkedAnimGraphs|ABP_AshJessSchicht-LinkedAnimGraph", 1200, 0);
  const [fi, si, bi, sli, li] = await Promise.all([fed, save, lbb, slot, lag].map(info));
  console.log("ASH-BEW Pins Linked", li.input_pins.map(p => p.name).join(","), "| LBB", bi.input_pins.map(p => p.name).join(","));
  await link(fed, fi, fi.output_pins[0].name, save, si, si.input_pins[0].name);
  await link(slot, sli, sli.output_pins[0].name, lbb, bi, bi.input_pins.find(p => /BlendPoses/.test(p.name)).name);
  await link(lbb, bi, bi.output_pins[0].name, lag, li, li.input_pins.find(p => p.type_id !== "float" && !/Alpha/i.test(p.name)).name);
  await link(lag, li, li.output_pins[0].name, root, ri, ri.input_pins[0].name);
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
  console.log("ASH-BEW figur1: eingebaut");
}
async function figur2(force = false) {
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const lbb = nodes.find(n => /LayeredBoneBlend/.test(n.refPath));
  const slot = (await Promise.all(nodes.filter(n => /AnimGraphNode_Slot/.test(n.refPath)).map(async n => [n, await info(n)]))).find(([, i]) => /UpperBody/.test(i.type_id))?.[0];
  if (!slot) throw new Error("Kanal UpperBody fehlt (erst figur_namen)");
  const [bi, sli] = await Promise.all([lbb, slot].map(info));
  if (!bi.input_pins.find(p => p.name === "BasePose").connected_pins?.length) {
    const use1 = await call("create_node", { graph, type_id: "Animation|CachedPoses|Usecachedpose'AshVorOberkoerper'", pos: { x: 600, y: -100 } });
    const use2 = await call("create_node", { graph, type_id: "Animation|CachedPoses|Usecachedpose'AshVorOberkoerper'", pos: { x: 400, y: 200 } });
    const [u1, u2] = await Promise.all([use1, use2].map(info));
    await link(use1, u1, u1.output_pins[0].name, lbb, bi, "BasePose");
    await link(use2, u2, u2.output_pins[0].name, slot, sli, sli.input_pins[0].name);
  }
  // Haltung aus der Jess-Schicht (eine Quelle: deren AshFindPuppet)
  const graphU = { refPath: `${FIGUR}:AshUpdate` };
  const code = await call("read_graph_dsl", { graph: graphU });
  if (force || /ABPAshPlayerMH/.test(code) || !/SetAshWechselZeit/.test(code)) {
    for (const n of await call("find_nodes", { graph: graphU, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
    const schicht = `(Utilities|Casting|CastToABP_AshJessSchicht :Object (Animation|LinkedAnimGraphs|GetLinkedAnimGraphInstancebyTag :InTag "AshJessSchicht"))`;
    if (!(await call("list_variables", { blueprint: { refPath: FIGUR } })).includes("AshFackelAlpha"))
      await call("add_variable", { blueprint: { refPath: FIGUR }, name: "AshFackelAlpha", type_name: "float" });
    // Fackel vor sich halten (Handtest 12.10.): Armdrehung nur mit Fackel und ohne laufende Aktion
    const fackel = `(bind istfackel (Class|ABPAshJessSchicht|GetAshFackel :self ${schicht}))
      (Variables|Default|SetAshFackelAlpha (Math|Interpolation|FInterpTo (Variables|Default|GetAshFackelAlpha)
        (select (and istfackel (and (and (not (Animation|Montage|IsAnyMontagePlaying)) (== (Variables|Default|GetAshSitzPhase) 0)) (not (Variables|Default|GetAshZiehen)))) 1.0 0.0)
        (Utilities|Time|GetWorldDeltaSeconds) 6.0))
      (if (and (== haltung (Variables|Default|GetAshAlteHaltung)) (!= istfackel (Variables|Default|GetAshAlteFackel)))
        (Variables|Default|SetAshWechselZeit 0.0))
      (Variables|Default|SetAshWechselZeit (+ (Variables|Default|GetAshWechselZeit) (Utilities|Time|GetWorldDeltaSeconds)))
      (Variables|Default|SetIsOneHanded (and (== haltung 1) (> (Variables|Default|GetAshWechselZeit) 0.15)))
      (Variables|Default|SetAshAlteHaltung haltung)
      (Variables|Default|SetAshAlteFackel istfackel)`;
    if (!(await call("list_variables", { blueprint: { refPath: FIGUR } })).includes("AshZiehen"))
      await call("add_variable", { blueprint: { refPath: FIGUR }, name: "AshZiehen", type_name: "bool" });
    // Ziehen/Wegstecken läuft (Marke AshZiehen in den Paket-Zieh-Animationen, bewegung_setup.py zieh_marken) -> Beine aus dem Laufen (ziehen_oben)
    const zieh = `(Variables|Default|SetAshZiehen (Animation|StateMachines|WasAnimNotifyStateActiveinAnyState "/Script/Engine.AnimNotifyState_TimedParticleEffect"))`;
    for (const [v, t] of [["AshAlteHaltung", "int"], ["AshAlteFackel", "bool"], ["AshWechselZeit", "float"], ["AshSitzPhase", "int"], ["AshSitzZeit", "float"], ["AshAufZeit", "float"], ["AshSitzAnimZeit", "float"], ["AshWarSitzend", "bool"],
                          ["AshSitzAn", "bool"], ["AshSitzHocke", "bool"], ["AshSitzSchleife", "bool"], ["AshSitzEnde", "bool"]])
      if (!(await call("list_variables", { blueprint: { refPath: FIGUR } })).includes(v)) await call("add_variable", { blueprint: { refPath: FIGUR }, name: v, type_name: t });
    // Sitzen (Handtest 2 Punkt 8): Phase 0 nichts, 1 Hinsetzen, 2 Hinsetzen aus der Hocke (je 1,4 s), 3 Sitz-Schleife (2,17 s), 4 Aufstehen (1,75 s)
    const ash = `(Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Animation|TryGetPawnOwner))`;
    const sitz = `(bind sitzt (Class|BPAshPlayerCharacter|GetAshSitzt :self ${ash}))
      (bind sz (Variables|Default|GetAshSitzZeit))
      (bind az (Variables|Default|GetAshAufZeit))
      (bind war (and (Variables|Default|GetAshWarSitzend) (< az 1.75)))
      (Variables|Default|SetAshSitzPhase (select sitzt (select (< sz 1.4) (select (Class|BPAshPlayerCharacter|GetAshSitzGeduckt :self ${ash}) 2 1) 3) (select war 4 0)))
      (bind phase (Variables|Default|GetAshSitzPhase))
      (Variables|Default|SetAshSitzAn (> phase 0))
      (Variables|Default|SetAshSitzHocke (== phase 2))
      (Variables|Default|SetAshSitzSchleife (== phase 3))
      (Variables|Default|SetAshSitzEnde (== phase 4))
      (Variables|Default|SetAshSitzAnimZeit (select sitzt (select (< sz 1.4) sz (Math|Float|%(Float) (- sz 1.4) 2.17)) az))
      (Variables|Default|SetAshWarSitzend (or sitzt war))
      (Variables|Default|SetAshSitzZeit (select sitzt (+ sz (Utilities|Time|GetWorldDeltaSeconds)) 0.0))
      (Variables|Default|SetAshAufZeit (select sitzt 0.0 (+ az (Utilities|Time|GetWorldDeltaSeconds))))`;
    await call("write_graph_dsl", { graph: graphU, code: AshUpdateCode(`(Class|ABPAshJessSchicht|GetAshHaltung :self ${schicht})`, fackel + " " + zieh + " " + sitz) });
  }
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
  console.log(await call("read_graph_dsl", { graph: graphU }));
}

// Kopierte Blueprints behalten in Knoten die Klasse des Originals -> in allen Graphen umstellen (Werkzeug retarget_node_class)
async function umziehen(bp, pairs) {
  let n = 0;
  for (const g of await call("list_graphs", { blueprint: { refPath: bp } }))
    for (const node of await call("find_nodes", { graph: g, title: "" }))
      for (const [o, nw] of pairs) {
        try { await call("retarget_node_class", { node, old_class: { refPath: o }, new_class: { refPath: nw } }); n++; } catch (e) { /* passt nicht zu diesem Knoten */ }
      }
  await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
  console.log("ASH-BEW umziehen", bp.split(".").pop(), "Aufrufe", n);
}
const C = p => `${p}_C`;
const OLD_BODY = "/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH.ABP_AshPlayer_MH", BEWEG = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshBewegung.ABP_AshBewegung";

// Fackel-Arm: LayeredBlend (UpperBody) -> LocalToComponent -> Modify upperarm_r -> Modify lowerarm_r -> ComponentToLocal -> Jess-Schicht
// (Knochen/Drehung setzt bewegung_setup.py fackel_arm; Alpha = AshFackelAlpha)
async function fackel_kette() {
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const lag = nodes.find(n => /LinkedAnimGraph/.test(n.refPath));
  const lagi = await info(lag);
  const src = lagi.input_pins.find(p => p.name === "InPose").connected_pins[0];
  if (/ComponentToLocal/.test(src.node.refPath)) { console.log("ASH-BEW fackel_kette: schon eingebaut"); return; }
  const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  const l2c = await make("Animation|ConvertSpaces|LocalToComponent", 1000, 300);
  const m1 = await make("Animation|SkeletalControls|Transform(Modify)Bone", 1200, 300);
  const m2 = await make("Animation|SkeletalControls|Transform(Modify)Bone", 1400, 300);
  const c2l = await make("Animation|ConvertSpaces|ComponentToLocal", 1600, 300);
  const [li, m1i, m2i, ci] = await Promise.all([l2c, m1, m2, c2l].map(info));
  await call("connect_pins", { output_pin: src, input_pin: pin(l2c, "in", 0) });
  await link(l2c, li, li.output_pins[0].name, m1, m1i, "ComponentPose");
  await link(m1, m1i, m1i.output_pins[0].name, m2, m2i, "ComponentPose");
  await link(m2, m2i, m2i.output_pins[0].name, c2l, ci, ci.input_pins[0].name);
  await link(c2l, ci, ci.output_pins[0].name, lag, lagi, "InPose");
  for (const m of [m1, m2]) {
    const g = await make("Variables|Default|GetAshFackelAlpha", 1100, 500);
    const gi = await info(g), mi = await info(m);
    await link(g, gi, gi.output_pins[0].name, m, mi, "Alpha");
  }
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
  console.log("ASH-BEW fackel_kette: eingebaut");
}

// 20.10.: nur die Funktion AshUpdate des Paket-ABP neu schreiben (CurrentWeapon 0 bei Haltung 4), Rest des ABP unverändert
async function haltung4() {
  const blueprint = { refPath: ABP };
  const graph = { refPath: `${ABP}:AshUpdate` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: AshUpdateCode(`(Class|ABPAshPlayerMH|GetAshHaltung :self (Utilities|Casting|CastToABP_AshPlayer_MH :Object (Components|SkeletalMesh|GetAnimInstance :self (Animation|GetOwningComponent))))`) });
  console.log("ASH-BEW haltung4", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
}
// 21.10. (STAND Punkt 11, Koop-Prüfung check_bogen koop_gehen): AshGehenTempo lief nur in AshGASPMove, also nur beim bewegten, lokal gesteuerten
// Pawn – der Server ließ den Gast mit Lauftempo weiter (Gummiband). Jetzt setzt die Taste bzw. das Server-Ereignis das Tempo sofort selbst.
async function gehen_tempo() {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const blueprint = { refPath: CHARB };
  const eg = { refPath: `${CHARB}:EventGraph` };
  for (const ev of ["AshServerGehen", "AshServerJoggen"]) {
    const node = (await call("find_nodes", { graph: eg, title: ev })).find(n => /CustomEvent/.test(n.refPath));
    const ei = await info(node);
    const set = ei.output_pins.find(p => p.name === "then")?.connected_pins?.[0]?.node;
    if (!set) throw new Error(`${ev}: kein Set-Knoten`);
    const si = await info(set);
    const weiter = si.output_pins.find(p => p.name === "then")?.connected_pins?.[0]?.node;
    if (weiter && /AshGehenTempo/.test((await info(weiter)).type_id ?? "")) { console.log(`ASH-BEW gehen_tempo: ${ev} schon da`); continue; }
    const c = await call("create_node", { graph: eg, type_id: "CallFunction|AshGehenTempo", pos: { x: 600, y: 6200 + (ev === "AshServerJoggen" ? 250 : 0) } });
    const ci = await info(c);
    await link(set, si, "then", c, ci, "execute");
  }
  const fg = { refPath: `${CHARB}:AshGehenTaste` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fg, code: `(fn AshGehenTaste ()
  (Variables|Default|SetAshGehen (not (Variables|Default|GetAshGehen)))
  (CallFunction|AshGehenTempo)
  (if (Variables|Default|GetAshGehen)
    (CallFunction|AshServerGehen)
    (else
      (CallFunction|AshServerJoggen))))` });   // if/else als letzte Form (DSL-Falle: Anweisungen danach gehen verloren)
  console.log("ASH-BEW gehen_tempo", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
}
if (step === "bewegung") await bewegung();
else if (step === "gehen_tempo") await gehen_tempo();
else if (step === "haltung4") await haltung4();
else if (step === "fackel_kette") await fackel_kette();
else if (step === "umziehen") { await umziehen(SCHICHT, [[C(OLD_BODY), C(SCHICHT)]]); await umziehen(FIGUR, [[C(OLD_BODY), C(SCHICHT)], [C(BEWEG), C(FIGUR)]]); }
else if (step === "figur1") await figur1();
else if (step === "figur2") await figur2();
else if (step === "figur_update") await figur2(true);   // 20.10.: AshUpdate der Figur neu aus der Vorlage (CurrentWeapon 0 bei Haltung 4)
else if (step === "schicht") await schicht();
else if (step === "schicht_haltung") await schicht_haltung();
else if (step === "bogen_abp") await bogen_abp();
else if (step === "gasp_abp") await gasp_abp();
else if (step === "gasp_beine") await gasp_beine(process.argv[3]);
else if (step === "gasp_schleichen") await gasp_schleichen();
else if (step === "gasp_stopp") await gasp_stopp();
else if (step === "gasp_stopp_sprint") await gasp_stopp_sprint();
else if (step === "gasp_start") await gasp_start();
else if (step === "gehen") await gehen();
else if (step === "gasp_neigung") await gasp_neigung();
else if (step === "gasp_pivot") await gasp_pivot();
else if (step === "gasp_blendzeiten") await gasp_blendzeiten();
else if (step === "bogen_knoten") {   // Namen der Bogen-Knoten (x = -2600) -> bewegung_setup.py "bogen_abp_namen <Namen>" (Python sieht keine Knoten-Lage)
  const graph = { refPath: `${FIGUR}:AnimGraph` }, out = [];
  for (const n of await call("find_nodes", { graph, title: "" }))
    if (/BlendListByBool|LayeredBoneBlend/.test(n.refPath) && (await info(n)).position?.x === -2600) out.push(n.refPath.split(".").pop());
  console.log("ASH-KNOTEN " + out.join(" "));
}
else if (step === "fussik_aus") await fussik_aus();
else if (step === "reihenfolge_raus") await reihenfolge_raus();
else if (step === "einbau") await einbau();
else if (step === "haltung") await haltung();
else if (step === "ducken_weiche") await ducken_weiche();
else if (step === "lesen") await lesen(process.argv[3] || ABP);
else if (!["typen", "haltung_var", "bewegung", "ducken_weiche", "haltung", "einbau", "dsl", "reihenfolge_raus", "suche", "wege", "fussik_aus", "positionen", "graphen", "knotenliste", "graphliste", "schicht", "figur1", "figur2", "umziehen", "fackel_kette", "fackel_winkel", "kombo_lenken", "dsldoku", "sitzen", "sitzen_abp", "bandit_wehrlos", "hinrichtung", "zieh_bedingungen", "lauf_angriff", "ziehen_oben", "ziehen_rennen", "wegstecken", "r_halten", "halter_ik", "links_ik", "duck_sprint", "bogen_drehen", "bogen_pfeil", "zoom_nur_rechts", "gasp_abp", "gasp_beine", "gasp_schleichen", "gasp_stopp", "gasp_stopp_sprint", "gasp_start", "gehen", "gasp_neigung", "gasp_pivot", "gasp_blendzeiten", "kampf_arme", "kampf_haltung_abp", "schwert_beine", "sitzen_gasp", "sitzen_blend", "kopf_blick", "schwimmen", "schicht_entprellen", "aufheben_los", "update_bereit"].includes(step)) throw new Error("Schritt fehlt");
if (step === "dsldoku") console.log(JSON.stringify(await call("get_graph_dsl_docs", {})));
if (step === "typen") for (const q of process.argv.slice(3)) console.log(q, "=>", JSON.stringify(await call("find_node_types", { graph: { refPath: process.env.GP || `${ABP}:${process.env.G || "EventGraph"}` }, type_id_filter: q, context_pins: [] })).slice(0, 600));
if (step === "haltung_var") { const blueprint = { refPath: BODY }; if (!(await call("list_variables", { blueprint })).includes("AshHaltung")) await call("add_variable", { blueprint, name: "AshHaltung", type_name: "int" }); await call("compile_blueprint", { blueprint, warnings_as_errors: false }); console.log("ASH-BEW AshHaltung im Körper-ABP"); }
if (step === "dsl") console.log(await call("read_graph_dsl", { graph: { refPath: process.argv[3] } }));
if (step === "suche") { for (const g of (await call("list_graphs", { blueprint: { refPath: process.argv[3] } }))) { const ns = await call("find_nodes", { graph: g, title: process.argv[4] }); if (ns.length) console.log(g.refPath.split(":").pop(), ns.length); } }
if (step === "wege") {
  const graph = { refPath: process.env.GRAPH || `${process.env.BP || BODY}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  for (const n of nodes) {
    const name = n.refPath.split(".").pop();
    if (!new RegExp(process.argv[3]).test(name)) continue;
    const i = await info(n);
    console.log(name, i.type_id, "| IN", i.input_pins.map(p => p.name + "<-" + (p.connected_pins || []).map(c => c.node.refPath.split(".").pop()).join("+")).filter(x => !x.endsWith("<-")).join(" "), "| OUT", i.output_pins.map(p => p.name + "->" + (p.connected_pins || []).map(c => c.node.refPath.split(".").pop()).join("+")).join(" "));
  }
}
if (step === "positionen") for (const n of await call("find_nodes", { graph: { refPath: `${ABP}:AnimGraph` }, title: "" })) if (/BlendSpacePlayer/.test(n.refPath)) console.log("POS", n.refPath.split(".").pop(), (await info(n)).position.y);
if (step === "graphen") { const gs = await call("list_graphs", { blueprint: { refPath: ABP } }); for (const g of gs) { const name = g.refPath.split(":").pop(); if (!new RegExp(process.argv[3] || ".").test(name)) continue; try { console.log("=== " + name + "\n" + (await call("read_graph_dsl", { graph: g })).slice(0, 700)); } catch (e) { console.log("=== " + name + " ?", e.message.slice(0, 120)); } } }
if (step === "knotenliste") { const gs = await call("list_graphs", { blueprint: { refPath: process.env.BP || ABP } }); for (const g of gs) { const name = g.refPath.split(":").pop(); if (!new RegExp(process.argv[3]).test(name)) continue; const ns = await call("find_nodes", { graph: g, title: "" }); const ts = []; for (const n of ns) { const i = await info(n); ts.push(i.type_id + (i.input_pins.filter(p => p.value && !p.connected_pins?.length).map(p => `[${p.name}=${p.value}]`).join("").slice(0, 80))); } console.log(name.split(".").slice(-2).join("."), "::", ts.join(" | ").slice(0, 600)); } }
if (step === "graphliste") { const gs = await call("list_graphs", { blueprint: { refPath: process.argv[3] } }); console.log(gs.map(g => g.refPath.split(":").pop()).filter(n => new RegExp(process.argv[4], "i").test(n)).join(" | ")); }
// Fackel-Arm-Winkel am Pin Rotation (der Pin-Wert überschreibt die Knoten-Einstellung!): node bewegung_abp.mjs fackel_winkel <Ober> <Unter>
if (step === "fackel_winkel") {
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const yaws = { upperarm_r: process.argv[3] || "40", lowerarm_r: process.argv[4] || "60" };
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (!/ModifyBone/.test(n.refPath)) continue;
    const i = await info(n);
    const bone = /upperarm_r/.test(i.type_id) ? "upperarm_r" : /lowerarm_r/.test(i.type_id) ? "lowerarm_r" : null;
    if (!bone) continue;
    const ri = i.input_pins.findIndex(p => p.name === "Rotation");
    console.log("ASH-BEW Pin vorher", bone, JSON.stringify(await call("get_pin_value", { pin: pin(n, "in", ri) })));
    await call("set_pin_value", { pin: pin(n, "in", ri), value: `0.000000,${yaws[bone]}.000000,0.000000` });
    console.log("ASH-BEW Pin nachher", bone, JSON.stringify(await call("get_pin_value", { pin: pin(n, "in", ri) })));
  }
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
}
// (Handtest 2 Task 9: dieselbe Funktion wählt auch Hinrichtung vorn/hinten und Schleichangriff über AshHinrichtungArt, gesetzt von
// AshHinrichtungSuchen; Vorrang Hinrichtung > Sprint > Schleich > normal)
// Sprint-Angriff (Handtest 12.10.): eigene Funktion AshLaufAngriff stellt jedes Bild den Eintrag der AKTUELLEN Haltung in ESRPG
// FirstAttackAnims um: im Sprint Attack_<Waffe>_A1 -> _Run (Paket Run-To-Attack), sonst zurück; nur wenn die Zeile existiert (Wurfklinge,
// Bogen ... bleiben). Feste Haltungs-Namen gehen nicht: E_Stance-interne Namen passen nicht zu den Werten. Aufruf am Ende von AshKomboLenken.
if (step === "lauf_angriff") {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const DT = "/Game/Ash/Characters/Animations/DT_AshAnimations_Player.DT_AshAnimations_Player";
  const blueprint = { refPath: CHARB };
  if ((await call("list_variables", { blueprint })).includes("AshLaufAktiv"))   // Rest des ersten Versuchs
    await call("remove_variable", { blueprint, name: "AshLaufAktiv" });
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  if (!graphs.includes("AshLaufAngriff")) await call("add_function_graph", { blueprint, graph_name: "AshLaufAngriff" });
  if (!(await call("list_variables", { blueprint })).includes("AshHinrichtungArt")) await call("add_variable", { blueprint, name: "AshHinrichtungArt", type_name: "int" });
  const fg = { refPath: `${CHARB}:AshLaufAngriff` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fg, code: `(fn AshLaufAngriff ()
  (bind stance (Variables|State|Interactions|GetStance))
  (bind (_tab zeile) (Utilities|Struct|BreakDataTableRowHandle (Utilities|Map|Find (Variables|Settings|Anims|GetFirstAttackAnims) stance)))
  (bind jetzt (Utilities|String|ToString(Name) zeile))
  (bind art (Variables|Default|GetAshHinrichtungArt))
  (bind grund (Utilities|String|LeftChop jetzt (- (Utilities|String|Len jetzt) (Utilities|String|FindSubstring jetzt "_" :bSearchFromEnd true))))
  (bind endung (select (== art 1) "_ExecVorn" (select (== art 2) "_ExecHinten" (select (Variables|State|Interactions|GetIsSprinting) "_Run" (select (== art 3) "_Schleich" "_A1")))))
  (bind wunsch (Utilities|String|Append grund endung))
  (bind soll (select (DataTable|DoesDataTableRowExist "${DT}" (Utilities|String|StringToName wunsch)) wunsch (Utilities|String|Append grund "_A1")))
  (if (and (Utilities|String|NotEqualExactly(String) soll jetzt) (DataTable|DoesDataTableRowExist "${DT}" (Utilities|String|StringToName soll)))
    (Utilities|Map|Add (Variables|Settings|Anims|GetFirstAttackAnims) stance (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT}" :RowName (Utilities|String|StringToName soll)))))` });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW lauf_angriff eingebaut, Variablen:", (await call("list_variables", { blueprint })).filter(v => /^Ash/.test(v)).join(" "));
}
// Ziehen/Wegstecken im Laufen (Handtest 2 Punkt 11): Haupt-Zustandsmaschine -> Zwischenspeicher AshHauptZustand; Weiche AshZiehen:
// an = LayeredBoneBlend (Beine: Laufen der aktuellen Haltung BareHanded/OneHanded/TwoHanded, Oberkörper ab spine_01: Haupt-Zustand mit der
// Zieh-Animation), aus = Haupt-Zustand. (Knoten IN den Zuständen kann das Werkzeug nicht anlegen.) Ablauf: ziehen_oben a -> Python
// bewegung_setup.py ziehen_oben (Name, Filter, Rate) -> ziehen_oben b
if (step === "ziehen_oben") {
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const all = [];
  for (const n of nodes) all.push([n, await info(n)]);   // nacheinander: ~60 gleichzeitige Abfragen brachten den Editor-Server zum Abbruch
  const sm = all.find(([n, i]) => /StateMachine/.test(n.refPath) && /MainStates/.test(i.type_id));
  const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  if (process.argv[3] === "a") {
    if (all.some(([, i]) => /Savecachedpose'AshHauptZustand'/.test(i.type_id))) { console.log("ASH-BEW ziehen_oben a: schon"); process.exit(0); }
    const dest = sm[1].output_pins[0].connected_pins[0];
    const save = await make("Animation|CachedPoses|NewSavecachedpose...", -600, -600);
    const si = await info(save);
    await call("connect_pins", { output_pin: pin(sm[0], "out", 0), input_pin: pin(save, "in", 0) });
    console.log("ASH-BEW ziehen_oben a: Zwischenspeicher angelegt (Ziel war", dest.node.refPath.split(".").pop(), dest.index_id ?? dest.name, ")");
  } else {
    if (all.some(([, i]) => /GetAshZiehen/.test(i.type_id))) { console.log("ASH-BEW ziehen_oben b: schon"); process.exit(0); }
    // Reste abgebrochener Läufe: ganz unverbundene Weichen/Mischer/Zwischenspeicher-Abgriffe/Variablen weg
    for (const [n, i] of all)
      if (/BlendListByBool|LayeredBoneBlend|UseCachedPose|VariableGet/.test(n.refPath) &&
          ![...i.input_pins, ...i.output_pins].some(p => (p.connected_pins || []).length)) await call("delete_node", { node: n });
    const dest = all.find(([n, i]) => /BlendListByBool_0$/.test(n.refPath));   // Ducken-Weiche (aus = Haupt-Zustand)
    const di = dest[1];
    const weiche = await make("Animation|Blends|BlendPosesbybool", -300, -500);
    const lbb = await make("Animation|Blends|Layeredblendperbone", -500, -450);
    const h1 = await make("Animation|CachedPoses|Usecachedpose'AshHauptZustand'", -800, -350);
    const h2 = await make("Animation|CachedPoses|Usecachedpose'AshHauptZustand'", -800, -550);
    const b2 = await make("Animation|Blends|BlendPosesbybool", -700, -450);
    const b1 = await make("Animation|Blends|BlendPosesbybool", -900, -450);
    const [cT, cO, cB] = await Promise.all(["TwoHanded", "OneHanded", "BareHanded"].map((c, k) => make(`Animation|CachedPoses|Usecachedpose'${c}'`, -1100, -500 + k * 80)));
    const [gZ, g2, g1] = await Promise.all(["GetAshZiehen", "GetIsTwoHanded", "GetIsOneHanded"].map((v, k) => make(`Variables|Default|${v}`, -1100, -700 + k * 60)));
    const I = {};
    for (const [k, n] of Object.entries({ weiche, lbb, h1, h2, b2, b1, cT, cO, cB, gZ, g2, g1 })) I[k] = await info(n);
    const N = { weiche, lbb, h1, h2, b2, b1, cT, cO, cB, gZ, g2, g1 };
    const out = k => [N[k], I[k], I[k].output_pins[0].name];
    // Beine: zweihändig ? TwoHanded : (einhändig ? OneHanded : BareHanded)   (BlendPose_0 = an, BlendPose_1 = aus)
    await link(...out("cO"), b1, I.b1, "BlendPose_0"); await link(...out("cB"), b1, I.b1, "BlendPose_1"); await link(...out("g1"), b1, I.b1, "bActiveValue");
    await link(...out("cT"), b2, I.b2, "BlendPose_0"); await link(...out("b1"), b2, I.b2, "BlendPose_1"); await link(...out("g2"), b2, I.b2, "bActiveValue");
    await link(...out("b2"), lbb, I.lbb, "BasePose"); await link(...out("h1"), lbb, I.lbb, I.lbb.input_pins.find(p => /BlendPoses/.test(p.name)).name);
    await link(...out("lbb"), weiche, I.weiche, "BlendPose_0"); await link(...out("h2"), weiche, I.weiche, "BlendPose_1"); await link(...out("gZ"), weiche, I.weiche, "bActiveValue");
    await link(...out("weiche"), dest[0], di, "BlendPose_1");
    console.log("ASH-BEW ziehen_oben b: Weiche AshZiehen eingebaut");
  }
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
}
// Faust-Block (Handtest 14.10., S7even Variante B „aufrecht“): eigene Arm-Schicht hinter der UpperBody-Schicht – Kanal „KampfArme“,
// Filter Schlüsselbeine + Hals (Rücken bleibt aus der Bewegung, kein Buckel). Ablauf: kampf_arme a -> Python bewegung_setup.py
// kampf_arme name -> kampf_arme b -> Python bewegung_setup.py kampf_arme filter (Kanal-Name, Filter, Modell-Raum, Speichern)
if (step === "kampf_arme") {
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const all = [];
  for (const n of await call("find_nodes", { graph, title: "" })) all.push([n, await info(n)]);
  const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  // UpperBody-Schicht: Layered Blend, dessen BlendPoses_0 aus dem Slot 'UpperBody' kommt
  const ob = all.find(([n, i]) => /LayeredBoneBlend/.test(n.refPath) && i.input_pins.some(p => /BlendPoses/.test(p.name) &&
    (p.connected_pins || []).some(c => all.some(([m, mi]) => m.refPath === c.node.refPath && /Slot'UpperBody'/.test(mi.type_id)))));
  if (!ob) throw new Error("UpperBody-Schicht nicht gefunden");
  if (process.argv[3] === "a") {
    if (all.some(([, i]) => /Savecachedpose'AshVorArme'/.test(i.type_id))) { console.log("ASH-BEW kampf_arme a: schon"); process.exit(0); }
    const save = await make("Animation|CachedPoses|NewSavecachedpose...", 900, -300);
    const ziel = ob[1].output_pins[0].connected_pins[0];
    await call("break_pins", { output_pin: pin(ob[0], "out", 0), input_pin: { direction: "EGPD_Input", index_id: ziel.index_id ?? 0, node: ziel.node } });
    await call("connect_pins", { output_pin: pin(ob[0], "out", 0), input_pin: pin(save, "in", 0) });
    (await import("node:fs")).writeFileSync("G:/Game/Ash/Saved/kampf_arme.json", JSON.stringify({ ziel: ziel.node.refPath, index: ziel.index_id ?? 0 }));
    console.log("ASH-BEW kampf_arme a: Zwischenspeicher hinter", ob[0].refPath.split(".").pop(), "-> vorher an", ziel.node.refPath.split(".").pop());
  } else {
    if (all.some(([, i]) => /Slot'KampfArme'/.test(i.type_id))) { console.log("ASH-BEW kampf_arme b: schon"); process.exit(0); }
    const z = JSON.parse((await import("node:fs")).readFileSync("G:/Game/Ash/Saved/kampf_arme.json", "utf8"));
    const u1 = await make("Animation|CachedPoses|Usecachedpose'AshVorArme'", 1200, -350);
    const u2 = await make("Animation|CachedPoses|Usecachedpose'AshVorArme'", 1200, -200);
    const slot = await make("Animation|Montage|Slot'DefaultSlot'", 1450, -200);
    const lbb = await make("Animation|Blends|Layeredblendperbone", 1700, -300);
    const I = {};
    for (const [k, n] of Object.entries({ u1, u2, slot, lbb })) I[k] = await info(n);
    await link(u1, I.u1, I.u1.output_pins[0].name, lbb, I.lbb, "BasePose");
    await link(u2, I.u2, I.u2.output_pins[0].name, slot, I.slot, I.slot.input_pins[0].name);
    await link(slot, I.slot, I.slot.output_pins[0].name, lbb, I.lbb, I.lbb.input_pins.find(p => /BlendPoses/.test(p.name)).name);
    await call("connect_pins", { output_pin: pin(lbb, "out", 0), input_pin: { direction: "EGPD_Input", index_id: z.index, node: { refPath: z.ziel } } });
    (await import("node:fs")).writeFileSync("G:/Game/Ash/Saved/kampf_arme.json", JSON.stringify({ ...z, slot: slot.refPath.split(".").pop(), lbb: lbb.refPath.split(".").pop() }));
    console.log("ASH-BEW kampf_arme b: Arm-Schicht verdrahtet ->", z.ziel.split(".").pop(), slot.refPath.split(".").pop(), lbb.refPath.split(".").pop());
  }
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
}
// Ganzkörper-Kampfhaltung (S7even 14.10. abends: „beim Kampf die ganzen Animationen, Oberkörper und Beine“): AshKampfUpdate setzt
// AshFaustHaltung (Haltung der Ash-Figur, nicht geduckt); im GASP-Zweig vor dem Montage-Kanal (DefaultSlot) Schalter AshFaustHaltung ->
// BS_Ash_Fist_Combat (Fight-Pack: Kampfstellung, Kampf-Gehen/-Laufen 8 Richtungen) statt GASP/Schleichen. Schläge/Rolle bleiben darüber.
if (step === "kampf_haltung_abp") {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  if (!(await call("list_variables", { blueprint })).includes("AshFaustHaltung")) await call("add_variable", { blueprint, name: "AshFaustHaltung", type_name: "bool" });
  if (!(await call("list_graphs", { blueprint })).some(g => g.refPath.endsWith(":AshKampfUpdate"))) await call("add_function_graph", { blueprint, graph_name: "AshKampfUpdate" });
  const fg = { refPath: `${FIGUR}:AshKampfUpdate` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  const ash = `(Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Animation|TryGetPawnOwner))`;
  await call("write_graph_dsl", { graph: fg, code: `(fn AshKampfUpdate ()
  (Variables|Default|SetAshFaustHaltung (and (Class|ACAshKampf|GetHaltung :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${ash})) (not (Variables|Default|GetAshIsCrouching)))))` });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  // jedes Bild nach AshGASPUpdate aufrufen
  const eg = { refPath: `${FIGUR}:EventGraph` };
  if (!(await call("find_nodes", { graph: eg, title: "AshKampfUpdate" })).length) {
    const gasp = (await call("find_nodes", { graph: eg, title: "AshGASPUpdate" }))[0];
    const ku = await call("create_node", { graph: eg, type_id: "CallFunction|AshKampfUpdate", pos: { x: 1200, y: 0 } });
    await link(gasp, await info(gasp), "then", ku, await info(ku), "execute");
    console.log("ASH-BEW kampf_haltung_abp: AshKampfUpdate nach AshGASPUpdate");
  }
  const all = [];
  for (const n of await call("find_nodes", { graph, title: "" })) all.push([n, await info(n)]);
  if (all.some(([, i]) => /BS_Ash_Fist_Combat/.test(i.type_id ?? ""))) console.log("ASH-BEW kampf_haltung_abp: Schalter schon");
  else {
    // GASP-Slot: DefaultSlot, gespeist von der Schleich-Weiche (Schalter AshIsCrouching, gasp_schleichen)
    let slot, sli;
    for (const [n, i] of all) {
      if (!/AnimGraphNode_Slot/.test(n.refPath)) continue;
      const src = i.input_pins[0].connected_pins?.[0]?.node;
      if (!src || !/BlendListByBool/.test(src.refPath)) continue;
      const sw = (await info(src)).input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
      if (sw && /GetAshIsCrouching$/.test((await info(sw)).type_id)) { slot = n; sli = i; }
    }
    if (!slot) throw new Error("GASP-Slot (nach der Schleich-Weiche) nicht gefunden");
    const vorher = sli.input_pins[0].connected_pins[0].node;
    const pos = { x: -2700, y: -6300 };
    const make = (type_id, dy) => call("create_node", { graph, type_id, pos: { x: pos.x, y: pos.y + dy } });
    const out = async n => (await info(n)).output_pins[0].name;
    const bs = await make("Animation|BlendSpaces|BlendspacePlayer'BS_Ash_Fist_Combat'", 0);
    const bi = await info(bs);
    for (const [v, pinn, dy] of [["Direction(Degree)", "X", 80], ["GroundSpeed(Length)", "Y", 120]]) {
      const g = await make(`Variables|Default|Get${v}`, dy);
      await link(g, await info(g), await out(g), bs, bi, pinn);
    }
    const w = await make("Animation|Blends|BlendPosesbybool", 200);
    const wi = await info(w);
    await link(bs, bi, await out(bs), w, wi, "BlendPose_0");
    await link(vorher, await info(vorher), await out(vorher), w, wi, "BlendPose_1");
    const h = await make("Variables|Default|GetAshFaustHaltung", 260);
    await link(h, await info(h), await out(h), w, wi, "bActiveValue");
    for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(w, "in", idx(wi.input_pins, b)), value: "0.200000" });
    await link(w, await info(w), await out(w), slot, sli, sli.input_pins[0].name);
    console.log("ASH-BEW kampf_haltung_abp: Schalter AshFaustHaltung vor", slot.refPath.split(".").pop());
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
}
// Schwert-Kampfbewegung (S7even 23.10.: „9CG-Kampfbewegung für die Beine“): wie kampf_haltung_abp ein Schalter vor dem GASP-DefaultSlot,
// AshSchwertBeine ? BS_Ash_Sword_Combat (schwert_kampf.py bewegung) : bisheriger Eingang (Faust-Schalter). AshSchwertUpdate läuft nach
// AshKampfUpdate: Schwert in der Hand (Stance SWORD), nicht geduckt, am Boden, nicht im Wasser -> AshGASP wahr auch beim Seitwärtslaufen
// (9CG hat echte Seitwärts-Schritte, kein Hüft-Verdrehen wie GASP 14.10.) und AshGASPOben 0 (ganzer Körper aus dem 9CG-Satz, Arme
// darüber wie bisher aus den Kanälen Shooting/UpperBody). Wiederholbar.
if (step === "schwert_beine") {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  if (!(await call("list_variables", { blueprint })).includes("AshSchwertBeine")) await call("add_variable", { blueprint, name: "AshSchwertBeine", type_name: "bool" });
  if (!(await call("list_graphs", { blueprint })).some(g => g.refPath.endsWith(":AshSchwertUpdate"))) await call("add_function_graph", { blueprint, graph_name: "AshSchwertUpdate" });
  const fg = { refPath: `${FIGUR}:AshSchwertUpdate` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  const schicht = `(Utilities|Casting|CastToABP_AshJessSchicht :Object (Animation|LinkedAnimGraphs|GetLinkedAnimGraphInstancebyTag :InTag "AshJessSchicht"))`;
  const cmc = `(Class|Character|GetCharacterMovement :self (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)))`;
  await call("write_graph_dsl", { graph: fg, code: `(fn AshSchwertUpdate ()
  (bind js ${schicht})
  (bind schwert (Utilities|Enum|Equal(Enum) (Class|ABPAshJessSchicht|GetStance :self js) (Utilities|Enum|BytetoEnumE_Stance 1)))
  (Variables|Default|SetAshSchwertBeine (and (and schwert (not (Variables|Default|GetAshIsCrouching))) (not (or (Variables|Default|GetIsInAir) (Movement|IsSwimming :self ${cmc})))))
  (Variables|Default|SetAshGASP (or (Variables|Default|GetAshGASP) (Variables|Default|GetAshSchwertBeine)))
  (Variables|Default|SetAshGASPOben (select (Variables|Default|GetAshSchwertBeine) 0.0 (Variables|Default|GetAshGASPOben))))` });
  console.log(await call("read_graph_dsl", { graph: fg }));
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const eg = { refPath: `${FIGUR}:EventGraph` };
  if (!(await call("find_nodes", { graph: eg, title: "AshSchwertUpdate" })).length) {
    const ku = (await call("find_nodes", { graph: eg, title: "AshKampfUpdate" })).find(n => /CallFunction/.test(n.refPath));
    const ki = await info(ku);
    const su = await call("create_node", { graph: eg, type_id: "CallFunction|AshSchwertUpdate", pos: { x: 1500, y: 0 } });
    await link(ku, ki, ki.output_pins.find(p => /then/i.test(p.name)).name, su, await info(su), "execute");
    console.log("ASH-BEW schwert_beine: AshSchwertUpdate nach AshKampfUpdate");
  }
  const all = [];
  for (const n of await call("find_nodes", { graph, title: "" })) all.push([n, await info(n)]);
  if (all.some(([, i]) => /BS_Ash_Sword_Combat/.test(i.type_id ?? ""))) console.log("ASH-BEW schwert_beine: Schalter schon");
  else {
    // direkt hinter den Faust-Schalter (Weiche mit AshFaustHaltung, kampf_haltung_abp); dahinter hängt seit sitzen_gasp nicht mehr
    // unbedingt der DefaultSlot -> Ziel = der Knoten, dessen Eingang heute vom Faust-Schalter kommt
    let vorher, slot, sli, zielPin;
    for (const [n, i] of all) {
      if (!/BlendListByBool/.test(n.refPath)) continue;
      const sw = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
      if (sw && /GetAshFaustHaltung$/.test((await info(sw)).type_id)) vorher = n;
    }
    if (!vorher) throw new Error("Faust-Schalter (AshFaustHaltung) nicht gefunden");
    for (const [n, i] of all) {
      const p = i.input_pins.find(q => (q.connected_pins ?? []).some(c => c.node.refPath === vorher.refPath));
      if (p) { slot = n; sli = i; zielPin = p.name; }
    }
    if (!slot) throw new Error("Ziel hinter dem Faust-Schalter nicht gefunden");
    console.log("ASH-BEW schwert_beine: hinter dem Faust-Schalter", slot.refPath.split(".").pop(), zielPin);
    const pos = { x: -2700, y: -6900 };
    const make = (type_id, dy) => call("create_node", { graph, type_id, pos: { x: pos.x, y: pos.y + dy } });
    const out = async n => (await info(n)).output_pins[0].name;
    const bs = await make("Animation|BlendSpaces|BlendspacePlayer'BS_Ash_Sword_Combat'", 0);
    const bi = await info(bs);
    for (const [v, pinn, dy] of [["Direction(Degree)", "X", 80], ["GroundSpeed(Length)", "Y", 120]]) {
      const g = await make(`Variables|Default|Get${v}`, dy);
      await link(g, await info(g), await out(g), bs, bi, pinn);
    }
    const w = await make("Animation|Blends|BlendPosesbybool", 200);
    const wi = await info(w);
    await link(bs, bi, await out(bs), w, wi, "BlendPose_0");
    await link(vorher, await info(vorher), await out(vorher), w, wi, "BlendPose_1");
    const h = await make("Variables|Default|GetAshSchwertBeine", 260);
    await link(h, await info(h), await out(h), w, wi, "bActiveValue");
    for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(w, "in", idx(wi.input_pins, b)), value: "0.200000" });
    await link(w, await info(w), await out(w), slot, await info(slot), zielPin);
    console.log("ASH-BEW schwert_beine: Schalter AshSchwertBeine vor", slot.refPath.split(".").pop());
  }
  console.log("ASH-BEW schwert_beine", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })));
}
// Ziehen auch im Rennen/Sprint (Handtest 2 Punkt 11): in den Übergängen in die Zieh-Zustände die Bedingung "nicht IsRun" lösen
// (Variablen-Abgriff IsRun weg -> NOT(false) = wahr)
if (step === "ziehen_rennen") {
  const gs = await call("list_graphs", { blueprint: { refPath: FIGUR } });
  let n = 0;
  for (const g of gs.filter(x => /Main States\.AnimStateTransitionNode_\d+\.Transition$/.test(x.refPath)))
    for (const node of await call("find_nodes", { graph: g, title: "" }))
      if (/VariableGet/.test(node.refPath) && /GetIsRun$/.test((await info(node)).type_id)) { await call("delete_node", { node }); n++; }
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
  console.log("ASH-BEW ziehen_rennen: IsRun-Abgriffe entfernt", n);
}
// Wegstecken mit derselben Taste (Handtest 2 Punkt 10, docs/esrpg-changes.md): ESRPG BP_Character_Player.TryToSelectHotbarSlot
// Ziel = (Ziel == gewählter Platz) ? -1 : Ziel (-1 = nichts in der Hand); UI_HUD.HotbarSlotSelected markiert nur ein gültiges Feld
if (step === "wegstecken") {
  const PL = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player.BP_Character_Player";
  const HUD = "/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/UI_HUD.UI_HUD";
  const nodesOf = async graph => { const r = []; for (const n of await call("find_nodes", { graph, title: "" })) r.push([n, await info(n)]); return r; };
  {
    const graph = { refPath: `${PL}:TryToSelectHotbarSlot` };
    const all = await nodesOf(graph);
    for (const [n, i] of all)   // Reste abgebrochener Läufe
      if (/SelectInt|NOTBoolean/.test(i.type_id) && ![...i.input_pins, ...i.output_pins].some(p => (p.connected_pins || []).length)) { await call("delete_node", { node: n }); i.type_id = "weg"; }
    if (all.some(([, i]) => /SelectInt/.test(i.type_id))) console.log("ASH-BEW wegstecken: Platzwahl schon");
    else {
      const [entry, ei] = all.find(([n]) => /FunctionEntry/.test(n.refPath));
      const [ne, nei] = all.find(([, i]) => /NotEqual\(Integer\)/.test(i.type_id));
      const [vs, vsi] = all.find(([, i]) => /SetTargetHotbarSlot/.test(i.type_id));
      const [sg, sgi] = all.find(([, i]) => /GetSelectedItemSlot/.test(i.type_id));
      const [br, bri] = all.find(([, i]) => /Branch/.test(i.type_id) && i.input_pins.some(p => p.name === "Condition" && (p.connected_pins || []).some(c => c.node.refPath === ne.refPath)));
      // gleich = NICHT(vorhandenes Ziel != gewählt) -> Wahl -1; die Weiche läuft immer durch (Tasten liefern nie -1, die ESRPG-Prüfung
      // in TryToChangeHotbarSlot vergleicht Wahl und gewählten Platz selbst)
      const nt = await call("create_node", { graph, type_id: "Math|Boolean|NOTBoolean", pos: { x: -200, y: 300 } });
      const sel = await call("create_node", { graph, type_id: "Math|Integer|SelectInt", pos: { x: 0, y: 300 } });
      const nti = await info(nt), seli = await info(sel);
      await link(ne, nei, nei.output_pins[0].name, nt, nti, nti.input_pins[0].name);
      await call("set_pin_value", { pin: pin(sel, "in", idx(seli.input_pins, "A")), value: "-1" });
      await link(entry, ei, "TargetSlot", sel, seli, "B");
      await link(nt, nti, nti.output_pins[0].name, sel, seli, "bPickA");
      await call("break_pins", { output_pin: pin(ne, "out", 0), input_pin: pin(br, "in", idx(bri.input_pins, "Condition")) });
      await call("set_pin_value", { pin: pin(br, "in", idx(bri.input_pins, "Condition")), value: "true" });
      await link(sel, seli, seli.output_pins[0].name, vs, vsi, "TargetHotbarSlot");
      await call("compile_blueprint", { blueprint: { refPath: PL }, warnings_as_errors: false });
      console.log("ASH-BEW wegstecken: Platzwahl eingebaut");
    }
  }
  {
    const graph = { refPath: `${HUD}:HotbarSlotSelected` };
    const all = await nodesOf(graph);
    for (const [n, i] of all)   // Reste abgebrochener Läufe
      if (/Branch|IsValid/.test(i.type_id) && ![...i.input_pins, ...i.output_pins].some(p => (p.connected_pins || []).length)) { await call("delete_node", { node: n }); i.type_id = "weg"; }
    if (all.some(([, i]) => /Utilities\|IsValid$/.test(i.type_id))) console.log("ASH-BEW wegstecken: HUD schon");
    else {
      const [vs, vsi] = all.find(([, i]) => /SetSelectedHotbarSlot/.test(i.type_id));
      const sel2 = vsi.output_pins.find(p => p.name === "then").connected_pins[0];
      const iv = await call("create_node", { graph, type_id: "Utilities|IsValid", pos: { x: 500, y: 250 } });   // Makro: exec + Is Valid / Is Not Valid
      const ivi = await info(iv);
      console.log("ASH-BEW IsValid-Pins", ivi.input_pins.map(p => p.name + ":" + p.type_id).join(" "), "|", ivi.output_pins.map(p => p.name).join(" "));
      const exIn = ivi.input_pins.find(p => /exec/i.test(p.type_id)), obj = ivi.input_pins.find(p => !/exec/i.test(p.type_id));
      await link(vs, vsi, "Output_Get", iv, ivi, obj.name);
      await link(vs, vsi, "then", iv, ivi, exIn.name);
      await call("connect_pins", { output_pin: pin(iv, "out", ivi.output_pins.findIndex(p => /^Is ?Valid$/i.test(p.name))), input_pin: sel2 });
      await call("compile_blueprint", { blueprint: { refPath: HUD }, warnings_as_errors: false });
      console.log("ASH-BEW wegstecken: HUD abgesichert");
    }
  }
  {   // BlockHotbarSlot (Feld sperren) bei Platz -1: ebenfalls nur gültige Felder (Fehler „Accessed None … SetBlocked“, 12.10.)
    const graph = { refPath: `${HUD}:BlockHotbarSlot` };
    const all = await nodesOf(graph);
    if (all.some(([, i]) => /Utilities\|IsValid$/.test(i.type_id))) console.log("ASH-BEW wegstecken: Sperren schon");
    else {
      const [en, eni] = all.find(([n]) => /FunctionEntry/.test(n.refPath));
      const [ga, gai] = all.find(([, i]) => /Array\|Get/.test(i.type_id));
      const [sb, sbi] = all.find(([, i]) => /SetBlocked/.test(i.type_id));
      const iv = await call("create_node", { graph, type_id: "Utilities|IsValid", pos: { x: 300, y: 200 } });
      const ivi = await info(iv);
      await link(ga, gai, gai.output_pins[0].name, iv, ivi, ivi.input_pins.find(p => !/exec/i.test(p.type_id)).name);
      await link(en, eni, "then", iv, ivi, ivi.input_pins.find(p => /exec/i.test(p.type_id)).name);
      await call("connect_pins", { output_pin: pin(iv, "out", ivi.output_pins.findIndex(p => /^Is ?Valid$/i.test(p.name))), input_pin: pin(sb, "in", idx(sbi.input_pins, "execute")) });
      await call("compile_blueprint", { blueprint: { refPath: HUD }, warnings_as_errors: false });
      console.log("ASH-BEW wegstecken: Sperren abgesichert");
    }
  }
}
// R halten = wegstecken (Handtest 2 Punkt 10): BP_AshPlayerCharacter.AshRHalten wählt über den Server-Weg Platz -1; ESRPG
// BP_Character_Player Graph Inputs: Reload gedrückt -> (Nachladen wie bisher, danach) Zeitgeber 0,5 s auf AshRHalten, losgelassen -> Zeitgeber weg
if (step === "r_halten") {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const PL = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player.BP_Character_Player";
  const blueprint = { refPath: CHARB };
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  if (!graphs.includes("AshRHalten")) await call("add_function_graph", { blueprint, graph_name: "AshRHalten" });
  const fg = { refPath: `${CHARB}:AshRHalten` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fg, code: `(fn AshRHalten ()
  (Hotbar|TrytoSelectHotbarSlotServer (Class|BPPlayerController|GetManagerComponent (Utilities|Casting|CastToBP_PlayerController (Pawn|GetController))) -1))` });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW r_halten:", (await call("read_graph_dsl", { graph: fg })).replace(/\s+/g, " ").slice(0, 300));
  const graph = { refPath: `${PL}:Inputs` };
  const all = [];
  for (const n of await call("find_nodes", { graph, title: "" })) all.push([n, await info(n)]);
  if (all.some(([, i]) => /SetTimerbyFunctionName/.test(i.type_id) && i.input_pins.some(p => p.value === "AshRHalten"))) { console.log("ASH-BEW r_halten: Taste schon"); }
  else {
    const [ev, evi] = all.find(([, i]) => /InputActionReload/.test(i.type_id));
    const tr = evi.output_pins.find(p => p.name === "Pressed").connected_pins[0];
    const [trn, tri] = all.find(([n]) => n.refPath === tr.node.refPath);
    const set = await call("create_node", { graph, type_id: "Utilities|Time|SetTimerbyFunctionName", pos: { x: 600, y: 2000 } });
    const clr = await call("create_node", { graph, type_id: "Utilities|Time|ClearTimerbyFunctionName", pos: { x: 600, y: 2200 } });
    const si = await info(set), ci = await info(clr);
    for (const [n, i] of [[set, si], [clr, ci]])
      await call("set_pin_value", { pin: pin(n, "in", idx(i.input_pins, "FunctionName")), value: "AshRHalten" });
    await call("set_pin_value", { pin: pin(set, "in", idx(si.input_pins, "Time")), value: "0.5" });
    await link(trn, tri, "then", set, si, "execute");
    await link(ev, evi, "Released", clr, ci, "execute");
    await call("compile_blueprint", { blueprint: { refPath: PL }, warnings_as_errors: false });
    console.log("ASH-BEW r_halten: Taste eingebaut");
  }
}
// Sitzen wie das Simple Survival Pack (Handtest 2 Punkt 8, S7even 12.10.: ohne ESRPG): Figur hält AshSitzt/AshSitzGeduckt (repliziert,
// gesetzt über die Server-Ereignisse AshServerHinsetzen/AshServerHinsetzenGeduckt/AshServerAufstehen – „Run on Server“ danach mit
// Tools/ash_rpc.mjs), ABP_AshFigur spielt daraus die 4 Paket-Animationen (sitzen_abp). Taste X -> AshSitzenTaste;
// Laufachse MoveForward/MoveRight beim Sitzen -> AshAufstehen (AshKomboLenken, jedes Bild); beim Sitzen ist die Laufeingabe gesperrt.
if (step === "sitzen") {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const blueprint = { refPath: CHARB };
  for (const v of ["AshSitzt", "AshSitzGeduckt"]) {
    if (!(await call("list_variables", { blueprint })).includes(v)) await call("add_variable", { blueprint, name: v, type_name: "bool" });
    await call("set_variable_replication", { blueprint, variable_name: v, replication: "Replicated" });
  }
  const eg = { refPath: `${CHARB}:EventGraph` };
  const events = { AshServerHinsetzen: [true, false], AshServerHinsetzenGeduckt: [true, true], AshServerAufstehen: [false, null] };
  let y = 5000;
  for (const [ev, [sitzt, geduckt]] of Object.entries(events)) {
    const e = await call("add_event", { blueprint, event_name: ev, position: { x: 0, y } });
    const node = e?.refPath ? e : (await call("find_nodes", { graph: eg, title: ev })).find(n => /CustomEvent/.test(n.refPath));
    const ei = await info(node);
    const thenPin = ei.output_pins.find(p => p.name === "then");
    if ((thenPin.connected_pins || []).length) { console.log("ASH-BEW sitzen:", ev, "schon verdrahtet"); y += 250; continue; }
    let prev = [node, ei];
    for (const [v, val] of [["AshSitzt", sitzt], ["AshSitzGeduckt", geduckt]]) {
      if (val === null) continue;
      const set = await call("create_node", { graph: eg, type_id: `Variables|Default|Set${v}`, pos: { x: 300 + (v === "AshSitzt" ? 0 : 250), y } });
      const si = await info(set);
      await call("set_pin_value", { pin: pin(set, "in", si.input_pins.findIndex(p => p.name === v)), value: String(val) });
      await link(prev[0], prev[1], "then", set, si, "execute");
      prev = [set, si];
    }
    y += 250;
  }
  const MOVE = `(or (!= (Input|AxisValues|MoveForward) 0.0) (!= (Input|AxisValues|MoveRight) 0.0))`;
  const CTRL = `(Pawn|GetController)`;
  const fns = {
    AshSitzenTaste: `(fn AshSitzenTaste ()
  (if (Variables|Default|GetAshSitzt)
    (CallFunction|AshAufstehen)
    ; S7even 15.10.: nur im Stehen (im Sprint glitt er ins Sitzen) – unter 50 cm/s
    (elif (and (and (not (AI|Components|NavMovement|IsFalling (Variables|Character|GetCharacterMovement))) (not (Variables|State|Interactions|GetIsAttacking)))
               (< (Math|Vector|VectorLength (Transformation|GetVelocity)) 50.0))
      (bind geduckt (AI|Components|NavMovement|IsCrouching (Variables|Character|GetCharacterMovement)))
      (Variables|Default|SetAshSitzt true)
      (Variables|Default|SetAshSitzGeduckt geduckt)
      (Input|SetIgnoreMoveInput :self ${CTRL} :bNewMoveInput true)
      (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "AshSitzFrei")
      (if geduckt
        (CallFunction|AshServerHinsetzenGeduckt)
        (else
          (CallFunction|AshServerHinsetzen))))))`,
    AshAufstehen: `(fn AshAufstehen ()
  (Variables|Default|SetAshSitzt false)
  (CallFunction|AshServerAufstehen)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshSitzFrei" :Time 1.6 :bLooping false))`,
    AshSitzFrei: `(fn AshSitzFrei ()
  (Input|ResetIgnoreMoveInput :self ${CTRL}))`,
    AshSitzBewegt: `(fn AshSitzBewegt ()
  (if (and (Variables|Default|GetAshSitzt) (and (Pawn|IsLocallyControlled) ${MOVE}))
    (CallFunction|AshAufstehen)))`,
  };
  const have = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  for (const name of Object.keys(fns)) if (!have.includes(name)) await call("add_function_graph", { blueprint, graph_name: name });   // erst alle anlegen (rufen sich gegenseitig)
  for (const [name, code] of Object.entries(fns)) {
    const fg = { refPath: `${CHARB}:${name}` };
    for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph: fg, code });
  }
  // Taste X als Tastatur-Ereignis (eine neue Eingabe-Action kennt der Knoten-Katalog erst nach einem Editor-Neustart, und der Aktions-Name
  // eines Tasten-Knotens ist für Python gesperrt). ponytail: feste Taste; als Action (umbelegbar) bauen, sobald es eine Tastenbelegung gibt
  const evs = [];
  for (const n of await call("find_nodes", { graph: eg, title: "" })) if (/InputAction|InputKey/.test(n.refPath)) evs.push([n, await info(n)]);
  for (const [n, i] of evs) if (/InputActionAshLight$/.test(i.type_id)) {   // Platzhalter des ersten Versuchs (lag auf F) samt Aufruf
    for (const c of i.output_pins.find(p => p.name === "Pressed").connected_pins || []) await call("delete_node", { node: c.node });
    await call("delete_node", { node: n });
  }   // Platzhalter des ersten Versuchs (lag auf F)
  if (!evs.some(([, i]) => /KeyboardEvents\|X$/.test(i.type_id))) {
    const ev = await call("create_node", { graph: eg, type_id: "Input|KeyboardEvents|X", pos: { x: 0, y: 4600 } });
    const c = await call("create_node", { graph: eg, type_id: "CallFunction|AshSitzenTaste", pos: { x: 300, y: 4600 } });
    const evi = await info(ev), ci = await info(c);
    await link(ev, evi, "Pressed", c, ci, "execute");
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW sitzen (Figur) eingebaut; jetzt kombo_lenken (ruft AshSitzBewegt), ash_rpc für die 3 Server-Ereignisse, sitzen_abp");
}
// Sitzen im Paket-ABP: vor dem Montage-Kanal DefaultSlot eine Weiche nach AshSitzPhase (0 = bisherige Pose, 1–4 = Sitz-Animationen
// als Abspieler mit fester Zeit AshSitzAnimZeit; welche Animation setzt bewegung_setup.py sitzen_abp). Montagen (Treffer …) liegen darüber.
if (step === "sitzen_abp") {
  // Weichen-Kette (BlendPosesByInt nimmt keine weiteren Eingänge): an ? (Ende ? E4 : (Schleife ? E3 : (Hocke ? E2 : E1))) : bisherige Pose
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const all = [];
  for (const n of await call("find_nodes", { graph, title: "" })) all.push([n, await info(n)]);
  for (const [n, i] of all)   // Reste abgebrochener Läufe: Abspieler/Weichen ohne Ausgang (samt ihrem Zeit-Abgriff), lose Abgriffe
    if (/BlendListBy|SequenceEvaluator/.test(n.refPath) && !i.output_pins.some(p => (p.connected_pins || []).length)) {
      for (const p of i.input_pins) for (const c of p.connected_pins || []) if (/VariableGet/.test(c.node.refPath)) await call("delete_node", { node: c.node });
      await call("delete_node", { node: n }); i.type_id = "weg";
    }
  if (all.some(([, i]) => /GetAshSitzAn$/.test(i.type_id))) { await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false }).catch(() => 0); console.log("ASH-BEW sitzen_abp: schon (Reste geräumt)"); process.exit(0); }
  const [slot, sli] = all.find(([n, i]) => /AnimGraphNode_Slot/.test(n.refPath) && /'DefaultSlot'/.test(i.type_id));
  const src = sli.input_pins.find(p => p.name === "Source").connected_pins[0];
  const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  const ev = [];
  for (let k = 1; k <= 4; k++) {
    const e = await make("Animation|Sequences|SequenceEvaluator", -700, 500 + k * 150);
    const g = await make("Variables|Default|GetAshSitzAnimZeit", -950, 500 + k * 150);
    const ei = await info(e), gi = await info(g);
    await link(g, gi, gi.output_pins[0].name, e, ei, ei.input_pins.find(p => /ExplicitTime/.test(p.name)).name);
    ev.push([e, ei]);
  }
  const weiche = async (flag, an, aus, x, y) => {   // an/aus: [node, info] oder Ausgangs-Pin-Kennung (src)
    const w = await make("Animation|Blends|BlendPosesbybool", x, y);
    const g = await make(`Variables|Default|Get${flag}`, x - 150, y - 80);
    const wi = await info(w), gi = await info(g);
    await link(g, gi, gi.output_pins[0].name, w, wi, "bActiveValue");
    for (const [p, v] of [["BlendPose_0", an], ["BlendPose_1", aus]]) {
      if (v.direction) await call("connect_pins", { output_pin: v, input_pin: pin(w, "in", idx(wi.input_pins, p)) });
      else await link(v[0], v[1], v[1].output_pins[0].name, w, wi, p);
    }
    return [w, await info(w)];
  }
  const h = await weiche("AshSitzHocke", ev[1], ev[0], -500, 700);
  const sch = await weiche("AshSitzSchleife", ev[2], h, -400, 750);
  const end = await weiche("AshSitzEnde", ev[3], sch, -300, 800);
  const an = await weiche("AshSitzAn", end, src, -150, 600);
  await link(an[0], an[1], an[1].output_pins[0].name, slot, sli, "Source");
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
  console.log("ASH-BEW sitzen_abp: Weichen eingebaut");
}
// Sitzen im GASP-Weg (S7even 15.10. „Sitzen geht nicht mehr“): seit gasp_abp/kampf_haltung_abp (14.10.) ist der sichtbare Kanal der
// GASP-DefaultSlot (Quelle = Schalter AshFaustHaltung); die Sitz-Weichen aus sitzen_abp hängen am alten Kanal (nur noch Cache AshGASPAlt).
// Gleiche Kette (4 Abspieler, Weichen Hocke/Schleife/Ende/An) zusätzlich vor den GASP-Kanal. Wiederholbar.
if (step === "sitzen_gasp") {
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const all = [];
  for (const n of await call("find_nodes", { graph, title: "" })) all.push([n, await info(n)]);
  let slot, sli, srcNode;
  for (const [n, i] of all) {
    if (!/AnimGraphNode_Slot/.test(n.refPath) || !/'DefaultSlot'/.test(i.type_id)) continue;
    const src = i.input_pins.find(p => p.name === "Source")?.connected_pins?.[0]?.node;
    if (!src || !/BlendListByBool/.test(src.refPath)) continue;
    const si = await info(src);
    const flag = si.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    const ft = flag ? (await info(flag)).type_id : "";
    if (/GetAshSitzAn$/.test(ft)) { console.log("ASH-BEW sitzen_gasp: schon (", n.refPath.split(".").pop(), ")"); }
    if (/GetAshFaustHaltung$/.test(ft)) { slot = n; sli = i; srcNode = src; }
  }
  if (!slot) { console.log("ASH-BEW sitzen_gasp: GASP-Kanal schon mit Sitz-Weiche oder nicht gefunden"); process.exit(0); }
  const src = sli.input_pins.find(p => p.name === "Source").connected_pins[0];
  const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  const SITZ = ["AS_BH_Sit_Start_Seq_MH", "AS_BH_Crouch_Sit_Start_Seq_MH", "AS_BH_Sit_Loop_Seq_MH", "AS_BH_Sit_End_Seq_MH"];
  const ev = [];
  for (let k = 1; k <= 4; k++) {
    const e = await make(`Animation|Sequences|SequenceEvaluator'${SITZ[k - 1]}'`, -2400, -6600 + k * 150).catch(() => make("Animation|Sequences|SequenceEvaluator", -2400, -6600 + k * 150));
    const g = await make("Variables|Default|GetAshSitzAnimZeit", -2650, -6600 + k * 150);
    const ei = await info(e), gi = await info(g);
    await link(g, gi, gi.output_pins[0].name, e, ei, ei.input_pins.find(p => /ExplicitTime/.test(p.name)).name);
    ev.push([e, ei]);
  }
  const weiche = async (flag, an, aus, x, y) => {
    const w = await make("Animation|Blends|BlendPosesbybool", x, y);
    const g = await make(`Variables|Default|Get${flag}`, x - 150, y - 80);
    const wi = await info(w), gi = await info(g);
    await link(g, gi, gi.output_pins[0].name, w, wi, "bActiveValue");
    for (const [p, v] of [["BlendPose_0", an], ["BlendPose_1", aus]]) {
      if (v.direction) await call("connect_pins", { output_pin: v, input_pin: pin(w, "in", idx(wi.input_pins, p)) });
      else await link(v[0], v[1], v[1].output_pins[0].name, w, wi, p);
    }
    return [w, await info(w)];
  };
  const h = await weiche("AshSitzHocke", ev[1], ev[0], -2200, -6400);
  const sch = await weiche("AshSitzSchleife", ev[2], h, -2100, -6350);
  const end = await weiche("AshSitzEnde", ev[3], sch, -2000, -6300);
  await call("break_pins", { output_pin: src, input_pin: pin(slot, "in", idx(sli.input_pins, "Source")) });
  const an = await weiche("AshSitzAn", end, src, -1900, -6250);
  await link(an[0], an[1], an[1].output_pins[0].name, slot, sli, "Source");
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
  console.log("ASH-BEW sitzen_gasp: Sitz-Kette vor", slot.refPath.split(".").pop(), "– Animationen setzt bewegung_setup.py sitzen_abp");
}
// S7even 15.10. „beim Hinsetzen/Aufstehen steht er ganz kurz“: alle 4 Sitz-Abspieler lesen dieselbe Zeit (AshSitzAnimZeit) – beim
// Phasenwechsel blendete die Weiche 0,1 s die alte Animation mit der neuen Zeit (Hinsetzen bei 0 s = Stand) ein. Innere Weichen
// (Hocke/Schleife/Ende) ohne Überblendung; die Weiche AshSitzAn (Bewegung <-> Sitzen) blendet weiter. Beide Ketten, wiederholbar.
if (step === "sitzen_blend") {
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  let k = 0;
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (!/BlendListByBool/.test(n.refPath)) continue;
    const i = await info(n);
    const f = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    const ft = f ? (await info(f)).type_id : "";
    // Weiche AshSitzAn: hinein (BlendTime_0, Sitz-Kette) weich, zurück zur Bewegung (BlendTime_1) sofort – sonst blendete sie 0,1 s die
    // innere Kette aus, die beim Ende schon auf „Hinsetzen“ (sitzend) zurückgesprungen war (Becken 13 cm für ein Bild)
    const zeiten = /GetAshSitz(Hocke|Schleife|Ende)$/.test(ft) ? ["BlendTime_0", "BlendTime_1"] : /GetAshSitzAn$/.test(ft) ? ["BlendTime_1"] : [];
    for (const b of zeiten) await call("set_pin_value", { pin: pin(n, "in", idx(i.input_pins, b)), value: "0.000000" });
    if (zeiten.length) k++;
  }
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
  console.log("ASH-BEW sitzen_blend: Sitz-Weichen angepasst:", k);
}
// Bewegungs-Runde B Punkt 5 (S7even 15.10.): Kopf schaut hin – Lebewesen im Umkreis 5 m vor der Figur (Kegel ±100°), das von ESRPG
// anvisierte Interaktions-Ziel hat Vorrang. Jeder Rechner selbst (nur Optik). AshBlickUpdate (nach AshKampfUpdate, jedes Bild): sucht 5×/s,
// blendet AshBlickAlpha weich zu AshBlickSoll. Aus: Ich-Sicht, Montage, Sitzen, Schwimmen, tot. AnimGraph ganz hinten: Look-At auf head
// (Ziel Welt AshBlickZiel); Einstellungen des Knotens (Knochen, Achse Y, Grenze 60°): bewegung_setup.py kopf_blick
if (step === "kopf_blick") {
  const blueprint = { refPath: FIGUR };
  const vars = await call("list_variables", { blueprint });
  if (!vars.includes("AshBlickZiel")) await call("add_struct_variable", { blueprint, name: "AshBlickZiel", struct_type: { refPath: "/Script/CoreUObject.Vector" } });
  for (const [v, t] of [["AshBlickAlpha", "float"], ["AshBlickSoll", "float"], ["AshBlickTakt", "float"], ["AshBlickBest", "float"], ["AshBlickHat", "bool"]])
    if (!vars.includes(v)) await call("add_variable", { blueprint, name: v, type_name: t });
  // S7even 15.10. „viel zu übertrieben, vor allem bei vielen Gegnern“: Ziel halten (AshBlickAkteur), halbe Stärke, im Kampf aus
  if (!vars.includes("AshBlickAkteur")) await call("add_object_variable", { blueprint, name: "AshBlickAkteur", object_class: { refPath: "/Script/Engine.Character" } });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const V = n => `(Variables|Default|Get${n})`;
  const PAWN = "(Animation|TryGetPawnOwner)";
  const KOPF_STAERKE = 0.5;
  const KOPF_WEITE = 300.0;   // S7even 15.10. „Reichweite reduzieren“: 5 m -> 3 m; gehaltenes Ziel bis KOPF_WEITE + 100   // S7even 15.10.: „viel zu übertrieben“ -> halbe Stärke (Grenze 40°: bewegung_setup.py KOPF_GRENZE)
  const IC = '"/Game/EasySurvivalRPG/Blueprints/Components/BP_InteractionComponent.BP_InteractionComponent_C"';
  const KEGEL = me => `(> (Math|Vector|DotProduct (Math|Vector|Normalize (- (Transformation|GetActorLocation :self ${V("AshBlickAkteur")}) (Transformation|GetActorLocation :self ${me}))) (Transformation|GetActorForwardVector :self ${me})) -0.17)`;
  const fns = {
    // bisheriges Ziel halten: noch da (6 m, im Kegel) -> bleibt, ein anderes muss 150 cm näher sein
    AshBlickHalten: `(fn AshBlickHalten ()
  (bind me (Utilities|Casting|CastToCharacter :Object ${PAWN}))
  (Utilities|IsValid ${V("AshBlickAkteur")}
    (:"Is Valid"
      (bind da (Math|Vector|VectorLength (- (Transformation|GetActorLocation :self ${V("AshBlickAkteur")}) (Transformation|GetActorLocation :self me))))
      (if (and (< da ${KOPF_WEITE + 100}.0) ${KEGEL("me")})
        (Variables|Default|SetAshBlickBest (- da 150.0))
        (Variables|Default|SetAshBlickZiel (Transformation|GetSocketLocation :self (Class|Character|GetMesh :self ${V("AshBlickAkteur")}) :InSocketName "head"))
        (Variables|Default|SetAshBlickHat true)))
    (:"Is Not Valid")))`,
    AshBlickWesen: `(fn AshBlickWesen ()
  (bind me (Utilities|Casting|CastToCharacter :Object ${PAWN}))
  (for c (Actor|GetAllActorsOfClass :ActorClass "/Script/Engine.Character")
    (bind d (Math|Vector|VectorLength (- (Transformation|GetActorLocation :self c) (Transformation|GetActorLocation :self me))))
    (if (and (and (!= c me) (< d ${V("AshBlickBest")}))
             (> (Math|Vector|DotProduct (Math|Vector|Normalize (- (Transformation|GetActorLocation :self c) (Transformation|GetActorLocation :self me))) (Transformation|GetActorForwardVector :self me)) -0.17))
      (Variables|Default|SetAshBlickBest d)
      (Variables|Default|SetAshBlickAkteur (Utilities|Casting|CastToCharacter :Object c))
      (Variables|Default|SetAshBlickZiel (Transformation|GetSocketLocation :self (Class|Character|GetMesh :self (Utilities|Casting|CastToCharacter :Object c)) :InSocketName "head"))
      (Variables|Default|SetAshBlickHat true))))`,
    AshBlickDing: `(fn AshBlickDing ()
  (bind ic (Utilities|Casting|CastToBP_InteractionComponent :Object (Actor|GetComponentByClass :self ${PAWN} :ComponentClass ${IC})))
  (Utilities|IsValid (Class|BPInteractionComponent|GetTargetActor :self ic)
    (:"Is Valid"
      (Variables|Default|SetAshBlickZiel (Transformation|GetActorLocation :self (Class|BPInteractionComponent|GetTargetActor :self ic)))
      (Variables|Default|SetAshBlickHat true))
    (:"Is Not Valid")))`,
    AshBlickSuchen: `(fn AshBlickSuchen ()
  (Variables|Default|SetAshBlickTakt 0.0)
  (Variables|Default|SetAshBlickBest ${KOPF_WEITE}.0)
  (Variables|Default|SetAshBlickHat false)
  (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ${PAWN}
    (:then
      (bind me (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ${PAWN}))
      (CallFunction|AshBlickHalten)
      (CallFunction|AshBlickWesen)
      (CallFunction|AshBlickDing)
      (Variables|Default|SetAshBlickSoll (select (and ${V("AshBlickHat")}
        (not (or (or (Class|ACAshCameraMode|GetFirstPerson :self (Class|BPAshPlayerCharacter|GetAshCameraMode :self me)) (or (Animation|Montage|IsAnyMontagePlaying) ${V("AshFaustHaltung")}))
                 (or ${V("AshSitzAn")} (or (Movement|IsSwimming :self (Class|Character|GetCharacterMovement :self me)) (not (Class|BPCharacterBase|GetIsAlive :self me)))))))
        ${KOPF_STAERKE} 0.0)))
    (:CastFailed)))`,
    AshBlickUpdate: `(fn AshBlickUpdate ()
  (bind dt (Utilities|Time|GetWorldDeltaSeconds))
  (Variables|Default|SetAshBlickTakt (+ ${V("AshBlickTakt")} dt))
  (Variables|Default|SetAshBlickAlpha (Math|Interpolation|FInterpTo :Current ${V("AshBlickAlpha")} :Target ${V("AshBlickSoll")} :DeltaTime dt :InterpSpeed 3.0))
  (if (> ${V("AshBlickTakt")} 0.2)
    (CallFunction|AshBlickSuchen)))`,
  };
  const have = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  for (const name of Object.keys(fns)) if (!have.includes(name)) await call("add_function_graph", { blueprint, graph_name: name });
  for (const [name, code] of Object.entries(fns)) {
    const fg = { refPath: `${FIGUR}:${name}` };
    for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph: fg, code });
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  // jedes Bild nach AshKampfUpdate
  const eg = { refPath: `${FIGUR}:EventGraph` };
  if (!(await call("find_nodes", { graph: eg, title: "AshBlickUpdate" })).length) {
    const ku = (await call("find_nodes", { graph: eg, title: "AshKampfUpdate" }))[0];
    const kui = await info(ku);
    const weiter = (kui.output_pins.find(p => p.name === "then").connected_pins ?? [])[0];
    const bu = await call("create_node", { graph: eg, type_id: "CallFunction|AshBlickUpdate", pos: { x: 1500, y: 0 } });
    const bui = await info(bu);
    if (weiter) await call("break_pins", { output_pin: pin(ku, "out", idx(kui.output_pins, "then")), input_pin: weiter });
    await link(ku, kui, "then", bu, bui, "execute");
    if (weiter) await call("connect_pins", { output_pin: pin(bu, "out", idx(bui.output_pins, "then")), input_pin: weiter });
    console.log("ASH-BEW kopf_blick: AshBlickUpdate nach AshKampfUpdate");
  }
  // AnimGraph: Look-At zwischen der Hand-IK (Komponenten-Raum) und der Umwandlung zum Ausgang
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const all = [];
  for (const n of await call("find_nodes", { graph, title: "" })) all.push([n, await info(n)]);
  if (all.some(([n]) => /AnimGraphNode_LookAt/.test(n.refPath))) console.log("ASH-BEW kopf_blick: Look-At schon da");
  else {
    const [, ri] = all.find(([n]) => /AnimGraphNode_Root_0$/.test(n.refPath));
    const c2l = ri.input_pins[0].connected_pins[0].node;
    const c2li = await info(c2l);
    const vorher = c2li.input_pins[0].connected_pins[0];
    const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
    const la = await make("Animation|SkeletalControls|LookAt", 1650, 300);
    const lai = await info(la);
    console.log("ASH-BEW kopf_blick Pins", lai.input_pins.map(p => p.name).join(", "));
    const gz = await make("Variables|Default|GetAshBlickZiel", 1450, 450);
    const ga = await make("Variables|Default|GetAshBlickAlpha", 1450, 520);
    const gzi = await info(gz), gai = await info(ga);
    await call("break_pins", { output_pin: vorher, input_pin: pin(c2l, "in", 0) });
    await call("connect_pins", { output_pin: vorher, input_pin: pin(la, "in", lai.input_pins.findIndex(p => /Pose/.test(p.name))) });
    await call("connect_pins", { output_pin: pin(la, "out", 0), input_pin: pin(c2l, "in", 0) });
    const zp = lai.input_pins.find(p => /LookAtLocation/.test(p.name));
    if (zp) await link(gz, gzi, gzi.output_pins[0].name, la, lai, zp.name);
    await link(ga, gai, gai.output_pins[0].name, la, lai, lai.input_pins.find(p => /Alpha/.test(p.name)).name);
    console.log("ASH-BEW kopf_blick: Look-At eingebaut");
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  // Ziel-Pin LookAtLocation: zeigt der Knoten nicht von selbst -> ShowPinForProperties (Objekt-Werkzeug), dann mit AshBlickZiel verbinden
  const la = (await call("find_nodes", { graph, title: "" })).find(n => /AnimGraphNode_LookAt/.test(n.refPath));
  let lai = await info(la);
  if (!lai.input_pins.some(p => p.name === "LookAtLocation")) {
    const OT = "editor_toolset.toolsets.object.ObjectTools";
    const v = JSON.parse(await call("get_properties", { instance: la, properties: ["ShowPinForProperties"] }, OT)).ShowPinForProperties;
    for (const e of v) if (e.propertyName === "LookAtLocation") e.bShowPin = true;
    await call("set_properties", { instance: la, values: JSON.stringify({ ShowPinForProperties: v }) }, OT);
    await call("compile_blueprint", { blueprint, warnings_as_errors: false });
    lai = await info(la);
  }
  const zp = lai.input_pins.find(p => p.name === "LookAtLocation");
  if (!(zp.connected_pins ?? []).length) {
    // vorhandenen losen Abgriff (erster Lauf ohne Pin) wiederverwenden
    let gz = null;
    for (const x of await call("find_nodes", { graph, title: "" })) {
      if (!/VariableGet/.test(x.refPath)) continue;
      const xi = await info(x);
      if (/GetAshBlickZiel$/.test(xi.type_id) && !xi.output_pins.some(p => (p.connected_pins ?? []).length)) { gz = x; break; }
    }
    gz = gz ?? await call("create_node", { graph, type_id: "Variables|Default|GetAshBlickZiel", pos: { x: 1450, y: 450 } });
    const gzi = await info(gz);
    await link(gz, gzi, gzi.output_pins[0].name, la, lai, "LookAtLocation");
    await call("compile_blueprint", { blueprint, warnings_as_errors: false });
    console.log("ASH-BEW kopf_blick: Ziel-Pin verbunden");
  }
}
// Bewegungs-Runde B Punkt 7 (S7even 15.10.): Schwimmen NUR mit Easy Swim (bewegung_setup.py easyswim rechnet um). Jeder Rechner selbst:
// AshSchwimmUpdate (nach AshBlickUpdate, jedes Bild) – an = schwimmt + lebt + keine Montage (Tod im Wasser, Handlungen bleiben sichtbar);
// tief = Strahl vom Kopf (+45 cm; an der Oberfläche wippt der Kopfknochen bis ~17 cm unter, Messung 15.10.) nach oben trifft die Wasserfläche (Kanal WaterTrace, nur BP_AshWaterVolume blockt) = Kopf unter Wasser;
// senkrecht = steigt/sinkt steil (|vz| > 0,6·Tempo). AnimGraph: Weiche HINTER der Jess-Schicht (die tauscht beim Schwimmen ihre alte
// Zustandsmaschine ein; Datei bleibt unberührt): an ? (tief ? (senkrecht ? BS_VerticalSwim : BS_Swim) : BS_SwimLocked) : bisher.
if (step === "schwimmen") {
  const blueprint = { refPath: FIGUR };
  const vars = await call("list_variables", { blueprint });
  for (const [v, t] of [["AshSchwimmAn", "bool"], ["AshSchwimmTief", "bool"], ["AshSchwimmSenkrecht", "bool"], ["AshSchwimmTempo", "float"],
    ["AshSchwimmRichtung", "float"], ["AshSchwimmWinkel", "float"]])
    if (!vars.includes(v)) await call("add_variable", { blueprint, name: v, type_name: t });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const code = `(fn AshSchwimmUpdate ()
  (Variables|Default|SetAshSchwimmAn false)
  (Utilities|Casting|CastToBP_Character_Base :Object (Animation|TryGetPawnOwner)
    (:then
      (bind me (Utilities|Casting|CastToBP_Character_Base :Object (Animation|TryGetPawnOwner)))
      (bind v (Transformation|GetVelocity :self me))
      (bind t (Math|Vector|VectorLength v))
      (Variables|Default|SetAshSchwimmRichtung (Animation|CalculateDirection :Velocity v :BaseRotation (Transformation|GetActorRotation :self me)))
      ; Easy Swim BS_VerticalSwim: 0 = senkrecht runter, 77 = geradeaus, 154 = senkrecht hoch -> Steigwinkel + 77
      (Variables|Default|SetAshSchwimmWinkel (Math|Float|Clamp(Float) :Value (+ (Math|Trig|Atan2(Degrees) (.z v) (Math|Vector|VectorLengthXY v)) 77.0) :Min 0.0 :Max 154.0))
      (Variables|Default|SetAshSchwimmSenkrecht (and (> t 60.0) (> (Math|Float|Absolute(Float) (.z v)) (* 0.6 t))))
      (bind kopf (Transformation|GetSocketLocation :self (Class|Character|GetMesh :self me) :InSocketName "head"))
      (bind (hit found) (Collision|LineTraceByChannel
        :Start (+ kopf (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 45.0))
        :End (+ kopf (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 2000.0))
        :TraceChannel "TraceTypeQuery3"))
      (Variables|Default|SetAshSchwimmTief found)
      ; an der Oberfläche nur waagerechtes Tempo (Wippen auf und ab ist kein Schwimmen), unter Wasser das ganze
      (Variables|Default|SetAshSchwimmTempo (select found t (Math|Vector|VectorLengthXY v)))
      (Variables|Default|SetAshSchwimmAn (and (and (Movement|IsSwimming :self (Class|Character|GetCharacterMovement :self me)) (Class|BPCharacterBase|GetIsAlive :self me))
        (not (Animation|Montage|IsAnyMontagePlaying)))))
    (:CastFailed)))`;
  const have = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  if (!have.includes("AshSchwimmUpdate")) await call("add_function_graph", { blueprint, graph_name: "AshSchwimmUpdate" });
  const fg = { refPath: `${FIGUR}:AshSchwimmUpdate` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  console.log("ASH-BEW schwimmen dsl", JSON.stringify(await call("write_graph_dsl", { graph: fg, code })).slice(0, 300));
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  // jedes Bild nach AshBlickUpdate
  const eg = { refPath: `${FIGUR}:EventGraph` };
  if (!(await call("find_nodes", { graph: eg, title: "AshSchwimmUpdate" })).length) {
    const bu = (await call("find_nodes", { graph: eg, title: "AshBlickUpdate" }))[0];
    const bui = await info(bu);
    const weiter = (bui.output_pins.find(p => p.name === "then").connected_pins ?? [])[0];
    const su = await call("create_node", { graph: eg, type_id: "CallFunction|AshSchwimmUpdate", pos: { x: 1800, y: 0 } });
    const sui = await info(su);
    if (weiter) await call("break_pins", { output_pin: pin(bu, "out", idx(bui.output_pins, "then")), input_pin: weiter });
    await link(bu, bui, "then", su, sui, "execute");
    if (weiter) await call("connect_pins", { output_pin: pin(su, "out", idx(sui.output_pins, "then")), input_pin: weiter });
    console.log("ASH-BEW schwimmen: AshSchwimmUpdate nach AshBlickUpdate");
  }
  // AnimGraph: Weiche zwischen Jess-Schicht und der Umwandlung in den Komponenten-Raum
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  if ((await call("find_nodes", { graph, title: "BS_SwimLocked_MH" })).length) console.log("ASH-BEW schwimmen: Weiche schon da");
  else {
    const jess = (await call("find_nodes", { graph, title: "" })).find(n => /AnimGraphNode_LinkedAnimGraph_0$/.test(n.refPath));
    const ji = await info(jess);
    const nach = ji.output_pins[0].connected_pins[0];
    const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
    const out = async n => (await info(n)).output_pins[0].name;
    const get = async (v, x, y, ziel, zi, zp) => { const g = await make(`Variables|Default|Get${v}`, x, y); await link(g, await info(g), await out(g), ziel, zi, zp); };
    const weiche = async (x, y, ja, nein, v) => {
      const w = await make("Animation|Blends|BlendPosesbybool", x, y);
      const wi = await info(w);
      await link(ja.n, await info(ja.n), ja.p ?? await out(ja.n), w, wi, "BlendPose_0");
      await link(nein.n, await info(nein.n), nein.p ?? await out(nein.n), w, wi, "BlendPose_1");
      await get(v, x - 250, y + 260, w, wi, "bActiveValue");
      for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(w, "in", idx(wi.input_pins, b)), value: "0.300000" });
      return w;
    };
    const bs = async (name, x, y, achsen) => {
      const b = await make(`Animation|BlendSpaces|BlendspacePlayer'${name}'`, x, y);
      const bi = await info(b);
      for (const [v, p] of achsen) await get(v, x - 300, y + (p === "X" ? 60 : 110), b, bi, p);
      return b;
    };
    const oben = await bs("BS_SwimLocked_MH", 400, 1200, [["AshSchwimmRichtung", "X"], ["AshSchwimmTempo", "Y"]]);
    const unten = await bs("BS_Swim_MH", 400, 1450, [["AshSchwimmRichtung", "X"], ["AshSchwimmTempo", "Y"]]);
    const senk = await bs("BS_VerticalSwim_MH", 400, 1700, [["AshSchwimmWinkel", "X"]]);
    const w3 = await weiche(800, 1550, { n: senk }, { n: unten }, "AshSchwimmSenkrecht");
    const w2 = await weiche(1100, 1300, { n: w3 }, { n: oben }, "AshSchwimmTief");
    await call("break_pins", { output_pin: pin(jess, "out", 0), input_pin: nach });
    const w1 = await weiche(1400, 600, { n: w2 }, { n: jess, p: ji.output_pins[0].name }, "AshSchwimmAn");
    await call("connect_pins", { output_pin: pin(w1, "out", 0), input_pin: nach });
    console.log("ASH-BEW schwimmen: Weiche hinter der Jess-Schicht eingebaut");
  }
  console.log("ASH-BEW schwimmen compile", JSON.stringify(await call("compile_blueprint", { blueprint, warnings_as_errors: false })).slice(0, 400));
}

// Banditen wehrlos (Handtest 2 Task 9b): schreibt NUR SpieleZeile, WehrlosPruefen/-Schleife/-Ende und FleeTick in AC_AshBandit – die Texte
// stehen in Tools/add_bandit.mjs (Quelle; ein kompletter Lauf dort würde spätere Änderungen an der Komponente überschreiben)
if (step === "bandit_wehrlos") {
  const AB = "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit";
  const src = (await import("node:fs")).readFileSync("G:/Game/Tools/add_bandit.mjs", "utf-8");
  const fnCode = name => { const m = src.match(new RegExp("writeFn\\(AB, \"" + name + "\", [^`]*`([\\s\\S]*?)`\\);")); if (!m) throw new Error(name + " fehlt"); return m[1]; };
  const blueprint = { refPath: AB };
  const have = await call("list_variables", { blueprint });
  for (const v of ["Wehrlos", "WarWehrlos", "WirdHingerichtet"]) if (!have.includes(v)) await call("add_variable", { blueprint, name: v, type_name: "bool" });
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  if (!graphs.includes("SpieleZeile")) {
    const graph = await call("add_function_graph", { blueprint, graph_name: "SpieleZeile" });
    await call("add_function_param", { graph, param_name: "Zeile", param_type: "name", input_param: true });
  }
  for (const n of ["WehrlosPruefen", "WehrlosSchleife", "WehrlosEnde"]) if (!graphs.includes(n)) await call("add_function_graph", { blueprint, graph_name: n });
  if (!graphs.includes("HinrichtbarInfo")) {
    const graph = await call("add_function_graph", { blueprint, graph_name: "HinrichtbarInfo" });
    for (const [pn, pt] of [["Lebt", "bool"], ["Ahnungslos", "bool"], ["Leben", "float"]]) await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param: false });
  }
  for (const name of ["SpieleZeile", "WehrlosPruefen", "WehrlosSchleife", "WehrlosEnde", "HinrichtbarInfo", "FleeTick"]) {
    const fg = { refPath: `${AB}:${name}` };
    for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph: fg, code: fnCode(name) });
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW bandit_wehrlos geschrieben");
}
// Hinrichtungen + Schleichangriff (Handtest 2 Task 9, S7even 12.10.). Server, jedes Bild (aus AshKomboLenken):
//   AshHinrichtungSuchen: greift sie nicht an, Banditen bis 1,7 m vor ihr (Blick ±53°) prüfen: wehrlos -> Art 1 (vorn); sie geduckt und er
//     ahnungslos (kein TargetActor): hinter ihm (gleiche Blickrichtung) -> Art 2 (hinten), sonst Art 3 (Schleichangriff). AshLaufAngriff wählt
//     damit die Zeile; der normale Klick startet sie. Beginnt der Angriff (IsAttacking) -> AshHinrichtungStart (einmal je Angriff).
//   AshHinrichtungStart: Art 1/2 -> Bandit vor sie gestellt (vorn: schaut sie an, hinten: gleiche Richtung; 1H 100 cm, sonst 90/80 – Paket-Demo),
//     KI aus, Gegner-Zeile (DT_AshAnimations_Bandit Ash_Hinrichtung_*; 1H-Waffe -> 1H-Gegner, sonst Bloße-Hand-Gegner), nach der Animation tot.
//     Art 3 -> Leben merken, nach dem Schlag denselben Schaden nochmal (doppelt).
if (step === "hinrichtung") {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const blueprint = { refPath: CHARB };
  const BANDIT = "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base.BP_AshEnemy_Bandit_Base_C";
  const ABC = "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit_C";
  const have = await call("list_variables", { blueprint });
  for (const [v, t] of [["AshHinrichtungArt", "int"], ["AshHinrichtungLaeuft", "bool"], ["AshSchleichH0", "float"]])
    if (!have.includes(v)) await call("add_variable", { blueprint, name: v, type_name: t });
  for (const v of ["AshHinrichtungZiel", "AshHinrichtungOpfer"])
    if (!have.includes(v)) await call("add_object_variable", { blueprint, name: v, object_class: { refPath: "/Script/Engine.Actor" } });
  const AB = e => `(Utilities|Casting|CastToAC_AshBandit :Object (Actor|GetComponentbyClass :self ${e} :ComponentClass "${ABC}"))`;
  const CH = e => `(Utilities|Casting|CastToBP_Character_Base :Object ${e})`;
  const fns = {
    AshHinrichtungSuchen: `(fn AshHinrichtungSuchen ()
  (if (Networking|HasAuthority)
    (if (Variables|State|Interactions|GetIsAttacking)
      (if (not (Variables|Default|GetAshHinrichtungLaeuft))
        (Variables|Default|SetAshHinrichtungLaeuft true)
        (CallFunction|AshHinrichtungStart))
      (else
        (Variables|Default|SetAshHinrichtungLaeuft false)
        (Variables|Default|SetAshHinrichtungArt 0)
        (bind fwd (Transformation|GetActorForwardVector))
        (bind me (Transformation|GetActorLocation))
        (bind geduckt (AI|Components|NavMovement|IsCrouching (Variables|Character|GetCharacterMovement)))
        ; ponytail: alle Banditen je Bild (wenige je Karte); bei vielen Gegnern Kugel-Abfrage vor ihr
        (bind gegner (Actor|GetAllActorsOfClass :ActorClass "${BANDIT}"))
        (for e gegner
          (bind d (- (Transformation|GetActorLocation :self e) me))
          (bind ab ${AB("e")})
          (bind (lebt ahnungslos _leben) (Class|ACAshBandit|HinrichtbarInfo :self ab))
          (if (and (and (== (Variables|Default|GetAshHinrichtungArt) 0) (< (Math|Vector|VectorLengthXY d) 170.0))
                   (and (> (Math|Vector|DotProduct fwd (Math|Vector|Normalize d)) 0.6)
                        (and lebt (not (Class|ACAshBandit|GetWirdHingerichtet :self ab)))))
            (Variables|Default|SetAshHinrichtungZiel e)
            (Variables|Default|SetAshHinrichtungArt (select (Class|ACAshBandit|GetWehrlos :self ab) 1
              (select (and geduckt ahnungslos) (select (> (Math|Vector|DotProduct (Transformation|GetActorForwardVector :self e) fwd) 0.5) 2 3) 0)))))))))`,
    AshHinrichtungStart: `(fn AshHinrichtungStart ()
  (bind art (Variables|Default|GetAshHinrichtungArt))
  (bind e (Variables|Default|GetAshHinrichtungZiel))
  (bind ch ${CH("e")})
  (bind ab ${AB("e")})
  ; Opfer nur bei Hinrichtung/Schleichangriff merken (Review 13.10.: sonst traf der Todes-Timer einen anderen Gegner aus einem normalen Schlag)
  (if (or (== art 1) (== art 2))
    (Variables|Default|SetAshHinrichtungOpfer e)
    (bind ein (Class|ABPAshFigur|GetIsOneHanded :self (Utilities|Casting|CastToABP_AshFigur :Object (Components|SkeletalMesh|GetAnimInstance (Variables|Character|GetMesh)))))
    (bind fwd (Transformation|GetActorForwardVector))
    (bind zwei (Class|ABPAshFigur|GetIsTwoHanded :self (Utilities|Casting|CastToABP_AshFigur :Object (Components|SkeletalMesh|GetAnimInstance (Variables|Character|GetMesh)))))
    ; Abstände wie die Paket-Demo: 1H 100/100, 2H vorn 180 / hinten 140, bloße Hand 90/80
    (bind ziel (+ (Transformation|GetActorLocation) (* fwd (select ein 100.0 (select zwei (select (== art 1) 180.0 140.0) (select (== art 1) 90.0 80.0))))))
    (bind (zx zy _zz) (Math|Vector|BreakVector ziel))
    (bind (_ex _ey ez) (Math|Vector|BreakVector (Transformation|GetActorLocation :self e)))
    (bind (_r _p yaw) (Math|Rotator|BreakRotator (Transformation|GetActorRotation)))
    (Class|ACAshBandit|SetWirdHingerichtet :self ab :WirdHingerichtet true)
    (AI|DisableAI :self ch)
    (Animation|StopAnimMontage :self ch)
    (Transformation|SetActorLocationAndRotation :self e
      :NewLocation (Math|Vector|MakeVector :X zx :Y zy :Z ez)
      :NewRotation (Math|Rotator|MakeRotator :Yaw (select (== art 1) (+ yaw 180.0) yaw))
      :bTeleport true)
    (Class|ACAshBandit|SpieleZeile :self ab :Zeile (Utilities|String|StringToName (Utilities|String|Append (select (== art 1) "Ash_Hinrichtung_Vorn_" "Ash_Hinrichtung_Hinten_") (select ein "1H" (select zwei "2H" "BH")))))
    ; tot erst nach der Gegner-Animation (Halte-Montage hält die liegende End-Pose; 1H 2,07–2,1 s, 2H 1,83 s, bloße Hand 2,6 s)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshHinrichtungTot" :Time (select ein 2.15 (select zwei 1.9 2.65)) :bLooping false)
    (elif (== art 3)
      (Variables|Default|SetAshHinrichtungOpfer e)
      (bind (_l _a leben) (Class|ACAshBandit|HinrichtbarInfo :self ab))
      (Variables|Default|SetAshSchleichH0 leben)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshSchleichBonus" :Time 0.9 :bLooping false))))`,
    AshHinrichtungTot: `(fn AshHinrichtungTot ()
  ; Server: Opfer tot über den ESRPG-Schadensweg (Tod, Beute, Erfahrung wie sonst; Verursacher = ihr Controller), Schaden = Restleben + 1
  (bind opfer (Variables|Default|GetAshHinrichtungOpfer))
  (bind (_l _a leben) (Class|ACAshBandit|HinrichtbarInfo :self ${AB("opfer")}))
  ; Review 13.10.: weit über dem Restleben, damit Rüstung den Todesstoß nicht abfängt (sonst bliebe er liegen, KI aus, WirdHingerichtet an)
  (CallFunction|AshSchaden :Ziel opfer :Schaden (+ (* leben 10.0) 10000.0)))`,
    AshSchleichBonus: `(fn AshSchleichBonus ()
  ; Server: Schleichangriff – der Schlag hat (H0 - jetzt) Schaden gemacht, derselbe Schaden noch einmal (doppelt)
  (bind opfer (Variables|Default|GetAshHinrichtungOpfer))
  (bind (_l _a leben) (Class|ACAshBandit|HinrichtbarInfo :self ${AB("opfer")}))
  (bind schaden (- (Variables|Default|GetAshSchleichH0) leben))
  (if (> schaden 0.0)
    (CallFunction|AshSchaden :Ziel opfer :Schaden schaden)))`,
    AshSchaden: `(fn AshSchaden (Ziel Schaden)
  ; ESRPG-Schadensweg wie der Banditen-Ansturm (add_bandit.mjs ChargeTick), Verursacher sie
  (DamageSystemLibrary|ApplyDamage|ApplyAdvancedPointDamage :DamagedActor Ziel
    :DamageData (DamageSystemLibrary|MakeDamageData|MakeCommonDamageData :Damage Schaden :DamageTypeClass "/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee.BP_DamageType_Melee_C")
    :HitFromDirection (Transformation|GetActorLocation) :EventInstigator (Pawn|GetController) :DamageCauser self))`,
  };
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  for (const name of Object.keys(fns)) if (!graphs.includes(name)) {
    const graph = await call("add_function_graph", { blueprint, graph_name: name });
    if (name === "AshSchaden") {
      await call("add_object_function_param", { graph, param_name: "Ziel", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
      await call("add_function_param", { graph, param_name: "Schaden", param_type: "float", input_param: true });
    }
  }
  for (const [name, code] of Object.entries(fns)) {
    const fg = { refPath: `${CHARB}:${name}` };
    for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph: fg, code });
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW hinrichtung eingebaut; danach lauf_angriff + kombo_lenken");
}
// Handtest 3 (12.10. abends) Punkte 3+5: Zieh-Übergänge der Paket-Haupt-Zustandsmaschine
//   alle 4: Bedingung „Is Locomotion“ raus (Paket-Merker; nach Ausrüsten im Stand kam das Ziehen erst nach dem nächsten Schlag)
//   Wegstecken 1H/2H (T2/T6): „Current Weapon == 0“ raus -> verlässt die Haltung, sobald die Waffe nicht mehr 1H/2H ist (Schwert -> Speer)
//   (Abgriff löschen und den UND-Eingang auf wahr setzen; „nicht einhändig/zweihändig“ bleibt)
if (step === "zieh_bedingungen") {
  // NUR Abgriffe löschen (Knoten anlegen geht in Übergängen nicht – Werkzeug kann nur oberste Graph-Ebene):
  //   „Is Locomotion“ hängt direkt am UND -> Abgriff weg, UND-Eingang auf wahr;
  //   T2/T6 „Current Weapon == 0“ -> Verbindung zum UND trennen, Eingang wahr (Abgriff löschen ließ den Vergleich ohne Zahlentyp)
  const gs = await call("list_graphs", { blueprint: { refPath: FIGUR } });
  const tr = n => gs.find(x => new RegExp(`Main States\\.AnimStateTransitionNode_${n}\\.Transition$`).test(x.refPath));
  let n = 0;
  for (const [t, weg] of [[0, ["IsLocomotion"]], [2, ["IsLocomotion", "CurrentWeapon"]], [4, ["IsLocomotion"]], [6, ["IsLocomotion", "CurrentWeapon"]]]) {
    const graph = tr(t);
    const all = [];
    for (const nd of await call("find_nodes", { graph, title: "" })) all.push([nd, await info(nd)]);
    const andE = all.find(([, i]) => /ANDBoolean/.test(i.type_id));
    if (!andE) throw new Error(`Übergang ${t}: UND fehlt – ABP aus git holen`);
    const [and, andi] = andE;
    for (const v of weg) {
      const g = all.find(([, i]) => i.type_id.endsWith(`Get${v}`));
      if (!g) continue;
      if (v === "CurrentWeapon" && !andi.input_pins.some(p => (p.connected_pins || []).some(c => /PromotableOperator/.test(c.node.refPath)))) continue;   // schon getrennt
      if (v === "IsLocomotion") {
        const k = andi.input_pins.findIndex(p => (p.connected_pins || []).some(c => c.node.refPath === g[0].refPath));
        await call("delete_node", { node: g[0] });
        await call("set_pin_value", { pin: pin(and, "in", k), value: "true" });
      } else {   // Vergleich bleibt (ohne Eingang verlöre er den Zahlentyp), nur seine Verbindung zum UND trennen, Eingang wahr
        const [eq, eqi] = all.find(([, i]) => /Equal\(Integer\)/.test(i.type_id));
        const k = andi.input_pins.findIndex(p => (p.connected_pins || []).some(c => c.node.refPath === eq.refPath));
        await call("break_pins", { output_pin: pin(eq, "out", 0), input_pin: pin(and, "in", k) });
        await call("set_pin_value", { pin: pin(and, "in", k), value: "true" });
      }
      n++;
    }
  }
  await call("compile_blueprint", { blueprint: { refPath: FIGUR }, warnings_as_errors: false });
  console.log("ASH-BEW zieh_bedingungen: gelöst", n);
}
// Kombo lenkbar (Handtest 12.10.): eigene Funktion AshKomboLenken (greift an -> Drehrate 240 statt ESRPG-Sperre 0), aufgerufen am
// Ende von AshGASPMove (das Rücklesen von AshGASPMove lässt sich nicht wieder schreiben – nichts daran umschreiben!)
if (step === "kombo_lenken") {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const blueprint = { refPath: CHARB };
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  if (!graphs.includes("AshKomboLenken")) await call("add_function_graph", { blueprint, graph_name: "AshKomboLenken" });
  const fg = { refPath: `${CHARB}:AshKomboLenken` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fg, code: `(fn AshKomboLenken ()
  (if (and (Variables|State|Interactions|GetIsAttacking) (not (Variables|State|Interactions|GetIsSleep)))
    (Class|CharacterMovementComponent|SetRotationRate "0.000000,240.000000,0.000000" (Variables|Character|GetCharacterMovement)))
  (CallFunction|AshHinrichtungSuchen)
  (CallFunction|AshLaufAngriff)
  (CallFunction|AshSitzBewegt)${graphs.includes("AshDuckSprint") ? "\n  (CallFunction|AshDuckSprint)" : ""}${graphs.includes("AshGehenTempo") ? "\n  (CallFunction|AshGehenTempo)" : ""}${graphs.includes("AshBogenDrehen") ? "\n  (CallFunction|AshBogenDrehen)" : ""}${graphs.includes("AshBogenPfeil") ? "\n  (CallFunction|AshBogenPfeil)" : ""}${graphs.includes("AshAufhebenLos") ? "\n  (CallFunction|AshAufhebenLos)" : ""}${graphs.includes("AshSchwertSteuer") ? "\n  (CallFunction|AshSchwertSteuer)" : ""})` });
  const graph = { refPath: `${CHARB}:AshGASPMove` };
  const nodes = await call("find_nodes", { graph, title: "" });
  let last = null, has = false;
  for (const n of nodes) { const i = await info(n); if (/SetBrakingDecelerationWalking/.test(i.type_id)) last = [n, i]; if (/AshKomboLenken/.test(i.type_id)) has = true; }
  if (!has) {
    if (!last) throw new Error("Ende von AshGASPMove nicht gefunden");
    const c = await call("create_node", { graph, type_id: "CallFunction|AshKomboLenken", pos: { x: 3000, y: 0 } });
    const ci = await info(c);
    await link(last[0], last[1], last[1].output_pins.find(p => p.type_id === "exec" || p.name === "then").name, c, ci, ci.input_pins.find(p => p.type_id === "exec" || p.name === "execute").name);
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW kombo_lenken:", has ? "schon eingebaut" : "eingebaut");
}

// S7even 19.10.: „wenn ich was aufhebe und mich direkt bewege, gleitet er über den Boden“ – BFL_AshWorld.AshAufheben setzt AshAufhebenBis
// (Ganzkörper-Aufheben im Stand, add_kampf.mjs); bis dahin bricht AshAufhebenLos das Aufheben (Kanal DefaultSlot) ab, sobald die Figur
// läuft. Aufruf aus AshKomboLenken (danach Schritt kombo_lenken laufen lassen – vorher dessen Live-Fassung gegenlesen).
// ponytail: feste Spanne 2,5 s statt Animationslänge; Variable nicht repliziert (Koop-Gast: Server bricht ab, Montage-Ende kommt per ESRPG)
if (step === "aufheben_los") {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const blueprint = { refPath: CHARB };
  if (!(await call("list_variables", { blueprint })).includes("AshAufhebenBis")) await call("add_variable", { blueprint, name: "AshAufhebenBis", type_name: "float" });
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  if (!graphs.includes("AshAufhebenLos")) await call("add_function_graph", { blueprint, graph_name: "AshAufhebenLos" });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const fg = { refPath: `${CHARB}:AshAufhebenLos` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fg, code: `(fn AshAufhebenLos ()
  (if (and (< (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetAshAufhebenBis)) (> (Math|Vector|VectorLengthXY (Transformation|GetVelocity)) 60.0))
    (Animation|Montage|StopSlotAnimation :self (Components|SkeletalMesh|GetAnimInstance :self (Variables|Character|GetMesh)) :InBlendOutTime 0.2 :SlotNodeName "DefaultSlot")
    (Variables|Default|SetAshAufhebenBis 0.0)))` });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const kl = { refPath: `${CHARB}:AshKomboLenken` };
  if (!/AshAufhebenLos/.test(await call("read_graph_dsl", { graph: kl }))) {
    const prev = (await call("find_nodes", { graph: kl, title: "AshBogenPfeil" })).find(n => /CallFunction/.test(n.refPath));
    const pi = await info(prev);
    const c = await call("create_node", { graph: kl, type_id: "CallFunction|AshAufhebenLos", pos: { x: 3200, y: 400 } });
    const ci = await info(c);
    await link(prev, pi, pi.output_pins.find(p => /then/i.test(p.name)).name, c, ci, ci.input_pins.find(p => /execute/i.test(p.name)).name);
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log(await call("read_graph_dsl", { graph: fg }));
  console.log(await call("read_graph_dsl", { graph: kl }));
  console.log("ASH-BEW aufheben_los eingebaut");
}

// Waffen-Halterungen Task 4 (Plan docs/superpowers/plans/2026-10-13-halterungen.md): rechte Hand zur Hüft-Halterung (Zwei-Knochen-IK)
// oberste AnimGraph-Ebene vor dem Ausgang: Jess-Schicht -> (Umwandlung) -> Two Bone IK hand_r (Ziel Welt AshIKZiel, Alpha AshIKAlpha)
// -> (Umwandlung) -> Ausgang. AC_AshHolster.Takt setzt beide Werte; Einstellungen des Knotens: bewegung_setup.py halter_ik
if (step === "halter_ik") {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const vars = await call("list_variables", { blueprint });
  if (!vars.includes("AshIKZiel")) await call("add_struct_variable", { blueprint, name: "AshIKZiel", struct_type: { refPath: "/Script/CoreUObject.Vector" } });
  if (!vars.includes("AshIKAlpha")) await call("add_variable", { blueprint, name: "AshIKAlpha", type_name: "float" });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const nodes = await call("find_nodes", { graph, title: "" });
  for (const n of nodes.filter(n => /TwoBoneIK|VariableGet/.test(n.refPath))) {
    const i = await info(n);
    if (/TwoBoneIK/.test(n.refPath) && i.input_pins.some(p => /Pose/.test(p.name) && p.connected_pins?.length)) { console.log("ASH-BEW halter_ik: schon eingebaut"); process.exit(0); }
    // Reste eines abgebrochenen Laufs (IK ohne Eingang, lose Abgriffe der IK-Werte) weg
    if (/TwoBoneIK/.test(n.refPath) || (/GetAshIK/.test(i.type_id) && !i.output_pins.some(p => p.connected_pins?.length))) await call("delete_node", { node: n });
  }
  const root = nodes.find(n => /AnimGraphNode_Root_0$/.test(n.refPath));
  const ri = await info(root);
  const fed = ri.input_pins[0].connected_pins[0];
  const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  const l2c = await make("Animation|ConvertSpaces|LocalToComponent", 1350, 0);
  const ik = await make("Animation|SkeletalControls|TwoBoneIK", 1500, 0);
  const c2l = await make("Animation|ConvertSpaces|ComponentToLocal", 1700, 0);
  const gz = await make("Variables|Default|GetAshIKZiel", 1300, 200);
  const ga = await make("Variables|Default|GetAshIKAlpha", 1300, 260);
  const [iki, gzi, gai] = await Promise.all([ik, gz, ga].map(info));
  console.log("ASH-BEW halter_ik Pins", iki.input_pins.map(p => p.name + ":" + p.type_id).join(", "));
  await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: fed.index_id ?? 0, node: fed.node }, input_pin: pin(l2c, "in", 0) });
  await call("connect_pins", { output_pin: pin(l2c, "out", 0), input_pin: pin(ik, "in", iki.input_pins.findIndex(p => /Pose/.test(p.name))) });
  await link(gz, gzi, gzi.output_pins[0].name, ik, iki, iki.input_pins.find(p => /EffectorLocation/.test(p.name)).name);
  await link(ga, gai, gai.output_pins[0].name, ik, iki, iki.input_pins.find(p => /Alpha/.test(p.name)).name);
  await call("connect_pins", { output_pin: pin(ik, "out", 0), input_pin: pin(c2l, "in", 0) });
  await call("connect_pins", { output_pin: pin(c2l, "out", 0), input_pin: pin(root, "in", 0) });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW halter_ik: eingebaut");
}

// Linke Hand am Stiel (S7even 16.10.): zweite Two Bone IK hand_l hinter der Hüft-IK (hand_r), vor dem Zurück-Umwandeln.
// Ziel AshLinksZiel im Raum von hand_r (aktuelles Bild, kein Nachlauf), Stärke AshLinksAlpha; AC_AshWerkzeug.LinksOptik setzt beide.
// Einstellungen des Knotens: bewegung_setup.py links_ik
if (step === "links_ik") {
  const blueprint = { refPath: FIGUR };
  const graph = { refPath: `${FIGUR}:AnimGraph` };
  const vars = await call("list_variables", { blueprint });
  if (!vars.includes("AshLinksZiel")) await call("add_struct_variable", { blueprint, name: "AshLinksZiel", struct_type: { refPath: "/Script/CoreUObject.Vector" } });
  if (!vars.includes("AshLinksAlpha")) await call("add_variable", { blueprint, name: "AshLinksAlpha", type_name: "float" });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const nodes = await call("find_nodes", { graph, title: "" });
  const iks = nodes.filter(n => /TwoBoneIK/.test(n.refPath));
  if (iks.length > 1) { console.log("ASH-BEW links_ik: schon eingebaut"); process.exit(0); }
  const ikr = iks[0], ikri = await info(ikr);
  const c2lRef = ikri.output_pins[0].connected_pins[0];
  const c2l = c2lRef.node;
  const ik = await call("create_node", { graph, type_id: "Animation|SkeletalControls|TwoBoneIK", pos: { x: 1600, y: 250 } });
  const gz = await call("create_node", { graph, type_id: "Variables|Default|GetAshLinksZiel", pos: { x: 1400, y: 450 } });
  const ga = await call("create_node", { graph, type_id: "Variables|Default|GetAshLinksAlpha", pos: { x: 1400, y: 510 } });
  const [iki, gzi, gai] = await Promise.all([ik, gz, ga].map(info));
  await call("break_pins", { output_pin: pin(ikr, "out", 0), input_pin: pin(c2l, "in", 0) });
  await call("connect_pins", { output_pin: pin(ikr, "out", 0), input_pin: pin(ik, "in", iki.input_pins.findIndex(p => /Pose/.test(p.name))) });
  await link(gz, gzi, gzi.output_pins[0].name, ik, iki, iki.input_pins.find(p => /EffectorLocation/.test(p.name)).name);
  await link(ga, gai, gai.output_pins[0].name, ik, iki, iki.input_pins.find(p => /Alpha/.test(p.name)).name);
  await call("connect_pins", { output_pin: pin(ik, "out", 0), input_pin: pin(c2l, "in", 0) });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW links_ik: eingebaut");
}

// Bogen Task 4 (Plan 2026-10-13-bogen-animationen.md): mit Bogen in der Hand (Name des Hand-Gegenstands enthält „bow“, wie
// schicht_haltung) und ohne Sprint dreht die Figur weich zur Steuer-Gier (OrientRotationToMovement aus, UseControllerDesiredRotation an,
// Gier-Drehrate AshBogenDrehTempo, Stellknopf 540). Beim Einschalten die alten Werte merken, beim Ausschalten zurück. Danach kombo_lenken.
if (step === "bogen_drehen") {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const blueprint = { refPath: CHARB };
  const have = await call("list_variables", { blueprint });
  for (const [v, t] of [["AshBogenDreht", "bool"], ["AshDrehAltOrient", "bool"], ["AshDrehAltWunsch", "bool"], ["AshBogenDrehTempo", "float"], ["AshBogenTempo", "float"], ["AshTempoAlt", "float"]])
    if (!have.includes(v)) await call("add_variable", { blueprint, name: v, type_name: t });
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  if (!graphs.includes("AshBogenDrehen")) await call("add_function_graph", { blueprint, graph_name: "AshBogenDrehen" });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const fg = { refPath: `${CHARB}:AshBogenDrehen` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  const cm = "(Variables|Character|GetCharacterMovement)";
  await call("write_graph_dsl", { graph: fg, code: `(fn AshBogenDrehen ()
  ; Review 13.10.: Drehsperren von AshGASPMove (Drehrate 0: Schlafen, Interaktion, Sperre) gelten auch mit Bogen
  (bind bogen (and (and (Utilities|String|Contains (Utilities|GetObjectName (Variables|State|Interactions|GetUsableItemActor)) "bow") (not (Variables|State|Interactions|GetIsSprinting)))
    (> (.yaw (Class|CharacterMovementComponent|GetRotationRate ${cm})) 0.0)))
  (if bogen
    (if (not (Variables|Default|GetAshBogenDreht))
      (Variables|Default|SetAshDrehAltOrient (Class|CharacterMovementComponent|GetOrientRotationtoMovement ${cm}))
      (Variables|Default|SetAshDrehAltWunsch (Class|CharacterMovementComponent|GetUseControllerDesiredRotation ${cm}))
      (Variables|Default|SetAshBogenDreht true)))
  ; Tempo mit Bogen (bogen_lauf_bew 13.10.: 500 cm/s ließ den Fuß 150 % rutschen, Bogen-Laufen ist ~200): Stellknopf AshBogenTempo
  (bind tempo (select (> (Variables|Default|GetAshBogenTempo) 0.0) (Variables|Default|GetAshBogenTempo) 200.0))
  (if bogen
    (Class|CharacterMovementComponent|SetMaxWalkSpeed tempo ${cm})
    (Class|CharacterMovementComponent|SetOrientRotationtoMovement false ${cm})
    (Class|CharacterMovementComponent|SetUseControllerDesiredRotation true ${cm})
    (Class|CharacterMovementComponent|SetRotationRate (Math|Rotator|MakeRotator 0.0 0.0 (select (> (Variables|Default|GetAshBogenDrehTempo) 0.0) (Variables|Default|GetAshBogenDrehTempo) 540.0)) ${cm}))
  (if (and (not bogen) (Variables|Default|GetAshBogenDreht))
    (Class|CharacterMovementComponent|SetOrientRotationtoMovement (Variables|Default|GetAshDrehAltOrient) ${cm})
    (Class|CharacterMovementComponent|SetUseControllerDesiredRotation (Variables|Default|GetAshDrehAltWunsch) ${cm})
    ; nur zurücksetzen, wenn noch unser Wert drin steht (Sprint-Beginn setzt ESRPG schon das Sprint-Tempo); Ziel = ESRPGs RunSpeed
    ; (Review 13.10.: kein gemerkter Wert – der konnte das Sprint-Tempo vom Bild davor sein)
    (if (Math|Float|NearlyEqual(Float) (Class|CharacterMovementComponent|GetMaxWalkSpeed ${cm}) tempo)
      (Class|CharacterMovementComponent|SetMaxWalkSpeed (Variables|Settings|Base|GetRunSpeed) ${cm}))
    (Variables|Default|SetAshBogenDreht false)))` });
  await call("compile_blueprint", { blueprint, warnings_as_errors: true });
  console.log(await call("read_graph_dsl", { graph: fg }));
  console.log("ASH-BEW bogen_drehen eingebaut");
}

// Bogen: Pfeil beim Laden (Fehlersuche Video S7even 13.10.): ESRPG hängt den Pfeil an den Knochen Bow_Arrow des unsichtbaren SK_Bow,
// dessen eigene Spann-Animation zum alten Jess-Ziehen passt (Kerbe bis 79 cm neben der Sehnenhand, verkehrt herum). Solange der Pfeil
// sichtbar ist: jedes Bild Kerbe (hinteres Ende, Modell 87 cm, Drehpunkt Mitte) an die Sehnenhand, Spitze Richtung Bogenhand.
if (step === "bogen_pfeil") {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const blueprint = { refPath: CHARB };
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  if (!graphs.includes("AshBogenPfeil")) await call("add_function_graph", { blueprint, graph_name: "AshBogenPfeil" });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  // S7even 19.10. abends: Pfeilachse lief bei allen Bögen mitten durchs Holz (check_bogen.py pfeil_mass) -> je Bogen PfeilSeite cm
  // (halbe Bogendicke + halber Pfeil, ash_boegen.csv Spalte pfeil_seite -> bogen_setup.py werte) nach links neben das Holz
  const BGB = { refPath: "/Game/Ash/Systems/Combat/AC_AshBogen.AC_AshBogen" };
  if (!(await call("list_variables", { blueprint: BGB })).includes("PfeilSeite")) {
    await call("add_variable", { blueprint: BGB, name: "PfeilSeite", type_name: "float", container_type: "ARRAY" });
    await call("set_variable_category", { blueprint: BGB, variable_name: "PfeilSeite", category: "Ash|Bogen" });
    await call("compile_blueprint", { blueprint: BGB, warnings_as_errors: false });
  }
  const fg = { refPath: `${CHARB}:AshBogenPfeil` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  const sock = s => `(Transformation|GetSocketLocation :self (Variables|Character|GetMesh) :InSocketName "${s}")`;
  await call("write_graph_dsl", { graph: fg, code: `(fn AshBogenPfeil ()
  (bind it (Variables|State|Interactions|GetUsableItemActor))
  (if (Utilities|String|Contains (Utilities|GetObjectName it) "bow")
    (for c (Actor|GetComponentsByClass :self it :ComponentClass "/Script/Engine.StaticMeshComponent")
      (bind smc (Utilities|Casting|CastToStaticMeshComponent :Object c))
      (if (and (Utilities|String|EqualExactly(String) (Utilities|GetObjectName smc) "Arrow") (Rendering|IsVisible :self smc))
        ; S7even 19.10.: „Pfeil schaut nach rechts zur Seite“ – im Bogen-BP steckte wieder der ESRPG-Pfeil SM_Arrow (liegt auf Y, 98 cm).
        ; Modell der gewählten Pfeilart wie im Köcher (AC_AshBogen PfeilModelle/KoecherArt; Ash-Pfeile liegen auf X, 87 cm, Mitte)
        (bind bk (Variables|Default|GetAshBogen))
        (if (Utilities|Array|IsValidIndex (Class|ACAshBogen|GetPfeilModelle :self bk) (Class|ACAshBogen|GetKoecherArt :self bk))
          (Components|StaticMesh|SetStaticMesh :self smc :NewMesh (Utilities|Array|Get(acopy) (Class|ACAshBogen|GetPfeilModelle :self bk) (Class|ACAshBogen|GetKoecherArt :self bk))))
        ; ohne Vektor-Rechnung (DSL wählte Zahl statt Vektor): Blick von den Sehnen-Fingern zum Griff, Mitte 41,5 cm davor.
        ; S7even 19.10.: „Pfeil passt gespannt nicht genau zu den Bögen“ – vorher Handgelenk hand_r -> Handgelenk hand_l (Kerbe 7,7 cm neben
        ; den Fingern, Achse 3–5 cm am Griff vorbei); jetzt Finger-Sockel AshString_R -> Nullpunkt des Bogens (Hand-Sockel AshGrip_Bow_<…>,
        ; liegt mit StringRest auf der Zuglinie, check_bogen.py zuglinie_ausrichten)
        ; S7even 19.10. abends: „ohne Zielen liegt kein Pfeil drin“ – Kerbe an der Sehne des Bogens (Sockel sehne des Skelett-Bogens:
        ; folgt beim Spannen den Fingern AshString_R, ruht sonst in der Sehnen-Ruhelage), Rückfall Finger-Sockel ohne Skelett-Bogen
        ; GetComponentByClass träfe ESRPGs leeres SkeletalMesh-Bauteil (Kerbe landete am Bogen-Nullpunkt) -> AshBogenSK per Bauteil-Tag (Tools: sk_tag, 19.10. abends)
        (bind sk (Utilities|Array|Get(acopy) (Actor|GetComponentsByTag :self it :ComponentClass "/Script/Engine.SkeletalMeshComponent" :Tag "AshBogenSK") 0))
        (bind hr (select (Utilities|IsValidClass (Utilities|GetClass sk)) (Transformation|GetSocketLocation :self sk :InSocketName "sehne") ${sock("AshString_R")}))
        ; S7even 19.10. abends (Bild): Spitze über den Zeigefinger der Bogenhand – Achse durch den Auflage-Sockel AshArrowRest_L (index_01_l,
        ; bogen_griff.py auflage, im Körper-Modell verschiebbar) statt durch den Bogen-Nullpunkt; Kerbe = PfeilKerbe cm hinter den Fingern (0 = auf der Sehne)
        (bind auf ${sock("AshArrowRest_L")})
        (bind rot0 (Math|Rotator|FindLookatRotation hr auf))
        ; S7even 19.10. abends: „Spitze hinter der linken Hand“ – der Essential-Zug ist lang (Finger -> hand_l gespannt 86 cm, Pfeil 87 cm);
        ; Pfeil in der Hand um AC_AshBogen.PfeilDehnung gedehnt (1,2 -> 104 cm), Mitte = 43,5 × Dehnung − PfeilKerbe
        (bind f (Class|ACAshBogen|GetPfeilDehnung :self bk))
        ; S7even 19.10. abends: Achse lief mitten durchs Holz -> PfeilSeite[Bogen] cm nach rechts (+Y der Blickdrehung, S7even 19.10. abends Bild: „rechts vom Bogen, nicht links“) neben das Holz
        (bind ps (Class|ACAshBogen|GetPfeilSeite :self bk))
        (bind bi (Class|ACAshBogen|BgBogenIndex :self bk))
        (bind seite (select (Utilities|Array|IsValidIndex ps bi) (Utilities|Array|Get(acopy) ps bi) 0.0))
        ; S7even 19.10. spät (Bild): „liegt hinten nicht mehr an Fingern und Sehne“ – nicht die ganze Achse verschieben, sondern nur den Auflage-Punkt:
        ; Pfeilende bleibt am Sehnen-Punkt hr, die Achse zielt auf Auflage + PfeilSeite nach rechts (+Y der Blickdrehung Finger -> Auflage)
        (bind ziel (Math|Transform|TransformLocation (Math|Transform|MakeTransform auf rot0 (Math|Vector|MakeVector 1.0 1.0 1.0)) (Math|Vector|MakeVector 0.0 seite 0.0)))
        (bind rot (Math|Rotator|FindLookatRotation hr ziel))
        (Transformation|SetRelativeScale3D :self smc :NewScale3D (Math|Vector|MakeVector f 1.0 1.0))
        (Transformation|SetWorldLocationAndRotation :self smc
          :NewLocation (Math|Transform|TransformLocation (Math|Transform|MakeTransform hr rot (Math|Vector|MakeVector 1.0 1.0 1.0)) (Math|Vector|MakeVector (- (* 43.5 f) (Class|ACAshBogen|GetPfeilKerbe :self bk)) 0.0 0.0))
          :NewRotation rot)))))` });
  await call("compile_blueprint", { blueprint, warnings_as_errors: true });
  console.log(await call("read_graph_dsl", { graph: fg }));
  console.log("ASH-BEW bogen_pfeil eingebaut");
}

// S7even 13.10.: nur Linksklick (Spannen ohne rechte Taste) soll nicht zoomen. ESRPG BP_Character_Player.UpdateCamera: Zielkamera =
// ShouldAiming ODER OverriddenAiming (Spannen setzt OverriddenAiming). Verbindung OverriddenAiming -> ODER trennen, Eingang falsch.
// Sicherung Ash/Saved/VendorBackup/2026-10-13-zoom, docs/esrpg-changes.md.
if (step === "zoom_nur_rechts") {
  const PL = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player.BP_Character_Player";
  const graph = { refPath: `${PL}:UpdateCamera` };
  let n = 0;
  for (const g of await call("find_nodes", { graph, title: "Overridden" })) {
    const gi = await info(g);
    for (const c of gi.output_pins[0].connected_pins || []) {
      const ti = await info(c.node);
      if (!/CommutativeAssociative|OR\(Boolean\)|BooleanOR/.test(c.node.refPath + " " + ti.type_id)) continue;
      const k = ti.input_pins.findIndex(p => (p.connected_pins || []).some(x => x.node.refPath === g.refPath));
      await call("break_pins", { output_pin: pin(g, "out", 0), input_pin: pin(c.node, "in", k) });
      await call("set_pin_value", { pin: pin(c.node, "in", k), value: "false" });
      n++;
    }
  }
  await call("compile_blueprint", { blueprint: { refPath: PL }, warnings_as_errors: false });
  console.log("ASH-BEW zoom_nur_rechts: getrennt", n);
  console.log(await call("read_graph_dsl", { graph }).then(t => t.split("\n").slice(0, 8).join("\n")));
}

// Geduckt sprinten (Vormerkung S7even 13.10., Entwurf im Chat freigegeben, Ausdauer wie Sprinten): ESRPG BP_Character_Player.Inputs
// ruft nach SetShouldSprint kein TryUnCrouch mehr (Knoten gelöscht, docs/esrpg-changes.md). Hier: Server setzt das Ducktempo
// (ESRPG CrouchSpeed) auf AshDuckSprintTempo, solange geduckt + IsSprinting (ESRPG CheckSprint: vorwärts, nicht erschöpft/beladen;
// zieht dann Sprint-Ausdauer ab), sonst auf AshDuckTempo (beim ersten Takt = bisheriges CrouchSpeed). Danach kombo_lenken (ruft es je Takt).
if (step === "duck_sprint") {
  const CHARB = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  const blueprint = { refPath: CHARB };
  const have = await call("list_variables", { blueprint });
  for (const v of ["AshDuckTempo", "AshDuckSprintTempo"]) if (!have.includes(v)) await call("add_variable", { blueprint, name: v, type_name: "float" });
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  if (!graphs.includes("AshDuckSprint")) await call("add_function_graph", { blueprint, graph_name: "AshDuckSprint" });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const fg = { refPath: `${CHARB}:AshDuckSprint` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fg, code: `(fn AshDuckSprint ()
  (if (Networking|HasAuthority)
    (if (<= (Variables|Default|GetAshDuckTempo) 0.0)
      (Variables|Default|SetAshDuckTempo (Variables|Settings|Base|GetCrouchSpeed)))
    (Variables|Settings|Base|SetCrouchSpeed (select (and (Variables|State|Interactions|GetIsSprinting) (AI|Components|NavMovement|IsCrouching (Variables|Character|GetCharacterMovement)))
      (Variables|Default|GetAshDuckSprintTempo) (Variables|Default|GetAshDuckTempo)))))` });
  await call("compile_blueprint", { blueprint, warnings_as_errors: true });
  console.log("ASH-BEW duck_sprint eingebaut");
}

// Prüfer 18.10. (Übergänge Bogen): im ersten Bild jeder Montage meldet IsSlotActive den Kanal noch nicht (hinkt ein Bild hinter
// Montage_IsActive) -> AshUseStanceLayer war ein Bild lang wahr, die Schicht blendete Richtung ESRPG-Haltung (Hand zuckt 3–12 cm).
// Jetzt gilt UseStanceLayer erst, wenn die Bedingung zwei Bilder in Folge wahr ist. 19.10. (S7even: „Bogen weggesteckt, Bogen-Animation
// bleibt“): Haltung 4 nur, wenn die ESRPG-Haltung nicht COMMON (0) ist – weggesteckt bleibt der Bogen als UsableItemActor eingetragen. Ändert nur diese Zeile der Live-Fassung
// (schicht_haltung oben ist älter – nicht mehr laufen lassen), wiederholbar.
if (step === "schicht_entprellen") {
  // Schreibweise wie schicht_haltung (die Ausgabe von read_graph_dsl lässt sich nicht 1:1 zurückschreiben – 18.10. gelernt); Inhalt am
  // 18.10. Zeile für Zeile mit der Live-Fassung abgeglichen (Haltung, Fackel, HasItem, PaketDirekt gleich), neu nur die Entprellung
  const blueprint = { refPath: SCHICHT };
  if (!(await call("list_variables", { blueprint })).includes("AshStanceVorher")) await call("add_variable", { blueprint, name: "AshStanceVorher", type_name: "bool" });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const fg = { refPath: `${SCHICHT}:AshFindPuppet` };
  const eq = n => `(Utilities|Enum|Equal(Enum) (Variables|Default|GetStance) (Utilities|Enum|BytetoEnumE_Stance ${n}))`;
  const any = ns => ns.map(eq).reduce((a, b) => `(or ${a} ${b})`);
  const bogen = `(Utilities|String|Contains (Utilities|GetObjectName (Class|BPCharacterPlayer|GetUsableItemActor :self (Utilities|Casting|CastToBP_Character_Player :Object (Animation|TryGetPawnOwner)))) "bow")`;
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fg, code: `(fn AshFindPuppet ()
  (Variables|Default|SetAshHaltung (select (and ${bogen} (not ${eq(0)})) 4 (select ${eq(0)} 0 (select ${any(ONE)} 1 (select ${any(TWO)} 2 3)))))
  (Variables|Default|SetAshFackel ${eq(16)})
  (bind main (Components|SkeletalMesh|GetAnimInstance :self (Animation|GetOwningComponent)))
  (bind paket (or (or (Animation|Montage|IsSlotActive :self main :SlotNodeName "StateSlot") (Animation|Montage|IsSlotActive :self main :SlotNodeName "DefaultSlot")) (Animation|Montage|IsSlotActive :self main :SlotNodeName "UpperBody")))
  (bind roh (and (Animation|Montage|MontageIsActive :self main :Montage (Animation|Montage|GetCurrentActiveMontage :self main)) (or (== (Variables|Default|GetAshHaltung) 3) (not paket))))
  (Variables|Default|SetAshUseStanceLayer (and roh (Variables|Default|GetAshStanceVorher)))
  (Variables|Default|SetAshStanceVorher roh)
  (Variables|Default|SetAshHasItem (or (== (Variables|Default|GetAshHaltung) 3) (or (and (Variables|Default|GetShouldBlocking) (!= (Variables|Default|GetAshHaltung) 0)) (and (Variables|Default|GetShouldAiming) (!= (Variables|Default|GetAshHaltung) 4)))))
  (Variables|Default|SetAshPaketDirekt (and (and (!= (Variables|Default|GetAshHaltung) 3) (not (Variables|Default|GetAshHasItem))) (and (and (not (Variables|Default|GetAshUseStanceLayer)) (not (Variables|Default|GetIsSwimming))) (Variables|Default|GetIsAlive)))))` });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-BEW schicht_entprellen eingebaut");
  console.log(await call("read_graph_dsl", { graph: fg }));
}

// „Accessed None … AshCameraMode / AshKampf“ (S7even 25.10.: „Direkt Fehler beheben“): Beim Erscheinen der Figur läuft
// EventBlueprintUpdateAnimation schon, bevor die Blueprint-Bauteile der Figur (AshCameraMode, AshKampf) gesetzt sind (je Play-Start
// 1–2 Meldungen seit mindestens 21.10.; AshGASPUpdate „Set AshGASPRuhig“, AshKampfUpdate „Set AshFaustHaltung“). AshBereit prüft die
// Bauteile, eine Verzweigung am Anfang des Ereignisses überspringt die Update-Kette, bis sie da sind. Mehrfach ausführbar.
if (step === "update_bereit") {
  const blueprint = { refPath: FIGUR };
  if (!(await call("list_graphs", { blueprint })).some(g => g.refPath.endsWith(":AshBereit"))) {
    await call("add_function_graph", { blueprint, graph_name: "AshBereit" });
    await call("add_function_param", { graph: { refPath: `${FIGUR}:AshBereit` }, param_name: "Bereit", param_type: "bool", input_param: false });
  }
  const fg = { refPath: `${FIGUR}:AshBereit` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fg, code: `(fn AshBereit ()
  (bind p (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Animation|TryGetPawnOwner))
    (:then
      (Utilities|IsValid (Class|BPAshPlayerCharacter|GetAshKampf :self p)
        (:"Is Valid"
          (Utilities|IsValid (Class|BPAshPlayerCharacter|GetAshCameraMode :self p)
            (:"Is Valid"
              (return true))
            (:"Is Not Valid"
              (return false))))
        (:"Is Not Valid"
          (return false))))
    (:CastFailed
      (return false))))` });
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const eg = { refPath: `${FIGUR}:EventGraph` };
  const all = [];
  for (const n of await call("find_nodes", { graph: eg, title: "" })) all.push([n, await info(n)]);
  // AshBereit hat einen Ablauf-Eingang (Cast mit zwei Ausgängen): nur als Bedingung angeschlossen läuft sie nie und liefert immer false
  // (erster Einbau 25.10.) -> Kette Ereignis -> AshBereit -> Verzweigung
  const vorhanden = all.find(([, i]) => /AshBereit$/.test(i.type_id));
  if (vorhanden && (vorhanden[1].input_pins.find(p => p.name === "execute").connected_pins || []).length) console.log("ASH-BEW update_bereit: Verzweigung schon da");
  else if (vorhanden) {
    const [be, bei] = vorhanden;
    const [ev, evi] = all.find(([, i]) => /BlueprintUpdateAnimation/.test(i.type_id));
    const [br, bri] = all.find(([, i]) => /FlowControl\|Branch/.test(i.type_id));
    await call("break_pins", { output_pin: pin(ev, "out", idx(evi.output_pins, "then")), input_pin: pin(br, "in", idx(bri.input_pins, "execute")) });
    await link(ev, evi, "then", be, bei, "execute");
    await link(be, bei, "then", br, bri, "execute");
    console.log("ASH-BEW update_bereit: AshBereit in den Ablauf gehängt");
  } else {
    const [ev, evi] = all.find(([, i]) => /BlueprintUpdateAnimation/.test(i.type_id));
    const thenPin = evi.output_pins.find(p => p.type_id === "exec" || p.name === "then");
    const ziel = thenPin.connected_pins[0];   // erster Aufruf der Kette (AshUpdate)
    const br = await call("create_node", { graph: eg, type_id: "Utilities|FlowControl|Branch", pos: { x: 200, y: -200 } });
    const be = await call("create_node", { graph: eg, type_id: "CallFunction|AshBereit", pos: { x: 0, y: -100 } });
    const bri = await info(br), bei = await info(be);
    await call("break_pins", { output_pin: pin(ev, "out", evi.output_pins.indexOf(thenPin)), input_pin: { direction: "EGPD_Input", index_id: ziel.index_id ?? 0, node: ziel.node } });
    await link(ev, evi, thenPin.name, be, bei, "execute");
    await link(be, bei, "then", br, bri, "execute");
    await link(be, bei, "Bereit", br, bri, "Condition");
    await call("connect_pins", { output_pin: pin(br, "out", idx(bri.output_pins, "then")), input_pin: { direction: "EGPD_Input", index_id: ziel.index_id ?? 0, node: ziel.node } });
    console.log("ASH-BEW update_bereit: Verzweigung vor", ziel.node.refPath.split(".").pop());
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log(await call("read_graph_dsl", { graph: eg }));
  console.log(await call("read_graph_dsl", { graph: fg }));
}
