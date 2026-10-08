// Prüfungen für das unlazy-Gate-Ledger von Paket 13 (Interface). Liest nur Dateien und git; startet nichts im Editor.
// Aufruf: node Tools/unlazy_check_paket13.mjs <gate>   (gates: task4 task5 task6 hudsiegel menubilder bilder checkliste
//         handtestseite finalreview esrpg vorgabe20 nachtbericht memory)
// Erfolg: Exit 0 und die Zeile "GATE OK <gate>"; jeder Fehler: Exit 1 und "GATE FAIL <gate>: <Grund>".
import { execSync } from "node:child_process";
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { join } from "node:path";

const ROOT = "G:/Game";
const WS = join(ROOT, ".superpowers/sdd/2026-10-07-ash-interface-paket13");
const LEDGER = join(WS, "progress.md");
const gate = process.argv[2];
const fails = [];
const need = (cond, why) => { if (!cond) fails.push(why); };
const read = (p) => (existsSync(p) ? readFileSync(p, "utf8") : "");
const git = (args) => execSync(`git ${args}`, { cwd: ROOT, encoding: "utf8" });
const ledger = read(LEDGER);

function taskGate(n, marker) {
  const log = git(`log --format=%s e9a5a3f92..HEAD`);
  need(new RegExp(`^Interface Task ${n}\\b`, "m").test(log), `kein Commit "Interface Task ${n}" seit e9a5a3f92`);
  need(new RegExp(`^- Task ${n}: complete`, "m").test(ledger), `Ledger ohne "Task ${n}: complete"`);
  const report = read(join(WS, `task-${n}-report.md`));
  need(report.length > 2000, `task-${n}-report.md fehlt oder zu kurz`);
  need(report.includes(`${marker} PASSED`), `task-${n}-report.md ohne "${marker} PASSED"`);
}
function pngWidth(p) {
  const b = readFileSync(p);
  return b.length > 24 && b.toString("ascii", 1, 4) === "PNG" ? b.readUInt32BE(16) : 0;
}
function anyFile(dir, re) {
  if (!existsSync(dir)) return false;
  const walk = (d) => readdirSync(d, { withFileTypes: true }).some((e) => (e.isDirectory() ? walk(join(d, e.name)) : re.test(e.name)));
  return walk(dir);
}

switch (gate) {
  case "task4": taskGate(4, "ASH-WINDOWS"); break;
  case "task5": taskGate(5, "ASH-WINDOWS2"); break;
  case "task6": taskGate(6, "ASH-MENUS"); break;
  case "hudsiegel": {
    const files = git(`log --name-only --format= e9a5a3f92..HEAD -- Ash/Content/Ash/UI/Style/Brushes Ash/Content/Ash/UI/HUD Ash/Content/Ash/UI/Icons`);
    const touched = /T_AshUI_Medallion\.uasset|T_AshUI_Siegel\w*\.uasset|T_AshHud_?Siegel\w*\.uasset/i.test(files) || anyFile(join(ROOT, "Ash/Content/Ash/UI"), /Siegel/i);
    need(touched, "kein Siegel-Textur-Asset im HUD-Pfad und Medallion nicht ersetzt");
    need(/HUD-Siegel.*eingebaut|Siegel.*ersetzt das Medaillon/i.test(ledger), "Ledger ohne Vermerk zum eingebauten HUD-Siegel");
    break;
  }
  case "menubilder": {
    const dir = join(ROOT, "Ash/Content/Ash/UI");
    for (const re of [/T_AshMenu_Siegel\w*\.uasset/i, /T_AshLoad\w*Wald\w*\.uasset/i, /T_AshLoad\w*Archiv\w*\.uasset/i, /T_AshLoad\w*Gebirge\w*\.uasset/i]) {
      need(anyFile(dir, re), `fehlendes Menü-/Ladebild-Asset ${re}`);
    }
    break;
  }
  case "bilder": {
    const dir = join(ROOT, "docs/tests/bilder/interface");
    const want = ["inventar", "tagebuch", "karte", "herstellen-werkbank", "fertigkeiten", "dialog", "handel", "truhe", "gefallen", "zauberbuch", "hauptmenue", "figurwahl", "pause-host", "einstellungen-spiel", "koop", "slice-ende"];
    for (const n of want) {
      const p = join(dir, `${n}.png`);
      if (!existsSync(p)) { fails.push(`Bild fehlt: ${n}.png`); continue; }
      need(statSync(p).size > 50_000, `Bild zu klein: ${n}.png`);
      need(pngWidth(p) === 1920, `Bild nicht 1920 breit: ${n}.png (${pngWidth(p)})`);
    }
    break;
  }
  case "checkliste": {
    const t = read(join(ROOT, "docs/tests/week-13-interface-checkliste.md"));
    for (const [sec, id] of [["## HUD", "hu1"], ["## Fenster 1", "fe1"], ["## Fenster 2", "fz1"], ["## Menüs", "me1"]]) {
      need(t.includes(sec), `Abschnitt fehlt: ${sec}`);
      need(new RegExp(`\\*\\*${id}\\*\\*`).test(t), `Kennung fehlt: ${id}`);
    }
    break;
  }
  case "handtestseite": {
    const m = ledger.match(/Handtest-Seite[^\n]*?(https:\/\/claude\.ai\/artifact\/[A-Za-z0-9]+)/);
    need(!!m, "Ledger ohne Zeile „Handtest-Seite: https://claude.ai/artifact/…“");
    need(existsSync(join(ROOT, "docs/tests/seiten/ash-testlauf-interface.html")), "docs/tests/seiten/ash-testlauf-interface.html fehlt");
    break;
  }
  case "finalreview": {
    need(/^- Final review:.*(clean|parked)/m.test(ledger), "Ledger ohne Zeile „Final review: … clean/parked“");
    break;
  }
  case "esrpg": {
    const shas = git(`log --format=%H e9a5a3f92^..HEAD --grep="^Interface Task"`).trim().split(/\s+/).filter(Boolean);
    need(shas.length >= 4, `nur ${shas.length} Interface-Commits gefunden`);
    const allow = /DT_StatusEffects\.uasset$|BP_GameInstance\.uasset$/;
    for (const s of shas) {
      const files = git(`show --name-only --format= ${s}`).split(/\r?\n/).filter((f) => f.startsWith("Ash/Content/EasySurvivalRPG/"));
      for (const f of files) need(allow.test(f), `ESRPG-Asset in ${s.slice(0, 9)}: ${f}`);
    }
    break;
  }
  case "vorgabe20": {
    const t = read(join(ROOT, "docs/proposals/2026-10-06-interface-vorgabe-fenster.md"));
    const sec = t.slice(t.indexOf("## 20. Offen"));
    for (const n of [1, 10, 12]) {
      const line = sec.split(/\r?\n/).find((l) => l.startsWith(`${n}. `)) || "";
      need(/erledigt|entschieden|→/.test(line), `§20 Punkt ${n} nicht nachgeführt`);
    }
    break;
  }
  case "nachtbericht": {
    const t = read(join(ROOT, "docs/analysis/2026-10-08-interface-nachtbericht.md"));
    need(t.split(/\r?\n/).length >= 40, "Nachtbericht fehlt oder kürzer als 40 Zeilen");
    for (const h of ["## Ergebnis", "## Rulings", "## Offen", "## Morgen zuerst"]) need(t.includes(h), `Nachtbericht ohne Abschnitt ${h}`);
    break;
  }
  case "memory": {
    const t = read("C:/Users/s7eve/.claude/projects/G--Game/memory/interface-brainstorm.md");
    need(/Tasks? 4[–-]6 DONE|Paket 13 (COMPLETE|DONE)/i.test(t), "Memory ohne Abschluss-Vermerk für Tasks 4–6");
    break;
  }
  default:
    console.log(`GATE FAIL ${gate}: unbekanntes Gate`);
    process.exit(1);
}

if (fails.length) {
  console.log(`GATE FAIL ${gate}: ${fails.join(" | ")}`);
  process.exit(1);
}
console.log(`GATE OK ${gate}`);
