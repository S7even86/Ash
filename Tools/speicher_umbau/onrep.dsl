(fn OnRep_ProbeStand ()
  (bind n (CallFunction|ZaehleBelegt :self self :Daten (Variables|Default|GetProbeStand)))
  (Development|PrintString :InString (Utilities|String|ToString(Integer) n)))
