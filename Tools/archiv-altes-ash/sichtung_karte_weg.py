"""Sichtungs-Karte: Figuren nach Namensmuster von der Karte nehmen (nur die Karte, KEINE Assets gelöscht). Muster mit Groß-/Kleinschreibung (11.10.: „gUn“ in LevitatinGUNconscious).
Aufruf: ue_remote.py "G:/Game/Tools/sichtung_karte_weg.py <regex> <grund>" --project AshLager"""
import json
import re
import sys
import unreal

TAG = "ASH-KARTE"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Simulieren läuft – erst beenden (Esc)")
rx, grund = re.compile(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "weg"
f = unreal.Paths.project_saved_dir() + "sichtung_karte.json"
d = json.load(open(f, encoding="utf-8"))
if sys.argv[1] == "doppelte":
    # gleiche Animation als Variante (Wurzelbewegung _RM/_Root, auf der Stelle _IPC/_IP, _Loop) neben der normalen im selben Paket
    # (GASP ausgenommen: Datenbank) -> Variante raus, normale bleibt
    VAR = re.compile(r"(_RM(?=[A-Z_])|_Root|_IPC|_IP|_IP$|_Loop)")
    names = {(v["paket"], v["name"]) for v in d["index"].values()}
    hit = set()
    for k, v in d["index"].items():
        if v["paket"] == "GASP" or not VAR.search(v["name"]):
            continue
        base = re.sub(r"_RM(?=[A-Z_])", "", v["name"])
        base = re.sub(r"(_Root|_IPC|_IP|_Loop)(?=_|$)", "", base)
        if base != v["name"] and (v["paket"], base) in names:
            hit.add(int(k))
else:
    hit = {int(k) for k, v in d["index"].items() if rx.search(v["name"])}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = 0
for a in eas.get_all_level_actors():
    m = re.match(r"Karte_(\d{4})", a.get_actor_label())
    if m and int(m.group(1)) in hit:
        eas.destroy_actor(a)
        n += 1
for k in list(d["index"]):
    if int(k) in hit:
        d.setdefault("entfernt", {})[k] = {**d["index"].pop(k), "grund": grund}
json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False)
unreal.EditorLoadingAndSavingUtils.save_current_level()
print(f"{TAG} {len(hit)} Figuren entfernt ({n} Objekte inkl. Schilder), Grund: {grund}; Beispiele: {sorted(v['name'] for v in d['entfernt'].values() if v['grund'] == grund)[:12]}")

# Liste fortschreiben (S7even 11.10.: „Führe eine Liste, welche du rausgelöscht hast“) – nur Karte, Dateien bleiben im Lager
lines = ["# Sichtungs-Karte: entfernte Animationen", "",
         "Von der Lager-Karte `/Game/Sichtung/L_Sichtung_Alle` genommen. **Die Dateien selbst liegen weiter im Lager**; gelöscht wird",
         "nur mit S7evens ausdrücklichem Ja. Erzeugt von `Tools/sichtung_karte_weg.py` aus `AshLager/Saved/sichtung_karte.json`.", ""]
by = {}
for k, v in sorted(d.get("entfernt", {}).items(), key=lambda kv: int(kv[0])):
    by.setdefault(v["grund"], []).append((k, v))
for g, rows in by.items():
    lines += [f"## {g} ({len(rows)})", "", "| Nr. | Paket | Pose | Animation | Pfad |", "|---|---|---|---|---|"]
    lines += [f"| {k} | {v['paket']} | {v['pose']} | {v['name']} | `{v['pfad']}` |" for k, v in rows]
    lines.append("")
open("G:/Game/docs/reference/animations-sichtung-entfernt.md", "w", encoding="utf-8").write("\n".join(lines))
print(f"{TAG} Liste: docs/reference/animations-sichtung-entfernt.md ({sum(len(r) for r in by.values())} Einträge)")
