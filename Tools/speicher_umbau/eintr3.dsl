(fn Eintragen (PlayerUID CharacterId SaveNr PlayerData)
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
    (:then
      (if (not (Class|BPAshGameInstance|GetAshCharakterDateiAn :self gi))
        (return true))
      (Variables|Default|SetDoppelt false)
      (bind tm (Variables|Default|GetUidZuChar))
      (bind alle (Actor|GetAllActorsOfClass :ActorClass "/Script/Engine.PlayerController"))
      (for pc alle
        (bind pcc (Utilities|Casting|CastToPlayerController :Object pc)
          (:then
            (bind u2 (Class|BFLOnlineSystem|GetPlayerUniqueID :Controller pcc))
            (if (Utilities|String|NotEqualExactly(String) u2 PlayerUID)
              (bind (v2 f2) (Utilities|Map|Find :TargetMap tm :Key u2))
              (if f2
                (if (Utilities|String|EqualExactly(String) v2 CharacterId)
                  (Variables|Default|SetDoppelt true)))))
          (:CastFailed)))
      (if (Variables|Default|GetDoppelt)
        (Development|PrintString :InString "Eintragen: Charakter schon in dieser Welt")
        (return false))
      (bind (gef aus) (CallFunction|Einparken :self self :PlayerUID PlayerUID :CharacterId CharacterId))
      (bind tm2 (Variables|Default|GetUidZuChar))
      (Utilities|Map|Add tm2 PlayerUID CharacterId)
      (Variables|Default|SetUidZuChar tm2)
      (bind gm2 (Class|BPAshGameInstance|GetUidZuChar :self gi))
      (Utilities|Map|Add gm2 PlayerUID CharacterId)
      (Class|BPAshGameInstance|SetUidZuChar :self gi :UidZuChar gm2)
      (Development|PrintString :InString "Eintragen: eingeparkt")
      (if (not gef)
        (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode))
          (:then
            (Class|SurvivalGamemode|BPIServerSaveSystemSetPlayerSave gm PlayerUID PlayerData)
            (return true))
          (:CastFailed
            (return true))))
      (return true))
    (:CastFailed
      (return true))))
