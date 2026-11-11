# Nachtbericht: Schwert Teil 2 – Kampf mit dem 9CG-Paket (22./23.10.2026)

Plan: [2026-10-23-schwert-teil2.md](../../../superpowers/plans/2026-10-23-schwert-teil2.md). Freigabe S7even 22.10. nachts („passt, lets cook“).
Über Nacht ohne Play-Prüfung gebaut (Bildschirm-Regel). Einstellungen: Anleitung §50. Handtest: [schwert-handtest.md](../../../tests/schwert-handtest.md) Punkte 10–20.

## Gebaut
- **Paket nach Ash:** 9CG Sword Animation Pack im Lager nach `/Game/Vendor/SwordAnimations9CG`, dann nach Ash (1253 Dateien, Prüfung ohne
  Fehler bis auf zwei Demo-Hinweise). Essential Sword & Shield (für das Ziehen) ebenfalls nach Ash (447, PASSED). Vendor ist git-ignoriert.
- **21 Clips auf den MetaHuman** (`Characters/Animations/Kampf/Schwert/A_Ash_Sword_*`, Umrechner `RTG_AshManny_To_MH` wie beim Essential-Bogen),
  Werkzeug `Tools/archiv-altes-ash/schwert_kampf.py` (04d185cba).
- **Kampf über `AC_AshKampf`** wie Faust und Bogen: Rollen 19–25 (W1–W4 Kombo 05, WH schwerer Schlag, WLauf, WKonter), Zeilen `Faust_W*`
  mit Oberkörper-Fassungen fürs Laufen, Treffer-Marken auf dem Schwung-Moment, Wurzelweg gestaucht (leicht ≤ 1 m, schwer 1,2 m, Lauf 3,3 m),
  Faktor/Ausdauer, Block-Treffer-Zeile für die Haltung SWORD (04d185cba).
- **Eingaben mit Schwert:** Linksklick → `AshFaustAngriff` → leichte Kombo (außer Hinrichtung/Schleich), Rechtsklick → schwerer Schlag
  (ESRPG-Funktion `TryHotbarSlotSubInteraction_Server`, reference/esrpg-lehren.md), Strg → Block wie Faust (04d185cba).
- **Kampfhaltungs-Tick** bricht Schwert-Block und -Kombo nicht mehr ab; Block-Optik mit Schwert = 9CG-Block-Schleife im Kanal UpperBody
  (6b09d5bad). Schwert-Konter startet auch aus dem gehaltenen Block (e297243fb).
- **Ziehen/Wegstecken** an der linken Hüfte im Stand mit Kandidat 26 (ESS `SSH_Sword_Unsheathe/Sheathe_Hip`), Halter-Index 12/13, betrifft nur
  die vier Schwerter (6b09d5bad, 6c8838544).
- **Schwung-Ton** (Realistic Sword Swoosh) in allen Schwert-Schlägen (c8f2b90fb).
- **Prüfungen ohne Play:** `schwert_kampf.py pruefen` PASSED, `bewegung_setup.py aktionen_pruefen` OK, `halterung_pruefen` OK.
  Play-Prüfungen 23.10. früh (Bildschirm an): `schwert_rechts_bew`, `schwert_kampf_bew`, Gegenprobe `faust_block_bew`, `faust_kombo_bew` – alle PASSED.

## Entscheidungen
- Eigener Bau statt Gerüst (S7even 22.10.: Hyper nicht, ACF zu teuer). Paket: 9CG (von S7even gekauft).
- Schwert-Tasten wie Faust: Rechtsklick = schwerer Schlag, Strg = Block. Der alte ESRPG-Rechtsklick-Block fürs Schwert entfällt.
- **Hinrichtung und Schleich-Angriff bleiben auf den bisherigen Clips:** Sie sind mit den Opfer-Animationen der Gegner aus demselben Paket
  gepaart, der Schleich-Angriff braucht seine Treffer-Marke. Die 9CG-Hinrichtungen samt Opfer-Clips (`Execution_Target_*`) liegen bereit.
- **Ziehen mit Kandidat 26 statt 9CG:** Die 9CG-Übergänge „normal ↔ Kampf“ sind keine Zieh-Animationen. Gemessen: Die rechte Hand bleibt vor
  dem Körper, im Paket trägt die Figur das Schwert immer in der Hand. ESS hat keinen Kaufnachweis → vor dem Release kaufen (ab 34,99 $).
- Schwerer Schlag ohne Aufladen (ein Klick = `Power_Attack_End`); Aufladen per Halten kommt, wenn die Taste losgelassen erkannt wird.

## Gelernt
- 9CG-Hiebe sind sehr schnell: Schwung bei 0,1–0,25 s, danach langer Ausklang. Kombo-Fenster ab 55 % passt dazu, wirkt aber evtl. träge →
  `WEITER_AB` im Handtest beurteilen.
- `copy_anim_notifies` + Zustands-Marken wie beim Faustkampf funktionieren auch für 9CG.
- Einzelne `rename_directory` im Lager scheitern an Paketen mit Karte; ein einziger `rename_assets`-Aufruf ohne die Karte geht.
- `kampf_setup.py werte` schreibt `AC_AshKampf`-Felder nur bis Rolle 18 – danach `schwert_kampf.py werte` wiederholen (im Skript vermerkt).

## Fehler
- Lager-Editor abgestürzt (22.10. abends, Testfigur im Lager, vor dem Plan-Wechsel): per Python kopierte Karte direkt danach mit `load_level`
  geöffnet → „World Memory Leaks“. Karten nie per `duplicate_asset` kopieren und gleich öffnen.
- `fix_mallet_toggle.mjs`: erster Lauf mit einer fehlenden Klammer → `write_graph_dsl` brach ab, die Rechtsklick-Funktion war für Minuten leer.
  Sofort neu geschrieben und gegengelesen (Hammer-Menü, Baumenü, ESRPG-Weg sind wieder drin).
- Erster Entwurf stellte Hinrichtung/Schleich auf 9CG um – `aktionen_pruefen` schlug an, zurückgestellt (6c8838544).
- `halterung_pruefen` war seit der Namensordnung 20.10. für die Bogen-Zieh-Clips falsch (prüfte `Bow_*`), mitkorrigiert.

## Nachtrag 23.10. mittags (Überarbeitung)
- Griff und Hüfte nach dem 9CG-Waffenknochen `weapon_r1`, Ziehen/Wegstecken 9CG statt ESS (a8bac7343) – die Entscheidung „Ziehen mit Kandidat 26“ oben ist damit überholt.
- S7even: bei 9CG bleiben, ruhigste Clips. Leichte Kombo jetzt `Combo_Attack_Wave_05_01…04`, schwerer Schlag `Combo_Attack_03_03` (statt `Power_Attack_End`, das 3 m hoch sprang). Kampfhaltung (Kanal Shooting) startet 0,25 s vor Schlag-Ende neu, damit der Oberkörper nicht zurück in die Einhand-Haltung fällt.
- Block nachgemessen: Waffenknochen in allen Block-Clips fest an der Hand, Klingenrichtung nach dem Umrechnen auf 1° gleich – die hängende Deckung (Griff vor der Brust, Klinge schräg nach unten) ist so im Paket.
- Play-Prüfungen `schwert_kampf_bew`, `schwert_rechts_bew` erneut PASSED.
- **Kampfbewegung mit Schwert gebaut** (S7even: „zuerst die 9CG-Kampfbewegung für die Beine“): 17 Clips `Walk_Combat`/`Run_Combat` (8 Richtungen, gemessen: Richtung ±2°, Tempo 162–546 cm/s) + `Run_Fast_Combat` → `BS_Ash_Sword_Combat`; Schalter `AshSchwertBeine` in `ABP_AshFigur` hinter der Sitz-Weiche, vor dem Faust-Schalter; mit Schwert auch beim Seitwärtslaufen (Block) der GASP-Zweig mit ganzem Körper aus 9CG statt Simple-Survival-Einhand. Neue Prüfung `schwert_lauf_bew` PASSED (Stand, vorwärts 515 cm/s, seitwärts im Block 90°, aus nach dem Wegstecken). Falle: Nahkampf-Banditen im Testgelände laufen beim Ausrüsten heran und blockieren die Kapsel → Prüfung entfernt die Gegner zuerst.

## Offen
- **Handtest** (Punkte 10–19); Play-Prüfungen sind PASSED (23.10. früh).
- **Binär gespeichert, aber nicht committet:** `AC_AshKampf`, `AC_AshHolster`, `BP_AshPlayerCharacter`, `DT_AshAnimations_Player`,
  `BP_PlayerManagerComponent` – sie enthielten schon vorher fremde, nicht committete Änderungen anderer Chats. S7even entscheidet, wann
  sie zusammen committet werden.
- Kampfbewegung mit Schwert: gebaut (Nachtrag). Offen: Start-/Stopp-Schritte und Drehen auf der Stelle mit Schwert (9CG hat Start/Stop je Richtung), Tempo im Block (läuft wie ohne Block 515 cm/s).
- Schwerer Schlag aufladen (Halten/Loslassen), 9CG-Hinrichtungen mit Opfer-Clips, Wumms-Werte fürs Schwert (Rückstoß, Taumeln) beurteilen.
- Sockel an Hand und linker Hüfte ausrichten (Skill Schritt 11a, S7even), ESS-Zieh-Clip: endet in Schild-Haltung des linken Arms.
- ESS und Kubold-Pakete vor dem Release kaufen oder ersetzen.
