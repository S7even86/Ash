// Legt Variablen und Funktionshuellen fuer Aufgabe 6 an (einmalig).
import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'200000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);console.log(tool,args.name||args.graph_name||args.param_name||'',t?.slice(0,120));return t?JSON.parse(t).returnValue:null;};
const SRV={refPath:'/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer'};
const SD={refPath:'/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData'};
const PS={refPath:'/Game/Ash/Core/Structs/S_PlayerSave.S_PlayerSave'}, II={refPath:'/Game/Ash/Core/Structs/S_InventoryItem.S_InventoryItem'};
call('add_variable',{blueprint:SD,name:'AshReiseStufe',type_name:'int'});
call('add_struct_variable',{blueprint:SRV,name:'ArbInv',struct_type:II,container_type:'ARRAY'});
call('add_struct_variable',{blueprint:SRV,name:'UeberInv',struct_type:II,container_type:'ARRAY'});
call('add_variable',{blueprint:SRV,name:'BeutelUid',type_name:'string'});
call('add_variable',{blueprint:SRV,name:'BeutelWarte',type_name:'int'});
const fn=(name,params)=>{const g=call('add_function_graph',{blueprint:SRV,graph_name:name});for(const [p,t,inp] of params){if(t==='PS')call('add_struct_function_param',{graph:g,param_name:p,struct_type:PS,input_param:inp});else call('add_function_param',{graph:g,param_name:p,param_type:t,input_param:inp});}};
fn('ReistMit',[['ItemID','name',true],['Reist','bool',false]]);
fn('ErsterFreier',[['Idx','int',false]]);
fn('Bereinigen',[['PlayerData','PS',true],['Erg','PS',false]]);
fn('Zusammenfuehren',[['AusDatei','PS',true],['AusWelt','PS',true],['HatWelt','bool',true],['NrDatei','int',true],['NrWelt','int',true],['Stufe','int',true],['Erg','PS',false]]);
fn('BeutelAblegen',[]);
