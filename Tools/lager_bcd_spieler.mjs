// Lager: spielbare BCD-Figur (S7even 24./25.10., Anleitung §52) – Tasten für Hiebe, Sprint, Ausweichen an BP_BCD_Player, Springen/Fallen
// in ABP_BCD. Lager-Editor offen (Blueprint-Zugang Port 8001), kein Play. Montagen, Bewegungsraum und Werte: Tools/lager_bcd_spieler.py (montagen -> .mjs figur -> werte -> .mjs abp -> inplace).
// Aufruf: node Tools/lager_bcd_spieler.mjs figur | abp
// Kopf (rpc/call/info/pin/idx/link/writeFn/ensureVars) aus add_animtest.mjs.
const url = "http://127.0.0.1:8001/mcp";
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
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const link = async (a, ao, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ao.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
async function writeFn(bp, name, code, params = []) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt] of params) await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param: true });
  }
  await call("write_graph_dsl", { graph, code });
}
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, container_type = null] of vars) {
    if (have.includes(name)) continue;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type });
    else await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type });
  }
}
const compile = async bp => console.log("compile", bp.split(".").pop(), JSON.stringify(await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false })));

const FIGUR = "/Game/ThirdPersonBP/Blueprints/BP_BCD_Player.BP_BCD_Player";
const ABP = "/Game/Vendor/BCD_Anims/Demo/Characters/Mannequin_UE4/Meshes/ABP_BCD.ABP_BCD";
const MONTAGE = { class: "/Script/Engine.AnimMontage" };
const V = n => `(Variables|Default|Get${n})`;
const AI = "(Components|SkeletalMesh|GetAnimInstance :self (Variables|Character|GetMesh))";
const step = process.argv[2];

if (step === "figur") {
  await ensureVars(FIGUR, [["LeichtMontagen", MONTAGE, "ARRAY"], ["SchwerMontagen", MONTAGE, "ARRAY"], ["AusweichenVor", MONTAGE], ["AusweichenZurueck", MONTAGE],
    ["AusweichenLinks", MONTAGE], ["AusweichenRechts", MONTAGE], ["Kombo", "int"], ["KomboSchwer", "bool"], ["LaufTempo", "float"], ["SprintTempo", "float"]]);
  await compile(FIGUR);
  // Hieb: läuft keine Montage -> erster Hieb der Kombo; läuft schon ein Hieb derselben Kombo und ist er zur Hälfte durch -> nächster Hieb
  // (unterbricht den laufenden mit Überblendung). Nach dem letzten Hieb wieder von vorn, sobald der fertig ist.
  await writeFn(FIGUR, "Hieb", `(fn Hieb (Schwer)
  (bind ai ${AI})
  (bind liste (select Schwer ${V("SchwerMontagen")} ${V("LeichtMontagen")}))
  (bind laeuft (Animation|Montage|IsAnyMontagePlaying :self ai))
  (bind m (Animation|Montage|GetCurrentActiveMontage :self ai))
  (bind halb (>= (Animation|Montage|MontageGetPosition :self ai :Montage m) (* 0.5 (Animation|GetPlayLength :self m))))
  (if (not laeuft)
    (Animation|PlayAnimMontage :self self :AnimMontage (Utilities|Array|Get(acopy) liste 0))
    (Variables|Default|SetKombo 1)
    (Variables|Default|SetKomboSchwer Schwer)
    (else
      (if (and (and halb (== ${V("KomboSchwer")} Schwer)) (< ${V("Kombo")} (Utilities|Array|Length liste)))
        (Animation|PlayAnimMontage :self self :AnimMontage (Utilities|Array|Get(acopy) liste ${V("Kombo")}))
        (Variables|Default|SetKombo (+ ${V("Kombo")} 1))))))`, [["Schwer", "bool"]]);
  // Ausweichen in Eingabe-Richtung (ohne Eingabe: zurück); nicht während einer Montage
  await writeFn(FIGUR, "Ausweichen", `(fn Ausweichen ()
  (bind ai ${AI})
  (bind d (Pawn|Input|GetLastMovementInputVector))
  (bind vor (Math|Vector|DotProduct :A d :B (Transformation|GetActorForwardVector)))
  (bind rechts (Math|Vector|DotProduct :A d :B (Transformation|GetActorRightVector)))
  (bind seitlich (> (Math|Float|Absolute(Float) rechts) (Math|Float|Absolute(Float) vor)))
  (bind m (select (< (Math|Vector|VectorLength d) 0.1) ${V("AusweichenZurueck")}
    (select seitlich (select (> rechts 0.0) ${V("AusweichenRechts")} ${V("AusweichenLinks")})
      (select (> vor 0.0) ${V("AusweichenVor")} ${V("AusweichenZurueck")}))))
  (if (not (Animation|Montage|IsAnyMontagePlaying :self ai))
    (Animation|PlayAnimMontage :self self :AnimMontage m)))`);
  await writeFn(FIGUR, "Sprint", `(fn Sprint (An)
  (Class|CharacterMovementComponent|SetMaxWalkSpeed (select An ${V("SprintTempo")} ${V("LaufTempo")}) (Variables|Character|GetCharacterMovement)))`, [["An", "bool"]]);
  await compile(FIGUR);
  const eg = { refPath: `${FIGUR}:EventGraph` };
  const da = [];
  for (const n of await call("find_nodes", { graph: eg, title: "" })) da.push((await info(n)).type_id);
  // Taste, Ereignis-Pin, Funktion, Parameter, Wert
  const tasten = [["Input|MouseEvents|LeftMouseButton", "Pressed", "Hieb", "Schwer", "false"], ["Input|MouseEvents|RightMouseButton", "Pressed", "Hieb", "Schwer", "true"],
    ["Input|KeyboardEvents|LeftAlt", "Pressed", "Ausweichen", null, null], ["Input|KeyboardEvents|LeftShift", "Pressed", "Sprint", "An", "true"],
    ["Input|KeyboardEvents|LeftShift", "Released", "Sprint", "An", "false"]];
  let y = 800;
  for (const [taste, ausgang, fn, par, wert] of tasten) {
    let ev = (await call("find_nodes", { graph: eg, title: "" })).find(() => false);
    for (const n of await call("find_nodes", { graph: eg, title: "" })) { const i = await info(n); if (i.type_id === taste) ev = n; }
    if (!ev) ev = await call("create_node", { graph: eg, type_id: taste, pos: { x: 0, y } });
    const evi = await info(ev);
    if ((evi.output_pins.find(p => p.name === ausgang).connected_pins ?? []).length) { y += 200; continue; }
    const c = await call("create_node", { graph: eg, type_id: `CallFunction|${fn}`, pos: { x: 320, y } });
    const ci = await info(c);
    await link(ev, evi, ausgang, c, ci, "execute");
    if (par) await call("set_pin_value", { pin: pin(c, "in", idx(ci.input_pins, par)), value: wert });
    y += 200;
  }
  await compile(FIGUR);
  console.log("LAGER figur fertig");
}

if (step === "abp") {
  // Springen/Fallen: AshFaellt (in der Luft) und AshSteigt (Tempo nach oben) aus der Bewegungskomponente; im Anim Graph vor dem Slot
  // eine Weiche: in der Luft -> (steigt ? Absprung : Fall-Schleife), sonst der Bewegungsraum
  await ensureVars(ABP, [["AshFaellt", "bool"], ["AshSteigt", "bool"]]);
  await compile(ABP);
  if (!(await graphNames(ABP)).includes("LuftUpdate")) await call("add_function_graph", { blueprint: { refPath: ABP }, graph_name: "LuftUpdate" });
  await writeFn(ABP, "LuftUpdate", `(fn LuftUpdate ()
  (bind ch (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)))
  (Variables|Default|SetAshFaellt (AI|Components|NavMovement|IsFalling :self (Class|Character|GetCharacterMovement :self ch)))
  (Variables|Default|SetAshSteigt (> (.z (Transformation|GetVelocity :self ch)) 50.0)))`);
  await compile(ABP);
  const eg = { refPath: `${ABP}:EventGraph` };
  if (!(await call("find_nodes", { graph: eg, title: "LuftUpdate" })).length) {
    // ans Ende der Kette hinter „Set Direction“ hängen
    let letzter = null;
    for (const n of await call("find_nodes", { graph: eg, title: "" })) {
      const i = await info(n);
      if (/SetDirection$/.test(i.type_id ?? "") || /Set Direction/.test(i.title ?? "")) letzter = [n, i];
    }
    if (!letzter) throw new Error("Set Direction im Event Graph nicht gefunden");
    const c = await call("create_node", { graph: eg, type_id: "CallFunction|LuftUpdate", pos: { x: 1600, y: 0 } });
    await link(letzter[0], letzter[1], letzter[1].output_pins.find(p => /then/i.test(p.name) || p.name === "").name, c, await info(c), "execute");
  }
  const graph = { refPath: `${ABP}:AnimGraph` };
  const all = [];
  for (const n of await call("find_nodes", { graph, title: "" })) all.push([n, await info(n)]);
  if (all.some(([, i]) => /GetAshFaellt$/.test(i.type_id ?? ""))) { console.log("LAGER abp: Weiche schon da"); await compile(ABP); process.exit(0); }
  const slot = all.find(([n]) => /AnimGraphNode_Slot/.test(n.refPath));
  if (!slot) throw new Error("Slot im Anim Graph fehlt");
  const src = slot[1].input_pins.find(p => p.name === "Source").connected_pins?.[0];
  if (!src) throw new Error("am Slot hängt nichts");
  const bsNode = src.node;
  const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  const out = async n => (await info(n)).output_pins[0].name;
  const absprung = await make("Animation|Sequences|Play'Sword1h_Jump_Platformer_Start'", -300, 300);
  const fallen = await make("Animation|Sequences|Play'Sword1h_FallingLoop'", -300, 450);
  const weicheLuft = await make("Animation|Blends|BlendPosesbybool", 0, 350);
  const wl = await info(weicheLuft);
  await link(absprung, await info(absprung), await out(absprung), weicheLuft, wl, "BlendPose_0");
  await link(fallen, await info(fallen), await out(fallen), weicheLuft, wl, "BlendPose_1");
  const st = await make("Variables|Default|GetAshSteigt", -150, 560);
  await link(st, await info(st), await out(st), weicheLuft, wl, "bActiveValue");
  const weiche = await make("Animation|Blends|BlendPosesbybool", 250, 150);
  const wi = await info(weiche);
  await link(weicheLuft, await info(weicheLuft), await out(weicheLuft), weiche, wi, "BlendPose_0");
  await call("break_pins", { pins: [pin(slot[0], "in", idx(slot[1].input_pins, "Source"))] }).catch(() => 0);
  await link(bsNode, await info(bsNode), await out(bsNode), weiche, wi, "BlendPose_1");
  const fa = await make("Variables|Default|GetAshFaellt", 100, 380);
  await link(fa, await info(fa), await out(fa), weiche, wi, "bActiveValue");
  for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(weiche, "in", idx(wi.input_pins, b)), value: "0.150000" });
  await link(weiche, await info(weiche), await out(weiche), slot[0], await info(slot[0]), "Source");
  await compile(ABP);
  console.log("LAGER abp: Springen/Fallen eingebaut");
}
