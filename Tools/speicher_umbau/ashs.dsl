(fn AshSchluessel (PlayerUID)
  (bind owner (Components|GetOwner :self self))
  (bind comp (Actor|GetComponentbyClass :self owner :ComponentClass "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C"))
  (bind chr (Utilities|Casting|CastToBPC_AshCharakterServer :Object comp)
    (:then
      (return (Class|BPCAshCharakterServer|Schluessel :self chr :PlayerUID PlayerUID)))
    (:CastFailed
      (return PlayerUID))))
