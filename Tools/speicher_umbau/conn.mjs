import {execFileSync} from 'child_process';
const N="/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient:EventGraph";
const c=(o,oi,i,ii)=>{const a={output_pin:{direction:"EGPD_Output",index_id:oi,node:{refPath:N+"."+o}},input_pin:{direction:"EGPD_Input",index_id:ii,node:{refPath:N+"."+i}}};
 console.log(execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs','editor_toolset.toolsets.blueprint.BlueprintTools','connect_pins',JSON.stringify(a)]).toString().slice(0,200));};
c("K2Node_CustomEvent_0",1,"K2Node_CallFunction_2",0);
c("K2Node_CustomEvent_0",2,"K2Node_CallFunction_2",2);
c("K2Node_CustomEvent_0",4,"K2Node_CallFunction_2",3);
c("K2Node_CustomEvent_0",5,"K2Node_CallFunction_2",4);
