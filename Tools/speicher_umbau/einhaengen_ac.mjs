// Haengt Owner -> GetComponentbyClass -> Cast BPC_AshCharakterServer -> Aufruf <Funktion> zwischen zwei exec-Pins ein.
// Argumente: Graph, VonKnoten, VonPin(index), NachKnoten|-, NachPin(index)|-, Funktion, X, Y
import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'200000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);return t?JSON.parse(t).returnValue:null;};
const [,, graph, von, vonPin, nach, nachPin, fname, X, Y] = process.argv;
const G={refPath:graph}, N=n=>graph+'.'+n;
const mk=(type,dx,dy)=>call('create_node',{graph:G,type_id:type,pos:{X:+X+dx,Y:+Y+dy}}).refPath;
const pid=(n,d,i)=>({direction:d,index_id:i,node:{refPath:n}});
const con=(a,ai,b,bi)=>call('connect_pins',{output_pin:pid(a,'EGPD_Output',ai),input_pin:pid(b,'EGPD_Input',bi)});
const own=mk('Game|GetPlayerController',0,200), gc=mk('Actor|GetComponentbyClass',250,200), cast=mk('Utilities|Casting|CastToAC_AshCharakterClient',550,0), fn=mk('Class|ACAshCharakterClient|'+fname,850,0);
if (nach!=='-') call('break_pins',{output_pin:pid(N(von),'EGPD_Output',+vonPin),input_pin:pid(N(nach),'EGPD_Input',+nachPin)});
con(N(von),+vonPin,cast,0);
con(own,0,gc,0);
call('set_pin_value',{pin:pid(gc,'EGPD_Input',1),value:'/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C'});
con(gc,0,cast,1);
con(cast,0,fn,0); con(cast,2,fn,1);
if (nach!=='-') { con(fn,0,N(nach),+nachPin); con(cast,1,N(nach),+nachPin); }
if (process.argv[10]) call('set_pin_value',{pin:pid(fn,'EGPD_Input',2),value:process.argv[10]});
console.log('eingehaengt', fname, [own,gc,cast,fn].map(s=>s.split('.').pop()).join(' '));
