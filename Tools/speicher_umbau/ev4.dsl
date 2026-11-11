(event EventBeginPlay
  (Development|PrintString :InString "Probe: BeginPlay")
  (Utilities|FlowControl|Delay 3.0)
  (CallFunction|ProbeLauf))

(event Custom|SERVERProbe (Id Daten)
  (bind n (CallFunction|ZaehleBelegt :self self :Daten Daten))
  (Development|PrintString :InString (Utilities|String|ToString(Integer) n))
  (Variables|Default|SetProbeStand Daten))

(event EventTick (DeltaSeconds))
