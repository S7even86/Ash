# Charakter-Erstellung Teil 2: Haut-Auflagen (Entwurf, 26.10.2026)

Aufbau auf Teil 1 ([Entwurf](2026-10-25-charakter-erstellung-design.md), [Plan](../../../../superpowers/plans/2026-10-25-charakter-erstellung-teil1.md)). Stand Teil 1: vier Köpfe, Frisuren, Bärte, Brauen, Hautton, Haar-, Bart- und Augenfarbe, Fenster, Figur-Datei, Übergabe über ESRPGs vier Zahlen.

## Ziel
Der Spieler kann vor Spielbeginn zusätzlich Narben, Tätowierungen, Sommersprossen, eine Alters-Stufe und Schmutz oder Wettergerbung wählen. Alles zur Laufzeit, kombinierbar, für alle Köpfe, ohne neue Bakes.

## Vorgaben von S7even
- Fragerunde 25.10.: Narben, Tätowierungen, Sommersprossen oder Muttermale, Alter als Stufe (Falten, ergraute Haare), Schmutz oder Wettergerbung. Keine Regler, Stufen reichen.
- 26.10.: Weg A (eigene Overlay-Schicht im Hautmaterial). Varianten im Creator backen ist raus: Narben und Tätowierungen kann der Creator nicht, jede Kombination wäre ein eigener Bake je Kopf.
- Fenster im Look der übrigen Oberfläche, Feintuning später.

## Was feststeht (gemessen 26.10.)
- Epics gebackenes Gesichtsmaterial `M_skin_unified_baked` hat zur Laufzeit keine Schminke-, Sommersprossen- oder Masken-Parameter. Nur die globalen Farb-Multiplikatoren (Hautton) und „Micro Skin Details“.
- Der Körper hat schon unsere Kopie `M_AshSkinBaked` (Kleidungs-Kapitel, Masken `AshMask_*`). Das Muster „Kopie des Epic-Materials mit eigener Schicht“ ist erprobt.
- Epics Plugin bringt Masken im Gesichts-UV mit, die wir nutzen dürfen: `T_Freckles_001–003` (Sommersprossen), `T_region_face_A–H` (Gesichtsregionen: Stirn, Wangen, Hals …), `T_region_noises`, Schminke-Masken (`BlushMakeup`, `EyeMakeup`, `LipsMakeup`). Die animierten Falten-Normalmaps `T_Face_Normal_Animated_WM1–3` liegen in jedem Kopf-Bake.
- ESRPG überträgt genau vier Zahlen (`HairTypeIndex`, `HairColorIndex`, `PantsColorIndex`, `SkinColorIndex`), jede gegen eine Liste geprüft (bei uns 800 Einträge). Teil 1 belegt sie mit zwei Feldern je Zahl (Index·100 + Index).

## Lösung

### 1. Material: `M_AshFaceBaked` mit Ash-Schicht
Kopie von `M_skin_unified_baked` nach `/Game/Ash/Characters/Player/Figur/Material/` (wie beim Körper). Hinter dem gebackenen Zweig eine Schicht mit Parametern (alle mit Standard = aus, damit die Standardfigur unverändert bleibt):

| Auflage | Maske (Textur-Parameter) | Wirkung | Stufen |
|---|---|---|---|
| Sommersprossen | `AshFreckles` (Epics T_Freckles) | Basecolor abdunkeln (Hautton · 0,6), Stärke `AshFrecklesStrength` | Keine · Leicht · Stark |
| Tätowierung | `AshTattoo` (RGBA, A = Deckung) | Farbe `AshTattooColor` (Blauschwarz) einmischen | Keine · 2–3 Motive (Stirn-Band, Wangen-Linien, Hals-Rune) |
| Narben | `AshScar` (R = Farbe, G = Normal-Störung) | heller/rötlicher Hautton, Rauheit hoch, Normal über Micro-Details-Stärke | Keine · Braue · Wange · Lippe |
| Schmutz | `AshDirt` (Regionen × `T_region_noises`) | dunkelbraune Multiplikation, Rauheit hoch, Stärke `AshDirtStrength` | Sauber · Leicht · Stark |
| Alter | kein eigenes Bild | Falten: `T_Face_Normal_Animated_WM1–3` fest mit `AshAgeWrinkles` eingeblendet; Haut leicht entsättigt und dunkler unter den Augen (Regionsmaske) | Jung · Mittel · Reif · Alt |

Alter wirkt zusätzlich auf das Haar: Haar-, Bart- und Brauen-Melanin werden mit der Stufe Richtung Grau gezogen (`hairMelanin · (1 − Stufe · 0,3)`), ab „Alt“ zusätzlich `WhiteMelaninVariation`.

Der Körper (`M_AshSkinBaked`) bekommt nur die Schmutz-Schicht (gleiche Parameter), damit Gesicht und Körper zusammen verschmutzen. Tätowierungen am Körper sind nicht Teil 2.

### 2. Masken-Bilder
- Sommersprossen: Epics `T_Freckles_001` (leicht) und `T_Freckles_003` (stark) direkt.
- Schmutz: eine Maske, erzeugt per Skript (PIL) aus `T_region_face_*` (Stirn, Wangen, Kinn, Hals) mal `T_region_noises`, abgelegt als `T_AshDirt_Face` und `T_AshDirt_Body`.
- Narben und Tätowierungen: je zwei bis drei einfache Motive, per Skript ins Gesichts-UV gezeichnet (Lage über die Regionsmasken), `T_AshScar_<Name>`, `T_AshTattoo_<Name>`. Fab-Vorlagen können später dieselben Parameter bedienen.
- Ablage: `/Game/Ash/Characters/Player/Figur/Masken/` (Freigabe von S7even nötig, wie bisher je Ordner).

### 3. Daten und Bauteil
- `ash_figur_teile.csv` bekommt die Arten `Narbe`, `Taetowierung`, `Sommersprossen`, `Alter`, `Schmutz`; Spalte `asset` = Maske (leer bei „Keine“ und bei Alter), eine neue Spalte `staerke` (0–1) für die Stufe. `apply_figur.py` füllt wie bisher die Listen und neue `…Zeilen`-Listen.
- `AC_AshFigur.Anwenden` setzt nach Kopf und Hautton die Masken und Stärken (`SetTextureParameterValueOnMaterials`, `SetScalarParameterValueOnMaterials` auf Gesicht und Körper) und zieht das Haar-Melanin nach der Alters-Stufe. Die Felder 8–12 der Wahl (`Narbe, Taetowierung, Sommersprossen, Alter, Schmutz`) sind in `FELDER` schon vorgesehen.
- Fenster: fünf weitere Zeilen unter Augen (gleicher Bau wie die acht Zeilen, Pfeile am Wert), Zufall würfelt sie mit, Figur-Datei speichert 13 Felder.

### 4. Übergabe ins Spiel (offene Entscheidung, siehe unten)
Zwei Wege, der erste ist der saubere:
- **Eigenes Server-Ereignis**: Der Client schickt seine 13-teilige Wahl nach dem Beitritt per `Server_SetFigur(Wahl)` an den Server; der setzt `AC_AshFigur.Wahl` (repliziert, `OnRep_Wahl` wendet an), Figur-Datei bleibt die Quelle. Haken: Die Blueprint-DSL konnte am 26.10. keine Ereignisse mit typisierten Parametern anlegen. Das Ereignis muss einmal von Hand im Editor angelegt werden (zwei Minuten, Anleitung folgt) oder über ein anderes Werkzeug. Damit entfällt die Packung in ESRPGs Zahlen ganz; Teil 1 bliebe als Fallback.
- **Packung in ESRPGs vier Zahlen** (Fallback): drei Felder je Zahl zur Basis 20 (Index + Index·20 + Index·400, Höchstwert 7999) und ESRPG-Listen auf 8000 Einträge. Reicht für 12 Felder mit je bis zu 20 Einträgen. Hässlich, aber ohne Handarbeit.

### 5. Prüfungen
- `check_figur.py teile` prüft je Auflage, dass die Masken-Parameter am Gesicht (und Schmutz am Körper) gesetzt sind.
- Bildbogen im Play je Auflage und Stufe (wie der Farbbogen), vor dem Handtest.
- Figur-Datei und Übergabe wie Teil 1 (`datei`, `respawn`, Fenster-Prüfung).

## Was nicht dazugehört
- Regler statt Stufen, Muttermale einzeln setzen, Tätowierungen am Körper, Fab-Motive (später über dieselben Parameter), Frau (eigener Abend), Barbier im Spiel.

## Offene Fragen an S7even
1. Übergabe: Server-Ereignis von Hand anlegen (sauber, zwei Minuten im Editor) oder Packung in ESRPGs Zahlen (ohne Handarbeit, Listen auf 8000)?
2. Ordner `/Game/Ash/Characters/Player/Figur/Masken/` und `…/Figur/Material/` anlegen?
3. Motive für Narben und Tätowierungen: erst einfache Skript-Motive (Striche, Linien, Rune) und später Fab, oder gleich ein Fab-Paket suchen?
