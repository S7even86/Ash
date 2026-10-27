# Setzt in DT_Items nur das Verderben ausgewählter Zeilen (CanDecay, DecayTime, DecayItem); alle anderen Spalten und Zeilen bleiben.
# 27.10. Essen-Umzug Aufgabe 3 (S7even: „Fisch verdirbt zu verdorbenem Fleisch 752“): ESRPG lässt Fisch nach 300 s ersatzlos verschwinden.
# Aufruf im laufenden Editor: ue_remote.py "G:/Game/Tools/ash_tables/apply_verderben.py Zeile1,Zeile2 Ziel [Sekunden] [--dry]"
# Ohne Sekunden bleibt DecayTime wie live. Vorher Sicherung backup/DT_Items_Verderben_<Zeit>.csv.
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_verderben: Play läuft")
args = [a for a in sys.argv[1:] if not a.startswith("--")]
dry = "--dry" in sys.argv
zeilen, ziel = args[0].split(","), args[1]
sekunden = args[2] if len(args) > 2 else None
items = Table("DT_Items")
fehlt = [z for z in zeilen + [ziel] if z not in items.before]
if fehlt:
    raise RuntimeError(f"ASH apply_verderben: Zeilen fehlen {fehlt}")
geaendert = []
for z in zeilen:
    row = dict(items.rows[z])
    row["CanDecay"] = "True"
    row["DecayItem"] = handle(ITEMS_REF, ziel)
    if sekunden:
        row["DecayTime"] = f"{float(sekunden):.6f}"
    diff = [k for k in ("CanDecay", "DecayTime", "DecayItem") if row[k] != items.before[z][k]]
    print(f"ASH apply_verderben {z}: {diff or 'unverändert'}  " + "  ".join(f"{k}: {items.before[z][k][-40:]} -> {row[k][-40:]}" for k in diff))
    if diff:
        geaendert.append(z)
        items.upsert(z, row)
if dry or not geaendert:
    print(f"ASH apply_verderben: {len(geaendert)} zu ändern, nichts eingespielt")
    raise SystemExit(0)
os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
path = os.path.join(HERE, "backup", f"DT_Items_Verderben_{time.strftime('%Y%m%d_%H%M%S')}.csv")
with open(path, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=items.header, lineterminator="\n")
    w.writeheader()
    w.writerows([items.before[z] for z in geaendert])
print(f"ASH Sicherung {path}")
items.commit()
