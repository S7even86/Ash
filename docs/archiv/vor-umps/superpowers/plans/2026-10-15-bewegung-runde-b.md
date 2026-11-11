# Bewegungs-Runde B – fünf kurze Baupläne (Liste Punkte 5–9)

Quelle: [Liste Faust + Bewegung](../../analysis/2026-10-15-liste-faust-und-bewegung.md), Teil B. Stand 15.10. abends, nur geplant, noch nichts gebaut.
Größen: klein = etwa eine Sitzung, mittel = zwei bis drei, groß = mehrere Tage mit Probe vorweg.

## Empfohlene Reihenfolge

**8 Handlungen → 6 Zustands-Haltungen → 5 Kopf schaut hin → 9 Klettern/Überspringen → 7 Schwimmen fertig.**
Begründung: Punkt 8 nutzt den erprobten Weg (Umrechnen + Tabellenzeile) und liefert gleich die Animationen für Punkt 6
(`AS_ExhaustedRest`, `AS_WarmHands`). Punkt 5 ist danach eine kleine, eigene Schicht. Punkt 9 kommt vor Punkt 7, weil das
GASP-Hochziehen („Mantle“) der fehlende Ausstieg aus dem Wasser werden kann.

## Regeln für alle fünf Punkte (aus Erinnerungen und Anleitung)

- `ABP_AshFigur` nur über `Tools/archiv-altes-ash/abp_bauen.sh <schritt>` bauen (speichert nur bei Erfolg). `BP_AshPlayerCharacter` erst **nach** den
  ABP-Schritten kompilieren. Sonst entsteht `TRASH_AC_AshCameraMode` und die nächsten ABP-Schritte scheitern bis zum Editor-Neustart.
- Vor jedem Skript prüfen, dass kein Play läuft. Play-Prüfungen nur bei eingeschaltetem Bildschirm, in kleinen Häppchen (keine Nachtketten).
- Umrechnen immer mit dem **automatischen Standard-Umrechner** (Muster `bewegung_setup.py gasp_umrechner` / `kampf_setup.py umrechner`).
  Eine vorhandene `_MH`-Datei nie überschreiben lassen.
- Jedes neue Paket: Wurzelweg messen (`wurzel_weg` in `bewegung_setup.py`). Mehr als 5 cm in einer Schleife → `force_root_lock`
  (Vorlage: Teil `bogen_wurzel`).
- Animationen spielen immer über `DT_AshAnimations_Player`, nie über die ESRPG-Tabelle.
- Lager-Editor und Ash nicht gleichzeitig offen lassen (Arbeitsspeicher).
- Maßstab ist Crimson Desert: geerdet und dezent, nichts Verspieltes. Jede Wahl kurz daran messen.

---

## 5. Kopf schaut hin – Größe: mittel

**Ziel:** Der Kopf dreht sich sanft zu nahen Personen und Dingen, zum Beispiel zu Mitspielern, Banditen, Tieren oder dem Gegenstand,
den man gerade anvisiert. Das ist nur Optik, der Körper bleibt, wie er ist.

**Was es schon gibt**
- Blick-Versatz (Aim Offset) in `Bewegung/ABP_AshJessSchicht` (`AimOffsetStateMachine`). Der Oberkörper folgt dort schon der Kamera.
- `bewegung_setup.py kopf` misst, wie weit der Kopf gegenüber `spine_05` schwenkt. Bisher dient das nur der Umrechnungs-Prüfung,
  lässt sich aber für die Prüfung weiterverwenden.
- Ein Ziel per Blickrichtung zu finden kennt `Tools/archiv-altes-ash/add_lockon.mjs` schon (`FindLookatRotation`).
- **Fehlt noch:** jede Blick-Logik. In `ABP_AshFigur` und `ABP_AshJessSchicht` gibt es keinen Look-At-Knoten.

**Quelle:** keine Animation nötig. Es reicht der Look-At-Knoten der Engine im AnimGraph. GASP bringt zwar `CR_AdjustToPOI` mit
(`G:/UnrealProjects/GASP_Umzug/Content/IsolatedExamples/LookAtPOI`), das ist aber laut GASP-Memo experimentell. Deshalb nicht verwenden.

**Bau-Schritte**
1. `ABP_AshFigur`: Variablen für Blickziel (Ort) und Blick-Stärke (0–1). In `AshUpdate` etwa 5-mal je Sekunde das nächste Ziel im
   Umkreis von rund 5 m vor der Figur suchen (Kegel ±100°), dazu ein weiches Ein- und Ausblenden.
2. AnimGraph ganz hinten (nach dem Linked Anim Graph `AshJessSchicht`): Look-At-Knoten auf `head`, eventuell geteilt mit `neck_01`,
   mit Winkelgrenze. Neuer Schritt in `Tools/archiv-altes-ash/bewegung_abp.mjs`, gebaut über `abp_bauen.sh`.
3. Abschalten in diesen Fällen: Ich-Sicht beim eigenen Spieler (die Kamera sitzt am Kopf), Montagen im `StateSlot`/`DefaultSlot`,
   Angriff, Rolle, Schwimmen, Sitzen, Tod, Bogen zielen.
4. Später, ohne Pflicht: dieselbe Schicht für die Banditen (eigene ABPs) und die Augen des MetaHuman-Gesichts. Beides fehlt noch.

**Prüfung:** neuer Teil `kopf_bew` in `Tools/archiv-altes-ash/check_gasp_bewegung.py`. Ein Test-Bandit ohne KI (wie `Kampf_Bandit_A`) steht 3 m entfernt
links vorn. Gemessen wird die Kopf-Gier gegenüber `spine_05` (Rechnung wie Teil `kopf`): mindestens 20° zum Ziel, unter 5° ohne Ziel,
0° in der Ich-Sicht.

**Du entscheidest**
- Wohin schaut die Figur? *Empfehlung:* Mitspieler, Banditen und Tiere. Von den Dingen nur das, was ESRPG gerade als Interaktions-Ziel
  anvisiert. Sonst zuckt der Kopf an jeder Kiste.
- Wie weit dreht der Kopf höchstens? *Empfehlung:* 60° zur Seite, 25° nach oben und unten, Einblenden etwa 0,4 s.

**Risiken:** Für den Koop ist nichts nötig. Jeder Rechner berechnet die Blicke selbst aus den Positionen, die ohnehin übertragen werden.
Die Leistung bleibt klein, wenn nur 5-mal je Sekunde gesucht wird. Eine Gefahr ist das doppelte Drehen zusammen mit dem Blick-Versatz
der Jess-Schicht. Darum die Blick-Stärke senken, solange die Kamera schon stark seitlich steht.

---

## 6. Zustands-Haltungen (müde, verletzt, kalt) – Größe: mittel

**Ziel:** Man sieht der Figur ihren Zustand an. Bei wenig Ausdauer verschnauft sie. Bei wenig Leben hält sie sich gebeugt (Humpeln nur,
wenn es einen ganzen Satz gibt). Bei Kälte zittert sie und wärmt sich die Hände. Alles bleibt dezent und meldet sich vor allem im Stand.

**Was es schon gibt**
- `Ash/Systems/Survival/AC_AshTemperature`: `BodyTemperature` (RepNotify), `TemperatureState` (repliziert), Schwellen `ColdBelow` und
  `FreezingBelow`, zum Testen `ForceBodyTemperature`. Gebaut von `Tools/archiv-altes-ash/add_paket6.mjs` Abschnitt 4.
- `AC_AshFatigue`: `Fatigue` (RepNotify), `ExhaustedAbove`, `AddFatigue` (Abschnitt 5).
- Ausdauer und Leben liefert ESRPG (`BP_AttributesComponent`). `State|ChangeEnergy` wird schon in `add_water.mjs` benutzt.
- Atem-Töne `breath_tired` und `breath_exhausted` aus Human Vocalizations, das schon lizenziert und für die Stimme benutzt wird.
- **Fehlt noch:** jede Zustands-Haltung im ABP.

**Quelle der Animationen**
- Free100Animations (✅ laut S7even, Download-Beleg aufheben): `SurvivalAnims/AS_ExhaustedRest` (müde), `SurvivalAnims/AS_WarmHands` (kalt).
- ALS V4 (✅ Fab): `ALS_StanceVariation_Injured` als Oberkörper-Haltung für verletzt.
- Open World Animset `ExtendedAnims/Injured` (`Anim_HurtIdle`, `Anim_HurtStrafe1–4`, `Anim_HShuffle`) ist ❓, also kein Kaufnachweis.
  Laut „Lizenz am Schluss“ darf es zum Testen benutzt werden. Die Herkunft muss in `lager-lizenzen.md` vermerkt werden.
- Ein ganzer Humpel-Satz (alle Richtungen) **fehlt noch** in allen gesichteten Paketen.

**Bau-Schritte**
1. Free100 ins Ash holen und umrechnen. Das ist derselbe Schritt wie bei Punkt 8, deshalb dort zuerst. Danach Wurzelweg und Root Lock prüfen.
2. `ABP_AshFigur`: eine Variable „Zustand“ (0 normal, 1 müde, 2 verletzt, 3 kalt). `AshUpdate` liest Ausdauer, Leben,
   `TemperatureState` und `Fatigue` vom Pawn. Die Reihenfolge, wenn mehrere zutreffen: kalt > verletzt > müde.
3. AnimGraph: Oberkörper-Schicht ab `spine_01` wie beim Ziehen (`Layered Blend per Bone`) oder als additive Pose. Sie wirkt nur ohne
   Montage, ohne Kampfhaltung und ohne Bogen. Im Stand läuft die volle Animation, in der Bewegung nur ein schwacher Anteil.
4. Zittern bei „frierend“: eine kleine additive Schleife. Der Atem-Ton kommt über Marken, wie bei der Stimme.
5. Die Grenzwerte als Variablen setzen (Vorschlag: Ausdauer < 15 %, Leben < 30 %, `TemperatureState` kalt).

**Prüfung:** neuer Teil `zustand_bew`. Er schaltet die Zustände nacheinander per `ChangeEnergy`, `ForceBodyTemperature` und ESRPG-Schaden
und misst jeweils: Zustand im ABP richtig gesetzt, Handposition gegenüber dem Normal-Stand mehr als 10 cm verschoben, nach der Erholung
wieder normal. Dazu ein Kontrollbild je Zustand.

**Du entscheidest**
- Humpeln mit den Beinen? *Empfehlung:* erst nur Oberkörper und Stand. Humpeln später, wenn ein ganzer Satz da ist (Kauf oder ❓-Paket).
- Gehört Müdigkeit (`Fatigue`, Schlaf) mit dazu oder nur die Ausdauer? *Empfehlung:* nur die Ausdauer, wie in der Liste steht.
- Atem-Töne dazu? *Empfehlung:* ja, leise, nur bei „müde“.

**Risiken:** Im Koop ist Temperatur und Müdigkeit schon repliziert. Ob ESRPG Ausdauer und Leben auch an **andere** Rechner schickt, ist
noch nicht geprüft. Falls nicht, sieht der Mitspieler die Haltung nicht. Dann braucht es eine kleine replizierte Zustands-Variable.
Bei ESRPG kann es Ärger geben: Der Effekt `Ash_Cold` macht schon langsamer, die Haltung darf das Tempo nicht noch einmal ändern.
Die Leistung ist gering.

---

## 7. Schwimmen fertig – Größe: mittel bis groß

> **ERLEDIGT 15.10.** anders als geplant: S7even wählte nur Easy Swim (gekauft) statt Open World Locomotion; Weiche hinter der
> Jess-Schicht statt davor; Ausstieg → Kapitel Klettern. Stand: Anleitung §44.3.

**Ziel:** Schwimmen bekommt ruhige Animationen für Treiben, Schwimmen (normal und schnell), Tauchen und Richtungswechsel. Dazu kommen
ein sichtbarer Einstieg und Ausstieg. Den Ausstieg hat bisher kein Paket.

**Was es schon gibt**
- Wasser-Spielablauf komplett: `AC_AshWater` (Ausdauer, Luft 45 s, Nässe, Kälte, `EntryMaxSinkSpeed`), `BP_AshWaterVolume` + `_PV`,
  gebaut über `Tools/archiv-altes-ash/setup_water.py` → `Tools/archiv-altes-ash/add_water.mjs` → `setup_water.py`.
- Heutige Animation: die alte ESRPG-Zustands-Maschine (Zustand `Swimming`) in `ABP_AshJessSchicht`, mit `A_Jess_Swim_*_MH` und
  `BS_Jess_IdleSwim_MH` unter `Characters/Animations/Retargeted`. Weiche über `IsSwimming` (`docs/reference/gasp-einbau.md`).
- Sichtungskarte im Lager `L_Sichtung_5_Schwimmen`, Nummern S1–S50 (`docs/reference/schwimm-sichtung.md`).
- Prüfungen: `check_gasp_bewegung.py wasser_neu_bew` (`into_water`, `swim_pose`, `back_to_land`), `wasser`. Dazu `check_water_all.sh`,
  dessen Teile `becken` und `unterwasser` seit 06.10. rot sind (vermutlich wegen niedriger Bildrate bei offenem Lager).

**Quelle und Lizenz**
- ✅ Fantasy Characters (S1, S2) und Quaternius UAL, CC0 (S47–S50). Quaternius ist eher stilisiert.
- ❓ Open World Locomotion (S7–S44) ist der vollständigste Satz: an der Oberfläche und unter Wasser, langsam, schnell, Sprint, additive
  Richtungen. Dazu Open World Animset (S3–S6) und Orca (S45, S46). Kein Kaufnachweis. Testen ist erlaubt, vor der Veröffentlichung klären.
- Einstieg und Ausstieg: **fehlt in allen Paketen**. Vorschlag: der Ausstieg über das GASP-Hochziehen aus Punkt 9. Der Einstieg ist der
  normale Sprung oder das Hineinlaufen.

**Bau-Schritte**
1. S7even wählt auf der Lager-Karte je Reihe einen Favoriten: Treiben, Schwimmen, Schwimmen schnell und Tauchen.
2. Die Favoriten ins Ash holen und mit einem neuen Standard-Umrechner je Paket umrechnen (Muster `kampf_setup.py umrechner/umrechnen`).
   Dann Wurzelweg und Root Lock prüfen, Tempo aus dem Wurzelweg, wie bei `bogen_wurzel`.
3. Neue Blend Spaces für Oberfläche und unter Wasser (Muster `bewegung_setup.py gasp_bs`), Achsen Richtung und Tempo.
4. **Nicht** in der alten Zustands-Maschine bauen. Per MCP lassen sich dort keine Knoten anlegen. Stattdessen in `ABP_AshFigur` auf
   AnimGraph-Ebene eine eigene Schwimm-Weiche über `IsSwimming` vor der Jess-Schicht, wie die Weiche in `gasp-einbau.md`. Tauchen trennt
   eine zweite Weiche.
5. Ausstieg: Am Ufer prüft eine Strahl-Abfrage, ob eine Kante bis etwa 1 m über dem Wasser liegt. Dann spielt das Hochziehen aus Punkt 9.
   Flaches Ufer: einfach hinauslaufen.
6. Tod im Wasser (`Death_Swimming`, `AM_Jess_Swim_Death_MH`) bleibt vorerst.

**Prüfung:** `wasser_neu_bew` erweitern. Im Wasser läuft der neue Blend Space (Name der laufenden Animation). Die Hände rutschen beim
Schwimmen nicht durch die Kapsel. Auf Tauchen-Taste wechselt es zum Unterwasser-Satz. Am Beckenrand steigt die Figur aus und steht
danach wie vorher (Becken und Fuß ±1 cm, Werte von `stand_report`). Vorher `becken` und `unterwasser` bei geschlossenem Lager einmal
grün bekommen.

**Du entscheidest**
- Welches Paket? *Empfehlung:* Open World Locomotion ansehen (am vollständigsten, passt am ehesten zu Crimson Desert), mit ❓-Vermerk.
  Fantasy Characters als saubere Rückfall-Lösung.
- Ausstieg über das Klettern aus Punkt 9? *Empfehlung:* ja, deshalb Punkt 9 zuerst.
- Bleibt die Schwimmhöhe `SWIM_SINK` 12? Mit neuen Animationen erneut ansehen.

**Risiken:** Den Randfehler aus der GASP-Probe gibt es schon heute: Am Beckenrand wechselt die Figur zwischen Gehen, Fallen und Schwimmen.
Der Ausstieg muss das sauber lösen. Im Koop ist `IsSwimming` schon auf jedem Rechner bekannt, ein Ausstieg per Montage braucht aber den
Server-Weg wie in Punkt 9. Konflikt mit ESRPG: Luft und Ausdauer laufen über ESRPG-Werte, die Animation darf daran nichts ändern.
Nach `add_paket6.mjs` immer `add_water.mjs` erneut laufen lassen.

---

## 8. Handlungen aus Free100Animations – Größe: mittel

**Ziel:** Alltägliche Überlebens-Handlungen bekommen echte Bewegungen statt der Jess-Gesten: Aufheben, Truhe, Tür, Essen, Trinken,
Behälter füllen am Wasser, Feuer anzünden, Werkbank, Pflücken.

**Was es schon gibt**
- Tabellenzeilen in `DT_AshAnimations_Player`: `Use_Food`, `Use_Drink` (heute `A_Jess_Drink_MH`, oben „komisch“), `Logout_Default`,
  `Emote_*`. Werkzeug-Zeilen `Tool_*` gehören ins Werkzeug-Kapitel, nicht hierher.
- Abspielen über ESRPG: `FindInteractionPlayData` → `TryPlayMontageorAnimation`. Das ist der Server- und Multicast-Weg, schon koop-fähig.
  Kanäle: `UpperBody`, `StateSlot`, `DefaultSlot`.
- Weg zum Einbau: `bewegung_setup.py` Liste `AKTIONEN` → `aktionen` → `aktionen_pruefen`. Umrechner-Muster: `kampf_setup.py`
  `umrechner`/`umrechnen` (Quelle `SK_Mannequin`, Ziel MetaHuman). Anleitung §42.6.
- Wirkmoment: Marke `BP_Notify_ItemUsed`. Wasser: `AC_AshWater` mit `Drink`, `FillAtStation` und `Sip`.
- **Fehlt noch:** Einhängestellen für Aufheben, Truhe, Tür, Feuer und Werkbank. Das sind ESRPG-Interaktionen (`TryInteract` auf dem
  Server), die heute ohne eigene Animation laufen.

**Quelle:** Lager `/Game/Vendor/Free100Animations` (105 Handlungen, UE5-Mannequin). Laut S7even ✅ (Mocap „Smartphone Poly“, frei,
Download-Seite als Beleg aufheben). Passende Dateien: `WorldInteractionAnims/AS_PickUpGroundObject`, `AS_OpenChest`, `AS_OpenDoor`,
`SurvivalAnims/AS_Eat`, `AS_Drink`, `AS_FillContainer`, `AS_StartCampfire`, `AS_CraftWorkbench`, `AS_PickBerries`, `AS_GatherPlants`,
`AS_HarvestGroundItem`, außerdem `AS_ExhaustedRest`, `AS_WarmHands` für Punkt 6. Stadt- und Handy-Animationen bleiben draußen.

**Bau-Schritte**
1. Umzug Lager → Ash (`Ash/Content/Vendor/Free100Animations`). Achtung: `Vendor/` ist git-ignoriert, und Free100 kommt nicht von Fab.
   Die ZIP-Datei `Downloads/Free100Animations.zip` muss deshalb gesichert bleiben.
2. Neuer Werkzeug-Teil nach dem Muster `kampf_setup.py umrechner/umrechnen`: automatischer Umrechner, Ausgabe nach
   `Characters/Animations/Bewegung/MH` mit Endung `_MH`. Wurzelweg messen, Root Lock wo nötig.
3. `AKTIONEN` ergänzen: `Use_Food`/`Use_Drink` auf die neuen Dateien, neue Zeilen für Aufheben, Truhe, Tür, Feuer, Werkbank und Ufer.
   Kanal: Oberkörper, wenn man dabei laufen darf, sonst `DefaultSlot`.
4. Marken setzen: `BP_Notify_ItemUsed` am Wirkmoment (Mund, Hand am Boden).
5. Einhängen: Essen und Trinken laufen über die vorhandene ItemUsed-Kette. Das Trinken am Ufer kommt in `AC_AshWater`. Aufheben, Truhe,
   Tür, Feuer und Werkbank kommen als Weiche im Figur-BP (Muster: Override statt ESRPG-Eingriff, wie in `AC_AshKampf`). Je Handlung die
   genaue Stelle beim Bau suchen.

**Prüfung:** `aktionen_pruefen` (alle Zeilen und Dateien da) plus neuer Teil `handlung_bew`. Er isst, trinkt, füllt am Testbecken und hebt
etwas auf, nacheinander. Gemessen wird: Die richtige Montage läuft, die Wirkung (Hunger, Durst, Schluck, Inventar) kommt erst nach der
Marke, die Figur steht danach normal. Einmal im Koop (`koop_bew`-Aufbau) prüfen, ob der Mitspieler die Bewegung sieht.

**Du entscheidest**
- Welche Handlungen zuerst? *Empfehlung:* Essen, Trinken (Flasche), Trinken/Füllen am Ufer, Aufheben, Truhe öffnen, Feuer anzünden.
- Stehen bleiben oder weiterlaufen? *Empfehlung:* Essen, Trinken aus der Flasche und Aufheben im Oberkörper (Laufen geht weiter).
  Ufer, Feuer, Truhe und Werkbank mit dem ganzen Körper, kurz stehen bleiben.
- Jede Animation vorher am MetaHuman ansehen (Kontrollbild). *Empfehlung:* ja, gesammelt auf einer Seite.

**Risiken:** Wurzelbewegung nur aus Montagen, sonst blockiert ESRPG `IsCanInteract`. ESRPG kann den Gegenstand schon vor dem Ende der
Animation ins Inventar legen; das ist als Notlösung in Ordnung. Ein Abbruch durch Angriff oder Rolle muss sauber sein. Die Leistung ist
gering.

---

## 9. Klettern und Überspringen (GASP-Traversal) – Größe: groß

**Ziel:** Mit der Sprungtaste vor einem Hindernis setzt die Figur flüssig darüber oder zieht sich hoch, wie in Crimson Desert:
über Zäune und Mauern (Hürde, Überspringen) und auf Kanten bis etwa 2 m (Hochziehen). Echtes Wandklettern ist **nicht** Teil davon.

**Was es schon gibt**
- In Ash: nur 14 GASP-Animationen ohne Logik (`Vendor/GASP/.../Animations/Traversal`: Hurdle 8, Mantle 4, Vault 2) und die
  Struktur `S_CharacterPropertiesForTraversal`.
- In der GASP-Kopie `G:/UnrealProjects/GASP_Umzug`: die ganze Logik. `AC_TraversalLogic`, Chooser `CHT_TraversalAnims`,
  `CHT_TraversalMontages_CMC`, Strukturen `S_TraversalCheckInputs`/`S_TraversalCheckResult`, `E_TraversalActionType`,
  Testblock `LevelBlock_Traversable`. Zusammen etwa 145 Traversal-Dateien.
- Plugins sind im Ash schon an: `MotionWarping`, `PoseSearch`, `Chooser`.
- Standard-Umrechner für GASP: `RTG_AshAuto_UEFN_To_MH` (`bewegung_setup.py gasp_umrechner`/`gasp_umrechnen`).
- Im Lager liegen weitere GASP-artige Kletter-Dateien (`Vendor/Animations/Traversal/Climb`, `Catch`). Deren Lizenz steht nicht in
  `lager-lizenzen.md`. **Klären, bevor sie benutzt werden.**

**Quelle:** GASP (✅ Fab Standard, kostenlos, im Spiel erlaubt). Der Vermerk „KI-Verwendung: Nein“ betrifft nur KI-Training, nicht das Spiel.

**Bau-Schritte**
1. **Probe (höchstens 2 Tage):** `AC_TraversalLogic` lesen und klären, ob es ohne GASP-Figur und ohne Chooser-Datenbank lauffähig ist.
2. Danach je nach Weg:
   - Weg A: Logik und Montagen aus `GASP_Umzug` umziehen.
   - Weg B: eine eigene einfache Prüfung im Figur-BP mit 3 Strahlen (Höhe, Tiefe, Platz dahinter) wählt Hürde, Überspringen oder
     Hochziehen. Motion-Warping-Ziel setzen, Montage spielen.
3. Die Traversal-Montagen mit `gasp_umrechnen` auf den MetaHuman bringen. Wurzelweg bleibt hier gewollt (keine Root-Lock-Schleife).
4. Auslösen über die Sprungtaste, nur wenn ein Hindernis passt. Sonst der normale Sprung (ESRPG `JumpAnims` sind schon leer).
5. Koop: Der Server entscheidet und startet die Montage mit Warp-Ziel für alle Rechner (Server-Ereignis wie bei `AshServerGehen`,
   Häkchen „Run on Server“ eventuell von Hand, §Geh-Taste Y).
6. Testaufbau auf `L_AshTests`: Zaun 1 m, Mauer 1,5 m, Kante 2 m, Beckenrand (für Punkt 7). Den Rohbau-Teil nicht neu laufen lassen.

**Prüfung:** neuer Teil `klettern_bew`: Anlauf auf jedes Hindernis. Die richtige Montage läuft, die Figur steht danach auf oder hinter dem
Hindernis (Höhe ±5 cm), Kapsel und Modell bleiben zusammen, kein Hängenbleiben. Dazu eine Koop-Runde mit 2 Fenstern (Mitspieler sieht
dieselbe Bewegung am selben Ort).

**Du entscheidest**
- Weg A oder B? *Empfehlung:* B, eigene einfache Prüfung mit GASP-Animationen. Die GASP-Logik ist nicht für den Mehrspieler gebaut
  (GASP-Memo), und die eigene Server-Steuerung bleibt bei uns. Die Probe in Schritt 1 entscheidet endgültig.
- Mit Waffe in der Hand klettern? *Empfehlung:* ja, Waffe bleibt; nur Bogen zielen und Kampfhaltung sperren es.
- Kosten Klettern und Springen Ausdauer? *Empfehlung:* ja, wenig (etwa 5).

**Risiken:** Der Koop ist der größte Brocken. Wurzelbewegung plus Motion Warping muss auf allen Rechnern gleich laufen, sonst springt der
Mitspieler. ESRPG: Wurzelbewegung außerhalb von Montagen blockiert `IsCanInteract`, und der Sprung-Weg von ESRPG darf nicht doppelt
auslösen (siehe `sprung_bew`). GASP-Ganzkörper-Animationen und der Paket-Oberkörper mit Waffe verziehen sich bei starker Hüftdrehung
(Lehre aus den Pivots vom 14.10.). Die Leistung ist gering, die Strahlen laufen nur beim Tastendruck.
