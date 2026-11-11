(fn OnRep_SicherungZ ()
  (bind pc (Utilities|Casting|CastToPlayerController :Object (Components|GetOwner))
    (:then
      (if (Pawn|IsLocalController pc)
        (CallFunction|SicherungSchreiben :self self :Suffix (Variables|Default|GetSicherungMarke))))
    (:CastFailed)))
