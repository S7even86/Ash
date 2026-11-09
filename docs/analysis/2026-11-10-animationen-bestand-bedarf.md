# Animationen: Bestand und Bedarf (10.11.2026)

Auftrag S7even 10.11. (0:30): Erst die Animationen prüfen, die UMPS mitbringt. Dafür eine Liste: was haben wir, was brauchen wir, je Handlung (Springen, Ducken, Benutzen, Trinken, Werkbank …). Ohne Editor gelesen aus `H:\ASH\Content\Ash\Shared\BaseAssets\Animations` (Dateinamen und Klassen) und `G:\Game\Ash\Content\Ash\Characters\Animations` (Ash-eigene, noch nicht in H:\ASH). Gehört zur [Bewegungs-Sichtung](2026-11-09-bewegung-metahuman-vergleich.md).

## Bestand

**UMPS in H:\ASH (Spielfigur `ThirdPersonCharacter`, `ABP_Human`, Skelett UE5-Manny):** 195 Sequenzen, 58 Montagen, 13 Blendspaces in drei Ordnern. `UE5_Manny` (171 Dateien) ist die Spielfigur, `UE4_Manny` (69) sind Doppel für Gegner und Zombies, `Metahuman/Face` (26) sind Gesichts-Clips für Dialoge. Für uns zählt nur `UE5_Manny`.

| Bereich | UMPS-Dateien (UE5_Manny) |
|---|---|
| Grundbewegung | `A_Neutral_Stand_Idle_Loop`, Walk/Run je 8 Richtungen, Sprint 3 Richtungen, `BS_Mannequin_Loco`, `_Walk`, `BS_Manequin_Loco_Sprint`; `A_Unarmed_Idle_Ready/ReadyF`, `A_Unarmed_Idle_fp` |
| Ducken | Crouch Idle + 8 Richtungen, `BS_Mannequin_Loco_Crouching`, `A_Unarmed_Crouch_Exit` |
| Springen, Fallen | nur `A_Unarmed_Jump_Fall_Loop` (kein Absprung, keine Landung) |
| Liegen | `A_Prone_Idle`, `A_Prone_Move` |
| Schwimmen | Idle, Fwd, Bwd, L, R, je auch `_FP`; `BS_Mannequin_Swim`, `_SwimFP` |
| Leiter | `A_ClimbingUp_Ladder`, `A_ClimbingDown_Ladder`, `BS_Manequin_Loco_Ladder` |
| Klettern, Hochziehen | `A_MantleSnapshot`; dazu `Systems/Climbing`: `Mantle_1m`, `Mantle_2m`, `ALS_N_Mantle_*`, `AM_Montage_1m`, `BPC_MantleComponent` |
| Rollen, Rutschen, Gleiten | `A_Roll` + `AM_Roll`, `A_Pose_Slide` (nur Pose), `A_Gliding_Loop` |
| Essen, Heilen | `A_Eating` + `AM_Eating`, `A_Healing` + `AM_Healing` |
| Werkzeuge | Spitzhacke `A_Pickaxe_Attack_01`, `_HeavyAttack_01` (+ Montagen), `A_Pose_Pickaxe`; Hammer nur `A_Pose_Hammer`; Angel `A_Fishing_Idle`, `A_Fishing_Move`; Messer `A_Knife_Attack_01/02` (+ Montagen), `A_Pose_Knife` |
| Nahkampf | Schwert `A_Sword_Attack_01/02`, `A_Attack_Sword_01–03`, `AM_Sword_HeavyAttack_01`, `A_Pose_Sword`; Speer `A_Spear_Attack_01`, `A_Throw_Aim_Spear`, `A_Pose_Spear(_Aim)`; Faust `A_Punch_01/02`, `A_Punch_Idle`; Block `A_SwordShield_Block(_FP)` |
| Bogen, Wurf | `A_Bow_Stance`, `A_Bow_Reload` + Montage, `A_Pose_Bow`, `A_Pose_BowAim`; `A_Throw` + Montage, `A_Pose_Molotov(_Aim)` |
| Schusswaffen | Pistole, Gewehr, Schrot, Scharfschütze, AK47: Equip/Dequip/Fire/Reload/ADS/Posen (rund 35 Dateien), Ich-Sicht `ABP_SPFP_Manny_FirstPerson`, `DA_SPFP_Wep_*` |
| Gesten, Dialog | `A_Wave`, `A_Thumbs_Up/Down`, `A_Surrender_Loop`, `A_Emote_02`, je `_FP`; `A_Dialogue_01/02`; `A_Passenger` |
| Gesicht | `Metahuman/Face`: 7 Dialog-Clips mit Montagen, Angry/Concerned/Happy/Neutral/Reaction/Stare, `A_Player_01–03` |

**Ash-eigen in G:\Game (noch nicht nach H:\ASH umgezogen, MetaHuman-Skelett, Namensordnung `A_Ash_<Bereich>_<Aktion>`):**

| Ordner | Dateien | Inhalt |
|---|---|---|
| `Kampf/Schwert` | 125 | Kombos CS3 (A–E, je 3) und PS (A1–A4, C1–C4) mit `_Upper`-Fassungen, Idle, Gehen/Laufen 8 Richtungen mit Schwert, Treffer-Bewegung (`PS_Hit_*`); Schwert-Kapitel Teil 1–3 |
| `Kampf/Faust` | 56 | Kombos B/C/D, leicht/schwer, Konter, Block, Idle, Bewegung 8 Richtungen, Laufen, Drehen 45/90, `BS_Ash_Fist_Combat` |
| `Bewegung/MH/Archer` | 183 | Bogen-Fortbewegung und Schuss (Archer-Paket) |
| `Bewegung/MH/EssentialBow` | 72 | Essential Bow: Spannen, Zielen, Schuss, Köcher |
| `Bewegung/MH/Bogen` | 30 | Bogen-Sätze aus dem Bogen-Kapitel |
| `Werkzeug` | 17 | Axt hoch/tief/geduckt/halten, Spitzhacke hoch/tief/geduckt/halten, Messer stechen/geduckt, Häuten (auch geduckt), Notifies |
| `Bewegung/Jess` | 10 | Gegner: Angriff 2H, Hinrichtungen 1H/BH, Treffer, Betäubung |
| Lager (Sichtungskarten `/Game/Sichtung`) | 1879 FBX | Quaternius (CC0), Easy Swim, Mixamo-Reste; siehe `docs/reference/animationen.md`, `anim-sichtung` |

## Bedarf je Handlung

Spalte „Prüfen“: so im Play ansehen (UMPS-Stand, Figur Manny oder MetaHuman über `ABP_Retarget_Metahuman`). Urteil danach: UMPS reicht / Ash-Satz nehmen / fehlt.

| Nr | Handlung | UMPS hat | Ash hat | Fehlt / Lücke | Quelle für die Lücke | Prüfen |
|---|---|---|---|---|---|---|
| 1 | Stehen, Gehen, Laufen, Sprinten | ja, Blendspaces 8 Richtungen | – (GASP nur in alt-Ash) | Starts, Stopps, Drehungen, Lehnen, Atmen im Stand | GASP (Grundart) | Testkarte Lauffeld: anlaufen, stoppen, 180° drehen |
| 2 | Ducken, Schleichen | ja, Idle + 8 Richtungen | Werkzeug geduckt (Axt, Spitzhacke, Messer, Häuten) | Übergang Stehen→Ducken nur als Exit | GASP 478 | Ducken an, laufen, aufstehen |
| 3 | Springen, Fallen, Landen | nur Fall-Loop | – | **Absprung, Landung, harte Landung, Landerolle** | GASP | von Kiste, Mauer, Klippe springen |
| 4 | Klettern, Hochziehen (Mantle) | 1 m, 2 m Mantle-Bauteil | – | freies Hängen, Kanten, Vault/Hurdle | GASP Traversal, AAMS Klettern | an Hausteil 1 m und 2 m hochziehen |
| 5 | Leiter | ja (hoch, runter, Blendspace) | – | Ein- und Ausstieg oben | AAMS 14 | UMPS-Leiter auf Testkarte |
| 6 | Schwimmen, Tauchen | ja, auch Ich-Sicht | Easy Swim (Lager, nur Clips) | Tauchen, Auftauchen, Ufer-Ausstieg | AAMS 21 oder Easy Swim | Testkarte Wasserbecken |
| 7 | Liegen | ja | – | Übergänge | – (reicht) | Liegen-Taste |
| 8 | Rollen, Ausweichen | 1 Rolle | – | Richtungs-Ausweichen, Sprung zur Seite | AAMS 8, ACF 14 | rollen vorwärts/seitwärts |
| 9 | Rutschen, Gleiten | Pose + Gleit-Loop | – | Rutsch-Clips; Gleiten nicht im Slice | GASP 40 | Hang hinunter |
| 10 | Benutzen, Aufheben, Tür, Kiste, Pflanze ernten | **keine** (UMPS spielt nichts ab) | – | **Bücken/Greifen, Türgriff, Kiste öffnen, Pflücken** | GASP Interaktionen (40), Lager | Kiste, Tür, Beere, Pilz |
| 11 | Essen | ja (`AM_Eating`) | – | Sitzen beim Essen nicht nötig | – (reicht) | Essen aus Schnellleiste |
| 12 | Trinken (Flasche, Fluss) | **nein**, nur Essen | – | **Trinken aus Flasche, Schöpfen am Wasser** | Lager / Quaternius, sonst Eating als Behelf | Feldflasche, am Ufer |
| 13 | Heilen, Verbinden | ja (`AM_Healing`) | – | – | – | Verband |
| 14 | Werkbank, Herstellen (an Station) | **keine** (nur Fenster) | – | Hämmern/Werkeln-Loop an Werkbank, Schneiderbank, Alchemie, Kochtopf | Lager (Quaternius CC0 hat Werkeln), GASP Smart Objects | an jeder Station Herstellen starten |
| 15 | Bauen (Hammer) | nur Pose | – | Hammer-Schlag beim Setzen und Reparieren | UMPS-Pickaxe als Behelf, Lager | Bauteil setzen, reparieren |
| 16 | Holz hacken (Axt) | nein (Axt-Halter nutzt Spitzhacke?) | ja, 5 Clips + Hold | Prüfen, welche Montage `DA_HoldableAnimSettings_MeleeAxe` spielt | Ash Werkzeug-Satz | Baum fällen |
| 17 | Stein, Erz (Spitzhacke) | ja, leicht + schwer | ja, 5 Clips | – | Ash oder UMPS, Gefühl entscheidet | Stein abbauen |
| 18 | Messer, Häuten | Messer-Angriff 2 | Stab, geduckt, Häuten 2 | – | Ash | Tier häuten |
| 19 | Angeln | Idle, Bewegung | – | Wurf, Anbiss, Einholen | Lager | Angel am Teich |
| 20 | Schwert: Angriffe, Kombos, schwer, Aufladen | 5 Angriffe + schwer, Pose | 125 (Kombos, Bewegung, Treffer) | – | **Ash** (Kombo-System) | Schwert-Kombo an Puppe |
| 21 | Faust | 2 Schläge + Idle | 56 (Kombos, Block, Konter) | – | **Ash** | Faustkampf |
| 22 | Speer | 1 Angriff, Wurf-Zielen, Pose | – | Kombos | ACF-Clips | Speer stechen, werfen |
| 23 | Block, Parade | 1 Block (Schwert/Schild) | Faust-Block | Schild nicht im Slice | – | Block halten |
| 24 | Bogen | Stance, Reload, Posen | 285 (Archer, Essential Bow, Bogen) | – | **Ash** (Essential Bow) | Bogen spannen, schießen |
| 25 | Wurf (Stein, Fackel) | ja | – | – | – | Stein werfen |
| 26 | Bewaffnet gehen/laufen (Waffe in Hand) | nur Posen auf Oberkörper | Schwert 16, Faust 16, Bogen | – | Ash als Oberkörper-Schicht | mit Schwert laufen |
| 27 | Treffer bekommen (Spieler) | **nein** | nur Gegner (Jess) | **Spieler-Treffer vorn/hinten/seitlich** | ACF, AGLS, Lager | von Wolf getroffen |
| 28 | Tod, Aufstehen | **nein** (Ragdoll?) | – | **Sterben, Wiedererwachen am Grab (Paket 7e)** | GASP Ragdoll 57, Lager | sterben, laden |
| 29 | Betäubt, Taumeln | nein | Gegner-Betäubung 3 | Spieler-Taumeln | ACF, AGLS | – |
| 30 | Zustandsposen verletzt, müde, kalt | **nein** | – | **alle drei** | AGLS verletzt 14; müde/kalt Lager oder selbst | Kälte-Mechanik, Nacht |
| 31 | Sitzen, Schlafen (Schlafrolle, Bett) | nein | – | **Hinsetzen, Hinlegen, Aufstehen** | GASP Smart Objects, Lager | Schlafrolle, Bett |
| 32 | Gesten, Ergeben, Dialog | ja (Winken, Daumen, Ergeben, Dialog, Gesicht) | – | – | – | Emote-Rad, Händler-Gespräch |
| 33 | Ich-Sicht-Fassungen | Schwimmen, Gesten, Unarmed, Schusswaffen | – | Ich-Sicht für Werkzeuge und Nahkampf (UMPS nutzt Arme-Modell) | Entscheidung u4 (UMPS-Ich-Sicht bleibt vorerst) | Ich-Sicht an, hacken |
| 34 | Reiten, Fahrzeug | Passagier-Pose | – | nicht im Slice | – | – |
| 35 | Schusswaffen, Zombies, Gleiten | rund 45 Dateien | – | **nicht nötig** → Löschfrage am Schluss | – | – |

## Was zuerst

1. **UMPS-Stand im Play ansehen** (Punkte 1–13, 17, 19, 25, 32): reicht für den Anfang alles außer Springen (3) und Benutzen (10).
2. **Harte Lücken** (fett): Springen/Landen, Benutzen/Aufheben, Trinken, Werkbank-Loop, Spieler-Treffer, Tod, Zustände, Sitzen/Schlafen. Davon füllt GASP 3, 10 (Interaktionen), 28, 31 (Smart Objects); der Rest kommt aus dem Lager (Quaternius CC0: Werkeln, Trinken, Sitzen) oder von AGLS/ACF (Treffer, Zustände).
3. **Ash-Sätze einziehen** (20, 21, 24, 16–18): Schwert, Faust, Bogen, Werkzeug nach H:\ASH (U5/U6), UMPS-Doppel dann ersetzen.
4. **Raus** (35): Schusswaffen, Zombies, Gleiten, Fahrzeuge; Löschfrage gesammelt am Schluss.

## Offen
- Welche Montage `DA_HoldableAnimSettings_MeleeAxe` und `_BuildHammer` heute abspielen, steht nur im Editor (Datenasset lesen).
- Lager-Clips (1879 FBX) sind nicht je Handlung sortiert; `docs/reference/animationen.md` und die Sichtungskarten helfen beim Suchen.
