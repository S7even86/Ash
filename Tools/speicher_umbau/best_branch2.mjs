import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'200000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);return t?JSON.parse(t).returnValue:null;};
const g='/Game/Ash/UI/Menus/WBP_AshPauseMenu.WBP_AshPauseMenu:Bestaetigen';
const pid=(n,d,i)=>({direction:d,index_id:i,node:{refPath:g+'.'+n}});
const con=(a,ai,b,bi)=>call('connect_pins',{output_pin:pid(a,'EGPD_Output',ai),input_pin:pid(b,'EGPD_Input',bi)});
const sp=(n,i,v)=>call('set_pin_value',{pin:pid(n,'EGPD_Input',i),value:v});
const GET='K2Node_VariableGet_17', SW='K2Node_SwitchInteger_3', E0='K2Node_CallFunction_0', BR='K2Node_IfThenElse_0', EQ='K2Node_PromotableOperator_0', FN='K2Node_CallFunction_15',
 S1='K2Node_PromotableOperator_1', MX='K2Node_CommutativeAssociativeBinaryOperator_0', MN='K2Node_CommutativeAssociativeBinaryOperator_1', S2='K2Node_PromotableOperator_2';
sp(EQ,1,'7'); con(EQ,0,BR,1);
con(GET,0,S1,0); sp(S1,1,'6'); con(S1,0,MX,0); sp(MX,1,'0'); con(MX,0,MN,0); sp(MN,1,'1');
con(GET,0,S2,0); con(MN,0,S2,1);
call('break_pins',{output_pin:pid(GET,'EGPD_Output',0),input_pin:pid(SW,'EGPD_Input',1)});
con(S2,0,SW,1);
call('break_pins',{output_pin:pid(E0,'EGPD_Output',0),input_pin:pid(SW,'EGPD_Input',0)});
con(E0,0,BR,0); con(BR,0,FN,0); con(BR,1,SW,0);
console.log('fertig');
