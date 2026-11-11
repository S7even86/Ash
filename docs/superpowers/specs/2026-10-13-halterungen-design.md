# Waffen-Halterungen am Körper – Entwurf

Stand 13.10.2026, abgesegnet im Chat „Animationen“ (Teil 1 + Teil 2). Vorlauf: `2026-10-13-halterungen-notizen.md`.

## Ziel

Ziehen, Wegstecken und Wechseln von Waffen sehen aus wie in einem Rollenspiel mit sichtbarer Ausrüstung: Die Figur greift an die
Halterung (Hüfte) oder auf den Rücken, die Waffe wandert von dort in die Hand bzw. zurück. Weggesteckte Waffen hängen sichtbar am
Körper (abschaltbar).

## Festgelegt (S7even)

| Thema | Festlegung |
|---|---|
| Plätze | **Hüfte links**, **Hüfte rechts**, **Rücken** |
| Belegung | Hüfte: die **zwei** zuletzt benutzten Einhand-Waffen/Werkzeuge (Schwert, Beil, Messer/Dolch, Spitzhacke, Hammer); Rücken: die **eine** zuletzt benutzte lange Waffe (Speer, Zweihänder, Stangenwaffe, Bogen) |
| Fackel | **nie** am Körper (verschwindet beim Wegstecken) |
| Reihenfolge Hüfte | zuletzt benutzte **links**; kommt eine neue dazu, wandert die bisherige nach **rechts**, eine dritte fällt weg (nur das Modell; im Inventar bleibt sie) |
| Ziehen | Paket-Zieh-Bewegung (Hüfte einhändig / Rücken zweihändig); die Waffe verschwindet an der Halterung und erscheint in der Hand **erst im Griff-Moment** |
| Wechsel A → B | **Wegstecken, dann ziehen, flott**: A wegstecken (erscheint im Ablege-Moment an ihrer Halterung), direkt danach B ziehen; beide Bewegungen beschleunigt, zusammen ca. **1,2 s** |
| Rechte Hüfte | **eigene Seite**: rechte Hand zieht von der rechten Hüfte – gleiche Paket-Bewegung, Arm per Hand-Ziel (IK) zur rechten Hüfte geführt (nicht gespiegelt; Waffe soll in der rechten Hand landen) |
| Bogen, Werkzeuge | bekommen ebenfalls die Zieh-Bewegung (Werkzeuge Hüfte, Bogen Rücken); danach ihre bisherige Haltung |
| Was hängt am Körper | nur Waffen, die noch in der **Schnellleiste** liegen; abgelegt/verkauft/verloren → auch vom Körper weg |
| Einstellung | **„Waffen am Körper zeigen“** an/aus im Einstellungsmenü, gespeichert wie die übrigen Einstellungen, wirkt nur beim eigenen Rechner; aus = Bewegungen bleiben, am Körper hängt nichts |
| Koop | Belegung der Plätze vom Server an alle übertragen; den Sichtbarkeits-Moment (Halterung ↔ Hand) rechnet jeder Rechner selbst aus der Animation |

## Aufbau

1. **Komponente `AC_AshHolster`** an `BP_AshPlayerCharacter`, Ablage `/Game/Ash/Systems/Combat/` (neben Ausweichen/Fixieren).
   - Hält je Platz die Gegenstands-Kennung (übertragen, Server setzt) und drei Modell-Bauteile (statisches Modell), angehängt an
     Knochen des MetaHuman-Skeletts mit festem Versatz je Platz (Hüfte links/rechts am Becken, Rücken an der oberen Wirbelsäule).
     Kein Eingriff ins Skelett-Asset.
   - Modell je Gegenstand: das Modell aus dem Gegenstands-Blueprint (Muster „Gegenstands-BPs“: Bauteil `AshMesh`).
   - Versatz/Drehung je Waffenart als Stellknopf (Tabelle bzw. Liste im Werkzeug), damit S7even nachjustieren kann.
2. **Belegung (Server):** Beim Wegstecken bzw. Wechsel trägt die Komponente die bisherige Waffe in ihren Platz ein (Regeln oben);
   beim Ziehen wird der Platz der gezogenen Waffe frei. Abgleich mit der Schnellleiste, wenn sich deren Inhalt ändert.
3. **Sichtbarkeit (jeder Rechner):** Während der Zieh-/Wegsteck-Animation steuert ein Zeitpunkt in der Animation („Griff-Moment“),
   wann das Modell an der Halterung verschwindet und die Waffe in der Hand erscheint bzw. umgekehrt. Vorhandene Grundlage: Prüf-Marke
   `AshZiehen` in den 8 Zieh-Animationen; ESRPG kennt eine Umhäng-Marke `SetWeaponSocket` (esrpg-community-wissen.md §1.1) – im Plan
   prüfen, ob sie sich für den Hand-Wechsel eignet, sonst eigene Zeit-Marke.
4. **Ablauf Wechsel:** Paket-Zustandsmaschine im `ABP_AshFigur` (heute schon: Wegstecken dann Ziehen über „bloße Hand“); beide
   Zieh-Zustände beim Wechsel schneller (Rate so, dass zusammen ca. 1,2 s), beim reinen Ziehen/Wegstecken wie bisher (`ZIEH_RATE`).
5. **Rechte Hüfte:** in den Zieh-/Wegsteck-Zuständen für Waffen von der rechten Hüfte ein Hand-Ziel (IK der rechten Hand) zur rechten
   Hüfte, ein-/ausgeblendet über die Zieh-Animation.
6. **Bogen/Werkzeuge:** für die Zieh-Zustände als „einhändig“ (Werkzeuge) bzw. „zweihändig“ (Bogen) behandeln; ihre bisherige
   Haltung (ESRPG-Arme) danach unverändert.
7. **Einstellung:** Wert in den Ash-Einstellungen (`BP_AshSettingsSave` / `BFL_AshSettings`) + Schalter im Einstellungsfenster;
   die Komponente blendet ihre Modelle danach aus.

## Prüfungen (je erst rot, dann grün; `Tools/archiv-altes-ash/check_gasp_bewegung.py`)

- Ziehen aus leeren Händen: Hand erreicht die Halterung, die Waffe ist bis zum Griff-Moment an der Hüfte, danach in der Hand.
- Wechsel Schwert → Speer: Schwert hängt danach an der linken Hüfte, Speer kam vom Rücken, Dauer ca. 1,2 s.
- Zweite Einhand-Waffe: bisherige wandert nach rechts; Ziehen von rechts mit angepasstem Arm (Hand nahe rechter Hüfte).
- Bogen und Werkzeuge: Zieh-Animation läuft (Zieh-Marke aktiv).
- Fackel: nie am Körper.
- Waffe aus der Schnellleiste entfernt: auch vom Körper weg.
- Einstellung aus: keine Modelle am Körper, Bewegungen bleiben.
- Koop (zwei Fenster, Bildschirm an): Mitspieler sieht die Halterungen.
- Rückfall: bisherige Ketten (Kombo, Sprint, Ziehen im Laufen, Hinrichtungen, Sitzen, Lichtplatz, Nahkampf, Pfeil) bleiben grün.

## Nicht Teil davon

- Echte Scheiden/Halterungs-Modelle (Gürtel, Köcher) – später mit Assets.
- Eigene Wechsel-Bewegung (gibt es im Paket nicht); Schilde/Zweitwaffe (P1, eigener Platz).

## Offen für den Plan (technisch zu klären)

- Griff-Moment je Zieh-/Wegsteck-Animation (aus der Handbahn rechnen wie der Schwung-Moment) und wie die Hand-Waffe ausgeblendet wird
  (ESRPG erzeugt den Hand-Gegenstand sofort beim Wählen).
- Wo die Schnellleisten-Änderung zuverlässig ankommt (ESRPG-Ereignis am Hotbar-Container).
- Wie die Zieh-Zustände beim Wechsel schneller laufen, ohne Knoten in Zuständen anzulegen (Werkzeug-Grenze: nur oberste Graph-Ebene).
