# Plan: Schwert auf BCD umbauen (Schwert-Kapitel, Teil 3)

Stand 23.10.2026 abends. Anlass: S7even „der Style der Bewegungen sieht nicht gut aus“ (9CG leicht, tänzelnd). Kubold
gesichtet ([Seite](https://claude.ai/artifact/55Kj3y1Wr1KPZeAKpE75r2)), dann S7even: „im Lager liegt BCD Anims, die sind gut … bau sie
ein“ ([Seite](https://claude.ai/artifact/PZqfnKCeSuX5K7yUcTSs8k), keine Einzelwahl → Claude wählt). Freigabe: „Dann bau sie ein, wenn der
Editor frei ist“. Rücksprung: Git-Tag `vor-schwert-bcd`.

## Entwurf (kurz)
- **Tasten:** Strg = Block. Linksklick = leichte Kombo. Rechtsklick = schwere Kombo, gedrückt halten = aufladen.
- **Quelle:** BCD All Animations Bundle (Bacengdu), Paket CoolSword V3 (`Anim_CS3_*`, Root-Motion-Fassungen), UE4-Mannequin,
  Umrechner `RTG_AshAuto_Fight_To_MH` (wie Faust). Lizenz: ❓ ohne Kaufnachweis, in `lager-lizenzen.md`.
- **Rollen (AC_AshKampf):**

| Rolle | Index | Clip | Weg |
|---|---|---|---|
| W1–W4 leichte Kombo | 19–22 | Combo_C01, Combo_C02, Combo_A02, Combo_C03 | 39–49 cm |
| WH, WH2, WH3 schwere Kombo | 23, 26, 27 | Combo_B01, Combo_B02, Combo_B03 | 4–56 cm |
| WLauf Lauf-Angriff | 24 | Combo_D01 | 241 cm (höchstens 3,3 m) |
| WKonter | 25 | Combo_A03 | 75 cm |
| Stehen / Kampfbewegung | – | Idle; Walk/Run in 8 Richtungen | – |

- **Aufladen:** Rechtsklick gehalten → der schwere Hieb hält kurz vor dem Treffer-Moment an (Lade-Punkt je Rolle), höchstens
  1,5 s; Loslassen oder Ende der Ladezeit → Hieb läuft weiter. Schaden × (1 + Ladeanteil), also bis doppelt. Haltepunkt läuft über eine
  replizierte Variable, jeder Rechner hält seine Montage an (Koop).
- **Bleibt 9CG:** Block-Schleife, Parade, Block-Treffer, Ziehen/Wegstecken (BCD hat das nicht). Hinrichtung/Schleich bleiben gepaart.
- **Griff:** Hand-Sockel `AshGrip_Sword_*` aus dem BCD-Sockel `S_SwordV3_R` (Lage des BCD-Schwerts in der Hand), Hüfte unverändert.

## Schritte (Fortschritt)
- [x] 1. Lager: `BCD_Anims` als ganzes Paket nach `/Game/Vendor/BCD_Anims` (ohne Fenster), Materialprüfung, robocopy nach Ash,
      `check_vendor_migration`, Eintrag `vendor-migrationen.md`.
- [x] 2. `schwert_kampf.py`: Quelle BCD (Wörterbuch `A`, Quell-Modell/Umrechner je Paket), neue Rollen WH2/WH3, Teil `griffbcd`;
      `umrechnen`, `zeilen`, `marken`, `zeilen`, `schwung`, `werte`, `pruefen`.
- [x] 3. `add_kampf.mjs`: Schwert-Kette mit schwerer Kombo (23 → 26 → 27), Aufladen (`SchwerLos`, `LadeTick`, Halten in `KameraTick`);
      `fix_mallet_toggle.mjs`: Loslassen mit Schwert → `SchwerLos`.
- [x] 4. Kampfbewegung: `schwert_kampf.py bewegung` auf BCD Walk/Run, Stehen = BCD Idle.
- [x] 5. Prüfungen: `pruefen`, `schwert_kampf_bew`, `schwert_rechts_bew` (+ Aufladen), `schwert_lauf_bew`, `faust_haltung_bew`, Bildserie.
- [x] 6. Anleitung §50, Handtest, STAND, Commit.

## Ergebnis (23.10. abends)
- Alle Schritte erledigt. Lade-Punkt = Scheitel des Ausholens (höchste Schwerthand vor dem Schwung; erster Ansatz „0,12 s vor dem Schwung“ hielt mitten im Abwärtsschlag). Anhalten mit `MontagePause`/`MontageResume` – Tempo 0 ließ die Montage nach langem Halten kurz nach dem Loslassen verschwinden.
- Prüfungen PASSED: `pruefen`, `schwert_kampf_bew`, `schwert_rechts_bew`, `schwert_lauf_bew`, `schwert_laden_bew` (neu), `faust_haltung_bew`, `faust_kombo_bew`, `faust_block_bew`; Bildserie `schwert_serie_bew`.
- Offen: Handtest; Block/Parade/Ziehen weiter 9CG (BCD hat keine), Klinge dort mit BCD-Griff prüfen; Lade-Rückmeldung (Ton, Glühen) fehlt.
