(fn AussehenHolen ()
  (bind _gi (Utilities|Casting|CastToBP_AshGameInstance (Game|GetGameInstance)))
  (if (Class|BPAshGameInstance|GetAshCharakterDateiAn _gi)
    (bind _opt (SaveGame|LoadGameFromSlot "SAVE_LocalData"))
    (bind _so (Utilities|Casting|CastToSAV_Options _opt)
      (:then
        (bind _platz (CallFunction|CharakterPlatzName self (Class|SAVOptions|GetAshCurrentCharacter _so)))
        (bind _cf (SaveGame|LoadGameFromSlot _platz))
        (bind _ch (Utilities|Casting|CastToSAV_AshCharacter _cf)
          (:then
            (bind _cu (SaveGame|LoadGameFromSlot (SavingSystem|GetCustomizationSaveSlotName)))
            (bind _sc (Utilities|Casting|CastToSAV_Customization _cu)
              (:then
                (Class|SAVCustomization|SetCustomizationData (Class|SAVAshCharacter|GetCustomizationData _ch) _sc)
                (Class|SAVCustomization|SetAshFigurCode (Class|SAVAshCharacter|GetAshFigurCode _ch) _sc)
                (SaveGame|SaveGameToSlot _sc (SavingSystem|GetCustomizationSaveSlotName)))
              (:CastFailed
                (Development|PrintString "Aussehen: Customization-Datei nicht lesbar"))))
          (:CastFailed
            (Development|PrintString "Aussehen: Charakter-Datei nicht lesbar"))))
      (:CastFailed
        (Development|PrintString "Aussehen: Optionen nicht lesbar")))))
