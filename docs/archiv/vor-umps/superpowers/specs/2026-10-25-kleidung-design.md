# Entwurf: Sichtbare Kleidung an der Spielfigur

Datum: 25.10.2026 · Chat „Kleidung“ · Stand: Entwurf, von S7even in der Fragerunde abgenommen, Datei noch zur Durchsicht.

## Ziel

Die Spielfigur (MetaHuman `MH_Ash_M`) trägt sichtbare Kleidung auf drei Plätzen: Körper, Beine, Füße. Wer ein Kleidungsstück anlegt, sieht es sofort am Körper, auch die Mitspieler im Koop. Abgelegte Stücke verschwinden. Ohne Kleidung trägt die Figur ein ungefärbtes Leinen-Unterhemd mit kurzer Leinenbruche, kein weißes Hemd mehr.

Isolation (Kälteschutz) bleibt in den Tabellen stehen, wirkt aber erst mit dem Temperatur-System. Hände und Kopf kommen später.

## Vorgaben von S7even (Fragerunde 24./25.10.)

- Zuerst die Optik: richtige Kleidung, die man anlegt und sieht. Der Kälteschutz kommt später.
- Modelle aus dem Lager, kein Kauf. Erst wenn das nicht reicht, ein MetaHuman-fertiges Paket auf Fab suchen.
- Reihenfolge der Quellen: **ROG Modular Medieval Accessories and Robes** (Fab, gekauft, Lager `ROG_Modular_Armor`) für Leinen, Wolle und Schuhe; **Lederrüstung MetaHuman** (Sketchfab, DevonLux, CC-BY) für Leder; Blender-Umbau der starren Sketchfab-Stücke (Gambeson, Mittelalter-Kleidung von Red_Ilya) nur als Ersatz, falls ein Teil nicht passt.
- Drei Plätze: Körper, Beine, Füße (Stiefel). Hände und Kopf später.
- „Das weiße Hemd passt nicht zum Mittelalter“: Unterkleidung wird ungefärbtes Leinen.
- Weg A: eigene Kleidungs-Bauteile an der Figur, Ausblend-Maske im Körpermaterial, eigene Zuordnungstabelle, Bauteil `AC_AshKleidung`. Weg B (je Kombination ein fertig zusammengebauter Körper über Epics Outfit-Pipeline) wurde verworfen: über dreißig Varianten, viel Speicher und Pflege.

## Lösung

### 1. Was es schon gibt

- Sechs Gegenstands-Zeilen in `Tools/ash_tables/ash_items_slice.csv` mit Rezepten an der Werkbank: `Ash_Cloth_Linen_Body/Legs`, `Ash_Cloth_Wool_Body/Legs`, `Ash_Cloth_Leather_Body/Legs`, alle mit `Ash.Attributes.Insulation`. Sie nutzen ESRPG-Vorlagen und ESRPG-Symbole; angelegt zeigt der MetaHuman heute nichts, weil ESRPG-Kleidungsmodelle an der Figur „Jess“ hängen.
- Test-Kiste „Kleidung“ auf `L_AshTests` (Beute-Zeile `Ash_Debug_Kleidung`, Skript `Tools/place_kleidung_kiste.py`).
- Der MetaHuman-Körper `SKM_MH_Ash_M_BodyMesh` hat unter dem Standard-Hemd keinen Rumpf: Epic entfernt beim Zusammenbau die Körper-Geometrie unter der Kleidung, gesteuert von einer Ausblend-Textur je Kleidungsstück (`BodyHiddenFaceMap`, Plugin MetaHumanCharacter). Das Standard-Kleidungsstück ist `MH_Ash_M_Outfits` (Hemd + kurze Hose als zwei Materialabschnitte).
- Es gibt nur die männliche Figur `MH_Ash_M`. `BP_AshPlayerCharacter_F` nutzt denselben Körper.

### 2. Modelle und Zuordnung

| Gegenstand | Platz | Quelle | Modell (Kandidat, im Editor prüfen) |
|---|---|---|---|
| Leinenhemd `Ash_Cloth_Linen_Body` | Körper | ROG | leichte Tunika `SK_Chest2_Light_T1` (Variante white/naturfarben) |
| Leinenhose `Ash_Cloth_Linen_Legs` | Beine | ROG | `SK_Pants_Light_T2`, heller Stoff |
| Wollwams `Ash_Cloth_Wool_Body` | Körper | ROG | dickere Tunika `SK_Chest3_Light_T3` oder `SK_Chest3_Light_T7`; Ersatz: Gambeson (Blender) |
| Wollhose `Ash_Cloth_Wool_Legs` | Beine | ROG | `SK_Pants_Light_T2` mit dunklerem Stoff (eigene Material-Instanz) |
| Lederwams `Ash_Cloth_Leather_Body` | Körper | Sketchfab | `Leather_Chest` |
| Lederhose `Ash_Cloth_Leather_Legs` | Beine | Sketchfab | `Leather_Pants` |
| **Schuhe `Ash_Cloth_Linen_Feet`** (neu) | Füße | ROG | `SK_Boots2_Light_T7_1` |
| **Lederstiefel `Ash_Cloth_Leather_Feet`** (neu) | Füße | Sketchfab | `CustomFeet` |

- Alle ROG-Teile liegen auf dem UE5-Manny-Skelett (Ordner `UE5_Mannequins/Manny`), die Lederrüstung auf eigenen Skeletten mit MetaHuman-Knochen. Beide bekommen das MetaHuman-Skelett `metahuman_base_skel` zugewiesen (gleiche Knochennamen). Ob die Manny-Passform am MetaHuman-Körper ohne Durchstoßen sitzt, zeigt der erste Editor-Schritt; passt ein Teil nicht, kommt der Blender-Ersatz (Abschnitt 7).
- Umzug nach Ash nach dem Vorbild der Umzugsliste (`docs/reference/vendor-migrationen.md`): nur die gewählten Teile samt Material und Texturen nach `Ash/Content/Vendor/ROG_Modular_Armor/…`, die Lederrüstung liegt schon unter `Vendor/Sketchfab/leather_armor_mh`. Vor dem Ablegen in `Ash/Content` S7even fragen (CLAUDE.md).
- Eigene Dateien (Masken, Material-Instanzen, Tabelle, Bauteil) nach `Ash/Content/Ash/Characters/Player/Kleidung/`. Namen englisch nach dem Zeilen-Muster: `T_AshClothMask_Linen_Body`, `MI_AshCloth_Wool_Legs`, `DT_AshKleidung`, `AC_AshKleidung`, `M_AshSkinBaked`.
- Zwei neue Gegenstände (Schuhe, Lederstiefel) mit Rezept an der Werkbank (Schuhe: Leinen + Leder; Lederstiefel: Leder + Sehne, Werte im Plan) und in der Beute-Zeile `Ash_Debug_Kleidung`. Symbole: zunächst die passenden ESRPG-Symbole, eigene später mit den übrigen Symbolen.
- Herkunft in `docs/reference/lager-lizenzen.md` nachtragen (ROG: Fab-Standardlizenz; Lederrüstung: CC-BY 4.0, Namensnennung im Abspann).

### 3. Bauteile an der Figur

- `BP_AshPlayerCharacter` bekommt drei Skelett-Bauteile `AshCloth_Body`, `AshCloth_Legs`, `AshCloth_Feet`, Kind des Körper-Bauteils, mit Leader Pose auf den Körper (gleiche Technik wie Epics Standardkleidung). Kein eigenes Animations-Blueprint, keine Physik.
- In der Ich-Sicht sichtbar wie der Körper (keine Marke `AshHideInFirstPerson`). Schatten an.
- Leer = kein Modell gesetzt. Das Standard-Kleidungsstück `MH_Ash_M_Outfits` bleibt als Unterkleidung.

### 4. Ausblenden unter der Kleidung

- Der Rumpf bleibt unter dem Unterhemd ausgeschnitten wie heute, denn die Unterkleidung ist immer an. Ausgeblendet werden müssen nur Unterarme, Unterschenkel und Füße, wenn Ärmel, Hose oder Stiefel darüber liegen.
- Körpermaterial: eigenes Elternmaterial `M_AshSkinBaked` als Kopie des Epic-Körpermaterials (Elternteil von `MI_Body_Baked`), Mischmodus Masked, drei Textur-Eingaben `AshMask_Body`, `AshMask_Legs`, `AshMask_Feet` (Standard weiß), multipliziert in die Deckungsmaske. `MI_Body_Baked` wird auf `M_AshSkinBaked` umgehängt, alle Textur-Werte bleiben. Erster Editor-Schritt: prüfen, ob Haut-Shader und Ausblenden so sauber zusammenspielen (Rand am Ärmel, Schatten, Detailstufen).
- Je Kleidungsstück eine Maske in der Körper-UV (schwarz = Körper weg). ROG- und Lederrüstungs-Masken werden grob in der Körper-UV gemalt (Unterarm ab Ellbogen, Unterschenkel ab Knie, Fuß); feiner nur dort, wo es durchstößt.
- Unterkleidung: Stoff der beiden Standard-Material-Instanzen (`MI_WI_DefaultGarment_M_DG_bodyShapeA_Shirt/Short`) auf ungefärbtes, grobes Leinen (Farbe, Rauheit, Stoff-Textur aus dem Projekt). Die Bruche (Abschnitt „Short“) wird ausgeblendet, sobald eine Hose angelegt ist; das Unterhemd bleibt immer an (unter Wams und Tunika kaum sichtbar, unter dem ärmellosen Lederwams gewollt sichtbar).

### 5. Zuordnungstabelle

- `Tools/ash_tables/ash_kleidung.csv`: Spalten `row` (Gegenstands-Zeile), `slot` (Body/Legs/Feet), `mesh` (Pfad), `mask` (Pfad), `material` (optional eigene Instanz), `note`.
- Anwendung per `Tools/ash_tables/apply_kleidung.py` nach dem Muster von `apply_meshes.py` in die Datentabelle `DT_AshKleidung` (Struktur `S_AshKleidung`) unter `Ash/Characters/Player/Kleidung/`.
- ESRPG-Tabellen bleiben unverändert bis auf die zwei neuen Gegenstands- und Rezept-Zeilen (über die vorhandenen Ash-CSVs und `apply_items.py` / `apply_recipes.py` / `apply_loot.py`).

### 6. Ablauf im Spiel: `AC_AshKleidung`

- Bauteil an `BP_AshPlayerCharacter` (und damit an `_F`). Beim Start einmal `Aktualisieren`, danach auf das ESRPG-Ereignis `OnEquipmentItemChanged` des Ausrüstungs-Containers reagieren.
- `Aktualisieren`: für jeden der drei Plätze (Tabellen-Spalte `slot` Body/Legs/Feet entspricht den ESRPG-Slots Body/Pants/Feet) den angelegten Gegenstand lesen, Zeile in `DT_AshKleidung` nachschlagen; gefunden → Modell (und Material) auf das Bauteil setzen, Maske in die dynamische Körper-Material-Instanz; nicht gefunden oder leer → Bauteil leeren, Maske weiß. Bruche: Abschnitt „Short“ an, wenn Beine leer, sonst aus.
- Läuft auf jedem Rechner selbst, weil ESRPG den Ausrüstungs-Container schon repliziert; kein eigener Netzverkehr. Prüfen: Gast und Host sehen beide Figuren richtig, auch nach dem Beitritt und nach Tod/Wiederbelebung (Ausrüstung bleibt am Spieler, Entscheidung aus Paket 7e).
- Kein Eingriff in ESRPG-Blueprints (Entscheidung 0009: ESRPG eingefroren).

### 7. Blender-Ersatzweg (nur falls ein ROG-Teil nicht passt)

- Körper als FBX aus dem Editor, starres Kleidungsstück in Blender auf den Körper ziehen (Shrinkwrap mit Abstand), Gewichte vom Körper übertragen (Data Transfer), auf dem MetaHuman-Skelett als FBX exportieren; Maske aus derselben Projektion backen. Skript je Stück unter `Tools/blender/kleidung_<stueck>.py`, Lehren in die Anleitung.
- Kandidaten: Gambeson (Wollwams), Mittelalter-Kleidung Red_Ilya (Hemd, Hose, Schuhe).

### 8. Prüfung und Abnahme

- Play-Prüfung `Tools/archiv-altes-ash/check_kleidung.py`: Stück aus der Test-Kiste anlegen → Bauteil trägt das Modell, Masken-Parameter gesetzt, Bruche aus bei Hose; ablegen → leer, Maske weiß; Koop: Gast sieht die Kleidung des Hosts und umgekehrt. Bildserie aller acht Stücke in Steh- und Lauf-Haltung (`Ash/Saved/KleidungSichtung/`), auch Ich-Sicht (Blick auf Arme und Füße).
- Handtest-Seite mit Urteils-Knöpfen (passt / falsch / später) und Bildern, Liste in `docs/tests/<Datum>-kleidung-handtest.md` (Datum des Handtests). Punkte: jedes Stück einzeln, Kombinationen, Durchstoßen bei Kampf und Bogen, Koop, Ich-Sicht, Unterkleidung-Farbe.
- Anleitung: neuer § „Kleidung“ in `docs/anleitungen/editor-einstellungen.md` (Bauteile, Tabelle, Maske malen, neues Stück hinzufügen).

### 9. Reihenfolge und Risiken

1. Editor-Probe (halber Bauschritt): `SK_Chest2_Light_T1` und `Leather_Chest` auf das MetaHuman-Skelett umhängen, als Bauteil an die Figur, Bild. Zeigt Passform Manny → MetaHuman und ob das Umhängen reicht.
2. Körpermaterial mit Masken-Eingaben, eine Maske von Hand, Bild. Zeigt, ob Weg A am Material hält. Scheitert es: Ausblenden über Materialabschnitte des Körpers (grober) oder Weg B für wenige Stücke.
3. Lederrüstung komplett durch alle Schritte (Tabelle, Bauteil, Maske, Prüfung).
4. ROG-Teile für Leinen, Wolle, Schuhe; Unterkleidung Leinen; zwei neue Gegenstände.
5. Koop-Prüfung, Bildserie, Handtest-Seite, Anleitung, STAND.

Regel aus CLAUDE.md: Kein neues Bau-Kapitel, solange der Handtest des vorigen fehlt. Der Schwert-Handtest (Kapitel 2) ist offen. Bis S7even ihn abnimmt oder das Bauen ausdrücklich freigibt, laufen nur Schritte ohne Editor: Plan, Tabellen-CSV, Umzugsliste, Masken-Vorbereitung.

Risiken: Passform Manny-Kleidung am MetaHuman (Durchstoßen an Schultern und Oberschenkeln); Haut-Shader verträgt Masked-Mischmodus nicht sauber; Detailstufen der ROG-Teile passen nicht zu den Körper-Detailstufen (Flackern bei Abstand); Kleidung stößt bei Kampf-Animationen durch (dann Maske erweitern oder Stück tauschen).

## Was nicht dazugehört

- Isolation und Temperatur (Kapitel Wetter/Überleben), Haltbarkeit der Kleidung.
- Hände, Kopf, Umhang, zweite Kleidungsschicht, Qualitätsstufen (Phase 3, Stufe P1).
- Weibliche Figur mit eigenem Körper, Banditen-Kleidung (ROG-Roben für Banditen bleiben vorgemerkt, gleiche Technik).
- Eigene Symbole für die Kleidungsstücke, Kauf eines Fab-Pakets (Plan B, Liste in `docs/reference/mesh-quellen-web.md` §3).
- Stoff-Simulation (Chaos Cloth) für Umhänge oder Röcke.

## Offene Fragen

- Welche ROG-Tunika und welche Farbvariante für Leinen bzw. Wolle: S7even wählt nach der Bildserie aus Schritt 1 (Sichtungskarte oder Bildvergleich, blaue Schilder).
- Rezept-Werte der zwei neuen Gegenstände (Schuhe, Lederstiefel): Vorschlag im Plan, S7even bestätigt.
- Ablageort der ROG-Teile in `Ash/Content/Vendor/` vor dem Umzug freigeben.
- Wann der Editor-Bau beginnen darf (Schwert-Handtest offen).
