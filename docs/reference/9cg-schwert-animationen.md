# 9CG Sword Animation Pack (Lager, gemessen 22.10.2026)

Gekauft von S7even am 22.10.2026 auf Fab: https://www.fab.com/listings/4a822f72-2c52-4eea-8039-be0f21012333.
Liegt im Lager unter `/Game/Sword_Animations`. Jeder Clip gibt es zweimal: `Animations/Sequence1` auf dem UE4-Mannequin,
`Animations/Sequence2` auf dem UE5-Manny (`SK_Mannequin`). Wir nehmen `Sequence2` als Quelle für die Umrechnung auf MetaHuman.

## Messung (Skript im Lager-Editor, ohne Play)
- 595 Clips je Skelett. Alle mit Fingerknochen. Root Motion und Force Root Lock sind überall aus.
- Wurzelweg (Anfang bis Ende, waagerecht): Stand, Sprung und Drehen 0 cm. Angriffe, Ausweichen, Rollen, große Treffer und die
  `_RM`-Fassungen von Gehen und Laufen bewegen die Wurzel. Bei Bewegungsschleifen gibt es je eine `_RM`-Fassung und eine ohne Zusatz;
  die ohne Zusatz ist die auf der Stelle (im Einzelfall messen). Regel aus dem Gedächtnis: Schleifen mit Wurzelweg brauchen Root Lock.
- Auffällig weite Angriffe: einzelne Kombo-Schläge 1,0–5,3 m (`Combo_Attack_01_04` 4,8 m, `Combo_Attack_02_04` 5,3 m), Lauf-Angriffe
  6,6–8,4 m. Für den geerdeten Stil (Crimson Desert) die Schrittweite im Spiel prüfen, notfalls den Wurzelweg kürzen.

## Inhalt (Sequence2, Ordner `02_Attack`, `08_Hit` …)
| Bereich | Clips |
|---|---|
| Stand | `Idle`, `Idle_Combat` (+ `_v02`), Ziehen/Wegstecken siehe unten |
| Leichte Kombo | `Combo_Attack_01`–`05` je `_01`–`_04` und `_All`, dazu `Wave_05`, Luft-Kombos `Air_06`, `Air_Wave_07` |
| Schwerer Schlag | `Power_Attack_Start` / `_Loop` / `_End` (aufladen: halten = Schleife) |
| Lauf-Angriff | `Run_Attack_01`, `_02`, `Dash_Air_Attack` |
| Block | `Block_Start` / `_Loop` / `_End`, `Block_Hit`, `Block_Hit_2`, **`Block_Hit_Break`** (Block-Bruch), Gehen im Block 8 Richtungen (Start/Loop/Stop), Drehen im Block |
| Parade | `Parry_L`, `Parry_R`, Konter `Parry_Counter_Attack_L` / `_R` |
| Hinrichtung | `Execution_01`–`03` (+ `01_02`), Opfer-Clips `Execution_Target_01`–`03` (+ `_RM`) |
| Treffer | `Hit_F/B/L/R` normal und im Kampf, `Hit_Large_*`, Luft-Treffer, `Knock_Down_*`, `Get_Up`, Tode |
| Bewegung | Gehen/Laufen normal, im Kampf und im Block je 8 Richtungen mit Start/Loop/Stop, Sprung, Ausweichen und Rolle je 8 Richtungen |
| Drehen | 90°/180° links/rechts, normal, im Kampf, im Block |

## Ziehen und Wegstecken (Korrektur 22.10., Hinweis S7even)
Die Übergänge zwischen normaler Haltung und Kampfhaltung sind das Ziehen und Wegstecken, je im Stand, Gehen und Laufen:
| | Ziehen | Wegstecken |
|---|---|---|
| Stand | `01_Idle/Idle_To_Idle_Combat` (1,68 s, + `_v02`) | `01_Idle/Idle_Combat_To_Idle` (1,35 s, + `_v02`) |
| Gehen | `03_Walk/07_Walk_to_Walk_Combat/Walk_to_Walk_Combat` (0,85 s) | `03_Walk/08_Walk_Combat_to_Walk/Walk_Combat_to_Walk` (1,08 s) |
| Laufen | `04_Run/05_Run_to_Run_Combat/Run_to_Run_Combat` (0,68 s) | `04_Run/06_Run_Combat_to_Run/Run_Combat_to_Run` (0,68 s) |
Gemessen (rechte Hand gegen Becken, Komponentenraum): Die Hand greift in der Mitte des Clips nach vorn links auf Bauchhöhe
(bis 16 cm links der Mitte beim Laufen, 10 cm beim Gehen, kaum beim Stehen). Wo genau die Scheide sitzt und ob das zu unserer
Halterung „linke Hüfte, quer“ passt, im Animationsfenster ansehen. Die frühere Auswahl Kandidat 26 / 03 ist damit nur noch Rückfall.

## Fehlt
- Schleich-Angriff (notfalls eine Hinrichtung von hinten nehmen).
