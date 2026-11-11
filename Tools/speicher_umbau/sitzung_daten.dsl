(fn SitzungDaten ()
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
    (:then
      (bind welt (Class|BPAshGameInstance|BPIGameInstanceGetServerSaveName :self gi))
      (bind sv (Utilities|Casting|CastToSAV_ServerData :Object (SaveGame|LoadGameFromSlot :SlotName welt))
        (:then
          (return (Class|SAVServerData|GetAshWerDarf :self sv) welt (Class|SAVServerData|GetAshReiseStufe :self sv)))
        (:CastFailed
          (return 1 welt 1))))
    (:CastFailed
      (return 1 "" 1))))
