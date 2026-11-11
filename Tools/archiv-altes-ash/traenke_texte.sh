#!/usr/bin/env bash
# 28.10. Tränke: Wirkungstexte der sechs Trank-Wirkungen mit eigenem Übersetzungsschlüssel (Namensraum AshPotions) setzen.
# Aus Python gesetzte Texte gelten als nicht übersetzbar und fehlen beim Sammeln; das Editor-Werkzeug set_properties liest NSLOCTEXT.
# Danach: traenke_wirkung.py --pruefen, traenke_wirkung.py --speichern (speichert die BPs), Übersetzung neu sammeln.
# Aufruf (Git Bash, Repo-Wurzel, Editor offen, kein Play): bash Tools/traenke_texte.sh
set -e
P=/Game/Ash/Items/Potions/BP_Ability_ChangeState_
E=/Game/EasySurvivalRPG/Blueprints/Abilities/ItemAbilities/BP_Ability_ChangeState_
setze() {  # <BP-Pfad> <Schlüssel> <Text>
  n=${1##*/}
  v=$(printf '{"instance":{"refPath":"%s.Default__%s_C"},"values":"{\\"abilityText\\":\\"NSLOCTEXT(\\\\\\"AshPotions\\\\\\", \\\\\\"%s.Ability\\\\\\", \\\\\\"%s\\\\\\")\\"}"}' "$1" "$n" "$2" "$3")
  MCP_MAX=500 node Tools/mcp_call.mjs editor_toolset.toolsets.object.ObjectTools set_properties "$v" | grep -q '"returnValue\\":true' && echo "ASH-TEXTE $2 ok" || echo "ASH-TEXTE $2 FEHLER"
}
setze ${P}Ash_HealthPotion_2 Ash_HealthPotion_2 "Instantly: +50% HPs"
setze ${P}Ash_HealthPotion_3 Ash_HealthPotion_3 "Instantly: +75% HPs"
setze ${P}Ash_StaminaPotion_2 Ash_StaminaPotion_2 "Instantly: +50% EPs"
setze ${P}Ash_StaminaPotion_3 Ash_StaminaPotion_3 "Instantly: +75% EPs"
setze ${E}FortifiedHerbalDrink FortifiedHerbalDrink "Over time (10 sec): +30% HPs; +30% EPs; +30% Thirst"
setze ${P}Ash_HerbalPotion_3 Ash_HerbalPotion_3 "Over time (10 sec): +45% HPs; +45% EPs; +45% Thirst"
