(fn OnRep_StandNr ()
  (bind pc (Utilities|Casting|CastToPlayerController :Object (Components|GetOwner))
    (:then
      (if (Pawn|IsLocalController pc)
        (CallFunction|CharakterSchreiben :self self :PlayerData (Variables|Default|GetStandVomHost) :SaveNr (Variables|Default|GetStandNr))
        (Development|PrintString :InString (Utilities|String|Append "Rueckweg: Datei geschrieben, Nr " (Utilities|String|ToString(Integer) (Variables|Default|GetStandNr))))))
    (:CastFailed)))
