# Entwurf: Schwert-Kampf auf Faust-Niveau (Kapitel 2, 21.10.2026)

Erster Lauf des Skills `neue-waffe-werkzeug`. Grundlage ist die Fragerunde mit S7even am 21.10. (ohne Editor).
Vorlage für den Umfang ist der Faustkampf: [Abschluss 15.10.](../../analysis/2026-10-15-abschluss-grundgeruest-bewegung-faust.md).

## Ziel
Das Einhand-Schwert soll sich so vollständig anfühlen wie der Faustkampf: Kombo, schwerer Schlag, Block, Block-Bruch, Ausweichen,
Treffer-Wucht und Treffer-Effekte. Dazu kommt, was nur eine Klinge kann: Parade mit Konter. Das Schwert hängt quer an der linken Hüfte
und wird von dort gezogen.

## Vorgaben von S7even
1. **Kampf-Grundlage:** Bevor gebaut wird, spielt S7even die Hyper-Demo und die ACF-Demo an (Ascent Combat Framework, Discord-Build)
   und benennt die schlimmsten Animationsstellen in unserem Spiel (Clip und Moment). Erst danach wird entschieden, ob ein Gerüst gekauft
   oder selbst gebaut wird ([Sichtung 19.10.](../../analysis/2026-10-19-kampfgeruest-sichtung.md)). Er will kein Geld ausgeben, solange
   die Ursache der verdrehten Gliedmaßen nicht benannt ist.
   **Entschieden 22.10.: eigener Bau, kein Gerüst.** S7even: Hyper nicht, ACF vermutlich zu teuer. Damit baut das Schwert wie der
   Faustkampf auf dem eigenen, von Anfang an für Koop gebauten System auf.
2. **Nur Einhand** in diesem Kapitel. Zweihand-Schwerter (Rough Iron Sword, Elegant Cutlass) kommen später. Ein Animationssatz statt
   zwei hält das Kapitel kurz.
3. **Stufen: Eisen, Stahl, Endstufe.** Eisen gibt es schon (normal, gut, meisterhaft). Stahl und ein Endstufen-Schwert kommen dazu.
   Eine Kupferstufe fürs Schwert gibt es nicht.
4. **Halterung: linke Hüfte, quer.** Die rechte Hand greift quer über den Körper. Das passt zu beiden Zieh-Kandidaten.
5. **Gefühl: gemischt.** Die leichte Kombo (Linksklick) ist schnell und flüssig. Der schwere Schlag (Rechtsklick) holt lang aus und
   trifft sehr wuchtig. Vorbild bleibt Crimson Desert.
6. **Animationspaket erst nach den Demos.** Angriffe, Block und Ziehen kommen aus einem Paket. Welches das wird, hängt an der
   Gerüst-Frage (Hyper und ACF bringen eigene Animationen mit). Damit ist auch die Wahl zwischen Zieh-Kandidat 26 (Essential Sword &
   Shield, `SSH_Sword_Unsheathe_Hip`) und 03 (Kubold Sword & Shield, `Sword_Equip`) vertagt.
   **Entschieden 22.10.: 9CG Sword Animation Pack**, von S7even gekauft, liegt im Lager unter `/Game/Sword_Animations`
   (Inhalt und Messung: [9cg-schwert-animationen.md](../../../../reference/9cg-schwert-animationen.md)). Die übrigen Waffenarten kommen
   später aus derselben 9CG-Reihe. Ziehen und Wegstecken sind dabei (Übergänge normal ↔ Kampf im Stand, Gehen und Laufen); Kandidat 26/03 nur noch Rückfall.
7. **Abwehr: Parade mit Konter.** Wer im letzten Moment blockt, pariert. Der Angreifer taumelt kurz, ein Konterschlag macht mehr Schaden.
8. **Kein Schild im Slice** (Entscheidung 01.10.). Schild und zweite Hand kommen nach dem Slice.

## Lösung
Die Schritte folgen dem Skill `neue-waffe-werkzeug`, Teile B bis E.

**Unabhängig von der Gerüst-Frage** (kann gebaut werden, sobald dieser Entwurf und der Plan freigegeben sind):
- Gegenstands-BPs mit `AshMesh`: vorhandenes Eisen-Schwert `BP_AshSword` prüfen, Stahl- und Endstufen-Schwert neu.
  Modelle aus dem Bestand wählen (Dark Fantasy Equipment Pack, Waffenständer von PackDev, Ultimate Ship Package), S7even wählt per Bild.
- Hüft-Halter links: Art in `ART` (`bewegung_setup.py`), dann `halterung_daten`, `halter_lage`, `halter_item_sockel`.
  Sockel-Namen englisch, Muster `AshGrip_Sword_<Iron|Steel|Legend>` und `AshHalter_L_Sword_<…>`. Ausrichten durch S7even erst
  nach den Animationen (Skill Schritt 11a).
- Werte, Symbole, Rezepte: Stahl am Amboss Stufe 2/3 nach der Werkzeug-Leiter, Haltbarkeit wie die Stahlwerkzeuge.

**Abhängig von der Gerüst-Frage** (erst nach den Demos):
- Haltung Einhand, Ziehen und Wegstecken, Angriffs-Zeilen A1–A3, `_Run`, `_ExecVorn`, `_ExecHinten`, `_Schleich` in
  `DT_AshAnimations_Player`, eigene Kopien `…_Seq_Sword_MH`, Vendor-Originale unberührt.
- Kampf-Schritte nach Vorlage Faustkampf:
  - leichte Kombo: drei schnelle Hiebe, kurzer Puffer, früher Abbruch-Punkt,
  - schwerer Schlag: langes Ausholen, hoher Schadens-Faktor, starker Rückstoß und Taumeln,
  - Block und Block-Bruch wie bei der Faust,
  - Parade: kurzes Zeitfenster am Anfang des Blocks, Angreifer taumelt, danach Konterschlag mit eigenem Faktor,
  - Ausweichen, Kampfhaltung, Schritt nach vorn, Lauf-Angriff,
  - Wumms (Rückstoß, Taumeln, Kamera-Stoß) und Treffer-Effekte und Töne je Material.
- Alle neuen Werte als Stellknöpfe (Parade-Fenster, Konter-Faktor, Tempo der leichten Kombo), eingetragen in der Anleitung.
- Prüfungen `halter_belegung`, `ziehen`, `kombo` mit Schwert, Handtest `docs/tests/schwert-handtest.md`, Handtest-Gegenstand auf `L_AshTests`.

Vor dem Bau: Plan `docs/superpowers/plans/2026-10-21-schwert.md`, Freigabe durch S7even, Git-Tag `vor-schwert`.

## Was nicht dazugehört
- Zweihand-Schwerter, Schild, Beidhändigkeit.
- Kupfer-Schwert.
- Schwert-Werte im großen Schadens-Kapitel (Kapitel 8). Hier nur die Werte, die für das Kampfgefühl nötig sind.
- Kauf eines Gerüsts. Dieser Entwurf hält nur fest, dass die Entscheidung vorher fällt.

## Offene Fragen
1. ~~Wann spielt S7even die Demos an?~~ Erledigt 22.10.: kein Gerüst.
2. ~~Gerüst oder eigener Bau?~~ Eigener Bau (22.10.). Offen bleibt: welches Animationspaket und welcher Zieh-Kandidat. Geprüft 22.10.:
   BCD All Animations Bundle (Bacengdu, Fab, 63,58–83,72 €) hat in den Schwert-Paketen V1–V3 rund 100 Angriffe, 26 Treffer,
   Bewegung und Ausweichen, laut Beschreibung aber keinen Block, keine Parade, kein Ziehen/Wegstecken, keine Hinrichtung und keinen
   Schleich-Angriff; der Hersteller empfiehlt es für langsame, starke Gegner und Bosse.
   S7even 22.10.: gesucht ist ein Paket für **alle** Waffenarten (Einhand, beidhändig, Zweihand, Speer, Schild …). Einziger Treffer:
   **GDH All Animation Bundle** (GameDevHero, Fab 529,97–847,98 €, itch.io 350–475 $; 7570 Animationen: Einhand, Dual, Schwert+Schild,
   Zweihand, Großschwert, Speer, Axt, Bogen, Dolch, Faust, Magie, Katana). Einzelne Waffen-Bündel desselben Herstellers sind günstiger.
   Ob Ziehen, Block und Parade je Waffe enthalten sind, ist ungeprüft (itch.io-Seite hinter einer Bot-Prüfung). S7even: zu teuer.
   Günstige Funde 22.10.: **RPG Character Anims** (Fab, ab 26,46 €, 4,0 bei 22 Stimmen, UE4-Skelett, UE 4.26–5.7): 1161 Animationen,
   15 Kampfstile – Einhand-Schwert links/rechts (also auch beidhändig), Zweihand-Schwert, -Axt, -Speer, -Stab, Bogen, Armbrust,
   Einhand-Streitkolben, -Dolch, -Speer, Wurfwaffen, Schild, Faust, dazu Schwimmen, Klettern, Leitern, Zaubern; ohne Blueprints.
   Ziehen/Block je Stil laut Seite nicht aufgezählt, Stil (von Hand animiert) im Video prüfen. Daneben die Essential-Reihe von
   space.bar.anim (Hersteller unseres Essential Bow): Schwert+Schild ab 34,99 $, Großschwert (Ein- und Zweihand), Speer+Schild.
   Von S7even vorgeschlagen 22.10.: **9CG Sword Animation Pack** (Fab, 52,94–74,13 €, 4,7 bei 45 Stimmen, UE 4.20–5.8, UE4 und UE5-Manny):
   Stand normal/Kampf, 60 Angriffe (7 Kombos, schwerer Schlag, Konter nach Parade, 2 Lauf-Angriffe, 3 Hinrichtungen, Luft-Angriffe),
   Gehen/Laufen normal, im Kampf und im Block je 8 Richtungen, Ziehen im Gehen und Laufen, Ausweichen und Rolle je 8 Richtungen,
   49 Treffer (auch Block, Niederschlag, Aufstehen), Drehen 90/180° auch im Block. Derselbe Hersteller hat im gleichen Aufbau je ein
   Paket für Doppelschwert, Schwert+Schild, Großschwert, Speer, Dolch, Katana, Nodachi, Bogen und Magie (je etwa 53 €). Vorsicht:
   die Bogen-Sichtung vom 19.10. fand das 9CG-Bogenpaket im Anime-Stil – Stil im Video prüfen.
3. Endstufen-Schwert: wie kommt man daran (Beute vom ersten Boss wie der legendäre Bogen, oder Rezept)?
4. Modelle für Stahl- und Endstufen-Schwert (Bildauswahl).
5. Lizenz: Beide Zieh-Kandidaten liegen ohne Kaufnachweis auf der Platte und müssen vor dem Release gekauft oder ersetzt werden.
   Die Herkunft steht in `docs/reference/lager-lizenzen.md`.
