# Bauteile House Forge – Vorab-Prüfung (Plan 2026-10-27, Aufgabe 1)

Stand 28.10.2026, Zweig `phase0-fundament`. Nur gelesen: der Plan (Aufgabe 1 und Nachträge), die Graph-Abzüge
`.superpowers/sdd/2026-10-28-bauteile/graphs/*.dsl`, die Lager-Messung `G:/AshLager/AshLager/Saved/bauteile_masse.json`
(131 Modelle, 13 Fertighäuser), der Leser-Bericht vom 27.10. und die ESRPG-Doku §3.3. Kein Editor, nichts gespeichert, nichts committet.

**Lücke in den Abzügen.** `read_graph_dsl` brach bei zehn Graphen ab: `GetSnapTransform` (Grundklasse, Tür, Fenster),
`CheckBuildCollisions`, `CheckSupport` (Grundklasse, Decke, Dach, Rampe) und `CheckRotate` (Dach). Ersatz: Die Knoten dieser Graphen
habe ich direkt aus den `.uasset` gelesen (Knotenart, gerufene Funktion, gelesene Variable samt Besitzerklasse, Enum-Werte, Kommentar).
Die Verbindungen der Knoten fehlen dabei. Solche Aussagen tragen den Hinweis „Knotenliste“. Leser:
`C:/Users/s7eve/AppData/Local/Temp/claude/G--Game/78964ffa-2b28-44ce-a02f-30eb069b727a/scratchpad/graph_nodes.py` (Wegwerf).
`BP_GameInstance.dsl` fehlt im Abzug-Ordner, daher bleibt (n) offen.

Schreibweise: cm; x/y/z im Raum des genannten Teils; Gier in Grad. „HF“ = House-Forge-Modell. „ESRPG-Rahmen“ = Raum des Actors mit dem
ESRPG-Drehpunkt seiner Elternklasse. Bautyp-Nummern = `E_BuildingType::NewEnumeratorN` (Tabelle im Leser-Bericht §2).

---

## (a) Drehpunkt-Regel der House-Forge-Modelle

Für alle drei Stufen gilt dieselbe Regel: Der Drehpunkt sitzt an einer **Rasterecke**, nie in der Mitte. In allen Fertighäusern liegen
die Rasterteile auf Punkten im Abstand 300, die Geschosshöhe ist 300. Skalierte oder schief gestellte Teile in den Häusern sind
Handarbeit und zählen nicht.

| Bautyp | Holz-Modell | Drehpunkt (Holz) | Ausdehnung Holz | Primitiv (Ränder) | Stein (Ränder) |
|---|---|---|---|---|---|
| Fundament | `SM_Wood_Foundation` | Zellecke (+x/+y), auf der Oberkante | x/y −304…6, z −305…4 | x/y −331…31, z −360…16 | x/y −314…14, z −308…6 |
| Decke | `SM_Wood_Ceiling` | Zellecke, auf der Oberkante | x/y −303…5, z −39…3 | x/y −323…23, z −42…12 | x/y −310…9, z −41…6 |
| Wand | `SM_Wood_Wall` | Wandende unten, Mitte der Dicke | Länge y −312…12, Dicke x −19…17, z −4…302 | Dicke −30…40, z −59…303 (Strohrock) | Dicke −41…26, z −17…304 |
| Rahmen (Tür, Fenster, groß, Bogen) | `SM_Wood_Doorway`, `_WallWindow*` | wie Wand | wie Wand, Dicke bis −23…26 | Dicke −32…39, z −61 | Dicke −41…32, z −17…−10 |
| Schrägwand | `SM_Wood_Wall_Tri_L/_R` | hohes Ende unten, Mitte der Dicke | L: y −13…306, R: y −306…12, z −5…310 | z −62…298 | Dicke −47…26 |
| Dach | `SM_Wood_Roof` | Traufecke auf der Wandlinie, Höhe Wandoberkante | x −314…46 (Traufe +46), y −323…26, z −14…319 | x −317…35, z −38…345 | x −308…28, z −12…314 |
| Dachecke innen | `SM_Wood_RoofCorner_In` | wie Dach | x −314…17, y −314…27, z −3…318 | x −317…35, z −32…345 | x −308…22, z −4…314 |
| Dachecke außen | `SM_Wood_RoofCorner_Out` | wie Dach (nur skaliert benutzt) | x −323…46, y −346…27 | x −319…35, y −335…18 | x −319…31, y −330…30 |
| Dachende L | `SM_Wood_RoofEnd_L` | am Dach-Drehpunkt, gleiche Drehung | y −11…101 (ragt über das Dachende), z −47…319 | y −16…160, z −98…334; **V2: y −160…16** | y −26…108 |
| Dachende R | `SM_Wood_RoofEnd_R` | am anderen Dachende (Dach-lokal y −300) | y −96…12 | y −160…16; **V2: y −16…160** | y −103…40 |
| Überstand | `SM_Wood_RoofOverhang` | am Dach-Drehpunkt bzw. Wandende oben | x −9…87 (nach außen), y −324…15, z −49…18 | x −42…100, z −98…63 | x −11…65, z −49…18 |
| Pfeiler | `SM_Wood_Pillar_01/_02` | Mitte unten | ±25, z −2…303 | ±21 (Variante 2: ±12) | ±30 |
| Kopfband | `SM_Wood_Pillar_Arc_01/_02` | Pfostenseite unten (vermutet) | x −21…108 bzw. …217, z …131 bzw. …241 | – | – |
| Treppe | `SM_Wood_Stairs` | obere Kante (Austritt), Oberseite | Lauf x −27…304 nach unten, Breite y −305…9, z −322…5 | x −25…314, y −319…19 | x −22…318, z −320…20 |
| Treppe halb / doppelt | `_Stairs_Half` / `_Double` | wie Treppe | Fall 182 auf 304 / 332 auf 604 | ähnlich | halb wie Holz, lang 324 auf 612 |
| Rampe | `SM_Wood_Ramp` | obere Kante | Lauf x 0…313, Fall z −311 (halb −162, doppelt −312 auf 610) | x …328, z −318 | wie Holz |
| Geländer | `SM_Wood_Railings` | Ende unten, Mitte der Dicke | y −301…3, Dicke ±14, z …123 | Dicke ±24, z …127 | Dicke ±20 |
| Treppengeländer | `SM_Wood_StairsRailings` | am Treppen-Drehpunkt, gleiche Drehung | x −1…318, y ±14, z −297…130 | x −17…315, z …151 | **x 7…335** (bis 17 versetzt) |
| Randleiste | – (kein Holz-Modell) | Stein: Ende, 50 außerhalb der Kante | – | x ±24 mittig, z −5…51 | x −60…10, z −7…58 |
| Tür | `SM_Wood_Door` | Angel (Scharnierkante), etwa halbe Höhe | Blatt y −107…3, Dicke x −21…12, z −114…100 | y −112…5, x −23…31, **z −147…102** | wie Holz |
| Fenster / Laden | `SM_Wood_Window_L/_R` | Angel, halbe Höhe | L: y −50…2, R: y −3…50, z ±61 | `SM_Primitive_Window` x ±21, y −59…11 | `SM_Reinforced_Window` y −51…3; Bogen L/R y −41…2 / −2…41, z −24…42 |
| Balkenrahmen | `SM_Wood_FenceFoundations` | oberes Ende, Mitte der Dicke | y −300…3, hängt z −306…1 | Dicke ±22, z …10 | Dicke ±19 |

**Ränder über 5 cm an den Andock-Kanten** (Regel Aufgabe 4, Nachtrag „über 5 cm: Stop, fragen“):
- Primitiv: fast jede Form. Fundament 31, Decke 23, Dach 35 an der Traufe, Wanddicke 70 statt 36, Strohrock der Wände 59 cm nach unten,
  Fundament 16 cm über der Oberkante, Tür reicht 33 cm tiefer.
- Stein: Wand 41 statt 19 auf einer Seite, Fundament 14, Dach 28, Treppengeländer bis 17 nach +x versetzt.
- Das Raster selbst weicht nirgends ab. Die Fertighäuser mischen die Stufen auf demselben Raster (P_WoodHouse_03: Stein-Erdgeschoss,
  Holz-Obergeschoss; P_PrimitiveHouse_01: Strohwände auf Holz-Fundamenten). Die Ränder sind also gewollte Überstände.

**Befund Primitiv-Dachenden:** Bei den V2-Fassungen sind L und R vertauscht. `SM_Primitive_RoofEnd_L_V2` ragt nach −y wie ein rechtes
Ende, `_R_V2` nach +y. Holz und Stein haben die V2 richtig herum.

**Kollision:** Alle geprüften Modelle haben einfache Kollisionshüllen. Türrahmen 3 Hüllen (Durchgang frei), Bogen-Türrahmen 5,
Fensterwände 1 Hülle (Öffnung zu), Treppe 2.

---

## (b) Lagen im Fertighaus und Korrektur auf den ESRPG-Drehpunkt

### Gemessene Lagen (Holz, gegengeprüft an Stein und Primitiv)

Die sauberen Häuser sind `P_WoodHouse_03` (zwei Geschosse), `P_StoneHouse_01/_02` und `P_PrimitiveHouse_01`. `P_WoodHouse_01` ist
stark von Hand nachgestellt (Dächer mit Roll/Nick, Wände 150 tiefer, Decken auf Bodenhöhe). In der Spalte Fundstellen steht WH für
`P_WoodHouse_0n`, SH für `P_StoneHouse_0n`, PH für `P_PrimitiveHouse_0n`.

| Beziehung | Lage im Haus | Fundstellen |
|---|---|---|
| Fundament neben Fundament | Drehpunkte im Abstand 300, gleiche Höhe | alle Häuser |
| Wand auf Fundament | Wand-Drehpunkt = Fundament-Ecke, Wand liegt mittig auf der Zellkante, Fuß = Fundament-Oberkante | WH03 Stein-Wände z 28, SH01 z 54 |
| Decke über Wand | Decken-Oberkante = Wandoberkante (z 328 = 28 + 300), Decke deckt die ganze Zelle | WH03 |
| Wand auf Decke | Fuß = Decken-Oberkante | WH03 Holz-Wände z 328 |
| Dach auf Wand | Dach-Drehpunkt = Wandende (Wand-lokal y −300) auf der Oberkante, Gier 180 zur Wand; Traufe auf der Wandlinie, steigt 300 nach innen | WH03, WH02, SH01, PH01 |
| Dach neben Dach | entlang der Traufe im Abstand 300 | SH01 (x 420,8; y −81,8/218,2/518,2) |
| Dachende L | gleicher Drehpunkt und Gier wie das Dach | WH02, WH03, PH01, SH02 |
| Dachende R | Dach-lokal (0, −300, 0), gleiche Gier | WH02, WH03, PH01 (ein Ausreißer 50 innen) |
| Überstand | gleicher Drehpunkt und Gier wie das Dach (unter der Traufe) oder am Wandende oben an der Giebelwand | WH02/PH01 bzw. WH03 |
| Dachecke innen | gleicher Drehpunkt wie ein Nachbardach, Gier = Dach − 90, liegt in der Nachbarzelle entlang der Traufe | SH01, SH02 (dreimal) |
| Pfeiler | Rasterecke, Fuß = Oberkante (oder als Stelze 300 tiefer) | WH03, SH01, WH01 |
| Pfeiler auf Pfeiler | alle 300 übereinander | PH03 |
| Treppe | Drehpunkt = Fundament-Ecke auf der Oberkante, läuft nach außen/unten | WH03, SH01 |
| Treppengeländer | gleicher Drehpunkt und Gier wie die Treppe | WH01, WH03 |
| Tür im Türrahmen | Angel bei Rahmen-lokal x ≈ 8…13, y ≈ −203, z ≈ 116; geschlossen Gier 180 zum Rahmen | WH01 (2), WH02, WH03, SH01, SH02 |
| Laden (Holz) an Fensterwand | Öffnung etwa 50 breit um y −150, Mitte z ≈ 152; ein Laden deckt sie ganz (L oder R, je Angelseite) | WH03 (3), WH01 |
| Laden-Paar Stein (Bogen) | L-Angel y −192, R-Angel y −108, x ≈ 4,5, z 174, beide Gier 180 zur Wand | SH01 (4 Paare) |
| Fenster-Paar an großer Fensterwand | Angeln y −200 und −102, z 148, zweites gespiegelt (Skalierung −1) | SH01 |
| Randleiste (Stein) | 50 außerhalb der Fundamentkante, 50 unter der Oberkante, Länge 300 ab der Ecke | SH01, SH02; WH03 nur 41 außen |
| Balkenrahmen | an der Zellkante; hängt vom Fundament nach unten oder steht vom Boden bis zur Traufe | WH02, SH01 bzw. PH01 |

Nicht in den Häusern benutzt (keine Messung): Dachecke außen (nur skaliert), Kopfband, `SM_Wood_Window_R`, Stein-Treppengeländer,
alle Rampen in voller Größe, Dreiecksdächer im Viereck-Raster, Primitiv-Randleiste.

### ESRPG-Drehpunkte der Elternklassen (aus den Andockpunkten im Leser-Bericht §3)

- Fundament: Zellmitte, Oberkante bei z 85 (FloorSocket 85; Wand-Mitte 235 minus halbe Wandhöhe).
- Decke: Zellmitte, Oberkante bei z 0 (Decke hängt an der Wand bei z 150 = Wandoberkante).
- Wand: Mitte; Länge entlang x, Dicke entlang y, Höhe ±150.
- Dach: Mitte der Schräge, 150 über der Wandoberkante, 150 von der Traufwand. Traufe bei +x, First bei −x (Baukollision um 43° geneigt).
  Kette entlang y im Abstand 300.
- Treppe: Zellmitte, 160 über dem Boden.
- Rampe: Mitte der Nachbarzelle auf Bodenhöhe; hohe Seite bei −y (aus den Drehungen der RampSockets erschlossen).
- Tür: am `DoorSocket`. Der ist im Asset ein **Kind von `DoorAxis`** (Komponenten-Baum gelesen). Die Zeitleiste dreht `DoorAxis` von
  180 (zu) nach 80 (offen) in 0,5 s (Kurve im Asset gelesen).
- Fenster: am `WindowSocket` (Kind der Wurzel, Lage 0/0/0 = Wandmitte).

**Gegenprobe:** Mit den Korrekturen unten landet ein HF-Dach, das laut Fertighaus am Wandende sitzt, im ESRPG-Rahmen der Wand bei
(0, 150, 300) mit Gier −90. Das ist genau `RoofSocket2` der ESRPG-Wand. Wand- und Dachkorrektur passen also zueinander und zum
ESRPG-Raster.

### Vorschlag CorrectMeshTransform je Form (Skalierung 1, Werte Holz, gelten für alle Stufen)

Die Korrektur verschiebt das HF-Modell so, dass sein Bezugspunkt auf dem ESRPG-Drehpunkt liegt. Wo Primitiv oder Stein einen anderen
Bezugspunkt haben, steht es dabei.

| Form | Elternklasse | Verschiebung x, y, z | Gier |
|---|---|---|---|
| `foundation` | Foundation | 150, 150, 85 | 0 |
| `foundationtri` | FoundationTri | −150, 86,6, 85 | 90 |
| `ceiling` | Ceiling | 150, 150, 0 | 0 |
| `ceilingtri` | CeilingTri | −150, 86,6, 0 | 90 |
| `wall`, `wallv2`, `wallwindow*`, `doorway*` | Wall / WindowFrame / DoorFrame | −150, 0, −150 | 90 |
| `walltril` | RoofWallL | 150, 0, −150 | 90 |
| `walltrir` | RoofWallR | −150, 0, −150 | 90 |
| `fencefoundation` (Balkenrahmen) | Wall | −150, 0, 150 | 90 |
| `railings`, `railingsv2` | Fence (am WallSocket) | −150, 0, −150 | 90 |
| `roof`, `roofv2`, `roofcornerin*`, `roofcornerout*` | Roof | 150, 150, −150 | 0 |
| `rooftri*`, `rooftriinv*` | Roof | offen (kein ESRPG-Gegenstück, s. u.) | – |
| `roofendl*`, `roofendr*` | Fence | 0, 0, 0,01 (Drehpunkt = Traufecke) | 0 |
| `roofoverhang*` | Roof | 0, 0, 0,01 | 0 |
| `stairs`, `stairsdouble`, `stairslong` | Stairs | −150, 150, 140 (Doppel/Lang ragt 300 in die Nachbarzelle) | 0 |
| `stairshalf` | Stairs | −150, 150, −10 | 0 |
| `stairsrailings*` | Fence | 0, 0, 0,01 (Drehpunkt = Treppen-Drehpunkt) | 0 |
| `ramp`, `ramphalf`, `rampdouble` | Ramp | −150, −150, 85 | 90 |
| `pillar01/02` | Fence | 0, 0, 0,01 | 0 |
| `pillararc01/02` (Kopfband) | Fence | 0, 0, −131 bzw. −241 (Oberende an Pfeiler-Oberkante; ungemessen) | 0 |
| `border01/02` (Stein) | Fence | 0, 0, 0,01 | 0 |
| `border` (Primitiv) | Fence | etwa −25, 0, 0 (mittiges Modell auf dasselbe Band; geschätzt) | 0 |
| `door`, `doorarc` | Door | Holz 0, 0, 0,01; Primitiv etwa −5, 5, 3; Stein etwa 1, −5, 0 | 90 |
| `window` (Stein) | Window | 0, 0, 0,01 | 0 |
| `window` (Primitiv) | Window | etwa −1, −48, 1 (Angel auf der Gegenseite) | 180 |
| `windowl/r`, `windowlarc/rarc` | s. Folgen (Base) | 0, 0, 0,01 | 0 |
| `thatchclump*` | Floor | frei gesetzt, keine Rasterkorrektur | – |

### Ash-Andockpunkte (ANDOCK) im ESRPG-Rahmen der Zielklasse

| Zielform | Dockname | Punkte (x, y, z, Gier) | Grundlage |
|---|---|---|---|
| `foundation` | `AshPillarSocket` | (±150, ±150, 85, 0), vier Ecken | gemessen |
| `foundation` | `AshBorderSocket` | (−150, 200, 35, 90), (200, 150, 35, 0), (150, −200, 35, −90), (−200, −150, 35, 180) | Stein-Häuser (50/50) |
| `foundationtri` | `AshPillarSocket` | (0, −173,2, 85), (150, 86,6, 85), (−150, 86,6, 85), Gier 0 | abgeleitet |
| `foundationtri` | `AshBorderSocket` | (−150, 136,6, 35, 90), (193,3, 61,6, 35, −30), (−43,3, −198,2, 35, 210) | abgeleitet |
| `ceiling` | `AshPillarSocket` | (±150, ±150, 0, 0) | abgeleitet |
| `ceilingtri` | `AshPillarSocket` | Ecken wie `foundationtri`, z 0 | abgeleitet |
| `pillar01/02` | `AshPillarSocket` | (0, 0, 300, 0) (Stapeln) | PH03 |
| `pillar01/02` | `AshBraceSocket` | (0, 0, 300, 0/90/180/−90) | ungemessen |
| Wand-Familie (`wall*`, `wallwindow*`, `doorway*`, `fencefoundation`) | `AshRoofOverhangSocket` | (150, 0, 150, −90) und (−150, 0, 150, 90), je Wandseite | WH03, WH02 |
| `roof`, `roofv2` | `AshRoofEndLSocket` | (150, 150, −150, 0) | gemessen |
| `roof`, `roofv2` | `AshRoofEndRSocket` | (150, −150, −150, 0) | gemessen |
| `roof`, `roofv2` | `AshRoofCornerSocket` | (0, 300, 0, −90) gemessen; (0, −300, 0, 0) aus Symmetrie erschlossen | SH01/SH02 |
| `stairs`, `stairsdouble`, `stairslong` | `AshStairsRailingSocket` | (−150, 150, 140, 0) gemessen; (−150, −150, 140, 0) Gegenseite | WH01/WH03 |
| `stairshalf` | `AshStairsRailingSocket` | (−150, ±150, −10, 0) | abgeleitet |
| `wallwindow` | `AshShutterLSocket` / `R` | (24, 6, 2, −90) / (−24, 6, 2, −90); Öffnung 50, L **oder** R | WH03 |
| `wallwindowlarge` | `AshShutterLSocket` / `R` | (50, 8, −2, −90) / (−50, 8, −2, −90) | SH01 (Fensterpaar) |
| `wallwindowarc` | `AshShutterLSocket` / `R` | (42, 4,5, 24, −90) / (−42, 4,5, 24, −90) | SH01 (4 Paare) |
| `wallwindow` | geerbter `WindowSocket` | verschieben nach (24, 7, 3, −90) | SH01 (Stein-Fenster) |
| `doorway`, `doorwayarc` | geerbte `DoorAxis` / `DoorSocket` | `DoorAxis` nach (53, 8, −34), Gier −180 lassen; `DoorSocket` relativ (0, 0, 0) | 6 Türen |

Die Fenster-Werte gelten für das Holz-Modell der Klasse. Primitiv-Öffnungen sind etwa 57 breit (z ≈ 154), Stein-Bogen 84 (z 174).
Abweichungen gleicht die Korrektur des Ladens je Stufe aus.

### Nicht eindeutig – Messproben vorgeschlagen

1. **Rampen:** HF-Rampen fallen 300 (halb 150) auf 300 Lauf. ESRPG-Rampen überbrücken nur die 85 bis zur Fundament-Oberkante. Am
   RampSocket stecken HF-Rampen auf ebenem Boden bis 215 cm im Gelände. Entscheidung nötig: nur am Hang, oder wie Treppen am StairsSocket.
2. **Dreiecksdächer** (`rooftri*`, `rooftriinv*`): ESRPG hat kein passendes Dach. Am Wand-RoofSocket landen sie mitten in einer
   Viereck-Zelle. In PH03 sitzen sie mit Drehpunkt und Gier des Dreieck-Fundaments in Dachhöhe. Vorschlag: eigener Dock an den
   Dreieck-Decken/-Fundamenten oder vorerst sperren.
3. **Dachecke außen, Kopfband, Primitiv-Randleiste:** keine Messung. Sichtprobe mit je einem gesetzten Teil in Aufgabe 4.
4. **Zweite Dachecke-Lage** (0, −300, 0, 0): aus der Spiegel-Symmetrie der Ecke erschlossen. Sichtprobe.
5. **Hohe Seite der ESRPG-Rampe** und Steigrichtung der ESRPG-Treppe bei Gier 0: nur erschlossen. Für House Forge zählt das wenig,
   weil das Mausrad dreht. Eine Probe im Play kann die Lage eines gesetzten ESRPG-Teils neben ein HF-Teil legen.

---

## (c) Einrasten

### Signaturen (Grundklasse `BP_Building_BaseObject` bzw. `BP_BuildingComponent`)

| Funktion | Eingänge → Ausgänge | Kern |
|---|---|---|
| `CheckSnap` | `TargetActor` → `CanBeSnapped` | wahr, wenn ein Eintrag in `SnapSettings` des Ziels den eigenen `SocketName` trägt. Der Map-Schlüssel zählt nicht. |
| `GetSnapTransform` | `TargetActor, InputRotation, HitLocation, GridMode, SnapNear` → `ReturnTransform` | Knotenliste: bei `SnapNear` der nächste Andockpunkt zum Trefferpunkt (`GetNearestSocketTransform`), sonst Mausrad-Index `FTrunc((InputRotation % (Anzahl·Schritt)) / Schritt)` über `GetSocketTransform`. |
| `CheckBuildStatus` | `TargetActor` → `CanBeBuilt` | erst `CheckSupport`; dann muss jeder überlappende Actor Landschaft sein oder `CheckBuildCollisions` bestehen. `TargetActor` wird in der Grundklasse nicht benutzt. |
| `CheckBuildCollisions` | überlappender Actor → Bool (wahr = stört nicht) | Knotenliste: eigene `IgnoredBuildingTypes` enthalten den Bautyp des anderen **oder** `BuildingObjectInSocket` in eine der beiden Richtungen; sonst je eigene Box mit Tag `BuildCollision` → `CheckActorCollisions`. |
| `CheckActorCollisions` | `Actor, BuildCollision` → Bool | falsch bei Tag `BlockBuildingZone`; falsch, wenn eine Komponente des Actors die Box überlappt und den Objekttyp des eigenen `StaticMesh` blockt. |
| `GetSnappedObjects` | – → Array Bauobjekte | Box-Spur über die Actor-Grenzen plus 5 cm, Objekttyp `ObjectTypeQuery2`, ohne Rücksicht auf Andockpunkte. |
| `CreateSocketTransforms` | – → Bool | nur bei `Built` in BeginPlay; je Wert in `SnapSettings` eine Liste Welt-Lagen unter dem Schlüssel `SocketName`. |
| `MakeSocketTransforms` | `SocketName` → Lagen | Scene-Komponenten mit diesem Tag, Welt-Lage. |
| `MakeSocketTransformsPrimitive` | `PrimitiveComponent, SocketName, Amount` → Lagen | Mesh-Sockel `SocketName` + Zahl **ab 0** (`WallSocket0`, `WallSocket1` …), nur bei `UseMeshSockets`. HF hat keine Mesh-Sockel. |
| `CheckSupport` | – → `HasSupport` | s. (d). |
| `StartBuildObject` (Komponente) | `BuildingObjectHandle` → Bool | Zeile lesen, Modus Bauen, Klasse der Zeile als Vorschau spawnen (Handle übergeben). Läuft beim Spieler selbst, über `TryStartBuildObject(Server)` → `StartBuildObject(Client)`. |
| `TryBuild` (Komponente) | – → Bool | nur bei `CanBeBuilt`: Vorschau weg, `FinishBuild(Server)` mit Klasse, Handle, `BuildTransform`, `TargetActor`. |
| `FinishBuild` (Komponente) | `BuildingObjectClass, BuildingObjectHandle, BuildingTransform, TargetActor` → Bool | Probe spawnen, `CheckBuildStatus`, Probe weg; echtes Teil mit `Built` = wahr spawnen; `CheckAndAttachToTarget`; `bAlwaysRelevant` am **Ziel** (laut Abzug); Kosten abbuchen; `CheckSupport` → `CompleteBuild` oder `CompleteRemove(…, true)`. |
| `TryUpgrade` (Komponente) | `TargetObject` → Bool | `CheckUpgrade(PC)` → `CompleteUpgrade(PC)`. Server-Ereignis `TryUpgrade(Server)`. |
| `CheckUpgrade` | `PlayerController` → Bool | `UpgradeObject` gültig, Kosten da (`UpgradeBlueprint`), `CheckClaim`. |
| `CompleteUpgrade` | `PlayerController` → Bool | Kosten abziehen, `BuildingObjectHandle = UpgradeObject` (mit Benachrichtigung), Multicast nur Ton. Kein neuer Actor. |
| `TryDestruct` (Komponente) | `TargetObject` → Bool | `CheckClaim` → `AshRefundDestruct(Ziel)` → `CompleteRemove(Ziel, PC, true)`. |
| `TryRemove` (Komponente) | `TargetObject` → Bool | `CheckClaim` → `CompleteRemove(Ziel, PC)` ohne Zerstörung. |
| `TryPickup` | nicht in den Abzügen | Weg laut Leser: Hammer-Menü → `TryPickupBuilding_BPI` → `BP_PlayerManagerComponent.TryPickupBuilding_Server`. Dieser Graph ist nicht abgezogen. |

### Wahl des Andockpunkts

- `UpdateBuildingPosition` läuft nur beim eigenen Spieler. Der Strahl (Kanal Visibility) trifft einen Actor. Nur dessen Andockpunkte zählen.
- Teile mit `PlacedOnLandscape` auf Landschaft: Raster-Lage, kein Andocken.
- Sonst `CheckSnap` am getroffenen Actor, dann `GetSnapTransform`. Ash hat `NearSnappingMode` an: Es gilt der Punkt mit dem passenden
  Namen, der dem Trefferpunkt am nächsten liegt.

### Drehung und RotateAngle

- Die Grundklasse übernimmt die **ganze** Lage des Andockpunkts (Ort, Drehung, Skalierung).
- Wand und Geländer (`Fence`) im Nah-Modus: Ort vom Andockpunkt, Drehung = Drehung des Punkts plus Mausrad-Stufe × `RotateAngle`.
  Stufe = `(InputRotation % (4·Schritt)) / Schritt`, also 0 bis 3. Bei 180 heißt das: umklappen.
- Treppe: immer Drehung des Punkts plus Stufe × 90.
- Dach: dasselbe nur, wenn das Ziel Fundament oder Decke ist (Typ 1 oder 6). An der Wand bleibt die Punkt-Drehung.
- Hammer „Drehen“: nur bei `RotateAngle` ≠ 0 (`CheckRotate`). Das Dach zusätzlich nur, wenn es in einem Punkt eines Fundaments oder einer
  Decke sitzt. `CompleteRotate` dreht den Actor um seinen eigenen Drehpunkt.
- **Falle:** Die Andock-Lagen werden einmal in BeginPlay als Welt-Lagen gespeichert. Nach dem Drehen stimmen sie nicht mehr. Bei
  symmetrischen Punkt-Sätzen (Wand 180°, Pfeiler) schadet das nicht. Teile mit einseitigen Punkten brauchen `RotateAngle` 0.

### Baukollision und IgnoredBuildingTypes

- `IgnoredBuildingTypes` gilt vom **setzenden** Teil (eigene Variable). Verglichen wird mit dem Bautyp des **getroffenen** Teils
  (Knotenliste: die Liste ohne Besitzer, der Bautyp mit Besitzer `BP_Building_BaseObject` am gecasteten Actor).
- Sitzen zwei Teile ineinander in einem Andockpunkt (eine Richtung reicht), stört ihre Überlappung nie.
- Sonst blockt nur, was die eigene `BuildCollision`-Box schneidet und den Objekttyp des eigenen Modells blockt. Die Modelle selbst dürfen
  sich also überlappen. Die Boxen müssen innen bleiben.
- Heutige Werte: Wand und alle Kinder (auch Tür- und Fensterrahmen) ignorieren 7 (Treppe). Fundament und Decke ignorieren 18 und 21 (Dächer).

### Wo Bautyp oder Klassen-Casts neue Teile anders behandeln

1. **`Roof.CheckSupport`** zählt Halter vom Typ 18 nur schwach (mindestens zwei nötig). Jeder andere Typ trägt sofort. Ein Ash-Teil mit
   Dach-Eltern an einem Dach-Andockpunkt fällt also, solange nur ein Dach es hält. Der im Nachtrag zu (c) vermutete Cast auf
   `BP_Building_Wall` steckt nicht in `CheckSupport`, sondern in `SetFloorNumberByTargetActor`.
2. **`Ceiling.CheckSupport`** zählt Typ 6 und 15 schwach (mindestens drei). Pfeiler (Typ 19) würden eine Decke sofort tragen.
3. **`Roof.GetSnapTransform` / `CheckRotate`**: Sonderweg nur bei Ziel-Typ 1 oder 6.
4. **`Door.CheckSnap`** verlangt Ziel-Typ 4, **`Window.CheckSnap`** Ziel-Typ 5. Der Name wird dort nicht geprüft.
5. **Wandobjekte** (`BP_Building_WallObject.CheckSnap`/`CheckWall`) nehmen Typ 3, 4, 5, 17, 20 als Wand. Der Balkenrahmen (Wand-Eltern,
   Typ 3) nähme also Fackeln an. Harmlos.
6. **Stockwerk:** `Wall`, `Ceiling`, `Roof` zählen +1, wenn das Ziel ein `BP_Building_Wall` ist (alle Rahmen und Ash-Wandkinder
   eingeschlossen). `Fence` zählt +1 bei **jedem** Ziel. Bei `FloorNumberLimit` 5 scheitert ein Dachende auf dem Dach des 4. Geschosses.
7. `IgnoredBuildingTypes` 18/21 an Fundament und Decke gilt auch für Ash-Teile mit Dach-Eltern. Die Liste 7 der Wände gilt auch für alle
   Ash-Treppen. Ash-Teile mit `Fence`-Eltern (Typ 19) ignoriert niemand.

---

## (d) Stützung

| Klasse | Gestützt, wenn … | Grundlage |
|---|---|---|
| Grundklasse (auch Wall, Fence, Stairs, Schrägwände, Tür- und Fensterrahmen) | bei `PlacedOnLandscape`: Stützpunkte (Tag `SupportChecker`) über Landschaft; sonst sitzt das Teil in einem Andockpunkt eines Nachbarn aus `GetSnappedObjects` (`BuildingObjectInSocket`) | Knotenliste und Kommentar |
| Ceiling | ein Halter, der keine Decke ist (Typ ≠ 6/15), oder mindestens drei Decken | Knotenliste, Kommentar |
| Roof | ein Halter, der kein Dach ist (Typ ≠ 18), oder mindestens zwei Dächer | Knotenliste, Kommentar |
| Ramp | Stützpunkte über Landschaft oder Halter mit Andockpunkt | Knotenliste |
| Door / Window | nur `DoorFrameReference` bzw. `WindowFrameReference` gültig | Abzug |

`BuildingObjectInSocket(Teil)` am Halter: Ort des Teils gleich (±1 cm je Achse) einem Andockpunkt des Halters unter dem `SocketName` des
Teils. Zuerst die lebenden Komponenten mit diesem Tag, dann die gespeicherten `SocketTransforms`.

**Antwort auf die Plan-Frage:** Ja, ein Ash-Name stützt genauso wie ein alter. Bedingung: Der Halter führt den Namen in `SnapSettings`
(sonst kein Eintrag in `SocketTransforms`, weil die Komponenten mit Tag `BuildComponent` nach dem Bau weg sind), und das Teil steht
genau auf dem Punkt. Ausnahmen: Dach-Eltern brauchen einen Nicht-Dach-Halter oder zwei Dächer, Decken-Eltern einen Nicht-Decken-Halter oder
drei Decken, Tür- und Fenster-Eltern nur ihren Rahmen. Die Richtung des Aufrufs (Halter prüft das Teil) folgt aus Knotenliste und
Funktion, die Verbindung selbst ist nicht gelesen. Die Prüfung `setzen` in Aufgabe 8 deckt das ab.

---

## (e) Abriss

Ablauf `CompleteRemove(PlayerController, Destruct)`:
1. `RemoveAttachedObjects(Destruct)`. In der Grundklasse leer (gibt falsch zurück). Keine der abgezogenen Klassen überschreibt sie,
   auch Türrahmen und Fensterrahmen nicht.
2. Bei `Destruct`: `CompleteDestruction` → Multicast spawnt `DestructibleClass` an der Lage des Modells, wenn die Klasse gültig ist.
   Bei `None` passiert nichts (Probe (i)).
3. `GetSnappedObjects` sammelt die Nachbarn (Box um die eigenen Grenzen + 5 cm, Objekttyp `ObjectTypeQuery2`).
4. `DestroyActor` sich selbst.
5. Je Nachbar: bei Zerstörung `CheckDestruction` (Pause 0,05–0,25 s, dann bei `ShouldCheckSupport` und fehlender Stütze
   `CompleteRemove(…, true)`); sonst sofort `CheckSupport`, ohne Stütze `CompleteRemove(…, false)`. Die Kette läuft rekursiv weiter.

Wer fällt mit: jeder Nachbar in der Box, der danach keine Stütze mehr hat (Regeln aus (d)). Eine Wand auf der Kante zwischen zwei
Fundamenten bleibt stehen, weil der zweite Halter denselben Punkt hat. Tür und Fenster fallen, weil ihr Rahmen-Verweis ungültig wird,
sofern die Box sie trifft (ihr Modell muss den Objekttyp von `ObjectTypeQuery2` haben; nicht geprüft).

**Rückgabe:** `AshRefundDestruct` läuft nur für das Ziel von `TryDestruct`. Mitgerissene Teile geben **nichts** zurück, beim Abreißen
(`TryRemove`, `CompleteRemove` ohne Zerstörung) ebenso. Wer ein Fundament aufhebt, verliert die Wände darauf, wenn sie sonst nichts hält.
Das betrifft Review-Fokus 4 und 5.

Weitere Fakten: `FinishBuild` hängt jedes neue Teil an die Wurzel seines Ziels (`AttachActorToComponent`, Welt-Lage behalten). Tür und
Fenster hängen an `DoorSocket`/`WindowSocket` (Lage einrasten). Schaden auf 0 ruft `CompleteRemove(None, true)`.

---

## (j) Tür und Fenster

- **Feste Namen in den Rahmen.** `DoorFrame.GetSocketTransform` liefert für den Namen `DoorSocket` die Komponente `DoorSocket`,
  `WindowFrame.GetSocketTransform` für `WindowSocket` die Komponente `WindowSocket`. Andere Namen gehen an die Grundklasse
  (gespeicherte Andockpunkte).
- **Tür:** `CheckSnap` = Ziel-Typ 4. `GetSnapTransform` = `GetSocketTransform(eigener SocketName)` am Ziel (Knotenliste).
  `CheckBuildStatus` = Cast auf `BP_Building_DoorFrame`, dort noch keine Tür; keine Kollisionsprüfung. `CheckAndAttachToTarget` = Cast
  auf `BP_Building_DoorFrame`, Verweise beidseitig, Zustand offen/zu übernehmen, Anhängen an die **Komponente** `DoorSocket` mit
  Einrasten. Öffnen und Schließen stecken im Rahmen (`DoorAxis` 180 → 80 in 0,5 s).
- **Fenster:** `CheckSnap` = Ziel-Typ 5. `GetSnapTransform` = Cast auf `BP_Building_WindowFrame`, dann `GetSocketTransform(eigener
  SocketName)`. `CheckBuildStatus` = noch kein Fenster im Rahmen. `CheckAndAttachToTarget` = Cast auf `BP_Building_WindowFrame`, Anhängen
  an die **Komponente** `WindowSocket` mit Einrasten.
- **Laden:** Beide hängen sich am Ende an `WindowSocket`, egal welcher Name die Vorschau führte. Ein Rahmen nimmt nur ein Fenster.
  **Zwei Läden (L/R) an einer Fensterwand gehen mit `BP_Building_Window` als Eltern nicht.**
  Mit der Grundklasse als Eltern gehen sie: eigener `SocketName` (`AshShutterLSocket`/`R`), Andockpunkte und `SnapSettings` an den
  Fensterwand-Klassen, Stütze und Abriss über die Grundklasse. Die Fertighäuser brauchen Paare an der Bogen-Fensterwand und an der großen
  Fensterwand. An der kleinen Holz-Fensterwand deckt ein Laden die ganze Öffnung.
- **Speichern:** Speichern und Laden über die Rahmen-Verweise (`DoorFrame`/`WindowFrame`) gibt es nur bei Tür und Fenster. Ein Laden mit
  Grundklassen-Eltern wird beim Laden nicht wieder angehängt. Er steht an seiner gespeicherten Lage; der Abriss findet ihn über die Box.

---

## Offen – Probe im Play

Gemeinsamer Kopf für `Tools/spike_hausteile.py` (Muster `check_build_refund.py`, Takt über `register_slate_post_tick_callback`):

```python
import unreal
DT  = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
DTI = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items")
LIB = unreal.get_default_object(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_ItemsLibrary").generated_class())
BC  = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent").generated_class()
WALL = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Modular/BP_Building_Wall").generated_class()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
def pc(w):  return unreal.GameplayStatics.get_player_controller(w, 0)
def bau(w): return pc(w).get_components_by_class(BC)[0]
def modell(a): return a.get_component_by_class(unreal.StaticMeshComponent).static_mesh.get_name()
def zeile(n): return unreal.DataTableRowHandle(data_table=DT, row_name=n)
def am_ort(w, cls, ort):   # Actor-Tags kommen beim Gast nicht an (Plan 10.10.): über Klasse und Ort suchen
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if (a.get_actor_location() - ort).length() < 1.0]
```

Zwei Spieler: `ConfigSettingsToolset.SetSectionProperties("Editor","LevelEditor","PlayIn", {"PlayNumberOfClients": 2, "PlayNetMode":
"PIE_ListenServer"})`, nach dem Lauf zurückstellen (Muster `check_figur_koop.py:131-135`).

**(f) Aufwerten im Koop.** Erwartung laut Graph: `UpdateBuildingVariables` setzt Modell und Korrektur nur unter Authority. Der Server
sieht Stein, der Gast behält Holz (f1). Mit replizierter Mesh-Komponente sieht der Gast Stein (f2).
```python
# vor dem Play
ORT = unreal.Vector(...)   # freier Platz im Raum Bauen
a = eas.spawn_actor_from_class(WALL, ORT, unreal.Rotator(0, 0, 0))
a.set_editor_property("BuildingObjectHandle", zeile("Building_Modular_Wall")); a.set_editor_property("Built", True)
a.tags = [unreal.Name("AshPruefSpike")]
# nur f2: a.get_component_by_class(unreal.StaticMeshComponent).set_is_replicated(True)
# im Play, Server
s = welten()[0]
stein = LIB.call_method("MakeItemByHandle", kwargs=dict(item_handle=unreal.DataTableRowHandle(data_table=DTI, row_name="Component_Stone"),
        amount=4, charges=-1, durability=-1.0, decay=-1.0, world_context=s))
pc(s).call_method("GetInventoryContainer_BPI").call_method("TryAddItem", (stein,))
w = unreal.GameplayStatics.get_all_actors_with_tag(s, unreal.Name("AshPruefSpike"))[0]
ok = bau(s).call_method("TryUpgrade", (w,))
print(ok, w.get_editor_property("BuildingObjectHandle").row_name, modell(w))       # erwartet True, Building_Modular_Stone_Wall, SM_Stone_Wall_001
# 3 s später, Gast
g = am_ort(welten()[1], WALL, ORT)[0]; print(modell(g), g.get_component_by_class(unreal.StaticMeshComponent).get_relative_transform())
```
Aufruf: `bash Tools/run_check.sh "Tools/spike_hausteile.py aufwerten_koop" ASH-SPIKEHAUS`, dann `"… aufwerten_koop_rep"` für f2.

**(g) Vorschau beim Gast.** Erwartung laut Graph: Die Vorschau entsteht nur beim Gast und gehört ihm. Dort gilt `SwitchHasAuthority` als
Authority, also setzt das Konstruktionsskript das Modell der Zeile. Erwartet Stein; dann entfällt Aufgabe 4 Schritt 6.
```python
g = welten()[1]
bau(g).call_method("StartBuildObject", (zeile("Building_Modular_Stone_Wall"),))
v = bau(g).get_editor_property("BuildingObject"); print(v.get_editor_property("Built"), modell(v))   # erwartet False, SM_Stone_Wall_001
bau(g).call_method("CancelBuild")
```
Aufruf: `bash Tools/run_check.sh "Tools/spike_hausteile.py vorschau_gast" ASH-SPIKEHAUS`.

**(h) Bauen per Python.** `FinishBuild` hat vier Eingänge und braucht Stütze (sonst sofort `CompleteRemove`). Darum ein Fundament auf
Landschaft (Tag `IsLandscape`) und daran eine Wand.
```python
s = welten()[0]; b = bau(s)
FUND = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Modular/BP_Building_Foundation").generated_class()
ok1 = b.call_method("FinishBuild", (FUND, zeile("Building_Modular_Foundation"), unreal.Transform(location=ORT), None))
f = am_ort(s, FUND, ORT)[0]
ort_w = ORT + unreal.Vector(0, 150, 235)
ok2 = b.call_method("FinishBuild", (WALL, zeile("Building_Modular_Wall"), unreal.Transform(location=ort_w), f))
w = am_ort(s, WALL, ort_w)
print(ok1, ok2, [x.get_editor_property("Built") for x in w], [x.call_method("GetSaveID_BPI") for x in w])   # nach 1 s noch da?
```
Aufruf: `bash Tools/run_check.sh "Tools/spike_hausteile.py bauen_python" ASH-SPIKEHAUS`.

**(i) Zerstören ohne Trümmer.** Statt die Tabelle im Speicher zu ändern, genügt die Kopie am Actor. `CompleteDestruction` liest
`DestructibleClass` aus `BuildingObjectSettings` des Actors. Erwartung: Wand weg, kein Trümmer-Actor, keine Fehlerzeile.
```python
s = welten()[0]; w = unreal.GameplayStatics.get_all_actors_with_tag(s, unreal.Name("AshPruefSpike"))[0]
cfg = w.get_editor_property("BuildingObjectSettings"); cfg.set_editor_property("DestructibleClass", None)
w.set_editor_property("BuildingObjectSettings", cfg)
print(bau(s).call_method("TryDestruct", (w,)))   # danach: Actor weg, Ash.log seit Start (UTC) ohne "Error"/"Accessed None"
```
Geht `set_editor_property` am Struct nicht (Feldname mit GUID-Anhang), Plan-Weg (Tabelle im Speicher, danach zurück) nehmen.
Aufruf: `bash Tools/run_check.sh "Tools/spike_hausteile.py zerstoeren_ohne_trummer" ASH-SPIKEHAUS`.

**(k) Kiste.** Braucht kein Play.
```python
k = next(x for x in eas.get_all_level_actors() if x.get_actor_label() == "Ash_Test_Kiste_Bauteile")
c = next(x for x in k.get_components_by_class(unreal.ActorComponent) if "Container" in x.get_name())
print(c.get_editor_property("Slots"))   # gegen 131 Bauteile plus Stationen und Möbel der Kiste
```
Aufruf: `"…/python.exe" Tools/ue_remote.py "G:/Game/Tools/spike_hausteile.py kiste" --project Ash`.

**(l) Andock-Einstellungen setzbar.** Ohne Play, Probe-Klasse nie speichern.
```python
f = unreal.BlueprintFactory(); f.set_editor_property("parent_class", WALL)
bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshBuild_Probe", "/Game/Ash/Systems/Building", unreal.Blueprint, f)
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("SocketName", unreal.Name("AshPillarSocket"))
ss = cdo.get_editor_property("SnapSettings")          # dict Name -> STR_SnapSettings
neu = type(ss[unreal.Name("Wall")])()
neu.set_editor_property("SocketName", unreal.Name("AshPillarSocket")); neu.set_editor_property("PrimitiveAmount", 4)
ss[unreal.Name("AshPillars")] = neu; cdo.set_editor_property("SnapSettings", ss)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
cdo = unreal.get_default_object(bp.generated_class())
print(cdo.get_editor_property("SocketName"), list(cdo.get_editor_property("SnapSettings").keys()))   # erwartet AshPillarSocket, 5 Schlüssel
```
Aufruf: `"…/python.exe" Tools/ue_remote.py "G:/Game/Tools/spike_hausteile.py andock_setzbar" --project Ash`.

**(n) Laden.** `BP_GameInstance` ist nicht abgezogen. Probe mit einem Spieler, Muster `check_valley_save.py:105-120`. Erwartung laut
`SaveData_BPI`: Klasse, Lage, Handle, Haltbarkeit und Stockwerk werden gespeichert; ob das Neu-Erzeugen `UpdateBuildingVariables`
auslöst, zeigt erst die Probe.
```python
s = welten()[0]; gi = unreal.GameplayStatics.get_game_instance(s)
SES = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Session").generated_class()
st = unreal.GameplayStatics.create_save_game_object(SES); gi.call_method("SaveLevelData", (st,))
w = am_ort(s, WALL, ort_w)[0]; vorher = (w.get_class().get_name(), w.get_editor_property("BuildingObjectHandle").row_name, modell(w))
w.call_method("CompleteRemove", (None, False))
found, data = st.call_method("GetLevelData", (st.get_editor_property("CurrentLevel"),)); gi.call_method("LoadLevelData", (st, data))
n = am_ort(s, WALL, ort_w)[0]
print(vorher, (n.get_class().get_name(), n.get_editor_property("BuildingObjectHandle").row_name, modell(n),
      n.get_component_by_class(unreal.StaticMeshComponent).get_relative_transform(), n.get_attach_parent_actor()))
```
Mit einer aufgewerteten Wand (nach (f)) zeigt die Probe auch, ob das Stein-Modell nach dem Laden kommt. Aufruf:
`bash Tools/run_check.sh "Tools/spike_hausteile.py laden" ASH-SPIKEHAUS`. Vorher den Graph lesen:
`MSYS_NO_PATHCONV=1 node Tools/archiv-altes-ash/dump_bp_dsl.mjs .superpowers/sdd/2026-10-28-bauteile/graphs/BP_GameInstance.dsl /Game/EasySurvivalRPG/Blueprints/Game/GameInstance/BP_GameInstance`.

---

## Folgen für Aufgabe 4

1. **Raster bleibt 300, nichts skalieren.** Korrekturen und Ash-Andockpunkte wie in den Tabellen von (b). Die alten Andockarten der
   ESRPG-Eltern passen ohne Änderung, weil die Korrektur jedes HF-Modell auf den ESRPG-Drehpunkt legt (Gegenprobe Dach).
2. **Elternklasse behalten:** Fundamente, Decken, Wände, Rahmen, Schrägwände, Balkenrahmen (Wall), Dach und Dach V2, Treppen, Rampen,
   Tür, Bogen-Tür, Einzelfenster (`window`), Geländer, Pfeiler, Kopfband, Randleisten, Dachenden, Treppengeländer (Fence),
   Überstand (Roof). Bei Fence-Kindern `RotateAngle` 0 außer Pfeilern. Beim Überstand `SnapSettings` **ersetzen** (ohne `RoofSocket`),
   damit keine Dächer daran andocken; die geerbten `RoofSocket1/2` umbenennen bzw. ihre Tags leeren.
3. **Auf Base wechseln:** Dachecken (`roofcornerin*`, `roofcornerout*`), `halt=Roof`, Bautyp 18 setzen. Grund: `Roof.CheckSupport`
   bräuchte zwei Dächer als Halter. Fensterläden (`windowl`, `windowr`, `windowlarc`, `windowrarc`), `halt=Window`. Grund: Mit
   Window-Eltern nur ein Teil je Rahmen, festes Anhängen an `WindowSocket`. Beide brauchen eine eigene Baukollision.
4. **SnapSettings der Zielklassen (zusätzlich zu den geerbten Einträgen):** Fundament und Dreieck-Fundament {`AshPillarSocket`,
   `AshBorderSocket`}; Decke und Dreieck-Decke {`AshPillarSocket`}; Pfeiler {`AshPillarSocket`, `AshBraceSocket`}; Wand-Familie und
   Balkenrahmen {`AshRoofOverhangSocket`}; Dach und Dach V2 {`AshRoofEndLSocket`, `AshRoofEndRSocket`, `AshRoofCornerSocket`}; alle
   Treppen {`AshStairsRailingSocket`}; die drei Holz/Stein-Fensterwände {`AshShutterLSocket`, `AshShutterRSocket`}. `PrimitiveAmount`
   ist egal (`UseMeshSockets` aus).
5. **IgnoredBuildingTypes am setzenden Teil** (Vorschlag, Prüfung `setzen`): Pfeiler [3, 4, 5, 17, 20]; Kopfband [3, 4, 5, 6, 15, 17,
   18, 20]; Randleiste [3, 4, 5, 17, 20]; Treppengeländer [3, 4, 5, 6, 15, 17, 20]; Dachende [3, 4, 5, 17, 20]; Überstand [3, 4, 5, 17,
   18, 20]; Dachecken [3, 4, 5, 17, 20]. Den eigenen Typ 19 **nicht** ignorieren, sonst lassen sich zwei Pfeiler in dieselbe Ecke
   setzen. Alte Formen behalten die geerbten Listen. Die Baukollision der Kleinteile klein halten (Kern), Pfeiler etwa z 20…280.
6. **Tür:** In `BP_AshBuild_DoorFrame`/`_DoorFrameArc` `DoorAxis` nach (53, 8, −34) legen, Gier −180 lassen (Zeitleiste 180 → 80).
   `DoorSocket` relativ (0, 0, 0). Tür-Korrektur Gier 90.
7. **Fenster:** geerbten `WindowSocket` der Fensterwand nach (24, 7, 3, −90). Läden laut Tabelle (b); an der kleinen Holz-Fensterwand
   sperren sich L und R über die Baukollision gegenseitig.
8. **Decke:** geerbten `FloorSocket` auf z 3 (Holz-Oberkante). Primitiv liegt 10 höher, Stein 4.
9. **Primitiv-Dachenden V2:** in `MESH` L und R tauschen (`roofendlv2` Prim → `SM_Primitive_RoofEnd_R_V2` und umgekehrt).
10. **Gast-Replikation:** Nachtrag N-Gast (Mesh-Komponente `replicates`) hängt an (f2). Aufgabe 4 Schritt 6 entfällt, wenn (g) Stein
    zeigt (Graph spricht dafür).
11. **Fragen an S7even vor Aufgabe 4** (je eine Runde): (1) Ränder über 5 cm bei Primitiv und Stein: Vorschlag „Überstand bleibt“, weil die
    Fertighäuser es so mischen. (2) Rampen: nur am Hang oder wie Treppen? (3) Dreiecksdächer: eigener Dock oder vorerst sperren?
12. **Für Aufgabe 7/8 merken:** Mitgerissene Teile geben nichts zurück (nur das Ziel von `TryDestruct` über `AshRefundDestruct`).
    `TryPickupBuilding_Server` und `BP_GameInstance` vorher abziehen. Andock-Lagen sind nach dem Hammer-Drehen veraltet.
