(fn NummernErhoehen ()
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
    (:then
      (if (not (Class|BPAshGameInstance|GetAshCharakterDateiAn :self gi))
        (return))
      (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode))
        (:then
          (bind sv (Class|SurvivalGamemode|BPIServerSaveSystemGetServerSave :self gm))
          (bind tm (Variables|Default|GetUidZuChar))
          (bind alle (Actor|GetAllActorsOfClass :ActorClass "/Script/Engine.PlayerController"))
          (for pc alle
            (bind pcc (Utilities|Casting|CastToPlayerController :Object pc)
              (:then
                (bind uid (Class|BFLOnlineSystem|GetPlayerUniqueID :Controller pcc))
                (bind (cid f) (Utilities|Map|Find :TargetMap tm :Key uid))
                (if f
                  (bind nm (Class|SAVServerData|GetAshCharSaveNr :self sv))
                  (bind (n nf) (Utilities|Map|Find :TargetMap nm :Key cid))
                  (Utilities|Map|Add nm cid (+ n 1))
                  (Class|SAVServerData|SetAshCharSaveNr :self sv :AshCharSaveNr nm)))
              (:CastFailed)))
          (return))
        (:CastFailed
          (return))))
    (:CastFailed
      (return))))
