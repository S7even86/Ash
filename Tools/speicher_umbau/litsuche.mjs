// Aufruf: node litsuche.mjs <Graph> <Wert...>  -- listet Knoten mit Eingangspins, deren Wert einer der Zahlen entspricht
import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'900000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);return t?JSON.parse(t).returnValue:null;};
const [,,graph,...vals]=process.argv;
const nodes=call('find_nodes',{graph:{refPath:graph},title:''});
for(let i=0;i<nodes.length;i+=20){
  const r=call('get_node_infos',{nodes:nodes.slice(i,i+20)});
  for(const n of r) for(const p of n.input_pins) if(vals.includes(String(p.value))) console.log(n.node.refPath.split('.').pop(), n.type_id, 'in', p.pin_id.index_id, p.name, '=', p.value, p.connected_pins.length?'(verbunden)':'');
}
