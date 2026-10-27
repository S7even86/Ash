# Streicht oder ersetzt einzelne Gegenstände in Listen-Spalten von ESRPG-Tabellen (Beute LootItems, Handel TradeItems,
# Rezept RequiredItems/ResultItems) – alles andere bleibt, auch die übrigen Einträge derselben Liste.
# 27.10. Essen-Umzug Aufgabe 4: Aufträge in Tools/ash_tables/ash_essen_streichen.csv (table,row,column,item,ersatz,grund);
# leeres „ersatz“ = Eintrag streichen, sonst nur den Gegenstand im Eintrag tauschen (Menge, Chance bleiben).
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/ash_tables/apply_streichen.py [auftraege.csv] [--dry]"
# Je Tabelle Sicherung backup/<Tabelle>_Streichen_<Zeit>.csv; Table.commit prüft, dass alle übrigen Zeilen gleich bleiben.
import collections
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_streichen: Play läuft")
dry = "--dry" in sys.argv
datei = next((a for a in sys.argv[1:] if not a.startswith("--")), "ash_essen_streichen.csv")


def eintraege(zelle):
    """Oberste Einträge einer exportierten Liste "((…),(…))" – Klammern in Anführungszeichen zählen nicht"""
    if not zelle:
        return []
    inner, out, tiefe, start, quote = zelle[1:-1], [], 0, 0, False
    for i, c in enumerate(inner):
        if c == '"':
            quote = not quote
        elif not quote:
            tiefe += c == "("
            tiefe -= c == ")"
            if c == "," and tiefe == 0:
                out.append(inner[start:i])
                start = i + 1
    out.append(inner[start:])
    return out


auftraege = collections.defaultdict(list)
for a in read_source(datei):
    auftraege[a["table"]].append(a)
stamp = time.strftime("%Y%m%d_%H%M%S")
for name, liste in auftraege.items():
    t = Table(name)
    for a in liste:
        if a["row"] not in t.rows:
            raise RuntimeError(f"ASH apply_streichen: {name}/{a['row']} fehlt")
        row = dict(t.rows[a["row"]])
        marke = f'RowName="{a["item"]}"'
        alt = eintraege(row[a["column"]])
        treffer = [e for e in alt if marke in e]
        if not treffer:
            print(f"ASH apply_streichen {name}/{a['row']}: {a['item']} schon weg")
            continue
        if a["ersatz"]:
            neu = [e.replace(marke, f'RowName="{a["ersatz"]}"') for e in alt]
        else:
            neu = [e for e in alt if marke not in e]
        row[a["column"]] = "(" + ",".join(neu) + ")" if neu else ""
        print(f"ASH apply_streichen {name}/{a['row']}.{a['column']}: {a['item']} " +
              (f"-> {a['ersatz']}" if a["ersatz"] else f"gestrichen ({len(treffer)}x)") + f", {len(alt)} -> {len(neu)} Einträge")
        t.upsert(a["row"], row)
    if dry or not t.touched:
        continue
    os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
    path = os.path.join(HERE, "backup", f"{name}_Streichen_{stamp}.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=t.header, lineterminator="\n")
        w.writeheader()
        w.writerows([t.before[k] for k in sorted(t.touched)])
    print(f"ASH Sicherung {path}")
    t.commit()
if dry:
    print("ASH apply_streichen --dry: nichts eingespielt")
