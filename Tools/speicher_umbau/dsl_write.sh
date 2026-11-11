#!/bin/sh
# Aufruf: dsl_write.sh <Funktionsname> <dsl-datei>  (schreibt die DSL in BPC_AshCharakterServer)
export MSYS_NO_PATHCONV=1
cd /g/Game
node -e "const fs=require('fs');console.log(JSON.stringify({graph:{refPath:'/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer:'+process.argv[1]},code:fs.readFileSync(process.argv[2],'utf8')}))" "$1" "$2" > /tmp/dsl_w.json
MCP_MAX=3000 node Tools/speicher_umbau/mcp_call.mjs editor_toolset.toolsets.blueprint.BlueprintTools write_graph_dsl "$(cat /tmp/dsl_w.json)"
