# Plan: Schwert, Teil 2 – Kampf auf Faust-Niveau mit dem 9CG-Paket (Nacht 22./23.10.2026)

Entwurf: [2026-10-21-schwert-design.md](../../archiv/vor-umps/superpowers/specs/2026-10-21-schwert-design.md). Freigabe S7even 22.10. nachts („passt, lets cook“) mit
den Vorschlägen aus dem Chat: Kombo 05, schwerer Schlag, Block/Block-Bruch wie Faust, Parade 0,2 s + Konter, Ziehen aus 9CG,
Wurzelweg je Schlag höchstens 1,5 m, gilt für alle Schwerter. Teil 1 (Gegenstände) ist fertig: [Plan Teil 1](2026-10-21-schwert.md).

## Ziel
Das Einhand-Schwert kämpft über denselben Ash-Baustein wie Faust und Bogen (`AC_AshKampf`): Linksklick leichte Kombo, Rechtsklick
schwerer Schlag, Strg Block mit Parade und Konter, Block-Bruch, Lauf-Angriff, Hinrichtung vorn/hinten und Schleich-Angriff aus dem
9CG Sword Animation Pack, umgerechnet auf den MetaHuman.

## Voraussetzungen
- 9CG-Paket in Ash unter `/Game/Vendor/SwordAnimations9CG` (git-ignoriert), Quelle `Animations/Sequence2` (UE5-Manny).
- Ash-Editor offen, Englisch, kein Play. Über Nacht keine Play-Prüfungen (Bildschirm-Regel); nur Prüfungen ohne Play.
- Tag `vor-schwert-teil2` (lokal).

## Aufgaben
1. **Umrechnen** (`Tools/archiv-altes-ash/schwert_kampf.py umrechnen`): Rollen-Clips mit `RTG_AshManny_To_MH` (wie Essential-Bogen) nach
   `/Game/Ash/Characters/Animations/Kampf/Schwert`, Namen `A_Ash_Sword_<Quellname>`. Schleifen (Block, Haltung) mit Root Lock.
2. **Zeilen** (`zeilen`): `Faust_W1..W4` (Combo_Attack_05_01..04), `Faust_WH` (Power_Attack_End), `Faust_WLauf` (Run_Attack_01),
   `Faust_WKonter` (Parry_Counter_Attack_R), Oberkörper-Fassungen `_Oben`, `Faust_WBlockTreffer` (Block_Hit);
   ESRPG-Zeilen `Attack_Sword_ExecVorn/ExecHinten/Schleich` auf Execution_01/02/03.
3. **Marken** (`marken`): Zustände + TraceDamage auf dem Schwung-Moment (Muster `kampf_setup.py marken`).
4. **Werte** (`werte`): `AC_AshKampf`-Felder um die Rollen 19..25 verlängern (ohne die Faust-/Bogen-Werte anzufassen), Wurzelweg
   stauchen (W 60 cm, WH 90 cm, WLauf 330 cm, WKonter 60 cm), Block-Treffer-Zeile für Haltung SWORD.
5. **Logik** (`Tools/archiv-altes-ash/add_kampf.mjs schwert`, `Tools/archiv-altes-ash/fix_mallet_toggle.mjs`): NaechsteRolle mit Schwert-Kette, AshFaustAngriff auch
   mit Schwert (außer Hinrichtung/Schleich), Rechtsklick mit Schwert = Schwer, Strg-Block mit Schwert, Block- und Haltungs-Animation je Waffe.
6. **Ziehen** (falls Zeit): 9CG-Übergänge als Zieh-Clips der Schwerter.
7. **Prüfen ohne Play**, Handtest-Liste ergänzen, Abschluss (Bericht, STAND, Anleitung, esrpg-changes).

## Stand
- 23.10. nachts: Aufgaben 1–5 und 7 gebaut, Aufgabe 6 (Ziehen) mit Kandidat 26 statt 9CG; Hinrichtung/Schleich bleiben auf den bisherigen
  Clips. Prüfungen ohne Play grün, Play-Prüfungen und Handtest offen → [Nachtbericht](../../archiv/vor-umps/analysis/2026-10-23-schwert-teil2-nachtbericht.md).
