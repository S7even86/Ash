(fn Einparken (PlayerUID CharacterId)
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
    (:then
      (bind welt (Class|BPAshGameInstance|BPIGameInstanceGetServerSaveName :self gi))
      (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode))
        (:then
          (bind sv (Class|SurvivalGamemode|BPIServerSaveSystemGetServerSave :self gm))
          (bind uidmap (Class|SAVServerData|GetAshUidZuChar :self sv))
          (bind (cur gefunden) (Utilities|Map|Find :TargetMap uidmap :Key PlayerUID))
          (return gefunden))
        (:CastFailed
          (return false))))
    (:CastFailed
      (return false))))
