# Ash-Figur: Animation ohne ESRPG – Entwurf (Teilprojekt A)

Stand 12.10.2026, Brainstorming mit S7even (Chat Animationen). S7even: „schreib den Entwurf und starte direkt mit dem Umbau“.

## Ziel

Die Spielfigur wird **ganz vom Animations-Blueprint des Simple Survival Animation Pack gesteuert** – wie auf der Demo-Karte.
ESRPG löst keine eigenen Animationen mehr aus. ESRPG-Logik (Inventar, Basteln, Bauen, Schaden, Ausdauer, Mehrspieler) bleibt
vorerst und liefert nur noch Zustände.

## Entscheidungen von S7even

| Frage | Antwort |
|---|---|
| Wie weit „weg von ESRPG“? | Die ganze **Animation der Figur** (Steuerung + Animationen). ESRPG-Logik bleibt vorerst. |
| Fehlende Animationen (Bogen, Schwimmen, Speerwurf, Angeln, Gießkanne, Magie …) | aus **anderen lizenzierten Paketen** (Third Person Archery, Close Combat, Combat Magic, MCO …); bis dahin Jess |
| Wer ist Chef? | **Das Paket-ABP** wird das Animations-Blueprint der Figur; ESRPGs Körper-ABP fällt weg |
| Kampfgefühl | **wie in der Demo** (Kombo bis 3 Schläge, Angriff aus dem Lauf, Rolle, Ausrüsten) |
| Muss bleiben | Block + Anvisieren, Ich-Sicht, Bogen + Werfen, Schwimmen/Tauchen |
| Reihenfolge | **A** Paket-ABP als Chef mit Bewegung + Kampf → **B** Überlebens-Handlungen → **C** Ersatz aus anderen Paketen → **D** Feinschliff |
| Angriffe/Handlungen auslösen | **Weg 2: Montagen** über `DT_AshAnimations_Player` (wie Alive_Survive: Bewegung im ABP, Aktionen als Montagen) |

## Aufbau (Teilprojekt A)

**Ein Haupt-ABP `ABP_AshFigur`** = Kopie von `ABP_AshBewegung` (Paket-ABP, umgerechnet). Es ist das Animations-Blueprint des
Körpers (`CharacterMesh0`). `ABP_AshPlayer_MH` (ESRPG-Abkömmling mit GASP-Weiche und Linked Anim Graph) wird nicht mehr benutzt.

Reihenfolge der Pose im AnimGraph:

1. **Paket-Zustandsmaschine** (Stehen/Gehen/Joggen/Rennen, Sprung, Ausrüsten sofort, Haltungen bloß/einhändig/zweihändig)
2. **Ducken-Weiche** (vorhanden)
3. **Schwimm-Weiche**: schwimmt → Jess-Schwimm-Blend-Space (`BS_Jess_IdleSwim_MH`, Richtung/Tempo)
4. **Aktions-Kanal ganzer Körper** `StateSlot` (+ `DefaultSlot` des Pakets für die Rolle)
5. **Oberkörper-Schicht** ab der Wirbelsäule: Kanal `UpperBody` (Aktionen im Laufen) und ESRPG-Haltungen, die das Paket nicht hat
   (Haltung 3: Bogen, Schaufel, Gießkanne, Angel, Schriftrolle, Magie, Bomben, Schusswaffen; Blocken; Zielen) – vorerst Jess
6. **Blick-Versatz** (Aim Offset, Jess `AO_*_MH` je Haltung) beim Zielen/Anvisieren
7. **Tod**: lebt nicht → Paket-Tod-Animation, letzte Pose halten
8. **Ich-Sicht-Kette** (Hand-IK/Drehung wie bisher), Funktionen `SetFPHand`/`SetFPHandRot` ziehen um

**Bauweg (Nachtrag, S7even 12.10. bestätigt):** Unser Werkzeug kann in ABPs keine Zustände anlegen oder kopieren, und ESRPGs
Haltungs-Teil ist tief verschachtelt (eigene Zustandsmaschine je Gegenstand). Schritte 3–8 laufen darum **vorübergehend als
„Jess-Schicht“**: `ABP_AshJessSchicht` = abgespeckte Kopie von `ABP_AshPlayer_MH`, als Linked Anim Graph **hinter** der
Paket-Pose (Eingang = Paket-Pose, Ausgang = Pose mit Schwimmen, Haltung 3/Block/Zielen, Blick-Versatz, Tod). Sie löst keine
Animationen aus und wird in Teilprojekt C Teil für Teil durch Paket-Animationen ersetzt, bis sie wegfällt. Chef ist
`ABP_AshFigur`. Die Ich-Sicht-Hände (`SetFPHand`) sind seit 02.10. ohne Wirkung (schlichte Ich-Sicht) und ziehen nicht um.

**Daten:** Eine Funktion je Bild (`AshUpdate`) liest Tempo, Richtung, Luft, Ducken, Schwimmen, Haltung (`AshHaltung` 0/1/2/3),
Zielen, Blocken, Leben, Ich-Sicht und Blickwinkel. Quellen: Ash-Figur, Bewegungs-Komponente, ESRPG-Zustände über dieselben
Schnittstellen, die `ABP_AshPlayer_MH` heute nutzt (`BPI_Character`, `BPI_PlayerCharacter`).

## Aktionen (Montagen über `DT_AshAnimations_Player`)

| Zeilen | Paket-Animation (umgerechnet `_MH`) | Kanal |
|---|---|---|
| `Attack_Common_A1–A3` | `AS_BH_Attack_01–03` | ganzer Körper |
| `Attack_Sword_A1–A3`, `Attack_Torch_A1` | `AS_1H_Attack_01–03` | ganzer Körper |
| `Attack_Spear/TwoHanded/Polearm_A1–A3` | `AS_2H_Attack_01–03` | ganzer Körper |
| neu: Angriff aus dem Lauf | `AS_*_Run-To-Attack_01` | ganzer Körper |
| neu: Angriff geduckt | `AS_*_Crouch_Attack_01` | ganzer Körper |
| `HitReaction_*` | `AS_*_Hurt_Light_*` | Oberkörper |
| `Death_Default` | `AS_*_Die_*` | ganzer Körper |
| Ash-Rolle/Ausweichen | `AS_*_Roll_*` / `AS_*_Dodge_*` (8 Richtungen) | ganzer Körper |
| Block, Bogen, Werfen, `Death_Swimming` | vorerst Jess (Teilprojekt C) | wie heute |
| Werkzeuge, Essen, Trinken … | Teilprojekt B | – |

**Treffer- und Kombo-Marken:** ESRPG-Marken der bisherigen Jess-Animation werden anteilig zur Länge auf die Paket-Animation
übertragen (Skript), im Handtest nachgestellt. **Koop:** Montagen verteilt ESRPG wie heute.

## Übergang

- Rückweg-Marke (Tag) vor dem Umschalten. `ABP_AshPlayer_MH` bleibt als Datei bis zur Abnahme.
- `BP_AshPlayerCharacter` → Animations-Klasse `ABP_AshFigur`; `AC_AshCameraMode` zeigt auf `ABP_AshFigur` statt `ABP_Jess_MH`.
- Weg fallen: Jess-Bewegungszustände, GASP-Weiche, Haltungs-Weiche/Arm-Schicht/Linked Anim Graph.

## Prüfungen und Abnahme

- Play-Prüfungen (`Tools/archiv-altes-ash/check_gasp_bewegung.py`, Teile `*_bew` auf die neue Klasse umgestellt): Stehen, Laufen, Ducken, Sprung,
  Rolle, Haltungswechsel, Wasser, Ich-Sicht, Kamera, Tod, Schritte; neu: **Kombo** (3 Klicks → Angriff 1/2/3), **Treffer**
  (Trainingspuppe verliert Leben), **Angriff aus dem Lauf**, **Block**, **Bogen spannen/schießen**, **Treffer-Reaktion**;
  **Koop** (2 Fenster, nur Bildschirm an).
- Abnahme: Handtest-Seite; fertig, wenn S7even sagt „fühlt sich an wie die Demo“ und Kampf, Bogen, Block, Wasser, Ich-Sicht, Koop gehen.

## Nicht in A

B Überlebens-Handlungen · C Ersatz für Bogen/Block/Schwimmen/Magie aus anderen Paketen · D Anlaufen/Stoppen, Fuß-Ausgleich an
Hängen, Hände (Finger lockerer).
