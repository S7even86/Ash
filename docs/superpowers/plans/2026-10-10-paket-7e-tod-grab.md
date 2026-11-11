# Paket 7e – Tod, Grab, Wiederbeleben – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Wer stirbt, lässt Inventar und Schnellleiste in einem Grab am Todesort, behält seine Ausrüstung und wacht am zuletzt benutzten Bett oder an der Schlafrolle auf (sonst am Startpunkt); im Koop liegt man vorher 30 s am Boden und kann von einem Mitspieler mit gehaltenem E aufgehoben werden; Mitspieler schaden sich nicht.

**Architecture:** Alles in Ash-Klassen, kein ESRPG-Asset wird geändert. (1) Neuer `BP_AshPlayerState` (Kind der ESRPG-PlayerState-Klasse, im `BP_AshGameMode` eingetragen) führt je Spieler die Gräber, den Aufwachpunkt und die gemerkte Ausrüstung – er überlebt den Tod und ist beim Mitspieler immer vorhanden (Netz-Befund 1 b aus dem Interface-Gesamtreview). (2) `BP_AshPlayerCharacter` überschreibt `MakeDeathLoot` (Grab ohne Ausrüstung, eigenes `BP_AshGrave`), `AddRespawnItems_BPI` (danach Ausrüstung zurück, an den Aufwachpunkt setzen) und `ChangeHealth` (bei 0 Leben im Koop „am Boden“ statt Tod; kein Schaden von Mitspielern). (3) Neues Bauteil `AC_AshDowned` führt „am Boden“ als replizierten Zustand mit Serverzeit; Anzeigen (`WBP_AshDowned`, Todesbildschirm, Kompass, Karte) lesen nur noch replizierte Werte selbst (Muster `SleepFadeStart`).

**Tech Stack:** UE 5.8.3, ESRPG V5, Blueprint-DSL über Epics Unreal MCP (`Tools/add_tod_grab.mjs`), Engine-Python über `Tools/ue_remote.py` (`Tools/setup_tod_grab.py`), Play-Prüfungen über `Tools/run_check.sh` (`Tools/check_tod_grab.py`), Git Bash.

**Spec:** `docs/superpowers/specs/2026-09-28-ash-slice-v2-design.md` §4.2 „Tod, Speichern“ (Z. 142–145) und „Fragerunde Kampf“; Entwurf `docs/archiv/vor-umps/analysis/2026-10-09-kern-schleife-entwuerfe.md` „Paket 7e“; bindende Antworten `docs/archiv/vor-umps/analysis/2026-10-10-fragerunde-kernschleife-antworten.md` „7e“; Interface-Vorgabe `docs/proposals/2026-10-06-interface-vorgabe-fenster.md` §11 „Grab“, §12 „Tod“; Netz-Befunde `.superpowers/sdd/2026-10-07-ash-interface-paket13/final-review.md` (Important 1 und 2, Zusatzprüfung 3).

**Ausführung:** Start erst auf Zuruf von S7even. Schätzung **14–18 Stunden in drei Sitzungen** (Sitzung 1: Task 1–2, Sitzung 2: Task 3–5, Sitzung 3: Task 6–7). Vorher: Unreal-MCP verbunden, Editor-Sprache Englisch, `L_AshTests` geladen und **von S7even gespeichert** (Prüfungen laden die Karte nicht neu und speichern sie nie). Zweig `paket-7e` vom aktuellen Stand, Tag `vor-7e`; vor jedem Push `git fetch` (andere Chats committen mit). Ledger: `.superpowers/sdd/2026-10-10-paket-7e-tod-grab/progress.md`.

**Entschieden (S7even 10.10., bindend):**
- Aufwachen am zuletzt benutzten Bett oder an der Schlafrolle; ist keins hinterlegt, am Startpunkt.
- Zweiter Tod vor dem Leeren: neues Grab, das alte bleibt; die Marke zeigt das neueste.
- Grab öffnen dürfen alle Mitspieler.
- Aufheben eines Mitspielers: E halten (wie jede Interaktion), 30 s am Boden, 3 s halten, steht mit 25 % Leben auf.
- Inventar + Schnellleiste ins Grab, Ausrüstung bleibt.

**Annahmen (Bestätigung offen)** – so gebaut, S7even bestätigt beim Lesen oder im Handtest:
1. Grab-Modell: Jutesack `/Game/Vendor/Modular_MedievalTown_WI/Meshes/Props/SM_BurlapBag_Dirty` (kein ESRPG-Modell). Alternative: Megascans-Grabhügel `/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/GraveA/SM_GraveA_00`.
2. Ein Grab verschwindet nicht von selbst; es bleibt, bis es leer ist (technisch: `DestroyTime` 1 Jahr).
3. Bett und Schlafrolle werden Aufwachpunkt, sobald man darin **schläft** (nur „Bett nehmen“ oder Aufstellen zählt nicht). Bett abgebaut oder Schlafrolle aufgenommen → Startpunkt.
4. Am Boden liegt man in der vorhandenen Schlaf-Haltung (ESRPG `FallAsleep`/`WakeUp`, keine neue Animation); kein Kriechen.
5. Am Boden greifen Gegner nicht weiter an und es gibt keinen weiteren Schaden; der Zähler läuft trotzdem ab.
6. Im Wasser (schwimmend) gibt es kein „am Boden“, man stirbt sofort. Allein – oder wenn kein anderer Spieler steht – ebenfalls sofort Tod.
7. Aufheben nur aus höchstens 2,5 m; wer loslässt oder weggeht, setzt den Fortschritt auf 0. Nur der Liegende sieht den Fortschrittsbalken.
8. Nach dem Aufwachen: Inventar und Schnellleiste bekommen die ESRPG-Grundausstattung (`RespawnEquipmentHandle`, wie heute), die Ausrüstung kommt aus dem Tod zurück.
9. Text „Startpunkt“ statt „Dorf“, bis das Dorf steht (Tal am Schluss).
10. Speichern/Laden von Grab, Aufwachpunkt und gemerkter Ausrüstung gehört zu Paket 8 (Schnittstelle: `BP_AshPlayerState`, `BP_AshGrave.OwnerState`).

## Bestätigt / geändert (Annahmen-Seite https://claude.ai/artifact/KDWFV5hb3XQEuc5naqMkmw (S7even 10.10.)) – geht dem Text unten vor

- Bestätigt wie vorgeschlagen: Grab = Jutesack, Aufwachpunkt zählt erst nach dem Schlafen, am Boden kein Schaden / Gegner lassen ab,
  Sofort-Tod beim Schwimmen oder wenn kein Mitspieler steht, Aufheben: Loslassen fängt von vorn an.
- **Grab verschwindet nach einigen Spieltagen** (statt „bleibt, bis es leer ist“): **3 Spieltage** (Tuning-Variable
  `GraveDays` am `BP_AshGrave`, Standard 3). `DestroyTime` = `GraveDays` × Länge eines Spieltags in Sekunden (im Vorab-Test am
  Zeit-Manager ablesen) statt 1 Jahr (Annahme 2, Task 2 `defaults`). Verschwindet ein Grab durch Zeitablauf, wird es wie beim Leeren
  beim Besitzer ausgetragen (Marke springt aufs ältere Grab): `AshCheckEmpty`-Austragen zusätzlich im Ereignis `Destroyed` des Grabs.
  Prüfteil `grab` ergänzen: Grab mit Inhalt, Zeit um 3 Spieltage vorstellen → Grab weg, `bAshHasGrave` falsch bzw. Marke aufs ältere.

## Global Constraints

- Gebaut und getestet wird nur auf `L_AshTests` (Raum „Später: Tod / Grab“ x 3200–4400, y −3900…−1300; Raum „Schlafen“ mit `Ash_Test_P6_Bett` (700, −2700) und `Ash_Test_P6_Schlafrolle` (1100, −2700); Raum „Start“). Das Tal wird nicht angefasst. Karte **nie speichern** (S7even baut dort von Hand); Prüfungen bricht ab, wenn die Karte nicht geladen ist oder ungespeicherte Kartenänderungen hat.
- Keine neuen Animationen: nur vorhandene Zeilen (`LogoutAnim`/`LoginAnim` = Schlafen/Aufstehen, `DeathDefaultAnim`). Nichts Neues an der Figur Jess.
- Höchstens **3 Play-Läufe mit 2 Spielern je Editor-Sitzung**, Lumen während der Prüfung aus. Prüfteile mit 1 Spieler, 2 Spieler nur für `boden`, `eigenbeschuss`, `netz` und die Vorab-Messung. Keine Play-Ketten bei ausgeschaltetem Bildschirm (Gedächtnis „Keine Nacht-Play-Ketten“).
- Vor **jedem** Skriptlauf prüfen, dass kein Play läuft (`LevelEditorSubsystem.is_in_play_in_editor()`; jedes Skript bricht sonst ab) – Absturz 09.10.
- Netz-Regeln: Actor-Tags kommen beim Mitspieler nicht an → keine Tags als Datenquelle. Anzeigen, die der Server auslöst, laufen als replizierter Wert mit Serverzeit (`GetServerWorldTimeSeconds`), die das Widget selbst liest; kein Funktionsaufruf auf einem einzelnen Rechner. Aus Python aufgerufene Server-/Multicast-Befehle kommen nie an → Prüfungen lösen Netzwege über Blueprint-Timer aus (`DebugHoldRevive`).
- Vorhandene Widgets unter `/Game/Ash/UI/Windows/` (`WBP_AshDeathScreen`, `WBP_AshDeathMenu`, `WBP_AshDowned`, `WBP_AshMapView`) und `BFL_AshUI.GetCompassMarkers` werden nur **angebunden** (Funktionen neu geschrieben), nie neu gebaut. Nacharbeit an Interface-Funktionen nur über `Tools/add_tod_grab.mjs anzeige` (kein voller Lauf von `add_hud.mjs`/`add_windows.mjs`/`add_windows2.mjs`, `Tools/archiv-altes-ash/README-ui-skripte.md`).
- Keine sichtbaren ESRPG-Modelle (Grab bekommt ein eigenes Modell). Gegner nur nahe Spielern (die Prüfungen nutzen keine neuen Spawner).
- DSL-Regeln (aus 7a): eigene Funktionen mit Rückgabe erst per `(bind x (CallFunction|…))`; eine Verzweigung ist die letzte Anweisung ihres Blocks; **nie einen Graphen mit `Parent:`-Knoten per DSL schreiben** – Überschreibungen sind vollständige Kopien des ESRPG-Originals ohne Eltern-Aufruf, mit Kopfkommentar „Kopie ESRPG … Stand V5 10.10.2026, bei Update abgleichen“; Ereignis-Graphen nie per DSL neu schreiben (Ereignis + Funktionsaufruf per `add_event`/`create_node`, Muster `wireInteract` in `Tools/archiv-altes-ash/add_paket6.mjs`). Werte aus reinen Knoten, die nach einem Setzen noch einmal gebraucht werden, über eine Variable führen (reine Knoten werden beim Gebrauch neu ausgewertet).
- Kein Kompilieren und keine Klassen-Standardwerte während Play; nie `set_editor_property` an Play-Actors (im Play nur `call_method`/Lesen); keine gebundene unreal-Funktion in einer Python-Variable halten; `unreal.Rotator` nur mit Schlüsselwörtern; Pfade in Python mit Vorwärts-Schrägstrichen; Heredocs ohne Doppel-Backslashes.
- Neue Assets nur in vorhandenen, in Plan Teil 1 genannten Ordnern: `/Game/Ash/Core/BP_AshPlayerState`, `/Game/Ash/Items/BP_AshGrave`, `/Game/Ash/Systems/Combat/AC_AshDowned`. Keine CSV oder Notizen im Content-Ordner.
- Texte nur als neue Zeilen in `Tools/ash_tables/ash_ui_strings.csv`, Import über `Tools/setup_ui_style.py` (nimmt die ganze Tabelle).
- `Tools/add_tod_grab.mjs`: Schritte immer in der Reihenfolge `grab aufwachen boden eigenbeschuss anzeige`; ein späterer Schritt schreibt Funktionen eines früheren vollständig neu (`NoteDeath`, `AshAfterRespawn`, `ChangeHealth`). Wer einen Schritt wiederholt, wiederholt alle späteren.
- Commits nur mit eigenen Dateien (nie `L_AshTests.umap`, nie fremde ungespeicherte Assets aus `git status`); Commit-Zeile endet mit `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Aufwachpunkt verschwindet** (Schlafrolle nach dem Schlafen aufgenommen, Bett abgebaut) → Aufwachen am Startpunkt, Todesbildschirm sagt „Startpunkt“ statt „Bettrolle“ → Prüfteil `aufwachen` Fall 4 (Task 3).
2. **Tod mit leerem Inventar und leerer Schnellleiste** → kein neues Grab, die Marke zeigt weiter das letzte noch volle Grab, Ausrüstung kommt trotzdem zurück → Prüfteil `grab` Fall 3 (Task 2).
3. **Helfer lässt los oder geht weg** (oder stirbt) während des Aufhebens → Fortschritt fällt auf 0, kein Aufstehen; erneutes Halten fängt von vorn an → Prüfteil `boden` Fall 3 (Task 4).
4. **Niemand kann helfen** (Mitspieler liegt selbst am Boden oder ist tot; man schwimmt) → sofort Tod mit Grab, kein ewiges Liegen → Prüfteil `boden` Fall 4 und 5 (Task 4).
5. **Gast stirbt weit weg vom Host** (300 m, Netz-Relevanz) → Grab-Marke auf Kompass und Karte des Gasts, Aufwach-Zeile nennt den echten Ort, nach „Alles nehmen“ ist die Marke weg → Prüfteil `netz` (Task 7).

---

### Task 1: Vorab-Prüfung (nur lesen + eine Messung)

**Files:**
- Create: `docs/archiv/vor-umps/analysis/2026-10-10-tod-grab-vorabtest.md`
- Create: `Tools/spike_tod_grab.py` (Wegwerf, wird am Ende des Tasks gelöscht)

**Interfaces:**
- Produces: `docs/archiv/vor-umps/analysis/2026-10-10-tod-grab-vorabtest.md` mit den Antworten (a)–(i) unten und je einer **Entscheidung**. Tasks 2–6 lesen diese Datei; wo dort ein Name steht, ersetzt er den im Plan erwarteten Namen (im Ledger als Ruling vermerken).

- [ ] **Step 1: ESRPG-Graphen lesen (MCP, nur lesen)**

Skill `unreal-engine-skills-for-claude-code:unreal-mcp` laden. Mit `.superpowers/sdd/2026-10-08-eigene-gegenstands-bps/dump_graphs.mjs` (Abzüge nach `.superpowers/sdd/2026-10-10-paket-7e-tod-grab/graphs/`) lesen und in eigenen Worten festhalten:
- (a) `BP_AshGameMode` (`/Game/Ash/Core/BP_AshGameMode`): Klassen-Standardwerte `PlayerStateClass`, `PlayerControllerClass` (Python: `unreal.get_default_object(...).get_editor_property("player_state_class")`). Suche in `/Game/EasySurvivalRPG` nach Casts auf diese PlayerState-Klasse (`Tools/archiv-altes-ash/find_refs.mjs`). Entscheidung: `BP_AshPlayerState` als Kind dieser Klasse (erwartet) – oder, falls die Klasse `PlayerState` aus der Engine ist, als Kind von `/Script/Engine.PlayerState`.
- (b) `/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent`: `RespawnPlayerCharacter_Server`, `SpawnPlayerCharacter_Server`, `Death_Server`, `Death_Client`: Reihenfolge Spawn → Possess → `AddRespawnItems_BPI`; läuft `AddRespawnItems_BPI` nur beim Wiedereinstieg (nicht beim ersten Spawn); ist beim Aufruf `GetPlayerState` der neuen Figur schon gesetzt. Entscheidung: `AfterRespawnDelay` 0,0 (gesetzt) oder 0,2 s.
- (c) Überschreibbarkeit in `BP_AshPlayerCharacter`: `BlueprintTools.list_overridable_functions` (oder Versuch `add_function_graph` mit geerbtem Namen in einer **ungespeicherten** Kopie `/Game/Ash/Dev/Spike/BP_SpikeChar`, Kind von `BP_AshPlayerCharacter`, danach löschen) für `ChangeHealth`, `MakeDeathLoot`, `AddRespawnItems_BPI`, `TryInteract`, `CheckCanInteract_BPI`, `GetInteractionText_BPI`.
- (d) `/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer`: Name des Modell-Bauteils, Name des Behälter-Bauteils; zerstört es sich selbst, wenn es leer ist (wo); welcher Dispatcher am Behälter-Bauteil feuert bei Inhaltsänderung (erwartet `OnContainerUpdated` o. ä.); was `DestroyTime` startet; darf jeder Spieler öffnen. Typ der lokalen Variablen `LocalItems` in `BP_Character_Player.MakeDeathLoot` (erwartet Array von `STR_ItemData`) und Parametertyp von `AddRealItemsToContainer`.
- (e) Wer liest `IsAlive`: `ABP_Jess_MH` (spielt es bei `false` eine Tod-Haltung?), KI-Zielwahl (`TargetIsEnemy`/`UpdateTargetActor` – lässt ein Bandit ein Ziel mit `IsAlive = false` fallen?), `TryAttack`/`TryUseItem`/`TryMainInteraction` (gesperrt?), `UpdateCharacterRotation`. Entscheidung **Weg A** (am Boden: `IsAlive = false`) oder **Weg B** (am Boden: `IsAlive` bleibt `true`, `bCanBeDamaged = false`, Leben bleibt 0), Regel: Weg A, außer die Tierfigur/Anim-Blueprint zeigt dann eine Tod-Haltung oder `WakeUp` bricht.
- (f) `/Game/EasySurvivalRPG/Blueprints/Components/BP_InteractionComponent`: Name der Variablen mit dem aktuellen Ziel; ob `TryHitObject` `CheckCanInteract_BPI` verlangt.
- (g) DSL-Knotennamen (`BlueprintTools.find_node_types`): `IsInputKeyDown` mit Taste E (Form des Tasten-Werts), `GetPlayerState` am Pawn, `FindPlayerStart` (GameModeBase), `AddOrUpdateBlendable` an `CameraComponent`, `IsAlive`-Getter an einer fremden `BP_Character_Base` (erwartet `(Class|BPCharacterBase|GetIsAlive :self p)`).
- (h) Entsättigung im Todesbildschirm: warum `M_AshDeathDesaturate` am PostProcess des Kameramanagers nicht wirkt (Material-Domäne Post Process? Kamera-Komponente überstimmt?). Entscheidung: Blendable an alle `CameraComponent` der eigenen Figur (erwartet).
- (i) Python-Weg für die Prüfung: Kleidungsstück anlegen (`Ash_Cloth_Linen_Body` aus dem Inventar in die Ausrüstung, z. B. `equip.call_method("TryAddItemFromContainer", (inv, idx, True))` mit dem Ausrüstungs-Behälter aus `pawn.call_method("GetPlayerContainers_BPI")`) und Ausrüstung lesen (Reihenfolge der Rückgabe notieren).

- [ ] **Step 2: Messung im Play (1 Lauf, 2 Spieler)**

`Tools/spike_tod_grab.py` (Muster `Tools/archiv-altes-ash/check_tod_zweimal.py`: Karte prüfen, Slate-Tick, `PlayNumberOfClients` 2 setzen und zurück):

```python
# WEGWERF-PROBE Paket 7e (Plan 2026-10-10 Task 1). Misst: Eigenbeschuss heute, Kamerastrahl auf schlafende Figur, Release-Werte
# der E-Taste (Log-Zeile von TryInteract_BPI ist nicht lesbar -> S7even drückt E von Hand und liest den Bildschirm ab).
# Aufruf: Tools/run_check.sh Tools/spike_tod_grab.py ASH-SPIKE7E   (Editor offen, kein Play, L_AshTests geladen)
import json, unreal
TAG = "ASH-SPIKE7E"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: bitte erst {MAP} laden")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
before = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2})))
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "i": 0}


def srv():
    return [w for w in unreal.EditorLevelLibrary.get_pie_worlds(False) if unreal.GameplayStatics.get_game_mode(w)][0]


def pawns():
    ps = list(unreal.GameplayStatics.get_all_actors_of_class(srv(), PC))
    return [p for p in ps if p.is_locally_controlled()][0], [p for p in ps if not p.is_locally_controlled()][0]


def setup():
    h, c = pawns()
    h.set_actor_location(unreal.Vector(3800, -2600, 100), False, True)
    c.set_actor_location(unreal.Vector(3900, -2600, 100), False, True)
    st["hp"] = c.get_editor_property("Health")


def hit():
    h, c = pawns()
    # Schaden wie ein Schwerthieb des Hosts: ChangeHealth mit dem Host-Controller als Verursacher (Weg ChangeHealth)
    c.call_method("ChangeHealth", (-10.0, False, h.get_controller()))
    print(f"{TAG} Eigenbeschuss ChangeHealth: Leben {st['hp']} -> {c.get_editor_property('Health')}")


def sleep():
    h, c = pawns()
    c.call_method("FallAsleep_BPI")
    print(f"{TAG} Mitspieler schläft – S7even: im Host-Fenster auf die liegende Figur zielen; erscheint ein E-Hinweis? "
          f"Bitte E kurz drücken und 2 s halten.")


def done():
    les.editor_request_end_play()


STEPS = [(8.0, setup), (10.0, hit), (12.0, sleep), (40.0, done)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": before})))
            print(f"{TAG} PASSED (Messung, Urteil von Hand)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] >= t:
        st["i"] += 1
        fn()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
```

Zusätzlich (gleicher Lauf, von Hand mit S7even): echter Schwerthieb Host → Mitspieler (Leben vorher/nachher im Mitspieler-Fenster); Schlaf-Haltung auf der MetaHuman-Figur ansehen (liegt sie?); ESRPG-Interaktions-Ziel des Hosts auf die schlafende Figur lesen (Variable aus (f)). Für die Release-Werte: einen `PrintString` vorübergehend **nicht** einbauen – stattdessen am Ende von Task 4 in `check_tod_grab.py boden` messen (der Plan hängt nicht davon ab, siehe Task 4).

- [ ] **Step 3: Ergebnis aufschreiben**

`docs/archiv/vor-umps/analysis/2026-10-10-tod-grab-vorabtest.md`: (a)–(i) mit Antwort, Messwert und Entscheidung; dazu „Eigenbeschuss heute: ja/nein (Leben x → y)“, „Strahl trifft schlafende Figur: ja/nein“, „Weg A/B“, „AfterRespawnDelay = …“.

- [ ] **Step 4: Aufräumen und Commit**

```bash
rm Tools/spike_tod_grab.py
git add docs/archiv/vor-umps/analysis/2026-10-10-tod-grab-vorabtest.md .superpowers/sdd/2026-10-10-paket-7e-tod-grab/
git commit -m "Paket 7e Task 1: Vorab-Prüfung Tod/Grab – ESRPG-Ablauf, Überschreibbarkeit, Messung Eigenbeschuss

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 2: PlayerState, Grab-Regel, Ausrüstung bleibt

**Files:**
- Create: `Tools/setup_tod_grab.py`
- Create: `Tools/add_tod_grab.mjs`
- Create: `Tools/check_tod_grab.py`
- Create (Editor): `/Game/Ash/Core/BP_AshPlayerState`, `/Game/Ash/Items/BP_AshGrave`
- Modify (Editor): `/Game/Ash/Core/BP_AshGameMode` (`PlayerStateClass`), `/Game/Ash/Characters/Player/BP_AshPlayerCharacter` (Überschreibungen `MakeDeathLoot`, `AddRespawnItems_BPI`, neu `AshAfterRespawn`)

**Interfaces:**
- Consumes: Vorabtest (a) Elternklasse, (b) `AfterRespawnDelay`, (c) Überschreibbarkeit, (d) Bauteil-/Dispatcher-Namen und Item-Typ, (i) Python-Ausrüstweg.
- Produces:
  - `BP_AshPlayerState`: `AshGraves` (Array<Actor>, nur Server), `AshGraveLocation` (Vector, Replicated), `bAshHasGrave` (bool, Replicated), `AshKeptEquipment` (Array<Item-Typ aus (d)>, nur Server); Funktionen `AddGrave(Grave: Actor)`, `RemoveGrave(Grave: Actor)`, `RefreshNewestGrave()`, `NoteDeath(Items)` (Server, beim Tod: Ausrüstung merken; Task 3 ergänzt die Schlafplatz-Prüfung), `TakeKeptEquipment() -> Items`.
  - `BP_AshGrave` (Kind `BP_LootContainer`): `OwnerState` (PlayerState), `AshInit(Owner: PlayerState)`, `AshCheckEmpty()`.
  - `BP_AshPlayerCharacter.AshNoteDeath()` (Server, aus `MakeDeathLoot`), `BP_AshPlayerCharacter.AshAfterRespawn()` (Server) – Task 3 hängt den Aufwachpunkt an; Tuning-Variable `AfterRespawnDelay` (float, Kategorie `Ash|Tuning`).
  - `add_tod_grab.mjs <Schritt …>` mit Schritten `grab`, `aufwachen`, `boden`, `eigenbeschuss`, `anzeige`; `setup_tod_grab.py [Teil …]` mit Teilen `grab`, `aufwachen`, `boden`, `anzeige` (ohne Teil: alle; idempotent); `check_tod_grab.py <Teil>`, Tag `ASH-TODGRAB`.

- [ ] **Step 1: Prüfung `grab` schreiben (rot zuerst)**

`Tools/check_tod_grab.py` – Gerüst mit Teilen; Teil `grab` mit 1 Spieler:

```python
# Prüfung Paket 7e (Plan docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md). Teile:
#   grab        (1 Spieler) Tod -> BP_AshGrave am Todesort mit Inventar + Schnellleiste, Ausrüstung bleibt, zweiter Tod = zweites
#               Grab, Marke = neuestes; leeres Inventar -> kein Grab
#   aufwachen   (1 Spieler) Aufwachen an Schlafrolle / Bett / Startpunkt, verschwundener Aufwachpunkt -> Startpunkt
#   boden       (2 Spieler) am Boden, Aufheben durch E-Halten, Loslassen, Ablauf -> Tod, niemand hilft -> sofort Tod
#   eigenbeschuss (2 Spieler) kein Schaden zwischen Mitspielern, Banditen-Schaden bleibt
#   anzeige     (1 Spieler) Am-Boden-Anzeige, Todesbildschirm-Texte, Grab-Marke auf Kompass und Karte
#   netz        (2 Spieler) Gast stirbt 300 m vom Host: Marke beim Gast, Text, „Alles nehmen“ -> Marke weg
# Aufruf: Tools/run_check.sh "Tools/check_tod_grab.py <Teil>" ASH-TODGRAB   (Editor offen, kein Play, L_AshTests geladen)
import json, re, sys, unreal

TAG = "ASH-TODGRAB"
PART = sys.argv[1] if len(sys.argv) > 1 else "grab"
MAP = "/Game/Ash/Dev/Maps/L_AshTests"
TWO = PART in ("boden", "eigenbeschuss", "netz")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: bitte erst {MAP} laden (die Prüfung lädt keine Karte)")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2 if TWO else 1})))
# Klassen VOR dem Play laden (EditorAssetLibrary antwortet im Play nicht)
PLAYER = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
GRAVE = unreal.load_asset("/Game/Ash/Items/BP_AshGrave").generated_class() if unreal.EditorAssetLibrary.does_asset_exist("/Game/Ash/Items/BP_AshGrave") else None
LOOT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer").generated_class()
TOD_ROOM = unreal.Vector(3800, -2600, 120)
st = {"t": 0.0, "i": 0, "errs": [], "m": {}}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def ok(cond, label, detail=""):
    print(f"{TAG} {'ok ' if cond else 'NEIN'} {label} {detail}")
    if not cond:
        err(f"{label} {detail}")


def srv():
    return [w for w in unreal.EditorLevelLibrary.get_pie_worlds(False) if unreal.GameplayStatics.get_game_mode(w)][0]


def cli():
    return [w for w in unreal.EditorLevelLibrary.get_pie_worlds(False) if not unreal.GameplayStatics.get_game_mode(w)][0]


def host(w=None):
    return unreal.GameplayStatics.get_player_controller(w or srv(), 0).get_controlled_pawn()


def mate():
    # Figur des Mitspielers in der Server-Welt
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(srv(), PLAYER) if not p.is_locally_controlled()
            and p.get_editor_property("IsAlive")][0]


def comp(actor, name):
    return [c for c in actor.get_components_by_class(unreal.ActorComponent) if c.get_name() == name][0]


def rows(container, n=40):
    out = []
    for k in range(n):
        try:
            m = re.search(r'RowName="([^"]*)"', container.call_method("GetItem", (k,)).export_text())
        except Exception:
            break
        if m and m.group(1) != "None":
            out.append(m.group(1))
    return out


def containers(pawn):
    # Reihenfolge laut Vorabtest (i): Inventar, Ausrüstung, Schnellleiste
    inv, equip, hot = pawn.call_method("GetPlayerContainers_BPI")
    return inv, equip, hot


def give(pawn, item, n=1):
    comp(pawn, "AshWater").call_method("DebugGiveItem", (item, n))


def graves(w=None):
    return list(unreal.GameplayStatics.get_all_actors_of_class(w or srv(), GRAVE)) if GRAVE else []


def kill(pawn):
    st["m"]["dead"] = pawn
    pawn.call_method("ChangeHealth", (-100000.0, False, None))


def player_state(pawn):
    return pawn.get_editor_property("player_state")


# ---------- Teil grab ----------
def g_prepare():
    p = host()
    p.set_actor_location(TOD_ROOM, False, True)
    inv, equip, hot = containers(p)
    give(p, "Ash_Wood_Oak", 3)
    give(p, "Ash_Cloth_Linen_Body", 1)
    give(p, "Ash_Bandage", 1)
    r = rows(inv)
    equip.call_method("TryAddItemFromContainer", (inv, r.index("Ash_Cloth_Linen_Body"), True))
    hot.call_method("TryAddItemFromContainer", (inv, rows(inv).index("Ash_Bandage"), True))
    st["m"]["equip"] = rows(equip)
    print(f"{TAG} vorher Inventar {rows(inv)} Ausrüstung {rows(equip)} Schnellleiste {rows(hot)}")
    ok("Ash_Cloth_Linen_Body" in st["m"]["equip"], "Vorbereitung: Leinenhemd angelegt")


def g_kill():
    st["m"]["pos"] = host().get_actor_location()
    kill(host())


def g_grave1():
    gs = graves()
    ok(len(gs) == 1, "erster Tod: genau ein BP_AshGrave", f"({len(gs)}, ESRPG-Säcke {len(unreal.GameplayStatics.get_all_actors_of_class(srv(), LOOT)) - len(gs)})")
    if not gs:
        return
    g = gs[0]
    st["m"]["g1"] = g
    d = (g.get_actor_location() - st["m"]["pos"]).length()
    ok(d < 150.0, "Grab am Todesort", f"({d:.0f} cm)")
    c = g.get_components_by_class(unreal.ActorComponent)
    inside = [r for cc in c if "Container" in cc.get_class().get_name() for r in rows(cc)]
    ok("Ash_Wood_Oak" in inside and "Ash_Bandage" in inside, "Grab enthält Inventar + Schnellleiste", str(inside))
    ok("Ash_Cloth_Linen_Body" not in inside, "Ausrüstung nicht im Grab", str(inside))
    ps = player_state(st["m"]["dead"])
    ok(ps.get_editor_property("bAshHasGrave"), "PlayerState: bAshHasGrave")
    gl = ps.get_editor_property("AshGraveLocation")
    ok((gl - g.get_actor_location()).length() < 1.0, "PlayerState: AshGraveLocation = Grab")


def g_after1():
    p = host()
    ok(p != st["m"]["dead"], "wieder aufgewacht (neue Figur)")
    inv, equip, hot = containers(p)
    ok("Ash_Cloth_Linen_Body" in rows(equip), "Ausrüstung nach dem Tod noch angelegt", str(rows(equip)))
    ok("Ash_Wood_Oak" not in rows(inv), "Inventar ohne die Grab-Sachen", str(rows(inv)))


def g_kill_empty():
    # Review Focus 2: Tod mit leerem Inventar/leerer Schnellleiste -> kein neues Grab, Marke bleibt beim ersten Grab
    p = host()
    inv, equip, hot = containers(p)
    for c in (inv, hot):
        c.call_method("ClearItems")
    st["m"]["pos"] = p.get_actor_location()
    kill(p)


def g_after_empty():
    ok(len(graves()) == 1, "Tod ohne Inventar: kein zweites Grab", f"({len(graves())})")
    ps = player_state(host())
    ok(ps.get_editor_property("bAshHasGrave"), "Marke bleibt beim ersten Grab")


def g_kill2():
    p = host()
    p.set_actor_location(TOD_ROOM + unreal.Vector(400, 0, 0), False, True)
    give(p, "Ash_Stick", 2)
    st["m"]["pos"] = p.get_actor_location()
    kill(p)


def g_grave2():
    gs = graves()
    ok(len(gs) == 2, "zweiter Tod: altes Grab bleibt, neues dazu", f"({len(gs)})")
    ps = player_state(st["m"]["dead"])
    newest = [g for g in gs if g != st["m"].get("g1")]
    if newest:
        ok((ps.get_editor_property("AshGraveLocation") - newest[0].get_actor_location()).length() < 1.0, "Marke zeigt das neueste Grab")
        # neuestes leeren -> Marke springt auf das alte Grab
        cont = [c for c in newest[0].get_components_by_class(unreal.ActorComponent) if "Container" in c.get_class().get_name()][0]
        cont.call_method("ClearItems")      # löst über den Dispatcher AshCheckEmpty aus (Grab verschwindet)
        try:
            newest[0].call_method("AshCheckEmpty")   # falls ClearItems den Dispatcher nicht auslöst
        except Exception:
            pass


def g_after_take():
    ps = player_state(host())
    ok(ps.get_editor_property("bAshHasGrave") and st["m"].get("g1") is not None and
       (ps.get_editor_property("AshGraveLocation") - st["m"]["g1"].get_actor_location()).length() < 1.0,
       "neuestes Grab geleert -> Marke zeigt das ältere")


PARTS = {
    # Wiedereinstieg macht der Todesbildschirm nach 13 s selbst (kein Respawn von Hand: das Menü bliebe offen und weckte später
    # ein zweites Mal); darum je Tod mindestens 14 s warten
    "grab": [(8.0, g_prepare), (9.0, g_kill), (11.0, g_grave1), (24.0, g_after1),
             (25.0, g_kill_empty), (27.0, g_after_empty), (40.0, g_kill2), (42.0, g_grave2),
             (43.0, g_after_take), (44.0, None)],
}
STEPS = PARTS[PART]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": BEFORE})))
            print(f"{TAG} {PART}: {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'}")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        if fn:
            fn()
        else:
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme in {getattr(fn, '__name__', fn)}: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


if PART in ("grab",) and GRAVE is None:
    err("BP_AshGrave fehlt")
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": BEFORE})))
    print(f"{TAG} FAILED")
else:
    les.editor_request_begin_play()
    h = unreal.register_slate_post_tick_callback(tick)
    print(f"{TAG} {PART} gestartet")
```

Hinweis: die Namen `GetPlayerContainers_BPI`, `ClearItems`, `Items`-Leser und die Behälter-Bauteil-Erkennung („Container“ im Klassennamen) laut Vorabtest (d)/(i) anpassen; Abweichungen ins Ledger.

- [ ] **Step 2: Prüfung laufen lassen – muss scheitern**

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py grab" ASH-TODGRAB`
Expected: `ASH-TODGRAB FEHLER BP_AshGrave fehlt` und `ASH-TODGRAB FAILED`.

- [ ] **Step 3: Einricht-Skript `setup_tod_grab.py` (Teil `grab`)**

```python
# Paket 7e (Plan docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md): legt die Ash-Assets für Tod/Grab an und setzt Werte.
# Teile: grab, aufwachen, boden, anzeige (ohne Angabe: alle). Mehrfach ausführbar; speichert nur eigene Assets. Logik: add_tod_grab.mjs.
# Aufruf: "<Engine-Python>" Tools/ue_remote.py "G:/Game/Tools/setup_tod_grab.py [Teil …]" --project Ash --timeout 300  (kein Play!)
import sys, unreal

TAG = "ASH-TODSETUP"
PARTS = [a for a in sys.argv[1:] if not a.startswith("--")] or ["grab", "aufwachen", "boden", "anzeige"]
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal, bel = unreal.EditorAssetLibrary, unreal.BlueprintEditorLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
SAVE = []
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
PSTATE = "/Game/Ash/Core/BP_AshPlayerState"
GRAVE = "/Game/Ash/Items/BP_AshGrave"
GAMEMODE = "/Game/Ash/Core/BP_AshGameMode"
# Vorabtest (a): Elternklasse des PlayerState; (d): Item-Struktur der Grab-Liste
PSTATE_PARENT = "/Game/EasySurvivalRPG/Blueprints/Game/BP_PlayerState"   # <- Pfad aus dem Vorabtest (a) eintragen
ITEM_STRUCT = "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_ItemData.STR_ItemData"   # <- laut Vorabtest (d)
GRAVE_MESH = "/Game/Vendor/Modular_MedievalTown_WI/Meshes/Props/SM_BurlapBag_Dirty"   # Annahme 1


# Pin-Typen wie Tools/setup_windows.py (Z. 41–59, dort erprobt)
def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


def obj(cls):
    return f'(PinCategory="object",PinSubCategoryObject="{cls}")'


def struct(path):
    return f'(PinCategory="struct",PinSubCategoryObject="{path}")'


def array(t):
    return t[:-1] + ",ContainerType=Array)"


BOOL, INT, FLOAT = '(PinCategory="bool")', '(PinCategory="int")', '(PinCategory="real",PinSubCategory="double")'
VEC = struct("/Script/CoreUObject.Vector")
ACTOR, PSTATE_T = obj("/Script/Engine.Actor"), obj("/Script/Engine.PlayerState")
CONTROLLER, PCON = obj("/Script/Engine.Controller"), obj("/Script/Engine.PlayerController")
ITEMS = array(struct(ITEM_STRUCT))


def child(path, parent):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_class(None, parent) if parent.startswith("/Script")
                              else unreal.load_asset(parent).generated_class())
        tools.create_asset(path.rsplit("/", 1)[1], path.rsplit("/", 1)[0], None, f)
        print(f"{TAG} angelegt {path}")
    SAVE.append(path)
    return unreal.load_asset(path)


def ensure_vars(bp, items):
    have = [str(n) for n in bel.list_member_variable_names(bp)]
    for name, t in items:
        if name not in have and not bel.add_member_variable(bp, name, pin(t)):
            raise RuntimeError(f"{TAG}: Variable {bp.get_name()}.{name} nicht angelegt")


def ensure_functions(bp, funcs):
    for name, ins, outs in funcs:
        if bel.find_graph(bp, name):
            continue
        ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(bp, name))
        for n, t in ins:
            ed.add_graph_input_parameter(n, pin(t))
        for n, t in outs:
            ed.add_graph_output_parameter(n, pin(t))
        print(f"{TAG} Funktion {bp.get_name()}.{name}")


def defaults(path, values):
    cdo = unreal.get_default_object(unreal.load_asset(path).generated_class())
    for k, v in values.items():
        cdo.set_editor_property(k, v)


if "grab" in PARTS:
    ps = child(PSTATE, PSTATE_PARENT)
    ensure_vars(ps, [("AshGraves", array(ACTOR)), ("AshGraveLocation", VEC), ("bAshHasGrave", BOOL), ("AshKeptEquipment", ITEMS)])
    ensure_functions(ps, [("AddGrave", [("Grave", ACTOR)], []), ("RemoveGrave", [("Grave", ACTOR)], []), ("RefreshNewestGrave", [], []),
                          ("NoteDeath", [("Items", ITEMS)], []), ("TakeKeptEquipment", [], [("Items", ITEMS)])])
    bel.compile_blueprint(ps)
    gm_cdo = unreal.get_default_object(unreal.load_asset(GAMEMODE).generated_class())
    gm_cdo.set_editor_property("player_state_class", ps.generated_class())
    bel.compile_blueprint(unreal.load_asset(GAMEMODE))
    SAVE.append(GAMEMODE)

    gr = child(GRAVE, "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer")
    ensure_vars(gr, [("OwnerState", PSTATE_T)])
    ensure_functions(gr, [("AshInit", [("Owner", PSTATE_T)], []), ("AshCheckEmpty", [], [])])
    bel.compile_blueprint(gr)
    # Modell am geerbten Bauteil des KINDES setzen (nie die Eltern-Vorlage): Outer muss die Kindklasse sein
    MESH_COMP = "StaticMesh"   # <- Bauteil-Name laut Vorabtest (d)
    for hnd in sds.k2_gather_subobject_data_for_blueprint(gr):
        obj = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(hnd), gr)
        if obj and obj.get_name().replace("_GEN_VARIABLE", "") == MESH_COMP:
            if obj.get_outer() != gr.generated_class() and gr.generated_class().get_name() not in obj.get_path_name():
                raise RuntimeError(f"{TAG}: {MESH_COMP} gehört nicht zum Kind – Abbruch")
            obj.set_editor_property("static_mesh", unreal.load_asset(GRAVE_MESH))
    defaults(GRAVE, {"ContainerName": unreal.Text("Grab"), "DestroyTime": 31536000.0})   # Annahme 2: bleibt, bis es leer ist
    bel.compile_blueprint(gr)

    ch = unreal.load_asset(PLAYER)
    ensure_vars(ch, [("AfterRespawnDelay", FLOAT)])
    ensure_functions(ch, [("AshAfterRespawn", [], []), ("AshNoteDeath", [], [])])
    bel.compile_blueprint(ch)
    defaults(PLAYER, {"AfterRespawnDelay": 0.2})   # <- 0.0, wenn Vorabtest (b): PlayerState beim Aufruf gesetzt
    SAVE.append(PLAYER)

for path in dict.fromkeys(SAVE):
    a = unreal.load_asset(path)
    a.modify()
    if not eal.save_loaded_asset(a, only_if_is_dirty=False):
        raise RuntimeError(f"{TAG}: {path} nicht gespeichert")
print(f"{TAG} fertig: {PARTS}, gespeichert {[p.rsplit('/', 1)[1] for p in dict.fromkeys(SAVE)]}")
```

Die mit `# <-` markierten Werte setzt der Bauer aus dem Vorabtest, **bevor** er das Skript zum ersten Mal laufen lässt. Kategorie `Ash|Tuning` für `AfterRespawnDelay` setzt `add_tod_grab.mjs` (`set_variable_category`); Replikation von `AshGraveLocation`/`bAshHasGrave` ebenso (Step 4).

Run: `"/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Tools/setup_tod_grab.py grab" --project Ash --timeout 300`
Expected: `ASH-TODSETUP fertig: ['grab'], gespeichert ['BP_AshPlayerState', 'BP_AshGameMode', 'BP_AshGrave', 'BP_AshPlayerCharacter']`

- [ ] **Step 4: Logik `add_tod_grab.mjs` (Schritt `grab`)**

Kopf (MCP-Verbindung, `call`, `writeFn`, `ensureVars`, `compile`) **wörtlich aus `Tools/archiv-altes-ash/add_combat.mjs` Z. 6–68** übernehmen (Präfix `ASH-TODGRAB` statt `ASH-COMBAT`), dazu `wireEvent` aus `Tools/archiv-altes-ash/add_paket6.mjs` (`wireInteract`, Z. 826–837; dort `TryInteract_BPI` durch den Ereignisnamen-Parameter ersetzen). Dann:

```js
// Paket 7e Tod, Grab, Wiederbeleben (Plan docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md): Blueprint-Logik per DSL.
// Schritte (Argumente): grab aufwachen boden eigenbeschuss anzeige (ohne Argument: alle, in dieser Reihenfolge).
// Editor offen, kein Play. Vorher Tools/setup_tod_grab.py (Assets, Variablen, Funktionsköpfe). Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_tod_grab.mjs grab
// Überschreibungen von ESRPG-Funktionen sind vollständige Kopien (DSL kann keinen Eltern-Aufruf): bei ESRPG-Update abgleichen.
const STEPS = process.argv.slice(2).length ? process.argv.slice(2) : ["grab", "aufwachen", "boden", "eigenbeschuss", "anzeige"];
const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const PS = "/Game/Ash/Core/BP_AshPlayerState.BP_AshPlayerState";
const PS_C = `${PS}_C`;
const GRAVE = "/Game/Ash/Items/BP_AshGrave.BP_AshGrave";
const GRAVE_C = `${GRAVE}_C`;
const CAST_PS = (x, body, fail = "") => `(bind ps (Utilities|Casting|CastToBP_AshPlayerState :Object ${x})
    (:then
      ${body})
    (:CastFailed ${fail}))`;

if (STEPS.includes("grab")) {
  await ensureVars(PS, [["AshGraveLocation", "vector", { rep: "Replicated" }], ["bAshHasGrave", "bool", { rep: "Replicated" }]]);
  await ensureVars(CH, [["AfterRespawnDelay", "float", { category: "Ash|Tuning" }]]);

  await writeFn(PS, "RefreshNewestGrave", [], `(fn RefreshNewestGrave ()
  ; Server: Marke = neuestes noch vorhandenes Grab (letzter gültiger Eintrag); keins -> keine Marke
  (Variables|Default|SetbAshHasGrave false)
  (for g (Variables|Default|GetAshGraves)
    (if (Utilities|IsValidClass (Utilities|GetClass g))
      (Variables|Default|SetAshGraveLocation (Transformation|GetActorLocation :self g))
      (Variables|Default|SetbAshHasGrave true))))`);
  await writeFn(PS, "AddGrave", [], `(fn AddGrave (Grave)
  (Utilities|Array|Add (Variables|Default|GetAshGraves) Grave)
  (CallFunction|RefreshNewestGrave))`);
  await writeFn(PS, "RemoveGrave", [], `(fn RemoveGrave (Grave)
  (Utilities|Array|RemoveItem (Variables|Default|GetAshGraves) Grave)
  (CallFunction|RefreshNewestGrave))`);
  await writeFn(PS, "NoteDeath", [], `(fn NoteDeath (Items)
  ; Server, beim Tod (MakeDeathLoot): Ausrüstung merken. Schritt aufwachen schreibt diese Funktion mit Schlafplatz-Prüfung neu.
  (Variables|Default|SetAshKeptEquipment Items))`);
  await writeFn(PS, "TakeKeptEquipment", [], `(fn TakeKeptEquipment ()
  ; einmal abholen: danach leer (zweiter Wiedereinstieg ohne Tod gibt nichts doppelt)
  (bind items (Variables|Default|GetAshKeptEquipment))
  (bind copy (Utilities|Array|Append(Copy) items))
  (Utilities|Array|Clear (Variables|Default|GetAshKeptEquipment))
  (return copy))`);
  await compile(PS);

  await writeFn(GRAVE, "AshCheckEmpty", [], `(fn AshCheckEmpty ()
  ; Server: Grab leer -> beim Besitzer austragen (Marke springt auf das ältere Grab) und verschwinden
  (bind left (Container|Items|GetValidItems (Variables|Default|GetContainerComponent)))
  (if (not (Utilities|Array|IsValidIndex left 0))
    ; erst zerstören, dann austragen: RefreshNewestGrave zählt ein Grab im Abbau schon nicht mehr (IsValid = false)
    (Actor|DestroyActor :self self)
    ${CAST_PS("(Variables|Default|GetOwnerState)", "(Class|BPAshPlayerState|RemoveGrave :self ps :Grave self)")}))`);
  await writeFn(GRAVE, "AshInit", [], `(fn AshInit (Owner)
  ; Server, direkt nach dem Anlegen (MakeDeathLoot): Besitzer merken, bei jeder Inhaltsänderung prüfen, ob leer
  (Variables|Default|SetOwnerState Owner)
  (Bindings|BindEventtoOnContainerUpdated (Variables|Default|GetContainerComponent) (EventDispatchers|CreateEvent :FunctionName "AshCheckEmpty"))
  ${CAST_PS("Owner", "(Class|BPAshPlayerState|AddGrave :self ps :Grave self)")})`);
  await compile(GRAVE);

  await writeFn(CH, "MakeDeathLoot", [], `(fn MakeDeathLoot ()
  ; Kopie ESRPG BP_Character_Player.MakeDeathLoot (Stand V5, 10.10.2026), bei ESRPG-Update abgleichen. Ash 7e: nur Inventar +
  ; Schnellleiste ins Grab (BP_AshGrave statt BP_LootContainer), Ausrüstung bleibt: sie wandert an den PlayerState und kommt beim
  ; Wiedereinstieg zurück (AshAfterRespawn). Leeres Inventar + leere Schnellleiste -> kein Grab.
  (Interactions|Base|DropUsableItem)
  (CallFunction|AshNoteDeath)
  (bind items (Variables|Default|SetLocalItems (Container|Items|GetValidItems (Variables|Default|GetInventoryContainer))))
  (Utilities|Array|AppendArray items (Container|Items|GetValidItems (Variables|Default|GetHotbarContainer)))
  (if (Utilities|Array|IsValidIndex items 0)
    (bind grave (Game|SpawnActorBPAshGrave "${GRAVE_C}" (Transformation|GetActorTransform) "AlwaysSpawn" "OverrideRootScale" 0 0))
    (LootContainer|AddRealItemsToContainer grave (Variables|Default|GetLocalItems))
    (Bindings|UnbindallEventsfromOnEquipmentChanged (Variables|Default|GetEquipmentContainer))
    (Container|Items|ClearItems (Variables|Default|GetInventoryContainer))
    (Class|BPAshGrave|AshInit :self grave :Owner (Pawn|GetPlayerState))))`);

  await writeFn(CH, "AshNoteDeath", [], `(fn AshNoteDeath ()
  ; Server, beim Tod: Ausrüstung (und ab Task 3 den Schlafplatz) am PlayerState festhalten – er überlebt den Tod
  ${CAST_PS("(Pawn|GetPlayerState)", "(Class|BPAshPlayerState|NoteDeath :self ps :Items (Container|Items|GetValidItems (Variables|Default|GetEquipmentContainer)))")})`);

  await writeFn(CH, "AddRespawnItems_BPI", [], `(fn AddRespawnItems_BPI ()
  ; Kopie ESRPG BP_Character_Player.AddRespawnItems_BPI (Stand V5, 10.10.2026), bei ESRPG-Update abgleichen. Ash 7e: danach
  ; AshAfterRespawn (Ausrüstung aus dem Tod zurück, Aufwachpunkt) nach AfterRespawnDelay.
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshAfterRespawn" :Time (Math|Float|Max(Float) (Variables|Ash|Tuning|GetAfterRespawnDelay) 0.01) :bLooping false)
  (if (Variables|Settings|Customization|GetClearItemsonRespawn)
    (Container|Items|ClearItems (Variables|Default|GetInventoryContainer))
    (bind (_useinstance _inventoryitems _equipmentitems _hotbaritems) (Interfaces|BPIGameInstance|Game|GetCharacterRespawnItems_BPI (Game|GetGameInstance)))
    (bind (kitInv kitEquip kitHot) (ItemsLibrary|Utility|MakeItems|MakeStartingEquipment (Variables|Settings|Customization|GetRespawnEquipmentHandle)))
    (Container|Items|TryAddItems (Variables|Default|GetInventoryContainer) (select _useinstance _inventoryitems kitInv))
    (Container|Items|TryAddItems (Variables|Default|GetEquipmentContainer) (select _useinstance _equipmentitems kitEquip))
    (Container|Items|TryAddItems (Variables|Default|GetHotbarContainer) (select _useinstance _hotbaritems kitHot))
    (return true)
    (else
      (return true))))`);

  await writeFn(CH, "AshAfterRespawn", [], `(fn AshAfterRespawn ()
  ; Server, kurz nach dem Wiedereinstieg: gemerkte Ausrüstung zurück (ersetzt die Grundausstattungs-Ausrüstung).
  ; Task 3 hängt hier den Aufwachpunkt an (CallFunction|AshMoveToWakeSpot).
  ${CAST_PS("(Pawn|GetPlayerState)", `(bind kept (Class|BPAshPlayerState|TakeKeptEquipment :self ps))
      (if (Utilities|Array|IsValidIndex kept 0)
        (Container|Items|ClearItems (Variables|Default|GetEquipmentContainer))
        (Container|Items|TryAddItems (Variables|Default|GetEquipmentContainer) kept))`)})`);
  await compile(CH);
}
```

Knotennamen, die der Vorabtest anders meldet (Dispatcher `OnContainerUpdated`, `ContainerComponent`, `SpawnActorBPAshGrave`, `AddRealItemsToContainer`, `GetPlayerState`), vor dem Lauf ersetzen; die DSL-Fehlermeldung von `write_graph_dsl` nennt den falschen Knoten. Bei `Parent`-Knoten im Originalgraphen der Kopie ist der Plan falsch – Abbruch und im Ledger melden.

Run: `MSYS_NO_PATHCONV=1 node Tools/add_tod_grab.mjs grab`, danach `setup_tod_grab.py grab` (speichert).
Expected: `ASH-TODGRAB BP_AshPlayerCharacter kompiliert`, keine Warnung „Parent“.

- [ ] **Step 5: Prüfung laufen lassen – muss bestehen**

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py grab" ASH-TODGRAB`
Expected: alle Zeilen `ok`, `ASH-TODGRAB PASSED`. Danach Gegenprobe ESRPG-Tod unverändert: `bash Tools/run_check.sh Tools/archiv-altes-ash/check_tod_zweimal.py ASH-TOD2` → `ASH-TOD2 PASSED`.

- [ ] **Step 6: Commit**

```bash
git add Tools/setup_tod_grab.py Tools/add_tod_grab.mjs Tools/check_tod_grab.py Ash/Content/Ash/Core/BP_AshPlayerState.uasset Ash/Content/Ash/Core/BP_AshGameMode.uasset Ash/Content/Ash/Items/BP_AshGrave.uasset Ash/Content/Ash/Characters/Player/BP_AshPlayerCharacter.uasset
git commit -m "Paket 7e Task 2: Grab-Regel – Inventar + Schnellleiste ins BP_AshGrave, Ausrüstung bleibt (BP_AshPlayerState merkt sie), neuestes Grab als replizierter Ort; check_tod_grab grab PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 3: Aufwachpunkt (Bett, Schlafrolle, sonst Startpunkt)

**Files:**
- Modify: `Tools/setup_tod_grab.py` (Teil `aufwachen`), `Tools/add_tod_grab.mjs` (Schritt `aufwachen`), `Tools/check_tod_grab.py` (Teil `aufwachen`)
- Modify: `Tools/archiv-altes-ash/add_paket6.mjs` (nur Kommentar über `StartSleep`: „ACHTUNG: Tools/add_tod_grab.mjs aufwachen schreibt StartSleep neu – nach einem Lauf dieses Skripts add_tod_grab.mjs aufwachen wieder ausführen“)
- Modify (Editor): `BP_AshPlayerState`, `BP_AshPlayerCharacter`, `/Game/Ash/Systems/Survival/AC_AshFatigue` (`StartSleep`)

**Interfaces:**
- Consumes: `BP_AshPlayerCharacter.AshAfterRespawn()` (Task 2).
- Produces: `BP_AshPlayerState.NoteDeath(Items)` neu (ruft zusätzlich `CheckWakeSpot`), `AshAfterRespawn` neu (ruft `AshMoveToWakeSpot`); `BP_AshPlayerState`: `AshWakeSpot` (Actor, nur Server), `AshWakeLocation` (Vector, Replicated), `AshWakeKind` (int, Replicated; 0 = Startpunkt, 1 = Bett, 2 = Schlafrolle); `SetWakeSpot(Spot: Actor)`, `CheckWakeSpot()`. `BP_AshPlayerCharacter.AshMoveToWakeSpot()`. Task 6 liest `AshWakeKind`/`AshWakeLocation`.

- [ ] **Step 1: Prüfteil `aufwachen` (rot zuerst)**

In `check_tod_grab.py` ergänzen (vor `PARTS`):

```python
FATIGUE_NAME = "AshFatigue"


def label(name):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(srv(), unreal.Actor) if a.get_actor_label() == name][0]


def sleep_at(name):
    def f():
        p, bed = host(), label(name)
        p.set_actor_location(bed.get_actor_location() + unreal.Vector(0, 150, 100), False, True)
        fat = comp(p, FATIGUE_NAME)
        fat.call_method("ToggleSleep", (bed, 1.0))     # hinlegen (Server)
        st["m"]["spot"] = bed
    return f


def wake_up():
    comp(host(), FATIGUE_NAME).call_method("ToggleSleep", (st["m"]["spot"], 1.0))   # aufstehen


def kill_far():
    p = host()
    p.set_actor_location(TOD_ROOM, False, True)
    kill(p)


def woke_near(what, max_cm):
    def f():
        p = host()
        if what == "start":
            starts = list(unreal.GameplayStatics.get_all_actors_of_class(srv(), unreal.PlayerStart))
            d = min((p.get_actor_location() - s.get_actor_location()).length() for s in starts)
        else:
            d = (p.get_actor_location() - st["m"]["spot"].get_actor_location()).length()
        kind = player_state(p).get_editor_property("AshWakeKind")
        ok(d <= max_cm, f"aufgewacht bei {what}", f"({d:.0f} cm, AshWakeKind {kind})")
    return f


def kind_is(k):
    def f():
        ok(player_state(host()).get_editor_property("AshWakeKind") == k, f"AshWakeKind = {k}",
           str(player_state(host()).get_editor_property("AshWakeKind")))
    return f


def remove_spot():
    # Review Focus 1: Schlafrolle nach dem Schlafen weg (aufgenommen) -> Startpunkt
    st["m"]["spot"].call_method("K2_DestroyActor")
```

und in `PARTS`:

```python
    "aufwachen": [(8.0, woke_near("start", 400)), (8.5, kind_is(0)),
                  (9.0, sleep_at("Ash_Test_P6_Schlafrolle")), (11.0, wake_up), (11.5, kind_is(2)), (12.0, kill_far),
                  (27.0, woke_near("schlafrolle", 300)),                                   # Todesbildschirm weckt nach 13 s
                  (28.0, sleep_at("Ash_Test_P6_Bett")), (30.0, wake_up), (30.5, kind_is(1)), (31.0, kill_far),
                  (46.0, woke_near("bett", 300)),
                  (47.0, sleep_at("Ash_Test_P6_Schlafrolle")), (49.0, wake_up), (49.5, remove_spot), (50.0, kill_far),
                  (51.0, kind_is(0)), (65.0, woke_near("start", 400)), (66.0, None)],
```

(Bett: ESRPG verlangt Besitz zum Schlafen – `ToggleSleep` direkt am Bauteil umgeht `AshBedInteract`; das Bett wird hier nur als Ort gebraucht.)

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py aufwachen" ASH-TODGRAB`
Expected: `FAILED` mit `NEIN AshWakeKind = 2` (Variable fehlt → Ausnahme oder 0).

- [ ] **Step 2: Variablen und Funktionsköpfe (`setup_tod_grab.py` Teil `aufwachen`)**

```python
if "aufwachen" in PARTS:
    ps = unreal.load_asset(PSTATE)
    ensure_vars(ps, [("AshWakeSpot", ACTOR), ("AshWakeLocation", VEC), ("AshWakeKind", INT)])
    ensure_functions(ps, [("SetWakeSpot", [("Spot", ACTOR)], []), ("CheckWakeSpot", [], [])])
    bel.compile_blueprint(ps)
    ch = unreal.load_asset(PLAYER)
    ensure_functions(ch, [("AshMoveToWakeSpot", [], [])])
    bel.compile_blueprint(ch)
    SAVE += [PSTATE, PLAYER, "/Game/Ash/Systems/Survival/AC_AshFatigue"]
```

Run: `… ue_remote.py "G:/Game/Tools/setup_tod_grab.py aufwachen" --project Ash --timeout 300` → `ASH-TODSETUP fertig: ['aufwachen'] …`

- [ ] **Step 3: Logik (`add_tod_grab.mjs` Schritt `aufwachen`)**

```js
if (STEPS.includes("aufwachen")) {
  const BEDROLL_C = "/Game/Ash/Items/BP_AshBedroll.BP_AshBedroll_C";
  const FATIGUE = "/Game/Ash/Systems/Survival/AC_AshFatigue.AC_AshFatigue";
  await ensureVars(PS, [["AshWakeLocation", "vector", { rep: "Replicated" }], ["AshWakeKind", "int", { rep: "Replicated" }]]);
  await writeFn(PS, "SetWakeSpot", [], `(fn SetWakeSpot (Spot)
  ; Server: zuletzt benutzter Schlafplatz (beim Hinlegen). Art: 2 = Schlafrolle, 1 = Bett
  (Variables|Default|SetAshWakeSpot Spot)
  (Variables|Default|SetAshWakeLocation (Transformation|GetActorLocation :self Spot))
  (Variables|Default|SetAshWakeKind (select (Utilities|ClassIsChildOf (Utilities|GetClass Spot) "${BEDROLL_C}") 2 1)))`);
  await writeFn(PS, "CheckWakeSpot", [], `(fn CheckWakeSpot ()
  ; Server: Schlafplatz abgebaut/aufgenommen -> Startpunkt (Art 0). Läuft beim Tod, damit der Todesbildschirm stimmt.
  (if (not (Utilities|IsValidClass (Utilities|GetClass (Variables|Default|GetAshWakeSpot))))
    (Variables|Default|SetAshWakeKind 0)))`);
  await compile(PS);

  // AC_AshFatigue.StartSleep (Original: Tools/archiv-altes-ash/add_paket6.mjs) + Aufwachpunkt merken
  await writeFn(FATIGUE, "StartSleep", [["Bed", { class: "/Script/Engine.Actor" }], ["Quality", "float"]], `(fn StartSleep (Bed Quality)
  (Variables|Default|SetSleepQuality Quality)
  (Variables|Default|SetSleepBed Bed)
  (Variables|Default|SetSleeping true)
  (Interfaces|BPIPlayerCharacter|Interactions|FallAsleepBPI(Message) :self (Components|GetOwner))
  (CallFunction|NotifyGameState :bNowSleeping true)
  ; Paket 7e: hier aufwachen nach dem Tod (zuletzt benutzter Schlafplatz)
  (bind pawn (Utilities|Casting|CastToPawn :Object (Components|GetOwner))
    (:then
      ${CAST_PS("(Class|Pawn|GetPlayerState :self pawn)", "(Class|BPAshPlayerState|SetWakeSpot :self ps :Spot Bed)")})
    (:CastFailed)))`);
  await compile(FATIGUE);

  await writeFn(CH, "AshMoveToWakeSpot", [], `(fn AshMoveToWakeSpot ()
  ; Server: Schlafplatz gültig -> 1 m daneben aufwachen, sonst am Startpunkt (FindPlayerStart), egal wo ESRPG uns hingesetzt hat
  ${CAST_PS("(Pawn|GetPlayerState)", `(Class|BPAshPlayerState|CheckWakeSpot :self ps)
      (bind spot (Class|BPAshPlayerState|GetAshWakeSpot :self ps))
      (if (> (Class|BPAshPlayerState|GetAshWakeKind :self ps) 0)
        (Transformation|SetActorLocation :self self :NewLocation (+ (+ (Transformation|GetActorLocation :self spot) (* (Transformation|GetActorRightVector :self spot) 100.0)) (Math|Vector|MakeVector 0.0 0.0 95.0)) :bSweep false :bTeleport true)
        (else
          (bind start (Game|FindPlayerStart :self (Game|GetGameMode) :Player (Pawn|GetController) :IncomingName ""))
          (Transformation|SetActorLocation :self self :NewLocation (+ (Transformation|GetActorLocation :self start) (Math|Vector|MakeVector 0.0 0.0 95.0)) :bSweep false :bTeleport true)))`)})`);

  // AshAfterRespawn um den Aufwachpunkt ergänzen (ganze Funktion neu, wie in Schritt grab + eine Zeile)
  await writeFn(CH, "AshAfterRespawn", [], `(fn AshAfterRespawn ()
  ; Server, kurz nach dem Wiedereinstieg: gemerkte Ausrüstung zurück, dann an den Aufwachpunkt (Paket 7e Task 2+3)
  ${CAST_PS("(Pawn|GetPlayerState)", `(bind kept (Class|BPAshPlayerState|TakeKeptEquipment :self ps))
      (if (Utilities|Array|IsValidIndex kept 0)
        (Container|Items|ClearItems (Variables|Default|GetEquipmentContainer))
        (Container|Items|TryAddItems (Variables|Default|GetEquipmentContainer) kept))
      (CallFunction|AshMoveToWakeSpot)`, "(CallFunction|AshMoveToWakeSpot)")})`);

  // beim Tod den Schlafplatz prüfen (Todesbildschirm liest AshWakeKind): NoteDeath aus Schritt grab um CheckWakeSpot erweitern
  await writeFn(PS, "NoteDeath", [], `(fn NoteDeath (Items)
  ; Server, beim Tod (MakeDeathLoot): Ausrüstung merken; Schlafplatz noch da? (sonst Startpunkt, Todesbildschirm liest AshWakeKind)
  (Variables|Default|SetAshKeptEquipment Items)
  (CallFunction|CheckWakeSpot))`);
  await compile(PS);
  await compile(CH);
}
```

In `Tools/archiv-altes-ash/add_paket6.mjs` über `writeFn(FATIGUE, "StartSleep"…` den ACHTUNG-Kommentar einfügen. Schritte von `add_tod_grab.mjs` laufen immer in der Reihenfolge `grab aufwachen boden eigenbeschuss anzeige` (spätere Schritte schreiben `NoteDeath`, `AshAfterRespawn` und `ChangeHealth` der früheren vollständig neu).

Run: `MSYS_NO_PATHCONV=1 node Tools/add_tod_grab.mjs grab aufwachen`, danach `setup_tod_grab.py aufwachen` (speichert).

- [ ] **Step 4: Prüfungen – müssen bestehen**

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py aufwachen" ASH-TODGRAB` → `PASSED`
Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py grab" ASH-TODGRAB` → `PASSED`
Run (Schlafen unverändert): `bash Tools/run_check.sh Tools/archiv-altes-ash/check_sleep_fade.py ASH-SLEEPFADE` (Tag laut Skriptkopf) → `PASSED`

- [ ] **Step 5: Commit**

```bash
git add Tools/setup_tod_grab.py Tools/add_tod_grab.mjs Tools/check_tod_grab.py Tools/archiv-altes-ash/add_paket6.mjs Ash/Content/Ash/Core/BP_AshPlayerState.uasset Ash/Content/Ash/Characters/Player/BP_AshPlayerCharacter.uasset Ash/Content/Ash/Systems/Survival/AC_AshFatigue.uasset
git commit -m "Paket 7e Task 3: Aufwachen am zuletzt benutzten Bett/Schlafrolle, sonst am Startpunkt (AshWakeKind/AshWakeLocation repliziert am PlayerState); check_tod_grab aufwachen PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 4: Am Boden und Wiederbeleben (Koop)

**Files:**
- Modify: `Tools/setup_tod_grab.py` (Teil `boden`), `Tools/add_tod_grab.mjs` (Schritt `boden`), `Tools/check_tod_grab.py` (Teil `boden`)
- Create (Editor): `/Game/Ash/Systems/Combat/AC_AshDowned` (Bauteil `AshDowned` an `BP_AshPlayerCharacter`)
- Modify (Editor): `BP_AshPlayerCharacter` (Überschreibungen `ChangeHealth`, `TryInteract`, `CheckCanInteract_BPI`, `GetInteractionText_BPI`; neu `AshHealthZero`, `AshNewHealth`)
- Modify: `Tools/ash_tables/ash_ui_strings.csv` (Zeile `downed_revive`)

**Interfaces:**
- Consumes: Vorabtest (e) Weg A/B, (f) Interaktions-Ziel, (g) Knotennamen.
- Produces: `AC_AshDowned` mit `bDowned` (bool, RepNotify), `DownedStart` (float, Replicated, Serverzeit), `ReviveProgress` (float 0–1, Replicated); Tuning `DownedSeconds` 30, `ReviveHoldSeconds` 3, `ReviveHealth` 0.25, `ReviveRange` 250, `PingInterval` 0.25, `PingTimeout` 0.5; Funktionen `CanGoDown() -> bool`, `EnterDowned(Instigator: Controller)`, `HelperPing(Helper: PlayerController)`, `ServerTick()`, `Revive()`, `Expire()`, `OnRep_bDowned()`, `ClientTick()`, `DebugHoldRevive(Seconds: float)`. Task 6 liest `bDowned`, `DownedStart`, `ReviveProgress`, `DownedSeconds`.

- [ ] **Step 1: Prüfteil `boden` (rot zuerst, 2 Spieler)**

In `check_tod_grab.py`:

```python
def downed(p):
    return comp(p, "AshDowned")


def b_setup():
    host().set_actor_location(TOD_ROOM, False, True)
    mate().set_actor_location(TOD_ROOM + unreal.Vector(150, 0, 0), False, True)


def b_fall(who):
    def f():
        p = host() if who == "host" else mate()
        st["m"]["down"] = p
        p.call_method("ChangeHealth", (-100000.0, False, None))
    return f


def b_is_down(expect, label_):
    def f():
        p = st["m"]["down"]
        d = downed(p)
        ok(d.get_editor_property("bDowned") == expect, label_, f"(bDowned {d.get_editor_property('bDowned')})")
    return f


def b_hold(seconds):
    # Helfer = der jeweils andere; DebugHoldRevive wirkt im Fenster des Helfers wie gehaltenes E (Blueprint-Timer -> Netzweg)
    def f():
        p = st["m"]["down"]
        helper_srv = mate() if p == host() else host()
        if helper_srv.is_locally_controlled():
            downed(helper_srv).call_method("DebugHoldRevive", (seconds,))
        else:
            cp = unreal.GameplayStatics.get_player_controller(cli(), 0).get_controlled_pawn()
            downed(cp).call_method("DebugHoldRevive", (seconds,))
    return f


def b_revived():
    p = st["m"]["down"]
    hp, mx = p.get_editor_property("Health"), p.get_editor_property("MaxHealth")
    ok(not downed(p).get_editor_property("bDowned") and p.get_editor_property("IsAlive"), "aufgehoben: steht wieder")
    ok(abs(hp - 0.25 * mx) < 1.0, "aufgehoben mit 25 % Leben", f"({hp:.0f}/{mx:.0f})")


def b_progress_zero():
    ok(downed(st["m"]["down"]).get_editor_property("ReviveProgress") == 0.0, "losgelassen: Fortschritt 0",
       str(downed(st["m"]["down"]).get_editor_property("ReviveProgress")))


def b_dead():
    p = st["m"]["down"]
    ok(not p.get_editor_property("IsAlive") and not downed(p).get_editor_property("bDowned"), "Zeit abgelaufen: tot")
    ok(len(graves()) >= 1, "Tod nach Ablauf: Grab angelegt")


def b_swim_or_alone():
    # Review Focus 4: der andere liegt selbst am Boden -> wer jetzt fällt, stirbt sofort
    p = mate() if st["m"]["down"] == host() else host()
    p.call_method("ChangeHealth", (-100000.0, False, None))
    ok(not downed(p).get_editor_property("bDowned") and not p.get_editor_property("IsAlive"), "niemand kann helfen: sofort Tod")
```

`PARTS["boden"]` (ein Lauf, ca. 95 s):

```python
    "boden": [(10.0, b_setup), (11.0, lambda: give(host(), "Ash_Wood_Oak", 1)), (12.0, b_fall("host")), (12.5, b_is_down(True, "Koop: am Boden statt Tod")),
              (13.0, b_hold(4.0)), (17.5, b_revived),                                     # Fall 1: aufheben
              (18.0, b_fall("host")), (18.5, b_hold(1.5)), (21.0, b_progress_zero),       # Fall 3: loslassen
              (21.5, b_is_down(True, "nach Loslassen weiter am Boden")),
              (52.0, b_dead),                                                            # Fall 2: 30 s abgelaufen (Start 18.0)
              (63.0, b_fall("mate")), (63.5, b_is_down(True, "Mitspieler am Boden")),     # Host wacht bei ~61 s auf (Todesbildschirm)
              (64.0, b_swim_or_alone), (66.0, None)],                                     # Fall 4                                     # Fall 4
```

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py boden" ASH-TODGRAB`
Expected: `FAILED` (`comp(p, "AshDowned")` → IndexError „Ausnahme …“).

- [ ] **Step 2: Bauteil anlegen (`setup_tod_grab.py` Teil `boden`)**

```python
if "boden" in PARTS:
    DOWNED = "/Game/Ash/Systems/Combat/AC_AshDowned"
    if not eal.does_asset_exist(DOWNED):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.ActorComponent)
        tools.create_asset("AC_AshDowned", "/Game/Ash/Systems/Combat", None, f)
    dn = unreal.load_asset(DOWNED)
    ensure_vars(dn, [("bDowned", BOOL), ("DownedStart", FLOAT), ("ReviveProgress", FLOAT), ("Helper", PCON),
                     ("HelperLastPing", FLOAT), ("LastInstigator", CONTROLLER), ("bAnyStanding", BOOL),
                     ("NextPing", FLOAT), ("DebugHoldUntil", FLOAT),
                     ("DownedSeconds", FLOAT), ("ReviveHoldSeconds", FLOAT), ("ReviveHealth", FLOAT), ("ReviveRange", FLOAT),
                     ("PingInterval", FLOAT), ("PingTimeout", FLOAT)])
    ensure_functions(dn, [("CanGoDown", [], [("bCan", BOOL)]), ("EnterDowned", [("Instigator", CONTROLLER)], []),
                          ("HelperPing", [("HelperPC", PCON)], []), ("ServerTick", [], []), ("Revive", [], []), ("Expire", [], []),
                          ("OnRep_bDowned", [], []), ("ClientTick", [], []), ("AshStartClientTick", [], []),
                          ("DebugHoldRevive", [("Seconds", FLOAT)], [])])
    bel.compile_blueprint(dn)
    defaults(DOWNED, {"DownedSeconds": 30.0, "ReviveHoldSeconds": 3.0, "ReviveHealth": 0.25, "ReviveRange": 250.0,
                      "PingInterval": 0.25, "PingTimeout": 0.5})
    ch = unreal.load_asset(PLAYER)
    handles = sds.k2_gather_subobject_data_for_blueprint(ch)
    names = [sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(x)).get_name().replace("_GEN_VARIABLE", "")
             for x in handles if sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(x))]
    if "AshDowned" not in names:
        hnd, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=dn.generated_class(), blueprint_context=ch))
        if not sdl.is_handle_valid(hnd):
            raise RuntimeError(f"{TAG}: AshDowned nicht angehängt: {fail}")
        sds.rename_subobject(hnd, unreal.Text("AshDowned"))
    ensure_vars(ch, [("AshNewHealth", FLOAT)])
    ensure_functions(ch, [("AshHealthZero", [("InstigatedBy", CONTROLLER)], []), ("AshIsDowned", [], [("bDown", BOOL)])])
    bel.compile_blueprint(ch)
    SAVE += [DOWNED, PLAYER]
```

Neue Textzeile ans Ende von `Tools/ash_tables/ash_ui_strings.csv`:

```
downed_revive,Aufhelfen (E halten),Help up (hold E)
```

Run: `setup_tod_grab.py boden`, dann `… ue_remote.py G:/Game/Tools/setup_ui_style.py --project Ash --timeout 300` (Text-Import) → beide ohne Fehler.

- [ ] **Step 3: Logik (`add_tod_grab.mjs` Schritt `boden`)**

```js
if (STEPS.includes("boden")) {
  const DN = "/Game/Ash/Systems/Combat/AC_AshDowned.AC_AshDowned";
  const DN_C = `${DN}_C`;
  const CHAR_C = `${CH}_C`;
  const tune = { category: "Ash|Tuning" };
  await ensureVars(DN, [["bDowned", "bool", { rep: "RepNotify" }], ["DownedStart", "float", { rep: "Replicated" }],
    ["ReviveProgress", "float", { rep: "Replicated" }], ["DownedSeconds", "float", tune], ["ReviveHoldSeconds", "float", tune],
    ["ReviveHealth", "float", tune], ["ReviveRange", "float", tune], ["PingInterval", "float", tune], ["PingTimeout", "float", tune]]);
  const OWNER = "(Components|GetOwner)";
  const NOW = "(GameState|GetServerWorldTimeSeconds :self (Game|GetGameState))";
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const OWNCH = body => `(bind ch (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ${OWNER})
    (:then
      ${body})
    (:CastFailed))`;
  const DOWNED_OF = (x, body) => `(bind other (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self ${x} :ComponentClass "${DN_C}"))
        (:then
          ${body})
        (:CastFailed))`;

  await writeFn(DN, "CanGoDown", [], `(fn CanGoDown ()
  ; Server: am Boden nur im Koop, wenn ein anderer Spieler steht (lebt, nicht am Boden) und man nicht schwimmt (Annahme 6)
  (Variables|Default|SetbAnyStanding false)
  (bind ch (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ${OWNER})
    (:then
      (for ps (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState))
        (bind p (PlayerState|GetPawn :self ps))
        (if (and (Utilities|IsValidClass (Utilities|GetClass p)) (Utilities|Operators|NotEqual(!=) p ch))
          ${DOWNED_OF("p", `(if (and (Class|BPCharacterBase|GetIsAlive :self p) (not (Class|ACAshDowned|GetbDowned :self other)))
              (Variables|Default|SetbAnyStanding true))`)}))
      (return (and (Variables|Default|GetbAnyStanding)
                   (not (AI|Components|NavMovement|IsSwimming (Class|Character|GetCharacterMovement :self ch))))))
    (:CastFailed
      (return false))))`);

  await writeFn(DN, "EnterDowned", [], `(fn EnterDowned (Instigator)
  ; Server: hinlegen statt sterben. Weg A (Vorabtest e): IsAlive aus -> Gegner lassen ab, kein weiterer Schaden, keine Aktionen
  (Variables|Default|SetLastInstigator Instigator)
  (Variables|Default|SetDownedStart ${NOW})
  (Variables|Default|SetReviveProgress 0.0)
  (Variables|Default|SetHelper None)
  ; RepNotify: Setzen auf dem Server ruft OnRep_bDowned dort selbst auf
  (Variables|Default|SetbDowned true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ServerTick" :Time 0.1 :bLooping true)
  ${OWNCH(`(Class|BPCharacterBase|SetIsAlive :self ch :IsAlive false)
      (Interfaces|BPIPlayerCharacter|Interactions|FallAsleepBPI(Message) :self ch)`)})`);

  await writeFn(DN, "OnRep_bDowned", [], `(fn OnRep_bDowned ()
  ; jeder Rechner: liegend keine Bewegung. Nur falls der Vorabtest zeigt, dass der Kamerastrahl eine schlafende Figur NICHT trifft
  ; (Schlaf schaltet die Kapsel ab), nach DisableMovement die Zeile
  ;   (Collision|SetCollisionResponsetoChannel :self (Class|Character|GetMesh :self ch) :Channel "Visibility" :NewResponse "Block")
  ; einfügen und im else-Zweig auf den gemessenen Ausgangswert zurückstellen. Für das Aufheben selbst ist der Strahl nicht nötig
  ; (ClientTick sucht die Figur über den Abstand), nur für den Hinweis „Aufhelfen (E halten)“.
  ${OWNCH(`(if (Variables|Default|GetbDowned)
        (Pawn|Components|CharacterMovement|DisableMovement :self (Class|Character|GetCharacterMovement :self ch))
        (else
          (Pawn|Components|CharacterMovement|SetMovementMode :self (Class|Character|GetCharacterMovement :self ch) :NewMovementMode "MOVE_Walking")))`)})`);

  await writeFn(DN, "HelperPing", [], `(fn HelperPing (HelperPC)
  ; Server: der Helfer hält E (kommt alle PingInterval s über die ESRPG-Interaktion). Neuer Helfer -> Fortschritt von vorn
  (if (Variables|Default|GetbDowned)
    (Variables|Default|SetHelperLastPing ${NOW})
    (if (Utilities|Operators|NotEqual(!=) HelperPC (Variables|Default|GetHelper))
      (Variables|Default|SetReviveProgress 0.0)
      (Variables|Default|SetHelper HelperPC))))`);

  await writeFn(DN, "ServerTick", [], `(fn ServerTick ()
  ; Server, alle 0,1 s solange am Boden: Ablauf -> Tod; Helfer nah und hält -> Fortschritt, sonst 0; voll -> aufstehen
  (bind now ${NOW})
  (if (>= (- now (Variables|Default|GetDownedStart)) ${T("DownedSeconds")})
    (CallFunction|Expire)
    (else
      (bind hp (Pawn|GetControlledPawn :self (Variables|Default|GetHelper)))
      (bind near (and (Utilities|IsValidClass (Utilities|GetClass hp))
                      (<= (Actor|GetDistanceTo :self hp :OtherActor ${OWNER}) ${T("ReviveRange")})))
      (if (and near (<= (- now (Variables|Default|GetHelperLastPing)) ${T("PingTimeout")}))
        (Variables|Default|SetReviveProgress (+ (Variables|Default|GetReviveProgress) (/ 0.1 (Math|Float|Max(Float) ${T("ReviveHoldSeconds")} 0.1))))
        (if (>= (Variables|Default|GetReviveProgress) 1.0)
          (CallFunction|Revive))
        (else
          (Variables|Default|SetReviveProgress 0.0)
          (Variables|Default|SetHelper None))))))`);

  await writeFn(DN, "Revive", [], `(fn Revive ()
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "ServerTick")
  (Variables|Default|SetbDowned false)
  (Variables|Default|SetReviveProgress 0.0)
  ${OWNCH(`(Class|BPCharacterBase|SetIsAlive :self ch :IsAlive true)
      (State|ChangeHealth :self ch :Value ${T("ReviveHealth")} :Percent true :InstigatedBy None)
      (Interfaces|BPIPlayerCharacter|Interactions|WakeUpBPI(Message) :self ch)`)})`);

  await writeFn(DN, "Expire", [], `(fn Expire ()
  ; Zeit abgelaufen: richtiger Tod (ESRPG Death -> Grab, Todesbildschirm). Die Figur liegt schon in der Schlaf-Haltung; ESRPG Death
  ; spielt bei IsSleep keine Tod-Animation, sie bleibt also liegen, bis ESRPG sie entfernt
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "ServerTick")
  (Variables|Default|SetbDowned false)
  (Variables|Default|SetReviveProgress 0.0)
  ${OWNCH(`(Interactions|Base|Death :self ch :KillerController (Variables|Default|GetLastInstigator))`)})`);

  await writeFn(DN, "DebugHoldRevive", [], `(fn DebugHoldRevive (Seconds)
  ; nur Prüfung: so tun, als hielte der eigene Spieler Seconds lang E (ClientTick schickt dann die Pings)
  (Variables|Default|SetDebugHoldUntil (+ (Utilities|Time|GetGameTimeinSeconds) Seconds)))`);

  await writeFn(DN, "ClientTick", [], `(fn ClientTick ()
  ; eigener Rechner, alle 0,1 s: E gehalten (oder Prüf-Halten) und ein liegender Mitspieler in Reichweite -> alle PingInterval s
  ; die ESRPG-Interaktion mit ihm an den Server schicken (Transport wie AC_AshFatigue.RequestWake; geht ohne eigenen Server-Befehl)
  ${OWNCH(`(if (Pawn|IsLocallyControlled :self ch)
        (bind pc (Utilities|Casting|CastToBP_PlayerController :Object (Pawn|GetController :self ch))
          (:then
            (bind now (Utilities|Time|GetGameTimeinSeconds))
            (bind held (or (Input|IsInputKeyDown :self pc :Key "E") (< now (Variables|Default|GetDebugHoldUntil))))
            (if (and held (and (not (Variables|Default|GetbDowned)) (>= now (Variables|Default|GetNextPing))))
              (for a (Actor|GetAllActorsOfClass :ActorClass "${CHAR_C}")
                (if (and (Utilities|Operators|NotEqual(!=) a ch) (<= (Actor|GetDistanceTo :self a :OtherActor ch) ${T("ReviveRange")}))
                  ${DOWNED_OF("a", `(if (Class|ACAshDowned|GetbDowned :self other)
                      (Variables|Default|SetNextPing (+ now ${T("PingInterval")}))
                      (Class|BPInteractionComponent|TryInteract(Server) :self (Class|BPPlayerController|GetInteractionComponent :self pc) :Release true :TargetActor a))`)}))))
          (:CastFailed))))`)})`);

  // Ereignis-Graph des Bauteils: Takt auf jedem Rechner (Ereignis per add_event, nie per DSL neu schreiben)
  await writeFn(DN, "AshStartClientTick", [], `(fn AshStartClientTick ()
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ClientTick" :Time 0.1 :bLooping true))`);
  await wireEvent(DN, "ReceiveBeginPlay", "AshStartClientTick");
  await compile(DN);

  // --- Spielfigur ---
  await writeFn(CH, "AshHealthZero", [], `(fn AshHealthZero (InstigatedBy)
  ; Server, Leben auf 0: im Koop am Boden, sonst Tod (ESRPG Death)
  (bind dn (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self self :ComponentClass "${DN_C}"))
    (:then
      (bind can (Class|ACAshDowned|CanGoDown :self dn))
      (if can
        (Class|ACAshDowned|EnterDowned :self dn :Instigator InstigatedBy)
        (else
          (Interactions|Base|Death InstigatedBy))))
    (:CastFailed
      (Interactions|Base|Death InstigatedBy))))`);

  await writeFn(CH, "ChangeHealth", [], `(fn ChangeHealth (Value Percent InstigatedBy)
  ; Kopie ESRPG BP_Character_Base.ChangeHealth (Stand V5, 10.10.2026), bei ESRPG-Update abgleichen.
  ; Ash 7e: bei 0 Leben AshHealthZero statt Death (Koop: am Boden). Task 5 ergänzt: kein Schaden von Mitspielern.
  (if (Variables|State|Interactions|GetIsAlive)
    (bind h (Variables|Default|SetAshNewHealth (Math|Float|Clamp(Float) (+ (Variables|State|Health|GetHealth) (select Percent (* Value (Variables|State|Health|GetMaxHealth)) Value)) 0.0 (Variables|State|Health|GetMaxHealth))))
    (if (!= h (Variables|State|Health|GetHealth))
      (Variables|State|Health|SetHealth h)
      (if (<= (Variables|Default|GetAshNewHealth) 0.0)
        (CallFunction|AshHealthZero :InstigatedBy InstigatedBy)
        (return true)
        (else
          (return true))))))`);

  await writeFn(CH, "AshIsDowned", [], `(fn AshIsDowned ()
  (bind dn (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self self :ComponentClass "${DN_C}"))
    (:then
      (return (Class|ACAshDowned|GetbDowned :self dn)))
    (:CastFailed
      (return false))))`);

  await writeFn(CH, "TryInteract", [], `(fn TryInteract (Release PlayerController)
  ; Kopie ESRPG BP_Character_Base.TryInteract (Stand V5, 10.10.2026), bei ESRPG-Update abgleichen. Ash 7e: liegt diese Figur am
  ; Boden, ist jede Interaktion eines anderen Spielers ein „E gehalten“-Ping zum Aufheben
  (bind down (CallFunction|AshIsDowned))
  (if down
    (bind dn (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self self :ComponentClass "${DN_C}"))
      (:then
        (Class|ACAshDowned|HelperPing :self dn :HelperPC PlayerController)
        (return true))
      (:CastFailed
        (return false)))
    (else
      (if Release
        (bind _caninteract (Interfaces|BPIInteractionObject|CheckCanInteract_BPI PlayerController))
        (if (and _caninteract (Interactions|Base|IsCanInteract))
          (Interfaces|BPIPlayer|Interactions|TryToStartDialogue_BPI PlayerController (Variables|Settings|AI|GetDialogueHandle) self)
          (return true)
          (else
            (return false)))
        (else
          (return false))))))`);

  await writeFn(CH, "CheckCanInteract_BPI", [], `(fn CheckCanInteract_BPI (PlayerController)
  ; Kopie ESRPG BP_Character_Base (Stand V5, 10.10.2026) + Ash 7e: am Boden darf jeder interagieren (Aufhelfen)
  (bind down (CallFunction|AshIsDowned))
  (return (or down (and (Variables|State|Interactions|GetIsAlive) (GameLibrary|Utility|HandleIsValid (Variables|Settings|AI|GetDialogueHandle))))))`);

  await writeFn(CH, "GetInteractionText_BPI", [], `(fn GetInteractionText_BPI (PlayerController)
  ; Kopie ESRPG BP_Character_Base (Stand V5, 10.10.2026) + Ash 7e: am Boden „Aufhelfen (E halten)“
  (bind down (CallFunction|AshIsDowned))
  (if down
    (return (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI" :Key "downed_revive"))
    (else
      (return (select (GameLibrary|Utility|HandleIsValid (Variables|Settings|AI|GetDialogueHandle)) "NSLOCTEXT(\\"[A0F7F3094D3AC1D3D83D6B96A7E2AECC]\\", \\"83955B604E8DABD8E7F42CAB1B8A3FCD\\", \\"Talk\\")" "")))))`);
  await compile(CH);
}
```

`wireEvent(bp, eventName, fnName)` = `wireInteract` aus `add_paket6.mjs` mit Ereignisname als Parameter (ohne `PlayerController`-Verbindung; bei einem Bauteil heißt das Ereignis `ReceiveBeginPlay`). **Weg B** (Vorabtest e): in `EnterDowned`/`Revive` statt `SetIsAlive false/true` → `(|SetbCanBeDamaged false/true)`, Leben bleibt 0 (ChangeHealth ändert nichts mehr), sonst gleich.

Run: `setup_tod_grab.py boden` (Köpfe inkl. `AshStartClientTick`), `MSYS_NO_PATHCONV=1 node Tools/add_tod_grab.mjs boden`, `setup_tod_grab.py boden` (speichert).

- [ ] **Step 4: Prüfungen – müssen bestehen**

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py boden" ASH-TODGRAB` (Lauf 1 von 3 mit 2 Spielern) → `PASSED`
Run (allein sofort Tod, Todesbildschirm unverändert): `bash Tools/run_check.sh Tools/archiv-altes-ash/check_tod_zweimal.py ASH-TOD2` → `PASSED`
Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py grab" ASH-TODGRAB` → `PASSED`
Run (Kampf-Weg über ChangeHealth): `bash Tools/run_check.sh Tools/archiv-altes-ash/check_combat.py ASH-COMBATCHECK` (Tag laut Skriptkopf) → `PASSED`

Dabei die Release-Werte der E-Taste im Ledger notieren (Vorabtest offen gelassen): ein echter E-Druck im Handtest zeigt, ob auch ohne `ClientTick` ein Ping kommt – für die Logik egal.

- [ ] **Step 5: Commit**

```bash
git add Tools/setup_tod_grab.py Tools/add_tod_grab.mjs Tools/check_tod_grab.py Tools/ash_tables/ash_ui_strings.csv Ash/Content/Ash/Systems/Combat/AC_AshDowned.uasset Ash/Content/Ash/Characters/Player/BP_AshPlayerCharacter.uasset Ash/Content/Ash/Core/Localization/ST_Ash_UI.uasset
git commit -m "Paket 7e Task 4: am Boden (30 s, AC_AshDowned repliziert mit Serverzeit) und Aufhelfen durch E-Halten (3 s, 25 % Leben); allein/niemand steht -> sofort Tod; check_tod_grab boden PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 5: Kein Schaden unter Mitspielern

**Files:**
- Modify: `Tools/add_tod_grab.mjs` (Schritt `eigenbeschuss`), `Tools/check_tod_grab.py` (Teil `eigenbeschuss`)
- Modify (Editor): `BP_AshPlayerCharacter.ChangeHealth`

**Interfaces:**
- Consumes: `ChangeHealth`-Überschreibung (Task 4); Vorabtest „Eigenbeschuss heute“.
- Produces: `ChangeHealth` ignoriert negativen Wert, wenn `InstigatedBy` der Controller eines **anderen** Spielers ist.

- [ ] **Step 1: Prüfteil `eigenbeschuss` (rot zuerst, 2 Spieler)**

```python
def e_hit_mate():
    h, m = host(), mate()
    m.set_actor_location(h.get_actor_location() + unreal.Vector(120, 0, 0), False, True)
    st["m"]["hp"] = m.get_editor_property("Health")
    m.call_method("ChangeHealth", (-20.0, False, h.get_controller()))       # Weg aller Treffer (DamageTaken -> ChangeHealth)


def e_check_mate():
    m = mate()
    ok(m.get_editor_property("Health") == st["m"]["hp"], "Mitspieler-Treffer: kein Schaden",
       f"({st['m']['hp']} -> {m.get_editor_property('Health')})")


def e_hit_self_world():
    # Gegenprobe: Schaden ohne Spieler-Verursacher (Sturz, Bandit) wirkt weiter
    m = mate()
    st["m"]["hp"] = m.get_editor_property("Health")
    m.call_method("ChangeHealth", (-20.0, False, None))


def e_check_world():
    m = mate()
    ok(m.get_editor_property("Health") == st["m"]["hp"] - 20.0, "Schaden ohne Spieler-Verursacher wirkt",
       f"({st['m']['hp']} -> {m.get_editor_property('Health')})")
```

```python
    "eigenbeschuss": [(10.0, e_hit_mate), (11.0, e_check_mate), (12.0, e_hit_self_world), (13.0, e_check_world), (14.0, None)],
```

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py eigenbeschuss" ASH-TODGRAB` (Lauf 2 von 3)
Expected: `FAILED` mit `NEIN Mitspieler-Treffer: kein Schaden (100.0 -> 80.0)`. **Zeigt der Vorabtest „Eigenbeschuss heute: nein“ und ist die Prüfung schon grün**, entfällt Step 2 (Ruling im Ledger), die Prüfung bleibt.

- [ ] **Step 2: Ausnahme in `ChangeHealth` (`add_tod_grab.mjs` Schritt `eigenbeschuss`)**

```js
if (STEPS.includes("eigenbeschuss")) {
  await writeFn(CH, "ChangeHealth", [], `(fn ChangeHealth (Value Percent InstigatedBy)
  ; Kopie ESRPG BP_Character_Base.ChangeHealth (Stand V5, 10.10.2026), bei ESRPG-Update abgleichen.
  ; Ash 7e: bei 0 Leben AshHealthZero statt Death (Koop: am Boden); Schaden von einem anderen Spieler zählt nicht (Spec: kein
  ; Eigenbeschuss). ponytail: Treffer-Zucken und Haltbarkeitsverlust der Ausrüstung bleiben (laufen vor ChangeHealth); bei Bedarf
  ; in CheckBlocking (Tools/archiv-altes-ash/add_combat.mjs) abfangen.
  (bind friendly (and (< Value 0.0)
                      (and (Utilities|ClassIsChildOf (Utilities|GetClass InstigatedBy) "/Script/Engine.PlayerController")
                           (Utilities|Operators|NotEqual(!=) InstigatedBy (Pawn|GetController)))))
  (if (and (Variables|State|Interactions|GetIsAlive) (not friendly))
    (bind h (Variables|Default|SetAshNewHealth (Math|Float|Clamp(Float) (+ (Variables|State|Health|GetHealth) (select Percent (* Value (Variables|State|Health|GetMaxHealth)) Value)) 0.0 (Variables|State|Health|GetMaxHealth))))
    (if (!= h (Variables|State|Health|GetHealth))
      (Variables|State|Health|SetHealth h)
      (if (<= (Variables|Default|GetAshNewHealth) 0.0)
        (CallFunction|AshHealthZero :InstigatedBy InstigatedBy)
        (return true)
        (else
          (return true))))))`);
  await compile(CH);
}
```

Der Schritt `boden` schreibt `ChangeHealth` ohne Ausnahme: Reihenfolge immer `boden eigenbeschuss` (die Kopfzeile in `add_tod_grab.mjs` nennt das; `STEPS` ohne Argument hat diese Reihenfolge).

Run: `MSYS_NO_PATHCONV=1 node Tools/add_tod_grab.mjs eigenbeschuss`, dann `setup_tod_grab.py boden` (speichert, idempotent).

- [ ] **Step 3: Prüfungen – müssen bestehen**

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py eigenbeschuss" ASH-TODGRAB` → `PASSED` (Lauf 3 von 3 – danach in dieser Editor-Sitzung kein 2-Spieler-Lauf mehr)
Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py grab" ASH-TODGRAB` → `PASSED`

- [ ] **Step 4: Commit**

```bash
git add Tools/add_tod_grab.mjs Tools/check_tod_grab.py Ash/Content/Ash/Characters/Player/BP_AshPlayerCharacter.uasset
git commit -m "Paket 7e Task 5: kein Schaden zwischen Mitspielern (ChangeHealth ignoriert fremde Spieler-Controller); check_tod_grab eigenbeschuss PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 6: Anzeigen anbinden (Am-Boden, Todesbildschirm, Kompass, Karte)

**Files:**
- Modify: `Tools/add_tod_grab.mjs` (Schritt `anzeige`), `Tools/check_tod_grab.py` (Teil `anzeige`), `Tools/ash_tables/ash_ui_strings.csv`
- Modify (nur Kommentare „ACHTUNG: ab Paket 7e schreibt Tools/add_tod_grab.mjs anzeige diese Funktion neu – nach einem Lauf hier add_tod_grab.mjs anzeige wiederholen“): `Tools/add_windows2.mjs` (über `WBP_AshDowned`.`Watch` und `WBP_AshDeathScreen`.`Begin`/`Step`/`Cleanup`/`AddBlend`), `Tools/add_hud.mjs` (über `GetCompassMarkers`), `Tools/add_windows.mjs` (über `WBP_AshMapView` Grab-Teil von `Refresh`)
- Modify: `Tools/archiv-altes-ash/README-ui-skripte.md` (Zeile „7 Tod/Grab (7e)“)
- Modify (Editor): `WBP_AshDowned`, `WBP_AshDeathScreen`, `BFL_AshUI`, `WBP_AshMapView`

**Interfaces:**
- Consumes: `AC_AshDowned.bDowned/DownedStart/ReviveProgress/DownedSeconds` (Task 4), `BP_AshPlayerState.bAshHasGrave/AshGraveLocation` (Task 2), `AshWakeKind/AshWakeLocation` (Task 3), Vorabtest (h).
- Produces: `BFL_AshUI.GetMyGrave(Player: PlayerController) -> (Location: Vector, bFound: bool)`; `WBP_AshDeathScreen.AshWakeTexts()`.

- [ ] **Step 1: Prüfteil `anzeige` (rot zuerst, 1 Spieler)**

```python
SCREEN_PATH = "/Game/Ash/UI/Windows/WBP_AshDeathScreen"
DOWNED_W = "/Game/Ash/UI/Windows/WBP_AshDowned"
SCREEN_C = unreal.load_asset(SCREEN_PATH).generated_class()
DOWNED_WC = unreal.load_asset(DOWNED_W).generated_class()


def widgets(cls):
    w = srv()
    return [x for x in unreal.ObjectIterator(unreal.UserWidget) if x.get_world() == w and x.get_class() == cls]


def a_down_widget():
    # Am-Boden-Anzeige liest selbst: Zustand von Hand setzen geht nicht (Play-Actor), darum über den Server-Weg mit Prüf-Hilfe:
    # ein Spieler allein kann nicht „am Boden“ -> EnterDowned direkt am Bauteil (Server-Funktion) aufrufen
    d = comp(host(), "AshDowned")
    d.call_method("EnterDowned", (None,))


def a_down_check():
    ws = [x for x in widgets(DOWNED_WC) if x.is_visible()]
    txt = str(ws[0].get_editor_property("TimeText").get_text()) if ws else ""
    ok(bool(ws), "Am-Boden-Anzeige sichtbar ohne ShowDowned-Aufruf")
    ok(any(ch.isdigit() for ch in txt) and ("29" in txt or "28" in txt or "27" in txt), "Restzeit aus Serverzeit", txt)


def a_down_end():
    comp(host(), "AshDowned").call_method("Revive")


def a_down_gone():
    ok(not [x for x in widgets(DOWNED_WC) if x.is_visible()], "nach dem Aufstehen keine Am-Boden-Anzeige")


def a_marker_check(expect):
    def f():
        bfl = unreal.load_class(None, "/Game/Ash/Core/BFL_AshUI.BFL_AshUI_C")
        pc = unreal.GameplayStatics.get_player_controller(srv(), 0)
        loc, found = unreal.get_default_object(bfl).call_method("GetMyGrave", kwargs={"Player": pc, "world_context": srv()})
        ok(bool(found) == expect, f"GetMyGrave bFound = {expect}", f"({found}, {loc})")
    return f


def a_screen_texts():
    ws = [x for x in widgets(SCREEN_C) if x.is_visible()]
    if not ws:
        err("kein Todesbildschirm")
        return
    wake, btn = str(ws[0].get_editor_property("WakeLine").get_text()), str(ws[0].get_editor_property("WakeText").get_text())
    ok("Bettrolle" in wake or "Schlafrolle" in wake or "Bettrolle" in btn, "Todesbildschirm nennt die Schlafrolle", f"{wake} | {btn}")
```

```python
    "anzeige": [(8.0, a_marker_check(False)), (8.5, a_down_widget), (10.0, a_down_check), (10.5, a_down_end), (11.5, a_down_gone),
                (12.0, sleep_at("Ash_Test_P6_Schlafrolle")), (14.0, wake_up), (14.5, lambda: give(host(), "Ash_Wood_Oak", 1)),
                (15.0, kill_far), (19.5, a_screen_texts), (20.0, a_marker_check(True)), (21.0, None)],
```

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py anzeige" ASH-TODGRAB`
Expected: `FAILED` mit `NEIN Am-Boden-Anzeige sichtbar ohne ShowDowned-Aufruf` und Ausnahme `GetMyGrave`.

- [ ] **Step 2: Texte**

Ans Ende von `Tools/ash_tables/ash_ui_strings.csv`:

```
w2_bed,Bett,Bed
w2_start,Startpunkt,Starting point
w2_dead_wake_bed,Du wachst an deinem Bett auf,You wake up at your bed
w2_dead_wake_start,Du wachst am Startpunkt auf,You wake up at the starting point
w2_dead_btn_place,Aufwachen · {0} {1},Wake up · {0} {1}
```

Run: `… ue_remote.py G:/Game/Tools/setup_ui_style.py --project Ash --timeout 300`

- [ ] **Step 3: Logik (`add_tod_grab.mjs` Schritt `anzeige`)**

Die Hilfen `STYLE`, `V`, `SETTEXT`, `TXT`, `FMT`, `STR`, `ST`, `VISIF`, `CLAMP01`, `INT_S`, `MAX`, `FINDCOMP` und die Widget-Funktionsschreiber **wörtlich aus `Tools/add_windows2.mjs` (Z. 1–120)** übernehmen; `MARKER`/`MARK`, `VALID` und `CAT` aus `Tools/add_hud.mjs` (Z. 820–850). Neu im Kopf von `add_tod_grab.mjs` (Muster `Tools/archiv-altes-ash/add_message_expire.mjs` Z. 25–40, `Tools/archiv-altes-ash/add_sleep_fade.mjs` Z. 13):

```js
const UMG = "UMGToolSet.UMGToolSet";
const compileWidget = async bp => { await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: bp } }, UMG); console.log(`ASH-TODGRAB ${bp.split(".").pop()} kompiliert`); };
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pinOf = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
// Takt eines vorhandenen „Set Timer by Function Name“ im EventGraph ändern (WBP_AshDowned hat genau einen: Watch)
async function setTimerPin(bp, fnName, seconds) {
  const graph = { refPath: `${bp}:EventGraph` };
  const timers = await call("find_nodes", { graph, title: "SetTimerbyFunctionName" });
  if (timers.length !== 1) throw new Error(`${bp}: ${timers.length} Zeitgeber statt 1 (${fnName})`);
  const ti = await info(timers[0]);
  await call("set_pin_value", { pin: pinOf(timers[0], "in", idx(ti.input_pins, "Time")), value: String(seconds) });
  console.log(`ASH-TODGRAB ${bp.split(".").pop()}: Takt ${fnName} = ${seconds} s`);
}
```

```js
if (STEPS.includes("anzeige")) {
  const WIN = "/Game/Ash/UI/Windows";
  const DOWNED_W = `${WIN}/WBP_AshDowned.WBP_AshDowned`;
  const SCREEN = `${WIN}/WBP_AshDeathScreen.WBP_AshDeathScreen`;
  const BFL = "/Game/Ash/Core/BFL_AshUI.BFL_AshUI";
  const DN_C = "/Game/Ash/Systems/Combat/AC_AshDowned.AC_AshDowned_C";

  // 1) Am Boden: Watch zieht den Zustand selbst (Netz-Befund 2), ShowDowned/HideDowned bleiben die Anzeige-Funktionen
  await writeFn(DOWNED_W, "Watch", [], `(fn Watch ()
  ; Paket 7e: liest AC_AshDowned der eigenen Figur (repliziert: bDowned, DownedStart = Serverzeit, ReviveProgress)
  (bind dn (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass "${DN_C}"))
    (:then
      (if (Class|ACAshDowned|GetbDowned :self dn)
        (bind left (- (Class|ACAshDowned|GetDownedSeconds :self dn) (- (GameState|GetServerWorldTimeSeconds :self (Game|GetGameState)) (Class|ACAshDowned|GetDownedStart :self dn))))
        (CallFunction|ShowDowned :Seconds left :Progress (Class|ACAshDowned|GetReviveProgress :self dn))
        (else
          (CallFunction|HideDowned))))
    (:CastFailed
      (CallFunction|HideDowned))))`);
  // Takt 0,1 s statt 0,5 s (Balken des Helfers läuft in 3 s): Zahl im EventConstruct-Timer von WBP_AshDowned ändern –
  // EventConstruct NICHT per DSL neu schreiben: Knoten „Set Timer by Function Name“ suchen (find_nodes title "Watch") und den
  // Pin Time per set_pin_default_value auf 0.1 setzen.
  await setTimerPin(DOWNED_W, "Watch", 0.1);
  await compileWidget(DOWNED_W);

  // 2) Grab-Ort für Kompass und Karte (statt Actor-Tags AshGrave/AshGraveOf, Netz-Befund 1)
  await writeFn(BFL, "GetMyGrave", [], `(fn GetMyGrave (Player)
  (bind ps (Utilities|Casting|CastToBP_AshPlayerState :Object (Controller|GetPlayerState :self Player))
    (:then
      (return (Class|BPAshPlayerState|GetAshGraveLocation :self ps) (Class|BPAshPlayerState|GetbAshHasGrave :self ps)))
    (:CastFailed
      (return (Math|Vector|MakeVector 0.0 0.0 0.0) false))))`);
  // GetCompassMarkers = Text aus add_hud.mjs (Z. 848–872) ohne den AshGrave-Tag-Zweig, Grab aus GetMyGrave (gleiche Änderung in
  // add_hud.mjs nachziehen). MARKER/MARK/TXT/STYLE/VALID wie dort.
  await writeFn(BFL, "GetCompassMarkers", [], `(fn GetCompassMarkers (Player Tagged)
  ; Kompass-Marker (WBP_AshCompass): Mitspieler grün mit Name aus GameState.PlayerArray (ohne den eigenen Pawn); keine Gegner.
  ; Grab (Paket 7e): neuestes eigenes Grab aus BP_AshPlayerState (repliziert, auch 300 m weit) über GetMyGrave.
  ; Tagged = Actors mit Marker-Tag: AshFlag -> Flagge (Paket 8), AshQuestTarget -> Questziel (Paket 12).
  ${STYLE.replace("Class|BFLAshUI|GetStyle", "CallFunction|GetStyle")}
  (Utilities|Array|Clear (Variables|Default|GetFound))
  (Variables|Default|SetMyName "")
  (bind own (Pawn|GetControlledPawn :self Player))
  (for ps (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState))
    (bind pawn (PlayerState|GetPawn :self ps))
    (if ${VALID("pawn")}
      (if (Utilities|Operators|NotEqual(!=) pawn own)
        (Utilities|Array|Add (Variables|Default|GetFound) (Utilities|Struct|MakeSAshCompassMarker (Transformation|GetActorLocation :self pawn)
          "${MARK.Mitspieler}" ${TXT("(PlayerState|GetPlayerName :self ps)")} sXP))
        (else
          (Variables|Default|SetMyName (PlayerState|GetPlayerName :self ps))))))
  (bind (gLoc gFound) (CallFunction|GetMyGrave :Player Player))
  (if gFound
    (Utilities|Array|Add (Variables|Default|GetFound) (Utilities|Struct|MakeSAshCompassMarker gLoc "${MARK.Grab}" ${TXT('""')} sText)))
  (for a Tagged
    (if ${VALID("a")}
      (if (Actor|ActorHasTag :self a :Tag "AshFlag")
        ${MARKER("Flagge", TXT('""'), "sGold")}
        (elif (Actor|ActorHasTag :self a :Tag "AshQuestTarget")
          ${MARKER("Questziel", TXT('""'), "sGold")}))))
  (return (Variables|Default|GetFound)))`);
  await compile(BFL);

  // 3) Karte: WBP_AshMapView.Refresh = vollständiger Text aus add_windows.mjs (Abschnitt `if (go("WBP_AshMapView"))`, Funktion
  // Refresh), darin NUR der Grab-Abschnitt (Z. 1128–1146, von „; Grab (letzter Tod) …“ bis zur Einklapp-Schleife der Graves)
  // ersetzt durch GRAVE_PART unten; dieselbe Ersetzung in add_windows.mjs nachziehen. Kein voller Lauf von add_windows.mjs.
  const GRAVE_PART = `; Grab (Paket 7e): genau eine Marke, neuestes eigenes Grab aus BP_AshPlayerState (statt Actor-Tags)
  (bind (gLoc gFound) (Class|BFLAshUI|GetMyGrave :Player (Widget|GetOwningPlayer)))
  (Variables|Default|SetGraveCount 0)
  (if gFound
    (if (< (Utilities|Array|Length ${HV("Graves")}) 1)
      (bind gm (UserInterface|CreateWidget :Class "${CLS("WBP_AshMapPlace")}" :OwningPlayer (Widget|GetOwningPlayer)))
      (bind gs (CanvasPanel|AddChildtoCanvas :self ${E("Marks")} :Content gm))
      (Layout|CanvasSlot|SetAutoSize :self gs :InbAutoSize true)
      (Layout|CanvasSlot|SetAlignment :self gs :InAlignment ${V2(0.5, 1.0)})
      (Utilities|Array|Add ${HV("Graves")} gm))
    (bind grave (Utilities|Array|Get(acopy) ${HV("Graves")} 0))
    (Class|WBPAshMapPlace|Show :self grave :Brush "Mark_Grave" :Icon "None" :NewLabel ${ST("map_grave")} :Tint sText :Dim false)
    (CallFunction|PlaceMark :Mark grave :World gLoc :Show (Widget|IsChecked :self ${E("Check2")}))
    (Variables|Default|SetGraveCount 1))
  (for k (range ${HV("GraveCount")} (Utilities|Array|Length ${HV("Graves")}))
    ${VIS(`(Utilities|Array|Get(acopy) ${HV("Graves")} k)`, "Collapsed")})`;
  // Hilfen HV/E/CLS/V2/ST/VIS aus add_windows.mjs in den Kopf von add_tod_grab.mjs kopieren. MAP_REFRESH_FN = Refresh-Text mit GRAVE_PART.
  await writeFn(`${WIN}/WBP_AshMapView.WBP_AshMapView`, "Refresh", [], MAP_REFRESH_FN);
  await compileWidget(`${WIN}/WBP_AshMapView.WBP_AshMapView`);

  // 4) Todesbildschirm: Aufwach-Zeilen aus dem PlayerState (statt GetAllActorsOfClass BP_AshBedroll auf dem eigenen Rechner);
  //    in Step bis 3 s nachgezogen, weil AshWakeKind nach dem Death_Client-Aufruf ankommen kann
  await writeFn(SCREEN, "AshWakeTexts", [], `(fn AshWakeTexts ()
  (bind ps (Utilities|Casting|CastToBP_AshPlayerState :Object (Controller|GetPlayerState :self (Widget|GetOwningPlayer)))
    (:then
      (bind kind (Class|BPAshPlayerState|GetAshWakeKind :self ps))
      (bind place (Class|BFLAshUI|GetPlaceName :Location (Class|BPAshPlayerState|GetAshWakeLocation :self ps)))
      (bind what (select kind ${STR(ST("w2_start"))} ${STR(ST("w2_bed"))} ${STR(ST("w2_bedroll"))}))
      ${SETTEXT(V("WakeLine"), `(select kind ${ST("w2_dead_wake_start")} ${ST("w2_dead_wake_bed")} ${ST("w2_dead_wake")})`)}
      ${SETTEXT(V("WakeText"), `(select (> kind 0) ${TXT(FMT("w2_dead_btn", "what"))} ${TXT(FMT2("w2_dead_btn_place", "what", "place"))})`)}
      ${SETTEXT(V("ElseLine"), TXT(FMT("w2_dead_else", STR(ST("w2_start")))))}
      ${VISIF(V("ElseLine"), "(> kind 0)", "HitTestInvisible")})
    (:CastFailed)))`);
  // DEATH_BEGIN_FN = Begin aus add_windows2.mjs (Z. 419–476) mit einer Ersetzung: die Zeilen von „(bind beds …“ bis
  // „${VISIF(V("ElseLine"), "hasBed", "HitTestInvisible")}“ entfallen, an ihrer Stelle steht „(CallFunction|AshWakeTexts)“;
  // die STYLE_TEXT-Zeilen für WakeLine/WakeText/ElseLine bleiben. Kommentar „Aufwachen an der Bettrolle (ESRPG BPI_RespawnPoint)“
  // wird zu „Aufwachen laut BP_AshPlayerState (Paket 7e)“; Kopfkommentar „BP_AshDeathDesaturate, ColorSaturation 0,2“ wird zu
  // „M_AshDeathDesaturate an den Kameras der Figur (AddBlend)“ (Gesamtreview Minor 3).
  // DEATH_STEP_FN = Step aus add_windows2.mjs (Z. 477–490) mit einer zusätzlichen ersten Zeile nach „(bind t …)“:
  //   (if (< t 3.0) (CallFunction|AshWakeTexts))
  // Die Ersetzungen in add_windows2.mjs nachziehen (gleicher Text an beiden Stellen).
  // Achtung select: (select kind a b c) = 0 -> a, 1 -> b, 2 -> c. Für bool ist die Reihenfolge in dieser DSL true-zuerst
  // (Beispiel add_windows2.mjs: (select hasBed bettrolle dorf)) – die Prüfung „Todesbildschirm nennt die Schlafrolle“ entscheidet.
  await writeFn(SCREEN, "Begin", [], DEATH_BEGIN_FN);
  await writeFn(SCREEN, "Step", [], DEATH_STEP_FN);
  // Entsättigung (Vorabtest h): AddBlend hängt M_AshDeathDesaturate mit Gewicht an jede CameraComponent der eigenen Figur
  await writeFn(SCREEN, "AddBlend", [], `(fn AddBlend (Weight)
  (for cam (Actor|GetComponentsbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass "/Script/Engine.CameraComponent")
    (bind c (Utilities|Casting|CastToCameraComponent :Object cam)
      (:then
        (Camera|AddOrUpdateBlendable :self c :InBlendableObject "${WIN}/M_AshDeathDesaturate.M_AshDeathDesaturate" :InWeight Weight))
      (:CastFailed))))`);
  await compileWidget(SCREEN);
}
```

`MAP_REFRESH_FN`, `DEATH_BEGIN_FN`, `DEATH_STEP_FN` sind die **vollständigen** Funktionstexte aus `add_windows.mjs`/`add_windows2.mjs` mit genau den in den Kommentaren genannten Ersetzungen (in `add_tod_grab.mjs` als Konstanten ausgeschrieben; dieselbe Ersetzung in der Quelldatei nachziehen, damit beide gleich sind). `FMT2(key, a, b)` = `FMT` mit zwei Platzhaltern (Muster `FMT` in `add_windows2.mjs`). In `Begin` entfällt `(bind pc (Game|AddComponentbyClass …PostProcessComponent…))` samt `PP`-Zweig nicht (Cleanup ruft `AddBlend 0` – bleibt gültig); nur `AddBlend` wechselt das Ziel.

`Tools/archiv-altes-ash/README-ui-skripte.md`, Tabelle, neue Zeile nach 6:
`| 7 Tod/Grab (Paket 7e) | setup_tod_grab.py | add_tod_grab.mjs anzeige (schreibt WBP_AshDowned.Watch, WBP_AshDeathScreen.Begin/Step/AddBlend/AshWakeTexts, BFL_AshUI.GetCompassMarkers/GetMyGrave, WBP_AshMapView.Refresh neu) | run_check.sh "Tools/check_tod_grab.py anzeige" ASH-TODGRAB |` und unter „Regeln“: „Nach einem vollen Lauf der Folge 2–6 immer `add_tod_grab.mjs anzeige` wiederholen.“

Run: `MSYS_NO_PATHCONV=1 node Tools/add_tod_grab.mjs anzeige`; danach speichern: `setup_tod_grab.py anzeige` mit Teil

```python
if "anzeige" in PARTS:
    SAVE += ["/Game/Ash/UI/Windows/WBP_AshDowned", "/Game/Ash/UI/Windows/WBP_AshDeathScreen", "/Game/Ash/Core/BFL_AshUI",
             "/Game/Ash/UI/Windows/WBP_AshMapView"]
```

- [ ] **Step 4: Prüfungen – müssen bestehen**

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py anzeige" ASH-TODGRAB` → `PASSED`
Run: `bash Tools/run_check.sh Tools/check_windows2.py ASH-WINDOWS2` → `PASSED` (Am-Boden „ohne Zustand nie sichtbar“ bleibt grün, weil `Watch` ohne `bDowned` versteckt)
Run: `bash Tools/run_check.sh Tools/check_hud.py ASH-HUD` und `bash Tools/run_check.sh Tools/check_windows.py ASH-WINDOWS` → `PASSED`
Run: `bash Tools/run_check.sh Tools/archiv-altes-ash/check_tod_zweimal.py ASH-TOD2` → `PASSED`

- [ ] **Step 5: Commit**

```bash
git add Tools/add_tod_grab.mjs Tools/setup_tod_grab.py Tools/check_tod_grab.py Tools/ash_tables/ash_ui_strings.csv Tools/add_windows2.mjs Tools/add_hud.mjs Tools/add_windows.mjs Tools/archiv-altes-ash/README-ui-skripte.md Ash/Content/Ash/UI/Windows/WBP_AshDowned.uasset Ash/Content/Ash/UI/Windows/WBP_AshDeathScreen.uasset Ash/Content/Ash/UI/Windows/WBP_AshMapView.uasset Ash/Content/Ash/Core/BFL_AshUI.uasset Ash/Content/Ash/Core/Localization/ST_Ash_UI.uasset
git commit -m "Paket 7e Task 6: Anzeigen lesen replizierte Werte – Am-Boden aus AC_AshDowned (Serverzeit), Grab-Marke aus BP_AshPlayerState statt Actor-Tags, Todesbildschirm nennt den echten Aufwachpunkt, Entsättigung an der Kamera; check_tod_grab anzeige PASSED

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 7: Abschluss – Netzprüfung 300 m, Gesamtprüfung, Handtest, Doku

**Files:**
- Modify: `Tools/check_tod_grab.py` (Teil `netz`)
- Modify: `docs/reference/esrpg-lehren.md` §7 „Tod“, `docs/anleitungen/editor-einstellungen.md`
- Modify: Abnahme-Seite (Artifact `JymP8Q1RJRocW6vEQ9q8et`, Builder `Tools/archiv-altes-ash/build_abnahme.py`) – neuer Block „Tod, Grab, Wiederbeleben“

**Interfaces:**
- Consumes: alles aus Task 2–6.
- Produces: Prüfteil `netz`; Handtest-Block; Doku-Abschnitt „Tod und Grab: wo stelle ich was ein?“.

- [ ] **Step 1: Prüfteil `netz` (2 Spieler, neue Editor-Sitzung)**

```python
def n_far():
    # Gast 300 m vom Host weg (über den Rand des Testgeländes hinaus, Höhe vom Boden), dort sterben
    h, m = host(), mate()
    h.set_actor_location(unreal.Vector(0, 0, 120), False, True)
    m.set_actor_location(unreal.Vector(30000, 0, 2000), False, True)


def n_land_and_die():
    m = mate()
    give(m, "Ash_Wood_Oak", 2)
    st["m"]["pos"] = m.get_actor_location()
    st["m"]["dead"] = m
    # Gast stirbt allein am Ort (Host ist weit weg, steht aber -> erst am Boden): Ablauf über Expire erzwingen
    m.call_method("ChangeHealth", (-100000.0, False, None))
    comp(m, "AshDowned").call_method("Expire")


def n_guest_marker():
    cw = cli()
    pc = unreal.GameplayStatics.get_player_controller(cw, 0)
    bfl = unreal.load_class(None, "/Game/Ash/Core/BFL_AshUI.BFL_AshUI_C")
    loc, found = unreal.get_default_object(bfl).call_method("GetMyGrave", kwargs={"Player": pc, "world_context": cw})
    ok(found and (loc - st["m"]["pos"]).length() < 300.0, "Gast: Grab-Marke 300 m vom Host", f"({found}, {loc})")
    ws = [x for x in unreal.ObjectIterator(unreal.UserWidget) if x.get_world() == cw and x.get_class() == SCREEN_C and x.is_visible()]
    ok(bool(ws), "Gast: Todesbildschirm sichtbar")


def n_guest_woke():
    cw = cli()
    p = unreal.GameplayStatics.get_player_controller(cw, 0).get_controlled_pawn()
    ok(p is not None and p.get_editor_property("IsAlive"), "Gast: nach 13 s ohne Klick aufgewacht")


def n_take_all():
    g = graves()[-1]
    cont = [c for c in g.get_components_by_class(unreal.ActorComponent) if "Container" in c.get_class().get_name()][0]
    cont.call_method("ClearItems")
    try:
        g.call_method("AshCheckEmpty")
    except Exception:
        pass   # schon über den Dispatcher verschwunden


def n_guest_marker_gone():
    cw = cli()
    pc = unreal.GameplayStatics.get_player_controller(cw, 0)
    bfl = unreal.load_class(None, "/Game/Ash/Core/BFL_AshUI.BFL_AshUI_C")
    loc, found = unreal.get_default_object(bfl).call_method("GetMyGrave", kwargs={"Player": pc, "world_context": cw})
    ok(not found, "Gast: nach dem Leeren keine Grab-Marke")
```

```python
    "netz": [(10.0, n_far), (14.0, n_land_and_die), (16.0, n_guest_marker), (31.0, n_guest_woke), (32.0, n_take_all),
             (34.0, n_guest_marker_gone), (35.0, None)],
```

Run: `bash Tools/run_check.sh "Tools/check_tod_grab.py netz" ASH-TODGRAB` (Lauf 1 von 3 in der Abschluss-Sitzung) → `PASSED`. Liegt bei (30000, 0) kein Boden (außerhalb der Karte), den Punkt auf den entferntesten begehbaren Ort von `L_AshTests` legen (Übungsplatz/Kampfecke östlich, mindestens 150 m) und im Ledger vermerken – die Relevanzgrenze der Engine liegt bei 150 m.

- [ ] **Step 2: Gesamtprüfung**

Run nacheinander (2-Spieler-Läufe zählen; höchstens 3 je Sitzung):
`check_tod_grab.py grab`, `aufwachen`, `anzeige` (je 1 Spieler), `check_tod_zweimal.py` (ASH-TOD2), `check_windows2.py` (ASH-WINDOWS2), `check_hud.py` (ASH-HUD), `check_windows.py` (ASH-WINDOWS), `check_combat.py`, `check_survival.py`, `check_sleep_fade.py`, `check_bandits.py` (2 Spieler, Lauf 2), `check_tod_grab.py boden` (Lauf 3).
Expected: alle `PASSED`.

- [ ] **Step 3: Handtest-Block auf der Abnahme-Seite**

In `Tools/archiv-altes-ash/build_abnahme.py` Block „Tod, Grab, Wiederbeleben“ mit Urteils-Knöpfen je Punkt (Muster der vorhandenen Blöcke; Bilder als data-URI):
1. Allein sterben (Kampfecke, Bandit): Todesbildschirm, „GEFALLEN“, Bild entsättigt, Aufwachen nach 13 s ohne Klick.
2. Grab am Todesort: Jutesack sichtbar, Fenster „Grab“ zeigt Inventar + Schnellleiste, „Alles nehmen“, danach verschwindet der Sack und die Marke.
3. Ausrüstung (Leinenhemd) nach dem Tod noch angezogen.
4. In der Schlafrolle schlafen, sterben → Aufwachen neben der Schlafrolle; Text nennt „Bettrolle“; Schlafrolle aufnehmen, sterben → Startpunkt.
5. Zu zweit: Freund fällt → liegt, „noch 29 s“; du hältst E an ihm → Balken bei ihm, nach 3 s steht er mit wenig Leben; loslassen nach 1 s → Balken zurück.
6. Zu zweit: Schwerthieb auf den Freund → kein Schaden.
7. Zu zweit: zweimal sterben ohne Grab zu leeren → zwei Säcke, Marke auf dem neueren; Freund öffnet dein Grab.
8. Annahmen 1–10 aus dem Kopf dieses Plans: je „passt / ändern“.
Dann `python Tools/archiv-altes-ash/build_abnahme.py` und die Seite neu veröffentlichen (gleiche Adresse), Link an S7even.

- [ ] **Step 4: Doku**

- `docs/reference/esrpg-lehren.md` §7, Absatz „Tod“ ergänzen: Ash überschreibt `ChangeHealth`, `MakeDeathLoot`, `AddRespawnItems_BPI`, `TryInteract`, `CheckCanInteract_BPI`, `GetInteractionText_BPI` in `BP_AshPlayerCharacter` (Kopien Stand V5 10.10.2026, bei ESRPG-Update abgleichen, `Tools/add_tod_grab.mjs`); Ablauf Tod → am Boden/Grab → Wiedereinstieg → `AshAfterRespawn`; Werte am PlayerState.
- `docs/anleitungen/editor-einstellungen.md`, neuer Abschnitt „Tod und Grab: wo stelle ich was ein?“: Zeit am Boden, Halten-Dauer, Leben beim Aufstehen, Reichweite → `/Game/Ash/Systems/Combat/AC_AshDowned` (Kategorie „Ash|Tuning“ in den Klassen-Standardwerten); Grab-Modell und Name → `/Game/Ash/Items/BP_AshGrave` (Bauteil-Modell, `ContainerName`, `DestroyTime`); Grundausstattung nach dem Aufwachen → ESRPG `RespawnEquipmentHandle` an der Spielfigur; Texte → `Tools/ash_tables/ash_ui_strings.csv`.

- [ ] **Step 5: Abschluss-Commit**

```bash
git add Tools/check_tod_grab.py Tools/archiv-altes-ash/build_abnahme.py docs/reference/esrpg-lehren.md docs/anleitungen/editor-einstellungen.md .superpowers/sdd/2026-10-10-paket-7e-tod-grab/progress.md
git commit -m "Paket 7e Task 7: Netzprüfung 300 m (Grab-Marke beim Gast), Gesamtprüfung, Handtest-Block, Doku

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

Danach: frischer Prüfer für den ganzen Zweig (Ledger „Final review“), Gedächtnis-Eintrag (Muster „Spieler-Daten über den Tod am BP_AshPlayerState, Anzeigen lesen replizierte Werte“), Paket 8 bekommt im Entwurf den Hinweis „Grab, Aufwachpunkt, gemerkte Ausrüstung am `BP_AshPlayerState` speichern/laden; Flaggen-Ort ebenso dort (`AshFlagLocation`)“.

- **Erinnerung (S7even 10.10.):** Erfahrungsverlust beim Tod bleibt erstmal; beim Bau dieses Pakets (Task 1/2) S7even erneut fragen.
