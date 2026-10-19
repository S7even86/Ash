# Essential Bow and Arrow Animation Pack – abgeguckt (19.10.2026)

Paket: `Ash/Content/Vendor/EssentialBowAndArrow` (space.bar.anim, Fab 0a4e5d50, Lizenz siehe `lager-lizenzen.md`). Gelesen im offenen
Ash-Editor über die Blueprint-Werkzeuge (Ereignisgraphen) und Python (Skelett, Clips). Die Zustandsautomaten im Anim-Blueprint lassen sich
nicht als Text lesen; ihr Aufbau ist aus den Variablen und Übergangs-Notifies erschlossen.

## Aufbau des Pakets
- **Zwei Fassungen:** `Animation/UE4` (997) und `Animation/UE5` (997, Namen mit `UE5_`). Der Beispiel-Charakter läuft auf dem **UE4-Skelett**;
  der UE5-Manny spiegelt die Pose nur (`AnimBP_EssentialBow_UE5` = ein einziger „Retarget Pose From Mesh“-Knoten). Die Logik steckt in
  `AnimBP_EssentialBow_UE4` und `Blueprint/BP_ThirdPersonCharacter`.
- **Skelett mit Bogen-Knochen:** beide Mannequins haben zusätzlich `bow`, `bow_string`, `arrow_bow_string`, `arrow_hand_r`. Der Bogen ist ein
  **PoseableMesh**, dem der Charakter jedes Bild die Sockel-Transformationen dieser Knochen zuweist (`SetBoneTransformByName`). Biegung,
  Sehne und Pfeil am Bogen sind also mit animiert, nicht berechnet. Der MetaHuman hat diese Knochen nicht → in Ash bleiben Biegung und Sehne
  unsere eigenen Bauteile (Biegen, `AshString_R`), die Pfeil-Lage kommt vom Hand-Sockel.
- **Clips für Zielen/Spannen** (`Sequence/Draw`, je Stil A, B, C, dazu geduckt `Crouch_`):

| Schritt | Clip | Länge | Bemerkung |
|---|---|---|---|
| Zielen beginnen | `Aim_<A|B|C>_Begin_Seq` | 0,33 s | aus der Leerlauf-Haltung in die Zielhaltung, Pfeil eingelegt, Sehne ruht |
| Zielen halten | `Aim_<A|B|C>_Loop_Seq` | 2,00 s (Schleife) | Bereit-Haltung; dazu Zielversatz `AimOffset/UE5_AO_Aim_<A|B|C>` |
| Ziehen | `Draw_<A|B|C>_Begin_Seq` | 0,50 s | Zughand an den Anker |
| Gespannt halten | `Draw_<A|B|C>_Loop_Seq` | 2,00 s (Schleife) | dazu Zielversatz `UE5_AO_Draw_<A|B|C>` |
| Lösen | `Release_<A|B|C>_Seq` | 1,00 s | Schuss, Nachhalten |
| Nachladen | `Reload_Back_Seq`, `Reload_Hip_Seq`, `Reload_Side_Seq` | 1,00 s | Griff zum Köcher am Rücken, an der Hüfte oder seitlich, Pfeil einlegen |
| Leerlauf | `Idle_<A|B|C>`, Übergänge `Idle_A-to-B_Seq` … | 1,00 s | Haltungswechsel zwischen den Stilen |

  Stile (Bilder `Ash/Saved/UmrechnerProbe/EB_Uebersicht.png`): **A** klassisch, Bogenarm gestreckt, Anker an der Wange; **B** ähnlich,
  Zughand höher am Gesicht; **C** tief, Bogen vor der Brust. Kein Root Motion, keine Kurven, keine Notifies in den Clips (die
  Vorführung setzt ihre Notifies vermutlich in Montagen oder Zustands-Übergängen).
- **Weitere Ordner:** Attack (Nahkampf mit dem Bogen, 17 Clips), Dodge/Roll, Guard, Hurt, Jump, Kneel, Pickup, Potion, Slide, Turn-in-place,
  Walk/Jog/Run/Crouch je Start/Loop/Stop in 8 Richtungen (`BlendSpace/`), Equip.

## Ablauf im Beispiel-Charakter (Enhanced Input, `Demo/Input/IC_EssentialCharacter`)
- Eingaben: `IA_Attack` (ziehen und lösen), `IA_Attack_Secondary` (zielen), `IA_Melee`, `IA_Dodge`, `IA_Run`, `IA_Walk`, `IA_Crouch`,
  `IA_ForwardLock`, `IA_Style_01` (Bogen-Stil A/B/C wechseln), `IA_Style_02` (Köcher Rücken/Hüfte/Seite wechseln), `IA_ToggleUE5`.
- Variablen: `IsAim`, `IsAttack`, `IsAttackCombo`, `IsinCombat`, `IsLocomotion`, `AimBlend` (0→1 mit FInterpTo 10/s), `HoldAimTimer`,
  `OutOfCombatTimer`, `BowStyle`, `QuiverStyle`.
- Anim-Graph: Zustandsautomaten **Locomotion**, **Aim**, **MainState**; Aim liegt per „Layered blend per bone“ (Oberkörper, Gewicht
  `AimBlend`) über der Bewegung; danach Control Rig (Fuß-IK, `ShouldDoIKTrace`).
- Kette beim Schießen: rechte Taste → `IsAim` → Aim_Begin → Aim_Loop (+ Zielversatz). Linke Taste → `IsAttack` → Draw_Begin → Draw_Loop
  (Halten, solange gedrückt). Loslassen → Release; darin Notify `Shoot_Arrow`: Linienspur von der Kamera 1 500 m, Projektil
  `BP_Projectile` am Sockel `SpawnPoint_Arrow` mit Tempo 5 000 in Richtung Trefferpunkt, Funken `P_ShootingPulse`, Pfeil-Modell am
  Bogen ausblenden (`HideArrow`), nach 0,7 s wieder einblenden (`ShowArrow`) → Reload → Aim_Loop.
- Kampfhaltung: beim ersten Zielen `IsinCombat` + Pfeil sichtbar; läuft der Spieler 350 Ticks ohne Zielen, zurück in die Reisehaltung und
  Pfeil weg (`hideArrow`).
- Kamera beim Zielen: Federarm-Versatz (160, 100, 50), geduckt (160, 100, 10), sonst (10, 80, 25), weich mit 7/s. In der Luft zielen
  > 0,3 s → Zeitlupe 0,25 (für Ash nicht gewollt).
- Drehung: beim Zielen `SnapRotation` (Figur dreht 0,4 s hart in Blickrichtung), `ForwardLock` hält die Blickrichtung beim Seitwärtsgehen.
- Kein Mehrspieler: alle Variablen lokal, keine Replikation.

## Was Ash übernimmt und was nicht
- Übernehmen: Clip-Kette Aim → Draw → Release → Reload → Aim, Zielversatz-Sets aus dem Paket, Nachladen aus dem Rückenköcher (passt zu
  unserem Köcher), Oberkörper-Schicht über der Archer-Bewegung, Kamera-Versatz beim Zielen als Richtwert.
- Nicht übernehmen: PoseableMesh-Bogen (eigene Biegung/Sehne bleibt), Zeitlupe in der Luft, Linienspur-Schuss (unser `BP_AshPfeil` fliegt
  echt), die lokale Zustandsführung (unsere ist im Server-Bauteil `AC_AshBogen` repliziert).
