import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'200000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);return t?JSON.parse(t).returnValue:null;};
const g='/Game/Ash/Core/BP_LobbyController.BP_LobbyController:EventGraph';
const pid=(n,d,i)=>({direction:d,index_id:i,node:{refPath:g+'.'+n}});
const con=(a,ai,b,bi)=>call('connect_pins',{output_pin:pid(a,'EGPD_Output',ai),input_pin:pid(b,'EGPD_Input',bi)});
const sp=(n,i,v)=>call('set_pin_value',{pin:pid(n,'EGPD_Input',i),value:v});
const PC='K2Node_CallFunction_36',GC='K2Node_CallFunction_37',CA='K2Node_DynamicCast_0',SD='K2Node_CallFunction_42',BR='K2Node_IfThenElse_1',NE='K2Node_PromotableOperator_0',E1='K2Node_PromotableOperator_1',E2='K2Node_PromotableOperator_2',A1='K2Node_CallFunction_38',A2='K2Node_CallFunction_39',L1='K2Node_CallFunction_40',L2='K2Node_CallFunction_41',IF='K2Node_IfThenElse_0',DS='K2Node_AsyncAction_3',CR='K2Node_AsyncAction_4';
sp(GC,1,'/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C');
con(PC,0,GC,0); con(GC,0,CA,1);
call('break_pins',{output_pin:pid(IF,'EGPD_Output',0),input_pin:pid(DS,'EGPD_Input',0)});
con(IF,0,CA,0); con(CA,0,SD,0); con(CA,2,SD,1);
// WerDarf != 0
con(SD,1,NE,0); sp(NE,1,'0'); con(NE,0,BR,1); con(SD,1,E1,0); sp(E1,1,'1'); con(SD,1,E2,0); sp(E2,1,'2');
con(SD,0,BR,0);
con(BR,0,A1,0); con(CA,1,A1,0); con(A1,0,A2,0); con(A2,0,DS,0);
// Extra-Einstellungen
sp(L1,0,'AshWelt'); con(SD,2,L1,1); sp(L2,0,'AshStufe'); con(SD,3,L2,1);
con(L1,0,A1,2); con(A1,1,A2,1); con(L2,0,A2,2);
// Erzeuger-Pins
con(A2,1,CR,1); con(E1,0,CR,10); con(E2,0,CR,13);
console.log('fertig');
