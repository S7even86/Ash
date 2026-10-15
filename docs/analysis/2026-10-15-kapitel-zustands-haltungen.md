# Kapitel: Zustands-Haltungen (angelegt 15.10.2026)

S7even 15.10.: „müde, kalt und verletzt speichern und als separates Kapitel anlegen“ – aus der Bewegungs-Runde B (Punkt 6)
herausgenommen. Jede Haltung kommt in das Kapitel, zu dem ihr Zustand gehört:

| Haltung | gehört zu | Auslöser (Vorschlag) | Animation | Stand |
|---|---|---|---|---|
| **Müde** | neues Kapitel **Ausdauer-Management** | Ausdauer niedrig / gerade erschöpft (nach Sprint, Kampf, Ausweichen) – schnaufen, vorgebeugt | `Bewegung/MH/AS_ExhaustedRest_MH` (Free100, 10,5 s, schon aufs MetaHuman umgerechnet) | Animation bereit |
| **Kalt** | Kapitel **Himmel + Wetter** (nach dem Slice) | Körpertemperatur niedrig (`AC_AshTemperature`, Paket 6) – Hände reiben, zittern | `Bewegung/MH/AS_WarmHands_MH` (Free100, 7,8 s, umgerechnet) | Animation bereit |
| **Verletzt** | Kapitel **Verletzungen** (Konzept v1 §2.7: Blutung/Wunde/Bruch) | Wunde: Hand an die Seite, gebeugt; Bruch: humpeln, langsamer; Blutung: nur Optik (Tropfen wie bei Banditen) | fehlt noch – kein Paket hat einen ganzen Humpel-Satz; Kandidaten in der Lager-Sichtung suchen | offen |

## Was es schon gibt
- Beide fertigen Animationen: `Tools/bewegung_setup.py free100` (Liste `F100_ANIMS`).
- Bluttropfen unter 30 % Leben gibt es für Gegner (`BlutTropfen`, §43.18) – für die Spielfigur bei „Blutung“ wiederverwenden.
- Temperatur und Müdigkeit/Schlaf: Paket 6 (`AC_AshTemperature`, ESRPG-Ausdauer).

## Ausdauer-Management (neues Kapitel, Inhalt noch zu besprechen)
Nur gesammelt, nichts entschieden: Erschöpfungs-Haltung, Schnaufen (Human Vocalizations hat `breathing`-Laute), langsamere Erholung
nach Sprint/Kampf, Sprint/Ausweichen erst nach kurzer Pause wieder voll. Fragerunde mit S7even, bevor gebaut wird.
Aus Kapitel Werkzeuge (S7even 15.10.): **Ausdauer pro Werkzeug-Hieb** (Beil, Spitzhacke …, auch Hieb ins Leere) hier festlegen –
bis dahin bleibt der heutige Wert.

## Verletzungen (Konzept v1 §2.7)
Blutung (Verband), Wunde (−Max-Leben, Salbe + Zeit), Bruch (langsamer, Schiene + Ruhe) – Haltung je Zustand. Eigene Fragerunde.
