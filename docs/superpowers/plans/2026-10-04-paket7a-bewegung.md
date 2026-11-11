# Paket 7a Bewegung (Kampf) – Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Der Spieler-Kampf fühlt sich „fordernd, aber fair“ an: Ausweichen mit Unverwundbarkeit, Block nur nach vorn mit Ausdauerkosten, Parieren im ersten Moment des Blocks, Angriffe kosten Ausdauer mit kurzer Regenerationspause, Lock-on per Taste, Treffer-Reaktion nach Richtung, Lebensbalken nur beim anvisierten oder gerade getroffenen Gegner, Schadenszahlen standardmäßig aus.

**Architecture:** Alles am Spieler (`BP_AshPlayerCharacter`) und in zwei neuen Bauteilen (`AC_AshDodge`, `AC_AshLockOn`). Der zentrale Haken ist die ESRPG-Funktion `CheckBlocking(DamageData, InstigatedBy, DamageCauser, HitInfo) → bool` aus `BP_Character_Base`: Jeder Treffer (Nahkampf der KI und der Spieler, Pfeile) läuft auf dem Server über `BP_DamageSystemLibrary.ApplyAdvancedPointDamage` → `ApplyPointDamage_BPI` → `CheckBlocking` → `HitBlocked` bzw. `DamageTaken`. Wir überschreiben `CheckBlocking` im Kind vollständig (ohne Eltern-Aufruf – der DSL kann keine `Parent:`-Knoten anlegen) und entscheiden dort Block-Kegel, Parieren, Block-Ausdauer und die Richtung der Treffer-Reaktion. Unverwundbarkeit beim Ausweichen über den Engine-Schalter `bCanBeDamaged` (die Bibliothek prüft ihn vor jedem Treffer).

**Tech Stack:** UE 5.8.3, ESRPG V5, Blueprint-DSL über Epics Unreal MCP (`write_graph_dsl`, `add_function_graph`, `create_node`/`connect_pins`), Engine-Python über `Tools/ue_remote.py`, Prüfungen in Play mit 2 Fenstern (Listen Server) über `Tools/run_check.sh`.

**Spec:** `docs/superpowers/specs/2026-09-28-ash-slice-v2-design.md` §4.2 „Kampf“ + Absatz „Fragerunde Kampf 03./04.10.“; Gliederung in `docs/archiv/vor-umps/superpowers/plans/2026-09-28-ash-slice-v2-teil1.md` Task 7 (7a). ESRPG-Befunde: `C:/Users/s7eve/AppData/Local/Temp/claude/G--Game/e414c90e-4408-497b-9d1a-8efd11624ab7/scratchpad/esrpg_combat_research.md` (Recherche 04.10.; in Task 1 nach `docs/reference/esrpg-lehren.md` §7 übernehmen, der Scratchpad ist flüchtig).

## Global Constraints

- Engine 5.8.3, Editor-Sprache Englisch (sonst leere DSL). Kein C++.
- Kein Kompilieren und keine Klassen-Standardwerte während Play; jedes Skript prüft `is_in_play_in_editor()`.
- Nie `set_editor_property` an Play-Actors (Lehre 29.09.); in Play nur Funktionen aufrufen (`set_actor_location`, `call_method`, …).
- ESRPG-Blueprints und -Tabellen nicht ändern, wo ein Kind reicht; jeder ESRPG-Eingriff → `docs/reference/esrpg-lehren.md` + Sicherung. Nach dem Lesen von ESRPG-BPs „Don't Save“.
- DSL-Regeln: eigene Funktionen mit Rückgabe erst per `(bind x (CallFunction|…))`; eine Verzweigung ist die letzte Anweisung ihres Blocks; nie einen Graphen mit `Parent:`-Knoten per DSL schreiben; Override = `add_function_graph` mit dem geerbten Namen.
- BP-Bibliotheksfunktionen aus Python: versteckter Welt-Parameter steht je nach Kompilier-Stand vorn oder hinten → beide Reihenfolgen versuchen (wie `check_lumen_option.py`).
- `EditorAssetLibrary` antwortet während Play nicht → Klassen/Assets vor `editor_request_begin_play()` laden und merken.
- Neue Eingabe-Aktionen (`DefaultInput.ini`) sind dem Blueprint-Editor erst nach einem **Editor-Neustart** bekannt (`explorer.exe "G:\Game\Ash\Ash.uproject"`, ~2,5 Min. bis MCP antwortet, dann `L_AshTests` laden).
- Neue Content-Ordner nur nach Absprache: `Content/Ash/Systems/Combat/` ist in Spec §3.1/Plan Task 7 vorgesehen; Animationen nach `Content/Ash/Characters/Animations/Retargeted/`, Hersteller-Pakete nach `Content/Vendor/<Paket>/` (Lager-Regel Spec §3.1).
- Werte (Spec): Ausweichen 20 Ausdauer, 0,3 s unverwundbar, 0,8 s Abklingzeit; Parieren erste 0,2 s des Blocks, Angreifer taumelt 1,5 s; Spieler 100 Leben; Angriff 15 Ausdauer; Block 10 je abgefangenem Treffer; Regenerationspause 1 s; Block-Kegel 120°; Lock-on-Reichweite 25 m.
- Kein schwerer Angriff in 7a: ESRPG kennt nur eine Kombo-Kette (Befund §3) → `StaminaCostHeavy 30` entfällt bis es schwere Angriffe gibt.
- Tasten: Ausweichen **Left Alt** (`AshDodge`), Lock-on **mittlere Maustaste** (`AshLockOn`) – beide in `DefaultInput.ini` frei (geprüft 04.10.).
- Jede Aufgabe endet mit grünen Prüfungen (2 Spieler, Listen Server) und einem Commit (nur eigene Dateien; nie `Ash/Ash.uproject`, `MH_Ash_M.uasset`, `docs/konzept`, `docs/roadmap`).

## Review Focus

1. **Mitspieler (Client) weicht aus / blockt / pariert** – Unverwundbarkeit, Block-Start-Zeit und Ausdauer liegen auf dem Server; ein Client darf nicht nur bei sich selbst ausweichen → Tests in Task 3 (Parieren auf dem Server mit Block-Start vom Client) und Task 6 (Ausweichen des Mitspielers).
2. **Treffer ohne Verursacher** (Falle, Pfeil mit totem Schützen, `DamageCauser` ungültig) darf `CheckBlocking` nicht abstürzen lassen und wird wie „von vorn“ behandelt → Test in Task 3.
3. **Ausdauer reicht nicht** für Block oder Ausweichen → Block bricht (voller Treffer), Ausweichen passiert nicht und kostet nichts → Tests in Task 3 und 6.
4. **Lock-on-Ziel stirbt oder ist zu weit weg** → Lock-on löst sich (bzw. springt auf den nächsten), Kamera bleibt frei bedienbar → Test in Task 4.
5. **Tod während der Unverwundbarkeit** (z. B. Sturz) → `bCanBeDamaged` darf nach den 0,3 s nicht wieder auf `true` gehen, wenn die Figur tot ist → Test in Task 6.

---

### Task 1: Spike Server-Befehl (RPC) und ESRPG-Befunde sichern

Der Blueprint-DSL kann keine „Run on Server“-Ereignisse anlegen. Ausweichen braucht aber einen Server-Befehl vom Client. Spike: ein Custom Event per DSL anlegen und seine `FunctionFlags` per Python auf Server + Reliable setzen.

**Files:**
- Create: `Tools/spike_server_rpc.py`, `Tools/archiv-altes-ash/check_server_rpc.py`
- Modify: `docs/reference/esrpg-lehren.md` (neuer Abschnitt „7. Kampf“ aus dem Recherche-Bericht)

**Interfaces:**
- Produces: Hilfsfunktion `make_server_event(bp_path, event_name)` in `Tools/ash_rpc.py` (für Task 6) – setzt `FUNC_Net | FUNC_NetServer | FUNC_NetReliable` am `K2Node_CustomEvent` und kompiliert. Ergebnis im Ledger: „RPC per Python möglich: ja/nein“.

- [ ] **Step 1: Prüfung schreiben** – `Tools/archiv-altes-ash/check_server_rpc.py`: Play (2 Fenster), im **Client**-Pawn `AshRpcProbe` aufrufen (`call_method`), nach 1 s im **Server**-Pawn derselben Figur die Variable `AshRpcCount` lesen; erwartet 1. (Pawn des Mitspielers in der Server-Welt = zweiter `BP_AshPlayerCharacter`, der nicht lokal gesteuert ist.)

```python
# Prüfung Server-Befehl (Paket 7a Task 1). Aufruf: Tools/run_check.sh Tools/archiv-altes-ash/check_server_rpc.py ASH-RPCCHECK
import unreal
TAG = "ASH-RPCCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
PC = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "i": 0, "errs": []}


def worlds():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def remote_pawn(w):
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, PC) if not p.is_locally_controlled()][0]


def local_pawn(w):
    return [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, PC) if p.is_locally_controlled()][0]


def call_on_client():
    local_pawn(worlds()[1]).call_method("AshRpcProbe")


def check():
    n = remote_pawn(worlds()[0]).get_editor_property("AshRpcCount")
    print(f"{TAG} Server-Zähler nach Client-Aufruf: {n}")
    if n != 1:
        st["errs"].append(f"Server-Zähler {n}, erwartet 1")


STEPS = [(10.0, call_on_client), (11.5, check), (12.0, None)]


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} ({len(st['errs'])} Fehler)")
        return
    t, fn = STEPS[st["i"]]
    if st["t"] < t:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        st["errs"].append(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
```

- [ ] **Step 2: Laufen lassen – scheitert** (Funktion `AshRpcProbe` fehlt). Run: `Tools/run_check.sh Tools/archiv-altes-ash/check_server_rpc.py ASH-RPCCHECK` · Expected: `FAILED` (Ausnahme „AshRpcProbe“).

- [ ] **Step 3: Probe bauen** – per MCP an `BP_AshPlayerCharacter`: Variable `AshRpcCount` (int), Custom Event `AshServerRpcProbe` (`add_event`), dessen Körper `(Variables|Default|SetAshRpcCount (+ (Variables|Default|GetAshRpcCount) 1))` (über `create_node`+`connect_pins`, da Event-Graph), Funktion `AshRpcProbe` = Aufruf des Events. Dann `Tools/spike_server_rpc.py`:

```python
import unreal
bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
FLAGS = unreal.FunctionFlags if hasattr(unreal, "FunctionFlags") else None
nodes = [n for n in unreal.ObjectIterator(unreal.K2Node_CustomEvent)
         if n.get_outermost() == bp.get_outermost() and str(n.get_editor_property("custom_function_name")) == "AshServerRpcProbe"]
print("ASH-RPC Knoten", len(nodes))
n = nodes[0]
print("ASH-RPC vorher", n.get_editor_property("function_flags"))
# FUNC_Net 0x40, FUNC_NetReliable 0x80, FUNC_NetServer 0x200000
n.set_editor_property("function_flags", n.get_editor_property("function_flags") | 0x40 | 0x80 | 0x200000)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print("ASH-RPC nachher", n.get_editor_property("function_flags"))
```

Falls `K2Node_CustomEvent` in Python nicht erreichbar ist oder `function_flags` nicht schreibbar: **Rückfall** = ESRPG-Weg über die vorhandenen Server-Befehle (`TryInteract(Server)` → `TryInteract_BPI` mit eigener Interaktions-Zeile) – im Ledger als Ruling festhalten, Task 6 nutzt dann diesen Weg.

- [ ] **Step 4: Prüfung grün** – Expected: `ASH-RPCCHECK PASSED`, Zähler 1. Danach Probe-Variable/Event/Funktion wieder entfernen (`remove_variable`, `delete_node`, `remove_function_graph`), `Tools/ash_rpc.py` mit `make_server_event()` aus dem Spike behalten.
- [ ] **Step 5: ESRPG-Befunde sichern** – Recherche-Bericht als `docs/reference/esrpg-lehren.md` §7 „Kampf“ (Schadensweg, Block, Angriff, Ausdauer, Treffer-Reaktion, Lebensbalken/Schadenszahlen, Tod/Respawn) – nur Fakten mit Funktionsnamen.
- [ ] **Step 6: Commit** – `git add Tools/spike_server_rpc.py Tools/ash_rpc.py Tools/archiv-altes-ash/check_server_rpc.py docs/reference/esrpg-lehren.md Ash/Content/Ash/Characters/Player/BP_AshPlayerCharacter.uasset` · `git commit -m "Paket 7a Task 1: Server-Befehl per Python (Spike), ESRPG-Kampf-Befunde"`

---

### Task 2: Testpuppen, Kampfwerte, Ausdauer

**Files:**
- Create: `Tools/archiv-altes-ash/setup_combat.py` (Kampfwerte am Spieler-CDO, Standard Schadenszahlen aus), `Tools/place_combat_dummies.py` (zwei Puppen auf `L_AshTests`), `Tools/archiv-altes-ash/add_combat.mjs` (Variablen; wächst in Task 3–7), `Tools/archiv-altes-ash/check_combat.py` (Prüfung; wächst in Task 3–7)
- Modify: `BP_AshPlayerCharacter` (Variablen, Standardwerte), `L_AshTests` (Ordner „Kampftest“)

**Interfaces:**
- Produces (Variablen an `BP_AshPlayerCharacter`, Kategorie `Ash|Combat`): `ParryWindow 0.2`, `BlockConeDegrees 120.0`, `BlockStaminaCost 10.0`, `StaggerSeconds 1.5`; Zustand `AshBlockStart: float` (Server). Die Werte für Lock-on (`LockOnRange 2500.0`, `LockOnConeDegrees 60.0`, `TargetBarSeconds 5.0`) liegen an `AC_AshLockOn` (Task 4), die fürs Ausweichen (`DodgeStaminaCost 20.0`, `DodgeCooldown 0.8`, `DodgeIFrames 0.3`, Zustand `LastDodge`) an `AC_AshDodge` (Task 6) – `setup_combat.py` setzt sie dort, sobald es die Bauteile gibt. ESRPG-Werte am Kind-CDO: `AttackEnergyConsumption` = −15 (bzw. +15, **gleiche Vorzeichen-Konvention wie der ESRPG-Standard** – in Step 3 lesen), `BlockEnergyRestorationTime` = 1.0.
- Testpuppen: `Kampf_Puppe_A` (2 m vor dem Testpunkt), `Kampf_Puppe_B` (6 m daneben) – `BP_Character_Human_Melee`, `auto_possess_ai = DISABLED` (stehen still, greifen nicht an), Ordner „Kampftest“, Tag `AshKampfPuppe`; Testpunkt = Label `Kampf_Testpunkt` (TargetPoint).

- [ ] **Step 1: Prüfung schreiben** – `Tools/archiv-altes-ash/check_combat.py` Teil „Daten“ (ohne Play): Variablen da und Werte wie oben; `AttackEnergyConsumption` Betrag 15; `BlockEnergyRestorationTime` 1.0; auf `L_AshTests` zwei Actors mit Tag `AshKampfPuppe`, ohne KI-Besitz; Teil „Ausdauer“ (Play): Host-Figur `ChangeEnergy(-15, False)` (Vorzeichen wie ESRPG), Energie merken; nach 0,7 s **nicht** gestiegen (Pause 1 s), nach 2,5 s gestiegen. Grundgerüst (Welten, `tick`, `STEPS`) wie `Tools/archiv-altes-ash/check_weather_control.py`.
- [ ] **Step 2: Laufen lassen – scheitert** (Variablen fehlen). Expected: `FAILED`.
- [ ] **Step 3: Bauen** – `add_combat.mjs` (`ensureVars` wie `Tools/archiv-altes-ash/add_weather_control.mjs`), dann `setup_combat.py`: CDO lesen (`AttackEnergyConsumption`, `BlockEnergyRestorationTime`, `BaseEnergyRestoration`, Attribut `EnergyRegeneration` des Spieler-Presets in `DT_Attributes`), Werte setzen, Speichern. **Falls `EnergyRegeneration` > 0:** diese zweite, nie pausierte Regeneration (`BP_Character_Base.UpdateStates`) macht die 1-s-Pause wirkungslos → im Ash-Spieler-Preset auf 0 und `BaseEnergyRestoration` um denselben Wert erhöhen (Ruling + `reference/esrpg-lehren.md`, falls ESRPG-Tabelle). Schadenszahlen: Standard der Spieleinstellung `ShowFloatingText` (in `BP_GameSave_Settings`/`BP_GameInstance`, Befund §6) auf `false`; prüfen, dass das ESRPG-Einstellungsmenü den Schalter zeigt (Zeile vorhanden → nichts weiter; sonst Zeile wie `WBP_AshLumenOption` ergänzen). `place_combat_dummies.py` setzt Puppen + Testpunkt (Höhe per Linien-Abfrage auf den Boden).
- [ ] **Step 4: Prüfung grün** – Expected: `ASH-COMBATCHECK PASSED`.
- [ ] **Step 5: Rückfall** – `check_survival.py`, `check_first_person.py` → `PASSED`.
- [ ] **Step 6: Commit** – Skripte, `BP_AshPlayerCharacter`, Einstellungs-Asset, Karten-Actors der Testkarte (nur neue Puppen/Testpunkt).

---

### Task 3: Block nur nach vorn, Block-Ausdauer, Parieren

**Files:**
- Modify: `Tools/archiv-altes-ash/add_combat.mjs` (Override `CheckBlocking`, Neuschrieb `SetBlockingMode`, Hilfsfunktion `AshAngleTo`), `Tools/archiv-altes-ash/check_combat.py` (Teil „Block“)

**Interfaces:**
- Consumes: Variablen aus Task 2; ESRPG `IsBlocking`, `ShouldBlocking`, `DoesDamageBreakBlock(DamageData)`, `ChangeEnergy(Value, Percent)`, `Energy`, `ResetInteractionStates`, `TryPlayMontageOrAnimation`, `DefaultHitReactionAnim`.
- Produces: `AshAngleTo(Other: Actor) → float` (Grad zwischen Blickrichtung der Figur und Richtung zum Actor, 0–180; ungültig → 0 = „von vorn“), `CheckBlocking` (Override), `SetBlockingMode` (Neuschrieb: merkt `AshBlockStart` mit Spielzeit).

- [ ] **Step 1: Prüfung erweitern** – Teil „Block“ (Play, Host). Treffer werden über die ESRPG-Bibliothek ausgelöst, Verursacher = `Kampf_Puppe_A`:

```python
def hit(victim, causer, dmg=30.0):
    lib = unreal.get_default_object(DMG_LIB)          # BP_DamageSystemLibrary, vor Play geladen
    w = victim.get_world()
    try:
        data = lib.call_method("MakeCommonDamageData", (dmg, MELEE_TYPE, w))
    except TypeError:
        data = lib.call_method("MakeCommonDamageData", (w, dmg, MELEE_TYPE))
    data = data[-1] if isinstance(data, tuple) else data
    loc = causer.get_actor_location() if causer else victim.get_actor_location()
    args = (victim, data, loc, unreal.HitResult(), None, causer)
    try:
        lib.call_method("ApplyAdvancedPointDamage", args + (w,))
    except TypeError:
        lib.call_method("ApplyAdvancedPointDamage", (w,) + args)


def face(pawn, target, back=False):
    d = target.get_actor_location() - pawn.get_actor_location()
    yaw = unreal.MathLibrary.make_rot_from_x(d).yaw + (180.0 if back else 0.0)
    pawn.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    pawn.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)
```

Abläufe (je eigener Schritt in `STEPS`, Gesundheit über `Health`, Ausdauer über `Energy` lesen):
  1. ohne Block, von vorn → Leben −30 (±1).
  2. `SetBlockingMode(True)`, 1,2 s warten (Block_Cycle setzt `IsBlocking`), von vorn → Leben unverändert, Ausdauer −10.
  3. weiter blockend, **von hinten** (`face(..., back=True)`) → Leben −30.
  4. Block los, 0,5 s, `SetBlockingMode(True)` und im selben Schritt Treffer von vorn (innerhalb 0,2 s) → Leben unverändert, Puppe spielt eine Montage (`get_mesh().get_anim_instance().is_any_montage_playing()`), Ausgabe „pariert“.
  5. Ausdauer per `ChangeEnergy` unter 10 bringen, blockend von vorn → Leben −30 (Block bricht).
  6. Treffer **ohne Verursacher** (`causer=None`) blockend → kein Absturz, Leben unverändert (Review-Fokus 2).
  7. **Mitspieler:** Client-Pawn ruft `SetBlockingMode(True)` (im Client-Fenster), 0,1 s später Treffer auf dessen Server-Pawn von vorn → pariert (Review-Fokus 1). Falls ESRPG `SetBlockingMode` nur lokal ausführt: siehe Step 3.
  Zwischen den Abläufen Leben/Ausdauer über `ChangeHealth`/`ChangeEnergy` (ESRPG) auffüllen.

- [ ] **Step 2: Laufen lassen – scheitert** (Abläufe 3, 4, 5 rot: ESRPG blockt rundum, ohne Kosten, ohne Parieren). Expected: `FAILED`.

- [ ] **Step 3: Bauen** – vorher `read_graph_dsl` auf `BP_Character_Player:ItemSubInteraction` und `SetBlockingMode`: läuft `SetBlockingMode` auf dem Server? (`ShouldBlocking` repliziert / Server-Pfad?) **Wenn nur lokal:** `SetBlockingMode`-Neuschrieb ruft zusätzlich den Server-Befehl `AshServerBlockStart` (Task 1, `make_server_event`), der `AshBlockStart` auf dem Server setzt.

```js
// add_combat.mjs – Ausschnitt Task 3
const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const C = n => `(Variables|Ash|Combat|Get${n})`;
await writeFn(CH, "AshAngleTo", [["Other", { class: "/Script/Engine.Actor" }], ["Degrees", "float", "out"]], `(fn AshAngleTo (Other)
  ; Winkel zwischen Blickrichtung und Richtung zum Actor (0 = genau vorn); ohne Actor 0 (wie von vorn)
  (Utilities|IsValid Other
    (:"Is Valid"
      (bind to (Math|Vector|Normalize (- (Transformation|GetActorLocation :self Other) (Transformation|GetActorLocation))))
      (bind fwd (Math|Vector|GetForwardVector (Transformation|GetActorRotation)))
      (return (Math|Trig|DEGACOS (Math|Float|Clamp(Float) (Math|Vector|Dot(Vector) (.xy0 to) (.xy0 fwd)) -1.0 1.0))))
    (:"Is Not Valid"
      (return 0.0))))`);
await writeFn(CH, "SetBlockingMode", [], `(fn SetBlockingMode (NewBlocking)
  ; wie ESRPG, dazu Beginn des Blocks merken (Parier-Fenster, Spec: erste 0,2 s)
  (Variables|State|Interactions|SetShouldBlocking NewBlocking)
  (Variables|Ash|Combat|SetAshBlockStart (select NewBlocking (Utilities|Time|GetGameTimeinSeconds) -100.0)))`);
await writeFn(CH, "CheckBlocking", [], `(fn CheckBlocking (DamageData InstigatedBy DamageCauser HitInfo)
  ; Server, jeder Treffer: Parieren (erste ParryWindow s des Blocks), Block nur im Frontkegel, Block kostet Ausdauer
  (bind angle (CallFunction|AshAngleTo :Other DamageCauser))
  (bind front (<= angle (* 0.5 ${C("BlockConeDegrees")})))
  (bind breaks (DamageSystemLibrary|DamageProperties|DoesDamageBreakBlock DamageData))
  (bind parry (and (and (Variables|State|Interactions|GetShouldBlocking) front)
                   (<= (- (Utilities|Time|GetGameTimeinSeconds) ${C("AshBlockStart")}) ${C("ParryWindow")})))
  (bind enough (>= (Variables|State|Energy|GetEnergy) ${C("BlockStaminaCost")}))
  (bind blocks (and (and (Variables|State|Interactions|GetIsBlocking) front) (and enough (not breaks))))
  (if parry
    (CallFunction|AshStagger :Target DamageCauser)
    (return true)
    (elif blocks
      (State|ChangeEnergy :Value (* -1.0 ${C("BlockStaminaCost")}) :Percent false)
      (return true))
    (else
      (return false))))`);
await writeFn(CH, "AshStagger", [["Target", { class: "/Script/Engine.Actor" }]], `(fn AshStagger (Target)
  ; Angreifer taumelt: Angriff abbrechen, Treffer-Reaktion; 1,5 s Handlungssperre fuer KI-Gegner folgt in 7b
  (bind ch (Utilities|Casting|CastToBP_Character_Base :Object Target
    (:then
      (Class|BPCharacterBase|ResetInteractionStates :self ch)
      (bind row (Class|BPCharacterBase|GetDefaultHitReactionAnim :self ch))
      (bind (montage anim) (Class|BPCharacterBase|GetInteractionPlayData :self ch :Row row))
      (Class|BPCharacterBase|TryPlayMontageOrAnimation :self ch :Montage montage :Animation anim))
    (:CastFailed))))`);
```

Knotennamen vor dem Schreiben mit `find_node_types` (+ `context_pins: []`) bestätigen: `DEGACOS`, `GetGameTimeinSeconds`, `ChangeEnergy` (Vorzeichen wie Task 2), der ESRPG-Weg für die Treffer-Reaktion: so, wie `BP_Character_Player.DamageTaken` aus `DefaultHitReactionAnim` die Abspiel-Daten holt (`STR_InteractionPlayData` brechen → `TryPlayMontageOrAnimation`, Befund §5) – die Namen `GetDefaultHitReactionAnim`/`GetInteractionPlayData` oben stehen für genau diese Knoten aus dem gelesenen DSL und werden 1:1 durch sie ersetzt. Override anlegen: `add_function_graph(CH, "CheckBlocking")` (geerbter Name → echter Override), dann DSL. **Kein `Parent:`-Knoten** (ESRPG-Original nur `IsBlocking AND NOT BreakBlock`, steckt vollständig im Neuschrieb).

- [ ] **Step 4: Prüfung grün** – Expected: `ASH-COMBATCHECK PASSED`, Ausgabe je Ablauf (z. B. „von hinten: −30“, „pariert: Puppe reagiert“).
- [ ] **Step 5: Rückfall** – `check_survival.py`, `check_first_person.py`, `check_campfire_damage.py` (Feuer-Schaden läuft über denselben Weg!) → `PASSED`.
- [ ] **Step 6: Commit** – `Tools/archiv-altes-ash/add_combat.mjs`, `Tools/archiv-altes-ash/check_combat.py`, `BP_AshPlayerCharacter` · Message „Paket 7a Task 3: Block nur nach vorn, Block kostet Ausdauer, Parieren“.

---

### Task 4: Lock-on, Lebensbalken am Ziel, Schadenszahlen-Schalter

**Files:**
- Create: `/Game/Ash/Systems/Combat/AC_AshLockOn` (ActorComponent, nur lokal), `Tools/archiv-altes-ash/add_lockon.mjs`
- Modify: `Ash/Config/DefaultInput.ini` (`+ActionMappings=(ActionName="AshLockOn",…,Key=MiddleMouseButton)`), `BP_AshPlayerCharacter` (Bauteil + Taste), `Tools/archiv-altes-ash/check_combat.py` (Teil „Lock-on“)

**Interfaces:**
- Consumes: eigene Variablen `LockOnRange`, `LockOnConeDegrees`, `TargetBarSeconds` (Kategorie `Ash|Combat`, Werte über `setup_combat.py`); ESRPG `BP_Character_Base.StateWidget` (Widget-Bauteil, `UI_WorldCharacterState`), `IsAlive`.
- Produces: `AC_AshLockOn.ToggleLockOn()`, `LockedTarget: BP_Character_Base` (lokal), `NoteHit(Target)` (merkt Zeitpunkt für den Lebensbalken), Tick: Kamera-Gier zum Ziel (`SetControlRotation`, weich, Neigung bleibt frei), Lösen bei Tod/Abstand > 1,2 × Reichweite, bei Tod des Ziels automatisch das nächste im Kegel. Lebensbalken: jedes `BP_Character_Base` außer Spielern bekommt lokal `StateWidget` sichtbar nur wenn `== LockedTarget` oder in den letzten `TargetBarSeconds` getroffen.

- [ ] **Step 1: Prüfung erweitern** – Teil „Lock-on“ (Play, Host, vor `Kampf_Puppe_A` stehend, Blick zu A): `ToggleLockOn` → `LockedTarget == A`; Blick 90° wegdrehen, 1 s warten → Kamera-Gier wieder innerhalb 10° zu A; `StateWidget` von A sichtbar, von B nicht; `ToggleLockOn` → frei; A „töten“ (`ChangeHealth` auf 0 über ESRPG oder Schaden 999) während Lock-on → `LockedTarget` wird B (im Kegel) oder leer; Abstand > 30 m (`set_actor_location`) → leer (Review-Fokus 4). Ein Treffer des Spielers auf B (`NoteHit(B)`) → B-Balken 5 s sichtbar, nach 6 s weg.
- [ ] **Step 2: Laufen lassen – scheitert.** Expected: `FAILED` (Bauteil fehlt).
- [ ] **Step 3: Bauen** – Taste in `DefaultInput.ini`, **Editor-Neustart**; `add_lockon.mjs`: Bauteil anlegen (Python `BlueprintFactory`, Elternklasse `ActorComponent`), Variablen, Funktionen:

```js
const T = n => `(Variables|Ash|Combat|Get${n})`;   // Werte am Bauteil
const V = n => `(Variables|Default|Get${n})`;      // Zustand (BestAngle, BestTarget, LockedTarget)
await writeFn(LO, "FindTarget", [["Best", { class: "/Game/EasySurvivalRPG/Blueprints/Characters/BP_Character_Base.BP_Character_Base_C" }, "out"]], `(fn FindTarget ()
  ; lebender Nicht-Spieler im Blickkegel und in Reichweite mit dem kleinsten Winkel zur Kamera
  (bind pcm (Game|GetPlayerCameraManager :PlayerIndex 0))
  (bind cam (Camera|GetCameraLocation :self pcm))
  (bind fwd (Math|Vector|GetForwardVector (Camera|GetCameraRotation :self pcm)))
  (Variables|Default|SetBestAngle 999.0)
  (Variables|Default|SetBestTarget None)
  (for c (Utilities|GetAllActorsOfClass BP_Character_Base)
    (bind dir (- (Transformation|GetActorLocation :self c) cam))
    (bind ang (Math|Trig|DEGACOS (Math|Vector|Dot(Vector) (Math|Vector|Normalize dir) fwd)))
    (bind ok (and (and (Class|BPCharacterBase|GetIsAlive :self c) (not (Utilities|Casting|IsA c BP_Character_Player)))
                  (and (< (Math|Vector|VectorLength dir) ${T("LockOnRange")}) (< ang (* 0.5 ${T("LockOnConeDegrees")})))))
    (Variables|Default|SetBestTarget (select (and ok (< ang ${V("BestAngle")})) c ${V("BestTarget")}))
    (Variables|Default|SetBestAngle (select (and ok (< ang ${V("BestAngle")})) ang ${V("BestAngle")})))
  (return ${V("BestTarget")}))`);
```

dazu `ToggleLockOn` (frei ↔ `FindTarget`), `TickLockOn(DeltaSeconds)` (Ziel prüfen/ersetzen, `RInterpTo` der Kontroll-Gier zum Ziel, 8/s), `UpdateBars()` (alle 0,2 s per Timer: Sichtbarkeit der `StateWidget`s), `NoteHit(Target)`. Knotennamen per `find_node_types` bestätigen (`IsA` → ggf. Cast + Erfolgs-Zweig; `GetAllActorsOfClass` mit Klassen-Pin). Bauteil am Spieler: `SubobjectDataSubsystem` wie `AC_AshTemperature` (Tools/archiv-altes-ash/setup_paket6.py). Taste `AshLockOn` → `ToggleLockOn` wie `AshToggleCamera` in `Tools/add_first_person.mjs` (Event-Knoten + `connect_pins`). `NoteHit`: im ESRPG-Treffer des Spielers – Hook prüfen (`TraceDealDamage_Server` liegt auf dem Server; der Balken ist lokal) → einfachster Weg: im Client `PlayHitReaction_BPI` (Angreifer-Kamerawackeln, Befund §3) des Spielers überschreiben/anhängen und dort `NoteHit(LockedTarget oder nächster Gegner vor der Kamera)`; Entscheidung im Ledger.
- [ ] **Step 4: Prüfung grün** – Expected: `PASSED` mit „Lock-on A“, „Kamera folgt (x°)“, „Balken A an, B aus“, „Ziel tot → B“, „zu weit → frei“.
- [ ] **Step 5: Rückfall** – `check_first_person.py` (Kamera!), `check_survival.py` → `PASSED`.
- [ ] **Step 6: Commit** – `DefaultInput.ini`, `AC_AshLockOn`, `BP_AshPlayerCharacter`, Skripte.

---

### Task 5: Animationen (Ausweichen, Treffer nach Richtung)

**Files:**
- S7even: Close Combat Animset (Fab, 5.6) ins Lager-Projekt `G:\AshLager` holen (wie Wolf, `docs/reference/vendor-migrationen.md`).
- Claude: `Tools/archiv-altes-ash/lager_deps.py`/`lager_migrate.py` für die ausgewählten Animationen nach `Content/Vendor/CloseCombatAnimset/`; Retarget auf MetaHuman (`Tools/archiv-altes-ash/retarget_anims.py`-Weg, Ziel `Content/Ash/Characters/Animations/Retargeted/<Name>_MH`); Montagen `AM_AshDodge_{F,B,L,R}` und `AM_AshHitReact_{F,B,L,R}` in `Content/Ash/Systems/Combat/`; Zeilen `Ash_Dodge_{F,B,L,R}`, `Ash_HitReact_{F,B,L,R}` in `DT_AshAnimations_Player` (eigene Kopie, kein ESRPG-Eingriff); Prüfung `Tools/check_combat_anims.py`.

**Interfaces:**
- Produces: 8 Montagen mit Wurzelbewegung (Ausweichen ca. 3 m, 0,6–0,8 s), Slot wie ESRPG-Angriffe (`Shooting`) bzw. der Slot, den `TryPlayMontageOrAnimation` erwartet; Tabellenzeilen für `TryPlayMontageOrAnimation`.

- [ ] **Step 1: Prüfung schreiben** – `check_combat_anims.py` (ohne Play): 8 Montagen vorhanden, Skelett `metahuman_base_skel`, Ausweichen mit `enable_root_motion`, Länge 0,4–1,2 s; 8 Zeilen in `DT_AshAnimations_Player` zeigen auf die Montagen.
- [ ] **Step 2: Laufen lassen – scheitert.**
- [ ] **Step 3: S7even** lädt Close Combat Animset ins Lager (Anleitung im Chat, ein Schritt nach dem anderen). **Bildvergleich:** Claude rendert je Kandidat (Ausweichen vorn/hinten/seitlich, Treffer vorn/hinten/links/rechts) ein Bild/kurzes Video im Lager, S7even wählt.
- [ ] **Step 4: Migrieren, umrechnen, Montagen, Tabellenzeilen** (Claude).
- [ ] **Step 5: Prüfung grün**; Lager-Prüfung `Tools/archiv-altes-ash/check_vendor_migration.py` → `PASSED`.
- [ ] **Step 6: Commit** – Vendor-Ordner (nur ausgewählte Animationen + Abhängigkeiten), umgerechnete Animationen, Montagen, Tabelle, Skripte; Eintrag in `docs/reference/vendor-migrationen.md`.

---

### Task 6: Ausweichen

**Files:**
- Create: `/Game/Ash/Systems/Combat/AC_AshDodge`, `Tools/archiv-altes-ash/add_dodge.mjs`
- Modify: `DefaultInput.ini` (`AshDodge` = Left Alt; mit Task 4 zusammen eintragen, dann nur ein Editor-Neustart), `BP_AshPlayerCharacter`, `Tools/archiv-altes-ash/check_combat.py` (Teil „Ausweichen“)

**Interfaces:**
- Consumes: Server-Befehl aus Task 1 (oder ESRPG-Rückfall), Montagen-Zeilen aus Task 5, eigene Variablen `DodgeStaminaCost`, `DodgeCooldown`, `DodgeIFrames`, `LastDodge` (Kategorie `Ash|Combat`, Werte über `setup_combat.py`), ESRPG `IsAttacking`, `UpperBody`, `Energy`, `ChangeEnergy`, `IsAlive`.
- Produces: `AC_AshDodge.TryDodge(Direction: Vector2D)` (Client → Server-Befehl `ServerDodge(Direction)`), Server: Prüfungen (Ausdauer ≥ 20, seit `LastDodge` ≥ 0,8 s, nicht `IsAttacking`/`UpperBody`, lebt) → Ausdauer −20, `bCanBeDamaged = false`, Montage nach Richtung relativ zur Blickrichtung (vorn/hinten/links/rechts; ohne Eingabe hinten), Timer `DodgeIFrames` → `bCanBeDamaged = IsAlive`. Dispatcher `OnDodged`.

- [ ] **Step 1: Prüfung erweitern** – Teil „Ausweichen“: Host `TryDodge((0,-1))` → nach 0,1 s `bCanBeDamaged` falsch, Ausdauer −20, Montage spielt; Treffer von vorn in dieser Zeit → Leben unverändert; nach 0,5 s `bCanBeDamaged` wahr; sofort zweites `TryDodge` (< 0,8 s) → nichts, Ausdauer unverändert; Ausdauer 10 → nichts (Review-Fokus 3); während Angriff (`IsAttacking` über ESRPG-Angriff `TryAttack` mit Schwert in der Hand oder `SetInteractionState`) → nichts; **Mitspieler** weicht im Client-Fenster aus → auf dem Server `bCanBeDamaged` falsch (Review-Fokus 1); Tod während der Unverwundbarkeit (Leben 0 über ESRPG) → nach 0,5 s `bCanBeDamaged` bleibt falsch (Review-Fokus 5).
- [ ] **Step 2: Laufen lassen – scheitert.**
- [ ] **Step 3: Bauen** – Bauteil + Server-Befehl (`Tools/ash_rpc.py make_server_event`), Taste `AshDodge` → `TryDodge` mit der aktuellen Bewegungs-Eingabe (`GetLastMovementInputVector` in Figur-Richtung umgerechnet), Montage über ESRPG `TryPlayMontageOrAnimation` (repliziert wie ESRPG-Angriffe; vorher per DSL-Lesen bestätigen, dass sie beim Mitspieler sichtbar ist). Mit Lock-on läuft die Rolle seitlich um das Ziel (Figur schaut dank Lock-on zum Ziel).
- [ ] **Step 4: Prüfung grün.** Expected: `PASSED`.
- [ ] **Step 5: Rückfall** – alle Kampf-, Survival-, Ich-Sicht-Prüfungen.
- [ ] **Step 6: Commit.**

---

### Task 7: Treffer-Reaktion nach Richtung

**Files:**
- Modify: `Tools/archiv-altes-ash/add_combat.mjs` (`CheckBlocking` setzt vor dem Schaden die Treffer-Animation nach Richtung), `Tools/archiv-altes-ash/check_combat.py` (Teil „Richtung“)

**Interfaces:**
- Consumes: `AshAngleTo` (Task 3), Zeilen `Ash_HitReact_{F,B,L,R}` (Task 5), ESRPG `HitReactionAnims` (Map Haltung → Tabellenzeile), aktuelle Haltung (`Stance`).
- Produces: Vor jedem nicht geblockten Treffer setzt `CheckBlocking` den Eintrag `HitReactionAnims[aktuelle Haltung]` auf die Zeile der Richtung (vorn < 45°, hinten > 135°, sonst links/rechts nach Vorzeichen des Kreuzprodukts). ESRPG `DamageTaken` spielt danach diese Zeile – kein Override von `DamageTaken` nötig.

- [ ] **Step 1: Prüfung erweitern** – Treffer von vorn/hinten/links/rechts (Puppe A, Spieler gedreht) → jeweils spielt die passende Montage (`get_current_active_montage().get_name()` == `AM_AshHitReact_F/B/L/R`), in beiden Fenstern.
- [ ] **Step 2: Laufen lassen – scheitert** (ESRPG spielt immer `A_Jess_Combat_OH_Hit_01`).
- [ ] **Step 3: Bauen** – im `else`-Zweig von `CheckBlocking` (nicht geblockt) vor `(return false)`: Richtung bestimmen, `(Utilities|Map|Add ${V("HitReactionAnims")} stance row)`; Knoten für Map und Haltung per `find_node_types` bestätigen.
- [ ] **Step 4: Prüfung grün.**
- [ ] **Step 5: Commit.**

---

### Task 8: Abschluss – alle Prüfungen, Handtest, Doku

**Files:**
- Modify: `docs/reference/esrpg-lehren.md`, `docs/analysis/2026-10-01-offene-punkte.md` (Abschnitt D), `docs/tests/week-08-checkliste.md` (neu, Teil 7a), Testseite (neue Seite „Ash Testlauf Kampf 7a“ mit Abhak-Datenbank wie „Ash Testlauf Nachtrag“), `Tools/archiv-altes-ash/export_tables.py`-Lauf

- [ ] **Step 1: Alle Prüfungen** – `check_server_rpc.py`, `check_combat.py`, `check_combat_anims.py`, `check_survival.py`, `check_first_person.py`, `check_campfire_damage.py`, `check_weather_control.py` → alle `PASSED`.
- [ ] **Step 2: Handtest-Punkte** (Testkarte, Puppen + echte Banditen gibt es erst in 7b): Ausweichen in 4 Richtungen sieht gut aus; Treffer während der Rolle tun nichts; Block von vorn hält, von hinten nicht; Parieren im ersten Moment lässt die Puppe zucken; Ausdauer begrenzt Schlagketten (ca. 6 Schläge) und erholt sich nach 1 s; Lock-on mit mittlerer Maustaste, Kamera bleibt beim Ziel, Lebensbalken nur dort; Schadenszahlen aus, im Menü einschaltbar; **Ich-Sicht-Kampf ansehen → Entscheidung A5** (automatische Schulter-Sicht im Kampf ja/nein).
- [ ] **Step 3: Tabellen exportieren, Doku, Commit** – `Tools/archiv-altes-ash/export_tables.py`, Commit „Paket 7a abgeschlossen: Prüfungen, Handtest-Punkte“.
