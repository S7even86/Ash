# Kapitel Ressourcen (Roadmap Schritt H) – Übergabe (16.10.2026)

S7even 16.10.: „Übergib alles zum Thema Ressourcen, Holz, Stein etc. an das Ressourcen-Kapitel, wir machen erstmal weiter mit Werkzeug.“
Hier steht alles, was bis jetzt zu Holz, Stein, Erz und Kadavern gesammelt wurde. **Stand 16.10. abends: Teil Holz (Bäume fällen) ist gebaut**
(§7); Stein/Erz und Kadaver sind noch offen.
Beim Start des Kapitels: erst diese Datei, dann Fragen an S7even einzeln (Ablauf wie Kapitel Werkzeuge).

## 1. Vorgaben von S7even

| Datum | Vorgabe | Quelle |
|---|---|---|
| 04.10. | **Alle Bäume fällbar** – nur ESRPG-Ernte-Foliage (`FT_AshTree_*`) oder Ernte-BPs (`BP_AshTree_*`), keine Deko-Bäume | Memory all-trees-choppable |
| 04.10. | Keine Low-Poly-Optik; Laubwald statt nur Fichte | Memory no-lowpoly-esrpg-visuals |
| 11.10. | Neuer fällbarer **Eschenbaum** → **Eschenholz** für den Stahl-Werkzeugstiel (Kupfer Holz, Eisen Eiche, Stahl Esche); bis dahin nur in der Testkiste | Roadmap Schritt H |
| 15.10. | Beil-Treffer am Baum: **Baum zittert, verliert Blätter, ggf. Material, Kerbe im Stamm** (mit jedem Hieb tiefer) – S7even will hier „alles nochmal etwas anpassen“ | Kapitel Werkzeuge B7 |
| 15.10. | Stein/Erz genauso: **Staubwölkchen, Funken bei Erz**, Risse/Zerfallen | Kapitel Werkzeuge S1 |
| 15.10. | **Kadaver nach dem Häuten** verändert (Fell weg) | Kapitel Werkzeuge M4 |
| 15.10. | **Bessere Messer = mehr/bessere Beute** beim Häuten (Werkzeug-Kapitel baut nur die Animation, Beute-Abstufung hier) | Kapitel Werkzeuge M10 |
| 16.10. | Sichtung Holz + Stein/Erz: Qualität **und** Leistung, später als **Foliage und als BP zum Abbauen** | Auftrag 16.10. |
| 08.10. | Tal wird am Ende neu gebaut – bis dahin Bau/Tests auf der Testkarte `L_AshTests` | Memory tal-am-schluss |

## 2. Was das Werkzeug-Kapitel schon liefert (Schnittstellen)

- Werkzeug-Hiebe treffen über ESRPGs `TraceDealDamage_Server`: Bäume bekommen `GetWoodcuttingDamage`, Steine/Minen `GetMiningDamage`
  (Werte je Werkzeug in `DT_Items`/`ash_weapons.csv`, Qualität ×1,5/×2). Jedes Werkzeug baut auch fremden Rohstoff ab, nur minimal.
- Haken in `BP_AshPlayerCharacter`: **`AshWerkzeugHolz`** (hinter `GetWoodcuttingDamage`) und **`AshWerkzeugErz`** (hinter `GetMiningDamage`)
  laufen je Treffer an einem Rohstoff (Server). Dort hängen heute Kamera-Stoß und Funken – **hier docken Baum zittern, Kerbe, Staub,
  Splitter an** (Ziel-Rohstoff per `AC_AshWerkzeug.ZielVorne`).
- Treffer-Ton spielt ESRPG je Oberfläche (`DT_Items` Sounds `Impact_Wood/Rock`).
- Häuten (Werkzeug Task 7, gebaut): E am `BP_AshCarcass` → `AshHaeutenEingabe` → `AC_AshWerkzeug.HaeutenStarten`; am Ende `HaeutenFertig` → alte
  `HandleTryInteract` füllt die ESRPG-Beuteliste (`InitialLootHandle`) einmal und öffnet das Fenster. Hier anknüpfen für Beute je Messer-Stufe und Kadaver-Aussehen.
- Test-Rohstoffe auf `L_AshTests`: `Ash_Test_Eiche` (2350,0), `Ash_Test_Fichte` (2350,−900), `Ash_Test_Kupfer` (2350,900), Kadaver (1650,0).

## 3. Sichtung (16.10.) – Auswahl durch S7even offen

- Lager-Karten `/Game/Sichtung/L_Sichtung_7_Holz` (114 Modelle) und `L_Sichtung_8_Stein` (168), je Pack eine Reihe, Nummern.
- Übersicht mit Kurzurteilen, Launcher-Liste, Lücken: `docs/archiv/vor-umps/analysis/2026-10-16-ressourcen-sichtung.md`
- Nummern + Nanite/LOD/Dreiecke: `docs/reference/ressourcen-sichtung-karten.md`
- Recherche: `docs/reference/ressourcen-sichtung-fab.md` (Fab/Cosmos), `docs/reference/ressourcen-sichtung-platte.md` (Platten/Lager)
- Bau-Werkzeug: `Tools/lager_ressourcen_karte.py <holz|stein>` + `Tools/archiv-altes-ash/ressourcen_sichtung_packs.json` (Lager geschlossen, ohne Grafik)

**S7even zu tun:** Nummern nennen (gut/weg/Frage); Launcher-Pakete holen (Old Mine, African Slate Quarry, Nordic Coast, Iceland, European
Black Alder, Black Cherry Broken Trunks, Norway Maple, Chopped Wood, Dead Pine) – danach Reihen ergänzen.

## 4. Lücken (Kauf- oder Selbstbau-Entscheidung im Kapitel)

Erzadern im Fels (Kupfer/Eisen/Zinn/Gold), Kristalle, Abbau-Stufen (Bruch-Zustände), Stümpfe passend zur Baumart (Buche, Erle, Hainbuche, Birke),
Baumarten Esche/Linde/Weißtanne, Brennholz-Scheite, Fäll-Zwischenstufen (Kerbe, fallende Krone – nur bei Hyper ❌).

## 5. Offene Fragen für den Kapitel-Start (einzeln stellen)

1. Welche Baumarten ins Spiel (aus den Karten-Nummern)?
2. Fällen: wie fällt der Baum (Krone kippt, Stamm bleibt liegen, in Stücke zerlegen)?
3. Kerbe/Zittern/Blätter: wie stark, ab wie vielen Hieben fällt er?
4. Steine: Abbau in Stufen (groß → mittel → klein) oder ein Brocken verschwindet?
5. Erzadern: Material selbst bauen oder kaufen?
6. Nachwachsen: Bäume/Steine nach welcher Zeit, wo?
7. Foliage oder einzelne BPs – wo welches (Wald vs. einzelne Abbau-Stellen)?

## 6. Entscheidung Baumarten (16.10. nachmittags)

S7even: „ja das bauen wir so“ – **fürs Erste Eiche, Fichte, Buche; Esche später** (fehlt im Besitz, Kauf-Vorschlag Sichtung §7.3).
Je Baumart: stehender Baum in 2–3 Größen (Nanite/LODs + Kollision), artgleicher Stumpf, Setzling; liegender Stamm = gefallener Baum selbst.
Allgemein: Äste als Sammelgut, Holz-Aussehen am Boden, Totholz (abbaubar, gibt Holz).

**Vorschlag Modelle (Nummern der Holz-Karte, Auswahl durch S7even nach dem Ansehen offen):**

| Art | Bäume | Stumpf | Setzling |
|---|---|---|---|
| Eiche (Eichenholz) | MAE 25–30 (21–34 m, 22–34 Tsd. Dreiecke) | 63 TreeStumpB oder Stump Scanned 148/149 | MAE-Setzling aus dem Pack (nicht auf der Karte) bzw. Baum klein skaliert |
| Fichte (Holz) | 31–37, Jungbäume 42–44 | 55 FirTreeStump | 40/41 |
| Buche (Holz) | 6–9 (8–25 m; 8K → 4K begrenzen) | 60 OldStump oder 58 LichenStump | 130/131 (schwer, aber nur einzeln) |

Allgemein: Äste 64–66 (WoodBranch, mit Kollision); Holz am Boden 138–141 (Scheite); Totholz 51/53 (umgestürzte Fichte/Kiefer), 136/137 (Stammstücke).
Nur im Lager (vor Einbau nach Ash holen): Stump Scanned, Black Cherry, Buche-Setzlinge.

**Bestätigt von S7even (16.10.): „Der Modell-Vorschlag passt so.“** Zuordnung mit Ash-Pfaden (alles schon in Ash):

| Art | DefaultMesh (Größen) | CuttedMesh (Stumpf) | SetzlingMesh |
|---|---|---|---|
| Eiche | `/Game/Vendor/MAEOakForest/Meshes/Environments/Trees/SM_Oak_Tree_a…f` (a/e jung-mittel, b/d/f mittel, c groß) | `/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/TreeStumpB/SM_TreeStumpB` | `…/MAEOakForest/Meshes/Environments/Trees/SM_Oak_Sapling_a` |
| Fichte | `/Game/Vendor/MedievalGameEnvironment/ThirdParty/PN_interactiveSpruceForest/Meshes/full/high/spruce_full_01…03` + `…/half…/spruce_half_01…04`; jung `…/small/spruce_small_05…07` | `…/Megascans/3D_Assets/FirTreeStump/SM_FirTreeStump` | `…/small/spruce_small_03` / `_04` |
| Buche | `/Game/Vendor/EuropeanBeech/Geometry/PivotPainter/SM_EuropeanBeech_Forest_05…08_PP` (Texturen auf 4K begrenzen) | `…/Megascans/3D_Assets/OldStump/SM_OldStump` | `…/PivotPainter/SM_EuropeanBeech_Sapling_01_PP` / `_02_PP` |

Äste als Sammelgut: `…/Megascans/3D_Assets/WoodBranchA…C/SM_WoodBranch*`. Eichen-Stumpf = TreeStumpB (Stump Scanned wird damit nicht gebraucht).
Später, wenn ein Bauteil sie braucht: Black-Cherry-Scheite (138–141) und -Stammstücke (136/137) aus dem Lager nach Ash holen.

## 7. Teil Holz gebaut (Bäume fällen, 16.10.)

Vorgabe `docs/archiv/vor-umps/superpowers/specs/2026-10-16-baeume-faellen-design.md`, Bauplan `docs/superpowers/plans/2026-10-16-baeume-faellen.md` (Tasks 0–6).
Gebaut: Kerbe je Hieb (4 Stufen), Zittern, Blätter, Knarzen, Fall vom Spieler weg mit Fallschaden und Umwerfen, Aufschlag mit Staub und
Blätterwolke, Äste als Sammelgut, liegender Stamm in 3 Stücken mit Holz am Boden (besseres Beil = mehr Holz), Stumpf bleibt, Nachwachsen
(Setzling nach 1,5, großer Baum nach 3 Spieltagen, nur ohne Spieler/Bauteil in der Nähe), Verrotten der Reste, Speichern/Laden und Spätbeitritt.
Echte Modelle eingetragen (Tabelle §6, Buchen-Texturen auf 4K). Einstellungen: Anleitung `docs/anleitungen/editor-einstellungen.md` §46;
Handtest für S7even: `docs/archiv/vor-umps/tests/baeume-faellen-handtest.md`; ESRPG-Baum innen: `docs/reference/esrpg-lehren.md`.

**Prüfungen am 16.10. abends (nach dem Modell-Tausch, ein Spieler, leichte Grafik):** `baum_kerbe_bew`, `baum_fall_bew`, `baum_zerlegen_bew`,
`baum_reste_bew`, `baum_nachwachsen_bew`, `baum_speicher_bew`, `werkzeug_fx_bew` – alle bestanden. Die Zwei-Spieler-Prüfungen
(`baum_koop_bew`, `baum_fall_koop_bew`) liefen in Task 5 (bestanden), nach dem Modell-Tausch nicht noch einmal.

**Offen aus Teil Holz:** echter Baumfall-/Aufprall-Ton, Hinfall-Animation (Animations-Kapitel), Kerbe als echtes Loch statt Bild, Buchen-
Foliage-Typen auf die neuen Modelle stellen (Tal-Neubau), eigene Buchen-Beutezeilen, Esche (Kauf), Fichte in halber/kleiner Größe
(weitere Baum-BPs), Totholz, Holz-Aussehen am Boden (Scheite), Befunde aus dem Handtest.

**Offene Frage an S7even (Handtest 5.3):** Reste (Holz/Äste am Boden) verrotten heute nach 1800 s = 30 **echten** Minuten; die Vorgabe sagt
**Entschieden (S7even 16.10. abends): 30 echte Minuten** (so gebaut, `VerrottReste` 1800 s). Wert:
`VerrottReste` in `Tools/archiv-altes-ash/baum_setup.py` (`NACHWACHS_VORGABEN`), dann `werte` + `speichern`.

**Als Nächstes:** Teil **Stein/Erz** (Spitzhacke: Staub, Funken bei Erz, Risse/Zerfallen; Sichtung Stein/Erz §3), danach Teil **Kadaver**
(Fell weg nach dem Häuten, Verrotten).

## 8. Holzgruppen (S7even 16.10. abends, entschieden)

Holz wird nach **Gruppen** benannt, nicht nach Baumart (Eiche und Buche dürfen sich ähneln, weil sie dasselbe Holz geben):

| Gruppe | Bäume | Gegenstand (interne Zeile bleibt) | Wofür |
|---|---|---|---|
| **Weichholz** | Fichte, später Kiefer/Tanne | `Component_Wood` (bisher „Holz“) | Feuer, einfache Bauteile, Kupfer-Stiele |
| **Hartholz** | Eiche, Buche | `Ash_Wood_Oak` (bisher „Eichenholz“) | Eisen-Stiele, stabile Bauteile |
| **Eschenholz** | Esche (später, Kauf offen) | `Ash_Wood_Ash` | Stahl-Stiele |
| **Kirschholz** – Endgame | **Yoshino-Kirsche** (Megaplants, im Lager `Megaplant_Library/Tree_Yoshino_Cherry`) | neu | Endgame; seltener Einzelbaum, kein Wald. Skelett-Modell mit Knochen-Wind → Fällen braucht Unterstützung in `BP_AshTree_Base` oder Umwandlung in ein festes Modell (Wind weg) – beim Einbau klären |

Folge: Buche gibt **Hartholz** (heute noch Weichholz über `Ash_Tree_Spruce_Stueck`) → Beutezeile umstellen. Interne Zeilennamen bleiben, nur die Anzeigenamen ändern sich (Rezepte und Spielstände bleiben gültig).

**S7even 17.10.:** Kirschholz / Yoshino-Kirsche kommt **nach dem Slice** (nicht im Vertical Slice).

## 9. Wiederaufnahme 02.11.

Handtest S7even 02.11. auf `L_AshTests_V2`: Stein wird beim Abbau nicht beschädigt und verschwindet nach dem ersten Abbau nicht. Ursache ohne
Editor eingegrenzt (wahrscheinlich ESRPG-Bauart Kern + Schalenstücke, Schalenstücke seit 04.10. entfernt), Fragen und Bauplan für Teil Stein/Erz
und Kadaver: Entwurf `docs/archiv/vor-umps/superpowers/specs/2026-11-02-ressourcen-stein-erz-design.md`, Plan `docs/archiv/vor-umps/superpowers/plans/2026-11-02-ressourcen-stein-erz.md`.
