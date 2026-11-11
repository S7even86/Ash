(fn CharRueck (Suffix)
  (bind so (Utilities|Casting|CastToSAV_Options :Object (SaveGame|LoadGameFromSlot :SlotName "SAVE_LocalData"))
    (:then
      (bind keys (Utilities|Map|Keys :TargetMap (Class|SAVOptions|GetAshCharacters :self so)))
      (for cid keys
        (bind cslot (CallFunction|CharakterPlatzName :self self :CharacterId cid))
        (bind cbk (Utilities|String|Append (Utilities|String|Append cslot "_") Suffix))
        (if (SaveGame|DoesSaveGameExist :SlotName cbk)
          (bind cobj (SaveGame|LoadGameFromSlot :SlotName cbk))
          (SaveGame|SaveGameToSlot :SaveGameObject cobj :SlotName cslot))))
    (:CastFailed)))
