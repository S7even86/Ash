// Test-Figur für Schwert-Animationssätze (Plan docs/superpowers/plans/2026-10-24-anim-testfigur.md, S7even 24.10.).
// Aufruf (Ash-Editor offen, kein Play): node Tools/add_animtest.mjs <schritt>
// Reihenfolge: anim_testsaetze.py anlegen -> figur -> abp -> anim_testsaetze.py abp_pin -> Editor-Neustart -> abp_link -> anim_testsaetze.py abp
//   -> anim_testsaetze.py bauen -> anim_testsaetze.py tor -> tor -> anim_testsaetze.py tor_setzen
//   figur: Listen-Variablen, SatzSetzen (kopiert den Satz in AshKampf, AshHolster, die Animations-Logik und die Griff-Korrektur),
//          Bild auf / Bild ab = nächster / voriger Satz, GriffTick (Schwert in der Hand je Zustand um SatzGriffBew/Sprint/Hieb/Block versetzt)
//   tor:   BP_AshAnimTestTor – wer hineinläuft, spielt nach dem Neuladen der Karte die Test-Figur (Figurenwahl der Spielinstanz)
//   abp:   ABP_AshFigur – Bewegungsraum des Schwert-Schalters umstellbar (Variable AshSchwertBS, Standard BS_Ash_Sword_Combat)
// Kopf (rpc/call/info/pin/idx/link) aus bewegung_abp.mjs.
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
  if (res.json.result?.isError && c.split("\n").filter(Boolean).every(z => /Attempted to access TRASH_|Accessed None trying to read .*BP_AshPlayerCharacter/.test(z))) return null;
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
    else if (type.class) await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type });
    else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type });
  }
}
const compile = async bp => console.log("compile", bp.split(".").pop(), JSON.stringify(await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false })));

const FIGUR = "/Game/Ash/Dev/AnimTest/BP_AshAnimTestFigur.BP_AshAnimTestFigur";
const TOR = "/Game/Ash/Dev/AnimTest/BP_AshAnimTestTor.BP_AshAnimTestTor";
const ABP = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
const SEQ = { class: "/Script/Engine.AnimSequence" }, ROW = { refPath: "/Script/Engine.DataTableRowHandle" }, XF = { refPath: "/Script/CoreUObject.Transform" };
const step = process.argv[2];
const V = n => `(Variables|Default|Get${n})`;
const G = (arr, i) => `(Utilities|Array|Get(acopy) ${V(arr)} ${i})`;
const ERSTE = 19, ROLLEN = 9, SCHWERT_ZIEH = 12;   // AC_AshKampf-Rollen 19..27; AC_AshHolster Schwert-Ziehen 12 / Wegstecken 13

if (step === "figur") {
  await ensureVars(FIGUR, [["Satz", "int"], ["SatzNamen", "string", "ARRAY"], ["SatzInfo", "string", "ARRAY"],
    ["SatzZeilen", ROW, "ARRAY"], ["SatzZeilenOben", ROW, "ARRAY"], ["SatzWeiterVon", "float", "ARRAY"], ["SatzWeiterBis", "float", "ARRAY"],
    ["SatzAbbruch", "float", "ARRAY"], ["SatzBlock", SEQ, "ARRAY"], ["SatzHaltung", SEQ, "ARRAY"], ["SatzBS", { class: "/Script/Engine.BlendSpace" }, "ARRAY"],
    ["SatzZieh", SEQ, "ARRAY"], ["SatzWeg", SEQ, "ARRAY"], ["SatzZiehGriff", "float", "ARRAY"], ["SatzWegGriff", "float", "ARRAY"],
    ["SatzZiehLaenge", "float", "ARRAY"], ["SatzWegLaenge", "float", "ARRAY"], ["SatzGriffBew", XF, "ARRAY"], ["SatzGriffSprint", XF, "ARRAY"], ["SatzGriffHieb", XF, "ARRAY"],
    ["SatzGriffBlock", XF, "ARRAY"], ["SatzTempoGehen", "float", "ARRAY"], ["SatzTempoJoggen", "float", "ARRAY"],
    ["SatzTempoSprint", "float", "ARRAY"], ["GriffLaeuft", "bool"]]);
  // 24.10. (Prüfer): eine Griff-Liste für alles reichte nicht (Sprint/Block aus 9CG, Hiebe aus BCD) -> je Zustand eine; alte Liste weg
  if ((await call("list_variables", { blueprint: { refPath: FIGUR } })).includes("SatzGriff")) await call("remove_variable", { blueprint: { refPath: FIGUR }, name: "SatzGriff" });
  await compile(FIGUR).catch(e => console.log("Zwischenstand kompiliert noch nicht (GriffTick wird gleich neu geschrieben):", e.message.slice(0, 120)));
  // GriffTick zuerst: write_graph_dsl kompiliert, und eine alte GriffTick auf eine entfernte Liste ließe jeden späteren Schritt scheitern
  await writeFn(FIGUR, "GriffTick", `(fn GriffTick ()
  ; Schwert in der Hand (Sockel AshGrip_Sword_*) um die Griff-Korrektur des laufenden Zustands versetzen – Hieb, Block, Sprint
  ; (Sprint-Zustand des Spiels, nicht Tempo: Fallen/Sprünge sind kein Sprint) oder Bewegung/Stehen; ponytail: Griff springt beim Wechsel,
  ; Überblenden nach Kanal-Gewicht, falls es im Handtest stört; die Halterung hängt es beim Ziehen neu an, deshalb jedes Mal
  (bind s ${V("Satz")})
  (bind k (Variables|Default|GetAshKampf))
  (bind g (select (> (Class|ACAshKampf|GetSchlag :self k) 0) ${G("SatzGriffHieb", "s")}
    (select (Class|ACAshKampf|GetBlockt :self k) ${G("SatzGriffBlock", "s")}
      (select (Variables|State|Interactions|GetIsSprinting) ${G("SatzGriffSprint", "s")} ${G("SatzGriffBew", "s")}))))
  (for a (Actor|GetAttachedActors :self self)
    (if (Utilities|String|StartsWith :SourceString (Utilities|String|ToString(Name) (Actor|GetAttachParentSocketName :self a)) :InPrefix "AshGrip_Sword")
      (Transformation|SetActorRelativeTransform :self a :NewRelativeTransform g))))`);
  // AC_AshKampf: die 9 Schwert-Rollen ab 19 je Liste ersetzen (Kopie holen, Einträge setzen, zurückschreiben)
  const kampfListe = feld => {
    const sets = [...Array(ROLLEN).keys()].map(i => `(Utilities|Array|SetArrayElem a${feld} ${ERSTE + i} ${G("Satz" + feld, `(+ b ${i})`)} false)`).join("\n  ");
    return `(bind a${feld} (Class|ACAshKampf|Get${feld} :self k))
  ${sets}
  (Class|ACAshKampf|Set${feld} :self k :${feld} a${feld})`;
  };
  const holsterListe = (feld, quelleZ, quelleW) => `(bind h${feld} (Class|ACAshHolster|Get${feld} :self h))
  (Utilities|Array|SetArrayElem h${feld} ${SCHWERT_ZIEH} ${G(quelleZ, "s")} false)
  (Utilities|Array|SetArrayElem h${feld} ${SCHWERT_ZIEH + 1} ${G(quelleW, "s")} false)
  (Class|ACAshHolster|Set${feld} :self h :${feld} h${feld})`;
  await writeFn(FIGUR, "SatzSetzen", `(fn SatzSetzen ()
  ; Satz s (0 = heutiger Spiel-Satz) in die eigenen Bauteile kopieren – nur diese Figur, die Vorlagen der echten Figur bleiben
  (bind s ${V("Satz")})
  (bind b (* s ${ROLLEN}))
  (bind k (Variables|Default|GetAshKampf))
  ${["Zeilen", "ZeilenOben", "WeiterVon", "WeiterBis", "Abbruch"].map(kampfListe).join("\n  ")}
  ; Tempo des Satzes (Clips laufen in Original-Geschwindigkeit): Gehen-Taste, Joggen (AshLaufTempo, AshGehenTempo), Sprint; sofort anwenden
  (Variables|Settings|Base|SetWalkSpeed ${G("SatzTempoGehen", "s")})
  (Variables|Default|SetAshLaufTempo ${G("SatzTempoJoggen", "s")})
  (Variables|Settings|Base|SetRunSpeed (select (Variables|Default|GetAshGehen) ${G("SatzTempoGehen", "s")} ${G("SatzTempoJoggen", "s")}))
  (Variables|Settings|Interactions|SetSprintSpeed ${G("SatzTempoSprint", "s")})
  (Class|CharacterMovementComponent|SetMaxWalkSpeed (select (Variables|State|Interactions|GetIsSprinting) (Variables|Settings|Interactions|GetSprintSpeed) (Variables|Settings|Base|GetRunSpeed)) (Variables|Character|GetCharacterMovement))
  (Class|ACAshKampf|SetBlockAnimSchwert :self k :BlockAnimSchwert ${G("SatzBlock", "s")})
  (Class|ACAshKampf|SetHaltungAnimSchwert :self k :HaltungAnimSchwert ${G("SatzHaltung", "s")})
  (bind h (Variables|Default|GetAshHolster))
  ${holsterListe("ZiehAnims", "SatzZieh", "SatzWeg")}
  ${holsterListe("ZiehGriff", "SatzZiehGriff", "SatzWegGriff")}
  ${holsterListe("ZiehLaenge", "SatzZiehLaenge", "SatzWegLaenge")}
  (bind abp (Utilities|Casting|CastToABP_AshFigur :Object (Components|SkeletalMesh|GetAnimInstance :self (Variables|Character|GetMesh))))
  (Class|ABPAshFigur|SetAshSchwertBS :self abp :AshSchwertBS ${G("SatzBS", "s")})
  ; alte Haltungs-Schleife (Kanal Shooting) beenden – AshKampf.ArmOptik startet sie mit dem Steh-Clip des neuen Satzes neu, wo sie gebraucht wird
  (Animation|Montage|StopSlotAnimation :self abp :InBlendOutTime 0.1 :SlotNodeName "Shooting")
  (if (not ${V("GriffLaeuft")})
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "GriffTick" :Time 0.03 :bLooping true)
    (Variables|Default|SetGriffLaeuft true))
  (Development|PrintString :InString (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "Satz " (Utilities|String|ToString(Integer) (+ s 1))) (Utilities|String|Append ": " ${G("SatzNamen", "s")})) (Utilities|String|Append "   " ${G("SatzInfo", "s")})) :bPrintToScreen true :bPrintToLog true :TextColor (Utilities|Struct|MakeLinearColor :R 1.0 :G 0.85 :B 0.4 :A 1.0) :Duration 5.0 :Key "AshAnimTest"))`);
  await writeFn(FIGUR, "SatzWechsel", `(fn SatzWechsel (Schritt)
  (bind n (Utilities|Array|Length ${V("SatzNamen")}))
  (if (> n 0)
    (bind s2 (+ ${V("Satz")} Schritt))
    (Variables|Default|SetSatz (select (< s2 0) (- n 1) (select (>= s2 n) 0 s2)))
    (CallFunction|SatzSetzen)))`, [["Schritt", "int"]]);
  await compile(FIGUR);
  // Tasten: Bild auf = nächster Satz, Bild ab = voriger (Tastatur-Ereignisse wie bewegung_abp.mjs sitzen – keine Eingabe-Action nötig)
  const eg = { refPath: `${FIGUR}:EventGraph` };
  const da = [];
  for (const n of await call("find_nodes", { graph: eg, title: "" })) da.push((await info(n)).type_id);
  for (const [taste, schritt, y] of [["PageUp", 1, 0], ["PageDown", -1, 300]]) {
    if (da.some(t => t?.endsWith(`KeyboardEvents|${taste}`))) continue;
    const ev = await call("create_node", { graph: eg, type_id: `Input|KeyboardEvents|${taste}`, pos: { x: 0, y } });
    const c = await call("create_node", { graph: eg, type_id: "CallFunction|SatzWechsel", pos: { x: 300, y } });
    const ci = await info(c);
    await link(ev, await info(ev), "Pressed", c, ci, "execute");
    await call("set_pin_value", { pin: pin(c, "in", idx(ci.input_pins, "Schritt")), value: String(schritt) });
  }
  await compile(FIGUR);
  console.log("ASH-ANIMTEST figur fertig");
}

if (step === "abp") {
  // Bewegungsraum-Eingang am Schwert-Abspieler (bewegung_abp.mjs schwert_beine) sichtbar machen und an AshSchwertBS hängen
  const blueprint = { refPath: ABP };
  await ensureVars(ABP, [["AshSchwertBS", { class: "/Script/Engine.BlendSpace" }]]);
  await compile(ABP);
  console.log("ASH-ANIMTEST abp: Variable da; jetzt anim_testsaetze.py abp_pin, Editor neu starten, node add_animtest.mjs abp_link, anim_testsaetze.py abp");
}

if (step === "abp_link") {
  const graph = { refPath: `${ABP}:AnimGraph` };
  let bs, bi;
  for (const n of await call("find_nodes", { graph, title: "" })) {
    const i = await info(n);
    if (/BS_Ash_Sword_Combat/.test(i.type_id ?? "") || /BS_Ash_Sword_Combat/.test(i.title ?? "")) { bs = n; bi = i; }
  }
  if (!bs) throw new Error("Schwert-Abspieler (BS_Ash_Sword_Combat) nicht gefunden");
  const p = bi.input_pins.find(q => /BlendSpace/i.test(q.name));
  if (!p) throw new Error(`Eingang BlendSpace nicht sichtbar: ${bi.input_pins.map(q => q.name)}`);
  if ((p.connected_pins ?? []).length) console.log("ASH-ANIMTEST abp_link: schon verbunden");
  else {
    const g = await call("create_node", { graph, type_id: "Variables|Default|GetAshSchwertBS", pos: { x: -3000, y: -6700 } });
    await link(g, await info(g), (await info(g)).output_pins[0].name, bs, bi, p.name);
  }
  await compile(ABP);
}

if (step === "tor") {
  // nach anim_testsaetze.py tor: wer ins Feld läuft (Server, gesteuerte Figur, noch keine Test-Figur), wird an derselben Stelle durch
  // die Test-Figur ersetzt – neu erzeugt und übernommen wie beim Spielstart (die Test-Figur hat das Schwert in der Schnellleiste)
  const graph = { refPath: `${TOR}:EventGraph` };
  if (!(await call("find_nodes", { graph, title: "" })).some(n => /K2Node_ComponentBoundEvent/.test(n.refPath)))
    await call("add_component_bound_event", { component: { refPath: "/Game/Ash/Dev/AnimTest/BP_AshAnimTestTor.BP_AshAnimTestTor_C:Feld_GEN_VARIABLE" },
      event_name: "OnComponentBeginOverlap", graph });
  // Figurentausch mitten im Spiel brach die Anzeigen der alten Figur (Karte, Statusringe; Probe 24.10.) -> wie die Figurenwahl:
  // Spielfigur-Klasse der Spielinstanz auf die Test-Figur, Karte neu laden; gilt bis zum Ende der Play-Sitzung.
  // Prüfungen als Verzweigungen: der DSL baut Cast in Ausdrücken als Makro mit Ausführungs-Pins (add_bandit.mjs ApplyLook)
  await call("write_graph_dsl", { graph, code: `(event OnComponentBeginOverlap(Feld) (OverlappedComponent OtherActor OtherComp OtherBodyIndex bFromSweep SweepResult)
  (if (Networking|HasAuthority)
    (Utilities|Casting|CastToBP_AshAnimTestFigur :Object OtherActor
      (:CastFailed
        (if (== OtherActor (Game|GetPlayerPawn :PlayerIndex 0))
          (Class|BPGameInstance|SetPlayerCharacterClass :self (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance)) :PlayerCharacterClass "/Game/Ash/Dev/AnimTest/BP_AshAnimTestFigur.BP_AshAnimTestFigur_C")
          (Game|OpenLevel(byName) :LevelName "L_AshTests"))))))` });
  console.log(await call("read_graph_dsl", { graph }));
  await compile(TOR);
}
