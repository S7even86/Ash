// Paket 7a Kampf (Plan docs/superpowers/plans/2026-10-04-paket7a-bewegung.md): Blueprint-Logik am Spieler über Epics
// Unreal MCP (Blueprint-DSL). Wächst mit Task 2–7. Editor offen, kein Play. Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_combat.mjs
// Danach Tools/setup_combat.py (Werte, Speichern), Prüfung Tools/check_combat.py.
// DSL-Regeln: eigene Funktionen mit Rückgabe erst per (bind x (CallFunction|…)); Verzweigung zuletzt; nie einen Graphen
// mit Parent:-Knoten per DSL schreiben (CheckBlocking wird vollständig neu geschrieben, ESRPG-Original steckt darin).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const TAG = { refPath: "/Script/GameplayTags.GameplayTag" };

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
const short = bp => bp.split(".").pop();

// Funktion (neu) schreiben. params: [Name, Typ] = Eingang, [Name, Typ, "out"] = Rückgabe.
// Vorhandene Funktion: Knoten bis auf Eingang/Rückgabe-Definition löschen – Entfernen und neu Anlegen in einer Sitzung
// vergibt sonst den Namen <Name>_0.
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-COMBAT Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-COMBAT ${short(bp)} kompiliert`); };

// Variablen anlegen, falls sie fehlen. Eintrag: [Name, Typ, {container, rep, category}]; Typ = Grundtyp als Text
// ('float', 'int', 'bool' …), {refPath: Struct} oder {class: Klassenpfad} für Objekt-Verweise.
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    const container_type = opt.container ?? null;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type });
    else if (type.class) await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type });
    else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type });
    if (opt.rep) await call("set_variable_replication", { blueprint, variable_name: name, replication: opt.rep });
    if (opt.category) await call("set_variable_category", { blueprint, variable_name: name, category: opt.category });
  }
  return have;
}

// Rückgabe/Eingang mit Struct- oder Objekt-Typ an einer schon angelegten Funktion ergänzen (writeFn kann nur Grundtypen)
async function ensureFn(bp, name, params) {
  if ((await graphNames(bp)).includes(name)) return;
  const graph = await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
  for (const [pn, pt, dir] of params) {
    const input_param = dir !== "out";
    if (typeof pt === "string") await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param });
    else if (pt.class) await call("add_object_function_param", { graph, param_name: pn, object_class: { refPath: pt.class }, input_param });
    else await call("add_struct_function_param", { graph, param_name: pn, struct_type: pt, input_param });
  }
}


const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const C = n => `(Variables|Ash|Combat|Get${n})`;
const combat = { category: "Ash|Combat" };

// ---------- Task 2: Kampfwerte ----------
await ensureVars(CH, [
  ["ParryWindow", "float", combat], ["BlockConeDegrees", "float", combat], ["BlockStaminaCost", "float", combat],
  ["StaggerSeconds", "float", combat], ["AshBlockStart", "float", combat],
  ["ParryLockout", "float", combat], ["AshBlockEnd", "float", combat]]);
await call("compile_blueprint", { blueprint: { refPath: CH }, warnings_as_errors: false });
console.log("ASH-COMBAT Kampfwerte angelegt");

// ---------- Task 3: Block nur nach vorn, Block-Ausdauer, Parieren ----------
// ESRPG ruft bei jedem Treffer (Server) CheckBlocking → true = HitBlocked (kein Schaden), false = DamageTaken.
// Neuschrieb ohne Parent-Aufruf (ESRPG: IsBlocking AND NOT BreakBlock). Block-Zustand = ShouldBlocking (Taste gedrückt;
// ESRPG setzt ihn nur mit blockfähigem Gegenstand, auf dem Server); IsBlocking käme erst mit der Block_Cycle-Animation.
await writeFn(CH, "AshAngleTo", [["Other", { class: "/Script/Engine.Actor" }], ["Degrees", "float", "out"]], `(fn AshAngleTo (Other)
  ; Winkel (0-180) zwischen Blickrichtung der Figur und Richtung zum Actor, nur waagerecht; ohne Actor 0 = wie von vorn
  (Utilities|IsValid Other
    (:"Is Valid"
      (bind dot (Transformation|GetHorizontalDotProductTo :OtherActor Other))
      (return (Math|Trig|Acos(Degrees) (Math|Float|Clamp(Float) dot -1.0 1.0))))
    (:"Is Not Valid"
      (return 0.0))))`);
await writeFn(CH, "AshStagger", [["Target", { class: "/Script/Engine.Actor" }]], `(fn AshStagger (Target)
  ; parierter Angreifer (ESRPG-Mensch): Angriff abbrechen, Treffer-Reaktion (dessen DefaultHitReactionAnim).
  ; Banditen zusätzlich StaggerSeconds ohne KI (7b); Tiere folgen in 7d.
  (Utilities|Casting|CastToBP_Character_Human :Object Target
    (:then
      (bind human (Utilities|Casting|CastToBP_Character_Human :Object Target))
      (Interactions|Base|ResetInteractionStates :self human)
      (bind (found playdata) (Interactions|Base|FindInteractionPlayData :self human
        :InteractionHandle (Class|BPCharacterHuman|GetDefaultHitReactionAnim :self human)))
      (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData playdata))
      (if found
        (Interactions|Base|TryPlayMontageorAnimation :self human :MontagePlayData montage :AnimationPlayData anim))
      ; Bandit (Paket 7b Task 4d): StaggerSeconds ohne KI – greift in der Zeit nicht an
      (Utilities|Casting|CastToAC_AshBandit :Object (Actor|GetComponentByClass :self human :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit_C")
        (:then
          (Class|ACAshBandit|Stagger :self (Utilities|Casting|CastToAC_AshBandit :Object (Actor|GetComponentByClass :self human :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit_C")) :Seconds ${C("StaggerSeconds")}))
        (:CastFailed)))
    (:CastFailed)))`);
// SetBlockingMode hat keine Rückgabe -> nur als Ereignis überschreibbar: Ereignis SetBlockingMode -> AshSetBlockingMode
await writeFn(CH, "AshSetBlockingMode", [["NewBlocking", "bool"]], `(fn AshSetBlockingMode (NewBlocking)
  ; wie ESRPG (Server), dazu Beginn und Ende des Blocks merken (Parier-Fenster nur beim Wechsel aus -> an, Sperre nach
  ; dem Loslassen: Review 04.10.). Erst die Zeiten setzen, dann ShouldBlocking (der Getter "war" ist ein reiner Knoten).
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (Variables|Ash|Combat|SetAshBlockEnd (select (and (Variables|State|Interactions|GetShouldBlocking) (not NewBlocking)) now ${C("AshBlockEnd")}))
  (Variables|Ash|Combat|SetAshBlockStart (select (and NewBlocking (not (Variables|State|Interactions|GetShouldBlocking))) now
    (select NewBlocking ${C("AshBlockStart")} -100.0)))
  (Variables|State|Interactions|SetShouldBlocking NewBlocking))`);
await call("compile_blueprint", { blueprint: { refPath: CH }, warnings_as_errors: false });
{
  const graph = { refPath: `${CH}:EventGraph` };
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
  if (!(await call("find_nodes", { graph, title: "AshSetBlockingMode" })).length) {
    const ev = await call("add_event", { blueprint: { refPath: CH }, event_name: "SetBlockingMode", position: { x: 0, y: 2600 } });
    const fn = await call("create_node", { graph, type_id: "CallFunction|AshSetBlockingMode", pos: { x: 400, y: 2600 } });
    const ei = await info(ev), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "NewBlocking")), input_pin: pin(fn, "in", idx(fi.input_pins, "NewBlocking")) });
    console.log("ASH-COMBAT Ereignis SetBlockingMode -> AshSetBlockingMode verdrahtet");
  }
}
// ---------- Task 7: Treffer-Reaktion nach Richtung ----------
// Vor einem nicht geblockten Treffer: ESRPG-Eintrag HitReactionAnims[aktuelle Haltung] auf die Zeile der Richtung setzen –
// ESRPG DamageTaken spielt danach genau diese Zeile (kein Override von DamageTaken nötig).
await ensureVars(CH, [["HitReactF", { refPath: "/Script/Engine.DataTableRowHandle" }, combat], ["HitReactB", { refPath: "/Script/Engine.DataTableRowHandle" }, combat],
  ["HitReactL", { refPath: "/Script/Engine.DataTableRowHandle" }, combat], ["HitReactR", { refPath: "/Script/Engine.DataTableRowHandle" }, combat],
  // Abgleich Tutorials 03.10. (Stunlock): innerhalb HitReactCooldown nach einer Reaktion keine neue; HitReactNone bleibt leer
  ["HitReactCooldown", "float", combat], ["LastHitReact", "float", combat], ["HitReactNone", { refPath: "/Script/Engine.DataTableRowHandle" }, combat]]);
await call("compile_blueprint", { blueprint: { refPath: CH }, warnings_as_errors: false });
await ensureVars(CH, [["BogenTreffer", { refPath: "/Script/Engine.DataTableRowHandle" }, { container: "ARRAY", category: "Ash|Combat" }], ["BogenTrefferCr", { refPath: "/Script/Engine.DataTableRowHandle" }, { container: "ARRAY", category: "Ash|Combat" }], ["AshLetzteRichtung", "int", { category: "Ash|Combat" }]]);   // Bogen-Kapitel 17.10.
await writeFn(CH, "AshSetHitReaction", [["Causer", { class: "/Script/Engine.Actor" }]], `(fn AshSetHitReaction (Causer)
  ; vorn < 45 Grad, hinten > 135 Grad, sonst links/rechts nach der Seite des Angreifers; ohne Angreifer: vorn
  ; Bogen-Kapitel 17.10.: Bogen in der Hand -> Bogen-Treffer (BogenTreffer/BogenTrefferCr: Ash_Bogen_Treffer_<St|Cr>_<F|B|L|R>),
  ; und ein Treffer bricht das Spannen ab (nichts verbraucht)
  (bind angle (CallFunction|AshAngleTo :Other Causer))
  (bind bk (Variables|Default|GetAshBogen))
  (bind bogen (>= (Class|ACAshBogen|GetZustand :self bk) 1))
  (bind cr (Movement|IsCrouching :self (Variables|Character|GetCharacterMovement)))
  (if (>= (Class|ACAshBogen|GetZustand :self bk) 3)
    (Class|ACAshBogen|BgAbbrechen :self bk))
  (Utilities|IsValid Causer
    (:"Is Valid"
      (bind side (Math|Vector|DotProduct (Transformation|GetActorRightVector) (- (Transformation|GetActorLocation :self Causer) (Transformation|GetActorLocation))))
      (bind w (select (< angle 45.0) 0 (select (> angle 135.0) 1 (select (> side 0.0) 3 2))))
      (Variables|Ash|Combat|SetAshLetzteRichtung w)
      (bind row (select bogen (select cr (Utilities|Array|Get(acopy) ${C("BogenTrefferCr")} w) (Utilities|Array|Get(acopy) ${C("BogenTreffer")} w))
        (select (== w 0) ${C("HitReactF")} (select (== w 1) ${C("HitReactB")} (select (== w 3) ${C("HitReactR")} ${C("HitReactL")})))))
      (Utilities|Map|Add (Variables|Settings|Anims|GetHitReactionAnims) (Variables|State|Interactions|GetStance) row))
    (:"Is Not Valid"
      (Variables|Ash|Combat|SetAshLetzteRichtung 0)
      (Utilities|Map|Add (Variables|Settings|Anims|GetHitReactionAnims) (Variables|State|Interactions|GetStance) (select bogen (Utilities|Array|Get(acopy) ${C("BogenTreffer")} 0) ${C("HitReactF")})))))`);
await call("compile_blueprint", { blueprint: { refPath: CH }, warnings_as_errors: false });
// Kampf 14.10.: Tools/add_kampf.mjs block hängt in CheckBlocking hinter AshStagger den Parade-Haken AshPariert ein (Konter-Fenster).
// Nach jedem Lauf dieses Skripts danach `node Tools/add_kampf.mjs block` laufen lassen, sonst fehlt der Konter.
if (!(await graphNames(CH)).includes("CheckBlocking")) await call("add_function_graph", { blueprint: { refPath: CH }, graph_name: "CheckBlocking" });
await writeFn(CH, "CheckBlocking", [], `(fn CheckBlocking (DamageData InstigatedBy DamageCauser HitInfo)
  ; Server, jeder Treffer: Parieren (Block ganz frisch, von vorn) -> Angreifer taumelt, kein Schaden, keine Kosten;
  ; Block (von vorn, genug Ausdauer, Treffer bricht den Block nicht) -> abgefangen, kostet BlockStaminaCost; sonst Treffer.
  (bind angle (CallFunction|AshAngleTo :Other DamageCauser))
  (bind front (<= angle (* 0.5 ${C("BlockConeDegrees")})))
  ; blockbar sind nur Treffer von Figuren (Review 04.10.): Feuer, Fallen, Treffer ohne Angreifer treffen immer
  (bind byPawn (Utilities|ClassIsChildOf (Utilities|GetClass DamageCauser) "/Script/Engine.Pawn"))
  (bind guard (and byPawn (Variables|State|Interactions|GetShouldBlocking)))
  (bind breaks (DamageSystemLibrary|DamageProperties|DoesDamageBreakBlock DamageData))
  (bind fresh (and (<= (- (Utilities|Time|GetGameTimeinSeconds) ${C("AshBlockStart")}) ${C("ParryWindow")})
                   (>= (- ${C("AshBlockStart")} ${C("AshBlockEnd")}) ${C("ParryLockout")})))
  (bind enough (>= (Variables|State|Energy|GetEnergy) ${C("BlockStaminaCost")}))
  (if (and (and guard front) (and fresh (not breaks)))
    (CallFunction|AshStagger :Target DamageCauser)
    (return true)
    (else
      (if (and (and guard front) (and enough (not breaks)))
        (State|ChangeEnergy :Value (* -1.0 ${C("BlockStaminaCost")}) :Percent false)
        (return true)
        (else
          ; Treffer: Reaktion nach Richtung – aber nicht öfter als alle HitReactCooldown s (sonst hält eine Gruppe den
          ; Spieler dauerhaft fest). In der Abklingzeit zeigt der Haltungs-Eintrag auf eine leere Zeile -> ESRPG spielt nichts.
          (bind now (Utilities|Time|GetGameTimeinSeconds))
          (if (and (DamageSystemLibrary|DamageProperties|DoesDamageInterruptAnimations DamageData)
                   (>= (- now ${C("LastHitReact")}) ${C("HitReactCooldown")}))
            (Variables|Ash|Combat|SetLastHitReact now)
            (CallFunction|AshSetHitReaction :Causer DamageCauser)
            (return false)
            (else
              (Utilities|Map|Add (Variables|Settings|Anims|GetHitReactionAnims) (Variables|State|Interactions|GetStance) ${C("HitReactNone")})
              (return false))))))))`);
await compile(CH);
console.log("ASH-COMBAT Block/Parieren geschrieben");
