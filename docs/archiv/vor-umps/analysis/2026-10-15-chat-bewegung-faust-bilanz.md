# Bilanz Chat „Grundbewegungen + Faustkampf“ (13.10. abends – 15.10. spät)

S7even 17.10. hat darum gebeten, alles zu sammeln: Gelerntes, meine Fehler, Änderungen, geklärte Punkte und offene Punkte.
Der Chat lief vom 13.10. abends bis zum 15.10. spät, alles auf `phase0-fundament`.

Ergänzende Berichte:
- Fertigbericht `2026-10-15-abschluss-grundgeruest-bewegung-faust.md` (Fehlertabelle 15.10., Prüfungen)
- Review `2026-10-15-review-faustkampf.md`
- Rückweg `docs/anleitungen/rueckweg-sicherung-2026-10-15.md`

## 1. Meine Fehler (und die Regel daraus)

| # | Fehler | Folge | Regel |
|---|---|---|---|
| 1 | `Dev/Spike/GASP` beim Aufräumen gelöscht, ohne vorher in Git nachzusehen | Dateien weg, sie waren nie eingecheckt (neu erzeugbar mit `gasp_setup.py`) | Vor jedem Löschen `git ls-files <Pfad>` ausführen |
| 2 | Zweimal englisch geschrieben | S7even hat sich beschwert | Immer Deutsch, auch Zwischenzeilen und Werkzeug-Beschreibungen |
| 3 | `reload_packages` auf ungespeicherte Blueprints | Editor abgestürzt | Nie neu laden; S7even schließt den Editor und stellt nicht wieder her |
| 4 | Ungespeicherte Funktion nach gescheitertem DSL-Schreiben gespeichert (Animations-Blueprint, Ende, DoDodge) | Leere Funktionen | `abp_bauen.sh` speichert nur bei Erfolg; vor dem Speichern gegenlesen |
| 5 | Veralteter Schritt `gasp_bewegung.mjs drehung` lief erneut | `AshGASPMove` geleert und gespeichert | Sammelfunktionen nie mit altem Skript neu schreiben; den Schritt gesperrt; Rettung aus dem Autosave über `/Temp` |
| 6 | TryAttack per DSL-Kopie nachgebaut | Versteckte ESRPG-Teile fehlten, das Schwert war kaputt | ESRPG-Funktionen nicht kopieren, sondern davor einhängen (`AshFaustAngriff`) |
| 7 | Behauptet, die Marken seien keine Doppel | Falsche Aussage in Anleitung und Ledger | Erst prüfen, dann behaupten; berichtigt |
| 8 | Auftrieb dreimal geraten (1,1 → 1,25 → Bremse) | Tauchen kaputt, Figur hing unter Wasser | Nach drei Fehlversuchen messen statt raten; Ursache war die Beschleunigung 800 |
| 9 | Behauptet, die Figur steige „auch im Original trotz Strg“ | Falsch, die Messung zeigte etwas anderes | Verhalten erst messen |
| 10 | Vorschlags-Modus von `lager_faust_karte` überschrieb `faust_sichtung.txt` | Sichtungsliste verloren und neu erzeugt | Nur der volle Kartenbau schreibt die Liste |
| 11 | Fight-Paket eine Ebene zu tief kopiert | Falscher Pfad | Verschoben, Skriptpfad korrigiert |
| 12 | `adjust_water_test.py` kannte die neue Kiste nicht | Zweite Krug-Kiste im Becken | Name ergänzt |
| 13 | Geglaubt, `BP_AshPlayerCharacter` enthalte fremde Änderungen | Unnötig lange nicht committet | Ein Vergleich über HEAD-Kopien zeigte, dass nur meine Änderung drin war |
| 14 | Heredoc-Backslashes in Python | f-Strings und Regex kaputt | Write-Werkzeug oder `chr(92)` verwenden |

Fehlannahmen, die Zeit gekostet haben:
- Ninja-Namen in `check_combat` waren veraltet.
- `DodgeRollDistance` stand noch auf 336 statt 451.
- Rückstoß bewegte Banditen nicht, weil ESRPG die Bewegung stoppt.
- Eingefrorene Banditen haben keine Wurzelbewegung.
- Lande-Marken waren stumm, weil sie in der unsichtbaren Jess-Schicht liegen.
- Ein falsches Enum-Literal ließ den Sprung überall gleich klingen.

## 2. Gelernt (technisch)

**Blueprint-DSL / MCP**
- Nach einem `if` oder Cast mit Zweigen wird nichts mehr angehängt. Die Verzweigung gehört ans Ende.
- Reine Knoten rechnen bei jeder Abfrage neu, daher erst merken, dann prüfen (Fehler: Block brach beim 2. Treffer).
- Ein gescheitertes Schreiben hinterlässt eine leere Funktion.
- Gelesene DSL in schreibbare Form bringen: `|Name` und `elif` umwandeln.
- Ein `select` auf Ton-Literale scheitert, stattdessen eine `if`-Kette.
- Cast-Name `CastToBP_Character_Base`; `CastToAC_AshKampf` ist rein.
- **TRASH_AC_AshCameraMode** nach dem Kompilieren der Figur ist harmlos: Es ist die Vorschaubild-Figur. Skripte filtern die Meldung (Gedächtnis `trash-cameramode`).
- **`ash_rpc`** (Run on Server oder Multicast per Klick) braucht 500 ms Wartezeit nach dem Ausklappen.

**Bewegung (GASP-Mischform)**
- Der Kreuz-Bogen mit Waffe verzieht den Körper, wenn GASP-Hüfte und Paket-Oberkörper gemischt werden. Mit Waffe und seitlichem Laufen deshalb die ganze Paket-Fortbewegung nehmen.
- Bei niedriger Bildrate kann sich ein Bild lang die Richtung umkehren. Erkennung daher über Richtung und Tempo des Vorbilds.
- `AshGASPMove` setzt jedes Bild Beschleunigung, Reibung und Drehrate. Was dort steht, gilt überall, auch im Wasser.

**Kampf / Wucht**
- Rückstoß schrittweise mit `AddActorWorldOffset`, nicht mit fester Position.
- Ganzkörper-Treffer laufen über `DefaultSlot` mit Wurzelbewegung; der Oberkörper-Kanal *Shooting* schluckt sie.
- Eingefrorene Prüf-Banditen brauchen `RunPhysicsWithNoController`.
- Altes Kamera-Zittern rechnet in rad/s, nicht in Hz (`math.pi/Dauer`).
- Rollen-Sperre: `MontageIsActive` statt `IsAnyMontagePlaying`, sonst sperren sich Rollen-Ketten.
- Ausweichen frischt die Kampfhaltungs-Zeit auf, sonst wurden Schritte zu Rollen.
- Cascade-Emitter brauchen Loops 1, sonst laufen die Funken endlos.
- Decals: Steilflächen ausblenden; der Körper nimmt keine Decals.
- Metall-Schritte: Die Oberflächen-Suche geht über den Namen, deshalb `NamedSurfaceTypes "Metal"`. `SurfaceType6` ließ sich nur über ObjectTools setzen.
- Landen: Ton 0,06 s verzögert, der Auslöser ist `LandeTick` in `AC_AshKampf`.

**Animation / Umrechnen**
- `IKRetargetBatchOperation`: Die Quelle ist das Skelett-Mesh. Erneute Läufe nur mit Fehlendem, sonst entstehen `_MH1`-Doppel.
- Blend Spaces auf neue Animationen umhängen, dann im Editor öffnen und speichern. `BlendSpace1D` ist eine eigene Klasse.
- Mixamo-FBX ohne Haut lassen sich nicht importieren.
- Animations-Marken: Die Zeiten sind per Python nicht lesbar (`get_animation_notify_events` liefert nur Namen).

**Wasser**: Gleichgewicht = 1/Auftrieb, die Bremse erzeugt eine Totzone, Reibung am Volumen, im Wasser Beschleunigung 1600, Tauch-Schwelle 45 cm (Gedächtnis `schwimm-physik`). Python-Kanal `ECC_WATER_TRACE`.

**Lager / Werkzeuge**
- Consolidate stürzte mit `None` aus „(1)“-Namen ab.
- `rename_directory` bricht bei Posen, die an ein Control Rig gebunden sind; ein zweiter Lauf räumt auf.
- Google-Docs-Texte sind über `/mobilebasic` lesbar.
- Alte Fassungen ohne Content-Eingriff vergleichen: `git show HEAD:pfad | git lfs smudge` nach `Ash/Saved/Vergleich`, im Editor unter `/Temp/Vergleich/...` laden. Mit Autosaves geht es genauso.

## 3. Meine Änderungen (alle committet)

- **Grundbewegung (GASP-Mischform):**
  - Stehen mit Pausen, Gehen (Taste Y), Laufen, Sprinten, Schleichen (schnell = Sprint geduckt).
  - Stopps, Starts nur beim Gehen, Neigung in Kurven, Umdrehen beim Laufen.
  - Kamera 30/330/8/55.
  - Pivots gebaut und wieder entfernt.
  - Plan `2026-10-13-grundbewegung-gasp.md`.
- **Kampf ohne Waffen:**
  - Plan `2026-10-14-unbewaffneter-kampf.md`.
  - `AC_AshKampf`: leichte Kombo L1–L4, schwere Hiebe (Rechtsklick), Laufangriff, Superman-Punch 3,5 m, Block, Parade und Konter.
  - Kampfhaltung (R) mit 8-Richtungs-Fortbewegung und Dreh-Schritten.
  - Rollen in 8 Richtungen (Survival-Pack), Alt tippen = Schritt, Alt halten = Rolle.
  - Block-Bruch, Treffer-Reaktion je Richtung, Standfestigkeit.
  - Rückstoß, Stolpern, Taumeln, Kamera-Stoß.
  - Blut und Funken je Material, Blutlache, Bluttropfen.
  - Schwung-Töne, Kampf- und Schmerzlaute, Metall-Schritte, Lande-Töne.
  - Testraum für Töne, Decals und Schritte auf `L_AshTests`.
- **Runde B:**
  - Essen und Trinken im Oberkörper.
  - Ufer trinken und füllen.
  - Aufheben je Höhe.
  - Sitzen repariert.
  - Kopf schaut hin.
  - Ich-Sicht repariert.
  - Schwimmen und Tauchen mit Easy Swim (24 Animationen umgerechnet, Weiche in `ABP_AshFigur`), Wasser-Reibung 12.
- **Werkzeuge:**
  - Neue Teile in `bewegung_setup.py`: `easyswim`, `wasser_reibung`, `tempo`.
  - Neue Schritte in `bewegung_abp.mjs`, zum Beispiel `schwimmen`.
  - Viele Prüfteile in `check_gasp_bewegung.py` (Liste im Fertigbericht §1).
  - `ash_animbaum.mjs` folgt Zwischenspeichern.
  - Sichtungskarte mit Easy Swim.
  - Schritt `drehung` gesperrt.
- **Anleitungen:** `editor-einstellungen.md` §42–§44.
- **Sicherung 15.10.:**
  - Marken `sicherung-2026-10-15-vor-sammel` und `sicherung-2026-10-15`.
  - Zwei Sammel-Commits.
  - Rückweg-Anleitung.
  - Alles gepusht.

## 4. Geklärte Punkte (Entscheidungen von S7even)

- **Kapitel-Reihenfolge:** normale Bewegung, dann waffenlos, dann Werkzeuge, dann Einhand, dann Bogen, dann Zweihand. Die meisten Waffen bekommen eigene volle Animationssätze inklusive Fortbewegung.
- **Waffenloser Kampf:**
  - Fight Animations Pack, „Vorschlag 1“.
  - Steuerung: Linksklick = Kombo, Rechtsklick = schwer, Strg = Block und Parade, R = Kampfhaltung, C = nur Ducken.
  - Kein Greifen oder Werfen, kein Aufladen.
  - Schritt nach vorn als echter, gekürzter Schritt.
  - Schläge im Laufen nur im Oberkörper.
  - Block: nur Arme (Variante B/1).
  - Kampfhaltung als ganzer Körper.
  - Schläge und Tritte mit 80 % Tempo.
  - Rollen aus dem Survival Pack.
  - Alt tippen = Schritt, halten = Rolle, überall.
- **Wucht:**
  - Physik-Rückstoß (Weg 1).
  - Kamera-Stoß.
  - Taumeln.
  - Effekte nach dem optisch besten Ergebnis.
  - Pack-Schilder auf Sichtungskarten blau.
- **Abgelehnt oder später:**
  - Selbst getroffen werden, harte Landung, Greifen und Werfen.
  - Faust-Gegner-KI, Leerlauf-Varianten.
  - Drehen auf der Stelle (in die Waffen-Kapitel).
  - Mixamo-Fäuste.
- **Runde B:**
  - Zustands-Haltungen als eigenes Kapitel (müde → Ausdauer, kalt → Wetter, verletzt → Verletzungen).
  - Klettern als eigenes Kapitel.
- **Schwimmen:**
  - Nur Easy Swim (gekauft), keine Animationen aus anderen Paketen; die Easy-Swim-Komponente nicht einbauen.
  - Keine Sprünge ins Wasser.
  - Gegen zu starken Auftrieb Wasser-Reibung.
  - Strg hält die Figur unten.
  - Wasser auf die tieferen Planen ausgerichtet.
  - Abnahme: „passt“.
- **Grundgerüst Bewegung + Kampf ohne Waffen ist fertig** (S7even 15.10.).
- Koop-Test verschoben in den Freundes-Test (Paket 15).
- **Regeln:**
  - Vor Content-Ordnern fragen.
  - Kein Download ohne Ja.
  - Karten mit fremden ungespeicherten Änderungen nicht speichern.
  - Kein Play bei ausgeschaltetem Bildschirm.
  - Kein `git stash`.
  - Nichts kaufen.
  - Fremde geänderte Dateien nicht mit-committen.

## 5. Offene Punkte

- **Nächster Schritt, von S7even noch nicht gewählt:** 1 Ernte-Animationen (Empfehlung; inzwischen im Chat „Werkzeuge“ begonnen), 2 Klettern und Überspringen mit Wasser-Ausstieg, 3 Schwert auf Faust-Niveau, 4 Ausdauer-Management mit Haltung „müde“.
- **Handtest:** k4 Block-Bruch; t4 und k3 „später“.
- **Fragen an S7even:** Stimme der Banditen-Rufe (nur Anführer, alle oder anderes Paket); Kaufbelege Fight Animations Pack und Bow Mocap Pack (`2026-10-15-lizenz-luecken.md`).
- **Freundes-Test (Koop):** Drehsperre am Ufer, Blut-Multicast, Stopps und Umdrehen bei anderen Spielern (Remote-Figuren zeigen sie nicht).
- **Run on Server für `AshServerGehen`/`AshServerJoggen`:** Am 14.10. scheiterte das Setzen per Werkzeug. Ob es danach gesetzt wurde, ist nicht geprüft. Anleitung „Geh-Taste Y“ in `editor-einstellungen.md`.
- **Schwert-Kapitel:** Klingen-Ton auf Fleisch, Metall-Treffer-Ton (Quelle fehlt).
- **Lager:** 2 genutzte Texturen in `/Game/A_Surface_Footstep` beim nächsten Lager-Start zusammenlegen; den Lager-Editor aus diesem Chat schließen.
- **Kleinigkeiten:** doppelte Marken aufräumen; die Kante im Prüfteil `glaufen_bew` (Sprint-Teil).
- **Sammel-Sicherung:** Der Logik-Vergleich der 24 Blueprints ist nicht fertig. Er lässt sich gegen `sicherung-2026-10-15-vor-sammel` fortsetzen.
- **Tal:** Wasser-Reibung erst beim Tal-Neubau setzen (`build_water_volumes.py` setzt sie).
- **Nicht in Git, mit Absicht:** `Ash/Ash.uproject - Verknüpfung.lnk`.
