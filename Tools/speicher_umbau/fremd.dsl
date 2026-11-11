(fn FremdBelegt (PlayerUID CharacterId)
  (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode))
    (:then
      (bind sv (Class|SurvivalGamemode|BPIServerSaveSystemGetServerSave :self gm))
      (bind uidmap (Class|SAVServerData|GetAshUidZuChar :self sv))
      (bind (cur gefunden) (Utilities|Map|Find :TargetMap uidmap :Key PlayerUID))
      (if gefunden
        (return (Utilities|String|NotEqualExactly(String) cur CharacterId)))
      (return false))
    (:CastFailed
      (return false))))
