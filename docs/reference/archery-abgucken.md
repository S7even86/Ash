# Third Person Archery – abgeguckt (18.10.2026)

Paket „Third Person Archery“ (Fab, gehört S7even), Projekt `G:\UnrealProjects\ThirdPersonArchery` (UE 5.8), Inhalt in
`Content/ArcherySystem`. In Ash liegt es als `Vendor/ArcherySystem` (nur Modelle und Animationen genutzt).
Ausgelesen ohne Editor aus den Namenstabellen und Kommentaren der `.uasset`-Dateien (Werkzeug: Scratch-Skript `bp_namen.py`,
Namen + Tooltips, keine Graphen). Alles in eigenen Worten. Nichts übernehmen außer Modellen; Effekte sind Cascade, bei uns Niagara.

## Aufbau
- `BP_Bow_Master` (Actor, am Spieler angehängt) trägt die gesamte Schuss-Logik. Die 12 `BPC_Bow_…` sind reine Kind-Klassen, die nur
  Schalter umstellen (Sofortschuss, Spannen, Umschalt-Zielen, Zeitlupe, Nachbearbeitung, Köcher an/aus, Pfeil greifen). Eine
  Klasse, viele Voreinstellungen – das Muster lohnt für unseren Bogen nicht, wir haben einen.
- `BP_PlayerCharacter` hält Eingabe, Köcher, Zielhilfe und Pfeilregen-Freigabe. Kommentar des Autors: eigentlich gehört das in den
  Controller, er hat es „zentral“ in die Figur gelegt.
- `BP_Projectile_master` (Pfeil mit ProjectileMovement) → Kinder `Alt_1..3` und `RainOfArrows` ändern nur Effekt, Schaden,
  Geschwindigkeit, Schwerkraft.
- `BP_TraceProjectile`: Schein-Pfeil ohne Physik, fliegt per Timeline von Start zu Ziel (`MoveToEndLocation`), nur Optik; der
  Treffer wurde vorher per Strahl berechnet.
- `BP_Ai_Master` (Zombies) erfüllt zwei Schnittstellen: `BPI_ArrowPickUp` (steckende Pfeile als Beute) und `BPI_BowPostProcess`
  (Custom Depth an/aus für die Sicht).

## Mechaniken

### Spannen und Schaden
- Beim Spannen läuft eine Timeline „Damage Settings“ (1 s, Tempo über `DrawChangesPlayRate`). Sie setzt stufenlos Schaden
  (`DamageMin→Max`), Streuung (`TraceSpread Min→Max`, beim Spannen enger), Reichweite (`ShootingDistance Min→Max`) und
  Pfeiltempo (`ProjectileSpeed Min→Max`).
- `InstantFire`: ohne Spannen, dann immer Streuung Min und Schaden Max.
- Zwei Schussarten je Bogen: `ShootProjectile?` wahr = echtes Geschoss mit Treffer durch Kollision; falsch = Strahl vom Bogen
  (Kamera-Richtung + Zufallskegel aus Streuung), Schaden sofort, dazu Schein-Pfeil für die Optik. Server spawnt, Effekte laufen
  als Multicast.
- Treffer-Effekte nach `PhysMaterial`: Standard, Blut, Holz, Erde, Stein, Wasser – je Partikel + Ton.
- Kopftreffer: die KI prüft den Knochennamen (`head`) und nutzt `HeadshotDamageMultipliers`.
- Hindernis-Prüfung (`ArrowObstacleCheck?`): Strahl von Pfeilspitze, wenn der Arm in einer Wand steckt → `BPW_CantHit`
  blendet ein, Schuss gesperrt. Option `ShowStaticMeshObstacles?` zeigt Hindernisse vorab.
- **Vergleich Ash:** unser Faktor-Spannen (Runde 3) entspricht der Damage-Timeline. Fehlt bei uns: Hindernis-Prüfung mit Hinweis
  (sinnvoll für Runde 5 / Ich-Sicht), Pfeiltempo abhängig vom Spannen.

### Zielen, Kamera, Zeitlupe
- `AimStart/Stop` lokal: Timeline „Aim Camera changes“ zieht Kamera-Arm kürzer (`AimSubstractionArmLength`) und senkt FOV
  (`SubtractionFOV - Draw`); Gehtempo = `DefaultMaxWalkSpeed / WalkSpeedDivider`; Rotation auf Controller-Yaw umgestellt.
- Sprinten beim Zielen: `AllowSprintOverwrite` → Sprint bricht Zielen ab.
- `AlwaysAimWhenEquipped`: Bogen zielt immer (kein Rechtsklick).
- Zeitlupe: `SlowMotionTimeline` fährt `SetGlobalTimeDilation` auf `SlowMotionDilation`, `RestoreTimeDilation` zurück.
  `AlwaysUseSlowMotionWhenAiming` falsch = Zeitlupe nur in der Luft (`IsFalling`), Kommentar: leicht auf Mana umzubauen.
  Ton `A_Wind_PP` dazu. **Ash:** unsere Zeitlupe ist zeitlich begrenzt (1,5 s auf 40 %, 6 s Abklingzeit) und im Koop nur Fokus;
  Archery kennt keine Koop-Rücksicht (globale Zeit für alle).

### Spezielle Sicht („Heat Vision“)
- `DrawPostProcess` (Spannen) und `AimPostProcess` (Zielen) schalten Post-Process-Materialien über eine Fade-Timeline ein/aus
  (`Fade In/Out post process Material`, Vignette). Stufe 2 ist `MPP_HeatVision_Inst` („a more intense post process that also shows
  enemies with heat vision“).
- Gegner werden sichtbar, weil der Bogen bei allen Actors mit `BPI_BowPostProcess` `EnableCustomDepth` ruft → KI setzt
  `SetRenderCustomDepth` am Mesh; das Material zeichnet Custom-Depth-Flächen als Wärmebild durch Wände. Beim Loslassen
  `DisableCustomDepth`.
- **Ash:** passt zu unserem „Fokus“ beim vollen Spannen – statt Wärmebild (zu viel Fantasy für Crimson-Stil) eher leichter
  Umriss nur auf Sichtlinie; Technik ist dieselbe (Custom Depth + Post-Process-Material, bei uns in Niagara/Material neu).
- **Mana-Sicht (S7even 18.10.):** dieselbe Mechanik taugt als Grundlage für die Mana-Sicht auf Q (Glut-Rahmen `WBP_AshManaFrame`,
  Umriss-Shader statt Outliner-Kauf, siehe `reference/hyper-pakete.md`): Schnittstelle „Custom Depth an/aus“ an allem, was Mana
  trägt (Runensteine, Kupferadern, Tiere, Spieler), Post-Process-Material mit Entsättigung + Umriss über Stencil-Wert je Art.
  Vorteil gegenüber Archery: nicht alle Actors abklappern (`GetAllActorsWithInterface`), sondern nur in Spielernähe geladene.

### Zielhilfe (Aim Assist)
- Jeder Gegner trägt als Child-Actor einen `BP_FocusPoint` (Billboard am Knochen). Beim Zielen sucht die Figur per
  Sphere-Trace nach Fokuspunkten (`LookForAimAssistTarget`, Radius `MaxAimAssistDistance`); findet sie keinen, wird der Trace
  erweitert. Gefunden → Timeline dreht die Kamera weich auf den Punkt (`AimAssistDuration`, Tempo `AimAssistPlayRate`).
- Stirbt der Gegner, ruft die KI `StopAimAssist`. Zielhilfe ist nur bei Gamepad aktiv (`Update Actors … controller or keyboard`).
- **Ash:** nur für Gamepad interessant, im Slice nicht nötig.

### Köcher und Munition
- `MaxArrows`, `Ammo`, `DontUseArrows?` (unendlich, Anzeige aus, keine Aufsammel-Pfeile).
- Köcher-Modelle: `AddArrowMeshQuiver`/`RemoveArrowMeshQuiver` fügen je Pfeil ein Mesh am `QuiverSocket` hinzu bzw. entfernen
  es; Anim-Notify `GrabArrow` in der Schuss-Montage versteckt den Köcherpfeil und zeigt den Pfeil in der Hand (`hand_R`,
  Sockel `middle_01_r`). `GrabArrowFromQuiver?` schaltet das Greifen.
- Pfeil-Aufsammeln: `BP_Arrow_Pickup` (Sphere-Overlap, Lebensdauer 180 s, `Server Add Arrow`). Steckende Pfeile bei Gegnern
  werden in `AttachedArrows` gespeichert und bei Tod als Pickups fallen gelassen (`BPI_ArrowPickUp`).
- **Ash:** entspricht unserem Köcher (Runde 3: bis 12 Pfeile mit Spitze der Art) und „Pfeil steckt in Gegnern → Beute“. Nichts zu
  übernehmen.

### Pfeilregen (Rain of Arrows)
- Freigabe: `RainOfArrowsAllowed?` am Bogen, `EnableDisableRainOFARrows` an der Figur. Abklingzeit `RainOfArrowsCooldownTime`,
  Anzeige im `BPW_ArcheryWidget` („Rain of Arrows: X sec before available“ / „Activated“).
- Ablauf: Taste → `Server Start rain of arrows` → `Multi Start Rain of Arrows` (Partikel `P_RainofArrows`, Ton
  `Rain_Of_Arrows_Cue`). Zielpunkt = Blickpunkt (Strahl). Dann werden für die Dauer (`Duration of the projectile timeline`)
  Pfeile von oben gespawnt: Geschoss `BPC_Projectile_RainOfArrows` (oder Schein-Variante `BPC_Trace_RainOfArrows`), Startpunkt
  über dem Ziel mit Zufallsstreuung, Rotation nach unten („make sure they slam down and not up“).
- Schaden: Sphere-Trace-Multi um den Zielpunkt, `ArrowRain_Damage` pro Welle; Liste `HitCharacters` verhindert, dass ein Gegner
  pro Welle doppelt getroffen wird. `Server stop rain of arrows` beendet Partikel und Trace.
- Verbrauch: Pfeile werden nicht abgezogen (nur Abklingzeit).
- **Ash (Runde 4):** Plan sieht Pfeilregen als Schussart mit Freischaltung vor. Übernehmenswert: Zielpunkt per Blickstrahl,
  Welle mit Trefferliste, Abklingzeit-Anzeige. Anders: bei uns Pfeile verbrauchen (z. B. 5), Niagara statt Cascade, Pfeile
  sollten steckenbleiben wie normale Pfeile.

### Mehrfach-/Spezialpfeile
- Keine eigene Mechanik: `BPC_Projectile_Alt_1..3` sind derselbe Pfeil mit anderem Partikel (`P_Sparrow_UltArrow`,
  `P_Sparrow_RMB`, `P_Arrow_Ultimate`), anderem Schaden/Tempo/Schwerkraft (`DelayBeforeGravity`: kurze Verzögerung vor der
  Schwerkraft „wie bei Zelda“). Feuer/Gift gibt es nicht.
- **Ash:** Feuer-/Giftpfeil (Harz, Eisenhut) und Mehrfachschuss (3 Pfeile im Fächer) müssen wir selbst bauen; `DelayBeforeGravity`
  ist ein netter Griff für eine gestrecktere Flugbahn.

### Bogen-Modell biegen
- `SK_Bow_1` mit Skelett, `Bow_1_Skeleton_AnimBlueprint` spielt ein Blend Space 1D (`Bow_1_Skeleton_BlendSpace1D`, Posen
  `Bow_1_Start`/`Bow_1_End`) mit X = Spann-Faktor `Draw` aus `BP_PlayerCharacter`. Sehne: zwei `CableComponent`
  (`TopCable`/`BottomCable`) von den Bogenenden zur Hand (`HoldCable`/`DontHoldCable`).
- **Ash:** unser Biegen (Runde 3) macht dasselbe; Seil-Komponente für die Sehne wäre eine Verbesserung gegenüber starrer Sehne.

### Schadenszahlen
- `BP_DamageNumbers` + `WB_DamageNumber`, von der KI bei `ReceivePointDamage` gespawnt. **Ash:** kein UI-Lärm, nicht übernehmen.

## Für Runde 4 mitnehmen
1. Pfeilregen: Blickstrahl-Ziel, Welle mit Trefferliste, Abklingzeit-Anzeige neben dem Fadenkreuz.
2. Fokus-Sicht: Custom Depth an Gegnern + Post-Process-Material, nur beim vollen Spannen, dezent.
3. Hindernis-Prüfung mit Schuss-Sperre (Ich-Sicht).
4. `DelayBeforeGravity` für Pfeil-Flugbahn prüfen.
5. Cable-Sehne am Bogen.
