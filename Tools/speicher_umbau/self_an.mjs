// Aufruf: node self_an.mjs <Graph> <Knoten> <Pin>  -- legt Self-Reference an und verbindet mit dem Eingang
import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'200000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);return t?JSON.parse(t).returnValue:null;};
const [,,g,n,pin]=process.argv;
const s=call('create_node',{graph:{refPath:g},type_id:'Variables|Self-Reference',pos:{X:-200,Y:2200}}).refPath;
call('connect_pins',{output_pin:{direction:'EGPD_Output',index_id:0,node:{refPath:s}},input_pin:{direction:'EGPD_Input',index_id:+pin,node:{refPath:g+'.'+n}}});
console.log('ok',s.split('.').pop());
