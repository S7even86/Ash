# Bogen-Kapitel – Nachtbericht 19.10.

S7evens Punkte vom späten Abend des 18.10. (nur noch am Handy, dann „Nachtmodus“). Prüfungen im Spiel liefen einzeln, mit Blick auf
den Grafikspeicher (Spitze ~14,2 GB). Den Editor habe ich mir mit dem Chat „Archery“ (Einstellungen/Sprache) abwechselnd geteilt.

## Gebaut

| Punkt | Was | Prüfung | Commit |
|---|---|---|---|
| 1 Bogen weggesteckt, Bogen-Haltung blieb | Weggesteckt bleibt der Bogen als Gegenstand eingetragen, nur die ESRPG-Haltung geht auf „ohne Waffe“. Haltung 4 (Animation, `AshFindPuppet`) und `BgHatBogen` (Bogen-Zustand, Tempo, Drehen zur Kamera) prüfen jetzt zusätzlich die Haltung | `check_bogen.py wegstecken_haltung` rot → grün; `sehne`, `archer_ziehen` grün | 60206aeac |
| 4 Pfeil zeigt zur Seite | Der Jagdbogen zeigte im Pfeil-Bauteil wieder den alten ESRPG-Pfeil `SM_Arrow` (Länge auf Y) → 90° quer. Alle vier Bögen auf `SM_AshArrow_Wood`; `AshBogenPfeil` setzt zusätzlich das Modell der gewählten Pfeilart (wie der Köcher) | `pfeil_lage` rot (90°) → grün (0°) | 5e474c27f |
| 7 Legendärer Bogen dicker | Körper und Zierranke 25 % dicker (Querschnitt um die Mitte des Körpers), Haken an den Spitzen, Sehne und Kollision unverändert; festes Modell und Skelett-Bogen neu eingespielt. Werkzeug `Tools/blender/bogen_dicker.py` | `sehne_alle` grün (Zuglinie 0,0 cm, Zugweg 73,3 cm); Vorher/Nachher-Bild ans Handy | bb0a8aeb4 |
| 2 Aufheben, danach losgelaufen → Gleiten | Ganzkörper-Aufheben nur im Stand; läuft die Figur innerhalb von 2,5 s los, bricht es mit 0,2 s Überblenden ab (der Gegenstand ist schon aufgehoben). Im Laufen gibt es kein Ganzkörper-Aufheben | `check_gasp_bewegung.py aufheben_lauf_bew` rot (2 Fehler) → grün; `handlung_bew` grün | c04627762 (ohne `BFL_AshWorld`, siehe Offen) |
| 6 Schießstand | `Tools/place_schiessstand.py`: auf dem Weg östlich der Klima-Tür (x 6900, y 0, Schussrichtung Osten) ein Tisch mit allen vier Bögen und je 50 Feuerstein-, Holz-, Eisen- und Stahlpfeilen (Rezeptbuch, aktuelle Modelle aus DT_Items), Scheiben auf 10/20/30 m mit Schildern (Grundformen, keine neuen Dateien). Platz: Boden der Karte im 10-m-Raster abgetastet – außerhalb der Räume gibt es Boden nur im Westen (Wald), im Wolfsfeld und auf diesem Weg | `check_bogen.py schiessstand`: 3 Schüsse, alle 3 stecken in der 10-m-Scheibe; Bild ans Handy | 6b530a0cb – **Karte nicht gespeichert** (siehe Offen) |
| 5 Block D (Unterarm) | `Tools/archiv-altes-ash/bogen_drall.py`: in 256 Ziel-, Treffer-, Tod- und Ausweich-Animationen wandert die Drehung des Unterarms um die eigene Achse (vorher bis 143°) Bild für Bild ins Handgelenk; nur wo verdreht (weich ab 20°, voll ab 50°), die 313 übrigen (unter 20°) und die Zusatz-Posen (LookAt) unverändert. Je Animation gegen vorher geprüft: Hand und Finger 0,00 cm / 0,00°. Alter Laufzeit-Knopf (60°) auf 0 – er stand ohnehin schon auf 0 | `sehne_alle`, `sehne`, `pfeil_lage` grün; Vorher/Nachher-Bilder ans Handy | 74176a44a |

## Entscheidungen (von mir getroffen, bitte prüfen)
- **Block D** habe ich auf den Unterarm beschränkt (dein Hinweis „nicht bei allen Anims ist der Arm verdreht“). Restdrall: 0° bei voll verdrehten Bildern (die 0°-Variante vom Abend), weicher Übergang 20–50°. Griff, Durchdringen und Schläge der 21 Haupt-Animationen habe ich nicht einzeln angesehen – dafür brauche ich deine Augen oder Bilder je Animation.
- **Schießstand-Platz:** auf dem Weg zur Kampfecke (dort ist Boden, nichts im Weg); Pfeile, die vorbeigehen, landen auf dem Weg dahinter.

- **Aufheben im Laufen:** kein Oberkörper-Griff, sondern gar keine Animation (Gegenstand wird trotzdem aufgehoben). Ein Oberkörper-Griff im Laufen ginge mit eigenen Zeilen auf dem Kanal UpperBody – vorher prüfen, ob die Aufheben-Animationen Wurzelbewegung haben.
- **Abbruch-Zeitfenster** fest 2,5 s statt der Animationslänge (einfach, reicht für alle vier Aufheben-Animationen).
- **Legendärer Bogen:** 25 % dicker. Mehr oder weniger: `bogen_dicker.py … <Faktor>` neu laufen lassen (aus `Ash/Saved/BogenRig/Legend.fbx`), dann einspielen wie im Bericht.
- **Pfeil-Modell am Bogen** folgt der gewählten Pfeilart (Feuerstein/Holz/Eisen/Stahl), wie die Pfeile im Köcher.

## Gelernt

- **Haltung beim Wegstecken:** ESRPG lässt den weggesteckten Bogen als `UsableItemActor` stehen, nur `Stance` geht auf COMMON. Jede „hat Bogen“-Abfrage braucht beides.
- **DSL-Anzeige:** `Class|BPCharacterPlayer|GetStance` liest sich beim Zurücklesen als `SandboxCharacterCMCABP|GetStance` – nur Anzeige; der Prüflauf zeigt, dass es richtig liest. `BPCharacterBase|GetStance` gibt es nicht, `BPCharacterHuman|GetStance` lässt sich nicht an die Figur hängen.
- **Sammel-Funktionen:** `AshKomboLenken` hatte live einen Aufruf mehr als das Skript (`AshGehenTempo`). Neue Aufrufe nur anhängen (Muster Schritt `gehen`), nie die Funktion neu schreiben.
- **Prüf-Rahmen `check_gasp_bewegung.py`:** Teile ohne Endung `_bew` laufen mit der Spike-Figur (Ausnahme „NoneType … get_class“).
- **Blender-Körper erkennen:** Teil mit den meisten Punkten ist nicht immer der Bogenkörper (legendärer Bogen: Zierranke 267 Punkte, Körper 178) – Teil über die ganze Länge nehmen.

## Fehler (meine, gefunden und behoben)

- `bogen_dicker.py` nahm zuerst die Zierranke als Körper → rechter Wurfarm und Haken verbogen; auf dem Kontrollbild gesehen, vor dem Einspielen behoben.
- `BgHatBogen` war kurz leer (falscher Klassen-Name ließ das Schreiben abbrechen) – sofort mit der bewährten Schreibweise neu geschrieben, Prüfläufe grün.

## Offen
- ~~L_AshTests ungespeichert~~ – 19.10. morgens (S7even: „Schießstand in Raum Schlafen, Betten woanders hin, Bögen/Pfeile liegen nicht sauber“): Schießstand in den Raum Schlafen umgezogen (3 Tische, Gegenstände nach Modell-Grenzen mittig und flach auf der Platte, Scheiben 10/20/27 m), Bett/Schlafrolle/Standfackel/Kadaver nach Später 3 (Schild „SCHLAFEN“, alter Raum „SCHIESSSTAND“, `build_testgelaende.py` MOVES nachgezogen); `schiessstand` grün, Karte gespeichert.
- **`Bow_InPlace_Aim_Pull_Halten_MH`** war am Abend als ungespeichert markiert, beim Umbau aber gespeichert (sonst hätte das Werkzeug sie ausgelassen) – sie ist jetzt mit umverteiltem Drall committet.
- **Nicht versioniert:** `Archer/Bow_InPlace_Aim_Pull_MH/Driving_Bow_InPlace_Aim_Pull_MH` (Sequencer-Sequenz vom „Edit in Sequencer“-Versuch) liegt jetzt als Datei im Ordner – brauchst du sie? Sonst löschen (nur mit deinem Ja).
- **`Bow_Sprint_MH`** und `ABP_AshFigur` sind geändert, aber nicht von mir in dieser Nacht – nicht committet.

- ~~`BFL_AshWorld` nicht committet~~ – 19.10. morgens auf S7evens Ja samt der älteren offenen Änderungen committet (c175e4beb).
- **3 Finger verdreht:** Screenshot kam nicht an – bitte nochmal schicken.
- **4 Pfeile im Köcher:** nicht geprüft (falls die gemeint waren).

## Nachtrag 19.10. vormittags (S7evens Punkte nach dem Schießstand)

| Punkt | Was | Prüfung | Commit |
|---|---|---|---|
| Maus reagiert nach ~3 s Zielen nicht | `AC_AshBogen.BgZittern` setzte voll gespannt jedes Bild die Steuer-Drehung auf die Kamera-Drehung des letzten Bildes und schluckte so jede Mausbewegung; jetzt Steuer-Drehung + nur die Änderung des Pendels. `kamera_lang` hatte „gespannt“ erst nach dem Ablassen gemessen | `maus_gespannt` rot (0°) → grün (109°); `gefuehl` grün (Zittern 0,44°) | d683fab2b |
| Nur zielen sieht voll gezogen aus | Die Archer-Zielhaltung ist schon voll gezogen (Hände 67 cm, gespannt 75 cm), die Sehne blieb in Ruhe. Neue Hand-IK: beim Zielen liegen die Finger an der Sehne, beim Spannen geht die Hand mit dem Spann-Anteil zurück (Stellknopf `SehneHand`) | `sehne_hand` rot (Finger 54–57 cm von der Sehne) → grün (0,1–2,3 cm); `sehne`, `kern`, `archer_zielen` grün; Bilder ans Handy | siehe unten |
| Pfeil passt gespannt nicht zu den Bögen | Pfeil saß Handgelenk → Handgelenk (Kerbe 7,7 cm neben den Fingern, Achse 3–5 cm am Griff vorbei); jetzt Kerbe am Finger-Sockel `AshString_R`, Achse durch den Griff | `sehne_hand` alle vier Bögen: Kerbe 2,0 cm, Achse 0,0 cm | siehe unten |

- `archer_zielen` war einmal rot (Montage des starken Schusses zum Messzeitpunkt nicht mehr aktiv), beim zweiten Lauf grün – Messzeitpunkt wackelt.
- `ABP_AshFigur` mit committet: die ältere offene Änderung war mein Speichern vom Unterarm-Knopf in der Nacht (01:00).
- **Mittags (S7even: „beim Ziehen wird der Pfeil krumm, gespannt passt er wieder“):** Mein erster Sehnen-Griff blendete beim Spannen die IK-Stärke von 1 auf 0 – die Hand lief im Bogen bis 32 cm neben der Zuglinie, der Pfeil stand bis 45° schräg. Jetzt führt der Griff die Finger auf der Zuglinie (`sehne_hand`: höchstens 0,3 cm, Pfeil unter 2°). Dabei gefunden: die Ellbogen-Beugung des Bogenarms (20°) drehte den Bogen mit, der Anker der Animation lag gespannt 21 cm neben der Zuglinie (ohne Beugung 0,0 cm). Ausgleich am Handgelenk (Bogen zeigt wie in der Animation, Arm bleibt gebeugt) -> 8,5 cm; gespannt hält der Griff die Finger jetzt auf der Linie bei 0,927 des Zugwegs (`SehneVoll`), der Arm darf sich dafür bis 15 % strecken. Bilder zielen/ziehen/gespannt ans Handy.
- **Offen:** Prüfung `ellbogen` ist rot (voll gespannt 150°, soll 110–140) – seit der Umstellung auf die Archer-Animationen nicht mehr gelaufen, nicht durch diese Änderungen (der neue Knoten dreht nur das Handgelenk). Ob der Bogenarm gespannt gebeugter sein soll, entscheidet S7even.
- **S7even 19.10. mittags: „kommt in die richtige Richtung, sieht aber echt noch weit weg von gut aus – wir machen das anders, ich wähle eine andere Vorlage.“** Befund für den nächsten Schritt: Archer Animset Pro hat keine Haltung „Bogen oben, Hand an der Sehne“ – Zielen ist immer voll gezogen (Hände 67 cm, Aim_Pull 67→75). Einzige echte Bewegung „Hand an die Sehne, durchziehen“: `Shoot_2_Aim_02` 0,87–1,37 s (nach dem Schuss), Probebilder `check_bogen.py bereit_bild`. Weitere Quelle im Haus: `Vendor/ArcherySystem` (Paragon-Sparrow: `Primary_Fire_*`, `Primary_Fast_Fire_GrabArrow`, `RMB_Drawback`, `Fire_Arrow_Grab_new`). Der Sehnen-Griff (`SehneHand`, Ausgleich `ellbogen_gegen`) bleibt bis zur neuen Vorlage an; mit der neuen Vorlage prüfen, ob er noch gebraucht wird (SehneHand 0 schaltet ihn ab).
- Gespeichert und mit committet: `BP_UsableItem_Bow` (ESRPG-Vorlage, auf der Platte seit 17.10. 17:32 geändert, nicht committet) und `BP_AshLegendBow` (nur neu kompiliert). Nicht gespeichert: `WBP_AshSettings`/`WBP_AshSettingRow` (offene Arbeit des Chats „Archery“), `Bow_Sprint_MH` nicht von mir.
- **Sparrow-Sichtung (S7even: „schau dir die Sparrow-Animationen an, zeig mir Probebilder“):** `check_bogen.py sparrow_bild` tauscht nur im Spiel das Körpermodell gegen das UE4-Mannequin des Pakets (keine neuen Dateien) und fotografiert 8 Posen von zwei Seiten; Übersichten `Ash/Saved/BogenRig/Sparrow_Uebersicht_seite.png`/`_vorn.png`. Hände-Abstand: Zielen 27 cm (Hand an der Sehne), Durchziehen 27→81 cm in 0,26 s (`Primary_Fire_Slow_Altered`, müsste verlangsamt werden), tief 32→92 cm in 2,5 s (`RMB_Drawback`), Halten 92 (`RMB_Loop`), Schuss 81→106→27 (`Fire_Arrow`, endet wieder an der Sehne). Gleiches Skelett-Gerüst wie Archer (UE4-Mannequin) – Umrechner `RTG_Archer_To_MH` sollte passen. Lizenz: Fab, erworben, steht in `lager-lizenzen.md`. Entscheidung offen (S7even).
