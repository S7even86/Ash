(fn AlleZurueckschicken ()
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
                  (bind pl (Class|SAVServerData|GetPlayersSave :self sv))
                  (bind (eint hat) (Utilities|Map|Find :TargetMap pl :Key uid))
                  (if hat
                    (bind nm (Class|SAVServerData|GetAshCharSaveNr :self sv))
                    (bind (n nf) (Utilities|Map|Find :TargetMap nm :Key cid))
                    (bind comp (Actor|GetComponentbyClass :self pcc :ComponentClass "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
                    (bind ac (Utilities|Casting|CastToAC_AshCharakterClient :Object comp)
                      (:then
                        (Class|ACAshCharakterClient|StandSetzen :self ac :PlayerData eint :Nr n)
                        (Development|PrintString :InString (Utilities|String|Append (Utilities|String|Append "Rueckweg: geschickt an " uid) (Utilities|String|Append " Nr " (Utilities|String|ToString(Integer) n)))))
                      (:CastFailed)))))
              (:CastFailed)))
          (return))
        (:CastFailed
          (return))))
    (:CastFailed
      (return))))
