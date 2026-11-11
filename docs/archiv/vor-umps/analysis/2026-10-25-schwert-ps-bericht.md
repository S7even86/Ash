# Bericht: Schwert-Steuerung aus Powerful Sword (25.10.2026)

Chat „Schwert-Steuerung PS“, Umsetzung von [Plan 2026-10-25-schwert-ps-bewegung](../../../superpowers/plans/2026-10-25-schwert-ps-bewegung.md).
Handtest: [tests/2026-10-25-schwert-ps-handtest.md](../tests/2026-10-25-schwert-ps-handtest.md), Seite https://claude.ai/artifact/FFHQHMJHmWpU9H897FymR9.

## Gebaut
- **Aufgabe 1 (Paket):** schon erledigt vom Chat „Kampfsteuerung Nahkampf“ (Commit d23b6681e): Combat Master liegt im Lager und in Ash unter
  `Vendor/CombatMasterAnimBundle`, Migrationsprüfung grün. Offen: die Lager-Figuren HS1/HS2/PS mit Play prüfen (Lager war zu).
- **Aufgabe 2 (Test-Figur):** Satz 19 „Powerful Sword“ in `Tools/archiv-altes-ash/anim_testsaetze.py` (Tempo fest 150/350/750, Schritt ungestaucht).
  Der Satz nutzt jetzt den Spiel-Bewegungsraum, BCD V3 (Satz 1) bekommt einen eigenen. `add_animtest.mjs figur`: `SatzSetzen` setzt
  das Satz-Tempo auch in `AshSchwertTempo*`.
- **Aufgabe 3 (Steuergefühl):** neue Funktion `BP_AshPlayerCharacter.AshSchwertSteuer` (`add_kampf.mjs schwert_steuer`), Aufruf am Ende
  von `AshKomboLenken` (`bewegung_abp.mjs kombo_lenken`). Bewegungsraum mit Wrap Input und Glättung 0,1/0,12 s.
- **Aufgabe 4 (echte Figur):** `schwert_kampf.py` Teil 4: PS-Clips A1–A4, C1–C4, Stehen, Gehen/Joggen in 8 Richtungen; neue Rolle 28
  WH4 (`NaechsteRolle` in `add_kampf.mjs schwert5`); Teil `griffps` legt die Hand-Sockel nach dem PS-Sockel; Tabellen-Sicherung
  `DT_AshAnimations_Player_vor_ps.csv`, Sockel-Sicherung `schwert_sockel_vor_ps.json`.
- **Prüfungen:** neu `schwert_ps_bew`; grün: schwert_ps, schwert_lauf, schwert_sprint, schwert_griff, schwert_kampf, schwert_rechts,
  schwert_laden, faust_kombo, normal, stand_ohne_bild, animtest, animtest_alle (Sätze 1 und 19), check_weapons nahkampf; Bildserie
  schwert_serie_bew. Klingen-Richtung PS-Mannequin gegen Ash in Stehen, A1 und C4 gerechnet: 0,0° Abweichung.

## Entscheidungen
- S7even: C4 als vierter schwerer Hieb (neue Rolle statt bei C1–C3 zu bleiben).
- S7even: Schritt nach vorn der PS-Hiebe nicht stauchen, „ganz lassen wie im Lager“ (A1 1,8 m, C4 3,5 m).
- Claude: Gehen vorn-rechts weggelassen, weil der Clip schon in der Quelle geradeaus läuft (Wurzel 0°, 119 cm/s); in der Lager-Figur
  steckt er bei 45°. Die Test-Figur zeigte ihn bis zur Umstellung auf den Spiel-Bewegungsraum.
- Claude: im Sprint dreht die Figur in die Laufrichtung (wie bisher in Ash, die Kampfhaltung endet dort auch); sonst zur Kamera.
- Claude: Hand-Griff auf den PS-Sockel umgestellt, weil die PS-Hiebe für diesen Griff gemacht sind (23° anders als BCD).

## Gelernt
- Die Test-Figur erbt von der echten Figur: jede neue Steuer-Funktion dort wirkt auch in der Test-Figur und überschreibt das Satz-Tempo,
  wenn `SatzSetzen` es nicht mitsetzt.
- Mit weicherem Bremsen rollt die Figur nach einem Sprint ~2,8 m aus: Prüfungen mit festem Laufweg (Tor der Test-Ecke bei y 27,5 m)
  und Umsetzen nach einem Sprint brauchen `stop_movement_immediately` oder kürzere Wege.
- `AshGehen` und `Energy` lassen sich in Play nicht mit `set_editor_property` setzen: Geh-Taste über `AshGehenTaste`, Ausdauer durch
  weniger Klicks schonen (leicht 4 × 8 + schwer 4 × 15 passen in 100).

## Fehler
- Ein Sammel-Ersetzen in `check_gasp_bewegung.py` setzte einen Kommentar in eine Klammer → Syntaxfehler, Lauf ohne Urteil; behoben.

## Offen
- Handtest S7even (16 Punkte), offene Frage Drehung 540°/s oder sofort.
- Lager-Figuren HS1/HS2/PS nach dem Paket-Umzug mit Play prüfen.
- Binärdateien gespeichert, nicht committet (fremde Änderungen): `BP_AshPlayerCharacter`, `AC_AshKampf`, `DT_AshAnimations_Player`,
  `BS_Ash_Sword_Combat`, `SKM_MH_Ash_M_BodyMesh` (Sockel), Test-Figur und `DT_AshAnimTest`, neue Clips unter `Kampf/Schwert` und `Dev/AnimTest`.
- Lizenz Combat Master ❓ (kein Kaufnachweis) – vor dem Release klären.
