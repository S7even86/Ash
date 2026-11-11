# Grundbewegung „wie Crimson Desert“ mit GASP – Entwurf

Stand 13.10.2026, Chat „Grundbewegungen“. Entscheidungen von S7even in diesem Chat; Stil-Leitlinie
„Crimson Desert“ (gewichtig, geerdet, flüssige Übergänge, keine Arcade-Bewegung).

## 1. Anlass

S7even: „Animation Grundbewegung Crimson Desert like“. Was heute stört: **Drehen wirkt steif**, **Gang/Haltung falsch**,
**Kamera/Tempo**. Heute läuft die Grundbewegung über `ABP_AshFigur` mit dem Simple Survival Animation Pack
([bewegung-einbau.md](../../../../reference/bewegung-einbau.md)).

## 2. Entscheidungen (S7even, 13.10.)

| Thema | Entscheidung | Grundlage |
|---|---|---|
| Quelle | **komplett GASP** (Epic Game Animation Sample 5.8, männliche Aufnahmen `M_Neutral_*`) | Vergleich von 5 Paketen im Lager `/Game/Sichtung/Bewegung_Vergleich` (`Tools/archiv-altes-ash/lager_bs_vergleich.py`) |
| Austausch | einzelne Animationen dürfen aus anderen Paketen kommen, aber nur **ganze Gangarten** (alle Richtungen eines Tempos) | Rennen aus Movement Animset Pro / Open World Locomotion getestet und abgelehnt: Übergang zu GASP-Gehen/Sprinten passte nicht |
| Stehen | **GASP Neutral** `M_Neutral_Stand_Idle_Loop` + 6 Unterbrechungen `M_Neutral_Stand_Idle_Break_v01–v06` | wie schon 11.10. gewählt |
| Bewegen | GASP Gehen / Rennen / Sprinten | Lager-Test `BS_Vergleich_GASP_Bewegung` |
| Schleichen | GASP `M_Neutral_Crouch_*`; **schnelles Schleichen = dieselben Schleifen mit Rate 1,4** | Lager-Test Variante A; Survival-Ducken (B) abgelehnt |
| Tempo | **GASP-Tempo**: Gehen 206, Rennen 515 (normal), Sprinten 721, Schleichen 232 / schnell 325 | aus dem Wurzelweg gemessen; heute Joggen 500 / Rennen 800 |
| Übergänge | **erst Stufe 2 fertig** (Drehen auf der Stelle + Anlaufen/Abbremsen), **dann Stufe 3** (Wenden im Lauf + Neigung in Kurven) | |
| Kamera | drei **Test-Schalter**, nacheinander im Play ausprobieren, danach entscheiden | S7even: „so bauen, dass ich das nacheinander testen kann“ |

## 3. Bestand in Ash (geprüft 13.10.)

- **`Ash/Content/Vendor/GASP`** (3,1 GB, 1644 Dateien, git-ignoriert) aus der Mischform vom 11./12.10. ist noch da: UEFN-Animationen
  Run 208, Walk 206, Crouch 205, Sprint 35, Idle 20, Jump 59, Traversal 14; dazu Rigs, Beispiel-Figuren, Motion-Matching-Daten.
  Wiederherstellung: [gasp-einbau.md](../../../../reference/gasp-einbau.md) (Kopie `G:/UnrealProjects/GASP_Umzug`, Patches).
- **Umrechner** `/Game/Ash/Characters/Animations/GASP/RTG_AshUEFN_To_MH` (Quelle `IK_AshUEFN`, Root-Motion-Op auf `root`) und
  `ABP_AshPlayer_MH` (Vorlage der Jess-Schicht) liegen noch dort.
- **Reste der Mischform:** Plugins PoseSearch, Chooser, BlendStack, AnimationWarping, MotionWarping, AnimationLocomotionLibrary an
  (Mover aus); Probe `Ash/Dev/Spike/GASP`; Werkzeuge `Tools/gasp_*.py/.mjs`, `check_gasp_bewegung.py`; Souls-Drehung `AshGASPMove`
  (bleibt, ist heute Teil der Steuerung), `AshGASPRotationMode`, Variable `Puppet`. Rückweg-Tags `vor-gasp-mischform`,
  `vor-eigene-bewegung`.
- **Nicht da:** auf den MetaHuman umgerechnete GASP-Animationen (die Mischform rechnete zur Laufzeit über eine versteckte Puppe um).
- **Wichtig aus 12.10.:** GASP über Motion Matching wurde abgelehnt („wie ein Kinderspiel“, zu viel Schwung). Dieser Entwurf nutzt
  **kein Motion Matching und keine Puppe**, sondern einzelne GASP-Animationen, fest umgerechnet, in klassischen Blend Spaces – wie das
  Survival-Paket heute. Den Lager-Test mit genau diesem Aufbau hat S7even abgenommen.

## 4. Aufbau

### 4.1 Umrechnen

- Quelle sind die UEFN-Animationen in `Ash/Content/Vendor/GASP/Characters/UEFN_Mannequin/Animations` (nicht die ROG-Manny-Kopien
  im Lager), Umrechner `RTG_AshUEFN_To_MH`. Vorher die Bogen-Lehre prüfen: Ketten mit „Metacarpal“ ohne Quelle (sonst doppelt
  gekrümmte Finger), Kopf/Nacken getrennt.
- Ziel `/Game/Ash/Characters/Animations/Bewegung/GASP_MH/` (Namen `<GASP-Name>_MH`), Fußschritt-Marken wie beim Paket
  (`edcee26b1`-Muster), **Force Root Lock** für alle Läufe (GASP ist nicht an Ort und Stelle, Regel „Root Lock prüfen“).
- Umfang Schritt für Schritt (nur was der jeweilige Schritt braucht): Stehen 7 · Gehen/Rennen 8+8 · Sprinten 3 · Ducken 1+8 ·
  Drehen auf der Stelle 8 (+8 geduckt) · Anlaufen/Abbremsen (Reface-Starts 90/180, Starts/Stopps je Richtung und Fuß).

### 4.2 Einbau in `ABP_AshFigur`

- Neue Blend Spaces `BS_AshGASP_Bewegung` (Richtung −180..180, Tempo 0..800; Stehen 0, Gehen 206, Rennen 515, Sprinten 721) und
  `BS_AshGASP_Schleichen` (Tempo 0..400; Stehen 0, Schleichen 232, schnell 325 mit Rate 1,4) – Aufbau wie die Lager-Tests.
- **Ohne Gegenstand (Haltung 0):** Ganzkörper aus den GASP-Blend-Spaces statt aus den Paket-Zuständen.
- **Mit Gegenstand (Einhand/Zweihand):** Beine aus GASP, Oberkörper ab `spine_01` weiter aus der Paket-Haltung – gleiches Muster wie
  `AshZiehen`. So wechselt der Gang beim Ziehen nicht den Stil. **Bogen (Haltung 4) bleibt unverändert** (gerade fertig gebaut).
- Unverändert und nach jedem Schritt geprüft: Montagen/Kanäle (`DefaultSlot`, `UpperBody`, `StateSlot`), Kombos, Treffer, Rolle,
  Sitzen, Hinrichtungen, Ziehen/Wegstecken, Halterungen, Jess-Schicht (Schwimmen, Blocken, Zielen, Tod), Fußschritt-Töne,
  Sprint-Ausdauer, Ich-Sicht, Koop.

### 4.3 Stehen

- Grundhaltung `M_Neutral_Stand_Idle_Loop_MH`.
- Nach **8–15 s** Stillstand (zufällig) eine der 6 Unterbrechungen, nie zweimal dieselbe hintereinander; danach zurück. Jede Bewegung,
  Aktion, Ducken oder Ziehen blendet sie sofort weich aus (0,25 s).
- **Ich-Sicht: keine Unterbrechungen** (Kamera hängt am Kopf).
- Koop: jeder Rechner wählt selbst (rein optisch, nichts repliziert).
- Werte (8 s, 15 s, Ausblendzeit) als Variablen in `ABP_AshFigur`, im Editor änderbar.

### 4.4 Tempo

- ESRPG-Tempo auf GASP: normal 515, Sprinten 721, Gehen 206 (Umschalttaste), geduckt 232 / schnell 325. Bogen behält Tempo 200.
- Schrittart der Fußschritt-Töne an die neuen Grenzen anpassen.

### 4.5 Übergänge Stufe 2

- **Drehen auf der Stelle** (`M_Neutral_Stand_Turn_045/090/135/180_L/R`, geduckt `M_Neutral_Crouch_Idle_Turn_*`): wenn die Figur im
  Stand ihre Blickrichtung ändern muss (Zielen, Souls-Drehung beim Anlaufen in eine Richtung hinter sich), spielt die passende Drehung
  statt zu gleiten.
- **Anlaufen:** aus dem Stand je Richtung `Run/Walk_Start_*` (Fuß links/rechts); Losrennen in eine Richtung 90°/180° neben der Blickrichtung
  mit `Run/Walk_Reface_Start_*_090/180` (Figur dreht sich im Anlaufen herum – der wichtigste Teil gegen „steif“).
- **Abbremsen:** `Run/Walk_Stop_*` je Richtung und Standfuß, Distanz an das Abbremsen der Bewegungskomponente angepasst.
- Umsetzung mit Zuständen in der Zustandsmaschine (Start → Schleife → Stopp), Fuß-Auswahl über die Phase der Schleife. Kein Motion
  Matching.

### 4.6 Kamera-Test-Schalter

- **F5 Nachziehen:** Kamera-Arm mit Verzögerung (Lag) an/aus.
- **F6 Sprint-Effekt:** beim Sprinten Bildwinkel +X und Arm +Y cm, weich hinein/heraus.
- **F7 Abstand/Schulter:** Arm länger + seitlicher Versatz über der Schulter.
- Beim Umschalten kurze Anzeige oben im Bild („Nachziehen: AN“). Stärken in einer Tabelle (Data Table oder Variablen-Block), von
  S7even änderbar. Gilt nur in der Schulter-Sicht, nicht in der Ich-Sicht.
- Nach dem Test: gewählte Einstellungen bleiben fest an, die Tasten werden entfernt.

### 4.7 Stufe 3 (erst nach Abnahme von Stufe 2)

Wenden im Lauf (`Run_Pivot_*`), Neigung in Kurven (`F_L_20`/`F_R_20` bzw. Neige-Blend). Eigener Plan-Teil, eigene Abnahme.

## 5. Reihenfolge und Prüfung

1. Umrechnen + Stehen (inkl. Unterbrechungen) → Play-Prüfung → **Handtest S7even**
2. Bewegen + Tempo (Haltung 0, dann Beine mit Gegenstand) → Play-Prüfung → Handtest
3. Schleichen → Play-Prüfung → Handtest
4. Kamera-Schalter → S7even testet und entscheidet
5. Stufe 2: Drehen auf der Stelle, Anlaufen, Abbremsen → Play-Prüfung → Handtest
6. (danach) Stufe 3

Play-Prüfungen je Schritt (Muster `check_*_bew`): Pose/Animation läuft, Fußrutschen (Standfuß-Geschwindigkeit) unter Grenze,
Root-Lock gesetzt, Kanäle/Montagen sichtbar (Rolle, Angriff, Sitzen), Ich-Sicht ohne Unterbrechung, Tempo-Werte an der Figur.
Regeln: PIE-Check vor jedem Skript, keine Play-Ketten bei ausgeschaltetem Bildschirm, ≤3 Zwei-Spieler-Läufe je Sitzung.

## 6. Nicht Teil dieses Entwurfs

Gegenstands-Haltungen/Waffen-Sätze (eigene Schritte), Springen/Landen, Schwimmen, Klettern/Traversal, Abbau von ESRPG/Survival-Paket,
Aufräumen der Mischform-Reste (`Dev/Spike/GASP`, `ABP_AshPlayer_MH`, Puppen-Variable) – Kandidat für eine spätere Aufräum-Runde.

## 7. Risiken

- Umrechnung UEFN → MetaHuman: Fingerketten, Haltung (Vorlage 19° bei Rennen – im Lager-Test abgenommen, im Spiel neu ansehen).
- Rate 1,4 beim schnellen Schleichen kann hektisch wirken – im Handtest prüfen, sonst Tempo senken.
- Beine GASP + Oberkörper Paket: Hüftbewegung beider Quellen kann sich beißen – im Handtest mit Einhand/Zweihand prüfen.
- Vendor/GASP ist nicht im Repo: frischer Klon braucht die Wiederherstellung (gasp-einbau.md), die umgerechneten `_MH`-Dateien
  dagegen liegen im Repo und reichen zum Spielen.

## 8. Reihenfolge der Animations-Kapitel (S7even 14.10.)

1. **Normales Movement** (dieser Entwurf, GASP ohne Waffe) – fertig bis auf Koop-Häkchen Geh-Taste
2. **Unbewaffneter Kampf**
3. **Werkzeuge**
4. **Einhand-Waffen**
5. **Bogen**
6. **Zweihand-Waffen**

Jede Waffengruppe bekommt einen eigenen vollständigen Satz, auch Laufen/Stehen/Drehen (Entscheidung 14.10.). Bis dahin: mit Waffe normales
Laufen = GASP-Beine + Paket-Oberkörper, Blocken/Anvisieren = Paket komplett. Drehen auf der Stelle (Schritt 7) gehört in die Waffen-Sätze.
