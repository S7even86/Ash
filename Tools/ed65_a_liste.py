# ed65 Befund 6: Hilfsfunktionen in BFL_AshMenuDaten: Listen "2 Stone Pickaxe, 1 Hatchet" zusammenzaehlen, hoechstens Max Arten + "and N more".
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten")
g0 = bt_dsl.graphs(bp).get("Zusammen")
if g0 is not None:
    for k in BT.find_nodes(g0, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name():
            BT.delete_node(k)
BT.compile_blueprint(bp)
P = 'Utilities|Array|Get(acopy)'
PA = lambda v: '(Utilities|String|ParseIntoArray %s ", " true)' % v
F = {}
F["ZahlE"] = ((("E", "string", "in"), ("N", "int", "out")), '''(fn ZahlE (E)
  (if (Utilities|String|IsEmpty E)
    (return 1)
    (else
      (bind _n (Utilities|String|StringToInteger (Utilities|Array|Get(acopy) (Utilities|String|ParseIntoArray E " " true) 0)))
      (return (select (> _n 0) _n 1)))))''', ("StringToInteger",))
F["PrefixE"] = ((("E", "string", "in"), ("Ja", "bool", "out")), '''(fn PrefixE (E)
  (if (Utilities|String|IsEmpty E)
    (return false)
    (else
      (bind _n (Utilities|String|StringToInteger (Utilities|Array|Get(acopy) (Utilities|String|ParseIntoArray E " " true) 0)))
      (return (> _n 0)))))''', ("StringToInteger",))
F["NameE"] = ((("E", "string", "in"), ("Name", "string", "out")), '''(fn NameE (E)
  (if (Utilities|String|IsEmpty E)
    (return "")
    (else
      (bind _t (Utilities|Array|Get(acopy) (Utilities|String|ParseIntoArray E " " true) 0))
      (if (> (Utilities|String|StringToInteger _t) 0)
        (return (Utilities|String|RightChop E (+ (Utilities|String|Len _t) 1)))
        (else
          (return E))))))''', ("RightChop",))
F["ErsterE"] = ((("Liste", "string", "in"), ("I", "int", "in"), ("Ja", "bool", "out")), '''(fn ErsterE (Liste I)
  (bind _a (Utilities|String|ParseIntoArray Liste ", " true))
  (bind _n (CallFunction|NameE :E (Utilities|Array|Get(acopy) _a I)))
  (for _j (range I)
    (bind _m (CallFunction|NameE :E (Utilities|Array|Get(acopy) _a _j)))
    (if (Utilities|String|EqualExactly(String) _m _n)
      (return false)))
  (return true))''', ("NameE",))
F["SummeE"] = ((("Liste", "string", "in"), ("Name", "string", "in"), ("I", "int", "in"), ("S", "int", "out")), '''(fn SummeE (Liste Name I)
  (bind _a (Utilities|String|ParseIntoArray Liste ", " true))
  (if (>= I (Utilities|Array|Length _a))
    (return 0)
    (else
      (bind _e (Utilities|Array|Get(acopy) _a I))
      (bind _nm (CallFunction|NameE :E _e))
      (bind _z (CallFunction|ZahlE :E _e))
      (bind _rest (CallFunction|SummeE :Liste Liste :Name Name :I (+ I 1)))
      (return (+ _rest (select (Utilities|String|EqualExactly(String) _nm Name) _z 0))))))''', ("SummeE", "ZahlE"))
F["ArtenE"] = ((("Liste", "string", "in"), ("I", "int", "in"), ("N", "int", "out")), '''(fn ArtenE (Liste I)
  (bind _a (Utilities|String|ParseIntoArray Liste ", " true))
  (if (>= I (Utilities|Array|Length _a))
    (return 0)
    (else
      (bind _er (CallFunction|ErsterE :Liste Liste :I I))
      (bind _rest (CallFunction|ArtenE :Liste Liste :I (+ I 1)))
      (return (+ _rest (select _er 1 0))))))''', ("ArtenE", "ErsterE"))
F["BauE"] = ((("Liste", "string", "in"), ("I", "int", "in"), ("K", "int", "in"), ("Max", "int", "in"), ("Text", "string", "out")), '''(fn BauE (Liste I K Max)
  (bind _a (Utilities|String|ParseIntoArray Liste ", " true))
  (if (or (>= I (Utilities|Array|Length _a)) (>= K Max))
    (return "")
    (else
      (bind _e (Utilities|Array|Get(acopy) _a I))
      (if (CallFunction|ErsterE :Liste Liste :I I)
        (bind _name (CallFunction|NameE :E _e))
        (bind _sum (CallFunction|SummeE :Liste Liste :Name _name :I I))
        (bind _item (select (or (> _sum 1) (CallFunction|PrefixE :E _e)) (Utilities|String|Append (Utilities|String|ToString(Integer) _sum) (Utilities|String|Append " " _name)) _name))
        (bind _rest (CallFunction|BauE :Liste Liste :I (+ I 1) :K (+ K 1) :Max Max))
        (return (select (Utilities|String|IsEmpty _rest) _item (Utilities|String|Append _item (Utilities|String|Append ", " _rest))))
        (else
          (bind _r2 (CallFunction|BauE :Liste Liste :I (+ I 1) :K K :Max Max))
          (return _r2))))))''', ("BauE", "ErsterE", "PrefixE"))
F["Zusammen"] = ((("Liste", "string", "in"), ("Max", "int", "in"), ("Text", "string", "out")), '''(fn Zusammen (Liste Max)
  (bind _arten (CallFunction|ArtenE :Liste Liste :I 0))
  (bind _s (CallFunction|BauE :Liste Liste :I 0 :K 0 :Max Max))
  (bind _ergebnis (CallFunction|Fmt "hm.c.more" (Utilities|String|ToString(Integer) (- _arten Max))))
  (if (> _arten Max)
    (return (Utilities|String|Append _s (Utilities|String|Append " " (Utilities|String|ToString(Text) _ergebnis))))
    (else
      (return _s))))''', ("hm.c.more", "BauE"))
for n in ("ZahlE", "PrefixE", "NameE", "ErsterE", "SummeE", "ArtenE", "BauE", "Zusammen"):
    pa, code, muss = F[n]
    bt_dsl.ensure_fn(bp, n, pa)
    BT.compile_blueprint(bp)
    schreibe(bp, n, code, params=pa, muss=muss)
BT.compile_blueprint(bp)
print("OK", zaehle(bp)["Zusammen"])
