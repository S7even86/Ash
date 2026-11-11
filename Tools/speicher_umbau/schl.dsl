(fn Schluessel (PlayerUID)
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
    (:then
      (if (not (Class|BPAshGameInstance|GetAshCharakterDateiAn :self gi))
        (return PlayerUID))
      (bind m (Class|BPAshGameInstance|GetUidZuChar :self gi))
      (bind (wert gefunden) (Utilities|Map|Find :TargetMap m :Key PlayerUID))
      (return (select gefunden wert PlayerUID)))
    (:CastFailed
      (return PlayerUID))))
