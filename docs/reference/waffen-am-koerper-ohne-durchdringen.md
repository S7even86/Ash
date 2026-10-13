# Waffen am Körper, die in keiner Animation im Körper stecken

Frage S7even 13.10.: Wie machen Spiele wie Crimson Desert, dass Schwert, Bogen und Speer an Hüfte und Rücken beim Schleichen,
Ducken, Rollen oder Reiten nicht durch die Figur ragen? Stand bei uns: Halterungen hängen mit festem Versatz am Becken
(Hüfte) bzw. an der oberen Wirbelsäule (Rücken) – `docs/superpowers/specs/2026-10-13-halterungen-design.md`.

## Warum es überhaupt klemmt

Ein fester Versatz am Knochen folgt nur diesem Knochen. Beim Ducken kippt das Becken nach vorn, der Oberkörper beugt sich,
die Oberschenkel wandern nach oben: Die Scheide an der Hüfte stößt in den Oberschenkel, der Rückenbogen taucht in den
Nacken oder ragt über die Schulter. Der Versatz ist für die Standhaltung richtig und für alle anderen Haltungen falsch.

## Die vier Wege, von einfach nach aufwendig

| Weg | Wie | Aufwand | Wofür gut |
|---|---|---|---|
| **1. Richtiger Knochen + Platz** | Hüftscheide am `thigh` statt `pelvis` (folgt dem Bein, nicht dem Becken), Rückenwaffe an `spine_03`/`spine_04` statt `spine_05`/`neck`; Platz so legen, dass die Waffe knapp außerhalb der Körperhülle liegt (Schwert leicht nach außen und hinten gedreht, Bogen quer über die Schulterblätter). | klein | 80 % der Fälle; Pflicht als Erstes |
| **2. Haltungs-Versatz je Zustand** | Pro Haltung (Stehen, Ducken, Schleichen, Sitzen, Reiten) ein eigener Versatz je Platz; der Wechsel wird weich überblendet (Interpolation über ~0,2 s), gesteuert vom Zustand, den die Zustandsmaschine schon kennt. | mittel | ESRPG/Paket-Zustände, wenige Haltungen |
| **3. Halterungs-Knochen im Skelett (Industriestandard)** | Eigene Knochen `holster_hip_l`, `holster_hip_r`, `holster_back` im Skelett (unter `pelvis`/`spine`). Jede Animation animiert diese Knochen mit (oder bekommt einen Korrektur-Layer); die Waffe hängt am Sockel dieses Knochens. Crimson Desert, Witcher 3, Assassin's Creed arbeiten so: Die Animatoren legen die Waffe pro Pose dorthin, wo sie passt. Ohne eigene Animatoren ersetzt ein Korrektur-Layer in der ABP („Transform (Modify) Bone“ mit Kurven je Animation) die Handarbeit. | groß (Skelett ändern, alle Umrechnungen neu) | alles, endgültige Lösung |
| **4. Physik an der Scheide** | Scheide/Köcher mit Physik-Körper und Gelenk am Knochen: baumelt und wird vom Körper weggedrückt (Kollision mit Oberschenkel-Kapsel). Pearl Abyss nutzt das sichtbar (schwingende Scheiden in Black Desert und Crimson Desert). | mittel, kostet Leistung je Figur, Netz-Replikation egal (nur Optik) | Baumeln und Nicht-Durchdringen zugleich; braucht Weg 1 als Grundlage |

Ergänzend in allen Wegen: **Körperhülle-Test.** Beim Ablegen prüft eine Kugel-Überlappung am Platz, ob die Waffe im Körper
steckt; wenn ja, wird der Versatz entlang der Knochen-Außenrichtung nach außen geschoben, bis frei. Das rettet die Fälle, die
kein Versatz vorhergesehen hat (Rüstung dicker, MetaHuman-Körperform anders).

## Was Crimson Desert konkret macht (Beobachtung, nicht Quellcode)

- Scheide und Köcher hängen an eigenen Halterungs-Knochen, die mitanimiert werden – beim Ducken rutscht die Scheide sichtbar
  nach hinten-außen und kippt flacher, statt stehen zu bleiben.
- Die Scheide baumelt leicht nach (Physik), ein Zweihänder auf dem Rücken wippt beim Laufen.
- Beim Reiten liegt das Schwert anders als beim Gehen (eigener Versatz je Haltung, Weg 2 kombiniert mit Weg 3).
- Fackel und Bogen in der Hand: Beim Bogen wird die Sehne mit einem Kontrollknochen gezogen (hat mit Halterungen nichts zu tun,
  gehört aber zur Liste „Bogensehne bewegt sich nicht“).

## Empfehlung für Ash (Reihenfolge)

1. **Jetzt (Animations-Kapitel, klein):** Weg 1 – Hüftplätze an den Oberschenkel-Knochen hängen und Plätze einmal in Ducken,
   Schleichen, Sitzen und Rolle prüfen; Rückenplatz an `spine_03`. Dazu der Körperhülle-Test beim Ablegen.
2. **Danach (mittel):** Weg 2 – ein zweiter Versatz je Platz für „geduckt/schleichend“ und „sitzend“, weich überblendet. Das
   deckt unsere Haltungen ab, ohne das Skelett anzufassen.
3. **Nur falls es dann noch stört:** Weg 4 (Physik an Scheide und Köcher) für das Baumeln; Weg 3 erst, wenn wir ohnehin ein
   eigenes Skelett oder eigene Animationen machen (Skelettänderung erzwingt alle Umrechnungen neu).

## Für die Umsetzung zu klären

- Welche Knochen des MetaHuman-Körpers tragen heute die drei Plätze (Namen und Versatz) – im Halterungs-Bauteil nachsehen.
- Welche Haltungen die Zustandsmaschine kennt (Stehen, Ducken, Schleichen, Sitzen, Rolle, Reiten später) – daraus die Liste der
  Versätze für Weg 2.
- Prüfung: Für jede Haltung ein Standbild aus Play (seitlich und von hinten) mit allen drei Plätzen belegt, Kugel-Überlappung am
  Platz muss leer sein.

## Umgesetzt 13.10. (Chat Animationen)

- Kontrollbilder (`check_gasp_bewegung.py halter_haltung_bew`, alle drei Plätze belegt): Stehen ok, Rücken in allen Haltungen ok;
  **Ducken/Sitzen**: Hüft-Waffen gingen durch Oberschenkel und Boden, Rolle unauffällig (zu kurz).
- **Weg 1 (Oberschenkel) nicht genommen:** im Ducken liegt der Oberschenkel waagerecht, ein Schwert daran ragte nach vorn übers Knie.
- **Weg 2 gebaut:** `AC_AshHolster.HaltungKippen` kippt die Hüft-Waffen im Ducken um `KippDuck` (40°) und im Sitzen um `KippSitz`
  (80°) nach hinten (Drehung um die Rechts-Achse der Figur am Sockel, weich über ~0,2 s). Danach frei von Bein und Boden.
- Offen: Körperhülle-Test, Physik (Baumeln), Rolle.
