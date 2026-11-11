# Plan: Test-Figur zum Vergleichen von Schwert-Animationssätzen

## Ziel
Wunsch von S7even am 24.10.: Die Schwert-Animationen nicht mehr nach Bildern beurteilen, sondern selbst spielen.
Dafür gibt es eine eigene Test-Figur auf L_AshTests. Auf Tastendruck wechselt sie zwischen ganzen Schwert-Sätzen:
je ein Satz pro Paket und dazu mehrere gemischte Sätze.

## Vorgaben von S7even (Fragerunde 24.10.)
- Ein Satz ist die ganze Schwert-Belegung: Stehen, Gehen, Joggen, Sprint, leichte Kombo (Linksklick), schwere Kombo
  (Rechtsklick), Lauf-Angriff, Block (Strg), Parade und Konter, Ziehen und Wegstecken.
- Je ein Satz für jedes Paket mit Schwert-Animationen, dazu Mischungen. Die Mischungen stellt Claude zusammen, ruhig viele.
- Der Wechsel soll auf dem einfacheren Weg gehen. Gewählt ist: eine Taste für den nächsten Satz, eine für den vorigen,
  der Name des Satzes steht kurz im Bild.
- Die Test-Figur ist eine eigene Figur. Die echte Spielfigur, ihre Tabelle und ihr Griff bleiben unberührt.
- Getestet wird auf L_AshTests, in einer eigenen Ecke, ohne Gegner.
- Alle fehlenden Pakete dürfen aus dem Lager nach Ash umziehen.

## Lösung
- **Daten je Satz.** Die umgerechneten Clips liegen unter `/Game/Ash/Dev/AnimTest/<Satz>/`. Die Zeilen stehen in
  einer eigenen Tabelle `DT_AshAnimTest` mit Zeilennamen der Form `<Satz>_<Rolle>`, nicht in DT_AshAnimations_Player.
  Je Satz gibt es einen Bewegungsraum `BS_AnimTest_<Satz>`.
- **Test-Figur.** `BP_AshAnimTestFigur` ist ein Kind von BP_AshPlayerCharacter. Sie hält alle Sätze als flache Listen.
  Das Werkzeug `Tools/archiv-altes-ash/anim_testsaetze.py` schreibt diese Listen. Beim Wechsel kopiert die Figur die Werte ihres Satzes
  in ihr eigenes AC_AshKampf: Zeilen, ZeilenOben, WeiterVon, WeiterBis, Abbruch, Block- und Haltungs-Schleife. Ebenso
  in ihr eigenes AC_AshHolster: Zieh- und Wegsteck-Clip mit Griffzeit. Außerdem setzt sie den Bewegungsraum in der
  Animations-Logik und den Versatz des Schwerts in der Hand.
- **Animations-Logik.** Der Bewegungsraum fürs Schwert wird umstellbar (Variable `AshSchwertBS`). Voreingestellt ist
  BS_Ash_Sword_Combat, für die echte Figur ändert sich also nichts.
- **Fehlende Rollen** eines Pakets kommen aus dem heutigen BCD-Satz. Im Bild steht dann „geliehen: …“.

## Was nicht dazugehört
Gegner, Koop-Abgleich der Test-Figur, Hinrichtungen und Schleich-Angriff (sie bleiben bei den heutigen Clips),
Aufladen (ist aus). Die Scheide sitzt bei allen Sätzen an derselben Stelle. Bei Paketen, die vom Rücken ziehen,
greift die Hand deshalb ins Leere.

## Aufgaben
1. Pakete umziehen: Kubold SnS, Quaternius, Open World Locomotion, Flexible Combat (ganz), Free Anims Mix,
   jeweils per robocopy ohne Karten. Prüfung: `check_vendor_migration`. Eintrag in vendor-migrationen.md und lager-lizenzen.md.
2. Rollen je Paket wählen: Liste in `Tools/archiv-altes-ash/anim_testsaetze.py` (SAETZE), Mischungen ebenda.
3. Umrechnen, Tabelle, Marken, Bewegungsraum und Werte je Satz: `anim_testsaetze.py bauen`. Prüfung: `anim_testsaetze.py pruefen`.
4. Test-Figur, Tasten und Anzeige bauen (`Tools/archiv-altes-ash/add_animtest.mjs`), dazu die Variable in der Animations-Logik.
5. Test-Ecke auf L_AshTests mit Schild und Startpunkt.
6. Im Spiel prüfen: Bildserie je Satz (Stehen, Laufen, Hieb).
7. Unterlagen: Anleitung §51, STAND, Handtest-Liste.

## Abschluss
S7even spielt die Sätze durch und vergibt Urteile. Der Gewinner wird danach in die echte Figur übernommen
(`schwert_kampf.py` mit der Rollen-Liste des Satzes).
