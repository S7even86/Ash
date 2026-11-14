# ED60 Punkt 7: Aussehen eines Charakters mit Kleidung (Leinenhemd, Leinenhose) ueber Characters -> Appearance; Knopf Hide clothing sichtbar? Aufruf: python Tools/ed60_plan7.py, dann Tools/hm_play.sh
import json
exec(open("G:/Game/Tools/hm_plan_ed10.py", encoding="utf-8").read().split("plaene = {")[0])
VIS = {"op": "vis", "cls": PK, "name": "KnopfKleidung"}
PROBE = """
c = unreal.load_asset('/Game/Ash/UI/Lobby/WBP_AshCharacterPick').generated_class()
ws = list(unreal.WidgetLibrary.get_all_widgets_of_class(w, c, False))
print('Pick-Fenster', len(ws))
for x in ws:
    pod = x.get_editor_property('Pod')
    print('Pod', pod, 'sichtbar', x.get_visibility(), 'in_viewport', x.is_in_viewport(), 'HoseMerk', x.get_editor_property('HoseMerk'), 'KleidungAus', x.get_editor_property('KleidungAus'))
    if pod:
        for nm in ('Torso', 'Bottom', 'Feet', 'Vest'):
            try:
                m = pod.get_editor_property(nm); a = m.get_editor_property('skinned_asset') if m else None
                print(nm, m.get_name() if m else None, a.get_name() if a else None)
            except Exception as e:
                print(nm, 'FEHLER', str(e)[:80])
"""
P = {"op": "py", "code": PROBE}
p = {"ruestung": RU, "vorher": VOR, "bps": BPS, "karte_dirty_ok": True,
     "schritte": start + chars + [w(1), P, w(3), P, VIS, shot("ed60_p7_aussehen"), seite(PK, "FensterVerwerfen"), w(3), {"op": "schalter", "v": False}, {"op": "ende"}]}
json.dump(p, open(f"{QA}/plan.json", "w"), ensure_ascii=False)
print("plan ok")
