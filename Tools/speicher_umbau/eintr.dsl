(fn CharakterEintragen (CharacterId CharacterName)
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "SAVE_LocalData" :UserIndex 0))
  (bind opt (Utilities|Casting|CastToSAV_Options :Object lok)
    (:then
      (bind m (Class|SAVOptions|GetAshCharacters :self opt))
      (Utilities|Map|Add m CharacterId CharacterName)
      (Class|SAVOptions|SetAshCharacters :self opt :AshCharacters m)
      (Class|SAVOptions|SetAshCurrentCharacter :self opt :AshCurrentCharacter CharacterId)
      (SaveGame|SaveGametoSlot :SaveGameObject opt :SlotName "SAVE_LocalData" :UserIndex 0))
    (:CastFailed
      (Development|PrintString :InString "Charakter: Optionen nicht lesbar"))))
