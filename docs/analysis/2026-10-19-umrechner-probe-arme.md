# Umrechner-Probe Arme und Hände (19.10.2026, Chat „Vorlage“)

Anlass: S7even gefallen die Bogen-Animationen nicht („viele Fehler, Gliedmaßen verdreht, läuft alles andere als rund“) und er überlegt,
ein fertiges Kampf-Gerüst zu kaufen (siehe [Kampfgerüst-Sichtung](2026-10-19-kampfgeruest-sichtung.md)). Vor jeder Kaufentscheidung sollte
geklärt sein, ob der MetaHuman-Umrechner die Ursache ist, denn jedes gekaufte Paket liefe durch denselben Umrechner.

## Gebaut
- `Tools/umrechner_probe.py` (bauen · messen · bilder <clip> <vorn|seite> · aufraeumen). Drei Archer-Clips (Zielen gespannt
  `Bow_InPlace_Aim_Pull`, Ausweichen `Bow_Dodge_B_01`, Treffer `Bow_Hit_Reaction_B_01`) in vier Fassungen:
  Quelle (UE4-Mannequin), Aktuell (Spiel-Fassung mit Drall-Umverteilung vom 19.10.), Roh (`RTG_Archer_To_MH` frisch, ohne Drall-Fix),
  Auto (Epics automatischer Weg: Auto-Ketten + Auto-Ganzkörper-IK + Pose angeglichen, frisch gebaut).
- Messung je Clip an fester Stelle: Ellbogenwinkel r/l, Handlage r/l zum Becken in % der Armlänge, Unterarm-Drall r, Fußgleiten.
- Vier Bilder (vier Figuren nebeneinander, MetaHuman mit Kleidung als zweiter Figur) in `Ash/Saved/UmrechnerProbe/`.
- Probeordner `/Game/Ash/Dev/Spike/UmrechnerArcher` und Probefiguren danach wieder gelöscht.

## Ergebnis

| Clip | Fassung | Ellbogen r/l | Hand r (% Armlänge) | Unterarm-Drall r | Gleiten l/r |
|---|---|---|---|---|---|
| Zielen gespannt | Quelle | 41/168° | -31, -41, 114 | **-119°** | 0/0 |
| | Aktuell | 40/170° | -38, -34, 108 | 0° | 0/0 |
| | Roh | 40/170° | -38, -34, 108 | -104° | 0/0 |
| | Auto | 40/170° | -38, -33, 107 | -107° | 0/0 |
| Ausweichen | Quelle | 139/146° | -50, 39, 54 | 23° | 41/15 |
| | Aktuell / Roh / Auto | 142/149° | -53, 48, 47 | 22–23° | 43–44/10–12 |
| Treffer | Quelle | 116/116° | -87, 45, 75 | 31° | 48/37 |
| | Aktuell / Roh / Auto | 118/118° | -88, 52, 66 | 21–32° | 34–45/23 |

- Unser Umrechner und Epics automatischer Weg liefern dieselben Posen: Ellbogen auf 2° genau, Hände auf wenige Prozent Armlänge an der Quelle.
  Auf den Bildern sind die drei MetaHuman-Fassungen nicht zu unterscheiden.
- Der Unterarm-Drall beim Zielen (-119°) steckt in der Quelle. Nur die Fassung mit Drall-Umverteilung hat ihn weg.
- **Der Umrechner ist nicht die Ursache der verdrehten Gliedmaßen.** Was im Spiel stört, muss aus der Quelle (Archer-Paket), aus der
  Drall-Umverteilung selbst oder aus den Laufzeit-Eingriffen kommen (Sehnen-Griff, Ellbogen-Beugung, IK, Mischungen zwischen Clips).

## Entscheidungen
- Kein Umbau des Umrechners. Der Vergleich vom 14.10. (Füße) und diese Probe (Arme) sind damit abgeschlossen.
- Ein gekauftes Gerüst würde das Problem nicht lösen: seine Animationen liefen ebenso sauber durch, die Unterschiede entstehen danach.

## Gelernt
- `SkeletalMeshComponent.set_update_animation_in_editor(True)` ist der Weg, damit eine Animation im Editor-Fenster ohne Play steht;
  `set_editor_property("update_animation_in_editor")` wird abgelehnt, `tick_animation` gibt es in Python nicht.
- Der MetaHuman-Körper `SKM_MH_Ash_M_BodyMesh` ist unter der Kleidung ausgeschnitten; für Bilder braucht es `MH_Ash_M_Outfits` als zweite Figur
  mit derselben Animation (gleiches Skelett).
- `duplicate_and_retarget` ist in 5.8 als veraltet markiert (Nachfolger `RunBatchRetarget`), läuft aber noch.
- HighResShot wird erst im nächsten Bild geschrieben: je Bild ein eigener Fernaufruf, dazwischen einige Sekunden warten.

## Fehler
- Drei Anläufe für die Bilder (Play lief, falsche Eigenschaft, Kleidung fehlte). Vor dem nächsten Bild-Werkzeug die Python-Schnittstelle prüfen.

## Offen
- Woher die Störungen im Spiel kommen: S7even soll die schlimmsten Stellen benennen (Clip, Moment), dann Spiel-Fassung gegen reine
  Animation im Animationsfenster vergleichen (Laufzeit-Eingriffe aus/an).
- Bilder liegen nur in `Ash/Saved/UmrechnerProbe/` (nicht im Repo).
