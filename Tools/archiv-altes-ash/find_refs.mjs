// Sucht Referenzen auf zu deaktivierende ESRPG-Items in den exportierten JSON-Tabellen.
import fs from "node:fs";
const dir = "G:/Game/Tools/ash_tables";
const cands = ["Ammo_Pistol","Ammo_Blunderbuss","Ammo_Rifle","Ammo_AssaultRifle","Weapon_Pistol","Weapon_Pistol_Gold","Weapon_Blunderbuss","Weapon_GoldBlunderbuss","Weapon_Rifle","Weapon_AssaultRifle","Weapon_Devastator","Weapon_GrenadeLauncher","Ammo_GrenadeLauncher","Weapon_Bomb","Weapon_Bomb_Contact","Weapon_Bomb_Remote","Tool_Detonator","Building_Trap_Mine"];
fs.writeFileSync(dir + "/_modern_candidates.txt", cands.join("\n"));
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const tables = ["DT_CraftingLists","DT_LootLists","DT_TradeLists","DT_StartingEquipment","DT_SpawnSettings","DT_UsableItems","DT_Items_Abilities","DT_Projectiles","DT_BuildingObjects","DT_BuildingLists","DT_Blueprints","DT_Dialogues","DT_Skills"];
for (const t of tables) {
  const rows = JSON.parse(fs.readFileSync(`${dir}/${t}.json`, "utf8"));
  const hits = [];
  for (const row of rows) {
    const txt = JSON.stringify(row);
    const found = cands.filter((c) => new RegExp("\\b" + esc(c) + "\\b").test(txt));
    if (found.length) hits.push(`${row.Name}: ${found.join(", ")}`);
  }
  console.log(`${t}: ${hits.length ? "\n   " + hits.join("\n   ") : "(keine)"}`);
}
