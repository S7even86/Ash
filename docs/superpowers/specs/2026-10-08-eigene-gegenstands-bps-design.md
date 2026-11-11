# Eigene Gegenstands-BPs (Teil 1 des ESRPG-Abbaus) – Beschreibung (Entwurf 08.10.2026)

**Status:** im Brainstorming mit S7even am 08.10. Abschnitt für Abschnitt freigegeben; schriftliche Fassung wartet auf Durchsicht.

**Grundlagen:** Entscheidung `docs/decisions/0009-esrpg-abbau.md` (ESRPG eingefroren), Vorbild S7evens altes Projekt
`G:/UE_Share/AS_Studios_Survival/AS_Studios_Survival_5_2` (Ultimate Survival Pack: je Gegenstand ein eigener BP, Tabelle zeigt
nur auf die Klasse), Erfahrung Bogen 07.10. (`Tools/setup_hand_classes.py`), Asset-Leiter Stufe 1 (`Tools/ash_tables/ash_meshes.csv`,
`Tools/archiv-altes-ash/building_meshes_plan.py`).

## 1. Ziel

Was man im BP sieht, steht so auch im Spiel. Jeder Hand-Gegenstand und jede Station hat einen eigenen BP, in dem alles
Sichtbare und Hörbare direkt eingestellt wird (Modell, Griff, Flamme, Licht, Ton). Tabellen enthalten nur noch Daten.

Auslöser: Fackel-Flamme sitzt an der Hand statt an der Spitze (allgemeiner ESRPG-BP + Modell aus der Tabelle), `BP_AshWorkbench`
zeigt im Editor die alte ESRPG-Werkbank (geerbter Standardwert, im Spiel kommt das Modell aus `DT_BuildingObjects`).

## 2. Gesamtrahmen (Brainstorming 08.10.)

Der ESRPG-Abbau hat drei Teilprojekte, jedes mit eigener Beschreibung und eigenem Plan:

1. **Eigene Gegenstands-BPs** – diese Beschreibung, kommt zuerst (klein, unabhängig, sofort sichtbar).
2. **Eigene Figuren unabhängig von ESRPG** – mit dem Animations-Kapitel (zwischen Paket 8 und 9). Festgelegt: alle Menschen werden
   MetaHumans in Qualitätsstufen (Voll: Spieler, wichtige Quest-Figuren, Banditen-Anführer, General; Leicht: normale Banditen,
   Dorfbewohner, Händler mit Haarkarten, weniger Detail, einfachem Gesicht; Fern: niedrigste Detailstufen); ein Skelett für alle
   Menschen; Tiere und Monster eigene Skelette.
3. **Aufräumen** – Löschrunde jeweils nach Teil 1 und 2 (Demo-Karten jederzeit), Ablauf nach 0009.

Weg (S7even: „Weg 3“): jetzt Ash-Kinder der ESRPG-BPs; wenn in Teil 2 eigene Ash-Stufen entstehen (Vorbild
`BP_Holdable` → Einhand → Gegenstand), wechseln diese BPs nur ihr Elternteil, ihr Inhalt bleibt.

## 3. Umfang

**Drin:**
- **Hand-Gegenstände (12):** Messer, scharfer Stein, Stein-Beil, Stein-Spitzhacke, Stein-Schaufel, Holzhammer, Eisen-Beil,
  Eisen-Spitzhacke, Eisen-Schaufel, Fackel, Bogen, Holzspeer.
- **Stationen und Möbel (7):** Werkbank, Truhe, Flagge, Wandfackel, Bett, Lagerfeuer, Schlafrolle.

**Nicht drin:**
- Hausteile (Wände, Böden, Dächer, Türen, Fenster, Treppen): bleiben tabellengesteuert – viele Teile mit gleichem Verhalten, ein BP je
  Teil wäre der Fehler des alten Projekts (rund 45 Geister-BPs, doppelte Pflege).
- Gegenstände am Boden: bleiben ein allgemeiner BP mit Modell aus `DT_Items` (Spalte Drop), wie im alten Projekt.
- Qualitätsfarben (grau / grün `#8FC27A` / gold): gehören zum Interface-Paket (Fenster-Vorgabe 06.10.); S7even 08.10.: Farbe
  auch im Tooltip und in der Schnellleiste, nicht nur als Inventar-Rahmen.
- Eigene Ash-Stufen ohne ESRPG-Elternteil (Teil 2), Löschen alter ESRPG-Modelle (Teil 3).

## 4. Aufbau

**Hand-Gegenstände**
- Ein BP je Gegenstand in `/Game/Ash/Items/<Gegenstand>/`, Namen `BP_Ash<Gegenstand>` (z. B. `BP_AshKnife`, `BP_AshTorch`;
  `BP_AshBow` besteht schon).
- Elternteil: Fackel → `BP_UsableItem_Torch`, Bogen → `BP_UsableItem_Bow`, Werkzeuge und Speer → `BP_UsableItem_Base`.
- Im BP: Modell (eigenes Bauteil `AshMesh`, Muster `BP_AshBow`), Griff-Position und Drehung (heute `offset`/`rot` in
  `ash_meshes.csv`, z. B. Messer 13 cm, Beil/Hacke 90°), Flamme, Licht, Ton.
- Ein BP für alle drei Qualitätsstufen (S7even: sehen gleich aus). Die Zeilen `<Gegenstand>`, `_Gut`, `_Meister` zeigen auf denselben BP.
- `DT_UsableItems`: Spalte `UsableItemClass` = Ash-BP; `StaticMesh`, `SkeletalMesh` leer; `RelativeTransform` neutral (dreht sonst
  alle Modelle im BP mit). `EquipmentStance` und `SocketName` bleiben in der Tabelle (ESRPG braucht sie für die Figur).

**Stationen und Möbel**
- Die Ash-Kinder bestehen (`BP_AshWorkbench`, `BP_AshChest`, `BP_AshFlag`, `BP_AshWallTorch`, `BP_AshBed`, `BP_AshCampfire`,
  `BP_AshBedroll`). Sie bekommen ihr Modell fest: geerbtes `StaticMesh` überschrieben, geerbtes `SkeletalMesh` leer.
- `DT_BuildingObjects`: Spalte `Class` bleibt, Modell-Spalte leer.

**Regel für beide:** Tabelle = Name, Werte, Rezept, Verweis auf den BP. BP = alles, was man sieht oder hört.

## 5. Ablauf im Spiel

1. Ausrüsten: ESRPG liest die Zeile in `DT_UsableItems`, erzeugt den BP aus `UsableItemClass`; der BP bringt Modell, Flamme, Licht mit.
2. Ablegen: am Boden der allgemeine ESRPG-Gegenstand mit Modell aus `DT_Items` (Fackel unverbrannt am Boden, brennend in der Hand).
3. Aufstellen: ESRPG erzeugt den BP aus `DT_BuildingObjects.Class`; der BP zeigt sein eigenes Modell.

## 6. Vorab-Test (vor dem Umbau, an Fackel und Werkbank)

Bekannt (Bogen 07.10.): eine leere `SkeletalMesh`-Spalte löscht das Skelett im BP nicht; `RelativeTransform` der Tabelle dreht alle
Modelle des BPs. Zu klären:

1. Lässt ESRPG das Modell im BP in Ruhe, wenn die Modell-Spalte leer ist?
2. Welches Modell zeigt die Vorschau beim Aufstellen (holt sie es aus der Tabelle, wäre sie sonst leer)?
3. Kann die Notlösung `AC_AshShowStaticMesh` weg (ESRPG tauscht nach dem Bauen Stand- gegen Skelett-Modell)?
4. Läuft alles mit zwei Spielern?

Bei jedem Nein: im Ash-Kind genau die eine ESRPG-Funktion überschreiben, die das Modell setzt – nicht mehr. Für die Vorschau ist
alternativ erlaubt, die Modell-Spalte zu befüllen, wenn sie nur die Vorschau speist; das Ergebnis des Tests entscheidet.

## 7. Werkzeuge

- Modell-Spalten in `Tools/ash_tables/ash_meshes.csv` und `Tools/archiv-altes-ash/building_meshes_plan.py` werden für die 19 Gegenstände stillgelegt
  (Bodenmodell `drop` in `ash_meshes.csv` bleibt).
- `apply_meshes.py`, `apply_building_meshes.py`, `setup_hand_classes.py` schreiben nichts mehr in diese BPs.
- `render_icons.py`, `check_icons.py`, `check_building_meshes.py` holen das Modell aus dem BP.

## 8. Reihenfolge

1. Vorab-Test (Abschnitt 6).
2. Fackel komplett (Flamme an der Spitze, Licht, Ton).
3. Übrige 6 Stationen und Möbel.
4. Übrige 11 Hand-Gegenstände (9 Werkzeuge, Bogen, Speer).
5. Werkzeuge umstellen (Abschnitt 7).

## 9. Prüfung

- Neues Prüfskript: für jeden der 19 Gegenstände zeigt die Tabelle auf den Ash-BP, Modell-Spalten leer bzw. Versatz neutral,
  BP hat ein Modell.
- Vorhandene Prüfungen grün: Symbole, Bauteil-Modelle, Herstellen, Kampf.
- Play mit zwei Spielern: jedes Werkzeug ausrüsten (Modell in der Hand, Fackel-Flamme an der Spitze), jede Station aufstellen
  (Vorschau und fertiges Modell).
- Handtest S7even über eine Testseite mit Knöpfen je Gegenstand.

## 10. Sicherheit und Folgen

- Git-Tag als Rückkehrpunkt, eigener Zweig; nur ein Chat baut daran (Absprache mit dem Chat „Asset-Wechsel“).
- Schon aufgestellte Stationen im Tal und auf der Testkarte mitprüfen (einige per Skript getauscht, dürfen kein altes Modell behalten).
- Spielstände: Inventar hängt am Zeilennamen, nicht am Modell – bleiben erhalten.
- Nie erzwungen löschen („Force Delete“); alte ESRPG-Modelle erst in Teil 3.

## 11. Doku

- `docs/reference/esrpg-lehren.md`: Einträge für die geänderten Zeilen in `DT_UsableItems` und `DT_BuildingObjects`.
- `docs/anleitungen/editor-einstellungen.md`: Abschnitt „Gegenstand ändern: wo stelle ich was ein?“ (Modell, Griff, Flamme, Licht
  im BP; Werte in der Tabelle).
