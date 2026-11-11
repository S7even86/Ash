# Leistung – Messung im Testgelände (09.10.2026, Abend)

Auftrag S7even: „versuche leistungstechnisch zu optimieren“. Gemessen mit `Tools/archiv-altes-ash/probe_perf.py` (Play im Editor auf L_AshTests,
Editor im Vordergrund, ohne Bildbremse: `t.MaxFPS 0`, `r.VSync 0`; 10 s nach 8 s Einschwingen; Bildzeit aus der Spielzeit je Bild).
Editor-Fenster 3440 × 1392 (Ultrabreit), RTX 5080. Versuche über `Ash/Saved/probe_perf_cmds.txt` (eine Zeile, `;` getrennt); jeder
Lauf setzt vorher alle Versuchswerte zurück.

## Ergebnisse (1 Spieler)

| Versuch | Bildzeit | Bilder/s |
|---|---|---|
| Ausgangslage | 15,9 ms | 63 |
| halbe Render-Auflösung (`r.ScreenPercentage 50`) | 11,3 ms | 88 |
| ohne Lumen (GI + Spiegelungen) | 15,2 ms | 66 |
| ohne virtuelle Schatten | 15,0 ms | 67 |
| ohne MetaHuman-Haar (`r.HairStrands.Enable 0`) | 14,1 ms | 71 |

**Lesart:** Die Grafikkarte begrenzt, und zwar über die Bildfläche (Auflösung) – kein einzelner Effekt dominiert. Der Editor rendert
dazu seine eigene Oberfläche mit; ein eigenständig gestartetes Spiel ist schneller (noch nicht gemessen).

## Zwei Spieler im Editor

38 Bilder/s (26,6 ms) – der Editor rendert **zwei** Bilder pro Takt (Host-Viewport + Mitspieler-Fenster). Im echten Spiel rendert
jeder Rechner nur sein eigenes Bild; die Zahl taugt nur als Vergleichswert zwischen Editor-Läufen.

## Takt-Bilanz (Tick)

26 Actors und 176 Bauteile ticken jedes Bild, davon 105 Skelett-Modelle (je Figur ~8: Banditen behalten die ausgeblendeten
ESRPG-„Jess“-Teile). Versuch: allen 100 unsichtbaren Banditen-Teilen den Tick abgeschaltet → 26,6 → 26,2 ms bei 2 Spielern, also
**kein nennenswerter Gewinn** (die Teile folgen der Pose des Hauptmodells). Nicht umgesetzt.

Weitere tickende Posten (klein): 13 `BP_FoliageCheckerComponent` (ESRPG, je Figur), 15 Lebensbalken-Widgets über den Köpfen,
5 Haar-Bauteile (MetaHuman).

## Was gemacht wurde

- Fehlerflut abgestellt: ruhende Banditen ohne KI-Steuerung schrieben bei jedem 0,25-s-Takt ins fehlende Blackboard
  („Accessed None“ samt Log-Zeilen) – behoben (Commit „Banditen: SpreadTick …“).
- Menü-Siegelbild ohne Dauer-Drift (Takt 0,05 s → Größenprüfung 0,25 s), siehe Menü-Commit.

## Vorschläge (Entscheidung S7even)

1. **Einstellung „Render-Auflösung“** (z. B. 100 / 85 / 70 / 50 % mit TSR-Hochskalierung) im Einstellungsmenü „Grafik“ – größter
   Hebel (+40 % Bilder/s bei 50 %). Standard 85 % bei Auflösungen über 2560 Pixel Breite?
2. **Qualitätsstufen** bündeln (Lumen, virtuelle Schatten, Haar), statt einzelner Schalter.
3. Erste **Messung im eigenständigen Spiel** (Paket-Build oder „Standalone Game“), bevor weitere Grafik-Entscheidungen fallen –
   das Tal wird ohnehin am Schluss neu gebaut (keine Tal-Leistungsentscheidungen bis dahin).
4. Langfristig senkt die Ablösung der ESRPG-Widgets (siehe `2026-10-09-esrpg-widgets-abloesen.md`) die Oberflächen-Takte.
