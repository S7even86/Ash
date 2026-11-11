# Abschluss: Grundgerüst Bewegung + Kampf ohne Waffen (15.10.2026)

S7even 15.10. spät: „damit ist das Grundgerüst für die Bewegung und das Kämpfen ohne Waffen fertig.“
Umfasst die Kapitel **Grundbewegung (GASP-Mischform, 13.–14.10.)**, **waffenloser Kampf (14.–15.10.)** und die
**Bewegungs-Runde B (15.10.)**. Einzelheiten zum Einstellen: Anleitung `docs/anleitungen/editor-einstellungen.md` §42–§44.

## 1. Was gebaut ist

**Kampf ohne Waffen** (Liste `2026-10-15-liste-faust-und-bewegung.md` Teil A, Review `2026-10-15-review-faustkampf.md`):
- Faust-Kombos, Tritte, Superman-Punch, Konter; Kampfhaltung mit eigenem Faust-Block.
- **Block-Bruch** (Ausdauer leer im Block → Deckung bricht, Taumeln, Treffer geht durch).
- **Ausweichen:** Alt tippen = schneller Schritt (Survival-Pack, 8 Richtungen), halten = Rolle; Schlag bricht den Schritt ab 0,2 s ab;
  Klick während des Ausweichens wird gemerkt und nachgeholt.
- **Treffer-Wucht:** Rückstoß (leicht 20 cm, schwer 40 cm × Faktor), Stolpern 10,5 cm, Taumeln bei schweren Treffern, Kamera-Stoß,
  Treffer-Reaktion je Richtung bei Banditen (vorn/hinten/links/rechts), Standfestigkeit nach 3 Reaktionen.
- **Effekte:** Blut/Funken je Material, Blutlache unter Toten (zufällig, wächst), Bluttropfen unter 30 % Leben, Schwung-Töne
  (Luftzug), Kampf- und Schmerzlaute (Human Vocalizations), Metall-Schritte, Lande-Töne.

**Bewegung** (Teil B):
- GASP-Mischform: Laufen/Rennen/Sprinten mit Start/Stopp/Pivot, Schleichen, Kampfhaltung, Souls-Drehung.
- **Handlungen:** Essen/Trinken (Oberkörper, Wirkung am Mund), Ufer trinken/füllen (ganz, ohne Bewegung/Drehung), Aufheben je Höhe
  und geduckt (Simple Survival Pack).
- **Sitzen** repariert (sichtbar, ohne Stand-Blitz, nur im Stehen).
- **Kopf schaut hin** (3 m, halbe Stärke, 40°, Ziel gehalten, aus in Ich-Sicht/Kampf/Montage/Sitzen/Schwimmen/tot).
- **Schwimmen** nur mit Easy Swim (gekauft): Oberfläche, Tauchen, hoch/runter; Strg hält unten; ruhiges Auftauchen.
- **Ich-Sicht** wieder in Ordnung.

**Prüfungen** (`Tools/archiv-altes-ash/check_gasp_bewegung.py <teil>` über `Tools/run_check.sh`), zuletzt alle PASSED, u. a.: `schwimmen_bew`,
`tauchen_bew`, `wasser_neu_bew`, `kopf_bew`, `handlung_bew`, `sitzen_bew`, `sitzen_lauf_bew`, `souls_bew`, `faust_drehen_bew`,
`kombo_lenken_bew`, `gegner_richtung_bew`, `standfest_bew`, `blut_bew`, `stimme_bew`, `nachhol_bew`, `blockbruch_bew`,
`faust_kombo_bew`, `kamera_stoss_bew`; dazu `check_first_person`.

## 2. Gefundene Fehler (und Ursache)

| Fehler | Ursache | Lösung |
|---|---|---|
| Treffer-Richtung nicht sichtbar | Oberkörper-Kanal *Shooting* schluckte die Bewegung; Rückstoß setzte feste Position | Ganzkörper `DefaultSlot` mit Wurzelbewegung; Rückstoß schrittweise (`AddActorWorldOffset`) |
| Eingefrorene Banditen ohne Wurzelbewegung | ohne Controller rechnet die Bewegung nicht | `RunPhysicsWithNoController` |
| Block-Funken endlos | Cascade-Emitter Loops 0 | Loops 1 |
| Blutlache an Wand/Leiche | Decals auf steilen Flächen und auf dem Körper | Steilflächen ausblenden, Körper nimmt keine Decals |
| Haken doppelt bei jedem Lauf | eigene Funktionen heißen in der Knotensuche `\|Name` | Vergleich über das letzte Segment |
| Schlag nach Ausweichschritt zu spät / Superman-Punch | Figur kurz „fallend“ nach dem Schritt; Ausweich-Tempo zählte als Sprint | Boden-Ausnahme; `NACH_AUSWEICHEN` |
| Sitzen unsichtbar | seit GASP-Umbau 14.10. lief die Pose über den GASP-Slot | Sitz-Kette vor den GASP-Slot |
| Stand-Blitz beim Sitzen | Überblendzeiten der inneren Weichen | 0 |
| Ich-Sicht kaputt | Schritt `kamera_haltungen` (14.10.) überschrieb `Player_FirstPerson` mit 330 cm | Zeile wiederhergestellt, Schritt nimmt sie aus |
| Kopfdrehen zu stark | volle Stärke, 60°, 5 m | halbe Stärke, 40°, 3 m, Ziel halten |
| Schwimm-Sichtung unvollständig | Suche nur im Dateinamen | auch Ordnername + „Wade“ (5 nachgeholt) |
| Animation sprang beim Schwimmen auf „Tauchen“ | Kopfknochen wippt an der Oberfläche bis 17 cm unter | Schwelle 45 cm |
| Auftrieb zu stark / Strg hielt nicht unten | `AshGASPMove` setzt jedes Bild Beschleunigung 800, auch im Wasser; Auftrieb 1,5 × Schwerkraft 1,75 ≈ 860 | im Wasser 1600; Wasser-Reibung 12 |
| **`AshGASPMove` geleert (eigener Fehler)** | veralteter Schritt `gasp_bewegung.mjs drehung` (kennt die gelöschte GASP-Puppe) löschte die Funktion und scheiterte beim Neuschreiben; danach gespeichert | aus Autosave 19:38 wiederhergestellt, Schritt gesperrt |
| Zweite Krug-Kiste im Testbecken | `adjust_water_test.py` kannte den neuen Kistennamen nicht | entfernt, Name ergänzt |
| Unsere Wasserfläche 2 m neben der sichtbaren | von Hand verschoben | ausgerichtet |

## 3. Gelernt

**Blueprint-DSL / MCP**
- Nach einem `if`/Cast mit Zweigen wird nichts mehr angehängt → Verzweigung ans Ende oder eigene Funktion.
- Reine Knoten rechnen bei jeder Abfrage neu → Werte erst merken.
- Scheitert `write_graph_dsl`, ist die Funktion **leer** → sofort neu bauen; **vor dem Speichern** gegenlesen (`read_graph_dsl`).
- **Funktionen, an denen mehrere Skripte bauen (z. B. `AshGASPMove`), nie mit einem alten Skript komplett neu schreiben** – gezielt ändern.
- Gelesene DSL (`read_graph_dsl`) enthält Formen wie `|GetbFirstPerson`, `elif` und Verzweigungen in der Mitte – vor dem Zurückschreiben
  in schreibbare Form bringen.
- Pins, die ein AnimGraph-Knoten nicht von selbst zeigt: ObjectTools `ShowPinForProperties`.
- `ash_animbaum.mjs` folgt jetzt auch Zwischenspeichern (`Usecachedpose` → `Savecachedpose`).

**Wiederherstellen**
- Autosaves liegen unter `/Temp/Autosaves/Game/...` und lassen sich im Editor **laden und lesen**, ohne Content zu berühren
  (`unreal.load_package`, dann `read_graph_dsl` auf `…_AutoN.BP_Name:Funktion`).

**Animation / Umrechnen**
- Umrechnen per `IKRetargetBatchOperation`: Quelle muss das **Skelett-Mesh** sein (nicht das Skelett); erneute Läufe nur mit dem
  Fehlenden (sonst `_MH1`-Doppel). Blend Spaces, deren Animationen nicht im selben Lauf sind, zeigen weiter auf die alten → umhängen,
  dann im Blend-Space-Editor öffnen/speichern (Raster-Tabelle).
- Easy-Swim-Sprünge sind reine Flug-Posen (Beckenhöhe konstant).
- `BlendSpace1D` ist eine eigene Klasse (Filter!).

**Wasser-Physik (Unreal)**
- Gleichgewicht: eingetaucht = 1/Auftrieb → Auftrieb bestimmt auch die Schwimmhöhe (1,1 Kopf unter Wasser).
- *Braking Deceleration Swimming* erzeugt eine Totzone (Figur hängt unter der Oberfläche).
- Wasser-Reibung (*Fluid Friction* am Volumen) bremst proportional – gut fürs Aufsteigen, bremst aber auch das Abtauchen, wenn die
  Beschleunigung klein ist.
- ESRPG taucht mit `AddMovementInput(0,0,-1)` solange Strg gedrückt; Tempo 150 (müde 100).
- Python: eigene Strahl-Kanäle heißen `unreal.TraceTypeQuery.ECC_WATER_TRACE` (nicht `TRACE_TYPE_QUERY3`).

**Lager**
- `rename_directory` bricht bei Posen-Animationen, die an ein Control Rig gebunden sind → `lager_sort_pack.py` ein zweites Mal
  laufen lassen (räumt auf).
- Google-Docs-Texte lassen sich über `…/mobilebasic` lesen.

**Arbeitsweise**
- Nach drei gescheiterten Versuchen an derselben Stelle aufhören und messen/fragen (Auftrieb: 1,1 → 1,25 → Bremsen, erst die
  Messung der Beschleunigung fand die Ursache).
- Behauptungen über Verhalten erst messen (Bodenabstand, Beschleunigung), nicht aus Zahlen raten.

## 4. Offen

- `L_AshTests` von S7even speichern (Wasserfläche, Schwimm-Volumen, Reibung 12).
- `BP_AshPlayerCharacter` gespeichert (Wasser-Beschleunigung 1600, Auftrieb-Werte unverändert), **nicht in Git** – fremde Änderungen darin.
- Handtest k4 Block-Bruch; t4/k3 „später“.
- Fragen: Stimme der Banditen-Rufe; Kaufbelege Fight Animations Pack und Bow Mocap Pack (`2026-10-15-lizenz-luecken.md`).
- Koop-Nachweise (Ufer-Drehsperre, Blut-Multicast) im Freundes-Test.
- Tal: Wasser-Reibung erst beim Tal-Neubau (`build_water_volumes.py` setzt sie).

## 5. Nächste Schritte (S7even 15.10.: gemerkt, noch nicht gewählt)

1. **Ernte-Animationen** – eigene Animationen für Axt (Holz) und Spitzhacke (Stein/Erz) statt der Schlag-Animation (zweimal gewünscht,
   Roadmap Schritt F Punkt 4). Größe mittel. *Empfehlung.*
2. **Klettern + Überspringen** – eigenes Kapitel, GASP-Traversal, dazu der Ausstieg aus dem Wasser am Rand (Bauplan
   `docs/archiv/vor-umps/superpowers/plans/2026-10-15-bewegung-runde-b.md` Abschnitt 9). Größe groß.
3. **Waffen-Kampf (Schwert)** – auf den Stand des Faustkampfs: flüssige Kombos, Übergänge, Treffer-Wucht (Crimson Desert); die
   Kampf-Schritte wiederholen sich je Waffe (Ablauf „Neue Waffe“). Größe groß.
4. **Ausdauer-Management** – neues Kapitel: Verbrauch/Erholung ordnen, Haltung „müde“
   (`2026-10-15-kapitel-zustands-haltungen.md`). Größe mittel.
