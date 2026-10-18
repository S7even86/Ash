# Entwurf: Bogen-Bewegung aus Archer Animset Pro (18.10.2026)

## Ziel

Die ganze Bewegung mit Bogen kommt aus einem zusammenpassenden Satz: Archer Animset Pro (Kubold), rund um den Stand
`Bow_InPlace_Idle_01` (Karte `L_Sichtung_6_Bogen`, B1). Jede Bewegung hat ihren vollen Umfang mit allen Richtungen.

## Vorgaben von S7even

- Rechte Maustaste nur zielen. Linke Taste beim Zielen schießt, ohne Zielen schlägt sie die Nahkampf-Kombo.
- Der Stand ohne Zielen soll aussehen wie `Bow_InPlace_Idle_01`. Nach einer Weile kommt `Idle_02`.
- Auswahl auf der Seite „Bogen-Auswahl“ (Artifact VEKoAvHk5yQRUR21UczRY8): überall der Archer-Satz. Sprint (Mocap `Bow_Sprint`, B368)
  und die Nahkampf-Kombo (Mocap `Bow_Melee01…05`) bleiben.
- Beim Zielen bewegt sich der Oberkörper mit der Blickrichtung, die Beine laufen weiter.
- Je Platz der volle Bewegungsumfang mit den passenden Richtungs-Animationen.

## Lösung

**Quelle.** Für die Fortbewegung die In-Place-Fassungen, gemessen: kein Wurzel- und Beckenweg.
- Fuß-Tempo: Gehen 160, Laufen vorwärts 353, seitlich und rückwärts 288–296, geduckt 145 cm/s, mit Zielen gleich.
- Ausweichen, Drehen, Treffer, Tod und Sprung kommen aus den Root-Motion-Fassungen, weil dort der Weg zählt.

**Umrechnen.**
- Neuer Umrechner `RTG_Archer_To_MH`, als Kopie des bewährten UE4-Mannequin-Umrechners `RTG_CCA_To_MH`. Das Rig ist vollständig, mit allen Fingern.
- Ziel: `Characters/Animations/Bewegung/MH/Archer/*_MH`. Die Originale im Vendor-Ordner bleiben unverändert.

**Blickrichtung.** Aus den vier Paket-Mischräumen werden vier Zielversätze. Grundlage sind die 9 Posen mit ±45° seitlich und hoch/runter.
- Stand: Kopf und Oberkörper folgen der Kamera.
- Zielen: der ganze Oberkörper.
- Geduckt: beide Fälle noch einmal.
- Sie liegen als additive Schicht über der Fortbewegung.

**Fortbewegung.** Vier Mischräume, jeweils Richtung (−180…180°) gegen Tempo:
- `BS_AshArcher_St`: Stand, Gehen und Laufen in 8 Richtungen.
- `BS_AshArcher_StZiel`: dieselben 8 Richtungen als Zielen-Fassung.
- `BS_AshArcher_Cr`: geduckt.
- `BS_AshArcher_CrZiel`: geduckt mit Zielen.
- Sie ersetzen „Patrouille aktiv“ und die Mocap-Mischräume.

**Ausrichtung.** Weil es jetzt alle Richtungen gibt, schaut die Figur mit Bogen wieder immer zur Kamera, auch ohne Zielen.
- Im Stand dreht sie sich mit den Paket-Drehungen (90°/180° links/rechts), sobald die Kamera mehr als 60° daneben steht.
- Das Drehen in Laufrichtung vom 17.10. fällt weg.

**Anlaufen und Abstoppen.** Kurze Ganzkörper-Montagen je Richtung:
- Anlaufen: beim Losgehen aus dem Stand.
- Abstoppen: beim Anhalten, je nach Standfuß links/rechts (`_Stop_LU`/`_RU`).
- Das gilt für Gehen und Laufen, mit und ohne Zielen, und geduckt.

**Zielen.**
- Rechte Taste: `Idle_2_Aim_Fast`, dann der Zielen-Stand `Idle_Aim_01`.
- Linke Taste: `Aim_Pull` (spannen).
- Loslassen: `Shoot_2_Aim`, solange die rechte Taste gehalten ist, sonst `Shoot_2_Idle`.
- Rechte Taste loslassen: `Aim_2_Idle`.
- Geduckt laufen dieselben Schritte mit den Crouch-Fassungen.

**Rest.**
- Ausweichen: vorn, hinten, links, rechts, jeweils mit und ohne Zielen.
- Sprung: `Jump_Down`, `Falling_Loop`, `Landing`.
- Bogen ziehen und wegstecken: `Equip` und `Unequip`.
- Treffer je Richtung, leicht und schwer, und Tod.
- Alles als Zeilen in `DT_AshAnimations_Player` oder an den bisherigen Stellen (Halterung, Ausweichen, Treffer, Tod).

**Tempo.** Höchsttempo je Richtung nach dem Fuß-Tempo, wie bisher über die Easy-Survival-RPG-Werte.
- Beim Zielen gilt der Anteil `AshBogenZielAnteil`.
- Der Sprint bleibt `Bow_Sprint` mit 560 cm/s.

## Was nicht dazugehört

- Nahkampf, Sprint, Biegen des Bogens, Köcher, Zeitlupe, Pfeile: bleiben, wie sie sind.
- Runde 4 (Fähigkeiten) und Runde 5 (Ich-Sicht).
- Die Mocap-Animationen werden nicht gelöscht, sie bleiben nur unbenutzt.

## Offene Fragen

- Seitwärts gibt es zwei Fassungen je Seite (Führungsfuß links/rechts, `_LF`/`_RF`). Ich nehme je Seite eine und vergleiche im Handtest.
- Hält die Bogenhand des Archer-Satzes den Bogen an derselben Stelle wie bisher? Das prüft der Test `biegen`. Weicht es ab,
  passe ich die Bogen-Lage im Gegenstand an und frage dich vorher.
