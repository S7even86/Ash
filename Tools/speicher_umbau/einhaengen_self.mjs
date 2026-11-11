// Haengt einen Selbstaufruf <Funktion> zwischen zwei exec-Pins ein. Argumente: Graph, VonKnoten, VonPin, NachKnoten, NachPin, SelfKnoten, Funktion, X, Y
import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'200000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);return t?JSON.parse(t).returnValue:null;};
const [,, graph, von, vonPin, nach, nachPin, selfN, fname, X, Y] = process.argv;
const G={refPath:graph}, N=n=>graph+'.'+n;
const fn=call('create_node',{graph:G,type_id:'CallFunction|'+fname,pos:{X:+X,Y:+Y}}).refPath;
const pid=(n,d,i)=>({direction:d,index_id:i,node:{refPath:n}});
const con=(a,ai,b,bi)=>call('connect_pins',{output_pin:pid(a,'EGPD_Output',ai),input_pin:pid(b,'EGPD_Input',bi)});
call('break_pins',{output_pin:pid(N(von),'EGPD_Output',+vonPin),input_pin:pid(N(nach),'EGPD_Input',+nachPin)});
con(N(von),+vonPin,fn,0); con(N(selfN),0,fn,1); con(fn,0,N(nach),+nachPin);
console.log('ok',fname,fn.split('.').pop());
