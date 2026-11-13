# ed40: hm_pruefung.py mit dem Log des zweiten Editors (Ash_2.log statt Ash.log; hm_play.sh nimmt schon das neueste Log). Aufruf: ed40_pruefung.py <fall>
import sys
src = open("G:/Game/Tools/hm_pruefung.py", encoding="utf-8").read().replace("Logs/Ash.log", "Logs/Ash_2.log")
exec(compile(src, "hm_pruefung.py", "exec"))
