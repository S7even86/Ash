# Bäume fällen (Kapitel Ressourcen, Teil Holz) – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ash-Bäume fallen wie in der Vorgabe: Kerbe/Zittern/Blätter je Hieb, Knarzen, Fall vom Schläger weg mit Fallschaden, Krone zerfällt,
liegender Stamm wird in Stücke gehackt, Holz am Boden, Stumpf bleibt, Baum wächst unbeobachtet nach, Reste verrotten – koop- und speicherfest.

**Architecture:** Neue Zwischenklasse **`BP_AshTree_Base`** (Kind von ESRPGs `BP_Tree_Base`), alle `BP_AshTree_*` und die Test-Bäume werden
darauf umgehängt. Sie überschreibt ESRPGs `HitTree` (Kerbe/Zittern/Blätter), `DestructTree` (statt Sofort-Stumpf: Fall), `CheckRespawn`/`RespawnTree`
(Setzling, Bedingungen) und die Speicher-Funktionen; ESRPG-Ordner bleibt unverändert. Treffer kommen wie bisher über ESRPGs
`TraceDealDamage_Server` → Baum; der Haken `AshWerkzeugHolz` im Spieler wird **nicht** angefasst (Absprache Werkzeug-Chat 16.10.).
Fall = feste Drehung um den Stammfuß aus replizierten Startwerten (Server bestimmt), Kerbe = Decal am Stamm (gilt für alle Packs gleich).

**Tech Stack:** UE 5.8 Blueprints über Blueprint-DSL (`Tools/archiv-altes-ash/add_baum.mjs` nach Muster `Tools/archiv-altes-ash/add_werkzeug.mjs`, MCP), Python im Editor
(`Tools/archiv-altes-ash/baum_setup.py` über `Tools/ue_remote.py`), Play-Prüfungen `Tools/archiv-altes-ash/check_gasp_bewegung.py <teil>` über `Tools/run_check.sh`,
Beute in `Tools/ash_tables/ash_loot_slice.csv` + `apply_loot.py`.

**Spec:** [docs/archiv/vor-umps/superpowers/specs/2026-10-16-baeume-faellen-design.md](../../archiv/vor-umps/superpowers/specs/2026-10-16-baeume-faellen-design.md)

## Global Constraints

- Entscheidungen S7even 16.10. (Spec §2): Fall vom Schläger weg (Richtung letzter Hieb, waagerecht); Fallschaden für Spieler, Tiere, Gegner, Richtwert **¼ der Gesundheit** + Umwerfen; Krone zerfällt mit Blätterwolke, **einige Äste als Sammelgut**; Stamm **2–4 Stücke**, **Holz auf den Boden**; Stumpf bleibt; Nachwachsen nur unbeobachtet und nicht bebaut; Reste ≈ **30 Spielminuten**, angefangener Stamm ≈ **1 Spieltag**.
- **Alle Zahlen einstellbar** als Variablen an `BP_AshTree_Base` (Standardwerte hier) – Abstimmung später im Kapitel „Schaden“ (Roadmap).
- Holzsorten: `Component_Wood` (Holz), `Ash_Wood_Oak` (Eichenholz), `Ash_Wood_Ash` (Eschenholz); Äste = `Ash_Stick`. Nebenprodukte über dieselben Beutelisten, anfangs keine.
- ESRPG-Dateien nicht ändern (Ausnahme nur mit Eintrag in `docs/reference/esrpg-lehren.md`); Ash-Beute als Ash-Zeilen in `DT_LootLists` aus `ash_loot_slice.csv`.
- **Ordner** (S7even bestätigt vor Task 1, Regel Content-Struktur): `BP_AshTree_Base` in `/Game/Ash/Items/Resources/` (dort liegen die `BP_AshTree_*`); Decal-Material/Texturen und Effekt-Kopien in `/Game/Ash/Items/Resources/Baum/`.
- Bau-Regeln: vor jedem Skript `les.is_in_play_in_editor()` prüfen; **nur wenn S7even den Editor nicht benutzt** und dem Werkzeug-Chat Bescheid gegeben ist; DSL kompiliert nur, danach `baum_setup.py speichern`; Play-Prüfungen nur mit Bildschirm an, ≤ 3 Zwei-Spieler-Läufe je Sitzung; kein `git stash`, kein `reload_packages`; `BP_AshPlayerCharacter` wird nicht geändert.
- Commits nur auf `phase0-fundament`, nur eigene Dateien (z. B. nicht das vom Werkzeug-Chat gespeicherte `BP_AshPlayerCharacter.uasset`).

## Review Focus

1. **Zwei Spieler hacken gleichzeitig am selben Baum** – Kerbe zählt jeden Treffer einmal, Fall genau einmal, Richtung vom Spieler mit dem letzten Hieb. Test in Task 2 (`baum_fall_bew`, zweiter Spieler hackt mit).
2. **Baum fällt gegen Hang/Fels/anderen Baum** – Drehung endet beim Auftreffen, Stamm steckt nicht im Boden/Fels. Test in Task 2 (`baum_fall_bew`, Fels-Prüfung mit Testfels vor dem Baum).
3. **Spieler entfernt sich, während der Stamm liegt** – Baum wird NICHT in Foliage zurückverwandelt, Stamm/Reste bleiben bis Verrotten. Test in Task 4 (`baum_reste_bew`, Spieler weit weg teleportieren).
4. **Spieler tritt bei, während ein Baum fällt oder liegt** – sieht liegenden Stamm in richtiger Lage mit richtiger Stückzahl und Kerbe. Test in Task 5 (`baum_koop_bew`).
5. **Fallschaden trifft den Schläger selbst nicht, wenn er seitlich/hinten steht; Wolf unter dem Baum bekommt Schaden** – Test in Task 2 (`baum_fall_bew`).

---

### Task 0: Lesen und messen – wie arbeitet `BP_Tree_Base` heute?

**Files:** Create `.superpowers/sdd/2026-10-16-baeume-faellen/esrpg-baum.md`, `Tools/archiv-altes-ash/baum_setup.py` (Teil `lesen`); Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teil `baum_mess_bew`)

**Interfaces:** Produces die Signaturen, auf die Tasks 1–5 bauen (Namen unten sind aus der Datei `BP_Tree_Base.uasset` gelesen, Parameter fehlen noch).

- [ ] **Step 1:** Per MCP (`read_graph_dsl`, nur lesen) diese Graphen von `/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Trees/BP_Tree_Base` nach `esrpg-baum.md` schreiben: `HitTree`, `DestructTree`, `FullyDestructTree`, `OnRep_Destructed`, `OnRep_FullyDestructed`, `CheckRespawn`, `RespawnTree`, `StartReturnTreeTimer`, `ReturnTreeToInstance`, `SaveData_BPI`, `LoadData_BPI`, `GetTreeSaveData_BPI`, `ReceivePointDamage`/EventGraph. Dazu Felder von `STR_SaveData_Tree`, Variablen `Mesh`, `DefaultMesh`, `CuttedMesh`, `RespawnTime`, `CanRespawn`, `HitLootHandle`, `DestructLootHandle`, `DestructTopLootHandle`, `FullDestructLootHandle`, `HitLootSocketName`, `SpawnedFromInstance`, und von `BP_InstancedComponent_Tree_Base` die Tausch-Regel (wann Actor → Instanz zurück).
- [ ] **Step 2:** Ebenso festhalten: welche Funktion Schaden an Figuren gibt (`ApplyPointDamage_BPI` an `BPI_DamageSystemActor`: Parameter), wie man die **Max-Gesundheit** einer Figur liest (`BP_DamageSystemComponent`), Klasse der Boden-Gegenstände, die `SpawnLootItems_BPI` erzeugt (für das Verrotten), und ob `SpawnLootItems_BPI` an einer Lage spawnen kann.
- [ ] **Step 3:** Prüfteil `baum_mess_bew` in `check_gasp_bewegung.py` (Muster `werkzeug_fx_bew`): Steinbeil, vor `Ash_Test_Eiche`, Hiebe bis zum Fall (max. 40), je Hieb loggen: Leben (`DamageSystemComponent`), `Destructed`, Beute im Umkreis/Inventar.
```python
def baum_mess_probe():
    b = baum("Ash_Test_Eiche")
    st.setdefault("bm", []).append((round(world().get_time_seconds(), 2), baum_leben(b), int(b.get_editor_property("Destructed")), inv_zahl("Component_Wood"), inv_zahl("Ash_Wood_Oak")))

if PART == "baum_mess_bew":
    STEPS = [(6.0, setup), (6.5, equip("Tool_StoneHatchet")), (8.0, wz_vor("Ash_Test_Eiche"))] + \
            [(8.5 + i * 1.2, f) for i in range(40) for f in (swing, swing_release, baum_mess_probe)][:120] + [(57.0, baum_mess_end), (57.3, None)]
```
  `baum(name)` = Actor mit diesem Label; `baum_leben`/`inv_zahl` als kleine Helfer neben `wz_vor`; `baum_mess_end` druckt die Liste mit `TAG` und meldet `err`, wenn nie `Destructed`. Schritte mit gleicher Zeit sortiert wie in den anderen Teilen.
- [ ] **Step 4:** Lauf `Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py baum_mess_bew" ASH-GASPCHECK`. Erwartet: PASSED, Liste der Hiebe bis zum Fall (heutiger Stand), Stumpf erscheint sofort.
- [ ] **Step 5:** `esrpg-baum.md` um „Folgerungen“ ergänzen (genaue Parameter-Namen für Tasks 1–5). Commit `Tools/archiv-altes-ash/check_gasp_bewegung.py`, `Tools/archiv-altes-ash/baum_setup.py`, `.superpowers/sdd/2026-10-16-baeume-faellen/`.

### Task 1: `BP_AshTree_Base` + Kerbe, Zittern, Blätter je Hieb

**Files:** Modify `Tools/archiv-altes-ash/baum_setup.py` (Teile `basis`, `kerbe_material`, `werte`, `speichern`); Create `Tools/archiv-altes-ash/add_baum.mjs` (Schritt `kerbe`); Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teil `baum_kerbe_bew`)

**Interfaces:**
- Produces an `BP_AshTree_Base`: Variablen `KerbeStufe` (int, RepNotify `OnRep_KerbeStufe`), `KerbeStufen` (int, 4), `KerbeYaw` (float, repliziert), `KerbeHoehe` (float cm, 60), `ZitternGrad` (float, 1.5), `ZitternDauer` (float s, 0.6), `BlaetterEffekt` (NiagaraSystem, `NS_FallingLeaves` aus MGE), Komponente `Kerbe` (DecalComponent an `Mesh`).
- Funktion `AshKerbeSetzen(Stufe:int)` (lokal, setzt Decal-Größe/Opazität), Multicast-Ereignis `BaumHiebFx()` (Zittern + Blätter).

- [ ] **Step 1: Prüfung zuerst.** Teil `baum_kerbe_bew`: Steinbeil vor `Ash_Test_Eiche`, 3 Hiebe; nach jedem: `KerbeStufe` steigt (1,2,3 bei 4 Stufen und genug Leben, sonst monoton), Decal sichtbar (`Kerbe.is_visible()`), `Mesh`-Drehung weicht während 0,3 s nach dem Hieb um > 0,3° ab und ist nach 1 s wieder 0 ± 0,05°.
- [ ] **Step 2:** Lauf → FAILED (`KerbeStufe` gibt es nicht).
- [ ] **Step 3:** `baum_setup.py basis`: `BP_AshTree_Base` als Kind von `BP_Tree_Base` anlegen (Muster `child_bp` aus `Tools/archiv-altes-ash/setup_foliage_resources.py`), Variablen oben, DecalComponent `Kerbe` an `Mesh` (Höhe `KerbeHoehe`, unsichtbar), alle `BP_AshTree_*` unter `/Game/Ash/Items/Resources` und die Klassen der Test-Bäume auf `BP_AshTree_Base` umhängen (`BlueprintEditorLibrary.reparent_blueprint`), dann kompilieren. `werte`: Leben je Baum-BP nach Größe = gewünschte Steinbeil-Hiebe × Holzschaden des Steinbeils (`DT_Items`): junger Baum/Setzling-Größe 5, mittlere Fichte 10, große Eiche 15 (Spec §2, einstellbar). `kerbe_material`: Decal-Material `M_AshKerbe` (Deferred Decal, DBuffer Farbe+Normal+Rauheit; Holzfarbe aus `T_Timbers_BC`/`_N` von LakeTown kopiert nach `/Game/Ash/Items/Resources/Baum/`, Maske = Keilform per Gradient, Parameter `Tiefe` 0–1) + Instanz `MI_AshKerbe`.
- [ ] **Step 4:** `add_baum.mjs kerbe`: `HitTree` überschreiben – erst `Parent:HitTree`, dann (Server) `KerbeStufe = min(KerbeStufen, ceil((1 − Leben/MaxLeben) × KerbeStufen))`, beim ersten Treffer `KerbeYaw` = Richtung vom Schläger (`DamageCauser`) zum Stamm, dann `BaumHiebFx` (Multicast). `OnRep_KerbeStufe` → `AshKerbeSetzen`. `BaumHiebFx`: Zeitachse `ZitternDauer` dreht `Mesh` gedämpft (Sinus × Abklingen, Amplitude `ZitternGrad`, Achse quer zur Hiebrichtung); Niagara `BlaetterEffekt` an der Kronenmitte (`Mesh`-Bounds oberes Drittel), Dauer 1,5 s. Danach `ash_rpc.mjs … BaumHiebFx --multicast` (wie im Werkzeug-Kapitel).
- [ ] **Step 5:** `baum_setup.py speichern`, Lauf `baum_kerbe_bew` → PASSED. Kontrollbild der Kerbe (1 Bild).
- [ ] **Step 6:** Commit (Skripte, `BP_AshTree_Base`, umgehängte BPs, `/Game/Ash/Items/Resources/Baum/`).

### Task 2: Knarzen, Fall, Fallschaden, Aufschlag, Krone und Äste

**Files:** Modify `Tools/archiv-altes-ash/add_baum.mjs` (Schritt `fall`), `Tools/archiv-altes-ash/baum_setup.py` (`werte`: Knarz-Ton aus dem Lager kopieren); Modify `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teil `baum_fall_bew`)

**Interfaces:**
- Consumes `KerbeYaw`, `KerbeStufe` (Task 1).
- Produces Variablen `FallYaw` (float, rep), `FallStart` (float Serverzeit, rep, RepNotify `OnRep_FallStart`), `FallWinkel` (float, rep; Endwinkel, 90 oder kleiner bei Hindernis), `Liegt` (bool, rep), `FallDauer` (2.4), `FallSchadenAnteil` (0.25), `FallBreite` (150 cm), `UmwerfKraft` (600), `KnarzTon` (SoundBase), Ereignis `BaumAufschlag` (Server) + Multicast `BaumAufschlagFx`.

- [ ] **Step 1: Prüfung zuerst.** Teil `baum_fall_bew`: Leben von `Ash_Test_Eiche` auf 1 Hieb setzen; Spieler steht südlich → Hieb; erwartet: Stamm kippt nach Norden (Yaw-Abweichung < 20°), nach `FallDauer` + 0,3 s liegt er (`Liegt`, Neigung 80–95°), Stumpf (`CuttedMesh`) sichtbar, Krone ausgeblendet, ≥ 1 `Ash_Stick`-Gegenstand im Umkreis. Zweiter Durchlauf: Wolf per `DebugSpawner`-Helfer (Paket 7d) 6 m nördlich → Wolf-Leben sinkt um 20–30 % seines Maximums und er wird bewegt; Spieler (südlich) behält volles Leben. Dritter Durchlauf: Testfels (`Ash_Test_Kupfer` daneben oder ein Würfel 4 m nördlich in 2 m Höhe) → `FallWinkel` < 80, Stamm durchdringt den Fels nicht.
- [ ] **Step 2:** Lauf → FAILED.
- [ ] **Step 3:** `add_baum.mjs fall`: `DestructTree` überschreiben, **ohne** Parent-Aufruf für das Sofort-Ende: Server setzt `Destructed` (wie ESRPG, damit Speichern/Respawn greifen), `FallYaw` = Richtung Schläger → Stamm (letzter `DamageCauser`), Hindernis-Abfrage: Kapsel-Sweep entlang des Bogens in 10°-Schritten, `FallWinkel` = erster Treffer − 3°, sonst 90; `FallStart` = Serverzeit + 0,8 s (Knarz-Vorlauf). `OnRep_FallStart` (alle): Knarzen (`KnarzTon`, 3D) sofort, Stumpf-Modell einblenden (`CuttedMesh` als zweite Komponente `Stumpf`), dann Tick-Drehung von `Mesh` um den Stammfuß: Winkel = `FallWinkel` × (t/`FallDauer`)² bis 1, danach 0,25 s Nachfedern (±2°). Am Ende Server: `BaumAufschlag`.
- [ ] **Step 4:** `BaumAufschlag` (Server): Box entlang des liegenden Stamms (Länge = Mesh-Höhe, Breite `FallBreite`) → je getroffener Figur (Spieler, Tier, Gegner; nicht doppelt) Schaden = `FallSchadenAnteil` × Max-Gesundheit über die in Task 0 gefundene Funktion, `LaunchCharacter` weg vom Stamm (`UmwerfKraft`, Z 300); `Liegt = true`; Beute der Krone = `DestructTopLootHandle` an 2–3 Punkten der Krone spawnen. Multicast `BaumAufschlagFx`: Aufprall-Ton (ESRPG `Impact_Wood`, Tonhöhe 0,5, laut), `PS_Dust` an 3 Punkten, Blätterwolke (`BlaetterEffekt` ×3 Menge) an der Krone, Krone ausblenden (Material-Slot der Blätter auf unsichtbar bzw. Krone-Komponente aus – je nach Modell; für Modelle mit einem Mesh: Blätter-Materialslot `SetMaterial` → `M_AshUnsichtbar` (Maske 0)).
- [ ] **Step 5:** `ReturnTreeToInstance` überschreiben: solange `Liegt` oder Reste offen → nichts tun (Review Focus 3).
- [ ] **Step 6:** Speichern, Lauf `baum_fall_bew` → PASSED (alle drei Durchläufe). Mehrspieler-Teil (zweiter Spieler hackt mit, Review Focus 1) im selben Teil mit `koop_on` / Gast-Treffer; ≤ 1 Zwei-Spieler-Lauf.
- [ ] **Step 7:** Commit.

### Task 3: Stamm zerlegen, Holz am Boden, besseres Beil = mehr Holz

**Files:** Modify `Tools/archiv-altes-ash/add_baum.mjs` (Schritt `zerlegen`), `Tools/ash_tables/ash_loot_slice.csv`, `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teil `baum_zerlegen_bew`)

**Interfaces:**
- Consumes `Liegt` (Task 2).
- Produces `Stuecke` (int, Standard 3; je Baum-BP einstellbar 2–4), `RestStuecke` (int, rep), `StueckHaltbarkeit` (float 40), `StueckLeben` (float), `StueckLootHandle` (DataTableRowHandle), `GrundHolzschaden` (float, Steinbeil-Wert aus `DT_Items`).

- [ ] **Step 1: Prüfung zuerst.** Teil `baum_zerlegen_bew`: gefällte Test-Eiche (wie Task 2), Steinbeil, Hiebe auf den liegenden Stamm bis `RestStuecke` = 0; erwartet: `RestStuecke` sinkt 3→0, nach jedem Stück liegen neue `Ash_Wood_Oak`-Gegenstände am Boden (Inventar unverändert), am Ende Stamm unsichtbar, Stumpf bleibt. Zweiter Durchlauf mit Stahlbeil (`Tool_SteelHatchet`): geloggter `Faktor` > 1 und weniger Hiebe je Stück als mit dem Steinbeil (Holzmengen sind zufällig, daher nicht die Summe prüfen).
- [ ] **Step 2:** Lauf → FAILED.
- [ ] **Step 3:** `add_baum.mjs zerlegen`: `HitTree` erweitern – wenn `Liegt`: Schaden geht auf `StueckLeben`; ≤ 0 → `RestStuecke − 1`, Beute `StueckLootHandle` an der Stückmitte (Stamm in `Stuecke` gleiche Abschnitte, Abschnitt von oben nach unten) spawnen, dazu mit Wahrscheinlichkeit `Faktor − 1` ein zweites Mal (`Faktor = clamp(Schaden / GrundHolzschaden, 1, 2)`); Späne/Ton wie bisher; `RestStuecke = 0` → `Mesh` aus (Stumpf bleibt), `Liegt` bleibt wahr bis Nachwachsen.
- [ ] **Step 4:** Beute-Zeilen in `ash_loot_slice.csv` (Format wie vorhandene `Ash_Tree_*`): `Ash_Tree_Oak_Stueck,Ash_Wood_Oak:1:2-3`, `Ash_Tree_Spruce_Stueck,Component_Wood:1:2-3`; `_Hit` leeren (Holz nur noch aus Stücken; Späne sind Effekt), `_DestructTop` = `Ash_Stick:1:2-4` (Eiche) bzw. `Ash_Stick:1:2-3;Component_Fiber:0.5:1-2` (Fichte), `_Destruct` leeren (der Fall selbst gibt nichts). `apply_loot.py` laufen lassen; `StueckLootHandle` je `BP_AshTree_*` setzen (`baum_setup.py werte`).
- [ ] **Step 5:** Speichern, Lauf → PASSED. Commit.

### Task 4: Nachwachsen mit Setzling + Verrotten der Reste

**Files:** Modify `Tools/archiv-altes-ash/add_baum.mjs` (Schritt `nachwachsen`), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teile `baum_nachwachsen_bew`, `baum_reste_bew`)

**Interfaces:**
- Consumes `Liegt`, `RestStuecke`, `RespawnTime`/`CheckRespawn`/`RespawnTree` (ESRPG, Task 0).
- Produces `SetzlingAnteil` (0.5), `SetzlingMesh` (StaticMesh, Standard = `DefaultMesh` mit Maßstab 0,15), `NachwachsAbstand` (6000 cm), `BauAbstand` (800 cm), `VerrottReste` (1800 s), `VerrottStamm` (3600 s), `ResteAlter` (float), Tag `AshRest_<Baumname>` an gespawnten Gegenständen.

- [ ] **Step 1: Prüfungen zuerst.** `baum_reste_bew`: gefällter Baum, 1 Stück zerlegt (Holz liegt), `VerrottReste` = 5 s, `VerrottStamm` = 10 s; Spieler 100 m weg teleportieren → nach 7 s Holz weg, Stamm noch da (und Baum nicht zur Foliage zurück); nach 12 s Stamm weg, Stumpf da. Gegenprobe: Spieler bleibt daneben → nach 12 s alles noch da. `baum_nachwachsen_bew`: `RespawnTime` = 10 s; Spieler 100 m weg → nach 6 s Setzling (`Mesh`-Maßstab < 0,3), nach 11 s voller Baum, `KerbeStufe` 0, `Liegt` falsch; Gegenprobe Spieler steht daneben → kein Setzling; Gegenprobe Bauteil (ESRPG-Holzfundament) 3 m daneben → kein Nachwachsen.
- [ ] **Step 2:** Läufe → FAILED.
- [ ] **Step 3:** `add_baum.mjs nachwachsen`: `CheckRespawn` überschreiben – nur weiter, wenn kein Spieler im `NachwachsAbstand` und kein `BP_Building_*`-Actor im `BauAbstand` (SphereOverlapActors); bei `SetzlingAnteil` der Zeit: Setzling zeigen (Stumpf aus, `Mesh` = `SetzlingMesh` aufrecht, klein); bei voller Zeit `Parent:RespawnTree` + eigene Werte zurücksetzen (`KerbeStufe`, `Liegt`, `RestStuecke`, Mesh-Drehung, Krone sichtbar). Verrotten: Server-Timer 30 s am Baum, solange Reste existieren: kein Spieler im `NachwachsAbstand` → `ResteAlter += 30`; ≥ `VerrottReste` → Gegenstände mit eigenem Tag im Umkreis 15 m löschen; ≥ `VerrottStamm` und `RestStuecke` > 0 → wie `RestStuecke = 0`. Tag setzen direkt nach jedem Beute-Spawn (Overlap der Gegenstands-Klasse aus Task 0, ponytail: Tag geht beim Laden verloren → alte Reste verrotten dann nicht mehr; Upgrade: Liste im Speicherstand).
- [ ] **Step 4:** Speichern, Läufe → PASSED. Commit.

### Task 5: Speichern und Koop

**Files:** Modify `Tools/archiv-altes-ash/add_baum.mjs` (Schritt `speicher`), `Tools/archiv-altes-ash/check_gasp_bewegung.py` (Teile `baum_speicher_bew`, `baum_koop_bew`)

**Interfaces:** Consumes alle Zustände aus Tasks 1–4. Produces Overrides `GetFormattedVariables_BPI`/`LoadData_BPI` (bzw. die in Task 0 gefundenen Namen) mit Einträgen `KerbeStufe`, `KerbeYaw`, `FallYaw`, `FallWinkel`, `Liegt`, `RestStuecke`, `ResteAlter`.

- [ ] **Step 1: Prüfungen zuerst.** `baum_speicher_bew` (Play direkt speichert nicht – daher direkt): Baum fällen, 1 Stück zerlegen; `SaveData_BPI` aufrufen, Zustand des Baums zurücksetzen (Werte auf Start, Mesh aufrecht), `LoadData_BPI` mit den gemerkten Daten → Baum liegt wieder in derselben Lage (Yaw ± 2°), `RestStuecke` gleich, Stumpf da, Kerbe-Decal da. `baum_koop_bew` (Zwei Spieler, Gast tritt erst nach dem Fall bei – `koop_on` nach dem Aufschlag): Gast sieht liegenden Stamm (Neigung 80–95°, gleiche Yaw), Stumpf, `RestStuecke` gleich; Gast zerlegt ein Stück → Holz liegt bei beiden.
- [ ] **Step 2:** Läufe → FAILED (Laden stellt Lage nicht her / Gast sieht stehenden Baum).
- [ ] **Step 3:** `add_baum.mjs speicher`: Werte über `BP_SaveLibrary.Format…VariableToString` ein- und über `GetFormattedVariable…Value` auslesen (Muster `BP_SpawnPoint`, `docs/reference/esrpg-lehren.md` §1); beim Laden mit `Liegt`: Mesh direkt in Endlage drehen (kein Fall-Abspielen), Krone aus, Stumpf an. Spätbeitritt: `OnRep_FallStart` prüft, ob `FallStart + FallDauer` schon vorbei ist → Endlage sofort setzen statt abspielen.
- [ ] **Step 4:** Speichern, Läufe → PASSED (≤ 1 Zwei-Spieler-Lauf). Commit.

### Task 6: Werte, Anleitung, Handtest, Abschluss

**Files:** Modify `docs/anleitungen/editor-einstellungen.md` (neuer Abschnitt „Bäume fällen – wo was einstellen“), `docs/archiv/vor-umps/analysis/2026-10-16-kapitel-ressourcen.md`, `docs/analysis/2026-10-08-gesamtueberblick-roadmap.md`; Create `docs/archiv/vor-umps/tests/baeume-faellen-handtest.md`

- [ ] **Step 1:** Anleitung: jede Variable aus §5 der Vorgabe mit Ort (`BP_AshTree_Base` → Klassen-Standard, je Baum-BP überschreibbar), Bedeutung, Standardwert; Beute in `ash_loot_slice.csv` + `apply_loot.py`; neue Baumart anlegen = Kind von `BP_AshTree_Base`, `DefaultMesh`/`CuttedMesh`/`SetzlingMesh`, `StueckLootHandle`, Foliage-Typ über `setup_foliage_resources.py`.
- [ ] **Step 2:** Handtest-Seite für S7even (Testkarte `L_AshTests`, Raum „Ernte“): Kerbe/Zittern/Blätter ansehen, Knarzen hören, unter fallendem Baum stehen, Stamm zerlegen, Äste/Holz aufheben, Koop-Lauf; Gefühl der Fallgeschwindigkeit und Lautstärke abfragen. **Lücken zur Info:** echter Baumfall-/Aufprall-Ton fehlt (Platzhalter: `Impact_Wood` tiefer gestimmt, Knarzen `A_Creak_01` aus dem Lager); Hinfall-Animation fehlt (nur Wegschleudern) → Animations-Kapitel.
- [ ] **Step 3:** Alle Teile der Reihe nach einmal laufen lassen (`baum_*_bew` + vorhandene `werkzeug_fx_bew`, `werkzeug_halten_bew`), Ergebnis in die Kapitel-Datei; Roadmap Schritt H: Teil Holz gebaut.
- [ ] **Step 4:** Commit; S7even Bescheid (Handtest-Seite).

---

## Hinweise für Ausführende

- Vorgabe-Abweichungen bewusst (S7even informiert 16.10.): Treffer am **Baum** (`HitTree` überschreiben) statt am Spieler-Haken `AshWerkzeugHolz` – gleiche Treffer, aber keine Konflikte mit dem Werkzeug-Chat; **Kerbe als Decal** statt Material-Maske (funktioniert für alle Packs ohne deren Materialien zu ändern); **Zittern** = kleine gedämpfte Drehung des ganzen Baums (Kronen-Wind hängt am Material jedes Packs); **Foliage-Tausch** wie heute über ESRPGs Nähe-Tausch (`BP_FoliageCheckerComponent`) statt erst beim ersten Hieb; **Beute** über Ash-Zeilen in `DT_LootLists` statt neuer Tabelle.
- Nach jedem DSL-Schritt: `ue_remote.py "G:/Game/Tools/archiv-altes-ash/baum_setup.py speichern"`; Multicast-Ereignisse mit `Tools/ash_rpc.mjs` auf Multicast stellen.
- Modelle der Test-Bäume sind Platzhalter, die Auswahl (Sichtung, Waldtest) ändert nur `DefaultMesh`/`CuttedMesh`/`SetzlingMesh` je Baum-BP.
