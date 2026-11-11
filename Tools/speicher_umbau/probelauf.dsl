(fn ProbeLauf ()
  (bind spiel (SaveGame|LoadGamefromSlot :SlotName "DefaultServerSave" :UserIndex 0))
  (bind sav (Utilities|Casting|CastToSAV_ServerData :Object spiel)
    (:then
      (bind spielerStand (Class|SAVServerData|GetPlayersSave :self sav))
      (bind (wert gefunden) (Utilities|Map|Find :TargetMap spielerStand :Key "demo"))
      (CallFunction|SERVERProbe :self self :Id "probe-gast" :Daten wert)
      (Development|PrintString :InString "Probe: SERVERProbe gesendet"))
    (:CastFailed
      (Development|PrintString :InString "Probe: Laden fehlgeschlagen"))))
