# Bogen-Einstellrunde (18.10.)

S7even geht jeden Bogen, den Köcher und jede Haupt-Animation einzeln im Animationsfenster durch. Urteil je Punkt: **passt / falsch / später**, bei „falsch“ kurz dazuschreiben, was (z. B. „Griff 3 cm zu hoch“).

## Vorab: Bedienung

- **Animation öffnen:** Content Browser → Ordner `Ash/Characters/Animations/Bewegung/MH/Archer/` (Sprint, Schläge: `…/MH/Bogen/`, Leerlauf ohne Waffe: `…/Animations/Retargeted/`) → Doppelklick.
- **Bogen anhängen:** links im **Skeleton Tree** oben ins Suchfeld den Sockel-Namen tippen → Rechtsklick auf den Sockel → **Add Preview Asset** → im Suchfeld den Modell-Namen tippen → anklicken.
- **Bogen abnehmen:** der angehängte Bogen steht als Zeile unter dem Sockel → anklicken → **Entf**-Taste (oder Rechtsklick → Remove).
- **Sockel bewegen:** Sockel anklicken, im Bild **W** = verschieben, **E** = drehen. Achtung: **Strg+S im Animationsfenster speichert nur die Animation**, nicht den Körper mit den Sockeln – dafür *File → Save All* (Strg+Umschalt+S) oder Claude Bescheid geben.
- **Zeitleiste:** unten, mit der Maus ziehen oder Pause und Zahl eintippen.

**Wichtige Regeln**
1. **Jeder Bogen hat seinen eigenen Sockel** (seit 18.10. abends, Namen englisch): Hand `AshGrip_Bow_Hunter` / `_Wood` / `_Long` / `_Legend`, Rücken `AshHalter_Ruecken_Bow_Hunter` / `_Wood` / `_Long` / `_Legend`. Bogen an **seinen** Sockel hängen und nur diesen verschieben – die anderen bleiben, wie sie sind. Nur der Finger-Sockel `AshString_R` gilt für alle (mit dem Jagdbogen einstellen).
2. **Grundbogen** (`…_Wood` / `SM_xiwkeab_tier_1`) ist im Spiel auf 0,8 verkleinert, die Vorschau zeigt ihn 25 % größer. Nur die Griffstelle beurteilen, nicht die Größe.
3. In der Hand das **SK-Modell** nehmen (biegt sich, Sehne geht an die Finger), am Rücken das **SM-Modell**.
4. Nach jedem Block Claude Bescheid geben (Prüfung + Commit).

## Block A – Bogen in der Hand (Griff und Sehne)

Animation **`Bow_InPlace_Aim_Pull_MH`**, Zeitleiste auf **1,45 s** (volle Spannung). Danach jeweils kurz **`Bow_InPlace_Idle_Aim_01_MH`** (Zielen halten) öffnen.
Sockel: **`AshGrip_Bow_<Bogen>`** (linke Hand, je Bogen), **`AshString_R`** (rechte Finger, für alle).

| Nr. | Bogen (Modell) | So geht's | Erwartet |
|---|---|---|---|
| A1 | Jagdbogen **`SK_AshBow_Hunter`** | an `AshGrip_Bow_Hunter` hängen | Griff mitten in der Faust, Sehne läuft gerade nach hinten zu den Fingern, beide Arme gleich gebogen. Hier wird auch `AshString_R` eingestellt. **18.10.: passt** |
| A2 | Grundbogen **`SK_AshBow_Wood`** | an `AshGrip_Bow_Wood` hängen | wie A1 (Größe egal). **18.10.: Griff passt; Sehne knickte – behoben 18.10. abends (`bogen_rig.py`, a271360e0)** |
| A3 | Langbogen **`SK_AshBow_Long`** | an `AshGrip_Bow_Long` hängen | wie A1. **18.10.: zwei Sehnen – behoben (0ab69848d), passt**; Sockel hat S7evens Langbogen-Lage |
| A4 | Legendärer Bogen **`SK_AshBow_Legend`** | an `AshGrip_Bow_Legend` hängen | wie A1 (Startlage = Jagdbogen) |

**18.10. abends:** alle vier Hand-Sockel auf die Zuglinie gedreht (`check_bogen.py zuglinie_ausrichten`), Sehne läuft bei jedem Bogen gerade zu `AshString_R`. Block A fertig.

Danach den Jagdbogen wieder anhängen (für Block C und D).

## Block B – Rücken (Bogen und Köcher)

Animation **`A_Jess_Idle_MH`** (Leerlauf ohne Waffe, `…/Animations/Retargeted/`), danach zur Kontrolle **`A_Jess_Jog_F_MH`** (Laufen ohne Waffe).
Sockel: **`AshHalter_Ruecken_Bow_<Bogen>`** (je Bogen, Startlage für alle = bisherige Rücken-Lage), **`AshHalter_Ruecken_Koecher`** (Köcher). Den Bogen aus der Hand vorher abnehmen.

| Nr. | Modell | So geht's | Erwartet |
|---|---|---|---|
| B0 | Köcher **`SM_xjsjdis_tier_1`** (Quixel-Lederköcher, es gibt nur diesen einen) | an `AshHalter_Ruecken_Koecher` hängen, bleibt für B1–B4 dran | liegt flach am Rücken, nicht im Körper, Öffnung oben hinter der rechten Schulter |
| B1 | Jagdbogen **`SM_AshHunterBow`** | an `AshHalter_Ruecken_Bow_Hunter` hängen | liegt am Rücken, berührt Köcher, Kopf und Arme nicht, auch nicht beim Laufen |
| B2 | Grundbogen **`SM_xiwkeab_tier_1`** | an `AshHalter_Ruecken_Bow_Wood` hängen | wie B1 (Größe egal) |
| B3 | Langbogen **`SM_AshLongbow`** | an `AshHalter_Ruecken_Bow_Long` hängen | wie B1 (ist länger: Enden nicht im Boden, nicht durch den Kopf) |
| B4 | Legendärer Bogen **`SM_AshLegendBow`** | an `AshHalter_Ruecken_Bow_Legend` hängen | wie B1 |

**18.10. abends:** Block B fertig – Köcher und vier Bögen von S7even eingestellt, `ruecken_bogen` grün.

## Block C – Ziehen und Wegstecken (sichtbar / ausgeblendet)

Beide Bögen gleichzeitig anhängen: **`SM_AshHunterBow`** an `AshHalter_Ruecken_Bow_Hunter` und **`SK_AshBow_Hunter`** an `AshGrip_Bow_Hunter`, dazu der Köcher (B0). Die Marke gilt für alle Bögen; wer mag, prüft die anderen drei genauso mit ihren Sockeln. Die Vorschau zeigt immer beide. Wo das Spiel umschaltet, zeigt eine **Marke** auf eigener Spur im Bereich *Notifies* unter der Zeitleiste.

| Nr. | Animation | Marke (Spur) | Erwartet |
|---|---|---|---|
| C1 | **`Bow_InPlace_Equip_Quick_MH`** (Ziehen) | **`Bogen_Ruecken_aus_Hand_an`** bei 0,88 s | **bis zur Marke** sieht man im Spiel nur den Bogen am Rücken, **ab der Marke** nur den in der Hand. Genau an der Marke liegen beide Vorschau-Bögen übereinander, die linke Hand umfasst den Griff des Rücken-Bogens |
| C2 | **`Bow_InPlace_Unequip_Quick_MH`** (Wegstecken) | **`Bogen_Hand_aus_Ruecken_an`** bei 0,54 s | **bis zur Marke** nur der Bogen in der Hand, **ab der Marke** nur der am Rücken. An der Marke liegen beide übereinander |

Greift die Hand früher oder später zu: die Marke (die Raute auf der Spur) mit der Maus auf das richtige Bild ziehen, Strg+S. Claude überträgt die Zeit dann ins Spiel (`Tools/bogen_griff.py wechsel`). Passt die Lage nicht, obwohl die Zeit stimmt: den Rücken-Sockel des Bogens nachstellen (dann B neu ansehen).

**18.10. abends:** Block C fertig – Zieh-Marke von S7even auf **0,68 s** verschoben (vorher 0,88), Wegsteck-Marke bleibt 0,54 s; `bogen_griff.py wechsel` übertragen, `archer_ziehen` grün.

## Block D – Haupt-Animationen mit Bogen in der Hand

Jagdbogen **`SK_AshBow_Hunter`** an `AshGrip_Bow_Hunter`, Köcher an `AshHalter_Ruecken_Koecher`. Jede Animation öffnen und abspielen.
**Erwartet überall:** Griff bleibt in der Faust, der Bogen geht nicht durch Körper oder Kopf, die Sehne läuft nicht quer über den Körper, keine Sprünge.

| Nr. | Animation | Wofür im Spiel | Besonders achten auf |
|---|---|---|---|
| D1 | `Bow_InPlace_Idle_01_MH` | Stehen | rechte Hand am Pfeil |
| D2 | `Bow_InPlace_Walk_Fwd_MH` | Gehen | |
| D3 | `Bow_InPlace_Run_Fwd_MH` | Laufen | Hand hält den Pfeil ~9 cm hinter der Sehne (Vorschau zieht die Sehne mit, das Spiel noch nicht) |
| D4 | `Bow_Sprint_MH` (`…/MH/Bogen/`) | Sprint | |
| D5 | `Bow_InPlace_Crouch_Idle_MH` | Ducken, Stehen | Bogen nicht im Boden |
| D6 | `Bow_InPlace_Crouch_Fwd_MH` | Ducken, Gehen | |
| D7 | `Bow_InPlace_Idle_2_Aim_MH` | Bogen heben | |
| D8 | `Bow_InPlace_Idle_Aim_01_MH` | Zielen halten | Sehne an den Fingern |
| D9 | `Bow_InPlace_Aim_Pull_MH` | Spannen | Sehne folgt den Fingern, Arme biegen sich mit dem Zug |
| D10 | `Bow_InPlace_Shoot_2_Aim_MH` | Schuss | Sehne schnellt zurück |
| D11 | `Bow_InPlace_Walk_Fwd_Aim_MH` | Gehen beim Zielen | |
| D12 | `Bow_InPlace_Crouch_Aim_Pull_MH` | geduckt spannen | |
| D13 | `Bow_Dodge_F_01_MH` | Ausweichen | |
| D14 | `Bow_Hit_Reaction_F_01_MH` | Treffer | |
| D15 | `Bow_Death_01_MH` | Tod | |
| D16 | `Bow_Falling_Loop_Ash_MH` | Fallen | |
| D17 | `Bow_Melee01_MH` (`…/MH/Bogen/`) | Schlag 1 | |
| D18 | `Bow_Melee02_Light_MH` | Schlag 2 | |
| D19 | `Bow_Melee04_Light_MH` | Schlag 3 | |
| D20 | `Bow_Melee04_Hard_MH` | Schlag 4 (schwer) | |
| D21 | `Bow_Melee05_Hard_MH` | Schlag 5 (schwer) | |

## Danach (Claude)

- Block A/B geändert: `check_bogen.py sehne_vorschau` (misst die Zuglänge neu, ggf. `bogen_griff.py sehne --zug=`), `sehne`, `ruecken_bogen`.
- Block C geändert: `bogen_griff.py wechsel`, dann `check_bogen.py archer_ziehen`.
- Sehne Grundbogen (Knick) und Langbogen (zweite Sehne): Modelle in `Tools/blender/bogen_rig.py` richten.
- Danach: Unterarm-Umverteilung (Drall ins Handgelenk, Testkopien in `Ash/Dev/Drall_Test/`) zuerst an einigen Ziel-Animationen (S7even 18.10.).
- „falsch“ in Block D: Animation verfeinern (nächster Schritt).
