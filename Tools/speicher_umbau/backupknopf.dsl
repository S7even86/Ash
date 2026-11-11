(fn BackupKnopf ()
  (if (Variables|Default|GetIstHost)
    (bind comp (Actor|GetComponentbyClass :self (Game|GetGameMode) :ComponentClass "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C"))
    (bind srv (Utilities|Casting|CastToBPC_AshCharakterServer :Object comp)
      (:then
        (bind suffix (Class|BPCAshCharakterServer|SicherungAnlegen :self srv :Name "Manual"))
        (if (Utilities|String|NotEqualExactly(String) suffix "")
          (Class|WBPAshMenuItem|ZusatzSetzen :self (Variables|WBP_AshPauseMenu|GetP10) :Neu (Utilities|Text|ToText(String) (Utilities|String|Replace (Utilities|String|ToString(Text) (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI" :Key "pause.backup_saved")) "{0}" suffix)))))
      (:CastFailed))))
