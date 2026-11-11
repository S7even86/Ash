# Entwurf: Rohstoffe Stein/Erz und Kadaver (Kapitel 3) – 02.11.2026

Vorbereitung ohne Editor (02.11. nachts, Koordinator-Hilfsagent). Grundlage: Kapitel-Bericht
`docs/archiv/vor-umps/analysis/2026-10-16-kapitel-ressourcen.md`, Vorbild Teil Holz (`docs/archiv/vor-umps/superpowers/specs/2026-10-16-baeume-faellen-design.md`).
Bauplan: `docs/archiv/vor-umps/superpowers/plans/2026-11-02-ressourcen-stein-erz.md`. Die offenen Fragen in §5 stellt der Bau-Chat S7even einzeln.

## 1. Ziel

Stein und Erz sollen sich wie die Bäume nach Arbeit anfühlen: Jeder Hieb hinterlässt sichtbare Spuren (Staub, Risse, bei Erz Funken),
der Fels wird stückweise kleiner und ist am Ende weg, Brocken liegen als Beute am Boden, und die Stelle wächst unbeobachtet nach.
Kadaver verändern sich nach dem Häuten (Fell weg), bessere Messer geben mehr Beute, Reste verrotten. Alles koop- und speicherfest.

Auslöser: Handtest S7even 02.11. auf `L_AshTests_V2`: „Stein wird beim Abbau nicht beschädigt und verschwindet auch nach dem
ersten Abbau nicht.“ (`docs/STAND.md`, Vorgemerkte Einzelpunkte Nr. 7).

## 2. Vorgaben von S7even

| Datum | Vorgabe | Quelle |
|---|---|---|
| 15.10. | Stein/Erz wie beim Holz: **Staubwölkchen, Funken bei Erz, Risse/Zerfallen**; „gleiches Vorgehen wie beim Holz“ | Kapitel Werkzeuge S1, Gedächtnis ressourcen-baum-treffer |
| 15.10. | Beil/Messer am Stein: Funken + Klirren, minimaler Ertrag; Spitzhacke am Baum: dumpfer Ton, minimaler Ertrag (gebaut) | Kapitel Werkzeuge B16, S2, M15 |
| 15.10. | **Kadaver nach dem Häuten verändert** (Fell weg); **bessere Messer = mehr/bessere Beute** | Kapitel Werkzeuge M4, M10 |
| 04.10. | Keine Low-Poly-Optik, keine ESRPG-Splitter beim Abbau | Gedächtnis no-lowpoly-esrpg-visuals, Commit d438f0bb0 |
| 04.10. | Stückweiser Abbau-Fortschritt **selbst auf ESRPG bauen** (`HitMine`/`DestructMineStage`), Hyper Mineable Rocks nicht kaufen; Erzadern-Material zuerst selbst bauen (Option 0) | `docs/archiv/vor-umps/analysis/2026-10-04-kaufempfehlung-abbau-steine.md` |
| 16.10. | Nachwachsen nur unbeobachtet und nicht bebaut, Zeiten in Spieltagen, alle Werte einstellbar; Reste verrotten nach 30 echten Minuten | Bäume-fällen-Entwurf F8/F10, Kapitel-Bericht §7 |
| 16.10. | Sichtung Stein/Erz: Qualität und Leistung, später als Foliage und als BP zum Abbauen; Modell-Auswahl noch offen | Auftrag 16.10., STAND „Wartet auf S7even“ |
| 01.11. | Mehr Rohstoffe auf V2: Stein/Kupfer/Eisen am Hangfuß und auf Feldern, Musterreihe im Rohstoffhof; Modelle vorerst die vorhandenen | `Tools/testkarte_v2/rohstoffe_streuen.py`, STAND 01.11. |

## 3. Lösung

### 3.1 Der Stein-Fehler: was heute auf V2 steht und wo die Kette bricht

**Blueprints auf V2** (`Tools/testkarte_v2/rohstoffe_streuen.py`, `TABELLE` Zeilen 30–33 und `MUSTER`): `BP_AshMine_Stone_01`,
`BP_AshMine_Stone_02`, `BP_AshMine_Copper`, `BP_AshMine_Iron` unter `/Game/Ash/Items/Resources`, alle Kinder von ESRPG
`BP_Mine_Iron` (→ `BP_Mine_Base`). Gesetzt mit Skalierung 0,7–1,4 und 25 cm abgesenkt, gestreut am Hangfuß und auf den Feldern,
dazu die Musterreihe im Rohstoffhof (Schilder „Stein 1“, „Stein 2“, „Eisen“; Kupfer hat dort kein Schild).

**Werkzeuge:** Treffer laufen über ESRPGs `TraceDealDamage_Server` (Box vor der Figur, Reichweite = Attribut `AttackRange` 150 der
Werkzeuge; `docs/reference/esrpg-lehren.md` Z. 128), beim tiefen Hieb über Ashs eigene Marke `AN_AshToolTrace` →
`AshWerkzeugTrace` (`Tools/archiv-altes-ash/add_werkzeug.mjs` Z. 459–467). Der Schaden kommt aus `GetMiningDamage` = Attribut
`EasyRPG.Attributes.Base.MiningDamage` des Gegenstands (`Tools/ash_tables/DT_Items.csv`, Spalte `EquipmentAttributes`):
Steinspitzhacke 15, Kupferspitzhacke 20, Steinbeil 5. Der Ash-Haken `AshWerkzeugErz` (Kamera-Stoß, Funken bei falschem Werkzeug)
gibt den Wert unverändert zurück (`add_werkzeug.mjs` Z. 553–563).

**Lebenspunkte und Beute:** `MaxDurability`/`Durability` 120 am Klassen-Standard (`Tools/archiv-altes-ash/add_stone_mines.py` Z. 24–26,
`Tools/archiv-altes-ash/create_resources.py` Kupfer), `CanRespawn` wahr, `RespawnTime` 900 s. Beute je Stufe `Ash_Mine_Stone_Stage` = Stein 4–7,
Feuerstein 40 % 1–2 (`Tools/ash_tables/DT_LootLists.csv` Zeile 72; Kupfer Zeile 64: Kupfererz 3–6, Stein 4–8, Feuerstein 50 %).

**Hypothesen, geordnet nach Wahrscheinlichkeit:**

1. **Bauart von ESRPG, kein Bruch in der Kette (etwa 70 %).** ESRPGs Fels besteht aus einem **Kern** (`MainStaticMesh`) und **vier
   Schalenstücken** (`StaticMeshStage1–4`), die bei 75/50/25/0 % Haltbarkeit abfallen (`docs/reference/hyper-pakete.md` Z. 321;
   `docs/archiv/vor-umps/analysis/2026-10-04-kaufempfehlung-abbau-steine.md`: „beim Abbauen sieht man keinen stückweisen Fortschritt“). Ash hat am
   04.10. **alle Schalenstücke und Splitter entfernt** (`Tools/archiv-altes-ash/realistic_resources.py` Z. 75–81 `NO_STAGES`; `Tools/archiv-altes-ash/add_stone_mines.py`
   Z. 24–25 `StaticMeshStage1–4 = None`). Folge: Jeder Hieb zieht Haltbarkeit ab (Steinspitzhacke: 8 Hiebe bis Stufe 4, Beute alle
   2 Hiebe), aber **nichts verändert sich sichtbar**, und **der Kern bleibt immer stehen**; nach Stufe 4 ist der Fels „abgebaut“
   (`DestructedStage4`), das Modell bleibt, Nachwachsen nach 900 s stellt nur Haltbarkeit und Stufen zurück. Das ist genau die Meldung
   von S7even. Dass der Schaden ankommt, zeigte die Prüfung vom 04.10. (`Tools/archiv-altes-ash/check_valley_resources.py` `hit_rock`: 3 × `HitMine` 40
   → `DestructedStage4` wahr, Beute erschien).
2. **Treffer kommt an flachen, abgesenkten Brocken nicht an (etwa 20 %).** Befund 16.10. (`add_werkzeug.mjs` Z. 455–457): ESRPGs
   Schlag-Kasten ist 20 cm hoch ab Kapselmitte und trifft flache Steine nur mit Blick steil nach unten; der tiefe Hieb zieht einen
   Strahl ab 50 cm unter der Kapselmitte 10 m nach vorn und 2,5 m nach unten. Die V2-Steine sind 25 cm abgesenkt und bis 0,7 skaliert
   (`rohstoffe_streuen.py` `TABELLE`, Spalte „Absenken“). Erkennbar daran, dass **keine Beute** erscheint und die Haltbarkeit nicht sinkt.
3. **Schaden 0 oder falscher Werkzeugtyp (etwa 5 %).** Die Tabellenwerte sind da (oben). Trüge der Ash-Gegenstands-BP der Spitzhacke
   den Tag `EasyRPG.Items.Tool.Pickaxe` nicht, fehlte nur der Kamera-Stoß (`ArtVon`, `add_werkzeug.mjs` Z. 110–115); ESRPGs Schaden liefe
   trotzdem. Prüfen: `check_weapons.py`/`weapons_7c_werte.py` lesen Holz-/Erzschaden je Hieb.
4. **Nachwachsen sofort oder Laden setzt zurück (etwa 5 %).** `RespawnTime` 900 s, im Level gesetzte Actors haben feste negative
   Speicher-Nummern und werden beim Laden nicht ersetzt (`esrpg-intern.md` Z. 24–25). Unwahrscheinlich.

**Folgerung:** Aufgabe 1 des Plans misst zuerst (Haltbarkeit, `DestructedStage1–4`, Beute je Hieb an einem V2-Stein) und baut dann den
sichtbaren Fortschritt und das Verschwinden nach Stufe 4; der Kern-bleibt-Weg von ESRPG passt nicht zur Vorgabe „Zerfallen“.

### 3.2 Neue Zwischenklasse `BP_AshMine_Base`

Wie `BP_AshTree_Base` beim Holz: Kind von ESRPG `BP_Mine_Base`, alle `BP_AshMine_*` werden darauf umgehängt, ESRPG-Ordner bleibt
unverändert. Sie überschreibt:

| ESRPG | Ash | Verhalten |
|---|---|---|
| `HitMine` | Treffer-Effekte (Multicast) | Staubwölkchen am Trefferpunkt, leichtes Zittern, Riss-Decal wie die Baum-Kerbe (Stufen 1–3), bei Erz zusätzlich Funken; Ton bleibt ESRPG (`Impact_Rock`) |
| `DestructMineStage` | Fels wird kleiner | Stufe 1–3: Modell je Stufe (groß → mittel → klein, oder derselbe Fels skaliert, bis Modelle gewählt sind), Brocken fallen als Beute auf den Boden (`SpawnLootItems_BPI`, Beute je Stufe bleibt) |
| Stufe 4 | Fels weg | Kern und Kollision aus, kleiner Schutt-Rest am Boden (verrottet wie Holzreste nach 30 echten Minuten) oder nichts (Frage 2) |
| `CheckRespawn`/`RespawnMine` | Nachwachsen | Zeit in Spieltagen (`RespawnTage`, Vorgabe 3 wie beim Baum, Tageslänge aus `BP_AshWeatherManager`), nur ohne Spieler und Bauteil in der Nähe (Umkreis wie beim Baum 500 cm) |
| `SaveData_BPI`/`LoadData_BPI` | Speichern | ESRPG speichert Minen (`esrpg-v4-doku.md` Z. 1375); Stufe, Haltbarkeit und Rest-Zeit so wie beim Baum prüfen und ergänzen; Spätbeitritt sieht die richtige Stufe (RepNotify) |

Haltbarkeit und Stufen-Beute skalieren mit (Hinweis hyper-pakete.md §7: sonst mehrere Stufen je Schlag oder doppelte Beute).
Alle Zahlen als Variablen an `BP_AshMine_Base` (Kategorie `Ash|Stein`), Standardwerte im Plan; Abstimmung im Kapitel „Schaden“.

### 3.3 Erz

- Arten heute: Kupfer (`BP_AshMine_Copper`, Beute `Ash_Ore_Copper`) und Eisen (`BP_AshMine_Iron`, ESRPG-Beute). Kohle liegt als
  Gegenstand vor (`Tools/rohstoffe/spec_ash_Kohle.json`), ein Kohle-Fels fehlt. Zinn/Gold: nicht im Slice vorgesehen (Frage 3).
- Aussehen: Heute nur Tönung (`MI_Ash_Fels_Kupfer`, `MI_Ash_Fels_Eisen`, `realistic_resources.py`). Empfehlung 04.10.: eigenes
  Adern-Material (Maske mit Metall-Glanz) auf die vorhandenen Felsen, Kauf nur bei Bedarf (Frage 4).
- Funken bei Erz je Hieb mit dem richtigen Werkzeug (heute nur bei falschem Werkzeug, `WzFunken`, `P_Sparks_E`).

### 3.4 Kadaver

- Häuten ist gebaut (E am `BP_AshCarcass_*`, `AC_AshWerkzeug.HaeutenStarten`, Beute am Ende über `InitialLootHandle`).
- Neu: nach dem Häuten **Fell weg** (Modell- oder Materialtausch am Kadaver, repliziert), **Beute je Messer-Stufe** (Stein/Kupfer/Eisen/Stahl:
  Faktor oder zusätzliche Zeile wie „besseres Beil = mehr Holz“), **Verrotten** des gehäuteten Kadavers (Frage 5).
- Kadaver-Klassen liegen unter `/Game/Ash/Items/Animals` (35 Bodentiere, Tier-Bericht 30.10.); die Änderung gehört an die gemeinsame
  Basisklasse, nicht an jedes Tier.

### 3.5 Foliage-Variante

ESRPG kennt Minen als Instanzen (Tutorial „How to create mine instance“, `BP_InstancedComponent_Base`-Kind wie bei den Bäumen,
`esrpg-v4-doku.md` Z. 1161–1175). Für die Testkarte reichen einzelne Blueprints (wie `rohstoffe_streuen.py`, rund 90 Felsen). Die
Foliage-Variante (`FT_AshMine_*` + `BP_AshInstanced_Mine_*`, Tausch beim Treffer) kommt mit dem Tal-Neubau; im Kapitel nur vorbereiten,
wenn Aufgabe 1–4 fertig sind und Zeit bleibt.

### 3.6 Testkarte V2 und Handtest

Regel „Testkarte mitziehen“: Musterreihe im Rohstoffhof (x 56, y 82, Waldstück) bekommt ein Schild für Kupfer und je Stufe einen
Prüfpunkt; die gestreuten Steine laufen über `rohstoffe_streuen.py` neu, sobald Modelle je Stufe feststehen. Handtest-Seite Rohstoffe
Testkarte (https://claude.ai/artifact/GiMdXojZx4s5usBCpMYFSH, Sammlung `handtest`, heute ohne Urteile) wird um die Punkte Stein-Stufen,
Verschwinden, Erz-Funken, Nachwachsen, Kadaver erweitert, mit Urteils-Knöpfen.

## 4. Was nicht dazugehört

- Kauf und Auswahl neuer Stein-/Erz-Modelle (Sichtung bleibt „Wartet auf S7even“); gebaut wird mit den vorhandenen Modellen, Stufen-Modelle
  aus dem Bestand (MAE-Felsen Nr. 15–31, Ship-Felsen Staffel groß/mittel/klein Nr. 32–61 der Sichtungskarte 8).
- Hyper Mineable Rocks oder andere Abbau-Systeme (Koop-Probleme, Entscheidung 04.10.).
- Ernte-Animationen Axt/Spitzhacke (Kapitel 5), Werkzeuge Teil 2 (Kapitel 4), Abstimmung der Hiebzahlen (Kapitel „Schaden“).
- Foliage-Einbau ins Tal (Tal-Neubau am Schluss), Kirschholz/Esche (Holz-Reste), Haken `AshWerkzeugErz`/`AshWerkzeugHolz` im Spieler.
- Tier-Verhalten und Tier-Animationen (Tier-Kapitel); am Kadaver nur Aussehen, Beute und Verrotten.

## 5. Offene Fragen (einzeln stellen, höchstens eine je Runde)

1. **Wie baut sich ein Stein ab?** a) In vier Stufen sichtbar kleiner, am Ende weg (Vorschlag, wie „Zerfallen“ 15.10.); b) Ein Brocken
   bleibt gleich und verschwindet nach der letzten Stufe ganz; c) ESRPG-Art: Kern bleibt, nur Schalenstücke fallen ab.
2. **Was bleibt nach dem letzten Hieb?** a) Kleiner Schutt-Rest, verrottet nach 30 echten Minuten, Fels wächst unbeobachtet nach 3 Spieltagen
   nach (Vorschlag); b) Nichts, Stelle leer, Nachwachsen gleich; c) Fels bleibt als Kern stehen (dann ist Hypothese 1 kein Fehler).
3. **Erzarten im Slice?** a) Kupfer und Eisen (vorhanden); b) Dazu Kohle als eigener Fels; c) Dazu Zinn oder Gold (neue Beute, Schmelzofen).
4. **Erz-Aussehen?** a) Eigenes Adern-Material auf die vorhandenen Felsen (0 €, etwa ein Tag); b) Everflame Mineable Rocks kaufen, nur Material
   und Felsen nutzen; c) Tönung wie heute lassen, Aussehen später mit der Modell-Auswahl.
5. **Kadaver nach dem Häuten?** a) Fell weg, Kadaver bleibt und verrottet nach 30 echten Minuten (Vorschlag); b) Kadaver verschwindet sofort
   nach dem Häuten; c) Fell weg, danach zweites Zerlegen mit dem Beil (Fleisch, Knochen) – mehr Arbeit, eigener Ablauf.

## Nachtrag 02.11. abends: Erz-Aussehen
S7even: Hyper Mineable Rocks v2 (F:/UnrealAssets/Templates/Hyper) fürs Erste, nur die Modelle, keine Hyper-Logik. Paket ist für UE 5.1, Übernahme nach 5.8 beim Bau prüfen. Herkunft in docs/reference/lager-lizenzen.md eintragen.
