(fn PauseUmschalten (Offen)
  (if Offen
    (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode))
      (:then
        (if (Class|SurvivalGamemode|PauseErlaubt :self gm)
          (bind p (Game|SetGamePaused :bPaused true))))
      (:CastFailed))
    (else
      (bind q (Game|SetGamePaused :bPaused false)))))
