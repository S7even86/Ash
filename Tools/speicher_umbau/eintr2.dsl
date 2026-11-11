(fn CharakterEintragen (CharacterId CharacterName)
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
    (:then
      (bind o (Class|BPAshGameInstance|BPIGameInstanceGetLocalSaveObject gi)
        (:then
          (bind m (Class|SAVOptions|GetAshCharacters :self o))
          (Utilities|Map|Add m CharacterId CharacterName)
          (Class|SAVOptions|SetAshCharacters :self o :AshCharacters m)
          (Class|SAVOptions|SetAshCurrentCharacter :self o :AshCurrentCharacter CharacterId)
          (SaveGame|SaveGametoSlot :SaveGameObject o :SlotName "SAVE_LocalData" :UserIndex 0))))
    (:CastFailed
      (Development|PrintString :InString "Charakter: Spielinstanz nicht lesbar"))))
