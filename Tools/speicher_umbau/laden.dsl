(fn CharakterLaden ()
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "SAVE_LocalData" :UserIndex 0))
  (bind opt (Utilities|Casting|CastToSAV_Options :Object lok)
    (:then
      (bind cur (Class|SAVOptions|GetAshCurrentCharacter :self opt))
      (bind ob (SaveGame|LoadGamefromSlot :SlotName (Utilities|String|Append "CHAR_" (Utilities|String|ToString(Text) cur)) :UserIndex 0))
      (bind chr (Utilities|Casting|CastToSAV_AshCharacter :Object ob)
        (:then
          (return true true))
        (:CastFailed
          (return true false))))
    (:CastFailed
      (return false false))))
