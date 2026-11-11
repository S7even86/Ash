(fn CharakterNeu (Name)
  (bind idText (CallFunction|CharakterIdNeu :self self))
  (bind obj (SaveGame|CreateSaveGameObject :SaveGameClass "/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C"))
  (bind chr (Utilities|Casting|CastToSAV_AshCharacter :Object obj)
    (:then
      (Class|SAVAshCharacter|SetCharacterId :self chr :CharacterId idText)
      (Class|SAVAshCharacter|SetCharacterName :self chr :CharacterName Name)
      (Class|SAVAshCharacter|SetSaveNr :self chr :SaveNr 0)
      (SaveGame|SaveGametoSlot :SaveGameObject chr :SlotName (Utilities|String|Append "CHAR_" (Utilities|String|ToString(Text) idText)) :UserIndex 0)
      (CallFunction|CharakterEintragen :self self :CharacterId idText :CharacterName Name)
      (return idText))
    (:CastFailed
      (return ""))))
