// Koop über Steam (03.11., S7even): zwei Blueprint-Änderungen, danach speichern.
// 1. WBP_AshMainMenu.HostWorld: Ladebildschirm vorher anlegen wie StartGame. ESRPG öffnet die Karte erst auf OnShow; ohne das blieb
//    „Welt eröffnen“ mit fertiger Steam-Sitzung im Menü hängen (Host ohne „listen“, jeder weitere Klick: „session already exists“).
// 2. BP_AshGameInstance: Ereignis OnSessionInviteAccepted (Advanced Sessions, Elternklasse siehe koop_einladung.py) für
//    „Einladung angenommen“ und „Spiel beitreten“ aus der Steam-Freundesliste. Ablauf wie ESRPG UI_MainMenu Beitreten.
// Vorher: koop_einladung.py (Elternklasse). Quelle der übrigen Ereignisse: add_menus.mjs Schritt core (gleicher Text).
// Aufruf: node Tools/koop_einladung.mjs
import { execFileSync } from "node:child_process";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const call = (tool, args) => {
  const j = JSON.parse(execFileSync("node", ["G:/Game/Tools/mcp_call.mjs", BT, tool, JSON.stringify(args)], { env: { ...process.env, MCP_MAX: "900000" }, maxBuffer: 1 << 26 }).toString());
  const t = j?.content?.[0]?.text ?? "";
  if (j?.isError) throw new Error(`${tool}: ${t.slice(0, 1500)}`);
  return JSON.parse(t).returnValue;
};
const MM = "/Game/Ash/UI/Menus/WBP_AshMainMenu.WBP_AshMainMenu";
const GI = "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance";
const ST = k => `(Utilities|Text|MakeTextfromStringTable(Advanced) "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI" "${k}")`;
const write = (graph, code, keep) => {
  for (const n of call("find_nodes", { graph, title: "" })) if (!keep.test(n.refPath)) call("delete_node", { node: n });
  call("write_graph_dsl", { graph, code });
};

write({ refPath: `${MM}:HostWorld` }, `(fn HostWorld ()
  ; Ladebildschirm vorher anlegen (wie StartGame): ESRPG öffnet die Karte erst auf OnShow, sonst bleibt die Host-Welt im Menü hängen
  (Interfaces|BPIGameInstance|Game|AddLoadingScreenBPI(Message) :self (Game|GetGameInstance) :PlayShowAnimation false :AnimationSpeed 1.0)
  (CallFunction|AshHostStart))`, /FunctionEntry|FunctionResult/);
call("compile_blueprint", { blueprint: { refPath: MM }, warnings_as_errors: true });
console.log("ASH-KOOP WBP_AshMainMenu.HostWorld geschrieben");

// Beitritt: Figurdaten aus dem offenen Hauptmenü (Gast im Menü), beitreten, Ladebildschirm, Spiel gestartet. Eine eigene Sitzung
// (Gast spielt gerade selbst als Host) erst beenden; schlägt das fehl (keine Sitzung), trotzdem beitreten.
const JOIN = `(Online|Session|JoinSession pc SessionToJoin
        (:OnSuccess
          (Interfaces|BPIGameInstance|Game|AddLoadingScreenBPI(Message) :self self :PlayShowAnimation true :AnimationSpeed 1.0)
          (Interfaces|BPIGameInstance|LevelTransitions|SetGameStartedBPI(Message) self true true))
        (:OnFailure
          (Variables|Default|SetLastNetError ${ST("net_lost")})))`;
write({ refPath: `${GI}:EventGraph` }, `(event EventNetworkError (FailureType bIsServer)
  ; Verbindungsfehler beim Gast: Merker für den Kasten im Hauptmenü, zurück ins Hauptmenü
  (if (not bIsServer)
    (Variables|Default|SetLastNetError (select (Utilities|Enum|Equal(Enum) FailureType (Utilities|Enum|LiteralenumENetworkFailure "ConnectionLost")) ${ST("net_host_left")} ${ST("net_lost")}))
    (LevelTransitions|OpenMainMenuLevel)))

(event EventTravelError (FailureType)
  (Variables|Default|SetLastNetError ${ST("net_lost")})
  (LevelTransitions|OpenMainMenuLevel))

(event AdvancedFriends|EventOnSessionInviteAccepted (LocalPlayerNum PersonInvited SessionToJoin)
  ; Steam: Einladung angenommen oder „Spiel beitreten“ in der Freundesliste (Advanced Sessions); wie ESRPG UI_MainMenu Beitreten
  (bind pc (Game|GetPlayerController LocalPlayerNum))
  (bind menus (Widget|GetAllWidgetsOfClass "/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_MainMenu.UI_MainMenu_C" false))
  (if (> (Utilities|Array|Length menus) 0)
    (Interfaces|BPIGameInstance|SaveandLoad|SetTransferPlayerDataBPI(Message) self (CharacterSettings|GetNewPlayerData :self (Utilities|Casting|CastToUI_MainMenu (Utilities|Array|Get(acopy) menus 0)))))
  (Online|Session|DestroySession pc
    (:OnSuccess
      ${JOIN})
    (:OnFailure
      ${JOIN})))`, /^$/);
call("compile_blueprint", { blueprint: { refPath: GI }, warnings_as_errors: true });
console.log("ASH-KOOP BP_AshGameInstance.EventGraph geschrieben");
console.log(execFileSync("G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe", ["G:/Game/Tools/ue_remote.py", "G:/Game/Tools/koop_einladung.py speichern"]).toString().trim());
