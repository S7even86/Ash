"""Sichtungs-Karten im Lager kontrollieren und (optional) inhaltlich Doppelte herunternehmen – ohne neue Nummern.
Prüft je Karte: jede Nummer aus dem Index hat genau eine Figur mit Modell, richtiger Animation und Schild; keine fremden oder
doppelten Nummern; keine zwei Figuren am selben Platz.
Aufruf (Lager-Editor offen, kein Simulieren): ue_remote.py "G:/Game/Tools/sichtung_karten_pruefen.py [entfernen] [paket=<Name> …]" --project AshLager
  entfernen = Figuren aus "doppelt_inhalt" (sichtung_doppelte.py) von den Karten nehmen, Liste docs/reference/animations-sichtung-entfernt.md neu"""
import collections
import json
import re
import sys
import unreal

TAG = "ASH-KARTENCHECK"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Simulieren läuft – erst beenden (Esc)")
REMOVE = len(sys.argv) > 1 and sys.argv[1] == "entfernen"
f = unreal.Paths.project_saved_dir() + "sichtung_karte.json"
d = json.load(open(f, encoding="utf-8"))
dup = dict(d.get("doppelt_inhalt", {})) if REMOVE else {}
# ganze Pakete herunternehmen: weitere Argumente „paket=<Name>“ (S7even 11.10.: „Motifect Magic kann weg“)
WEG_PAKETE = [x.split("=", 1)[1].replace("_", " ") for x in sys.argv[2:] if x.startswith("paket=")]   # Leerzeichen als _ übergeben
GRUND = {}
for k, v in d["index"].items():
    if v["paket"] in WEG_PAKETE:
        dup[k] = None
        GRUND[k] = "Paket weg (S7even)"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
by_map = collections.defaultdict(dict)
for k, v in d["index"].items():
    by_map[v["karte"]][int(k)] = v
fehler, removed_n = [], 0
for mapname in sorted(by_map):
    les.load_level("/Game/Sichtung/" + mapname)
    figs, signs, spots = collections.defaultdict(list), set(), collections.Counter()
    for a in eas.get_all_level_actors():
        m = re.match(r"Karte_(\d{4})(_Schild)?$", a.get_actor_label())
        if not m:
            continue
        nr = int(m.group(1))
        if m.group(2):
            signs.add(nr)
            if str(nr) in dup:
                eas.destroy_actor(a)
            continue
        if str(nr) in dup:
            eas.destroy_actor(a)
            removed_n += 1
            continue
        figs[nr].append(a)
        l = a.get_actor_location()
        spots[(round(l.x), round(l.y))] += 1
    want = {n for n in by_map[mapname] if str(n) not in dup}
    for n in sorted(want):
        acts = figs.get(n, [])
        if len(acts) != 1:
            fehler.append(f"{mapname}: Nr. {n} hat {len(acts)} Figuren")
            continue
        c = acts[0].skeletal_mesh_component
        anim = c.get_editor_property("animation_data").get_editor_property("anim_to_play")
        if not c.get_skinned_asset():
            fehler.append(f"{mapname}: Nr. {n} ohne Modell")
        if not anim or anim.get_path_name().split(".")[0] != by_map[mapname][n]["pfad"]:
            fehler.append(f"{mapname}: Nr. {n} falsche/fehlende Animation")
        if n not in signs:
            fehler.append(f"{mapname}: Nr. {n} ohne Schild")
    extra = sorted(set(figs) - want)
    if extra:
        fehler.append(f"{mapname}: {len(extra)} Figuren ohne Index-Eintrag, z. B. {extra[:5]}")
    doppelt_platz = [p for p, c in spots.items() if c > 1]
    if doppelt_platz:
        fehler.append(f"{mapname}: {len(doppelt_platz)} Plätze mit mehreren Figuren")
    if REMOVE:
        unreal.EditorLoadingAndSavingUtils.save_current_level()
    unreal.log_warning(f"{TAG} {mapname}: {len(want)} Soll, {sum(1 for n in want if len(figs.get(n, [])) == 1)} da")
    unreal.SystemLibrary.collect_garbage()

if REMOVE and dup:
    for k, orig in dup.items():
        if k in d["index"]:
            v = d["index"].pop(k)
            d.setdefault("entfernt", {})[k] = {**v, "grund": GRUND.get(k, "Doppelte (gleicher Inhalt)"), "original": orig}
    d["doppelt_inhalt"] = {}
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    lines = ["# Sichtungs-Karten: entfernte Animationen", "",
             "Nicht auf den Sichtungs-Karten `/Game/Sichtung/L_Sichtung_1…4`. **Die Dateien selbst liegen weiter im Lager**; gelöscht",
             "wird nur mit S7evens ausdrücklichem Ja. Erzeugt von `Tools/sichtung_karte.py` (Filter beim Aufbau) und",
             "`Tools/sichtung_karten_pruefen.py entfernen` (inhaltlich gleiche Animationen im selben Paket, Fingerabdruck `sichtung_doppelte.py`).", ""]
    groups = collections.defaultdict(list)
    for k, v in d["entfernt"].items():
        groups[v["grund"]].append((k, v))
    for g in ("Paket weg (S7even)", "Schusswaffen", "Doppelte", "Doppelte (gleicher Inhalt)"):
        rows = sorted(groups.get(g, []), key=lambda kv: (kv[1]["paket"], kv[1]["name"]))
        if not rows:
            continue
        if g == "Doppelte (gleicher Inhalt)":
            lines += [f"## {g} ({len(rows)})", "", "| Nr. | Paket | Animation | gleich wie (bleibt) | Pfad |", "|---|---|---|---|---|"]
            lines += [f"| {k} | {v['paket']} | {v['name']} | {v['original']} {d['index'].get(str(v['original']), {}).get('name', '')} | `{v['pfad']}` |" for k, v in rows]
        else:
            lines += [f"## {g} ({len(rows)})", "", "| Paket | Pose | Animation | Pfad |", "|---|---|---|---|"]
            lines += [f"| {v['paket']} | {v['pose']} | {v['name']} | `{v['pfad']}` |" for k, v in rows]
        lines.append("")
    open("G:/Game/docs/reference/animations-sichtung-entfernt.md", "w", encoding="utf-8").write("\n".join(lines))
print(f"{TAG} {'entfernt ' + str(removed_n) + ', ' if REMOVE else ''}Fehler {len(fehler)}")
for e in fehler[:30]:
    print(f"{TAG}  {e}")
