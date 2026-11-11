# Eigene Bewegung (Simple Survival Animation Pack) – Aufbau und Wiederherstellung

Bauplan: [2026-10-12-eigene-bewegung-survival-pack.md](../superpowers/plans/2026-10-12-eigene-bewegung-survival-pack.md).
Löst die GASP-Mischform ab ([gasp-einbau.md](gasp-einbau.md), Rückweg Tag `vor-eigene-bewegung`).

## Stand ab 12.10. nachmittags: Teilprojekt A „Ash-Figur“ (Entwurf `docs/archiv/vor-umps/superpowers/specs/2026-10-12-ash-figur-animation-design.md`)

- **Chef ist `Bewegung/ABP_AshFigur`** (Kopie von `ABP_AshBewegung`) = Animations-Klasse von `CharacterMesh0`. Kette: Paket-Zustände →
  Ducken → Zwischenspeicher `AshVorOberkoerper` → Kanal **`UpperBody`** (ab `spine_01`) → Linked Anim Graph **`ABP_AshJessSchicht`**
  (Tag `AshJessSchicht`) → Ausgang. Wurzelbewegung nur aus Montagen (sonst blockiert ESRPG `IsCanInteract`).
- **Jess-Schicht** (vorübergehend, Kopie von `ABP_AshPlayer_MH`): Eingang = Paket-Pose; Schwimmen, Haltung 3 (Bogen …), Blocken, Zielen,
  Blick-Versatz, Tod-Zustand, Kanäle `StateSlot`/`Shooting`/`Blocking`. „Montage-Daten des Haupt-ABP nutzen“ an. ESRPGs Oberkörper-Weg
  nur bei Montage im Haupt-ABP und (Haltung 3 oder kein Paket-Kanal aktiv).
- **Aktionen** (`DT_AshAnimations_Player`, Sicherung `Tools/ash_tables/backup/DT_AshAnimations_Player_vor_paket.csv`): Angriffe 1–3 je
  Haltung → `AS_*_Attack_0x` (`StateSlot`), Treffer-Reaktionen → `AS_*_Hurt_Light_*` (`UpperBody`), Rolle → `AS_BH_Roll_F` (`DefaultSlot`,
  Rate 1,25), Tod → `Bewegung/AM_Ash_Death`. Jede Angriffs-Zeile hat eine eigene Animation (Kopie, z. B. `AS_2H_Attack_01_Seq_TwoHanded_MH`),
  weil das Kombo-Ziel in der Animation steckt; Oberkörper-Reaktionen ohne Wurzelbewegung.
- **Kombo:** Klick → ESRPG `TryAttack`; läuft ein Angriff (`IsAttacking`, gesetzt von `BP_NotifyState_InteractionState`), merkt sich
  ESRPG `TryContinueAttack`; die Marke `BP_NotifyState_ContinueAttack` (NextAnim = Folgezeile) startet den nächsten Angriff, Treffer
  über `BP_Notify_TraceDamage`. `marken` kopiert die Marken der alten Jess-Animation (Quelle: Sicherungs-CSV) und setzt den Treffer auf
  den Schwung-Moment (schnellste Hand).
- **Sprint-Angriff** (Handtest 2): Zeilen `Attack_<Waffe>_Run` (Paket `Run-To-Attack`, Marken wie Angriff 1 → Kombo geht mit
  Angriff 2 weiter). `BP_AshPlayerCharacter` `AshLaufAngriff` (jedes Bild, aus `AshKomboLenken`) tauscht im Sprint den ESRPG-Eintrag
  `FirstAttackAnims` der aktuellen Haltung `_A1` ↔ `_Run`, nur wenn die Zeile existiert. Schwung-Moment ohne Wurzelknochen gemessen.
- **Ziehen/Wegstecken im Laufen** (Handtest 2): Die Paket-Zustände `BH-To-1H`, `1H-To-BH`, `BH-To-2H`, `2H-To-BH` laufen mit Rate
  `ZIEH_RATE` 1,2 (vorher 50 = übersprungen). Oben in `ABP_AshFigur`: Haupt-Zustandsmaschine → Zwischenspeicher `AshHauptZustand`;
  Weiche `AshZiehen` mischt dann Beine aus dem Laufen der aktuellen Haltung (`BareHanded/OneHanded/TwoHanded`) mit dem Oberkörper ab
  `spine_01`. `AshZiehen` = Marke (Zeit-Partikel ohne Effekt, Spur `AshZiehen`) in den 8 Zieh-Animationen aktiv (`bewegung_setup.py
  zieh_marken`). Die Sperre „nicht rennen“ der Übergänge ist weg (auch im Sprint). Bauen: `bewegung_abp.mjs ziehen_oben a` →
  `bewegung_setup.py ziehen_oben` → `ziehen_oben b` → `ziehen_rennen`.
- **Wegstecken:** gleiche Schnellleisten-Taste nochmal oder R halten (0,5 s) → Platz −1, Hände leer (ESRPG-Änderungen 12.10.).
  Die Waffe verschwindet; eine Halterung am Körper kommt später.
- **Sitzen** (Handtest 2, S7even 12.10.: „wie das Paket, ohne ESRPG“): Taste X (Tastatur-Knoten in `BP_AshPlayerCharacter`) →
  `AshSitzenTaste` setzt `AshSitzt`/`AshSitzGeduckt` (repliziert, über die Server-Ereignisse `AshServerHinsetzen(Geduckt)`/
  `AshServerAufstehen`, „Run on Server“ mit `Tools/ash_rpc.mjs`) und sperrt die Laufeingabe; X oder Laufachse (W/A/S/D, `AshSitzBewegt`
  aus `AshKomboLenken`) → `AshAufstehen`, Laufen nach 1,6 s wieder frei. `ABP_AshFigur` rechnet in `AshUpdate` die Phase
  (`AshSitzPhase` 1 Hinsetzen, 2 aus der Hocke, 3 Schleife, 4 Aufstehen) und spielt die 4 Paket-Animationen mit fester Zeit vor dem
  Montage-Kanal `DefaultSlot` (Weichen-Kette). Bauen: `bewegung_abp.mjs sitzen` → `ash_rpc.mjs` je Ereignis → `kombo_lenken` →
  `figur2` → `sitzen_abp` → `bewegung_setup.py sitzen_abp`.
- **Hinrichtungen + Schleichangriff** (Handtest 2 Task 9, S7even 12.10.): `BP_AshPlayerCharacter.AshHinrichtungSuchen` (Server, jedes Bild
  aus `AshKomboLenken`) sucht Banditen bis 1,7 m vor ihr: **wehrlos** (`AC_AshBandit.Wehrlos`, einmal 4 s unter 25 % Leben,
  `WehrlosPruefen` aus `FleeTick`, Flucht erst danach) → Art 1 vorn; **sie geduckt + er ahnungslos** (kein `TargetActor`): hinter ihm → Art 2
  hinten, sonst Art 3 Schleichangriff. `AshLaufAngriff` wählt damit die Zeile `Attack_<Waffe>_ExecVorn/_ExecHinten/_Schleich` (Vorrang
  Hinrichtung > Sprint > Schleich > normal), der normale Klick startet sie. Beim Angriffsbeginn `AshHinrichtungStart`: Bandit vor sie gestellt
  (vorn schaut er sie an, hinten gleiche Richtung; 1H 100 cm, sonst 90/80 – Paket-Demo), KI aus, Gegner-Zeile über
  `AC_AshBandit.SpieleZeile` (`DT_AshAnimations_Bandit` `Ash_Hinrichtung_Vorn/Hinten_1H|BH`, Jess-Kopien in `Bewegung/Jess`, Umrechner
  `RTG_AshManny_To_Jess`), am Ende `AshHinrichtungTot` (ESRPG-Schadensweg, Verursacher sie). Schleich: nach dem Schlag derselbe Schaden noch
  einmal (`AshSchleichBonus`). Hinrichtungs-Kopien ohne Treffer-/Kombo-Marke. Paare: hinten `Execution_01`+`Enemy_Execution_01`, vorn 1H
  `Execution_02`+`Enemy_Execution_02`, BH/2H `Execution_01`+BH `Enemy_Execution_02`. Nur Banditen (Wolf: keine Animationen).
- **Handtest 3 (12.10. abends):** Zieh-Übergänge ohne „Is Locomotion“, Wegstecken 1H/2H sobald die Waffe nicht mehr diese Art ist
  (Schwert → Speer zeigt Wegstecken + Ziehen; Fackel ↔ Schwert über kurzen „nicht einhändig“-Impuls in `AshUpdate`); Zustandsmaschinen
  des Paket-ABP ohne „Neustart beim Wieder-Aktivieren“ (sonst nach jeder Montage Ziehen aus „bloße Hand“); Fackel-Arm aus beim Ziehen,
  weich eingeblendet; `BS_Ash_Base_Crouch_1H/2H` als Kopie von `_BH` neu aufgebaut (alte Raster-Tabelle gab im Stand Rückwärts-Schleichen,
  `bewegung_setup.py ducken_neu`); Rolle blendet 0,5 s vor Ende aus, Laufsperre `DodgeRollSeconds` 0,7; Gegner-Hinrichtungen als
  Halte-Montagen `Bewegung/Jess/AM_*` (bleibt liegen, Ragdoll aus der Endpose), 2H-Gegner `AS_2H_Enemy_01/02` (vorn 180, hinten 140 cm).
  Paket-Zuordnung: Stich = vorn (`Execution_02`), Hieb = hinten (`Execution_01`), 2H eigene.
- **Rolle** (Handtest 2): eigene Kopie `AS_BH_Roll_F_Seq_Ash_MH`, Wurzelweg × `ROLLE_WEITE` 1,5 (im Spiel ~3,6 m), Rate `ROLLE_RATE` 1,05.
- **Fackel vor sich** (Handtest 2): `ABP_AshFigur` dreht mit Fackel und ohne Aktion Ober-/Unterarm rechts (Gier 40/60, Stellknopf
  `bewegung_abp.mjs fackel_winkel <Ober> <Unter>`). Die Jess-Schicht reicht bei Paket-Haltung ohne ESRPG-Aufgabe die Pose hinter
  `StateSlot` (`MainPose`) unverändert durch (`AshPaketDirekt`), sonst legte ihr Blick-Versatz ESRPGs Haltungspose über die Arme.
- Werkzeuge, Essen, Trinken, Bogen-Schüsse, Block bleiben vorerst Jess (Teilprojekte B/C). Rückweg: Tag `vor-ash-figur` (nur `umschalten alt` reicht nicht, die Tabelle zeigt
  dann weiter auf Paket-Animationen).
- Prüfungen: `check_gasp_bewegung.py` `*_bew` (+ `kombo_bew`, `schicht_bew`), `check_weapons.py nahkampf` und `pfeil`.

## Herkunft

- **Simple Survival Animation Pack** (CG When Free), Fab `bb02b540-c806-40a9-90bf-49bfd7c4f9a4`, von S7even gekauft 12.10.2026.
  681 Animationen in drei Haltungen (BH bloße Hände, 1H einhändig, 2H zweihändig), UE5-Mannequin.
- Original unverändert in `Ash/Content/Vendor/SimpleSurvivalAnimationPack` (**git-ignoriert**).
- Alles Ash-Eigene liegt im Repo unter `/Game/Ash/Characters/Animations/Bewegung/`.

## Wiederherstellen (frischer Klon)

1. Paket über Fab dem Lager-Projekt hinzufügen. Im Lager `/Game/SimpleSurvivalAnimationPack` nach `/Game/Vendor/SimpleSurvivalAnimationPack`
   verschieben, mit einem einzigen `rename_assets`-Aufruf (Skript-Muster in Plan Task 1).
2. Ordner nach `Ash/Content/Vendor/SimpleSurvivalAnimationPack` kopieren (Ash-Editor zu).
3. Prüfen: `ue_remote.py "G:/Game/Tools/bewegung_setup.py vendor_pruefen" --project Ash`.

Die umgerechneten Dateien stehen im Repo und müssen nicht neu erzeugt werden. Sie brauchen das Vendor-Paket nur für den
Fuß-Ausgleich-Knoten (überbrückt) und als Quelle für spätere Umrechnungen.

## Aufbau

| Teil | Wo | Was |
|---|---|---|
| Umrechner | `Bewegung/IK_AshManny` (Kopie Paket-IK-Rig), `Bewegung/RTG_AshManny_To_MH` | Mannequin → MetaHuman, Root-Motion-Ziel `root`; Ketten `Neck` (neck_01) und `Head` (head) getrennt, Zuordnung Neck←Neck, Head←Head |
| Umgerechnet | `Bewegung/MH/*_MH` | 681 Sequenzen, 15 Blend Spaces, `ABP_SimpleSurvivalAnim_MH` (unverändert lassen) |
| Bewegungs-ABP | `Bewegung/ABP_AshBewegung` | Kopie des Paket-ABP: Funktion `AshUpdate` liest die Ash-Figur (Tempo, Richtung, Luft, Ducken) und `AshHaltung` aus dem Körper-ABP; Ducken-Weiche mit `BS_Ash_Base_Crouch_BH/1H/2H`; Fuß-Ausgleich des Pakets überbrückt |
| Körper | `GASP/ABP_AshPlayer_MH` | Linked Anim Graph `ABP_AshBewegung` (Tag `AshBewegung`) speist den Zwischenspeicher `GASPPose` (Name aus GASP-Zeit) |
| Haltung | `ABP_AshPlayer_MH.AshFindPuppet` | `AshHaltung` 0 bloß / 1 einhändig (Schwert, Werkzeug, Stein, Fackel) / 2 zweihändig (Speer, Zweihänder, Stangenwaffe) / 3 ESRPG-Arme (alles andere); `AshHasItem` = Haltung 3 oder Blocken oder Zielen |
| Fußschritte | Spur `AshSchritte` auf den `_MH`-Gang-Animationen | ESRPG-Marke `BP_Notify_Footstep` (foot_l/foot_r, Gehen/Joggen/Rennen) |
| Tempo | `BP_AshPlayerCharacter` | wie Demo-Karte (Kamera blieb ESRPG, Handtest), ESRPG-Sprunganimation aus (`JumpAnims` leer) |

Unverändert aus ESRPG/Jess: Schwimmen (alte Zustands-Maschine), Montagen (Angriff, Block, Ausweichen, Trinken), Tod, Blick-Versatz,
Ich-Sicht-Kette. Die Souls-Drehung (`AshGASPMove`) bleibt, ohne Puppen-Reihenfolge.

## Werkzeuge

- `Tools/bewegung_setup.py` (Python im Ash-Editor), Teile:
  - Prüfen: `vendor_pruefen`, `probe`, `alles_pruefen`, `abp_pruefen`, `tempo pruefen`
  - Bauen: `umrechner`, `alles`, `aufraeumen`, `ducken`, `tag`, `puppe_raus`, `schritte`, `tempo setzen`
  - Messen: `messen <Namen>`, `fusshub <Namen>`, Stellknopf `koerperhoehe [z]`
- `Tools/archiv-altes-ash/bewegung_abp.mjs` (Blueprint-DSL):
  - Bau-Reihenfolge `haltung_var`, `bewegung`, `ducken_weiche`, `fussik_aus`, `haltung`, `einbau`, `reihenfolge_raus`
  - Hilfen `lesen`, `typen`, `dsl`, `wege`, `suche`
- Play-Prüfungen: `Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py <teil>_bew" ASH-GASPBEW` mit den Teilen `stehen`, `ducken`,
  `laufen`, `haltung` (Bogen), `kampf`, `wasser_neu`, `souls`, `tod`, `schritte`. `koop_bew` braucht 2 Fenster und Bildschirm an.

## Lehren

- Mannequin-Kette `Head` reicht von neck_01 bis head. Beim MetaHuman (eigene Ketten Neck + Head) drehte der Kopf dadurch doppelt
  (Joggen 54,9° statt 27,6°). Darum Ketten trennen; Prüfung `bewegung_setup.py kopf <Namen>`. Neu umrechnen nur Sequenzen
  (`neu_umrechnen`, ~9 s je Animation), danach Editor ohne Speichern neu starten („Skip Restore“) und `schritte` erneut.

- `duplicate_and_retarget(..., target_path, use_source_path, include_referenced_assets, overwrite)`: Reihenfolge beachten.
  `use_source_path=True` legt die Kopien neben die Originale.
- Der Fuß-Ausgleich des Pakets (`CR_Mannequin_BasicFootIK`) tastet den Boden ab und zieht MetaHuman-Füße 2–3 cm in den Boden
  (Fußhöhen des Mannequins). Darum ist er überbrückt. An Hängen passen sich die Füße damit nicht an (später eigener Ausgleich).
- `Transform (Modify) Bone`: Translation/Rotation/Scale sind standardmäßig **Pins** – deren Wert überschreibt die Knoten-Einstellung.
  Werte per `set_pin_value` setzen (Format `Pitch,Yaw,Roll`, Werkzeug `bewegung_abp.mjs fackel_winkel`), sonst wirkt der Knoten nicht
  (12.10. zweimal darauf hereingefallen).
- Beim Messen den Ash-Körper nehmen, nicht die Skelett-Vorlage: Der Körper hat längere Beine (Becken 96 cm in der Grundpose,
  Vorlage 87 cm).
- Skript-Suchen nach Knoten immer auf den eigenen Knoten eingrenzen (12.10. versehentlich einen ESRPG-Knoten verstellt,
  Körper-ABP aus Git zurückgeholt).

## Offen

- Anlaufen, Stoppen und Drehen auf der Stelle als eigene Zustände: Das Paket hat die Animationen, das Demo-ABP nutzt sie nicht.
- Kein Schräg-vorwärts im Paket; Rennen nur vorwärts, links und rechts.
- Überlebens-Handlungen (Holz hacken, Abbauen, Häuten, Essen, Schlafen) als Montagen in `DT_AshAnimations_Player`.
- Fuß-Ausgleich für Hänge (für den MetaHuman).
- GASP-Abbau: `Vendor/GASP`, Plugins, `AshGASPRotationMode`, Variable `Puppet`.
- Koop-Prüfung (`koop_bew`) und Handtest: https://claude.ai/artifact/HJKFGoWNsSfuGe1w1PyG9u (Sammlung `punkte`).

## Waffen-Halterungen (13.10.; Plan `docs/superpowers/plans/2026-10-13-halterungen.md`, Entwurf `…/specs/2026-10-13-halterungen-design.md`)

- **`AC_AshHolster`** (Bauteil `AshHolster`, `Tools/archiv-altes-ash/add_holster.mjs` Schritte `vars server anzeige einstellung ereignisse`, Daten
  `Tools/bewegung_setup.py halterung_daten`, IK `Tools/archiv-altes-ash/bewegung_abp.mjs halter_ik` + `bewegung_setup.py halter_ik`).
- **Server (`ServerTakt`):** Wechsel an der Gegenstands-Zeile (`UsableItem.ItemHandle`) erkennen – der ESRPG-Verweis auf den
  Hand-Akteur bleibt nach dem Wegstecken stehen. `Belegen`: erst Platz der neuen Waffe frei (`NeuVon`), dann alte einhängen
  (Hüfte links, bisherige links → rechts; Rücken eine; Fackel nie). `HandMerken`: Modell + Lage zum Knochen des Anhänge-Sockels.
  `Abgleich` alle 0,5 s mit der Schnellleiste (`GetItemList`).
- **Jeder Rechner (`Takt`):** bei neuem `Wechsel` → `Start`: Wegsteck-Montage der alten Waffe im Kanal `UpperBody` (Rate `ZiehRate`,
  beim Wechsel `(L_alt+L_neu)/WechselDauer`), Hand-Kopie bis zur Ablage, danach Zieh-Montage der neuen; Hand-Gegenstand bis zum
  Griff-Moment versteckt (`SetHiddenInGame` am Wurzel-Bauteil, nicht übertragen). Plätze = 4 eigene StaticMesh-Bauteile (`Teile`,
  zur Laufzeit angelegt, am `pelvis` bzw. Hand-Knochen).
- **Griff-Zeiten:** langsamste rechte Hand zwischen 15–85 % nahe am Rücken. Das Paket greift einhändig über die Schulter an den
  **oberen Rücken**, zweihändig hinter den **unteren Rücken**. Deshalb: Rücken-Platz = Hand im Zweihand-Griff, Hüften per
  **Two Bone IK** (`ABP_AshFigur` vor dem Ausgang: LocalToComponent → TwoBoneIK `hand_r`, Ziel Welt `AshIKZiel`, Alpha `AshIKAlpha`,
  Gelenk-Ziel `lowerarm_r` → ComponentToLocal).
- **Zustandsmaschine:** Zieh-Zustände `BH-To-1H/2H`, `1H/2H-To-BH` laufen mit Rate 50 (`ZUSTAND_RATE`) – sie schalten nur die
  Haltung um, sichtbar ist die Montage. Die 8 Zieh-Animationen: Wurzelbewegung aus, Wurzel fest (sonst schöbe die Montage die Figur).
- **Prüfungen:** `check_gasp_bewegung.py` Teile `halter_belegung_bew`, `halter_ziehen_bew`, `halter_wechsel_bew`, `halter_werkzeug_bew`,
  `halter_doppelt_bew`, `halter_rechts_bew`, `halter_einstellung_bew`; Hilfe `zieh_aktiv(ai)` (Montage oder alte Marke).
- **Offen:** Menüzeile der Einstellung; Koop-Test mit zwei Fenstern; Wechsel zwischen zwei Gegenständen derselben Zeile ohne Bewegung;
  Bogen hängt mit der Lage zur linken Hand an der gedachten rechten Hand (ggf. `SlotPose`/eigene Lage nachjustieren).

## Bogen (13.10., Plan `docs/superpowers/plans/2026-10-13-bogen-animationen.md`, Entwurf `…/specs/2026-10-13-bogen-animationen-design.md`)

- **Quelle:** `Vendor/Bow_MocapAnimPack` (Lager → Ash, nicht im Git), Umrechner `Bewegung/IK_AshBogen` + `RTG_AshBogen_To_MH`, 82 Kopien in
  `Bewegung/MH/Bogen` (`bewegung_setup.py bogen_umrechner/bogen_umrechnen/bogen_pruefen`, headless möglich).
- **Mischräume:** `BS_Ash_BowMocap_Stand/Cr` (Richtung × Tempo, 23 Proben, Tempo aus dem Standfuß gemessen, Wiedergabe skaliert über Tempo),
  `AO_Ash_BowMocap_Stand/Cr` (17 Ziel-Posen additiv zu `Aim_CC`). `bewegung_setup.py bogen_misch` → danach einmal im Editor öffnen.
- **Haltung 4:** Jess-Schicht `AshFindPuppet`: Name des Hand-Gegenstands enthält „bow“ → 4 (`bewegung_abp.mjs schicht_haltung`); Jess
  reicht die Pose durch, ESRPG-Ziel-Arme nur noch bei Haltung 3.
- **ABP_AshFigur:** Weiche vor `AshVorOberkoerper` (`bewegung_abp.mjs bogen_abp` → `bogen_knoten` → `bewegung_setup.py bogen_abp_namen <Knoten>`):
  bereit = Beine `BS_AshBogen_*` + Oberkörper ab `spine_01` `Bow_Patrol_Act_Idle01`; zielen (`ShouldAiming`) = BS + `AO_Ash_BowMocap_Stand` über
  `ApplyMeshSpaceAdditive` (Gier/Neigung aus `AshBogenUpdate`, nach `AshUpdate` im EventGraph angehängt); Sprint = `Bow_Sprint`. Weichen 0,2 s.
- **Drehung + Tempo:** `BP_AshPlayerCharacter.AshBogenDrehen` (aus `AshKomboLenken`): Bogen ohne Sprint → zur Kamera (Drehrate
  `AshBogenDrehTempo` 540), Gehtempo `AshBogenTempo` 200 cm/s; beim Ablegen alte Werte zurück (Tempo nur, wenn unser Wert noch drin steht).
- **Zielen:** ESRPG `ItemSubInteraction` schaltet beim Loslassen schon aus = Halten; Zielkamera ESRPG (Arm 300 → 76 cm).
- **Schießen:** `Charge_Start_Bow` → `A_Ash_BowMocap_Draw_ESRPG` (Kopie Idle01, Jess-Marken absolut), `Charge_Release_Bow` → `A_Ash_BowMocap_Shoot_ESRPG`
  (Schuss-Marke am Loslass-Moment 0,06 s), Kanal `UpperBody` (`bewegung_setup.py bogen_schuss`). Offen: starker Schuss, geduckter Schuss.
- **Halterung:** Bögen Art 4 (abgelegt wie Rücken), Zieh-Animationen 8–11 `Bow_St/Cr_TakeUp/HideUp` (Hand über die Schulter; Take/HideDown
  greifen unten), Griff = linke Hand am höchsten.
- **Prüfungen:** `bogen_haltung_bew`, `bogen_dreh_bew`, `bogen_ziel_bew`, `bogen_schuss_bew`, `zieh_serie_bogen_bew`, `bogen_bild_bew` (Bilder);
  `bogen_lauf_bew` misst Fußrutschen (Messung bei Lauftempo grob: normales Laufen 59 %, Bogen seitwärts ~200 % → Handtest).
