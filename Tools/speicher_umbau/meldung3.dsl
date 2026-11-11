(fn MeldungVerarbeiten (CharacterId SaveNr PlayerData CharacterName)
  (bind pc (Utilities|Casting|CastToPlayerController :Object (Components|GetOwner)))
  (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode)))
  (bind srv (Utilities|Casting|CastToBPC_AshCharakterServer :Object (Actor|GetComponentbyClass :self gm :ComponentClass "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C")))
  (bind ok (Class|BPCAshCharakterServer|Eintragen :self srv :CharacterId CharacterId :SaveNr SaveNr :PlayerUID (Utilities|Text|ToText(String) (Class|BFLOnlineSystem|GetPlayerUniqueID :Controller pc)) :PlayerData PlayerData))
  (if ok
    (Variables|Default|SetEingetragen :Eingetragen true)
    (Variables|Default|SetNameWert :NameWert CharacterName)
    (Variables|Default|SetNameVersuche :NameVersuche 0)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "NameAnFigur" :Time 0.5 :bLooping true)
    (else
      (Development|PrintString :InString (Utilities|String|ToString(Text) (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI" :Key "speicher.char_duplicate")))
      (bind bpc (Utilities|Casting|CastToBP_PlayerController :Object pc))
      (Class|BPIPlayerController|BPIPlayerControllerDisconnect bpc))))
