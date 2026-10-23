// Hammer-Menü per Klick statt Halten (S7even 10.10., Abnahme in-fz10 „öffnet sich nur ganz kurz“): ESRPG öffnet das Menü beim
// Drücken der rechten Maustaste und schließt es beim Loslassen (BP_PlayerManagerComponent.TryHotbarSlotSubInteraction_Server).
// Neu: Drücken schaltet um (TryOpenMalletMenu_Client: offen -> CloseMalletMenu_Client, sonst öffnen), Loslassen tut nichts.
// Zerstören/Aufwerten schließen weiter selbst (UI_MalletMenu, CloseSubMenu_BPI); Drehen bleibt offen.
// ESRPG-Original (Entscheidung 0009, docs/esrpg-changes.md), Sicherung Ash/Saved/VendorBackup/2026-10-10-hammer/.
// Kampf Task 3 (14.10.): leeres Fach -> Rechtsklick drücken = AshKampf.Schwer (schwerer Faustschlag). ESRPG gab Rechtsklick mit
// leerer Hand nicht weiter; ItemSubInteraction lässt sich in der Ash-Figur nicht mit Parent-Aufruf überschreiben (Ereignis-Form).
// Aufruf (Editor offen, kein Play): MSYS_NO_PATHCONV=1 node Tools/fix_mallet_toggle.mjs
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";

const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";
const TAG = "ASH-MALLET";
const PM = "/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent.BP_PlayerManagerComponent";

async function rpc(body, session) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const text = await r.text(); const m = text.match(/data: (.*)/);
  return { session: r.headers.get("mcp-session-id"), json: JSON.parse(m ? m[1] : text) };
}
const init = await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "ash-cli", version: "1" } } });
await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", "mcp-session-id": init.session }, body: JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) });
let id = 10;
async function call(tool, args) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: BT, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  // harmlose Meldungen der Vorschaubild-Figur (Lehre 14.10., Tools/add_kampf.mjs)
  if (res.json.result?.isError && c.split("\n").filter(Boolean).every(z => /Attempted to access TRASH_|Accessed None trying to read .*BP_AshPlayerCharacter/.test(z))) return null;
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const tmp = mkdtempSync(`${tmpdir()}/ash-mallet-`);
const editorPy = (code, name) => { const f = `${tmp}/${name}.py`; writeFileSync(f, code); return execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "300"]).toString(); };
async function writeFn(name, code) {
  const graph = { refPath: `${PM}:${name}` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
  console.log(`${TAG} ${name} geschrieben`);
}

console.log(editorPy(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("${TAG}: Play läuft")
print("${TAG} kein Play")`, "guard").trim().split(/\r?\n/).pop());

// Loslassen tut nichts mehr: ganze Funktion wie ESRPG, nur im Hammer-Zweig ohne CloseMalletMenu(Client). ItemIsTool hat zwei
// Ausgänge (IsTool, ToolType) – darum bind und ein typisierter Vergleich mit E_ToolType (Hammer = NewEnumerator3)
await writeFn("TryHotbarSlotSubInteraction_Server", `(fn TryHotbarSlotSubInteraction_Server (Release Slot)
  (bind _playerhotbar (Variables|References|GetPlayerHotbar))
  (bind _item (Container|Items|GetItem _playerhotbar (Variables|Default|SetLocalSlot Slot)))
  (Variables|Default|SetLocalIsRelease Release)
  (bind _output_get (Variables|Default|SetLocalSlot Slot))
  (Utilities|IsValid _playerhotbar
    (:"Is Valid"
      (if (ItemsLibrary|State|ItemIsValid _item)
        (bind _output_get_1 (Variables|Default|SetLocalItem _item))
        (if (ItemsLibrary|State|ItemIsBuildingPlan _output_get_1)
          (if (not (Variables|Default|GetLocalIsRelease))
            (CallFunction|OpenBuildingMenu(Client))
            (else
              (CallFunction|CloseBuildingMenu(Client))))
          (else
            (bind (istool tooltype) (ItemsLibrary|State|ItemIsTool (Variables|Default|GetLocalItem)))
            (if (and istool (Utilities|Enum|Equal(Enum) tooltype (Utilities|Enum|LiteralenumE_ToolType "NewEnumerator3")))
              (if (not (Variables|Default|GetLocalIsRelease))
                (CallFunction|TryOpenMalletMenu(Client)))
              (else
                ; Schwert Teil 2 (23.10.): mit Schwert (Haltung SWORD) Rechtsklick drücken = schwerer Schlag (AshKampf.Schwer);
                ; Teil 3 (23.10. abends): Loslassen = AshKampf.SchwerLos (Aufladen endet). Block mit Schwert Strg. Andere Gegenstände wie ESRPG.
                (bind kampfw (Utilities|Casting|CastToAC_AshKampf :Object (Actor|GetComponentbyClass :self (Variables|References|GetPlayerCharacter) :ComponentClass "/Game/Ash/Systems/Combat/AC_AshKampf.AC_AshKampf_C"))
                  (:then
                    (if (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self (Class|ACAshKampf|GetFigur :self kampfw)) (Utilities|Enum|BytetoEnumE_Stance 1))
                      (if (not (Variables|Default|GetLocalIsRelease))
                        (Class|ACAshKampf|Schwer :self kampfw)
                        (else
                          (Class|ACAshKampf|SchwerLos :self kampfw)))
                      (else
                        (Interfaces|BPIPlayerCharacter|Interactions|ItemSubInteractionBPI(Message) (Variables|References|GetPlayerCharacter) (Variables|Default|GetLocalIsRelease) (Variables|Default|GetLocalItem)))))
                  (:CastFailed
                    (Interfaces|BPIPlayerCharacter|Interactions|ItemSubInteractionBPI(Message) (Variables|References|GetPlayerCharacter) (Variables|Default|GetLocalIsRelease) (Variables|Default|GetLocalItem))))))))
        (else
          ; Ash Kampf Task 3: leere Hand -> schwerer Faustschlag
          (if (not Release)
            (bind kampf (Utilities|Casting|CastToAC_AshKampf :Object (Actor|GetComponentbyClass :self (Variables|References|GetPlayerCharacter) :ComponentClass "/Game/Ash/Systems/Combat/AC_AshKampf.AC_AshKampf_C"))
              (:then
                (Class|ACAshKampf|Schwer :self kampf))
              (:CastFailed))))))))`);

await writeFn("TryOpenMalletMenu_Client", `(fn TryOpenMalletMenu_Client ()
  ; Ash 10.10.: offenes Menü schließt (Klick statt Halten), sonst wie ESRPG öffnen
  (if (UserInterface|State|SubMenuIsOpen)
    (UserInterface|Main|CloseHUDClient)
    (Interfaces|BPIHUDGame|Building|CloseMalletMenuBPI(Message) (Variables|References|GetHUD))
    (else
      (bind _buildcomponent (Variables|References|GetBuildComponent))
      (bind _hitresult (BuildingComponent|Process|GetTraceHitResult _buildcomponent))
      (bind (_targetok _targetactor) (BuildingComponent|Process|UpdateTargetActor _buildcomponent _hitresult))
      (bind _asbp_building_base_object (Utilities|Casting|CastToBP_Building_BaseObject _targetactor))
      (Utilities|IsValid _asbp_building_base_object
        (:"Is Valid"
          (bind _result (BuildingObject|Base|CheckClaim _asbp_building_base_object (Variables|References|GetPlayerController)))
          (if _result
            (UserInterface|Main|OpenHUDClient)
            (Interfaces|BPIHUDGame|Building|OpenMalletMenuBPI(Message) (Variables|References|GetHUD) _asbp_building_base_object)))))))`);

await call("compile_blueprint", { blueprint: { refPath: PM } });
console.log(editorPy(`import unreal
print("${TAG} gespeichert", unreal.EditorAssetLibrary.save_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent", only_if_is_dirty=False))`, "save").trim());
