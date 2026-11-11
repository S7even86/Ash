(fn CharakterNeu (Name)
  (bind obj (SaveGame|CreateSaveGameObject :SaveGameClass "/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C"))
  (bind chr (Utilities|Casting|CastToSAV_AshCharacter :Object obj)
    (:then
      (Class|SAVAshCharacter|SetCharacterId :self chr :CharacterId (Utilities|Text|ToText (Guid|ToString(Guid) (Guid|NewGuid))))
      (Class|SAVAshCharacter|SetCharacterName :self chr :CharacterName Name)
      (Class|SAVAshCharacter|SetSaveNr :self chr :SaveNr 0)
      (SaveGame|SaveGametoSlot :SaveGameObject chr :SlotName (Utilities|String|Append "CHAR_" (Utilities|String|ToString(Text) (Class|SAVAshCharacter|GetCharacterId :self chr))) :UserIndex 0)
      (CallFunction|CharakterEintragen :self self :CharacterId (Class|SAVAshCharacter|GetCharacterId :self chr) :CharacterName Name)
      (return (Class|SAVAshCharacter|GetCharacterId :self chr)))
    (:CastFailed
      (return ""))))
