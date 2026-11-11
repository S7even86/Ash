(fn MeldungVerarbeiten (CharacterId SaveNr PlayerData)
  (bind pc (Utilities|Casting|CastToPlayerController :Object (Components|GetOwner))
    (:then
      (bind uid (Class|BFLOnlineSystem|GetPlayerUniqueID :Controller pc))
      (bind gm (Utilities|Casting|CastToSurvivalGamemode :Object (Game|GetGameMode))
        (:then
          (bind comp (Actor|GetComponentbyClass :self gm :ComponentClass "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C"))
          (bind srv (Utilities|Casting|CastToBPC_AshCharakterServer :Object comp)
            (:then
              (bind ok (Class|BPCAshCharakterServer|Eintragen :self srv :PlayerUID uid :CharacterId CharacterId :SaveNr SaveNr :PlayerData PlayerData))
              (if ok
                (Variables|Default|SetEingetragen true)
                (else
                  (Development|PrintString :InString "Charakter schon in dieser Welt: Spieler wird getrennt")
                  (bind bpc (Utilities|Casting|CastToBP_PlayerController :Object pc)
                    (:then (Class|BPIPlayerController|BPIPlayerControllerDisconnect bpc))
                    (:CastFailed)))))
            (:CastFailed)))
        (:CastFailed)))
    (:CastFailed)))
