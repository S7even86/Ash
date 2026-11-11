#!/bin/sh
# Aufruf: dsl_write_ac.sh <Funktionsname> <dsl-datei>  (schreibt die DSL in AC_AshCharakterClient)
export MSYS_NO_PATHCONV=1
cd /g/Game
node -e "const fs=require('fs');console.log(JSON.stringify({graph:{refPath:'/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient:'+process.argv[1]},code:fs.readFileSync(process.argv[2],'utf8')}))" "$1" "$2" > Tools/speicher_umbau/_dsl_w.json
MCP_MAX=3000 node Tools/speicher_umbau/mcp_call.mjs editor_toolset.toolsets.blueprint.BlueprintTools write_graph_dsl "$(cat Tools/speicher_umbau/_dsl_w.json)"
