// Haengt vor den ersten Knoten eines Ereignisses (Argumente: Graph-Pfad, Ereignis-Knoten, Folgeknoten, Funktionsname, x, y) das Warte-Tor ein.
import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'200000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);return t?JSON.parse(t).returnValue:null;};
const [,, graph, evNode, nextNode, fname, X, Y] = process.argv;
const G={refPath:graph};
const mk=(type,dx,dy)=>{const r=call('create_node',{graph:G,type_id:type,pos:{X:+X+dx,Y:+Y+dy}});return r.refPath;};
const pins=(n)=>{const i=call('get_node_infos',{nodes:[{refPath:n}]})[0];const m={};for(const p of i.output_pins)m['o:'+p.name]=p.pin_id.index_id;for(const p of i.input_pins)m['i:'+p.name]=p.pin_id.index_id;return m;};
const pid=(n,d,i)=>({direction:d,index_id:i,node:{refPath:n}});
const con=(a,ai,b,bi)=>call('connect_pins',{output_pin:pid(a,'EGPD_Output',ai),input_pin:pid(b,'EGPD_Input',bi)});
const brk=(a,ai,b,bi)=>{try{call('break_pins',{output_pin:pid(a,'EGPD_Output',ai),input_pin:pid(b,'EGPD_Input',bi)});}catch(e){console.log('break?',e.message.slice(0,100));}};
const own=mk(process.env.OWNER_TYPE||'Components|GetOwner',-1400,0), gc=mk('Actor|GetComponentbyClass',-1100,0), cast=mk('Utilities|Casting|CastToAC_AshCharakterClient',-800,0), gate=mk('Class|ACAshCharakterClient|GateOffen',-500,0), br=mk('Utilities|FlowControl|Branch',-250,0), tm=mk('Utilities|Time|SetTimerbyFunctionName',-250,200);
const P={own:pins(own),gc:pins(gc),cast:pins(cast),gate:pins(gate),br:pins(br),tm:pins(tm)};
console.log(JSON.stringify(P));
console.log(JSON.stringify({own,gc,cast,gate,br,tm}));
export {call,con,brk,pid,P,own,gc,cast,gate,br,tm,G,evNode,nextNode,fname};
