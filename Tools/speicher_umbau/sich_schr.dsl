(fn SicherungSchreiben (Suffix)
  (bind gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance)))
  (if (Class|BPAshGameInstance|GetAshCharakterDateiAn :self gi)
    (bind opt (SaveGame|LoadGameFromSlot :SlotName "SAVE_LocalData"))
    (bind so (Utilities|Casting|CastToSAV_Options :Object opt)
      (:then
        (bind platz (CallFunction|CharakterPlatzName :self self :CharacterId (Class|SAVOptions|GetAshCurrentCharacter :self so)))
        (bind cf (SaveGame|LoadGameFromSlot :SlotName platz))
        (bind ch (Utilities|Casting|CastToSAV_AshCharacter :Object cf)
          (:then
            (SaveGame|SaveGameToSlot :SaveGameObject ch :SlotName (Utilities|String|Append (Utilities|String|Append platz "_") Suffix))
            (Development|PrintString :InString (Utilities|String|Append "Sicherung: Charakter gesichert " Suffix)))
          (:CastFailed
            (Development|PrintString :InString "Sicherung: Charakter-Datei nicht lesbar"))))
      (:CastFailed
        (Development|PrintString :InString "Sicherung: Optionen nicht lesbar")))))
