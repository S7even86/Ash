import fs from "node:fs";
const src = "G:/Game/Tools/ash_tables", out = "G:/Game/Ash/Saved/AshTables";
const rows = JSON.parse(fs.readFileSync(`${src}/DT_CraftingLists.json`, "utf8"));
const bad = /^(Ranged_Pistol|Ranged_Pistol_Gold|Ranged_Blunderbuss|Ranged_Rifle|Weapon_AssaultRifle|Weapon_GoldBlunderbuss|Weapon_GrenadeLauncher|Ammo_GrenadeLauncher|Ammo_Pistol|Ammo_Blunderbuss|Ammo_Rifle|Ammo_AssaultRifle|Weapon_Bomb|Weapon_Bomb_Contact|Weapon_Bomb_Remote|Tool_Detonator|Building_Trap_Mine)$/;
const values = {};
for (const r of rows) {
  const hits = r.Blueprints.filter((h) => bad.test(h.RowName)).map((h) => h.RowName);
  if (hits.length) { values[r.Name] = { blueprints: r.Blueprints.filter((h) => !bad.test(h.RowName)) }; console.log(`${r.Name}: entferne ${hits.join(", ")} (${r.Blueprints.length} -> ${values[r.Name].blueprints.length})`); }
}
console.log("Rezeptnamen in DT_Blueprints mit 'Ranged' oder 'Ammo':", JSON.parse(fs.readFileSync(`${src}/DT_Blueprints.json`, "utf8")).map(r=>r.Name).filter(n=>/Ranged|Ammo/.test(n)).join(", "));
fs.writeFileSync(`${out}/DT_CraftingLists.values.json`, JSON.stringify(values));
console.log("payload rows:", Object.keys(values).join(", ") || "(keine)");
