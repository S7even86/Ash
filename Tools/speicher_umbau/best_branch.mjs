// Schritt 1: Knoten anlegen und Pins zeigen (WBP_AshPauseMenu.Bestaetigen)
import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'200000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);return t?JSON.parse(t).returnValue:null;};
const graph='/Game/Ash/UI/Menus/WBP_AshPauseMenu.WBP_AshPauseMenu:Bestaetigen', G={refPath:graph};
const mk=(type,x,y)=>call('create_node',{graph:G,type_id:type,pos:{X:x,Y:y}}).refPath.split('.').pop();
const X=-600, Y=-600;
const ids={br:mk('Utilities|FlowControl|Branch',X+500,Y), eq:mk('Utilities|Operators|Equal(==)',X+250,Y+200), fn:mk('CallFunction|BackupKnopf',X+800,Y),
 sub1:mk('Utilities|Operators|Subtract',X,Y+400), mx:mk('Math|Integer|Max(Integer)',X+200,Y+400), mn:mk('Math|Integer|Min(Integer)',X+400,Y+400), sub2:mk('Utilities|Operators|Subtract',X+600,Y+400), sf:mk('Utilities|Self',X+700,Y+100)};
console.log(JSON.stringify(ids));
