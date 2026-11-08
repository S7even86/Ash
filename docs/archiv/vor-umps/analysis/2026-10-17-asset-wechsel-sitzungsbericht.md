# Sitzungsbericht „Asset-Wechsel“ (07.–17.10.2026)

Chat „Asset-Wechsel“ ist seit 07.10. für Modell- und Gegenstandswechsel zuständig. Dieser Bericht fasst die Sitzung zusammen:
was gebaut wurde, was entschieden ist, was gelernt wurde, welche Fehler passiert sind und was offen ist.

## 1. Gebaut und eingespielt (alles committet auf `phase0-fundament`)

| Bereich | Inhalt | Commits / Werkzeuge |
|---|---|---|
| Asset-Leiter Stufe 1 (Nacharbeit) | Schlafrollen-Symbol, Werkbank 1,8×, Bogen Stufe A (BP_AshBow), Holzspeer | df14290c3, 3a9c73881, 17d88fdc7, ef5ae8a96, 66be4b3f9, 29d23dc8f |
| Downloads Sketchfab/CGTrader | 15 behaltene Modelle (Lager → Ash Vendor), Bett niedrig, Wasserschlauch, Substrate-Fix | b5e84c9f1, e8822a63a, `fix_gltf_substrate.py` |
| Kandidaten-Karte | L_AshKandidaten neu sortiert, farbige Status-Schilder | 08383d84e, `build_candidate_map.py` |
| Eigene Modelle | Fackel (neu + brennend), Siegelkette (Zeichen A, Bronze/Schiefer, blau-grünes Glimmen), Editor-Startbild, Spiel-Symbol | 123aea152, 45d51fd2e, 37f6400be, 454359dc7, 8fb9cfcec |
| Ruine | Paragon Agora + Monolith nach Ash (Vendor/ParagonProps) | cf58b4822 |
| Kupfer-Stufe | Klumpen-Zwischenschritt, Kupferbarren, Kupferwerkzeuge, Amboss (MGE A) | 12c61a042, 297dc5ed1, aa8ef6419 |
| Bögen | Jagdbogen (Cool Bow), Langbogen (Primal hunter), Legendärer Bogen (Froggreen), Quixel-Material repariert | c5777228b, `make_bows.py` |
| Werkzeug- und Pfeil-Leiter | Stiele, Stahl, Werkzeuge Kupfer/Eisen/Stahl, Pfeilarten, Erweiterungen, Stationsstufen, Schleifstein | 077b424cf … bfa09a218, 6ab588b68; Plan `docs/superpowers/plans/2026-10-11-werkzeug-leiter.md` |
| Handtest-Seite Schmiede | 16 Schritte mit Urteilen | https://claude.ai/artifact/2oHCJoqfi3xZfYTH69YrvK, Liste `docs/archiv/vor-umps/tests/2026-10-17-schmiede-handtest.md` |

## 2. Entscheidungen von S7even (geklärt)

- Werkzeug-Reihenfolge Stein → Kupfer → Eisen → Stahl → Endstufe; Bronze/Zinn gestrichen.
- Metall-Kette Erz → Schmelzofen → **Klumpen** → Amboss → Barren (Klumpen trennt Erz vom Gestein). **Stahl = Eisen + Kohle**, kein eigenes Erz.
- Stationen wachsen **wie Valheim** über Erweiterungen in der Nähe (sichtbare Werkstatt): Amboss allein = Kupfer, **+ Löschtrog** = Eisen,
  **+ Blasebalg** = Stahl; Schmelzofen **+ Esse** = Stahlklumpen. Umkreis 5 m.
- **Schleifstein** = eigene Station: +10 % Nahkampfschaden für 50 Treffer, kostenlos, stapelt nicht; nur Klinge/Spitze.
- **Stiele je Stufe** aus eigenem Holz: Holz (Kupfer), Eiche (Eisen), **Esche** (Stahl); Eschenbaum kommt im Ressourcen-Kapitel (Roadmap H).
- Werkzeuge je Stufe: Beil, Spitzhacke, Messer, Hacke, Hammer; **Schaufel erst ab Eisen** (keine Kupferschaufel).
- Pfeile aus **Stock + Spitze**, dazu **Holzpfeil**; Eisenpfeil = MGE-Pfeil.
- Bogen-Notizen: Cool Bow = Jagdbogen Stufe 0, Primal hunter = Langbogen Stufe 0, Froggreen = legendär (Endgame), Quixel-Bogen bleibt (Variante B).
- **Lage der Werkzeuge in der Hand** wird im Animations-Kapitel gemacht, nicht hier.
- Amboss-Modell: MGE BlacksmithAnvilA (auf Baumstumpf). Siegelkette: Zeichen A, 2,5 cm dick, Gravur mittig eingraviert, Glimmen blass blau-grün.

## 3. Gelernt (technisch)

- **ESRPG löscht Actor-Tags** jedes Bauteils im Aufbau-Skript (BP_Building_BaseObject) → Erweiterungen am **Klassennamen** erkennen, nicht am Tag.
- **Deko-Bauteile (Pot_2) haben keine Interaktion** → Stationen mit „Benutzen“ von der Mörser-Vorlage ableiten (wie Amboss, Schleifstein).
- **Python: Slot-Structs ändern wirkt nicht** (Kopien) → `StaticMesh.set_material(i, mi)`.
- **Gelöschtes, noch verwiesenes Modell** hinterlässt `("Usable", None)` in DT_Items → `apply_meshes.py` erkennt das jetzt; BP-Modell mit `setup_item_bps.py --force` neu setzen.
- **Pfeile:** In ESRPG bestimmt der Bogen Flugkörper und Schaden; die verbrauchte Munition merkt sich niemand, `BP_Projectile_Arrow` legt fest
  `Ammo_Arrow` ab. Lösung ohne ESRPG-Eingriff: `BP_AshPlayerCharacter.CheckAmmo` überschreiben (AshLastAmmo), Geschoss-Aufbau-Skript liest es,
  steckender Pfeil per ESRPG `ConstructionInit` umstellen.
- **Treffer zählen:** `TryToChangeItemDurability` ist ein Ereignis, die DSL kann den Eltern-Aufruf nicht anlegen → Schärfen über die
  verbrauchte Haltbarkeit der geschärften Waffe (jeder Nahkampf-Treffer kostet 1).
- **Gelernte Rezepte** landen je Liste beim Spieler; Stationsstufe = eigene Liste je Stufe (Anvil/Anvil2/Anvil3), Rezept steht in allen
  Listen ab seiner Stufe; `AC_AshProfessions` lernt jetzt in bis zu 3 Listen (RecipeList3).
- `build_recipe_info.py` allein verliert die Bauzeilen → danach immer `gen_build_items.py`. Wird ein einfaches Rezept „Raus“, folgen gut/meister automatisch.
- `render_icons.py` braucht die beleuchtete Testkarte L_AshTests (auf L_AshValley kommt Landschaft ins Bild); `Zeile=/Game/Pfad` rendert Modelle ohne Tabellenzeile.
- Lager-Downloads mit Substrate-glTF werden in Ash schwarz/fleckig → `fix_gltf_substrate.py` (galt auch für den gekauften Quixel-Bogen + Köcher).
- Headless-Import im Lager lässt Texturen ungebaut; PBRSurfaceMaterial_MR braucht `<Map>Weight = 1`.
- DSL-Knotennamen, die anders heißen als erwartet: `Transformation|GetDistanceTo`, `Item|ConstructionInit`, `Variables|Settings|Damage|…`,
  fremde Variablen `Class|BP<Name>|Get…`, `or` nur mit 2 Argumenten.
- Python schreibt in Textmodus unter Windows CRLF → CSV-Quellen mit `newline=""` schreiben (sonst ganze Datei geändert).

## 4. Fehler in dieser Sitzung (und was daraus folgt)

| Fehler | Folge | Regel seitdem |
|---|---|---|
| `git stash` im gemeinsamen Arbeitsbaum | 27 fremde Dateien weggepackt, einzeln per LFS-smudge zurückgeholt | nie `git stash` (Memory feedback-kein-git-stash) |
| Ash gestartet, obwohl das Lager noch offen war („Editor ist frei“ falsch verstanden) | beide Editoren gleichzeitig, S7even musste eins schließen | vor jedem Start `tasklist` auf beide Editoren prüfen |
| Meldung „Ash ist zu“ verschickt, bevor das Beenden geklappt hatte | anderer Chat hätte fast das Lager parallel geöffnet | erst prüfen, dann melden |
| Skript-Materialien nicht zugewiesen, Kontrollbilder zuerst falsch gedeutet (Licht statt Stahl) | Stahl/Stiele sahen gleich aus | nach Modell-Skripten die Materialien abfragen, nicht nur Bilder ansehen |
| Symbole auf L_AshValley gerendert | Landschaft im Hintergrund | vor `render_icons` Karte prüfen |
| Stufen-Komponente nach Nachbesserung nur kompiliert, nicht gespeichert | Prüfung lief mit Editor-Stand | nach jedem DSL-Lauf schmutzige Pakete prüfen und eigene speichern |
| Leerer Python-Heredoc im Befehl | hängender Prozess, 64 MB Ausgabe | keine leeren Heredocs |
| Komma in Beschreibungstexten der CSV | Spalten verrutscht | CSV nur über `csv.writer` schreiben (`add_werkzeug_leiter_rows.py`) |
| Kennzeichen-Erkennung der Erweiterungen | Stufe blieb 1 | siehe Gelernt: ESRPG löscht Tags |

## 5. Offen

1. **Handtest S7even** der Schmiede-Leiter (Seite oben, Konsole `ke * AshTestBeruf Schmieden 3` und `Holz 3`; Schmelzofen neu bauen).
2. **Lage in der Hand** der neuen Werkzeuge (Hacken/Hämmer, Stahl) → Animations-Kapitel / Chat „Waffen“ bzw. „Handwerkstools“.
3. **Chat „Waffen“** baut den Spieler-Bogen neu (BP_AshPfeil, AC_AshBogen) und hat zugesagt, Pfeilarten-Faktoren, Aufheben als richtige Art,
   AshLastAmmo und alle vier Bögen zu übernehmen und `check_weapons pfeilarten` + `schaerfen` laufen zu lassen.
4. **Name** des legendären Bogens (Platzhalter „Legendärer Bogen“).
5. **Eschenbaum** (fällbar, Eschenholz) im Ressourcen-Kapitel (Roadmap Schritt H).
6. Noch nicht entschieden: Tonkrug = Feldflasche, Ruinen-Standort (Paragon-Teile liegen bereit), Kleidung/Rüstung aus den Downloads,
   Palisade, altes Bett als zweite Bett-Stufe, Nekromanten-Stab, Quixel-Köcher (getragen, Ausrüstungs-Kapitel).
7. Pfeile sehen im Flug alle gleich aus (Geschoss-Modell aus DT_Projectiles) – bei Bedarf eigene Geschoss-Zeile je Art.
8. Esse ohne Kaminaufsatz (zweites Modell) – optional.

## 6. Prüfungen (Stand 12.10., mit GASP-Mischform wiederholt)

`apply_meshes --check`, `check_icons`, `check_quality`, `check_crafting_lists`, `check_item_bps` (2 Spieler), `check_station_level` (2 Spieler),
`check_weapons pfeil`, `pfeilarten`, `schaerfen` – alle PASSED.
