# Abschluss Chat „Waffen“ – Bogen-Kapitel (17.10.2026)

Was am 17.10. nach dem Morgenbericht (`analysis/2026-10-17-bogen-morgenbericht.md`, Runden 1–3 aus der Nacht) gebaut wurde,
was S7even entschieden hat, was ich gelernt und falsch gemacht habe und was offen ist. Einzelheiten und alle Entscheidungen
mit Kosten stehen im Ledger `.superpowers/sdd/2026-10-17-bogen-kapitel/progress.md`.

## Gebaut

| Commit | Was |
|---|---|
| 9ecea4741 | Bewegung mit Bogen voll aus dem Mocap-Paket, keine Mischungen; Tempo wie die Füße der Mocap-Läufe; Sprung und Leerlauf als ganzer Körper |
| cd786c87d | Prüfwerkzeug `Tools/archiv-altes-ash/dsl_isvalid_pruefen.py` für die IsValid-Falle; ein echter Fehler gefunden (Schleichangriff auf kämpfende Banditen) |
| cfd691757 | Bogen biegt sich (Skelett-Bögen, Blender-Gerüst `Tools/blender/bogen_rig.py`, `ABP_AshBogenBiegen`); der schwarze zweite Bogen weg |
| 260a4bfb3 | Ohne Zielen „Patrouille aktiv“ (Bogen tief vor dem Körper), Figur dreht in Laufrichtung, keine Bogen-Dreh-Schritte mehr |
| 672530fc2 | Bogen-Kombo mit zwei harten Schlägen am Ende; Treffer von vorn in drei Varianten |
| d8f7fb79a | Bogenarm beim Zielen leicht gebeugt (20°, einstellbar) |
| 63422c3dd, f58671442 | Köcher am Rücken mit dem Quixel-Lederköcher; Sockel von S7even ausgerichtet |
| ebe5c4ab8 | Jagd- und Langbogen zusätzlich aus Pflanzenschnur |
| a39d9d4e1 | Handtest-Liste angeglichen, Handtest-Seite https://claude.ai/artifact/XgnqXygUepXPDFEwSWqcuu (36 Punkte) |

Dazu aus einer eigenen Sitzung: d61fb4ab0 – `build_recipe_info.py` erzeugt die Rezept-Freischaltungen wieder vollständig und hat
einen Prüfmodus `--pruefen`.

Neue Prüfungen in `Tools/check_bogen.py`: `patrouille`, `schlag_kombo`, `treffer_vorn`, `ellbogen`, `koecher` (Rücken),
`koecher_art`; Bildhilfen `haltung_bild`, `arm_bild`, `ellbogen_bild`. In `Tools/archiv-altes-ash/check_crafting.py`: `bogen_schnur`.

## Entscheidungen von S7even

- Die Bewegung mit Bogen kommt ganz aus dem Mocap-Paket, ohne Mischungen, im Tempo der Aufnahmen. Der Sprint passt gut.
- Der alte Leerlauf mit hochgehaltenem Bogen war „Mist“. Gewählt hat er die Haltung, in der der Bogen tief vor dem Körper liegt
  („Patrouille aktiv“, Bilder 3 und 5 der Auswahl).
- Zielen nur mit der rechten Maustaste, ohne sie ist die linke Taste Nahkampf. Die Schläge aus dem Paket sollen als Kombo laufen.
- Der Arm beim Zielen war zu gestreckt und wirkte künstlich.
- Der Köcher gehört auf den Rücken, und das Archery-Modell ist zu grob. Den Sockel hat er selbst ausgerichtet.
- Bögen sollen zusätzlich mit Pflanzenschnur baubar sein.

Was ich selbst entschieden habe (mit Begründung im Ledger):
- Ohne Zielen läuft die Figur in Laufrichtung. Das Paket hat „Patrouille aktiv“ nur vorwärts.
- Geduckt und beim Zielen schaut die Figur weiter zur Kamera, weil es dort Richtungs-Animationen gibt.
- Das Laufen ohne Zielen ist das lockere Patrouille-Laufen, ein aktives Laufen gibt es im Paket nicht.
- Die harten Schläge sind Schlag 4 und 5 der Kombo statt einer eigenen Taste. Der schwere Faustschlag liegt auf der rechten Taste, und die ist mit Bogen das Zielen.
- Von den Treffer-Reaktionen nur die zwei kleinen als Varianten. Die großen Taumler sind für spätere schwere Treffer zurückgelegt.
- Beim Köcher der Lederköcher 01, weil er leer ist; der volle hat feste Pfeile.
- Mit Pflanzenschnur nur die einfachen Bögen, gute und meisterhafte brauchen weiter Sehnen.

## Gelernt

- **Halb versteckte Modelle:** Das Survival-Paket versteckt seinen Bogen nur aus dem normalen Zeichnen (`render_in_main_pass`).
  Im Tiefen-Zeichnen bleibt er als schwarzer Umriss im Bild, sobald nichts ihn verdeckt. Ganz verstecken heißt `SetHiddenInGame`.
- **Farbfehler eingrenzen:** Material zur Laufzeit tauschen. Ändert sich im Bild nichts, ist es ein anderes Bauteil.
- **FBX-Rundweg spiegelt die Y-Achse:** Die Biegewinkel der Bögen brauchen deshalb ein negatives Vorzeichen.
- **Parent Socket:** Der Sockel eines Blueprint-Bauteils lässt sich aus Python nicht setzen, deshalb hängt das Bauteil den Köcher zur Laufzeit an.
- **Treffer-Reaktionen:** Das Survival-Paket sperrt sie für etwa 2–3 s. Prüfungen brauchen 3,5 s Abstand.
- **Spieler-Einstellung der Prüfungen:** Die Bogen-Prüfungen stellen 1 Spieler ein, die Crafting-Prüfungen brauchen 2. Jede Prüfung stellt ihre Spielerzahl jetzt selbst ein.
- **Kamera beim Zielen:** Der Kamera-Baustein setzt die Kamera jedes Bild zurück. Für Seitenbilder muss sein Takt kurz aus.
- **Speichern im Skelett-Editor:** Strg+S hat einmal nicht gegriffen. Nach dem Ausrichten deshalb prüfen, ob die Datei wirklich gespeichert ist.
- **Erzeugte Dateien:** `ash_recipe_info.csv` wird erzeugt. Neue Rezepte gehören in die Quelle `ash_recipe_extra.csv`, nicht in die erzeugte Datei.
- **Getter in Kategorien:** Eine Variable mit Kategorie hat im Blueprint-DSL den Getter `Variables|<Kategorie>|Get…`, nicht `Default`.
- **Wiederholbare Bauschritte:** Sie müssen auch einen halb abgebrochenen Lauf erkennen, nicht nur den fertigen.
- **Streuende Messwerte:** Prüfgrenzen gehören nicht genau auf die Streuung. Sprint-Rutschen 19–22 %, Ausweich-Weite 120–128 cm.

## Fehler (von mir)

- Den Archery-Köcher an die Hüfte gesetzt, weil der Plan ihn nannte. Dabei lagen die gekauften Quixel-Lederköcher schon in Ash.
- Beim Umschreiben der Dreh-Prüfung einen ganzen Textabschnitt ersetzt und dabei fünf fremde Prüfhilfen mitgelöscht. Aus dem letzten Commit zurückgeholt.
- Der ABP-Bauschritt brach halb ab, der zweite Lauf setzte die Ellbogen-Kette doppelt ein. Repariert, die Sperre erkennt das jetzt.
- `build_recipe_info.py --help` aufgerufen. Das Skript hatte damals keine Optionen und hat die Datei überschrieben. Sofort zurückgeholt.
- Zweimal Prüfschritte vor ihrer Definition benutzt (NameError).
- Bei der Ellbogen-Prüfung angenommen, der Arm stehe nach dem Zielen wie vorher. Die Leerlauf-Animation bewegt ihn aber selbst.
- Vorgeschlagen, harte Schläge auf die Taste des schweren Faustschlags zu legen. Die ist mit Bogen das Zielen.

## Offen

**Für S7even**
- Handtest auf der Seite https://claude.ai/artifact/XgnqXygUepXPDFEwSWqcuu (36 Punkte). Danach die Tags `bogen-r1`..`bogen-r3`.
- Push der Commits auf `phase0-fundament` freigeben.
- Sollen die doppelten Werkbank-Einträge „(Pflanzenschnur)“ im Namen tragen? Bisher steht dort zweimal „Jagdbogen“.

**Bogen-Kapitel**
- Runde 4: Feuer- und Giftpfeil (Harz `Ash_Resin` und Eisenhut `Ash_Herb_Aconite` stehen jetzt in den Tabellen), Mehrfachschuss,
  Pfeilregen. Braucht die Fertigkeiten (Paket 9 nicht gebaut) und das Lesen des Archery-Projekts bei geschlossenem Ash.
- Runde 5: Ich-Sicht.
- Große Taumel-Reaktionen `Bow_MeleeHit02/03/04/09` für schwere Treffer; unbenutzt sind noch `Bow_Melee02/03_Hard`, `Bow_Melee04/05_Light`
  und die Paket-Übergänge `Bow_Patrol_Act_to_St`/`St_to_Act` (verbinden aktiv mit locker, nicht mit dem Zielen).
- `DrehenBogen` und `BogenDrehZeilen` in `AC_AshKampf` sind unbenutzt, können beim Aufräumen weg.
- Text „SKY MATERIAL“ auf dem Bogen-Modell entfernen (aus `STAND.md`).

**Prüfungen**
- `check_gasp_bewegung.py faust_kombo_bew`: Lauf-Angriff streut. Das Tempo beim Klick lag bei gleichem Code bei 142 bzw. 425 cm/s, die Schwelle ist 560. Hat nichts mit dem Bogen zu tun.
- Ausweich-Weite seitlich 120–128 cm bei Grenze 120. Wackelt, ist aber noch nicht rot geworden.

**Arbeitsstand**
- Nur neu gespeichert, Inhalt unverändert, nicht committet: `BP_AshPfeil`, `AC_AshKampf` (von `bogen_setup.py speichern`),
  `AC_AshCraftTracker`, `BP_PlayerManagerComponent` (von `setup_crafting.py`). Bei Gelegenheit mitcommitten oder verwerfen.
