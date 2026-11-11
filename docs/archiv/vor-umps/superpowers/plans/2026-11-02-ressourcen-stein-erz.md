# Bauplan: Rohstoffe Stein/Erz und Kadaver (Kapitel 3) – 02.11.2026

Entwurf: `docs/archiv/vor-umps/superpowers/specs/2026-11-02-ressourcen-stein-erz-design.md`. Vorbild: `docs/superpowers/plans/2026-10-16-baeume-faellen.md`
(Zwischenklasse, Werte-Skript, Prüfteile, Handtest). Vorbereitet ohne Editor; der Bau-Chat beginnt mit Aufgabe 1.

Markierungen: **Hand S7even** = S7even muss selbst im Editor oder im Spiel prüfen; **Ja S7even** = braucht vorher eine Antwort oder Freigabe.
Zeiten sind Editor-Zeit des Bau-Chats ohne Wartezeiten.

## Ziel

Stein- und Erz-Felsen zeigen jeden Hieb (Staub, Risse, Funken bei Erz), werden in Stufen kleiner, sind am Ende weg, lassen Brocken als
Beute fallen und wachsen unbeobachtet nach; Kadaver verlieren nach dem Häuten das Fell, bessere Messer geben mehr Beute, Reste verrotten.
Koop- und speicherfest, Testkarte V2 und Handtest-Seite laufen mit.

## Voraussetzungen

- Editor frei (kein Play, kein anderer Bau-Chat im Editor), englische Editor-Oberfläche für die Blueprint-DSL.
- Muster lesen: `Tools/archiv-altes-ash/add_baum.mjs`, `Tools/archiv-altes-ash/baum_setup.py` (Teile `lesen`, `werte`, `speichern`), `Tools/archiv-altes-ash/check_gasp_bewegung.py`
  (Teile `baum_mess_bew`, `werkzeug_fx_bew`), `docs/reference/esrpg-lehren.md` (Aufbau des Nachschlagewerks).
- ESRPG-Fragen zuerst in `docs/reference/esrpg-lehren.md` (Minen Z. 321–322, 1375, 2122) und `esrpg-intern.md` (Z. 24–25, 128, 144).
- Nicht anfassen: `BP_AshPlayerCharacter` (Haken `AshWerkzeugErz` bleibt), ESRPG-Ordner, `AC_AshWerkzeug` (nur lesen).
- Ordner für Neues (vor Aufgabe 1 bestätigen, **Ja S7even**): `BP_AshMine_Base` in `/Game/Ash/Items/Resources/`, Effekte/Decals in
  `/Game/Ash/Items/Resources/Stein/`.
- Commits nur eigene Dateien, kein Push, kein `git stash`, vor jedem Skript Play prüfen.

## Aufgaben

### Aufgabe 1: Stein-Fehler messen und beheben (1,5–2,5 h, Hand S7even am Ende)

Schritte:
1. Per MCP nur lesen (`read_graph_dsl`): `BP_Mine_Base` Graphen `HitMine`, `DestructMineStage`, `OnRep_DestructedStage1–4`,
   `CheckRespawn`, `RespawnMine`, `SaveData_BPI`, `LoadData_BPI`, `UpdateMineMesh` (Namen prüfen) → neues Nachschlagewerk
   `docs/reference/esrpg-mine.md` (Gliederung wie `esrpg-baum.md`: Variablen, Funktionen, Autorität, Speichern, Folgerungen).
2. Neues Skript `Tools/stein_setup.py` (Muster `baum_setup.py`), Teil `lesen`: Klassen-Standardwerte von `BP_Mine_Base`,
   `BP_AshMine_Stone_01/02`, `BP_AshMine_Copper`, `BP_AshMine_Iron` (`MaxDurability`, `Durability`, `StaticMeshStage1–4`,
   `MainStaticMesh`, `CanRespawn`, `RespawnTime`, `DestructStageLootHandle`) und der V2-Steine in der Musterreihe
   (Ordner `V2/Neu/Rohstoffe/Hof`) ausgeben.
3. Prüfteil `stein_mess_bew` in `check_gasp_bewegung.py` (Muster `baum_mess_bew`): Steinspitzhacke (`Tool_StonePickaxe`) ausrüsten,
   vor den V2-Stein „Stein 1“ im Rohstoffhof stellen (`wz_vor`), 10 Hiebe, je Hieb loggen: `Durability`, `DestructedStage1–4`,
   neue Beute-Actors im Umkreis 4 m, Stein-Gegenstände im Inventar. Zusätzlich dieselbe Reihe einmal mit tiefem Hieb (Blick nach unten).
4. Lauf `Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py stein_mess_bew" ASH-GASPCHECK` (Bildschirm an, ein Spieler). Ergebnis
   gegen die vier Hypothesen des Entwurfs §3.1 halten:
   - Haltbarkeit sinkt, Beute kommt, Modell bleibt → Hypothese 1 (Bauart): weiter mit Schritt 5.
   - Haltbarkeit bleibt 120, keine Beute → Hypothese 2 (Treffer): `AshWerkzeugTrace`-Strahl und ESRPG-Kasten gegen den abgesenkten
     Stein messen (Trefferpunkt loggen), Strahl-Höhe oder Absenken (`rohstoffe_streuen.py`, Spalte „Absenken“) anpassen, Schritt 4 wiederholen.
   - Haltbarkeit sinkt um 0 → Hypothese 3: `MiningDamage` im Gegenstands-BP/`DT_Items` prüfen.
5. Sofortmaßnahme in `Tools/add_stein.mjs` (Muster `add_baum.mjs`), Schritt `basis`: Zwischenklasse `BP_AshMine_Base` (Kind von
   `BP_Mine_Base`) anlegen, die vier `BP_AshMine_*` per `stein_setup.py basis` umhängen (Muster `baum_setup.py teil_basis`).
   Überschreiben: `DestructMineStage` → Stufe 1–3 skaliert den Kern (Variablen `StufenSkala` Vorgabe 0,85 / 0,7 / 0,5, `Ash|Stein`),
   Stufe 4 blendet Kern und Kollision aus; `RespawnMine` stellt Skala, Sichtbarkeit und Kollision zurück. Alles über die
   replizierten Stufen-Bools (`OnRep`), damit Gast und Spätbeitritt dasselbe sehen. Noch keine Modelle je Stufe (Aufgabe 2).
6. `stein_setup.py werte` + `speichern` (genau die eigenen Assets), DSL-Änderungen speichern.

Prüfung: `stein_mess_bew` erneut: nach 8 Hieben `DestructedStage4` wahr, Kern unsichtbar, Beute 4 × erschienen; nach dem Lauf
`check_valley_resources.py`-Logik auf V2 übertragen (`hit_rock`: 3 × `HitMine` 40). Koop-Kurzprüfung: Gast sieht Stufe und Verschwinden
(zwei Spieler, ein Lauf). **Hand S7even:** Handtest-Seite Punkt „Stein-Stufen“ und „Stein weg“ (Aufgabe 6 legt sie an; bis dahin Play).

Commit: `Tools/stein_setup.py`, `Tools/add_stein.mjs`, `Tools/archiv-altes-ash/check_gasp_bewegung.py`, `docs/reference/esrpg-mine.md`,
`BP_AshMine_Base.uasset`, die vier `BP_AshMine_*.uasset` (vorher `git status`, fremde Binärdateien nicht mitnehmen).

### Aufgabe 2: Stufen-Modelle und Erz-Aussehen (3–4 h, Ja S7even: Fragen 1–4 des Entwurfs)

Schritte:
1. Antworten zu Frage 1 (Stufen), 2 (Rest), 3 (Erzarten), 4 (Erz-Aussehen) in den Entwurf eintragen.
2. Modelle je Stufe aus dem Bestand wählen (Sichtungskarte 8: MAE-Felsen 15–31 mit eigener Kollision, Ship-Felsen 32–61 groß/mittel/klein;
   Werte in `docs/reference/ressourcen-sichtung-karten.md`); Tabelle `MODELLE` in `stein_setup.py` (Muster `baum_setup.py` Task 6):
   je `BP_AshMine_*` → Modell Stufe 0–3, Schutt-Rest. Modelle, die nur im Lager liegen, vorher nach Ash holen (Ja S7even, Lizenz in
   `docs/reference/lager-lizenzen.md`).
3. Erz: Adern-Material (`MI_Ash_Erz_Kupfer`, `MI_Ash_Erz_Eisen`, Maske + Metall-Glanz, Kind des Fels-Materials wie `realistic_resources.py`
   `mi_child`) oder gekauftes Material laut Antwort 4; bei Antwort 3b/3c neue `BP_AshMine_Kohle` usw. mit Beutezeilen in
   `Tools/ash_tables/ash_loot_slice.csv` + `apply_loot.py`.
4. Haltbarkeit und Beute je Art und Größe als Variablen (`Leben` je Modell-Größe wie beim Baum: Steinspitzhacke klein ≈ 4, groß ≈ 10 Hiebe;
   Kupfer/Eisen etwas mehr), `stein_setup.py werte`.

Prüfung: `stein_mess_bew` je Art (Stein, Kupfer, Eisen): Modelle wechseln je Stufe, Beute je Stufe passt zur Tabelle, keine Low-Poly-Splitter;
Nahbild je Art im Editor (ein Kontrollbild je Art, nicht mehr).

Commit: `Tools/stein_setup.py`, Materialien/Modelle unter `/Game/Ash/Items/Resources/Stein/`, Beute-CSV, Entwurf mit Antworten.

### Aufgabe 3: Treffer-Effekte (2–3 h)

Schritte:
1. `add_stein.mjs` Schritt `treffer`: `HitMine`-Override in `BP_AshMine_Base` → Multicast-Ereignis `SteinHiebFx` (anlegen mit
   `Tools/ash_rpc.mjs SteinHiebFx --multicast`, DSL kann das Kennzeichen nicht setzen): Staubwölkchen (Niagara/Partikel aus dem
   Bestand, Kopie unter `Stein/`), kurzes Zittern (Timeline wie beim Baum, kleiner), Riss-Decal am Trefferpunkt (Material-Kopie der
   Baum-Kerbe, Stufen 1–3), bei Erz zusätzlich Funken (`P_Sparks_E` wie `WzFunken`, Bool `IstErz` je Klasse).
2. Werte in `stein_setup.py werte`: `StaubGroesse`, `ZitternStaerke`, `RissStufen`, `FunkenBeiErz`.
3. Ton bleibt ESRPG (`Impact_Rock`); Aufschlag-Ton bei Stufenwechsel (Fels bröckelt) als Kopie eines Stein-Tons aus dem Bestand.

Prüfung: Prüfteil `stein_fx_bew` (Muster `werkzeug_fx_bew`): je Hieb genau ein Effekt auf Gastgeber und Gast; Beil am Stein gibt weiter
nur Funken + Klirren über `AshWerkzeugErz` (nicht doppelt). Ein Spieler-Lauf, ein Zwei-Spieler-Lauf.

Commit: `Tools/add_stein.mjs`, `Tools/stein_setup.py`, Effekt-Kopien unter `Stein/`, `BP_AshMine_Base.uasset`.

### Aufgabe 4: Nachwachsen in Spieltagen, Speichern, Koop (2–3 h)

Schritte:
1. `add_stein.mjs` Schritt `nachwachsen`: `CheckRespawn`/`RespawnMine` wie beim Baum – `RespawnTage` (Vorgabe 3) × Tageslänge von
   `BP_AshWeatherManager`, nur ohne Spieler im Umkreis (Wert `SpielerAbstand`, Vorgabe wie Baum) und ohne Bauteil (ESRPG-Prüfung 500 cm
   bleibt); Schutt-Rest verrottet nach `VerrottReste` 1800 s (laut Antwort 2).
2. Schritt `speicher`: Stufe, Haltbarkeit, Rest-Zeit und Schutt-Zustand speichern; prüfen, ob ESRPGs Minen-Speicherstruktur reicht
   (`esrpg-mine.md`), sonst Zusatzfelder als Text im Actor-Datensatz (`GetFormattedVariables_BPI`, wie beim Baum `FullyDestructed`).
3. Spätbeitritt: Gast, der nach dem Abbau beitritt, sieht Stufe/Rest richtig (`OnRep` deckt das ab, prüfen).

Prüfung: Prüfteile `stein_nachwachsen_bew` (Zeit vorspulen über die Tageslänge, Spieler weg teleportieren), `stein_speicher_bew`
(abbauen, speichern, laden: gleiche Stufe), `stein_koop_bew` (Gast baut ab, Gastgeber sieht Stufe; Gast tritt nach Abbau bei).
Höchstens drei Zwei-Spieler-Läufe je Sitzung.

Commit: `Tools/add_stein.mjs`, `Tools/stein_setup.py`, `Tools/archiv-altes-ash/check_gasp_bewegung.py`, `BP_AshMine_Base.uasset`.

### Aufgabe 5: Kadaver – Fell weg, Beute je Messer, Verrotten (3–4 h, Ja S7even: Frage 5)

Schritte:
1. Antwort 5 eintragen. Basisklasse der Kadaver lesen (`/Game/Ash/Items/Animals`, `BP_AshCarcass_*`; `docs/archiv/vor-umps/analysis/2026-10-30-tiere-einbau-bericht.md`),
   `HaeutenFertig` in `AC_AshWerkzeug`/`BP_AshPlayerCharacter` nur lesen (`Tools/archiv-altes-ash/setup_haeuten.py`, `add_werkzeug.mjs` Z. 570–625).
2. Neues Skript `Tools/kadaver_setup.py` + `add_stein.mjs` Schritt `kadaver`: am Kadaver repliziertes Bool `Gehaeutet` → `OnRep` tauscht
   Material (Fell-Maske aus) oder Modell (je Tier eine Zeile `KADAVER_MODELLE`, anfangs Material-Weg für alle, Modell nur wo vorhanden);
   Beute je Messer-Stufe: Faktor-Tabelle (Stein 1,0 / Kupfer 1,25 / Eisen 1,5 / Stahl 2,0, einstellbar) auf die Mengen der Beuteliste,
   angewendet beim Füllen über `InitialLootHandle` (Server); Verrotten nach `VerrottKadaver` 1800 s ohne Spieler in der Nähe laut Antwort 5.
3. Speichern: `Gehaeutet` und Rest-Zeit im Actor-Datensatz.

Prüfung: Prüfteil `kadaver_bew`: Wolf töten (Muster `check_wolf.py`), häuten mit Steinmesser und mit Eisenmesser, Beute-Mengen vergleichen,
Fell weg auf Gastgeber und Gast, Kadaver nach vorgespulter Zeit weg. Ein Zwei-Spieler-Lauf.

Commit: `Tools/kadaver_setup.py`, `Tools/add_stein.mjs`, `Tools/archiv-altes-ash/check_gasp_bewegung.py`, Kadaver-Basisklasse, Beute-CSV.

### Aufgabe 6: Testkarte V2, Handtest-Seite, Anleitung, Abschluss (1,5 h, Hand S7even)

Schritte:
1. `Tools/testkarte_v2/rohstoffe_streuen.py`: `MUSTER` um Kupfer (Schild „Kupfer“) und je Art einen Prüfpunkt erweitern; bei neuen
   Modellen Spalte „Absenken“ je Art prüfen (Treffer-Höhe, Aufgabe 1); Lauf im Editor, Karte speichern (fremde Änderungen an
   `L_AshTests_V2.umap` beachten, Commit der Karte nur in Absprache).
2. Handtest-Liste `docs/tests/2026-11-02-stein-erz-kadaver-handtest.md` (je Punkt Nummer, Ort, So geht's, Erwartet; Urteile passt/falsch/später):
   Stein-Stufen, Stein weg, Beute am Boden, Erz-Funken, Beil am Stein, Nachwachsen, Speichern, Koop, Kadaver Fell weg, Messer-Stufen,
   Verrotten. Seite mit Urteils-Knöpfen (Muster `docs/archiv/vor-umps/tests/seiten/rohstoffe-karte-handtest.html`, Sammlung `handtest`) neu veröffentlichen
   oder die Seite GiMdXojZx4s5usBCpMYFSH erweitern; Verweis in STAND.
3. Anleitung: neuer § in `docs/anleitungen/editor-einstellungen.md` „Stein und Erz – wo was einstellen“ (Variablen `Ash|Stein`, Modelle je Stufe,
   Beutezeilen, Kadaver-Faktoren, Skripte).
4. Abschluss: Kapitel-Bericht `docs/archiv/vor-umps/analysis/2026-10-16-kapitel-ressourcen.md` um „Teil Stein/Erz und Kadaver gebaut“ ergänzen (Commits,
   Entscheidungen, Gelernt, Fehler, Offen), STAND und ROADMAP Kapitel 3 (Stand, Handtest offen), Gedächtnis nur für Fallen.

Prüfung: Alle Prüfteile grün (`stein_mess_bew`, `stein_fx_bew`, `stein_nachwachsen_bew`, `stein_speicher_bew`, `stein_koop_bew`, `kadaver_bew`),
`check_fps.py` auf V2 nicht schlechter als 01.11. (40–49 Bilder/s). **Hand S7even:** Handtest-Seite ausfüllen.

Commit: `rohstoffe_streuen.py`, Handtest-Liste und -Seite, Anleitung, Kapitel-Bericht, STAND, ROADMAP.

### Aufgabe 7 (nur wenn Zeit bleibt, sonst Tal-Neubau): Foliage-Variante

`FT_AshMine_*` + `BP_AshInstanced_Mine_*` (Kind von `BP_InstancedComponent_Base`, Spawn → `BP_AshMine_*`), Muster
`Tools/archiv-altes-ash/setup_foliage_resources.py`/`BP_AshInstanced_*` der Pflanzen; Tausch beim Treffer, Rückgabe wie beim Baum (`SpawnedFromInstance`).
Prüfung wie `baum_koop_bew`. Etwa 2 h. Nicht auf V2 nötig.

## Abschluss

- Editor-Zeit gesamt etwa 14–18 h (Aufgabe 1: 1,5–2,5 h), verteilt auf mehrere Sitzungen; Zwei-Spieler-Läufe nur mit Bildschirm an.
- Reihenfolge: 1 → 2 → 3 → 4 → 5 → 6; Aufgabe 2 braucht die Antworten 1–4, Aufgabe 5 die Antwort 5 (Fragen einzeln, je eine Runde).
- Kein neues Bau-Kapitel, solange der Handtest (Aufgabe 6) fehlt (Entscheidung 0010).
