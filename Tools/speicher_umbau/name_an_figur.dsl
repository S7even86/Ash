(fn NameAnFigur ()
  (Variables|Default|SetNameVersuche :NameVersuche (+ (Variables|Default|GetNameVersuche) 1))
  (bind pc (Utilities|Casting|CastToPlayerController :Object (Components|GetOwner))
    (:then
      (bind comp (Actor|GetComponentbyClass :self (Pawn|GetControlledPawn :self pc) :ComponentClass "/Game/Ash/Characters/Player/Figur/AC_AshFigur.AC_AshFigur_C"))
      (bind fig (Utilities|Casting|CastToAC_AshFigur :Object comp)
        (:then
          (Class|ACAshFigur|SetCharakterName :self fig :CharakterName (Variables|Default|GetNameWert))
          (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "NameAnFigur"))
        (:CastFailed
          (if (> (Variables|Default|GetNameVersuche) 60)
            (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "NameAnFigur")))))
    (:CastFailed)))
