# UMPS: Auszug aus der Hersteller-Doku

Nachschlagewerk für den Umzug ([Entscheidung 0011](../decisions/0011-umps-als-grundlage.md)). Zusammengefasst in eigenen Worten, nicht wörtlich. Bei UMPS-Fragen zuerst hier nachsehen, dann in den Blueprints.

**Quellen** (alle in `E:/Projekte Clean Saves/UMSP/`):
- `UMSP_Documentation_V6.pdf`: Stand 30.04.2025, die neueste und Grundlage dieser Seite
- `UMSP_Documentation.pdf` und `_2.pdf`: ältere Fassung, beide Dateien gleich
- `UMSP_Metahuman_Documentation.pdf`, `UMSP_FemaleCharactersDocument.pdf` (V3.5), `ALS_Integration_…pdf` (V2, 2022)

**Achtung:** Die Doku ist älter als das gekaufte 5.8-Paket. Damals hieß der Content-Ordner `UltimateSurvivalPack`, heute `Dreamrise_UMSE`. Namen und Wege können abweichen. Im Editor immer gegenprüfen.

## Was sonst noch in E:/Projekte Clean Saves/UMSP liegt
- `UMSP_SteamPack_V5/AdvancedSessions-5-4`: AdvancedSessions **und AdvancedSteamSessions** samt Beispiel-Blueprints. Hilft, falls im neuen Projekt AdvancedSteamSessions fehlt. Die Fassung ist für 5.4 und muss für 5.8 neu gebaut werden.
- `ModularBuildingExtensionUE5`: Erweiterung des Bausystems (Blueprints)
- `UMSP_ClimbingPack`: Kletter-Erweiterung mit Mantle-Inhalten
- `UMSPV5_Patch`, `UMSPV5__5_54_Metahuman`, `UMSP_Clean`: ältere Projektstände
- `ASStudios.zip` (6,3 GB): Inhalt noch nicht angesehen

## Gegenstände und Inventar
- Alle Gegenstände stehen in **`DT_ItemData`**. Der Zeilenname ist die Gegenstands-ID. Je nach Art gibt es eigene Bereiche: Essen, Waffe, Rüstung, Gebäude, Verkaufspreis.
- Die Startausrüstung steht in `BP_PlayerInventoryComponent` unter „Starting Items“.
- Dort stehen auch: Zahl der Inventarplätze (sie wird mitgespeichert), ob beim Tod ein Beutel mit den Sachen liegen bleibt, und die Reichweite beim Interagieren.
- Werte des Spielers an derselben Stelle: Ausdauer, Hunger und Durst einzeln abschaltbar, Fallschaden, Höchst-Lebenspunkte, wie schnell Hunger und Durst sinken.
- Wiederbeleben: Dauer bis zum Aufstehen und Dauer bis zum Tod nach dem Niederschlag, beides in `BP_PlayerInventoryComponent`.

## Herstellen und Stationen
- Je Station eine eigene Tabelle: `DT_Crafting_Player` (aus der Hand), `DT_Crafting_Workbench`, `DT_Crafting_Campfire` und `DT_Crafting_Repair` (Reparieren). Jede Zeile nennt das Ergebnis mit Menge und die Zutaten mit ID und Menge.
- **Für Ash:** Jede Ash-Station (Schneiderbank, Alchemie, Kochtopf und so weiter) braucht vermutlich eine eigene Tabelle nach diesem Muster. In U1 prüfen, wie eine Station ihre Tabelle findet.
- **Schmelzen und Veredeln** (Melting Actor): Brennstoffe mit Menge und Brenndauer, dazu Eingangs-Gegenstand, Dauer und Ergebnis. Passt für Schmelzofen, Gerberei und Mühlstein.

## Bauen (wichtig für U1)
- **Ein Bauteil ist schon ein Gegenstand.** Es bekommt eine Zeile in `DT_ItemData`, und im Bereich für Gebäude stehen seine Daten. Damit passt UMPS von Haus aus zu „einzelne Teile wie in Ash“. Offen ist, ob das Setzen aus der Schnellleiste geht oder nur über `W_BuildingMenu`. Das ist in U1 zu prüfen.
- Zu jedem Teil gehören zwei Klassen:
  - der **Geist** als Kind von `BP_Ghost_Actor`: das Modell, eigene Bedingungen (zum Beispiel „steht auf dem Boden“) und eigene Drehung (zum Beispiel Fackel richtet sich zur Wand aus)
  - das **fertige Teil**
- Bauarten: Gebäude (darauf darf man weiterbauen), Requisite (darauf nicht), dazu das Geist-Modell, ein Kollisionskasten gegen Überlappen und die Klasse des fertigen Teils.
- **Einrasten (modulares Bauen):**
  - Jedes Teil hat die Schnittstelle `BPI_BuildingSystem`. Es meldet seinen Teiltyp und liefert die Andockorte über die „Get … Locations“-Funktionen.
  - Teiltypen: Boden, Wand (auch Tür- und Fensterrahmen), Treppe, Zusatz (Türen, Fenster, Tore), Dach, Fundament, schräges Fundament, schräger Boden.
  - Drehschritte über einen Skalenwert: 90° (Böden, Fundamente), 180° (Wände), 360° (Sonderfälle).
  - Im Geist gibt es zwei Bedingungen: „Can Lock Location“ (zum Beispiel Tür nur in den Türrahmen) und „Custom Condition Pass“ (zum Beispiel Fundament nur mit etwas darunter).
- **Zerstörbare Teile:** Geometry Collection als Kind von `BP_DestructableRuins`, in `DT_ItemData` beim Gebäude eingetragen.
- **Für die Kernfrage in U1:** UMPS hat ein eigenes Andock-System mit Teiltypen und Andockorten. Naheliegend ist, die House-Forge-Modelle und die Ash-Andockpunkte auf dieses System zu setzen, statt eine eigene Setz-Logik mitzunehmen. Ob die 125 Ash-Teile mit ihren Sonderformen (Balken, Pfosten, Dachecken) in die UMPS-Teiltypen passen, ist offen.

## Anbau, Feld, Züchten
- Pflanzbares als Kind von `BP_Harvestable`: Wachstumsstufen mit Dauer, Ernte-Gegenstände und Name. Dazu ein eigener Geist mit Bedingung und eine Zeile in `DT_ItemData`. Gesetzt wird es wie ein Bauteil.

## Halten, Waffen, Werkzeuge
- Sechs Grundklassen: Fernwaffe (`BP_HoldableRangeWeapon`), Nahkampf einhändig (`BP_Holdable_MeleeWeaponOneHanded`), Nahkampf allgemein (`BP_Holdable_MeleeWeapon`), Wurfwaffe (`BP_Holdable_Throwable`), eigener Gegenstand (`BP_Holdable`) und eine gemeinsame Oberklasse.
- Eingaben im Gegenstand: Primär-Aktion (Angriff) und Zielen.
- Einstellungen: Halte-Typ für die Animationen, Benutzung unter Wasser, Fadenkreuz, Holster an oder aus mit Holster-Daten, Montagen für Ziehen und Wegstecken.
- **Nahkampf:** nur eine Verzögerung zwischen Schlägen und eine Liste von Angriffs-Montagen. Das ist deutlich einfacher als die Ash-Kombos. Das spricht dafür, das Ash-Schwert in U2 genauer zu vergleichen.
- **Bogen:** Pfeilgeschwindigkeit und Schaden in `BP_Projectile_Arrow`. Der Köcher (`BP_ArrowHolster`) ändert sein Modell je nach Zahl der Pfeile im Inventar.
- Waffen-Aufsätze (`DT_WeaponAttachments`) gehören nur zu Schusswaffen. Für Ash fliegen sie raus.

## Figur, Animation, Ansicht
- Spielfigur ist `ThirdPersonCharacter`, Animationen in **`ABP_Human`**. Für die Ich-Sicht gibt es eine Kopie, `ABP_HumanFP`. Neue Zustände muss man in beide eintragen.
- Andere Figuren hängen über die Schnittstelle `BPI_Character_Animation` an `ABP_Human`.
- Die Doku erwähnt **kein Motion Matching**. Das spricht für eine klassische Animations-Blueprint, anders als GASP in Ash. In U1 prüfen.
- Kamera und Sichtfeld für Ich- und Schulter-Sicht im Ereignis `SetViewMode` von `ThirdPersonCharacter`.
- **MetaHuman:** Körper über `BFL_LobbySystem` → „Get Gender Body“ (muss so groß sein wie das Mannequin-Skelett), Gesicht über `BFL_UMSPack` → „Get Face Mesh“, Auswahl im Lobby-Menü über `BP_LobbyComponent`.
- **Kleidung** heißt in UMPS „Armor“. Jedes tragbare Stück in `DT_ItemData` hat ein Modell für Mann und eines für Frau. Das erklärt, warum sich Kleidung am MetaHuman nicht ändert: Das System wechselt ganze Skelett-Modelle aus und kennt keine Ash-Kleidung mit Masken. Das ist die Aufgabe von U5.
- Frauen-Figuren: gleiches Skelett, Haare, Augen und Brauen in `BP_LobbyComponent`, eigenes Material in `BP_LobbyPod` und `ThirdPersonCharacter`.
- ALS (Advanced Locomotion System) war früher einmal angebunden. Für Ash ist das nicht nötig.

## Koop und Steam
- Empfohlen werden Advanced Sessions und Advanced Steam Sessions im Ordner `Plugins` des Projekts, beide eingeschaltet. Dazu die übliche Steam-Einrichtung von Epic.
- Ein fertiges Steam-Paket gab es beim Hersteller auf Nachfrage. Vermutlich ist es der Ordner `UMSP_SteamPack_V5` oben.

## Welt, Gegner, Sonstiges
- **Neue Karte:** Wettermanager (`BP_WeatherManage`) mit Sonne, Himmelslicht, Nebel und Himmel, Spielmodus `SurvivalGamemode`, dazu `BP_MapData` für die Karte. Wetter kommt aus `DT_Weather` mit Wahrscheinlichkeit, Regen, nassem Boden, Dauer, Übergang und Gewitter. Bei Ultra Dynamic Sky später beachten: Der UMPS-Wettermanager hängt an der Karte.
- **Karte und Mini-Karte:** Bild per Scene Capture von oben, daraus eine feste Textur, dann `BP_MapData` mit Weltgröße und Mitte.
- **Gegner-Lager** (`BP_EnemyCamp`): Radius, Neuerscheinen und **Aktivierungs-Abstand**. Gegner erscheinen also erst in Spielernähe, wie es die Ash-Regel will. Dazu Spawner, Truhen und Gegenstands-Spawner.
- **Eigene KI** als Kind von `BP_AIBase`, Vorlagen sind Tiere und Zombies. Fliegende Tiere (`BP_Animal_FlyingAI`) nur über einen Spawner. Für die Wegfindung Navigation Invokers einschalten und das Navigationsnetz auf dynamisch stellen.
- **Fernkampf-Gegner** (`BP_AI_HumanRanged`): Munition, Montagen, Streuung, Schussfolge. Sie werden zufällig eingekleidet, wenn keine Kleidung vorgegeben ist.
- **Quests** in `DT_Missions`: Spielerzahl, Stufe, Abschnitte, Ziele (töten, folgen, sammeln), Wegpunkte, Erfahrung als Belohnung.
- **Dialoge** in `DT_Dialogues`: gesprochener Text mit Ton, Antworten und Verzweigung über Listen-Nummern, eindeutige IDs für Quests.
- **Fertigkeiten:** neue Fähigkeit in `E_SkillAbility`, `S_CurrentSkills` und `BP_SkillTreeComponent`. Der Baum steht in Tabellen wie `DT_PowerSkills` mit Vorgänger, Punkten, Stufe und Symbol, die Anzeige in `W_SkillTree_…`.
- **Händler:** Verkaufsliste als Tabelle, der Verkaufspreis steht in `DT_ItemData`.
- **Schlösser** (`BP_LockpickComponent`): Die Schwierigkeit steht im Winkelbereich.
- **Sicherer Bereich** (`BP_Safezone`) mit Name und Markierung.
- **Ladebildschirm:** Art, Tipps, eigener Text.
- **Fahrzeuge:** Der Hersteller gibt dazu kaum Auskunft. Für Ash nur als Idee für Pferd oder Karren.
