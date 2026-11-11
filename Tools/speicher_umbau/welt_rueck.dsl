(fn WeltRueck (Welt Suffix)
  (bind sbk (Utilities|Casting|CastToSAV_ServerData :Object (SaveGame|LoadGameFromSlot :SlotName (Utilities|String|Append (Utilities|String|Append Welt "_") Suffix)))
    (:then
      (if (SaveGame|DoesSaveGameExist :SlotName Welt)
        (bind cur (Utilities|Casting|CastToSAV_ServerData :Object (SaveGame|LoadGameFromSlot :SlotName Welt))
          (:then
            (Class|SAVServerData|SetAshSicherungen :self sbk :AshSicherungen (Class|SAVServerData|GetAshSicherungen :self cur))
            (Class|SAVServerData|SetAshSicherungNext :self sbk :AshSicherungNext (Class|SAVServerData|GetAshSicherungNext :self cur))
            (Class|SAVServerData|SetAshSicherungNZ :self sbk :AshSicherungNZ (Class|SAVServerData|GetAshSicherungNZ :self cur))
            (SaveGame|SaveGameToSlot :SaveGameObject sbk :SlotName Welt)
            (return))
          (:CastFailed
            (SaveGame|SaveGameToSlot :SaveGameObject sbk :SlotName Welt)
            (return)))
        (else
          (SaveGame|SaveGameToSlot :SaveGameObject sbk :SlotName Welt)
          (return))))
    (:CastFailed
      (return))))
