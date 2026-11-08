# Abschluss: Zielen und Spannen mit Essential Bow (19.–20.10.2026)

Chat „Vorlage“ (19.10.) mit Nebensitzungen „Schuss-Kombo“, „Langbogen entfernen / Bogen-Leiter“ und „Animations-Ordnung“. Plan: `docs/superpowers/plans/2026-10-19-bogen-essential-zielen.md`; Paket abgeguckt: `docs/reference/essential-bow-abgucken.md`; Befunde des Handtests 20.10.: `docs/archiv/vor-umps/tests/2026-10-20-bogen-essential-handtest-befunde.md`.

## Gebaut (mit Commits)

- **Ausgangslage:** S7even gefielen die Bogen-Animationen nicht. Umrechner-Probe (`Tools/umrechner_probe.py`) und Fab-Gerüst-Sichtung ergaben: der Umrechner ist nicht die Ursache, das Archer-Paket hat keine Bereit-Haltung (schon „zielen“ ist die Ankerhaltung). S7even kaufte **Essential Bow and Arrow** (space.bar.anim, Fab 0a4e5d50), Umzug nach `Ash/Content/Vendor/EssentialBowAndArrow` → `docs/reference/vendor-migrationen.md`, Lizenz in `docs/reference/lager-lizenzen.md`.
- **Aufgaben 1–5 (19.10. mittags bis abends):** 109 Clips (Stil A stehend/geduckt, Stil C, Zielversatz-Posen, Leerlauf) mit `RTG_AshManny_To_MH` umgerechnet; Griff-Sockel auf die Zuglinie gedreht, später von S7even selbst gelegt und per `zuglinie_essential` nachgedreht; Zeilen `Ash_Bogen_Ess_*` und Zielversätze `AO_AshEssential_*`; AC_AshBogen mit Zustand 6 Nachladen; Zielversatz am Graph-Ende (ApplyMeshSpaceAdditive, `ao_ende`), Neigung mitgeführt. Commits 19.10. bis `6ed86a6aa`, `8e31d5c3e`, `961cdab94`.
- **Aufgabe 7 (S7even: Taste F, Fackel T, Nahkampf wie im Paket):** Nahkampf-Kette B1–B5 = Attack_01/02/05/07/09 (Salto), Schuss-Kombo S1–S3 = Attack_10/13/14 auf Linksklick ohne Zielen (AC_AshKampf Rollen 16–18), Melee-Versatz, Paket-Abgleich Tempo/Kette/Wurzelweg/Drehung/Schweif (Nebensitzung, `19a39aa06`).
- **19.10. spät (Handtest-Befunde S7even):** Pfeilachse rechts vom Holz (`PfeilSeite` je Bogen, Ende bleibt an Sehne und Fingern, `fc1e0e1a7`, `ed83b81a9`), Pfeil liegt gesenkt eingelegt, einstufiges Spannen (rate_scale 0,5), Erstladen nach dem Ziehen (`67160826a`, `f901e7c99`, `befc83f9c`), Glitches an den Montage-Übergängen (Einblendungen 0,25 s, `dbc24de6c`, `3cece8d47`), Griff-Sockel von S7even (`3e4c30b0e`).
- **Nebensitzung Bogen-Leiter:** Langbogen gelöscht, Jagdbogen heißt Hartholzbogen, legendärer Bogen 1,5-mal so dick, Stufen Holz 0 / Hartholz 2 / Legende mit Boss-Zutat (`c08307f2f`, `c8aca09ec`).
- **Nebensitzung Animations-Ordnung (20.10. nachts):** 379 Clips nach `A_Ash_<Bereich>_<Aktion>`, 1018 ins Archiv, 27 Archer-Zeilen weg (`03d21676a`).
- **Handtest 20.10. abends (24/24, 17 OK), sieben Befunde gebaut (`9d8b862ce`, `4147d2de7`):** Laden nötig bei leerem Köcher; Erstladen mit Reload_Hip; Zieh-Montage sofort einblenden (ZiehEin 0); Pfeil bleibt nach kurzem Klick liegen; Kombo-Sehne löst an der Marke; Melee-Versatz nur B1–B3, neu gemessen; Schweif auch gezielt.
- **Zweite Handtest-Runde 20.10. 22:00 (`4f279751e`):** Kombo-Sehne springt sofort an die Hand (`SehneDirekt`); Holzbogen-Pfeilseite neu; Schweif gab es nie – `SpawnEmitterAttached` mit bAutoDestroy true zerstört das Trail-Bauteil im selben Bild, jetzt bAutoDestroy false, Effekte als Variablen `SchweifFX`/`MuendungFX`.
- **Nahkampf-Kette umgestellt (`fbe57f6a8`, `6cfa535b1`, `ca682d23f`, `065ea4b59`):** S7even „verdreht zu stark den Körper“ – Attack_01 dreht die Brust 110° gegen das Becken (gemessen `schlag_drehung`, Umrechnung = Paket); Kette jetzt Attack_05, 02, 04 (31°), 07, Salto; im Gehen B1 als ruhige Oberkörper-Fassung (`OBEN_ERSATZ`), B4/B5 Ganzkörper (Salto taugt nicht „nur oben“).
- **21.10. früh (Nachtmodus, abgebrochen):** Griff-Sockel der drei Bögen auf die Faustmitte geschoben (`288fd8f7d`, `bogen_griff.py faust`, Ich-Sicht-Bilder `ego_bild`); S7even nicht zufrieden („du bekommst das nicht hin“), nicht abgenommen. Danach ohne ihn: Crafting-Liste neu, `check_recipe_info` repariert (Stationsstufen), Low-Poly-Liste, Handtest-Seite Gruppe 6, Prüfteile hinter das Erstladen gelegt.
- **21.10. nachmittags/abends (am PC):** Griff-Sockel der drei Bögen von S7even selbst im Animations-Editor gelegt (A_Ash_Bow_Draw_Loop), Zugweg und Pfeilseite nachgezogen (`dac362f53`). Schweif: Pfeiltempo 12000 → 6000 → 5000 brachte nichts; Ursache war, dass `P_Trail` ein **AnimTrail-Emitter** ist – ohne `BeginTrails` (zwei Sockel, Breite) geht er im selben Bild wieder aus (0 Teilchen, `schweif_zaehl`). Jetzt Sockel `Trail_01/Trail_02` an `SM_AshArrow*` **quer** zur Pfeilachse (hinten, 45°, 7 cm; längs der Achse wie im Paket war die Fläche beim gezielten Schuss null, weil der ESRPG-Pfeil genau in Flugrichtung zeigt), `BeginTrails` FromCentre Breite 3 in beiden Schussfunktionen (`2c9050a86`, `d514be5fb`). Pfeiltempo 5500 (S7even: Weite etwas höher). Festes Schweif-Bauteil am Pfeil wie im Paket probiert und zurückgebaut (gleicher Fehler). S7even: „cool, endlich sieht man es“ – Kapitel vorerst beendet.
- **21.10. spät (S7even: „Pfeil schlägt links vom Ziel ein“):** Messung `treffer_mitte`/`treffer_kopf`: seitlich trifft der Pfeil den Kamera-Zielpunkt auf 0–4 cm; der weiße Punkt ist unser Zielpunkt `WBP_AshReticle` in der Bildmitte; was fehlte, war die Höhe (Schwerkraft: 25 cm tiefer auf 16 m, 60 cm auf 25 m, Kopf → Oberarm). Abschuss ballistisch über `SuggestProjectileVelocity` gebaut (`add_bogen.mjs ballistik`, 15 m Kopf und Brust genau), dann auf S7evens Wunsch **abgeschaltet** („der Pfeil soll normal fliegen, bei weiten Zielen höher zielen“): Stellknöpfe `PfeilFlachBis` (0 = aus) und `PfeilSchwerkraft` (1,0) in AC_AshBogen, §47. Rote Flugspur per DrawDebugLine zum Testen (Schalter `BP_AshPfeil.Spur`). Pfeiltempo 7000.
- **Aufgabe 6 (20.10.):** `BgSchnellStarten` (Zustand 7, unerreichbar) entfernt; Handtest-Liste Runde 5; Anleitung §41.3 (Clip-Satz Fernwaffe) und §47 (Bedienung, Stellknöpfe); `check_combat_anims.py` und die Spike-Teile von `check_gasp_bewegung.py` stillgelegt.

## Entscheidungen

- Gezielt = Stil A (rechte Taste, voll spannen); Linksklick ohne Zielen = Hüftschuss-Kombo Stil C wie die Demo; Bogen-Schlag auf F, Fackel auf T; keine Halb-Spannung mehr.
- Schulterkamera beim Zielen bleibt ESRPG (Versatz 0/40/0, Arm 75 cm); Schweif immer beim Schießen.
- Griff-Sockel: S7evens Lage gilt, Skript dreht nur auf die Zuglinie nach.
- Zustand 7 Schnellschuss bleibt als totes Gut in den Abfragen, bis die jeweilige Funktion ohnehin neu geschrieben wird.

## Gelernt

- Montagen auf demselben Kanal überlappen lassen, nie eine Lücke; Einblendungen nach Clips mit anderer Haltung 0,25 s.
- Ein Nachlade-Clip aus der falschen Haltung verdreht beim Einblenden den Arm (Rotations-Blend); Paket-Clips je Haltung nehmen (Reload_Back aus dem Zielen, Reload_Hip gesenkt).
- Attack_07 und der Salto halten im Paket den Leerlauf-Griff – Versätze je Clip messen, nicht pauschal je Rolle.
- Prüf-Schrittlisten laufen in Listenreihenfolge (ein Schritt je Bild): Proben hinter späteren Schritten mit `STEPS.sort` ordnen; Pfeilgabe per DebugGiveItem erzeugt einen Lade-Ruckler.
- `(bind z …)` in der DSL ist ein Abgriff, kein Schnappschuss; `GetComponentByClass` trifft ESRPGs leeres SkeletalMesh-Bauteil (Tag `AshBogenSK` nutzen); DSL mit Cast nicht rückschreibbar, Funktionen aus der Vorlage neu schreiben.
- Nach einem Editor-Neustart den MCP-Server per Python starten.

## Fehler

- Zucken beim ersten Ausrüsten: die Oberkörper-Grundhaltung unter der Zieh-Montage springt im ersten Bild (70 cm); Weichen-Einblendung, CurrentWeapon 0 bei Haltung 4 und die Suche nach einer zweiten Montage brachten nichts. Umgangen mit ZiehEin 0, Rest 24 cm im ersten Clip-Bild.
- Aim_Begin vor dem Erstladen wirkte wie ein Schuss-Ansatz (S7even 5.1); erst der Hüft-Reload löste es.
- Zwei Prüfteile scheiterten an der Listenreihenfolge der Schritte, nicht am Spiel.

## Offen

- Abgenommen 21.10.: alle Befunde außer 5.15 (Einzelheiten fehlen). Bogenwerte je Bogen (BogenTempo/Kraft/Spannzeit) im Kapitel Schaden an die Bogen-Blueprints? (STAND Punkt 8).
- Koop-Geh-Taste erreicht den Server nicht (`koop_gehen` rot, Nacht 21.10.).
- Zucken beim ersten Ausrüsten: Quelle in der Jess-Schicht suchen, falls es trotz ZiehEin 0 noch auffällt.
- Koop-Prüfung (`koop_r1`) mit dem Essential-Ablauf; Zustand-7-Reste beim nächsten Umbau streichen; Rezept des legendären Bogens mit dem ersten Boss.
- Nichts gepusht, alles lokal auf `phase0-fundament`.
