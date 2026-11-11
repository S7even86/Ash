// Zeigt Pins mit Verbindungen: node pins.mjs <Graph> <Knoten...>
import {execFileSync} from 'child_process';
const [,,g,...ns]=process.argv;
const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs','editor_toolset.toolsets.blueprint.BlueprintTools','get_node_infos',JSON.stringify({nodes:ns.map(n=>({refPath:g+'.'+n}))})],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'500000'}}).toString();
const r=JSON.parse(JSON.parse(o).content[0].text).returnValue;
for(const n of r){console.log('#',n.node.refPath.split('.').pop(),n.type_id);for(const [k,l] of [['out',n.output_pins],['in',n.input_pins]])for(const p of l)console.log(' ',k,p.pin_id.index_id,p.name,'=',JSON.stringify(p.value),'->',p.connected_pins.map(c=>c.node.refPath.split('.').pop()+':'+c.index_id).join(','));}
