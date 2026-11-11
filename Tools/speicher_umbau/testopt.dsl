(fn TestOptionenSetzen (CharacterId)
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "SAVE_LocalData" :UserIndex 0))
  (bind opt (Utilities|Casting|CastToSAV_Options :Object lok)
    (:then
      (Class|SAVOptions|SetAshCurrentCharacter :self opt :AshCurrentCharacter CharacterId)
      (SaveGame|SaveGametoSlot :SaveGameObject opt :SlotName "SAVE_LocalData" :UserIndex 0))
    (:CastFailed)))
