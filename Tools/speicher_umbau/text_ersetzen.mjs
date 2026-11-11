// Aufruf: node text_ersetzen.mjs <Graph> <Knoten> <EingangsPin> <Schluessel> [Anhang]
// Ersetzt den festen Text am Eingang durch ToString(MakeTextfromStringTable(ST_AshUI, Schluessel)) (+ optional Anhang per Append).
import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'200000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);return t?JSON.parse(t).returnValue:null;};
const [,, graph, node, pin, key] = process.argv;
const G={refPath:graph}, N=n=>graph+'.'+n;
const mk=(type,x,y)=>call('create_node',{graph:G,type_id:type,pos:{X:x,Y:y}}).refPath;
const pid=(n,d,i)=>({direction:d,index_id:i,node:{refPath:n}});
const con=(a,ai,b,bi)=>call('connect_pins',{output_pin:pid(a,'EGPD_Output',ai),input_pin:pid(b,'EGPD_Input',bi)});
const mt=mk('Utilities|Text|MakeTextfromStringTable(Advanced)',-800,1800), ts=mk('Utilities|String|ToString(Text)',-400,1800);
const info=call('get_node_infos',{nodes:[{refPath:mt}]})[0];
console.log(info.input_pins.map(p=>p.pin_id.index_id+':'+p.name).join(' '), '|', info.output_pins.map(p=>p.pin_id.index_id+':'+p.name).join(' '));
const ti=info.input_pins.find(p=>p.name==='TableId'||p.name==='Table Id'), ki=info.input_pins.find(p=>p.name==='Key');
call('set_pin_value',{pin:pid(mt,'EGPD_Input',ti.pin_id.index_id),value:'/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI'});
call('set_pin_value',{pin:pid(mt,'EGPD_Input',ki.pin_id.index_id),value:key});
con(mt,info.output_pins[0].pin_id.index_id,ts,0);
if (process.argv[7]) { const ap=mk('Utilities|String|Append',-200,1800); con(ts,0,ap,0); call('set_pin_value',{pin:pid(ap,'EGPD_Input',1),value:process.argv[7]}); con(ap,0,N(node),+pin); }
else con(ts,0,N(node),+pin);
console.log('ok',node,key);
