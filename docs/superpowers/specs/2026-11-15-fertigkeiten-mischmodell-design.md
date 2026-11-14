# Berufe durch Tun, Kampf durch Fähigkeiten (Entwurf)

Stand: 15.11.2026, nachts, ohne Editor. Status: Vorschlag für Kapitel S4, nichts gebaut. Bezug: Roadmap S4, Entscheidung 0002 (alter ESRPG-Weg, durch UMPS überholt), alte Berufe aus der ESRPG-Zeit (`archiv/vor-umps/proposals/2026-10-08-interface-fassung2/berufe.md`), Analyse `G:\ReaAnalyse\analyse.md` (Enshrouded-Fertigkeiten).

## Ziel

Zwei getrennte Wege, besser zu werden:
1. **Berufe steigen durch Tun.** Wer viel fällt, wird ein besserer Holzfäller. Das läuft von selbst, ohne Punkte und ohne Wahl. Höhere Stufen bringen mehr Ertrag und neue Rezepte.
2. **Kampf steigt durch Fähigkeiten.** Kämpfen bringt Kampferfahrung, jeder Aufstieg gibt einen Punkt. Den gibt der Spieler in einem Baum aus und wählt damit seinen Kampfstil (Konter nach Parade oder lieber Kopftreffer).

## Vorgaben von S7even

- 15.11.: „Berufe durch Tun und Kampf durch Skills.“ Der Enshrouded-Baum gefällt, UMPS hat ebenfalls ein Fertigkeitssystem; beides wird gemischt.
- 08.10. (ESRPG-Zeit, gebaut und mit dem Umzug weggefallen): drei Berufe mit 5 Stufen (Holz und Bauhandwerk, Leder und Schneidern, Schmieden). Sie steigen beim Herstellen und schalten Rezepte frei. Herstellen gibt keine Charakter-Erfahrung. Fenster „Liste + Karte“.
- Reise-Grenze (10.11.): Können reist mit dem Charakter.
- Stil: wenig UI, glaubwürdig. Texte zuerst Englisch, Deutsch als Übersetzung.
- Sinn-Regel: Jedes freigeschaltete Rezept braucht Quelle und Nutzen.

## Lösung

### 1. Was UMPS schon kann

Gelesen aus den Abschriften `H:/ASH/Saved/cw_dsl/BPC_SkillTreeComponent__*.dsl` (10.11.):

| UMPS hat | Wie |
|---|---|
| drei Zweige | `Survivor`, `Agility`, `Power`, je mit eigener Erfahrung, Stufe, Höchststufe und Punkten |
| Erfahrung je Zweig | `AddExperience(Zweig, Menge)`; Stufenkurve in `GetLevelInformation` (wächst etwa quadratisch) |
| Punkt beim Aufstieg | `EventOnLevelUp` gibt **+1 Punkt in diesem Zweig** |
| Baum in Tabellen | `DT_PowerSkills` u. a.: Vorgänger, Kosten, Stufe, Symbol; `UnlockSkill` prüft Vorgänger und Punkte |
| Wirkungen | `E_SkillAbility` → Zahlen in `S_CurrentSkills`; gelesen bei Fallschaden, Ausdauerverbrauch, Hunger- und Durstrate, erlittenem Schaden |
| Speichern | im Spielerstand (`S_PlayerSave`), reist mit der Charakter-Datei |

Erfahrung kommt heute nur aus Quests. Berufe kennt UMPS nicht. Rezepte lernen fehlt ebenfalls (Plan U6).

Folge: **Der UMPS-Baum wird der Kampfbaum.** Die Berufe sind ein kleiner eigener Ash-Baustein, weil UMPS nur drei fest verdrahtete Zweige hat.

### 2. Berufe (durch Tun)

**Baustein** `AC_AshBerufe` am Spieler (Server rechnet, Stand repliziert): eine Map Beruf → Erfahrung; die Stufe wird daraus berechnet.

**Liste für den Slice:** die drei Berufe von damals plus die Sammel-Berufe, die es heute im Spiel schon gibt:

| Beruf (EN / DE) | steigt durch | Stufen bringen |
|---|---|---|
| Woodcutter / Holzfäller | Bäume fällen, Holz spalten | mehr Holz je Baum, weniger Werkzeugverschleiß, schneller fällen |
| Miner / Bergmann | Stein und Erz abbauen | mehr Erz, seltener Fund (Feuerstein), weniger Verschleiß |
| Hunter / Jäger | Tiere erlegen und zerlegen | mehr Fell und Fleisch, bessere Felle, leiser schleichen |
| Carpenter / Zimmermann (Holz und Bauhandwerk) | Holzteile herstellen, bauen | Rezepte Bauteile und Holzwerkzeuge, billigere Reparatur |
| Tailor / Schneider (Leder und Schneidern) | Kleidung herstellen | Rezepte Kleidung, Chance auf Qualität „gut“ |
| Smith / Schmied | Metall herstellen | Rezepte Waffen und Werkzeuge, Chance auf Qualität „gut“ |

- **5 Stufen** je Beruf, wie 08.10. entschieden.
- **Tabellen:** `Tools/ash_tables/ash_berufe_xp.csv` (`handlung,beruf,xp`) und `ash_berufe_stufen.csv` (`beruf,stufe,wirkung,wert` bzw. Rezept). Eine Funktion `AshBerufXP(Handlung)` ruft alle Stellen auf, kein Wert steht im Blueprint.
- **Rezepte ab Stufe:** Die alte Spalte `RecipeLevel` kommt wieder, jetzt an den UMPS-Rezepten. Der Teil „Rezepte lernen“ aus Plan U6 hängt daran.
- **Kein Hochzüchten:** Die Testpuppe, schon gefällte Stümpfe und tote Ziele geben nichts.
- **Speichern:** im Charakter (reist mit). Ob als eigenes Feld in `SAV_AshCharacter` oder im Spielerstand, entscheidet der Bau nach dem Speicher-Umbau; die vorsichtige Wahl ist ein eigenes Feld, `S_PlayerSave` bleibt unverändert.

### 3. Kampf (durch Fähigkeiten, UMPS-Baum)

| UMPS-Zweig | Ash (EN / DE) | Erfahrung durch |
|---|---|---|
| `Power` | Melee / Nahkampf | Treffer und Tötungen mit Nahkampfwaffen, Paraden |
| `Agility` | Ranged / Fernkampf | Pfeiltreffer, Kopftreffer, Erlegen auf Entfernung |
| `Survivor` | vorerst nicht gezeigt | – |

- **Töten gibt Erfahrung (S7even 15.11.)**, und zwar mehr als einzelne Treffer. Sie geht an den Zweig der Waffe, mit der der tödliche Treffer fiel, und richtet sich nach der Stärke des Gegners (Spalte `kill_xp` je Gegner und Tier in `ash_berufe_xp.csv` bzw. einer Kampf-Tabelle). Ein erlegtes Tier gibt zusätzlich Jäger-Erfahrung. Im Koop bekommen alle, die in den letzten Sekunden getroffen haben, die volle Tötungs-Erfahrung, damit niemand um den letzten Treffer kämpft. UMPS vergibt bei Tötungen heute schon Erfahrung an die Gesamtstufe (`BPC_AI_DataComponent` → `Add Experience`). Dort wird stattdessen der Kampfzweig angesprochen.
- Jeder Aufstieg gibt einen Punkt im eigenen Zweig (UMPS-Vorgabe). Wer nie den Bogen nimmt, bekommt keine Fernkampf-Punkte.
- **Bauart wie Enshrouded, eigene Inhalte:** meist ein Rang, wenige zwei oder drei, Kosten 1 je Rang, ein Vorgänger. Boni etwa +5 bis +15 %, dazu Fähigkeiten, die man spürt.
- **Umfang im Slice:** 4 bis 5 Fähigkeiten je Zweig. Fähigkeiten für Systeme, die noch fehlen (Parade), kommen erst mit diesen Kapiteln.
- **Höchststufe** im Slice 10 je Zweig.

Vorschlag (Namen vorläufig, EN zuerst):

| Zweig | Fähigkeit | Wirkung | Art |
|---|---|---|---|
| Nahkampf | Firm Stance / Fester Stand | schwerer Hieb nicht unterbrechbar | spürbar |
| Nahkampf | Riposte / Konter | nach perfekter Parade ein schneller Gegenhieb | spürbar |
| Nahkampf | Second Wind / Zweiter Atem | perfekte Parade gibt Ausdauer zurück | Zahl |
| Nahkampf | Heavy Hand / Schwere Hand | +10 % Schaden mit Zweihand | Zahl |
| Nahkampf | Thick Skin / Dicke Haut | −10 % erlittener Schaden (UMPS-Wirkung vorhanden) | Zahl |
| Fernkampf | Steady Aim / Ruhige Hand | weniger Wackeln beim Zielen | spürbar |
| Fernkampf | Eagle Eye / Adlerauge | stärkerer Zoom beim Spannen | spürbar |
| Fernkampf | Weak Spot / Schwachstelle | +15 % auf Kopftreffer | Zahl |
| Fernkampf | Arrow Saver / Pfeile bergen | 25 % Chance, dass der Pfeil heil bleibt | Zahl |

### 4. Anzeige

- **Wenig UI:** keine „+XP“-Einblendung bei jeder Handlung (UMPS zeigt sie heute in `AddExperience`). Beim Aufstieg kommt eine kurze Meldung: „Woodcutter 3“ bzw. „Melee 4 – 1 point to spend“.
- Reiter „Fähigkeiten“ (`W_SkillTree`, A3-Stil) zeigt den Kampfbaum. Die Berufe bekommen eine eigene Seite im Muster von 08.10. (links die Liste mit Ring und Stufe, rechts die Karte mit „So bekommst du Erfahrung“ und „Das schaltest du frei“). Offener Punkt C9 aus U4b wird dort erledigt.

### 5. Vor dem Bau zu prüfen (aus der Abschrift, nicht im Editor gesehen)

- `CanBeSkillUnlocked?` wählt die Punkte nur zwischen `Agility` und `Survivor`, die Meldungstexte ebenso. **`Power` scheint halb verdrahtet** und muss für den Nahkampf ergänzt werden.
- Der Zweig „Is Not Valid“ (kein Vorgänger) ist in der Abschrift leer. Ob Wurzel-Fähigkeiten freischaltbar sind, ist offen.
- **Koop-Risiko:** `BPC_PlayerStatsComponent` und `Handled Damage` holen die Wirkungen über `GetPlayerController 0`. Auf dem Server bekäme ein Gast damit die Fähigkeiten des Hosts. Im Zwei-Rechner-Test prüfen, bei Bedarf auf den eigenen Controller umstellen.
- Die Gesamtstufe (`BPC_Player_ExperienceComponent`, `W_LevelUp`) bleibt unverändert und wird nicht gezeigt.

## Was nicht dazugehört

- Klassen und Enshrouded-Inhalte (Namen, Zahlen, Aufteilung).
- Punkte für Berufe, Wahl innerhalb eines Berufs.
- Magie-Zweig: Heilung bleibt laut S5 der einzige Zauber.
- Kochen und Heilkunde als Berufe: später, wenn Kochen und Kräuter (S5) tiefer werden.
- Zurücksetzen der Kampf-Punkte (Respec): im Slice nicht.
- Siedlungs-Bewohner mit Berufen (P1.2): eigenes Kapitel, nur der Name ist gleich.
- Bau vor S4 (Regel 0010).

## Offene Fragen

1. Survivor-Zweig: ungenutzt lassen (vorläufig) oder als dritten Kampfzweig „Durchhalten“ (Ausdauer, Fallschaden, Hunger) nutzen?
2. Berufe-Liste: die sechs oben (vorläufig) oder nur die drei Herstell-Berufe von 08.10.?
3. Woher kommen Kampf-Punkte außer aus dem Kämpfen, zum Beispiel aus Quests und Bossen? Vorläufig: UMPS-Quests geben Kampferfahrung wie heute.
4. Berufe 5 Stufen (Vorlage 08.10.) und Kampf 10 Stufen: so lassen? Vorläufig ja.
