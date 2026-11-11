// Aufruf: node setpin.mjs <Graph> <Knoten> <PinIndex> <Wert>
import {execFileSync} from 'child_process';
const [,,g,n,i,v]=process.argv;
const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs','editor_toolset.toolsets.blueprint.BlueprintTools','set_pin_value',JSON.stringify({pin:{direction:'EGPD_Input',index_id:+i,node:{refPath:g+'.'+n}},value:v})],{maxBuffer:1e8}).toString();
console.log(n,i,v,o.slice(0,120));
