# Testlauf Woche 8 – Paket 7a Kampf-Bewegung

> **Abgeschlossen 09.10.2026:** über die Abnahme-Seite (Block 2) abgenommen, Tag `week-08`. Rolle (Übergang, Kreis um Gegner) → Animations-Kapitel. Haken unten nicht nachgetragen.

Stand: 04.10.2026 · Tester: S7even · Karte: `L_AshTests` (Kampf-Ecke am Südrand: Übungspuppen A und B) · Abhaken auf der Seite
[Ash Testlauf Kampf 7a](https://claude.ai/artifact/7t3Auwk3TViQSWaQzDyQBr) (privat). Plan: `docs/superpowers/plans/2026-10-04-paket7a-bewegung.md`.

Play: 2 Spieler, Listen Server. Beide brauchen eine Waffe (z. B. Axt, Kiste „Werkzeug“); der zweite Spieler übernimmt die Rolle des
Angreifers (Banditen folgen in 7b). Tasten: linke Alt = Ausweichen, Mausrad-Klick = Lock-on, rechte Maustaste = Block.

## Ausweichen (Rolle)
- [ ] **k1** Rolle in Bewegungsrichtung (vorn/hinten/links/rechts) · **k2** ohne Bewegung nach hinten
- [ ] **k3** kostet 20 Ausdauer, zweite Rolle innerhalb 0,8 s geht nicht · **k4** Treffer während der Rolle ohne Wirkung
- [ ] **k5** keine Rolle mitten im Angriff (nicht automatisch prüfbar) · **k6** Mitspieler-Rolle in beiden Fenstern gleich, ohne Zurückspringen · **k7** Aussehen

## Block und Parieren
- [ ] **b1** Block von vorn hält (−10 Ausdauer) · **b2** von hinten/Seite trifft · **b3** Parieren im ersten Moment (ohne Kosten; Zucken des Angreifers erst mit Banditen) · **b4** ohne Ausdauer bricht der Block
- [ ] **b5** Mitspieler blockt/pariert selbst · **b6** kein Dauer-Parieren durch Antippen (Sperre 0,5 s) · **b7** Lagerfeuer-Schaden lässt sich nicht blocken

## Ausdauer
- [ ] **a1** ca. 6 Schläge, dann leer · **a2** 1 s Pause, dann Erholung (15/s – Gefühl?)

## Lock-on und Lebensbalken
- [ ] **l1** Ziel fassen · **l2** Rolle um das Ziel · **l3** lösen (Taste, > 30 m) · **l4** Balken nur am Ziel · **l5** Balken 5 s nach Treffer

## Treffer-Reaktion nach Richtung
- [ ] **t1** vier Richtungen verschieden · **t2** Dauer passend? (1,5-fach) · **t3** beim Mitspieler sichtbar

## Schadenszahlen
- [ ] **s1** standardmäßig aus · **s2** einschaltbar (Esc → Settings → Game → „Show floating text“)

## Ich-Sicht (Entscheidung A5)
- [ ] **i1** Kampf in der Ich-Sicht gut? Sonst: automatisch Schulter-Sicht im Kampf

## Automatische Prüfungen (Claude, 04.10.)

| Prüfung | Inhalt | Ergebnis |
|---|---|---|
| `Tools/archiv-altes-ash/check_combat.py` | Kampfwerte, Testpuppen, Schadenszahlen-Standard; Ausdauer-Pause 1 s; Block vorn/hinten, Block-Kosten, Parieren (Puppe zuckt), Block bricht ohne Ausdauer, Treffer ohne Angreifer bzw. von Nicht-Figuren nicht blockbar, Mitspieler pariert auf dem Server, kein Parieren durch Antippen (Sperre); Lock-on (Ziel, Kamera folgt – Ziel nicht bei 0° und Neigung bleibt frei (Fund 03.10.), Balken nur am Ziel, Ziel stirbt → nächstes, > 30 m frei, Balken 5 s nach Treffer); Rolle (−20, Kamera springt nicht mit der Figur (Fund 03.10.), 0,3 s unverwundbar, Abklingzeit, ohne Ausdauer keine, Mitspieler über Server-Befehl, Tod während der Rolle bleibt unverwundbar-tot); Treffer-Animation nach Richtung (4) | PASSED |
| `Tools/check_combat_anims.py` | Rolle und Treffer-Animationen auf dem MetaHuman-Skelett mit Root Motion, Tabellenzeilen | PASSED |
| `Tools/archiv-altes-ash/check_server_rpc.py` | Werkzeug-Prüfung für Server-Befehle (nur mit Probe, siehe Ledger Task 1) | PASSED (04.10., mit Probe) |

## Befunde

## Funde Handtest 03.10.
- **„Fixieren klappt nicht, Kamera ruckelt“** – Ursache: die Blueprint-DSL hat `Pawn|GetControlRotation :self <Figur>` als
  `GetControlRotation(Figur.LastHitBy)` gebaut (Umwandlung Figur → Controller über die Variable „letzter Angreifer“). Ohne
  Angreifer leer → Drehung (0,0,0), die Kamera wurde jedes Bild Richtung 0° und Neigung 0 gezogen. Behoben in
  `Tools/archiv-altes-ash/add_lockon.mjs` (Drehung vom Controller lesen). Die alte Prüfung sah es nicht, weil Puppe A genau bei 0° stand.
- **„Beim Rollen bugt manchmal die Kamera“** – Ursache: die Rolle dreht die Figur über einen Zeitgeber, also nachdem der
  Kamera-Arm im Bild schon gerechnet hat; der Arm erbte die Figur-Drehung → ein Bild lang 90° (Seite) bzw. 180° (hinten)
  verdreht, nur im Host-Fenster („manchmal“ = nur Rollen zur Seite/nach hinten). Behoben: Kamera-Arm mit absoluter Drehung
  (`AC_AshCameraMode` BeginPlay, `Tools/add_first_person.mjs`); er folgt nur der Maus.
- **Abgleich mit den Tutorials (03.10., `docs/archiv/vor-umps/analysis/2026-10-03-abgleich-tutorials.md`):** Rolle in der Luft, im Wasser
  und bei Übergewicht gesperrt (geprüft: Luft; Wasser/Übergewicht → Handtest k8); nach einer Treffer-Reaktion 2,5 s keine neue
  (gegen Dauer-Taumeln, geprüft) → Handtest t4.
- [ ] **k8** Im Wasser und mit zu schwerem Rucksack keine Rolle · **t4** Mehrere schnelle Treffer hintereinander: nur eine
  Reaktion, danach kann man sich wieder wehren
- **Offen (Entscheidung i1):** In der Ich-Sicht folgt die Kamera bei der Rolle dem Kopf bis fast zum Boden (gemessen ca. 1,5 m
  Absenkung in 0,4 s).

## Banditen (Paket 7b, Testkarte L_AshTests, Stand 03.10. abends)
Auf dem Testboden stehen Kampf_Bandit_A/B/C (Nahkämpfer, Krieger), Kampf_Bandit_Bogen (Fantasy-Barbar) und Kampf_Bandit_Chef
(Anführer, Ritter) – ohne KI, damit die Prüfungen sauber laufen. Für den Handtest im Editor bei den gewünschten Banditen
„Auto Possess AI“ auf „Placed in World“ stellen (Details-Feld) oder Bescheid sagen, dann richtet Claude eine Kampfecke mit KI ein.
- [ ] **g1** Aussehen: Fantasy-Figur bewegt sich passend zur Animation (Füße am Boden, Waffe in der Hand), auch im zweiten Fenster
- [ ] **g2** Banditen greifen auf Sicht an, aber nicht einander; Treffer eines Kameraden lässt kurz zucken, kostet kein Leben
- [ ] **g3** Bewegung: Anlaufen und Umstellen im Kampf wirken menschlich (S7even 03.10.: „wie Bots“ – jetzt weicher, bitte prüfen)
- [ ] **g4** Drei Nahkämpfer verteilen sich um dich statt von einer Seite zu kommen
- [ ] **g5** Anführer: holt aus 6–12 m kurz aus (0,6 s), stürmt los; Rolle im richtigen Moment = kein Treffer
- [ ] **g6** Parieren: Bandit steht 1,5 s still; schnelle Treffer: Bandit taumelt nicht dauerhaft
- [ ] **g7** Unter 25 % Leben flieht der Bandit und greift nicht mehr an
- [ ] **g8** Bogenschütze hält Abstand und trifft (allein beobachtet traf er selten – Zielen prüfen)
- [ ] **g9** Härte: Nahkämpfer (ca. 30 je Treffer) und Anführer (ca. 40) töten einen Spieler in 2–3 s Dauerkombo – fordernd-fair?

## Handtest 04.10. (Seite „Ash Testlauf Offen“ https://claude.ai/artifact/7BFFmG3sMHoD9njgYtWoih)
Geht: k1, k3, k4, k6, a1, a2, b6, b7, l1, l3, l4, l5, s1, s2, g2, g4, ws1, ws3–ws6, o4, lf2–lf4. Nicht getestet: k2, k8, b2–b4, g8.
- **k7/k1** Rolle etwas länger auslaufen lassen (Figur steht zu ruckartig wieder), „etwas, aber nicht viel“.
- **k5** „Delay kürzer, damit man besser ausweichen kann“ – zusammen mit g5: Rolle soll früher aus dem eigenen Angriff heraus gehen.
- **l2** Mit Lock-on rollt man seitlich geradeaus statt im Bogen um das Ziel.
- **l4** Lebensbalken am Ziel ist schwarz.
- **i1** Ich-Sicht im Kampf: man sieht ab und an in Oberkörper/Hände, Zielen im Nahkampf schwer → laut Testpunkt: im Kampf automatisch Schulter-Sicht.
- **b1** gegen Banditen geblockt, trotzdem gestorben (vermutlich Treffer von der Seite/hinten durch das Verteilen + Ausdauer leer – prüfen).
- **b5, t1–t4** allein nicht testbar → Übungs-Angreifer nötig.
- **g1/g3** Banditen stecken etwas im Boden (sollen sich dem Untergrund anpassen); Schrittweite passt nicht zur Laufgeschwindigkeit (Rutschen).
- **g5/g6** Ausweichen kaum möglich: Angriffs-Animation kommt zu schnell, Schaden sofort (alle Banditen).
- **g7/g9** Banditen kaum zu töten, Stufe 1 ohne Rüstung zu hart → Flucht nicht testbar.
- **ws2** Nieselregen nicht erkennbar, weil die Tropfen auf dem Bildschirm gleich bleiben.
- **ws7** Statt Wasserkronen nur Ringe wie bei einem Steinwurf ins Wasser; es regnet unter dem Dach.


### Behoben 04.10. abends (Nachtest auf derselben Seite)
- g5/g6/g7/g9 Banditen fairer (`2b8afda4d`): Ausholen 0,25 → 0,5 s, je Bandit ein Schlag alle ca. 3,5 s (keine Kombos), Schaden 30/40 → ca. 17/25, Leben 120/250 → 90/180, Ansturm 30.
- g1/g3 Banditen-Füße (`7137b714e`): Ganzkörper-IK der Fantasy-Figur aus, Fuß-Ausrichtung korrigiert – Füße auf dem Boden, Rutschen 50 → 22 cm/s.
- k7 Rolle etwas länger / weicher aufstehen, i1 automatische Schulter-Sicht im Kampf (`c033637bc`).
- k5 Rolle aus dem eigenen Schlag ab 0,35 s (`6ba9d6f0f`), l4 Lebensbalken rot als Bildschirm-Element (`bef5f6b6b`), l2 Seitrolle im Bogen um den Gegner (`b96d8de12`).
- b1–b4, t1/t2/t4: Übungsplatz mit Übungs-Angreifer auf L_AshTests (`ac52dd9b7`).
- ws2 Bildschirmtropfen je Regenstufe (`a4fa1fd2e`).
- Offen: ws7 (Regen unter dem Dach, Kreise) – gemeinsam ansehen; Prüfteil „Sicht“ der Banditen-Prüfung unzuverlässig (Handtest g2 ok).

### Handtest 06.10. nachts (Seite „Ash Testlauf Offen“, 35 Marken 23:35–23:53)
Geht: b1–b5, g1, g3, g6, g7, g8, g9, i1, iu1, k1, k5, k8, l4, t1–t4, ws2, ng4b, ng5b, ng6b, ng8b, ni1b. Damit sind alle Punkte der Seite markiert.
- **k2** Rolle nach hinten: das Gesicht buggt kurz (S7even hat ein Video).
- **k7** Seitrolle: hört man beim Rollen auf, A oder D zu drücken, gibt es einen leichten Teleport zurück.
- **l2** Seitrolle mit Lock-on: der Abstand zum Ziel bleibt nicht gleich.
- **ng7b** Flucht mitten im Ansturm geht, aber der Bandit läuft nur rückwärts weg (g7: „der Anführer rennt nur mit dem Gesicht zu mir weg“).
- **nr1** Regen unter dem Dach: besser, aber noch nicht genau genug; in der Ferne sieht man keine Regentropfen mehr.
- **ws3** Starkregen sieht nicht stark aus, man sieht nur die Tropfen auf dem Bildschirm.
- **ws7** Ringe statt Wasserkronen: noch immer.
- **g5** (offen gelassen) Ausholen: „da fehlt ein Sound und eine Animation“.
- Notizen ohne Problem-Marke: b3 „gerne kurz taumeln“ (Parieren); g1/g3 „es müssen eh andere Animationen her“, „sieht nicht so menschlich aus, eher Animationen und KI“; l4 Lebensbalken „etwas zu groß“; ws2 „Starkregen sieht nicht so stark aus“.

### Nacharbeit 07.10. nachts (Offen-Fenster, Rückmeldung zum Handtest 06.10.)
- **k7** Teleport beim Loslassen von A/D in der Seitrolle: auf dem eigenen Rechner ist die Bewegungseingabe während der Rolle aus (`AC_AshDodge.LockMoveInput`, 0,95 s, danach frei); die Vorhersage lief sonst gegen die Wurzelbewegung der Rolle, und der Server korrigierte beim Loslassen. Prüfung `check_combat` (Eingabe während/nach der Rolle) PASSED – bitte neu testen.
- **l2** Abstand bei der Seitrolle mit Lock-on: automatisch 300 → 302 cm (Bogen um das Ziel stimmt); im Handtest hing der Abstand vermutlich an der gehaltenen Seiteneingabe (k7). Bitte mit k7 zusammen neu testen.
- **ng7b / g7** Flucht rückwärts mit Gesicht zum Spieler: beim Fliehen werden Ziel und Bedrohung gelöscht, die Wahrnehmung ist aus, und der KI-Controller bekommt das Etappenziel als Fokuspunkt (vorher hielt er ohne Fokus die alte Blickrichtung). Prüfung `check_bandits flucht`: Blick·Laufrichtung −1,00 → 1,00, PASSED – bitte neu testen.
- **nr1 / ws3** Regen: Kasten um die Kamera 85 → 110 m (Regen bis ca. 55 m sichtbar), Rate = Stärke^1,5 × 60000 (Starkregen doppelt so dicht, Nieselregen gleich dünn). Prüfungen `check_weather_assets`, `check_weather_fx` PASSED – bitte Bildrate im Regen ansehen (mehr Tropfen).
- **ws7** Spritzer: zwei Fotos (A aktuell, B doppelt so groß) in `docs/tests/bilder/regen_spritzer_*.png` für die gemeinsame Sichtung; keine Änderung am Spritzer-Material.
- **g5** Ausholen mit Ton und Animation: zurückgestellt ins Animations-Kapitel (keine lizenzierte Quelle im Projekt).
- Nachtest-Punkte auf der Seite „Ash Testlauf Offen“, Gruppe 5: ok7, ol2, ong7, onr1, ows3, ows7, og5.

## Handtest 07.10. vormittags (S7even, Testkarte)

- Werkzeuge in der Hand: Beil, Hacke, Schaufel, Hammer in Ordnung. Messer hielt er wie einen Stein → Werkzeug-Haltung mit 13 cm Griffversatz; Feinarbeit an Haltungen und Messer-Schlag-Animation kommt im Animations-Kapitel. Scharfer Stein = Artisan-Steinbrocken (0,8-fach).
- Werkbank/Truhe waren im Spiel unsichtbar (ESRPG blendet nach dem Bauen das Standmodell aus) → Bauteil AC_AshShowStaticMesh, behoben.
- Bauteile ließen sich nicht setzen → Landschaft der Testkarte hatte „Generate Overlap Events“ aus (wie im Tal am 06.10.), Fix gesetzt, Karte gespeichert. Danach alle neun Bauobjekte gesetzt: Lagerfeuer, Werkbank, Truhe, Flagge, Stehfackel auf dem Boden; Bett, Tür, Fenster, Wandfackel auf Fundament, Rahmen und Wand (ESRPG-Bauplan jetzt in Kiste 8). Entscheidung: Bett bleibt „nur auf gebautem Boden“.
- Seitrolle „Loslassen sieht noch schlechter aus, springt zurück, bricht ab“: Messung (`Tools/archiv-altes-ash/check_dodge_release.py`, Host/Mitspieler, halten/loslassen/ohne Eingabe) zeigte: die Rolle endete immer nach 0,6 s, unabhängig von der Taste – die Ausblendzeit 0,4 s vom 04.10. („etwas länger“) begann 0,4 s vor dem Ende und schnitt die Rolle ab. Jetzt Ausblend-Auslöser 0,1 s vor dem Ende, 0,3 s weich ins Stehen: Rolle läuft 0,9 s durch, kein Rücksprung (max 6 cm). Nachtest im Spiel offen.
- **Offen (S7even 07.10.):** Abstand mit Lock-on verändert sich bei der Seitrolle trotzdem (die automatische Prüfung misst 300 → 302 cm, der Handtest sieht etwas anderes – vermutlich Kamera-/Mausdrehung während der Rolle oder der Bogen ist zu flach). Nicht behoben; mit der Rolle im Animations-Kapitel oder der Kampf-Nacharbeit ansehen, dann je Bild messen wie in `check_dodge_release.py`.
