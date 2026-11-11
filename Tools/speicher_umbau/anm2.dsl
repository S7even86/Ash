(fn CharakterMelden (CharacterId)
  (bind ob (SaveGame|LoadGamefromSlot :SlotName (CallFunction|CharakterPlatzName :self self :CharacterId CharacterId) :UserIndex 0))
  (bind chr (Utilities|Casting|CastToSAV_AshCharacter :Object ob)
    (:then
      (CallFunction|SERVERCharakterMelden :self self :CharacterId (Class|SAVAshCharacter|GetCharacterId :self chr) :CharacterName (Class|SAVAshCharacter|GetCharacterName :self chr) :SaveNr (Class|SAVAshCharacter|GetSaveNr :self chr) :PlayerData (Class|SAVAshCharacter|GetPlayerData :self chr))
      (return))
    (:CastFailed
      (Development|PrintString :InString "Character file could not be read. It was left untouched.")
      (return))))
