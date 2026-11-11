(fn CharakterSchreiben (PlayerData SaveNr)
  (bind _returnvalue (SaveGame|LoadGameFromSlot :SlotName "SAVE_LocalData"))
  (bind _assav_options (Utilities|Casting|CastToSAV_Options :Object _returnvalue)
    (:then
      (bind _platz (CallFunction|CharakterPlatzName :self self :CharacterId (Class|SAVOptions|GetAshCurrentCharacter :self _assav_options)))
      (bind _returnvalue_1 (SaveGame|LoadGameFromSlot :SlotName _platz))
      (bind _assav_ash_character (Utilities|Casting|CastToSAV_AshCharacter :Object _returnvalue_1)
        (:then
          (if (>= SaveNr (Class|SAVAshCharacter|GetSaveNr :self _assav_ash_character))
            (Class|SAVAshCharacter|SetPlayerData :self _assav_ash_character :PlayerData PlayerData)
            (Class|SAVAshCharacter|SetSaveNr :self _assav_ash_character :SaveNr SaveNr)
            (bind jetzt (Utilities|Time|GetTimeSeconds))
            (Class|SAVAshCharacter|SetSpielzeit :self _assav_ash_character :Spielzeit (+ (Class|SAVAshCharacter|GetSpielzeit :self _assav_ash_character) (- jetzt (Variables|Default|GetZeitMarke))))
            (Variables|Default|SetZeitMarke :ZeitMarke jetzt)
            (bind _gi (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance)))
            (Class|SAVAshCharacter|SetLetzteWelt :self _assav_ash_character :LetzteWelt (Class|BPAshGameInstance|BPIGameInstanceGetServerSaveName :self _gi))
            (SaveGame|SaveGameToSlot :SaveGameObject _assav_ash_character :SlotName _platz)))
        (:CastFailed
          (Development|PrintString :InString "Charakter: Datei nicht lesbar"))))
    (:CastFailed
      (Development|PrintString :InString "Charakter: Optionen nicht lesbar"))))
