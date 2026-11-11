(fn ProbeLauf ()
  (bind spiel (SaveGame|LoadGamefromSlot :SlotName "DefaultServerSave" :UserIndex 0))
  (bind sav (Utilities|Casting|CastToSAV_ServerData :Object spiel)
    (:then
      (bind spielerStand (Class|SAVServerData|GetPlayersSave :self sav))
      (bind (wert gefunden) (Utilities|Map|Find :TargetMap spielerStand :Key "demo"))
      (bind n (CallFunction|ZaehleBelegt :self self :Daten wert))
      (Development|PrintString :InString (Utilities|String|ToString(Integer) n))
      (CallFunction|SERVERProbe :self self :Id "probe-gast" :Daten wert))
    (:CastFailed
      (Development|PrintString :InString "Probe: Laden fehlgeschlagen"))))
