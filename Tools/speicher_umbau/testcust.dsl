(fn TestCustSchreiben (Wert)
  (bind _cu (SaveGame|LoadGameFromSlot (SavingSystem|GetCustomizationSaveSlotName)))
  (bind _sc (Utilities|Casting|CastToSAV_Customization _cu)
    (:then
      (Class|SAVCustomization|SetAshFigurCode (Utilities|Array|MakeArray Wert) _sc)
      (SaveGame|SaveGameToSlot _sc (SavingSystem|GetCustomizationSaveSlotName)))
    (:CastFailed
      (Development|PrintString "Test: Customization nicht lesbar"))))
