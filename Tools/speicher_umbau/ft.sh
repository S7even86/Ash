#!/bin/sh
# Aufruf: ft.sh <Filter>  -- sucht DSL-Knoten-Typ-IDs (Graph Einparken als Kontext)
export MSYS_NO_PATHCONV=1
cd /g/Game
MCP_MAX=1500 node Tools/speicher_umbau/mcp_call.mjs editor_toolset.toolsets.blueprint.BlueprintTools find_node_types '{"graph":{"refPath":"/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer:Einparken"},"type_id_filter":"'"$1"'","context_pins":[]}' | sed 's/\\"//g'
echo
