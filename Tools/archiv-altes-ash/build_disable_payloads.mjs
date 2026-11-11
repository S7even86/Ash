// Baut set_rows-Payloads (camelCase-Top-Level) für die Deaktivierung moderner ESRPG-Items.
import fs from "node:fs";
const src = "G:/Game/Tools/ash_tables", out = "G:/Game/Ash/Saved/AshTables";
fs.mkdirSync(out, { recursive: true });
const load = (t) => JSON.parse(fs.readFileSync(`${src}/${t}.json`, "utf8"));
const row = (rows, name) => rows.find((r) => r.Name === name);
const DISABLED = new Set(["Ammo_Pistol","Ammo_Blunderbuss","Ammo_Rifle","Ammo_AssaultRifle","Weapon_Pistol","Weapon_Pistol_Gold","Weapon_Blunderbuss","Weapon_GoldBlunderbuss","Weapon_Rifle","Weapon_AssaultRifle","Weapon_Devastator","Weapon_GrenadeLauncher","Ammo_GrenadeLauncher","Weapon_Bomb","Weapon_Bomb_Contact","Weapon_Bomb_Remote","Tool_Detonator","Building_Trap_Mine"]);
const report = [];

// DT_CraftingLists / Workbench: Blueprints-Handles auf DT_Blueprints (RowName = Rezeptname)
const cl = row(load("DT_CraftingLists"), "Workbench");
const before = cl.Blueprints.length;
const blueprints = cl.Blueprints.filter((h) => !DISABLED.has(h.RowName));
report.push(`DT_CraftingLists/Workbench: ${before} -> ${blueprints.length}`);
fs.writeFileSync(`${out}/DT_CraftingLists.values.json`, JSON.stringify({ Workbench: { blueprints } }));

// DT_LootLists: LootItems mit ItemHandle.RowName
const ll = load("DT_LootLists");
const lootValues = {};
for (const name of ["Debug_RangedItems","Debug_SecretItems","Human_Weapons","Human_Weapons_Ranged"]) {
  const r = row(ll, name);
  const kept = r.LootItems.filter((e) => !DISABLED.has(e.ItemHandle.RowName));
  report.push(`DT_LootLists/${name}: ${r.LootItems.length} -> ${kept.length}`);
  lootValues[name] = { lootItems: kept };
}
fs.writeFileSync(`${out}/DT_LootLists.values.json`, JSON.stringify(lootValues));

// DT_StartingEquipment / Captain_StartingItems: Pistole + Munition raus, Entermesser als Ersatzwaffe
const se = row(load("DT_StartingEquipment"), "Captain_StartingItems");
const inventoryItems = se.InventoryItems.filter((e) => !DISABLED.has(e.ItemHandle.RowName));
const hotbarItems = se.HotbarItems.filter((e) => !DISABLED.has(e.ItemHandle.RowName));
hotbarItems.push({ ItemHandle: { DataTable: se.HotbarItems[0].ItemHandle.DataTable, RowName: "Equipment_ElegantCutlass" }, Amount: 1, Charges: -1, Durability: -1, Decay: -1 });
report.push(`DT_StartingEquipment/Captain_StartingItems: inventory ${se.InventoryItems.length} -> ${inventoryItems.length}, hotbar ${se.HotbarItems.length} -> ${hotbarItems.length} (+Equipment_ElegantCutlass)`);
fs.writeFileSync(`${out}/DT_StartingEquipment.values.json`, JSON.stringify({ Captain_StartingItems: { inventoryItems, hotbarItems } }));

// Liste der deaktivierten Items fürs Repo
// Nicht-Asset-Dateien gehören nie nach Content/ (siehe docs/proposals/2026-09-28-content-struktur.md)
fs.writeFileSync("G:/Game/Tools/disabled_items.csv", "RowName,Reason\n" + [...DISABLED].map((n) => `${n},${/Bomb|Detonator|Mine|Grenade/.test(n) ? "Sprengstoff/Falle (modern)" : "Schusswaffe/Munition (modern)"}`).join("\n") + "\n");
console.log(report.join("\n"));
