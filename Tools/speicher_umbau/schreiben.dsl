(fn CharakterSchreiben (PlayerData SaveNr)
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "SAVE_LocalData" :UserIndex 0))
  (bind opt (Utilities|Casting|CastToSAV_Options :Object lok)
    (:then
      (bind cur (Class|SAVOptions|GetAshCurrentCharacter :self opt))
      (bind slot (Utilities|String|Append "CHAR_" (Utilities|String|ToString(Text) cur)))
      (bind ob (SaveGame|LoadGamefromSlot :SlotName slot :UserIndex 0))
      (bind chr (Utilities|Casting|CastToSAV_AshCharacter :Object ob)
        (:then
          (if (>= SaveNr (Class|SAVAshCharacter|GetSaveNr :self chr))
            (Class|SAVAshCharacter|SetPlayerData :self chr :PlayerData PlayerData)
            (Class|SAVAshCharacter|SetSaveNr :self chr :SaveNr SaveNr)
            (SaveGame|SaveGametoSlot :SaveGameObject chr :SlotName slot :UserIndex 0)))
        (:CastFailed
          (Development|PrintString :InString "Charakter: Datei nicht lesbar"))))
    (:CastFailed
      (Development|PrintString :InString "Charakter: Optionen nicht lesbar"))))
