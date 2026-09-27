// Prüft, dass keine deaktivierten (modernen) Items mehr über Crafting, Loot oder Startausrüstung erreichbar sind.
// Liest die CSV-Liste Content/Ash/Data/disabled_items.csv und die JSON-Exporte in Tools/ash_tables.
// Exit 0 + "DISABLED CHECK PASSED" nur, wenn keine Referenz gefunden wurde.
import fs from "node:fs";
const tables = "G:/Game/Tools/ash_tables";
const disabled = fs.readFileSync("G:/Game/Ash/Content/Ash/Data/disabled_items.csv", "utf8")
  .split(/\r?\n/).slice(1).filter(Boolean).map((l) => l.split(",")[0]);
// Rezeptnamen in DT_Blueprints, die auf deaktivierte Items zeigen (Feuerwaffen-Rezepte heißen "Ranged_*")
const recipes = JSON.parse(fs.readFileSync(`${tables}/DT_Blueprints.json`, "utf8"))
  .filter((r) => JSON.stringify(r).match(new RegExp(`"RowName":"(${disabled.join("|")})"`)))
  .map((r) => r.Name);
const banned = new Set([...disabled, ...recipes]);
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const re = new RegExp(`"RowName":"(${[...banned].map(esc).join("|")})"`);
let problems = 0;
for (const t of ["DT_CraftingLists", "DT_LootLists", "DT_StartingEquipment", "DT_TradeLists", "DT_SpawnSettings"]) {
  for (const row of JSON.parse(fs.readFileSync(`${tables}/${t}.json`, "utf8"))) {
    const m = JSON.stringify(row).match(re);
    if (m) { console.error(`FAIL ${t}/${row.Name}: referenziert ${m[1]}`); problems++; }
  }
}
if (disabled.length === 0) { console.error("FAIL: disabled_items.csv ist leer (Negativkontrolle)"); problems++; }
console.log(`geprüft: ${disabled.length} Items, ${recipes.length} Rezepte, 5 Tabellen`);
if (problems) process.exit(1);
console.log("DISABLED CHECK PASSED");
