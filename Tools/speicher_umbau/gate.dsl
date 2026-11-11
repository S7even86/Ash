(fn GateOffen ()
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
    (:then
      (if (not (Class|BPAshGameInstance|GetAshCharakterDateiAn :self gi))
        (return true))
      (if (Variables|Default|GetEingetragen)
        (return true))
      (bind n (+ (Variables|Default|GetWarteZaehler) 1))
      (Variables|Default|SetWarteZaehler n)
      (if (>= n 100)
        (Development|PrintString :InString "Eintragen: Zeit abgelaufen, Spieler wird getrennt")
        (bind pc (Utilities|Casting|CastToBP_PlayerController :Object (Components|GetOwner))
          (:then
            (Class|BPIPlayerController|BPIPlayerControllerDisconnect pc)
            (return true))
          (:CastFailed
            (return true))))
      (return false))
    (:CastFailed
      (return true))))
