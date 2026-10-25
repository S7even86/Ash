# Handtest: Sichtbare Kleidung (25.10.2026)

Plan: [2026-10-25-kleidung.md](../superpowers/plans/2026-10-25-kleidung.md) · Entwurf: [2026-10-25-kleidung-design.md](../superpowers/specs/2026-10-25-kleidung-design.md)
Prüfseite mit Urteils-Knöpfen: siehe STAND (Sammlung `handtest`). Play-Prüfungen `check_kleidung.py anlegen/fremd/alle` waren am 25.10. grün.

Ort für alle Punkte: `L_AshTests`, Test-Kiste „Kleidung“ (Beute-Zeile `Ash_Debug_Kleidung`: Leinenhemd, Leinenhose, Wollwams, Wollhose,
Lederwams, Lederhose, Schuhe, Lederstiefel, Siegelkette). Anlegen: Gegenstand im Inventar auf den Ausrüstungsplatz ziehen.
Urteile: passt / falsch / später.

| Nr. | Punkt | So geht's | Erwartet |
|---|---|---|---|
| 1 | Standard ohne Kleidung | Spiel starten, an sich herunterschauen, in der dritten Person um die Figur drehen | Nur eine beige Leinen-Bruche, kein Hemd; Oberkörper, Arme, Beine nackt und vollständig (kein Loch am Rumpf) |
| 2 | Leinenhemd | Aus der Kiste nehmen, anlegen | Helle Tunika (ROG T1 weiß) sitzt am Körper, bewegt sich mit; Rumpf und Oberarme stoßen nicht durch |
| 3 | Leinenhose | Anlegen | Leichte Hose sitzt, Bruche verschwindet, Ober- und Unterschenkel stoßen nicht durch |
| 4 | Schuhe | Anlegen | Leichte Stiefel an den Füßen, Zehen weg |
| 5 | Wollwams | Anlegen (Hemd vorher ablegen) | Dickere Tunika T3 mit rotem Kragen, Unterarme unter den Ärmeln weg |
| 6 | Wollhose | Anlegen | Gleiche Hose wie Leinen, dunklerer Stoff |
| 7 | Lederwams, Lederhose, Lederstiefel | Alle drei anlegen | Lederrüstung mit Kapuze komplett, Hände und Gesicht sichtbar, nichts stößt durch |
| 8 | Ablegen | Alle Teile zurück ins Inventar | Figur wieder im Standard (nur Bruche), Haut überall vollständig |
| 9 | Kombinationen | Leinenhemd + Lederhose + Schuhe; Wollwams + Wollhose + Lederstiefel | Alles sitzt, keine Löcher an den Übergängen Knie/Knöchel/Handgelenk |
| 10 | Bewegung | Mit Leder-Satz laufen, sprinten, ducken, springen | Kleidung folgt der Figur, kein Flattern, kein Versatz |
| 11 | Kampf | Mit Leder-Satz Schwert ziehen, Kombo, Block; Bogen zielen und schießen | Kein Durchstoßen an Schultern und Ellbogen, Griff-Sockel sitzen wie vorher |
| 12 | Ich-Sicht | Ich-Sicht an, nach unten und auf die Hände sehen | Ärmel und Stiefel sichtbar, kein Stoff vor der Kamera |
| 13 | Abstand | Mitspieler oder Spiegel: Figur aus 10 m und 30 m ansehen | Detailstufen von Kleidung und Körper springen nicht sichtbar gegeneinander |
| 14 | Koop | Zweiter Spieler tritt bei, Host trägt Leder | Gast sieht die Kleidung des Hosts sofort, Host die des Gastes nach dessen Anlegen |
| 15 | Tod und Wiederbelebung | Mit Kleidung sterben, wiederbeleben | Kleidung wieder am Körper (Ausrüstung bleibt am Spieler) |
| 16 | Speichern und Laden | Mit Kleidung speichern, Karte neu laden | Kleidung sitzt nach dem Laden |
| 17 | Rezepte | Werkbank öffnen (Beruf Leder Stufe 2, Konsole `ke * AshTestBeruf Leder 3`) | Schuhe und Lederstiefel herstellbar, Zutaten Leinen/Leder bzw. Leder/Sehne |
| 18 | Leinen-Farbe | Bruche im Licht und im Schatten ansehen | Wirkt wie ungefärbtes Leinen, nicht weiß, nicht grau |

**Entscheidungen für S7even** (Prüfseite „Kleidung Passform“): Tunika und Farbe für Leinenhemd und Wollwams.
