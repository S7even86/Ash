(fn Einparken (PlayerUID CharacterId)
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
    (:then
      (bind welt (Class|BPAshGameInstance|BPIGameInstanceGetServerSaveName :self gi))
      (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode))
        (:then
          (bind sv (Class|SurvivalGamemode|BPIServerSaveSystemGetServerSave :self gm))
          (bind uidmap (Class|SAVServerData|GetAshUidZuChar :self sv))
          (bind (cur gefunden) (Utilities|Map|Find :TargetMap uidmap :Key PlayerUID))
          (bind pl (Class|SAVServerData|GetPlayersSave :self sv))
          (bind (eint hatEint) (Utilities|Map|Find :TargetMap pl :Key PlayerUID))
          (if gefunden
            (if hatEint
              (if (Utilities|String|NotEqualExactly(String) cur CharacterId)
                (bind neu (SaveGame|CreateSaveGameObject :SaveGameClass "/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C")
                  (:then
                    (bind pk (Utilities|Casting|CastToSAV_AshCharacter :Object neu)
                      (:then
                        (Class|SAVAshCharacter|SetCharacterId :self pk :CharacterId cur)
                        (Class|SAVAshCharacter|SetPlayerData :self pk :PlayerData eint)
                        (SaveGame|SaveGametoSlot :SaveGameObject pk :SlotName (Utilities|String|Append (Utilities|String|Append welt "_PARK_") cur) :UserIndex 0)
                        (bind ids1 (Class|SAVServerData|GetAshGeparktIds :self sv))
                        (Utilities|Array|AddUnique ids1 cur)
                        (Class|SAVServerData|SetAshGeparktIds :self sv :AshGeparktIds ids1))
                      (:CastFailed
                        (Development|PrintString :InString "Einparken: Park-Platz nicht anlegbar")))))))
          (bind um (Class|SAVServerData|GetAshUidZuChar :self sv))
          (Utilities|Map|Add um PlayerUID CharacterId)
          (Class|SAVServerData|SetAshUidZuChar :self sv :AshUidZuChar um)
          (bind pkl (SaveGame|LoadGamefromSlot :SlotName (Utilities|String|Append (Utilities|String|Append welt "_PARK_") CharacterId) :UserIndex 0)
            (bind pchr (Utilities|Casting|CastToSAV_AshCharacter :Object pkl)
              (:then
                (bind ids2 (Class|SAVServerData|GetAshGeparktIds :self sv))
                (Utilities|Array|RemoveItem ids2 CharacterId)
                (Class|SAVServerData|SetAshGeparktIds :self sv :AshGeparktIds ids2)
                (return true (Class|SAVAshCharacter|GetPlayerData :self pchr)))
              (:CastFailed
                (if hatEint
                  (return true eint)
                  (return false eint))))))
        (:CastFailed
          (return false eint)))
    (:CastFailed
      (return false eint))))
