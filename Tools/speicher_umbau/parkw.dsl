(fn ParkWrite (Welt CharacterId Daten)
  (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode))
    (:then
      (bind sv (Class|SurvivalGamemode|BPIServerSaveSystemGetServerSave :self gm))
      (bind neu (SaveGame|CreateSaveGameObject :SaveGameClass "/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C")
        (:then
          (bind pk (Utilities|Casting|CastToSAV_AshCharacter :Object neu)
            (:then
              (Class|SAVAshCharacter|SetCharacterId :self pk :CharacterId CharacterId)
              (Class|SAVAshCharacter|SetPlayerData :self pk :PlayerData Daten)
              (SaveGame|SaveGametoSlot :SaveGameObject pk :SlotName (Utilities|String|Append (Utilities|String|Append Welt "_PARK_") CharacterId) :UserIndex 0)
              (bind ids1 (Class|SAVServerData|GetAshGeparktIds :self sv))
              (Utilities|Array|AddUnique ids1 CharacterId)
              (Class|SAVServerData|SetAshGeparktIds :self sv :AshGeparktIds ids1))
            (:CastFailed
              (Development|PrintString :InString "Einparken: Park-Platz nicht anlegbar"))))))
    (:CastFailed
      (Development|PrintString :InString "Einparken: Spielmodus nicht lesbar"))))
