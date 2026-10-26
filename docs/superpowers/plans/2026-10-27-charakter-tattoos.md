# Plan: Charakter-Erstellung – Tätowierungen ausbauen (27.10.2026)

## Ziel
Tätowierungen frei mischen und färben: drei Tattoo-Zeilen im Fenster „Deine Figur“, jede mit allen Motiven (Gesicht und Körper),
dazu eine Tattoo-Farbe. Mehr Motive bis hin zu beiden Armen und Ganzkörper. Vorher die offenen Prüfungen von heute Nacht.

## Vorgaben von S7even (27.10.)
- „Tattoo Farben.“
- Erst ein Reiter Gesicht, einer Körper; dann „noch einfacher, einfach 3 Reiter für tattoos, wenn man mischen will“.
- „Gerne noch mehr Tattoos. Auch Ganzkörper oder beide Arme etc.“
- Stil bleibt rau und glaubwürdig (Crimson Desert): nordisch/keltisch, Tinte statt glatter Grafik.

## Voraussetzungen
- Editor offen, kein Play. Play-Prüfungen nur einzeln (Grafikspeicher, Bluescreen 0x18).
- **Reihenfolge nach jedem Editor-Neustart:** erst die mjs-Schritte (Blueprint-Werkzeuge) schreiben und per `read_graph_dsl`
  zurücklesen, erst danach Python am Bauteil (`apply_figur.py`, Materialien). Python am Blueprint macht die Werkzeuge blind,
  ein Schreibversuch leert dann die Funktion. Nie nach einem mjs-Lauf speichern, ohne zurückzulesen.
- Uassets aus Git nur über LFS zurückholen (`git show HEAD:p | git lfs smudge -- p`).
- `M_AshSkinBaked` (Körpermaterial) trägt offene Kleidungs-Änderungen: bauen ja, committen erst nach Absprache mit dem Kleidungs-Chat.

## Aufgaben

### Aufgabe 0 – Nacht-Stücke (ohne S7even)
Schritte:
1. Spielstände nach `Ash/Saved/SaveGames_Sicherung` kopieren.
2. `check_figur_instal.py` einmal (Fenster → Ins Tal → Figur gleich).
3. `check_figur_koop.py` einmal (Gastgeber + Gast, alle Felder und Name).
4. Wimpern-Zeilen für `Kopf_F1` in `ash_figur_teile.csv`/Kopf-Bake eintragen (nur Tabelle, kein Creator-Build), `apply_figur.py --check`.
Prüfung: beide Play-Prüfungen PASSED, Tabellen-Prüfung PASSED. Commit: „Nacht-Prüfungen, Wimpern Kopf_F1“.

### Aufgabe 1 – Materialien: drei Tattoo-Schichten mit Farbe
Schritte:
1. `figur_material.py tattoo3`: Gesicht (`M_AshFaceBaked`) und Körper (`M_AshSkinBaked`) bekommen je drei Schichten
   `AshTattoo`, `AshTattoo2`, `AshTattoo3` mit Stärke und Farbe (`AshTattooColor`, `…Color2`, `…Color3`). Die vorhandene Schicht
   bleibt Schicht 1 (gespeicherte Figuren bleiben gültig). Reihenfolge der Schichten: unter Schmutz, über Haut/Alter.
2. Gesichts-Instanzen K1–K4 und Körper-Instanzen aktualisieren.
Prüfung: `figur_material.py check` um die neuen Parameter erweitert, PASSED. Commit (ohne `M_AshSkinBaked`).

### Aufgabe 2 – Daten: Motive und Tattoo-Farben
Schritte:
1. Motivliste bleibt `art = Taetowierung` in `ash_figur_teile.csv`: Spalte `asset` = Gesichtsmaske, Spalte `material` = Körpermaske
   (beides möglich). Alle drei Zeilen im Fenster wählen aus derselben Liste.
2. Neue Farbart `Tattoofarbe` in `ash_figur_farben.csv`: Tinte (Schwarzblau, heute), Waid-Blau, Rötel (Rotbraun), Ruß-Schwarz,
   Moosgrün, Asche-Grau, Ocker. Werte am Kontrollbild eichen.
3. `figur_texte.py`, `apply_figur.py`.
Prüfung: `apply_figur.py --check` PASSED. Commit.

### Aufgabe 3 – Bauteil `AC_AshFigur`: 13 → 16 Felder (eine Farbe) oder 18 (je Tattoo eine Farbe, Offene Frage 1)
Schritte:
1. Neue Felder hinten anhängen (alte Indizes bleiben): 13 `Taetowierung2`, 14 `Taetowierung3`, 15 `Tattoofarbe`;
   bei je eigener Farbe zusätzlich 16 `Tattoofarbe2`, 17 `Tattoofarbe3`.
   Gleich in `add_figur.mjs`, `add_figur_menu.mjs`, `apply_figur.py`, `check_figur*.py`.
2. Alte Figur-Dateien mit 13 Feldern: fehlende Felder = „Keine“ bzw. Standardfarbe (in `Abgleich`/`LadeFigurDatei` auffüllen;
   die Prüfung „< 13“ in `Abgleich` auf die neue Zahl umstellen).
3. `Anwenden`: je Tattoo-Zeile Gesichtsmaske und Körpermaske auf Schicht 1/2/3, Farbe je Schicht.
4. Server-Ereignis und Replikation tragen die Liste als Ganzes – nur Länge prüfen.
Prüfung: `check_figur.py teile` (drei Tattoos: Gesicht, Arme, Ganzkörper; Farben), `respawn`, `datei`. Commit.

### Aufgabe 4 – Fenster: drei Tattoo-Zeilen und Farbe
Schritte:
1. Zeilen TÄTOWIERUNG 1/2/3 und TATTOO-FARBE im Kasten (`add_figur_menu.mjs widgets`); der Kasten hat dann 17 Zeilen samt Geschlecht → Abstände
   verkleinern oder den Zeilenbereich scrollbar machen (Kasten bleibt 520 px breit, Figur frei rechts).
2. Kamera: Tattoo-Zeilen lassen die Kamera stehen (wie heute Zeile 9).
3. Zufall: Tattoo 2/3 meist „Keine“ (sonst wirkt jede Zufallsfigur übermalt).
4. Texte zweisprachig (`figur_texte.py`, Lokalisierung sammeln/übersetzen).
Prüfung: `check_figur_menu.py` erweitert (Zeilen 13–16 umschalten, Werte im Fenster), PASSED; Kontrollbild. Commit.

### Aufgabe 5 – Mehr Motive
Lage auf dem Körper aus den Kleidungsmasken (`Tools/blender/out/kleidung/masken`: UpperArms, Forearms, Torso, Neck, Thighs, Calves).
Neue Motive (`figur_masken_bauen.py`, Tinten-Optik wie heute):
- Arme: Voller Ärmel links / rechts / beide (Knotenwerk Schulter bis Handgelenk), Schulterrune, Handrücken-Runen.
- Rumpf: Brust-Rabe, Wolfskopf auf der Brust, Rückenbaum (Weltenbaum zwischen den Schulterblättern), Rippenrunen an der Seite.
- Ganzkörper: Runenlinien vom Hals über Brust und beide Arme; Kriegerbemalung (Gesicht + Brust + Arme).
- Gesicht: Waidstreifen über die Augen, Bartrunen am Kiefer, Schläfenknoten.
Je Motiv eine Zeile in `ash_figur_teile.csv`. Bildbogen (Gesicht + Körper-UV) an S7even, dann Kontrollbilder ganze Figur.
Prüfung: Bildbogen-Urteil von S7even; `apply_figur.py --check`. Commit.

### Aufgabe 6 – Prüfungen und Handtest
Schritte: `check_figur_instal.py`, `check_figur_koop.py` (Gast sieht alle drei Tattoos und Farben), Handtest-Seite um die neuen Punkte
ergänzen (`build_figur_handtest.py`, gleiche Adresse).
Prüfung: alle PASSED. Commit, STAND, Übergabe.

## Abschluss
STAND.md und Roadmap-Zeile 11 nachtragen, Übergabe ergänzen, Handtest durch S7even. Körpermaterial mit dem Kleidungs-Chat klären.

## Offene Fragen an S7even
1. Tattoo-Farbe: **eine** Farbe für alle Tattoos (eine Zeile, Empfehlung: einfacher, wirkt einheitlich) oder **je Tattoo** eine eigene
   (drei Farbzeilen, 19 Zeilen im Kasten)?
2. Darf eine Farbe kräftig sein (z. B. leuchtendes Rot), oder nur gedeckte Naturfarben (Waid, Rötel, Ruß)?
