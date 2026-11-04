# Handtest: U1 „Probe“ – Holzwand in UMPS (H:\ASH)

Datum: 2026-11-04 · Projekt `H:\ASH\Ash.uproject` · Bericht: [U1-Bericht](../analysis/2026-11-04-umps-u1-bericht.md) · Interaktive Seite: https://claude.ai/artifact/AxkeS1nLCqGLhC75Cmq6kr

Vorbereitung: Ash-Editor zu. In H:\ASH die Play-Einstellungen öffnen (Pfeil neben Play → Advanced Settings): **Net Mode „Play As Listen Server“, Number of Players 2**, unter Multiplayer Options → Network Emulation **„Average“**. Karte `L_Showcase` (öffnet von selbst).

Testsachen: Ein Test-Helfer auf `L_Showcase` legt jedem Spieler ein paar Sekunden nach dem Start ins Inventar: Timber Wall 10, Wood 40, Wooden Stick 10, Cloth 10, Workbench, Cupboard, Foundation 6, Building Plan. **Nach dem Test zurückbauen** (siehe STAND.md).

Gegenstände: Die neue Wand heißt im Spiel **Timber Wall**. Rohstoffe fürs Rezept: **Wood 4, Wooden Stick 1, Cloth 1**. Zum Abreißen braucht UMPS einen eigenen **Cupboard** in der Nähe und den **Building Plan** in der Hand.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | Start | Play drücken. | Keine Willkommens-Seite, keine 10-Sekunden-Sequenz, Spiel startet sofort. |
| 2 | Werkbank | Workbench setzen, Rohstoffe sammeln oder mitbringen, an der Workbench **Timber Wall** herstellen. | Rezept steht in der Liste, kostet Wood 4 · Wooden Stick 1 · Cloth 1, Timber Wall landet im Inventar. |
| 3 | Schnellleiste | Timber Wall in die Schnellleiste ziehen und auswählen. | Vorschau (grün/rot) mit dem House-Forge-Holzbalken-Modell, nicht der UMPS-Bretterwand. |
| 4 | Setzen | Ein Fundament setzen (UMPS-Foundation), dann Timber Wall an die Fundamentkante setzen, eine zweite daneben, eine dritte obendrauf. | Wand rastet an Kante und oben ein, Teile stehen bündig, Modell sitzt mittig im Raster (keine halbe Wand Versatz). |
| 5 | Mitspieler | Dasselbe wie 4 im **Client-Fenster** (zweites Fenster). | Setzen klappt auch vom Client, beide Fenster zeigen die Wand gleich. |
| 6 | Abriss | Cupboard setzen, Building Plan in die Hand, auf eine Timber Wall zielen, Radialmenü „Demolish“. | Wand verschwindet, **eine Timber Wall kommt ins Inventar** (oder liegt am Boden, wenn es voll ist). UMPS-Teile geben weiter nichts zurück. |
| 7 | Abriss Client | Wie 6, aber im Client-Fenster. | Gegenstand kommt beim Client an, nicht beim Server. |
| 8 | Speichern | Ein paar Timber Walls stehen lassen, Spiel speichern (UMPS-Menü), Play beenden, neu starten, laden. | Wände stehen nach dem Laden an derselben Stelle, mit House-Forge-Modell. |
| 9 | Aussehen | Nah an eine Timber Wall gehen, von vorn und hinten ansehen. | Modell sauber, keine Lücken an den Ecken, keine flackernden Doppelflächen. |

Urteile je Punkt: passt / falsch / später.
