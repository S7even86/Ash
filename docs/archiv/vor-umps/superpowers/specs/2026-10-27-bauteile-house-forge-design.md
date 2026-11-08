# Entwurf: Bauteile aus House Forge (Kapitel 6 Bauen, Teil Bauteile)

Stand 27.10.2026, Chat „Bauen“. Fragerunde und Abschnitte 1–3 von S7even freigegeben.

## Ziel

Die Spieler bauen ihre Häuser aus den Bauteilen des Pakets House Forge statt aus den ESRPG-Modellen, in drei Stufen (Primitiv, Holz, Stein) und mit deutlich mehr Formen als heute: Pfeiler, Dachecken, Dachenden, Überstände, Bögen, halbe und lange Treppen. Ziel ist der Crimson-Desert-Anspruch an eine glaubwürdige Welt: Ein Spielerhaus soll wie ein gebautes Haus aussehen und nicht wie ein Baukasten.

## Vorgaben von S7even

- **Quelle House Forge** (S7even 27.10.: „ich hab gute Bauteile gefunden“, „das houseForge_01 pack … im Lager“). Das Paket liegt im Lager unter `Vendor/HouseForge_01`, seit 27.10. als ganzes Paket einsortiert.
- **Stufen Primitiv → Holz → Stein.** Metall kommt später mit Eisen, im Slice gibt es noch keins.
- **Alle Teile** (S7even 27.10.: „alles rein“): 49 Primitiv, 41 Holz, 41 Stein, zusammen 131. Gesichtet wurde je Form ein Bild auf der Seite [Bauteile House Forge](https://claude.ai/artifact/3wogeqDcFZKKgKRi4hQMfF) (63 Formen; S7even: „es reicht, wenn wir die unterschiedlichen Teile nur für ein Material durchgehen“).
- **Nur Bauteile.** Flagge, Dorf-Sperre, Speicher-Sperre, Koop-Laden und Werte je Spieler aus dem [Plan vom 10.10.](../../../../superpowers/plans/2026-10-10-paket-8-bauen-speichern.md) gehören nicht in dieses Kapitel.
- **Weg A:** Das ESRPG-Bauen bleibt die Grundlage, aber so getrennt, dass Ash es später ganz ablösen kann (S7even: „können wir mit A auch irgendwann ESRPG ganz ablösen?“, Antwort ja, siehe Lösung §7).
- Gilt weiter: Bauteile sind Gegenstände (07.10., wie in ARK und Conan) und werden aus dem Inventar oder der Schnellleiste gesetzt. Abreißen gibt das Teil zurück, Zerstören die Rohstoffe. Das Bau-Fenster ist das Raster wie in Conan (Interface 07.10.). Die Holzwand wiegt 3 kg (10.10.: „man trägt eine Hütte auf einmal“).
- **Ablageorte freigegeben** (27.10.): `Content/Vendor/HouseForge_01/` und `Content/Ash/Systems/Building/<Stufe>/`.

## Lösung

### 1. Stufen, Herstellort, Freischaltung

| Stufe | Wo herstellen | Freischaltung | Kosten der Wand | Haltbarkeit |
|---|---|---|---|---|
| Primitiv (neu) | aus der Hand (Figur) | ab Start | 4 Stöcke `Ash_Stick`, 6 Stroh `Ash_Straw`, 2 Fasern `Component_Fiber` | halb so viel wie Holz |
| Holz | nur Werkbank (bisher auch aus der Hand) | Beruf Holz 1 | 4 Holz `Component_Wood` wie heute | wie heute |
| Stein | Werkbank | Beruf Holz 2 | Stein und Holz wie heute (Kosten nach ARK) | wie heute |

Primitiv übernimmt die Rolle „aus der Hand bauen“, darum gibt es Holz nur noch an der Werkbank.

### 2. Kosten nach Größe

Gemessen an der Wand der jeweiligen Stufe:

| Größe | Formen | Faktor |
|---|---|---|
| ganz | Wand, Fensterwand, Türrahmen, Fundament, Decke, Dach, Treppe, Rampe | 1 |
| halb | Dreieck-Fundament, Dreieck-Decke, Schrägwände, Dreieck-Dächer, Dachecken, Dachenden, Dachüberstand, halbe Treppe, halbe Rampe | ½ |
| klein | Geländer, Treppengeländer, Pfeiler, Randleiste, Zaunfundament, Strohbüschel, Fensterläden | ¼ |
| doppelt/lang | doppelte und lange Treppe, doppelte Rampe, deren Geländer | 2 |
| Tür | Tür, Bogen-Tür | 1, dazu 2 Fasern (Primitiv) bzw. wie die heutige ESRPG-Tür der Stufe |

Gerundet wird auf ganze Rohstoffe, mindestens 1. Das Gewicht richtet sich nach den Rohstoffen, hochgerechnet so, dass die Holzwand 3 kg wiegt. Die Stapelgröße bleibt 20.

### 3. Gegenstände

- 131 Gegenstände mit deutschen Namen nach dem Bildbogen, z. B. „Holz-Dachecke außen“, „Stroh-Wand Variante 2“. Bessere Namen für die V2-Teile gibt S7even beim Handtest.
- Die heutigen 30 Bauteile behalten ihre Zeilen (`Ash_Build_<Teil>`, `Ash_Build_Stone_<Teil>`) und bekommen House-Forge-Modelle. Neu: `Ash_Build_Prim_<Form>` und für neue Formen `Ash_Build_<Form>` / `Ash_Build_Stone_<Form>`.
- Ohne Gegenstück fallen weg: **Giebelwand** (Ersatz: Schrägwand links und rechts) und **halbes Strohdach** (Ersatz: Dachüberstand), je in Holz und Stein, zusammen vier Zeilen.
- Türen und Fenster: Die drei ESRPG-Türen und das ESRPG-Fenster bekommen House-Forge-Modelle je Stufe. Die Türen öffnen und schließen weiter mit der ESRPG-Tür-Logik. Fensterläden bleiben fest.
- Aufwerten mit dem Hammer: Primitiv → Holz → Stein bei derselben Form, man zahlt den Unterschied. Eine V2-Form wird zur Grundform der nächsten Stufe aufgewertet. Formen ohne Gegenstück in der nächsten Stufe lassen sich nicht aufwerten.

### 4. Einrasten (Raster etwa 3 m)

Holzwand 3,05 m hoch und 3,24 m breit (mit Überlappung), Holzfundament 3,10 m. Primitiv ist etwas größer (Wand 3,26 m breit, 3,62 m hoch) und muss trotzdem ins selbe Raster passen.

- Fundament an Fundament, Dreieck-Fundament an die Fundamentkante
- Wand, Fensterwand und Türrahmen auf die Fundament- oder Deckenkante, Schrägwände ebenso
- Decke auf die Wandoberkante
- Dach, Dachecke, Dachende und Überstand auf die Wandoberkante und aneinander
- Treppe und Rampe an die Fundamentkante
- Pfeiler an die Ecken; Geländer, Randleiste und Zaunfundament an die Kanten
- Tür in den Türrahmen, Fensterläden an die Fensterwand
- Strohbüschel frei setzen, ohne Einrasten (Schmuck)

### 5. Herstell-Fenster

Die Teile stehen nach Stufe gruppiert und darin nach Art: Boden, Wände, Dach, Treppen, Türen und Fenster, Kleinteile. Das vorhandene Fenster bekommt nur neue Gruppen, es wird nicht umgebaut.

### 6. Technik

- **Umzug Lager → Ash:** nur Primitiv, Holz und Stein mit ihren Materialien und Texturen (etwa 4 GB, davon 2,1 GB Holz-Modelle; alle mit Nanite und 6 Detailstufen, Texturen 4K). Metall, Misc (Schmiede, Teppiche) und die fertigen Häuser bleiben im Lager. Vorher prüft ein Skript, ob die drei Stufen etwas aus Metall oder Misc brauchen (`lager_deps.py`). Kopiert wird bei geschlossenem Ash nach `Content/Vendor/HouseForge_01/`. Dort liegen seit 27.10. schon Wikinger-Requisiten aus dem Essen-Umzug, die dürfen nicht überschrieben werden. `Vendor` ist nicht im Git.
- **Klassen:** je Teil eine Ash-Kindklasse `BP_AshBuild_<Stufe>_<Form>` unter `Content/Ash/Systems/Building/<Stufe>/`, Eltern-Klasse ist die ESRPG-Bauteilklasse. Die Klasse trägt Modell, Baukollision, Stützpunkte und Andockpunkte.
- **Eine Quelldatei** `Tools/hausteile_plan.py` hält je Teil Form, Stufe, Größe, Kosten, Gewicht, Haltbarkeit, Baukollision, Stützpunkte und Andockpunkte. Die vorhandenen Werkzeuge (`build_items_plan.py`, `gen_build_items.py`, `apply_build_items.py`, `building_meshes_plan.py`, `build_recipe_info.py`) lesen sie und schreiben Tabellen, Rezepte und Klassen. Neue Rezepte nur über `ash_recipe_extra.csv`.
- **Andockpunkte:** Eine kurze Probe klärt, ob die House-Forge-Modelle eigene Sockel mitbringen. Dann nutzt ESRPG sie direkt (Schalter „UseMeshSockets“). Sonst werden die Punkte per Skript aus den Modellmaßen vermessen.
- **Kollision:** 116 Teile haben fertige konvexe Hüllen, 11 einfache Kästen, 4 gar keine (Strohbüschel, die bleiben ohne). Die Baukollision beginnt wie bei ESRPG 10 cm über dem Boden.
- **Leistung:** ein volles Holzhaus und ein volles Steinhaus auf `L_AshTests`, Bildrate messen.

### 7. Spätere Ablösung von ESRPG

Ash-eigen sind die Modelle, die 131 Kindklassen und alle Werte in der Quelldatei. Von ESRPG kommen nur die Grundklasse `BP_Building_BaseObject`, die Bau-Komponente `BP_BuildingComponent` (Setzen, Einrasten, Koop, Speichern) und das Tabellenformat. Zum Ablösen baut Ash später eine eigene Grundklasse und Bau-Komponente mit denselben Funktionen, hängt die Kindklassen per Skript um und lässt die Werkzeuge in das eigene Format schreiben. Nach Entscheidung 0009 gehört Bauen zum ESRPG-Kern, das Ablösen kommt also nach dem Slice.

### 8. Prüfungen und Handtest

Skript-Prüfungen:
- alle 131 Gegenstände mit Rezept, Herstellort und Gewicht
- je Stufe rastet eine Kette Fundament → Wand → Decke → Dach ein
- Aufwerten Primitiv → Holz → Stein
- Abreißen gibt das Teil zurück, Zerstören die Rohstoffe
- Koop: Der Mitspieler sieht die gesetzten Teile
- Speichern und Laden: Die Teile stehen wieder

Danach ein Handtest als Seite mit Urteils-Knöpfen: je Stufe ein Haus bauen, Dach mit Ecken und Enden, Treppe ins Obergeschoss, Tür, Aufwerten, Optik und Größe im Spiel.

## Was nicht dazugehört

- Flagge, Dorf-Sperrzone, Speicher-Sperre, Koop-Laden, Werte je Spieler (Plan 10.10., eigenes Kapitel)
- Metall-Stufe, fertige Häuser (später fürs Dorf), Fensterläden zum Öffnen
- Schaden an Bauten durch Gegner und Werte-Abstimmung (Kapitel 8 Schaden)
- Neubau des Bau- oder Herstell-Fensters; Ablösen von ESRPG (nach dem Slice)

## Offene Fragen

- Bringen die Modelle eigene Sockel mit? (Probe, erste Aufgabe des Plans)
- Haltbarkeit in Zahlen: Die ESRPG-Werte für Holz und Stein werden in der Probe gelesen, Primitiv bekommt die Hälfte von Holz.
- Stehen auf `L_AshTests` schon gesetzte ESRPG-Bauteile, die nach dem Tausch anders aussehen oder wegfallen (Giebelwand, halbes Strohdach)? (Probe)
- Namen der V2-Teile (Handtest)
- Lizenz House Forge: Kaufnachweis nicht geprüft (Zip aus dem Download-Ordner), Eintrag in `reference/lager-lizenzen.md` steht, vor dem Release klären.

## Nachtrag 28.10. aus der Planung

Bindend ist der [Plan](../../../../superpowers/plans/2026-10-27-bauteile-house-forge.md), Abschnitte „Abweichungen vom Entwurf“ und „Nachträge aus der Gegenlese“. Die wichtigsten Änderungen gegenüber diesem Entwurf:
- **Klasse je Form statt je Stufe**, Modell je Stufe in der Tabellenzeile. ESRPG tauscht beim Aufwerten nur Zeile und Modell, nie die Klasse. Ort `Content/Ash/Systems/Building/BP_AshBuild_<Teil>`, ohne Stufen-Unterordner.
- **Raster:** House Forge nutzt genau das ESRPG-Raster von 300 cm, Geschosshöhe 300 (Messung in den Fertighäusern). Der Drehpunkt sitzt an der Ecke, darum wird nur verschoben, nicht skaliert.
- **Koop:** ESRPG setzt das Modell aus der Tabelle nur auf dem Server. Darum soll die Modell-Komponente der Ash-Klassen replizieren. Eine Probe bestätigt das vorher.
- Türen und Fenster bekommen neue Ash-Zeilen. Die ESRPG-Tür, die verstärkte Tür und das Fenster kommen auf die Sperrliste (es sind zwei Türen, nicht drei).
- Das Fenster bekommt zwei neue Gruppen: „Treppen und Rampen“ und „Kleinteile“. Die Stufe trennt sich über den Herstellort.
- Das „Zaunfundament“ ist ein Balkenrahmen. Doppelte und lange Geländer kosten ½.
