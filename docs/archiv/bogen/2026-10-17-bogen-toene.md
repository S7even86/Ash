# Bogen-Töne: Stand und Einkaufsliste (17.10.2026)

Bogen-Kapitel Task 11. Alle Töne kommen derzeit aus ESRPG (`/Game/EasySurvivalRPG/Audio/Sounds/Interactions/...`).
Treffer-Töne je Fläche stellt `Tools/ash_tables/ash_pfeil_treffer.csv` ein (danach `bogen_setup.py werte` + `speichern`).

## Schon passend (ESRPG, bleibt)

| Moment | Ton | Wo eingestellt |
|---|---|---|
| Pfeil einlegen | `Ranged/Bow/String/SC_Bow_Arrow_Insert` | Marke in `Bow_St_Spannen_Ash_MH` |
| Sehne spannen | `Ranged/Bow/String/SC_Bow_String_Start` | Marke in `Bow_St_Spannen_Ash_MH` |
| Schuss | `Ranged/Bow/Shoot/SC_Bow_Shoot` | Marken in den Schuss-Animationen |
| Sehne schwingt nach (starker Schuss) | `Ranged/Bow/Shoot/SC_Bow_Shoot_StringVibration` | Marke in `Bow_*_Shoot_Hard_MH` |
| Abbruch (Sehne entspannt) | `Ranged/Bow/String/SC_Bow_String_End` | `AC_AshBogen.BgStoppOptik` |

## Platzhalter (klingen nach Schlag, nicht nach Pfeil)

| Fläche | Platzhalter jetzt | Gesucht |
|---|---|---|
| Fleisch (Figur) | `WoodToFlesh/SC_Impact_Flesh` | dumpfes „Tock“ eines Pfeils im Körper, 3–4 Varianten |
| Holz | `MetalToWood/SC_Impact_MetalToWood` | Pfeil schlägt in Holz ein und federt nach, 3–4 Varianten |
| Stein (prallt ab) | `MetalToStone/SC_Impact_MetalToStone` | Spitze kratzt/klickt auf Stein, Schaft klappert zu Boden |
| Metall (prallt ab) | `MetalToStone/SC_Impact_MetalToStone` | helles Klirren, Abpraller |
| Boden / Gras / Sand / unbestimmt | `Dropping/ToGrass/SC_Drop_Grass` | Einschlag in Erde |

## Fehlt ganz

- Kopftreffer: kein eigener Ton (ESRPG zeigt nur die Kopftreffer-Meldung). Gesucht: kurzer, härterer Einschlag.
- Pfeil fliegt vorbei / Sirren in der Luft.
- Bogen knarzt beim langen Halten (passt zum Zittern ab 4 s).
- Herzschlag für den Koop-Fokus (Vorgabe: „Herzschlag“; bis dahin nur gedämpfter Ton über `SoundMix_AshFokus`).

## Wo suchen

- Gratis: Sonniss „GDC Game Audio Bundle“ (jährlich, lizenzfrei für Spiele), freesound.org mit Filter „CC0“,
  kostenlose Ton-Pakete auf Fab (Suche „bow arrow impact“).
- Kauf: Ton-Pakete zu Bogen/Pfeil auf Fab, vor dem Kauf auf Varianten je Fläche achten (Fleisch, Holz, Stein, Metall).
- Herkunft jedes neuen Tons in `docs/reference/lager-lizenzen.md` eintragen (Lizenz klären wir vor dem Release).
