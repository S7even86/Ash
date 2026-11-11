(event EventBeginPlay
  (Development|PrintString :InString "Probe: BeginPlay")
  (Utilities|FlowControl|Delay 3.0)
  (CallFunction|ProbeLauf))

(event Custom|SERVERProbe (Id Daten)
  (bind inv (Utilities|Struct|BreakSPlayerSave Daten))
  (bind anzahl (Utilities|Array|Length inv))
  (Development|PrintString :InString (Utilities|String|ToString(Integer) anzahl)))

(event EventTick (DeltaSeconds))
