// GASP-Bewegung als Mischform (Plan docs/superpowers/plans/2026-10-11-gasp-bewegung-mischform.md), Blueprint-Schritte per DSL.
// Aufruf (Editor offen, kein Play):  node Tools/gasp_bewegung.mjs gehirn|abp|drehung|schritte
// Vorlage: Probe-Werkzeug gasp_spike.mjs (Zweig spike-gasp). Vendor/GASP ist git-ignoriert -> Schritt "gehirn" nach jedem
// Wiederherstellen von Vendor/GASP erneut ausführen (docs/reference/gasp-einbau.md).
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
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const link = async (a, ao, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ao.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });

const GASPABP = "/Game/Vendor/GASP/Blueprints/SandboxCharacter_CMC_ABP.SandboxCharacter_CMC_ABP";

// GASPs Gehirn liest die Werte direkt aus der Figur statt über BPI_SandboxCharacter_Pawn (Schnittstelle lässt sich per Skript
// nicht an BP_AshPlayerCharacter hängen). Werte wie GASPs SandboxCharacter_CMC.Get_PropertiesForAnimation.
// Enum-Werte = Reihenfolge: MovementMode 0 OnGround, 1 InAir; Stance 0 Stand, 1 Crouch; RotationMode 0 OrientToMovement,
// 1 Strafe, 2 Aim; Gait 0 Walk, 1 Run, 2 Sprint (Grenzen nach ESRPG-Tempi 250/450/600).
// RotationMode: "fest" = immer 0 (Task 1–3), "figur" = Variable AshGASPRotationMode der Ash-Figur (Task 4, Drehung wie Souls).
// Die Chooser-Tabellen von GASP verlangen genau die Klasse SandboxCharacter_CMC_ABP -> das Original in Vendor/GASP wird angepasst.
async function gehirn(mode = "fest") {
  const graph = { refPath: `${GASPABP}:Update_PropertiesFromCharacter` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  const rot = mode === "figur"
    ? `(Utilities|Enum|BytetoEnumE_RotationMode (Class|BPAshPlayerCharacter|GetAshGASPRotationMode :self ash))`
    : `(Utilities|Enum|BytetoEnumE_RotationMode 0)`;
  const castAsh = mode === "figur"
    ? `(bind ash (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Animation|TryGetPawnOwner)))\n      ` : "";
  await call("write_graph_dsl", { graph, code: `(fn Update_PropertiesFromCharacter ()
  (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)
    (:then
      (bind ch (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)))
      ${castAsh}(bind cmc (Class|Character|GetCharacterMovement :self ch))
      (bind vel (Transformation|GetVelocity :self ch))
      (bind speed (Math|Vector|VectorLengthXY vel))
      (bind props (Utilities|Struct|MakeSCharacterPropertiesforAnimation
        (Utilities|Struct|MakeSPlayerInputState)
        (Utilities|Enum|BytetoEnumE_MovementMode (select (AI|Components|NavMovement|IsFalling :self cmc) 1 0))
        (Utilities|Enum|BytetoEnumE_GASPStance (select (AI|Components|NavMovement|IsCrouching :self cmc) 1 0))
        ${rot}
        (Utilities|Enum|BytetoEnumE_Gait (select (> speed 520.0) 2 (select (> speed 300.0) 1 0)))
        (Utilities|Enum|BytetoEnumE_MovementDirection 0)
        (Transformation|GetActorTransform :self ch)
        vel
        (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self cmc)
        (Pawn|Components|CharacterMovement|GetMaxAcceleration :self cmc)
        (Class|CharacterMovementComponent|GetBrakingDecelerationWalking :self cmc)
        (Transformation|GetActorRotation :self ch)
        (Pawn|GetBaseAimRotation :self ch)
        false
        "0,0,0"
        0.0
        "0,0,1"
        (- (Transformation|GetActorLocation :self ch) "0,0,90")))
      (Variables|EssentialValues|SetCharacterProperties props))))` });
  await call("compile_blueprint", { blueprint: { refPath: GASPABP }, warnings_as_errors: false });
  console.log(`ASH-GASPBEW Gehirn liest die Figur direkt (RotationMode ${mode}), kompiliert`);
  console.log(await call("read_graph_dsl", { graph }));
}

const step = process.argv[2];
if (step === "gehirn") await gehirn(process.argv[3] || "fest");
else throw new Error("Schritt fehlt: gehirn [fest|figur]");
