# Schrift-Lizenzen (Interface „Hexer-Grundriss“)

Stand: 07.10.2026 · erzeugt von `Tools/archiv-altes-ash/fetch_ui_fonts.py` (nicht von Hand ändern, Skript neu laufen lassen) · Bezug: Plan Paket 13 Task 1, HUD-Vorgabe §3

Der Editor importiert genau diese vier statischen Dateien (eine je Schnitt):

| Familie | Schnitt für Unreal | Datei in `G:/AshLager/Fonts/` | Herkunft (Repo · Datei) | Commit (Datum) | Version | Lizenz |
|---|---|---|---|---|---|---|
| Oswald | Regular (500) | `Oswald/Oswald-Medium.ttf` (92 KB) | github.com/google/fonts · `ofl/oswald/static/Oswald-Medium.ttf` | `e6298cc84f59` (2019-01-18) | Version 4.100 | SIL OFL 1.1 |
| SourceSans3 | Regular (400) | `SourceSans3/SourceSans3-Regular.ttf` (421 KB) | github.com/adobe-fonts/source-sans · Release 3.052R · `TTF-source-sans-3.052R.zip` → `TTF/SourceSans3-Regular.ttf` | `ed1808970eb3` (2023-04-04) | Version 3.052;hotconv 1.1.0;makeotfexe 2.6.0 | SIL OFL 1.1 |
| SourceSans3 | Bold (600) | `SourceSans3/SourceSans3-Semibold.ttf` (415 KB) | github.com/adobe-fonts/source-sans · Release 3.052R · `TTF-source-sans-3.052R.zip` → `TTF/SourceSans3-Semibold.ttf` | `ed1808970eb3` (2023-04-04) | Version 3.052;hotconv 1.1.0;makeotfexe 2.6.0 | SIL OFL 1.1 |
| CormorantGaramond | Regular (400) | `CormorantGaramond/CormorantGaramond-Regular.ttf` (768 KB) | github.com/google/fonts · `ofl/cormorantgaramond/CormorantGaramond-Regular.ttf` | `6a386aadc0a3` (2022-07-05) | Version 4.000 | SIL OFL 1.1 |

In Unreal (`/Game/Ash/UI/Style`, angelegt von `Tools/setup_ui_style.py`):

| Familie | Font-Asset (Cache Runtime) | Typeface-Eintrag → Font Face |
|---|---|---|
| Oswald | `F_AshOswald` | „Regular“ → `FF_AshOswald_500` |
| SourceSans3 | `F_AshSourceSans` | „Regular“ → `FF_AshSourceSans_400`, „Bold“ → `FF_AshSourceSans_600` |
| CormorantGaramond | `F_AshCormorant` | „Regular“ → `FF_AshCormorant_400` |

Lizenztext je Ordner: `OFL.txt`, aus derselben Quelle wie die Schrift (google/fonts `OFL.txt` bzw. Adobes `LICENSE.md` zum Release). Copyright-Vermerke (erste Zeile):

- **Oswald:** Copyright 2016 The Oswald Project Authors (https://github.com/googlefonts/OswaldFont)
- **SourceSans3:** Copyright 2010-2022 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'. All Rights Reserved. Source is a trademark of Adobe in the United States and/or other countries.
- **CormorantGaramond:** Copyright 2015 the Cormorant Project Authors (github.com/CatharsisFonts/Cormorant)

## Warum statische Dateien und diese Quellen

- **Unreal 5.8 lädt bei variablen Schriften nur das Standardgewicht** (Slate/FreeType ohne Achsen-Auswahl; geprüft in `Engine/Source/Runtime/SlateCore`). Die variablen Dateien aus google/fonts hätten im Spiel Source Sans 3 in 200 (ExtraLight), Cormorant in 300 (Light) und Oswald in 400 gezeigt statt 400/600, 400 und 500.
- **google/fonts** führt heute nur noch variable Dateien. Oswald und Cormorant Garamond kommen deshalb aus dem letzten google/fonts-Stand, der die statische Datei noch enthielt (gleiche Quelle, gleiche Lizenz).
- **Source Sans 3** gab es in google/fonts nie statisch. Die beiden Schnitte kommen unverändert aus Adobes eigenem Release (`adobe-fonts/source-sans`, das google/fonts selbst als Upstream nennt), dieselbe Schrift unter OFL 1.1 (Ruling Controller 07.10.2026, Option a).

## Pflichten aus der SIL Open Font License 1.1

- **Lizenztext liegt bei:** `OFL.txt` liegt im selben Ordner wie jede Schrift. Wird das Spiel weitergegeben, gehören Copyright-Vermerk und Lizenztext mit ins Paket (z. B. Ordner `Licenses/` im Build oder lesbar im Abspann).
- **Nicht einzeln verkaufen:** Die Schriften dürfen mit dem Spiel ausgeliefert, aber nicht allein verkauft werden.
- **Nicht verändern:** Die Dateien werden unverändert in Unreal importiert. Source Sans 3 hat den reservierten Namen „Source“ (siehe `OFL.txt`): eine veränderte Fassung (Teilmenge, umgerechnet, umbenannt) dürfte diesen Namen nicht tragen.

## Credits-Zeile (für `WBP_AshCredits`, später)

> Schriften: Oswald (The Oswald Project Authors), Source Sans 3 (Adobe), Cormorant Garamond (The Cormorant Project Authors / Christian Thalmann) – SIL Open Font License 1.1
