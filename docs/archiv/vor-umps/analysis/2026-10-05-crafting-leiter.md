# Crafting-Leiter – der rote Faden (Entwurf 05.10.2026)

Stand: Entwurf zum Abstimmen. Grundlage sind die Entscheidungen in `2026-10-05-brainstorm-crafting.md` und die von S7even
durchgegangene Rezeptliste (Seite „Ash Crafting-Rezepte“, 30 Gruppen, Daten in `crafting-gruppen.json`).
**Gebaut wird zuerst nur Stufe 1** und das Einordnen der vorhandenen Eisen-Rezepte; alles andere ist Plan.

Zeichen: ✔ gibt es schon · ✚ muss neu angelegt werden · ✖ Rohstoff oder Quelle fehlt heute

## Überblick

| Stufe | Name | Stationen | Schlüssel-Material | Berufe, die hier wachsen |
|---|---|---|---|---|
| 1 | Stein und Holz | Hand, Lagerfeuer, Werkbank, Mörser | Stein, Feuerstein, Holz, Faser, Stöcke, Knochen, Lehm | Holz und Bauhandwerk 1–2, Leder und Schneidern 1–2 |
| 2 | Kupfer | Schmelzofen, Amboss ✚, Gerbgestell ✚, Steinmetzbank ✚ | Kupfererz, Kupferklumpen ✚, Kupferbarren ✚, Leder, dickes Leder ✚, Steinquader ✚ | Schmieden 1, Leder 3, Bau 3 |
| 3 | Eisen | Amboss + Löschtrog ✚ (statt eigener Schmiede, 11.10.), Kessel, Mühlstein | Eisenerz, Eisenklumpen ✚, Eisenbarren, Kohle, Wolle, Sand/Glas | Schmieden 2–3, Schneidern 4, Bau 4 |
| 4 | Stahl | Amboss + Blasebalg ✚, Schmelzofen + Esse ✚, Rüstungsbank ✚ | Stahl ✚, gehärtetes Leder ✚, Mörtel ✚ | Schmieden 4–5, Bau 5 |
| 5 | Endstufe (Name offen) | eine besondere Station ✚ | seltenes Material aus gefährlichen Gebieten ✚ | nur Baupläne aus Funden und Quests |

**Werkzeug-Reihenfolge (S7even 11.10.):** Stein → Kupfer → Eisen → Stahl → Endstufe (Name offen). Bronze ist keine eigene Werkzeug-Stufe mehr.

**Metall-Kette (S7even 11.10., Klumpen als Zwischenschritt):** Erz → Schmelzofen → Klumpen → Amboss (bis eine Schmiede da ist) → Barren → Werkzeuge. Gilt für Kupfer und Eisen; Modelle aus dem Artisan Tools Pack (Ore/Lump/Ingot).

Bis Stufe 2 gebaut ist, springt man von Stein direkt zu Eisen. Das ist bekannt und so gewollt (erste Ausbaustufe).

## Werkzeug- und Pfeil-Leiter (S7even 11.10., Brainstorming – gilt vor den Stufen-Abschnitten unten)

**Metall-Kette:** Erz → Schmelzofen → Klumpen → Amboss → Barren. Der Klumpen-Schritt trennt das Erz vom Gestein. **Stahl = Eisen + Kohle:**
2 Eisenklumpen + 2 Holzkohle → Stahlklumpen (Schmelzofen mit Esse) → Amboss → Stahlbarren. Kein eigenes Stahlerz.

**Stationen wachsen wie in Valheim:** keine neue Schmiede je Stufe, sondern **Erweiterungen**, die man an der Werkbank herstellt und
in die Nähe der Station setzt (Umkreis etwa 5 m). Die Schmiede-Ecke wird so sichtbar größer.

| Station | Stufe / was daneben steht | Rezepte |
|---|---|---|
| Schmelzofen | allein | 2 Kupfererz → Kupferklumpen · 2 Eisenerz → Eisenklumpen |
| Schmelzofen | **+ Esse** | 2 Eisenklumpen + 2 Holzkohle → Stahlklumpen |
| Amboss | 1 – allein | 2 Kupferklumpen → Kupferbarren · Kupferwerkzeuge |
| Amboss | 2 – **+ Löschtrog** | 2 Eisenklumpen → Eisenbarren · Eisenwerkzeuge (ziehen von der Werkbank um) · Eisenpfeile |
| Amboss | 3 – **+ Blasebalg** | 2 Stahlklumpen → Stahlbarren · Stahlwerkzeuge · Stahlpfeile |

| Erweiterung | Modell (Vorschlag) | Kosten (Vorschlag) |
|---|---|---|
| Löschtrog | FantasyBundle `SM_Washtub` (Wasser-Zuber) | 10 Holz, 2 Bretter, 2 Kupferbarren |
| Blasebalg | MGE `SM_OldBellows` (oder FantasyInterior `SM_FireBellows_01`) | 10 Holz, 4 Leder, 2 Eisenbarren |
| Esse | MGE `SM_Furnace_Low` + `SM_Furnace_ChimneyAddon` | 25 Stein, 4 Eisenbarren, 10 Holzkohle |

**Schleifstein = eigene kleine Station** (Brushify `S_GrindWheel`, Werkbank: 10 Stein, 5 Holz, 2 Kupferbarren, ab Kupfer): Waffe in der Hand schärfen → **+10 % Schaden für die nächsten 50 Treffer**, danach wieder stumpf. Kostenlos (S7even 11.10.). Erneutes Schärfen setzt auf 50 zurück, stapelt nicht. Schärfbar: Waffen/Werkzeuge mit Klinge oder Spitze (Schwert, Axt, Messer, Speer, Beil) – nicht Bogen, Keule, Hammer.

**Stiele (Werkbank), je Werkzeug-Stufe ein eigenes Holz:** Stein-Werkzeuge brauchen keinen gefertigten Stiel (Stock). Kupfer: **Holzstiel**
(2 Holz) · Eisen: **Eichenstiel** (2 Eichenholz) · Stahl: **Eschenstiel** (2 Eschenholz) · Endstufe: später, seltenes Holz. Modell für
alle: Artisan `WoodenWoodenBranch_Mesh`, Farbe je Holz. **Eschenbaum** (fällbar, gibt Eschenholz) kommt erst im Ressourcen-Kapitel
(Roadmap Schritt H); bis dahin Eschenholz nur in der Testkiste.

**Werkzeuge = Stiel + Barren am Amboss**, je in einfach/gut/meister:

| Werkzeug | Kupfer | Eisen | Stahl |
|---|---|---|---|
| Beil, Spitzhacke, Messer, Hacke | Artisan Copper* | Artisan Iron* | Iron-Modell mit heller, polierter Stahl-Oberfläche |
| Hammer | Artisan CopperRoundedMallet | Artisan IronHammer | wie Eisen, Stahl-Oberfläche |
| Schaufel | – (erst ab Eisen) | Artisan IronShovel | wie Eisen, Stahl-Oberfläche |

Jede Stufe hält mehr aus und arbeitet schneller (Werte zwischen Stein und heutigem Eisen, darüber fortgeführt). Die Hacke hat bis zur
Landwirtschaft noch keine Aufgabe; der Hammer ist der Bau-/Reparaturhammer der Stufe. Stahlklumpen/-barren: Eisen-Modelle mit Stahl-Oberfläche.

**Pfeile = Stock + Spitze, je 5 Stück**

| Pfeil | Rezept | Station | Modell |
|---|---|---|---|
| Holzpfeil (neu, schwächster) | 1 Stock | Werkbank | Primal hunter `Arrow_LOD0` |
| Feuersteinpfeil (vorhanden) | 1 Stock + 1 Feuerstein (bisher Holz + Feuerstein) | Werkbank | wie heute |
| Eisenpfeil | 1 Stock + 1 Eisenbarren | Amboss Stufe 2 | MGE `SM_Arrow` |
| Stahlpfeil | 1 Stock + 1 Stahlbarren | Amboss Stufe 3 | MGE `SM_Arrow`, Stahlspitze |


## Stufe 1 – Stein und Holz (wird gebaut)

**Rohstoffe und Quellen**

| Material | Quelle im Tal | Stand |
|---|---|---|
| Stein, Feuerstein | Felsen, Stein-Vorkommen | ✔ |
| Holz, Eichenholz | Bäume (alle fällbar) | ✔ |
| Faser | Gras, Schilf, Büsche | ✔ |
| Stöcke | Büsche | ✔, bekommt Zweck: Pfeile, Fackel, Strohdach-Gerüst |
| Knochen | Kadaver, Funde | ✔ im Projekt, ✖ im Tal keine Kadaver – Quelle nötig |
| Lehm | Lehmstellen | ✔ (Quelle im Tal prüfen) |
| Fell, Sehnen | Kadaver | ✖ im Tal – Quelle nötig (Jagd oder Funde) |
| Kräuter, Beeren, Moos | Sammelpflanzen | ✔ |

**Was man herstellt**

| Bereich | Gegenstände | Wo | Freischalten |
|---|---|---|---|
| Grundwerkzeug | scharfer Stein, Steinbeil, Steinhacke, Steinschaufel, Holzhammer, Messer, Fackel | Hand | von Anfang an |
| Erste Waffen | Holzkeule, große Keule, Holzspeer, Knochenhammer, Knochen-Stangenwaffe (auf `Ash_Bone` umgestellt) | Hand | von Anfang an |
| Bogen | Bogen, Pfeile | Werkbank | Bogen: Holz 2 oder Fund; Pfeile frei |
| Stationen | Lagerfeuer, Werkbank, Mörser, Truhe, Bett, Tür, einfaches Schloss, Bauplan, Flagge (früher Totem) | Hand | von Anfang an |
| Grundmaterial | Stoff/Leinen (zusammengelegt), Bretter, Stroh ✚ | Hand/Werkbank | von Anfang an |
| Holzbau | Fundament, Wand, Decke, Rahmen, Zaun · Treppe, Schrägen, **Strohdach** | Bauen | Start · Bau 2 |
| Palisaden | Zaun · Palisade, verstärkte Palisade, Tor | Werkbank | Start · Bau 2 |
| Möbel | Tische, Hocker, Regal, Wand-/Standfackel, Töpfe, Puppen | Werkbank | Bau 1–2 |
| Schmuck | 7 Teppiche, 12 Bilder | Werkbank | nur als gefundene Schmuck-Baupläne |
| Kleidung | Seil-Schuhe/-Handschuhe/-Hose, Holzhut · Leinen-Hemd, Leinen-Hose | Hand/Werkbank | Start · Schneidern 2 |
| Tasche | Umhängetasche | Werkbank | Schneidern 2 |
| Wasser | **Leder-Trinkschlauch** ✚ (verliert langsam Wasser) · **Tonkrug** ✚ | Werkbank · Lagerfeuer | Schneidern 1 · von Anfang an |
| Kochen | gebratenes Fleisch, 4 Fische, verbranntes Fleisch | Lagerfeuer | von Anfang an |
| Heilung | Verband, Moos-Verband, Kräutertrank, Brennnesseltrank | Hand/Mörser | von Anfang an |

**Qualität in Stufe 1:** Werkzeuge, Waffen und Kleidung gibt es als einfach und gut. „Gut“ kommt mit der Berufsstufe 2.
Meisterhafte Stücke gibt es in Stufe 1 nur wenige (z. B. Bogen, Messer, Leinen-Hemd) und nur über gefundene Baupläne.

## Stufe 2 – Kupfer (Plan, Umsetzung beauftragt 11.10.; früher „Kupfer und Bronze“)

- **Stationen:** Schmelzofen ✔ (erstes Rezept, das man sich erarbeiten muss), Gerbgestell ✚ (löst das Gerben am Lagerfeuer ab),
  **Steinmetzbank** ✚ (Wunsch 05.10.: eigene Bank für Stein – sie macht aus Stein Steinquader ✚, die der Steinbau verbraucht;
  so braucht der Steinbau keine eigene Sperre).
- **Material:** Kupfererz ✔ (14 Vorkommen, heute ohne Zweck), Kupferklumpen ✚, Kupferbarren ✚ (Artisan CopperOre/Lump/Ingot), Leder ✔ (Quelle Fell fehlt), dickes Leder ✚. Zinn/Bronze entfallen.
- **Schmieden 1:** Kupferbeil, Kupferspitzhacke, Kupfermesser ✚ (Artisan CopperAxe/PickAxe/CarvingKnife; je einfach/gut/meister wie Stein), Nägel und Beschläge ✚. Kupfermeißel und Kupferhämmer (Artisan) später für Steinmetzbank/Schmiede, Kupferhacke mit Landwirtschaft.
- **Leder und Schneidern 3:** Woll-Hemd/-Hose ✔ (Quelle Wolle fehlt), Leder-Hemd/-Hose ✔, Schlafrolle ✔, Lederrüstung ✚ (ersetzt die
  gestrichenen ESRPG-Lederteile), **großer Rucksack aus dickem Leder** (Korrektur 05.10.: besseres Leder statt Eisen).
- **Bau 3:** Steinbau ✔ (15 Bauteile, künftig aus Steinquadern), große Lagertruhe (Beschläge vom Schmied).

## Stufe 3 – Eisen (Rezepte vorhanden, werden jetzt dem Schmieden zugeordnet)

- **Stationen:** heute Werkbank; später eigene Schmiede ✚. Kessel, Mühlstein, Wasserspeicher ✔.
- **Schmelzen:** Eisenerz → Eisenklumpen ✚ (Schmelzofen) → Eisenbarren (Amboss/Schmiede; Artisan IronLump/IronIngot), Schlüssel, Dietrich, Metallschloss ✔; Glas ✔ (✖ Sand fehlt) → **Glasflasche** als dritter Wasserbehälter.
- **Schmieden 2:** Eisenbeil, Eisenhacke, Schaufel, Angel, Gießkanne, leichtes Reparatur-Kit ✔.
- **Schmieden 3:** Schwert, Eisenspeer, Axt, Hammer, Stangenwaffe, grobes Eisenschwert, Säbel (umbenannt), Wurfklinge, Falle ✔;
  Eisenjacke, Eisenhelm ✔ – **es fehlen Hose, Handschuhe, Stiefel** ✚ (Anmerkung 05.10. „Rest fehlt“).
- **Holz 3:** Armbrust, Bolzen ✔. **Bau 4:** verstärkte Tür, Metall-Türschloss ✔.

## Stufe 4 – Stahl (Plan)

Esse mit Blasebalg, Rüstungsbank; Stahl aus Eisen und Kohle; Stahlwaffen, Plattenteile, gehärtetes Leder, Steinbau mit Mörtel.
Alles neu anzulegen.

## Stufe 5 – Endstufe (Plan, Name offen)

Eine einzige besondere Station, seltenes Material aus gefährlichen Gebieten, wenige starke Einzelstücke. Rezepte nur über Funde und
Quests. Hängt an der Lore (Brainstorm-Rückstand).

## Vorerst nicht einsortiert

- **ESRPG-Alchemie** (13 Rezepte, Kessel, Mühlstein, Pressfass) – aus den Listen, bis der Beruf Alchemie gebaut wird.
- **Landwirtschaft** (11 Rezepte) – bleibt unverändert an der Werkbank, wird mit dem Beruf Landwirtschaft geordnet.
- **Forschungstisch und ESRPG-Quests** (8) – Tisch aus der Werkbank; später evtl. die Station zum Lernen gefundener Baupläne.
- **Raus aus den Listen** (51): ESRPG-Stoffkleidung (8), ESRPG-Lederteile mit Eisen/Gold (6), Gold und Zauberhüte (6),
  „passt nicht zur Welt“ (18), großes Reparatur-Kit, Krabbenfleisch (2), Knochen-Armbrust, goldener Degen, Kolben, Seestern-Tor
  und weitere Einzelteile aus den Gruppen. **Schusswaffen und Sprengstoff** (17) bleiben wie heute draußen.

## Lücken, die Stufe 1 sichtbar macht

| Lücke | Folge | Vorschlag |
|---|---|---|
| Keine Kadaver im Tal | kein Fell, keine Sehnen, keine Knochen → Leder, Schlafrolle, Trinkschlauch, Knochenwaffen nicht herstellbar | Jagdbare Tiere oder Fundstellen ins Tal (eigenes Thema: Jagd, Konzept Kap. 15) |
| Wolle ohne Quelle | Woll-Kleidung nicht herstellbar | Schafe oder Händler; bis dahin als Fund |
| Sand fehlt | kein Glas | Sandstellen am Flussufer, sobald das Tal Wasser hat |
| Dach-Modell | Strohdach statt Palmblatt – Aussehen prüfen | Modell aus den Dorf-Packs |
| Trinkschlauch, Tonkrug | neue Gegenstände, brauchen Modell und Bild | Brushify-Krüge für den Tonkrug; Trinkschlauch suchen |
