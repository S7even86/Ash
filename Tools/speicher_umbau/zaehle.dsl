(fn ZaehleBelegt (Daten)
  (Variables|Default|SetProbeZaehl 0)
  (bind inv (Utilities|Struct|BreakSPlayerSave Daten))
  (for el inv
    (if (!= (Utilities|Struct|BreakSInventoryItem el) "None")
      (Variables|Default|SetProbeZaehl (+ (Variables|Default|GetProbeZaehl) 1))))
  (return (Variables|Default|GetProbeZaehl)))
