(fn CharakterAnmelden ()
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance))
    (:then
      (if (not (Class|BPAshGameInstance|GetAshCharakterDateiAn :self gi))
        (return))
      (bind pc (Utilities|Casting|CastToPlayerController :Object (Components|GetOwner))
        (:then
          (if (not (Pawn|IsLocalController pc))
            (return))
          (bind lok (SaveGame|LoadGamefromSlot :SlotName "SAVE_LocalData" :UserIndex 0))
          (bind opt (Utilities|Casting|CastToSAV_Options :Object lok)
            (:then
              (bind cur (Class|SAVOptions|GetAshCurrentCharacter :self opt))
              (if (Utilities|String|IsEmpty (Utilities|String|ToString(Text) cur))
                (bind neuid (CallFunction|CharakterNeu :self self :Name "Player"))
                (CallFunction|CharakterMelden :self self :CharacterId neuid)
                (return))
              (CallFunction|CharakterMelden :self self :CharacterId cur)
              (return))
            (:CastFailed
              (Development|PrintString :InString "Anmelden: Optionen nicht lesbar")
              (return))))
        (:CastFailed
          (return))))
    (:CastFailed
      (return))))

