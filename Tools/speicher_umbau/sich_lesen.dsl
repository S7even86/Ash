(fn SicherungenLesen (Welt)
  (bind bk (SaveGame|LoadGameFromSlot :SlotName Welt))
  (bind sv (Utilities|Casting|CastToSAV_ServerData :Object bk)
    (:then
      (bind vals (Utilities|Map|Values :TargetMap (Class|SAVServerData|GetAshSicherungen :self sv)))
      (return vals))
    (:CastFailed
      (bind leer (Utilities|Array|MakeArray))
      (return leer))))
