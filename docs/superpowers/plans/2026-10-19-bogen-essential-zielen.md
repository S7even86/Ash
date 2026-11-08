# Plan: Zielen und Spannen neu mit Essential Bow (19.10.2026)

## Ziel
Zielen, Ziehen, Halten, Lösen und Nachladen des Spielerbogens laufen über die Clips des Essential Bow and Arrow Animation Pack statt über
Archer-Clips plus Laufzeit-Tricks. Damit verschwinden S7evens vier Punkte vom 19.10.: linke Hand zu hoch, Pfeil aus dem Nichts und verdreht,
Sehne nicht an der Hand, Arm ungespannt durchgestreckt. Bewegung (Laufen, Ausweichen, Treffer, Tod, Drehen) bleibt Archer Animset Pro.
Grundlage: [essential-bow-abgucken.md](../../reference/essential-bow-abgucken.md), Befund [Umrechner-Probe](../../analysis/2026-10-19-umrechner-probe-arme.md).

## Voraussetzungen
- Paket liegt in `Ash/Content/Vendor/EssentialBowAndArrow` (19.10., Prüfung sauber).
- **Entscheidung S7even 19.10. (wie die Demo):** gezielter Schuss = **Stil A** (rechte Taste zielen, linke ziehen/lösen);
  **Schnellschuss aus der Hüfte = Stil C** auf Linksklick ohne Zielen; der Bogen-Schlag (Kombo B1–B3) wandert auf die Nahkampf-Taste.
  Stil B bleibt ungenutzt.
- Umrechner UE5-Manny → MetaHuman: `RTG_AshManny_To_MH` (IK_AshManny, 4 IK-Ziele) – die Bogen-Knochen `bow`, `bow_string`,
  `arrow_bow_string`, `arrow_hand_r` des Pakets haben keine Kette und werden ignoriert.
- Ash-Editor offen, kein Play; jede Aufgabe ein Bauschritt mit Prüfung und Commit (Lehre Bogen-Chat: halbe Bauschritte, Speichern prüfen).

## Aufgaben

### 1. Umrechnung der Zielen/Spannen-Clips (ohne Logik)
Schritte: `bogen_setup.py essential_umrechnen` – aus `Animation/UE5/Sequence/Draw` Stil A stehend und geduckt
(`Aim_A_Begin/Loop`, `Draw_A_Begin/Loop`, `Release_A`, `Reload_Back`, die `Crouch_`-Gegenstücke) sowie aus `Sequence/Aim_Offset/Additive`
die 15 Zielversatz-Posen `AimOffset_Aim_A_*` und `AimOffset_Draw_A_*` (+ Crouch) mit `RTG_AshManny_To_MH` nach
`Ash/Characters/Animations/Bewegung/MH/EssentialBow/<Name>_MH` (Batch in Häppchen, kein Überschreiben vorhandener Dateien).
Zielversätze als `AO_AshEssential_Aim_<St|Cr>`, `AO_AshEssential_Draw_<St|Cr>` neu anlegen (additiv zur jeweiligen Loop-Grundpose).
Prüfung: `umrechner_probe.py`-Messung je Clip (Ellbogen, Hand, Drall) gegen die Quelle; Drall des Unterarms in `Draw_A_Loop` messen – nur bei
> 50° die Umverteilung `bogen_drall.py` anwenden. Bilder Quelle/MH nebeneinander (zielen, gespannt, nachladen) ans Handy.
Commit: „Bogen: Essential-Bow-Clips Stil A auf den MetaHuman umgerechnet“.

### 2. Sehne, Biegung, Pfeil auf die neuen Haltungen einstellen
Schritte: in `Draw_A_Loop_MH` die Lage des Finger-Sockels `AshString_R` gegen die Zuglinie je Bogen messen (`check_bogen.py sehne_alle`),
`StringFull` je Bogen neu setzen; in `Aim_A_Loop_MH` muss die Sehne ruhen und der Pfeil am Hand-Sockel auf dem Bogen liegen
(`pfeil_lage` grün). Hand-Sockel `AshGrip_Bow_*` nur drehen, wenn die Zuglinie sonst nicht durch die Finger läuft (`zuglinie_ausrichten`).
Prüfung: `sehne_alle`, `pfeil_lage`, `biegen` grün in beiden Haltungen.
Commit: „Bogen: Sehne/Biegung/Pfeil auf Essential-Haltungen“.

### 3. Anim-Blueprint: Zustände auf die neuen Clips
Schritte (`add_bogen.mjs essential_abp` + `bogen_setup.py essential_zeilen`):
- Zeilen in `DT_AshAnimations_Player` (Kanal UpperBody): `Ash_Bogen_Zielen_Start` (Aim_Begin 0,33 s), `Ash_Bogen_Zielen` (Aim_Loop,
  Schleife), `Ash_Bogen_Spannen` (Draw_Begin 0,5 s), `Ash_Bogen_Halten` (Draw_Loop, Schleife), `Ash_Bogen_Schuss` (Release 1,0 s),
  `Ash_Bogen_Nachladen` (Reload_Back 1,0 s), je stehend und geduckt. Die Archer-Zeilen `Ash_Bogen_Archer_*` bleiben vorerst als Rückfall.
- Zielversatz-Knoten in `ABP_AshFigur` auf `AO_AshEssential_Aim/Draw` umhängen (Wahl nach Zustand: 2 = Aim, 3/4 = Draw), die Archer-
  Zielversätze nur noch für die Bewegungs-Mischräume `BS_AshArcher_StZiel/CrZiel` (Beine).
- Oberkörper-Schicht wie bisher (Layered blend per bone ab `spine_01`), Übergänge 0,2 s.
Prüfung: Montagen laufen in der Reihenfolge Zielen_Start → Zielen → Spannen → Halten → Schuss → Nachladen → Zielen ohne Loch;
`check_bogen.py kern` grün (Zustände 0–4, Schuss, Abbruch).
Commit: „Bogen: Anim-Zeilen und Zielversätze aus Essential Bow“.

### 4. AC_AshBogen: Ablauf und Zeiten
Schritte (`add_bogen.mjs essential_ablauf`, Server-Bauteil, repliziert wie bisher über `Zustand`):
- Zustand 2 (zielen): `Zielen_Start` einmal, dann `Zielen`; Pfeil sichtbar ab Zustand 2 (kein Einblenden „aus dem Nichts“ mehr beim Spannen).
- Zustand 3 (spannen): `Spannen` 0,5 s; der Spann-Anteil `SehneZug` folgt der Montage-Zeit (0 → 1), nicht mehr einer eigenen Uhr;
  Abbruch unter 0,25 wie bisher.
- Zustand 4 (gespannt): `Halten` als Schleife; Zittern und Kamera-Ruck bleiben.
- Lösen: `Schuss`; Pfeil fliegt bei 0,10 s der Montage (Ton-Marke „Schuss“ mit), Pfeil-Modell an der Hand ab da unsichtbar.
- Neu Zustand 6 (nachladen): `Nachladen` 1,0 s nach dem Schuss, Pfeil-Modell ab 0,5 s wieder sichtbar, Köcher-Zahl −1 bei 0,5 s; bei leerem
  Köcher kein Nachladen, zurück in Zustand 1; rechte Taste losgelassen während Nachladen → nach Ende Zustand 1.
- Stellknöpfe: `SehneHand` auf 0,0 (Griff aus; bleibt als Feinkorrektur bis 3 cm wählbar), `AshEllbogenRot` auf 0 (keine Beugung),
  Drall-Knoten bleibt auf 0.
Prüfung: `check_bogen.py eingriffe_bild` (Ellbogen zielend 40–60°, gespannt 40–60°, Hände zielend 70–80 cm, gespannt ≥ 85 cm),
`sehne` (< 3 cm am Finger-Sockel), `pfeil_lage`, `maus_gespannt`, `zittern`, `kamera_lang`; Koop `koop_r1` (Gast sieht Nachladen).
Commit: „Bogen: Zielen/Spannen/Nachladen über Essential-Clips in AC_AshBogen“.

### 5. Kamera und Bogen-Neigung (S7evens Punkt 1)
Schritte: Zielversatz-Neigung gegen Kamera-Neigung messen (`check_bogen.py` neuer Teil `neigung`: Bogen-Achse vs. Kamera-Pitch bei
−20°, 0°, +20°); Abweichung > 5° → Zielversatz-Spanne in `AO_AshEssential_*` anpassen. Schulter-Versatz der Kamera beim Zielen mit dem
Richtwert des Pakets (160, 100, 50) gegen unseren vergleichen, Entscheidung S7even am Bild.
Prüfung: `neigung` grün, Bild aus Spielersicht wie S7evens Screenshot vom 19.10.
Commit: „Bogen: Neigung und Schulterkamera beim Zielen“.

### 6. Aufräumen und Handtest
Schritte: Archer-Zeilen `Ash_Bogen_Archer_Spannen/Halten/Schuss_*` und `Bow_InPlace_Aim_Pull_Halten_MH` erst nach S7evens Abnahme
entfernen; Handtest-Seite um Gruppe „Essential Zielen“ ergänzen (Punkte 1–4 vom 19.10. als je ein Prüfpunkt, dazu Nachladen, geduckt,
Koop); Anleitung §41.3 (neue Waffe) um den Clip-Satz ergänzen.
Prüfung: alle Bogen-Prüfungen grün (`check_bogen.py` Teile kern, bewegung, schlag, sehne, pfeile, koop_r1).
Commit: „Bogen: Essential-Zielen Handtest-Liste, Archer-Reste entfernt“.

### 7. Nahkampf wie im Paket (S7even 19.10.: Taste F, Fackel auf T, Kombos)
Schritte: Attack_01..05 umrechnen (`essential_umrechnen`), `kampf_setup.py` B1–B5 auf die Essential-Clips (marken, werte, einstieg),
`DefaultInput.ini`: AshLight = T, AshNahkampf = F; `add_bogen.mjs nahkampf` (BgSchlag/BgServerSchlag/BgSchlagTaste, Figur AshNahkampfTaste
+ Tasten-Knoten – braucht einen Editor-Neustart, damit die Aktion bekannt ist), `ash_rpc.mjs … BgServerSchlag`.
Prüfung: `check_bogen.py schlag`, `schlag_kombo_ziel`, `schlag_lauf` (Taste F statt Linksklick), Koop: Gast schlägt über den Server.
Commit: „Bogen: Nahkampf-Kombo aus Essential auf Taste F, Fackel auf T“.

### 7b. Handtest-Befunde 19.10. nachmittags (gebaut)
Schuss-Kombo auf Linksklick (Range Combo des Pakets: Attack_10 → 13 → 14, Pfeil zur Marke Shoot_Arrow), Nahkampf-Kette wie der
Melee-Automat des Pakets (01 → 02 → 05 → 07 → 09_RM2 Salto), Griff-Sockel aus dem Bogen-Knochen des Pakets (`griff_paket.py`, danach
`zuglinie_essential`), Melee-Versatz des Bogens bei den Schlägen. Zustandsautomat des Pakets per `ObjectIterator` gelesen
(AnimStateNode/SequencePlayer; Übergänge sind nicht lesbar – Reihenfolge nach Zustandsnamen).

## Abschluss
- STAND.md: Bogen-Kapitel-Zeile auf „Zielen/Spannen Essential Bow, Handtest offen“, Punkte 1–4 als Handtest-Punkte.
- Bericht `docs/archiv/vor-umps/analysis/2026-10-19-bogen-essential-abschluss.md` (Gebaut, Entscheidungen, Gelernt, Fehler, Offen).
- Offen danach: Stil B/C als Spielerwahl (später), Nachladen aus Hüftköcher (nur falls Köcher an die Hüfte wandert), Bogen-Nahkampf aus
  `Sequence/Attack` prüfen (Kombo B1–B3 heute Archer).
