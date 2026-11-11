import {execFileSync} from 'child_process';
const T='editor_toolset.toolsets.blueprint.BlueprintTools';
const call=(tool,args)=>{const o=execFileSync('node',['Tools/speicher_umbau/mcp_call.mjs',T,tool,JSON.stringify(args)],{maxBuffer:1e8,env:{...process.env,MCP_MAX:'900000'}}).toString();const j=JSON.parse(o);const t=j.content?.[0]?.text;if(j.isError)throw new Error(t);return t?JSON.parse(t).returnValue:null;};
const g=process.argv[2];
const nodes=call('find_nodes',{graph:{refPath:g},title:''});
for(let i=0;i<nodes.length;i+=25){for(const n of call('get_node_infos',{nodes:nodes.slice(i,i+25)})) if(/AddEvent/.test(n.type_id)) console.log(n.node.refPath.split('.').pop(), n.type_id, JSON.stringify(n).match(/"(title|name)":"[^"]*"/g)?.slice(0,3));}
