# Handtest: Charakter-Erstellung vor Spielbeginn (26.10.2026, Teil 1 und 2)

Gebaut im Chat „Charakter-Erstellung“ (25./26.10.), Plan Teil 1 Aufgaben 0–5. Prüfungen per Skript grün: `check_figur.py` (standard, teile,
unbekannt, ich_sicht, datei, respawn), `check_figur_menu.py`, `check_player_hair.py`. Was hier steht, hat noch kein Mensch gesehen.
Urteile: passt / falsch / später. Interaktive Seite: https://claude.ai/artifact/GYqohVKzbxcYXo9CeEZAno (Urteile in der Sammlung `handtest`).

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | Hauptmenü → Neues Spiel | Fenster „Deine Figur“ öffnet | Siegelbild weg, schmaler Kasten links, die Figur steht beleuchtet rechts vor dunklem Grund; im Kasten neun Zeilen Geschlecht (Mann, fest) · Kopf · Haut · Haar · Haarfarbe · Bart · Bartfarbe · Brauen · Augen, darunter Drehen ‹ ›, Gesicht, Zufall, Zurück, Ins Tal |
| 2 | Fenster | Zeile Haar mit ‹ › durchschalten | Jede der 8 Frisuren sitzt auf dem Kopf (keine schwebenden oder verschobenen Haare), Kamera fährt ans Gesicht, Wert-Text wechselt |
| 3 | Fenster | Zeile Bart und Brauen durchschalten | Bärte und Brauen sitzen; „Rasiert“ = kein Bart |
| 4 | Fenster | Haarfarbe und Bartfarbe durchschalten | Farben ändern sich sichtbar an Haar und Bart (Schwarz bis Grau, Rot deutlich) |
| 5 | Fenster | Hautton durchschalten | Gesicht und Körper ändern sich gemeinsam, keine Naht am Hals; Kamera fährt zurück auf die ganze Figur |
| 6 | Fenster | Augen durchschalten, Gesicht-Knopf | Irisfarbe wechselt (Blau/Grün deutlich); Gesicht/Ganz schaltet die Kamera |
| 7 | Fenster | Drehen ‹ › | Figur dreht sich um 30° je Klick |
| 8 | Fenster | Zufall | Alle acht Zeilen ändern sich, Figur folgt |
| 9 | Fenster → Ins Tal | Spiel startet | Die Figur im Tal sieht aus wie im Fenster (Kopf, Haar, Bart, Brauen, Farben) |
| 10 | Im Tal | Sterben und aufwachen | Gleiche Figur nach dem Wiedererscheinen |
| 11 | Im Tal | Ich-Sicht (V) | Kein Kopf, keine Haare vor der Kamera |
| 12 | Hauptmenü | Erneut Neues Spiel | Fenster zeigt die zuletzt gewählte Figur (Figur-Datei `Ash/Saved/SaveGames/AshFigur.sav`) |
| 13 | Hauptmenü → Zurück | Fenster schließen | Siegelbild und Liste wieder da |
| 14 | Koop (2 Fenster oder Freund) | Gast wählt eine andere Figur und tritt bei | Host sieht die Gast-Figur, Gast sieht die Host-Figur; Spätbeitritt ebenso |
| 15 | Welt laden | Spielstand laden | Figur aus der Figur-Datei (nicht aus dem Spielstand) |
| 16 | Fenster | Hautton „Dunkel“ und „Braun“ | Farbton prüfen: zu rötlich? Werte in `Tools/ash_tables/ash_figur_farben.csv` (p1 Rot, p2 Helligkeit) nachstellen, dann `apply_figur.py` |
| 17 | Fenster | Zeile Narbe: Braue, Wange, Lippe | Je eine feine rötliche Linie an der Stelle; „Keine“ = glatt |
| 18 | Fenster | Zeile Tätowierung (neu 27.10.): Stirnknoten, Krallen, Halsknoten, Rabenschwinge, Runenkreis, Spirale, Kinnrunen | Wie echte Tinte (leicht ungleichmäßig), sitzt an Stirn, Wange, rund um den Hals, am linken Auge, rechter Schläfe, linker Wange, Kinn; mit Bart und Haar kombinierbar |
| 19 | Fenster | Zeile Sommersprossen: Leicht, Stark | Punkte auf Wangen und Nase, Stark deutlich dichter, nicht fleckig |
| 20 | Fenster | Zeile Alter: Mittel, Reif, Alt | Haar graut erst bei Reif an, Alt weiß; Haut bei Alt blasser und matter, nicht leichenhaft |
| 21 | Fenster | Zeile Schmutz: Leicht, Stark | Dunkle Flecken an Stirn, Wangen, Hals und am Körper (Brust, Arme), Stark deutlich |
| 22 | Fenster → Ins Tal, Koop | Auflagen gewählt, Spiel starten; Gast tritt bei | Narben, Tätowierung, Sommersprossen, Alter und Schmutz im Tal wie im Fenster, auch beim Gast (braucht das Server-Ereignis ServerSetzeFigur) |
| 23 | Fenster „Deine Figur“ (27.10. repariert) | Mit gedrückter linker Maustaste rechts im Bild (neben der Figur, nicht über dem Kasten) nach links und rechts ziehen | Figur dreht sich mit der Maus (ein halber Bildschirm ≈ eine ganze Drehung), Knöpfe ‹ DREHEN › gehen weiter; Ziehen über dem Kasten links dreht nicht |
| 24 | Fenster „Deine Figur“, Zeile NAME | Namen eintippen (z. B. Ragnar), Ins Tal; danach Pausemenü öffnen | Feld zeigt beim nächsten Öffnen den Namen; Gruppe im Pausemenü zeigt „Ragnar · Host“ statt des Steam-Namens; leeres Feld = Steam-Name (steht als Hinweis im Feld) |
| 25 | Fenster „Deine Figur“, Kulisse | Fenster öffnen, Figur drehen, Gesicht/Ganz | Waldlichtung in der Dämmerung: Waldweg, Laub, Farne, Eichen, Stamm, Felsen, Lagerfeuer vorn rechts mit warmem Schein, blauer Nebel; Figur nicht überstrahlt, Gesicht und Körper gleicher Hautton |
| 26 | Fenster, Zeile Tätowierung | Armbänder, Runenärmel, Krieger durchschalten, ganze Figur | Zopfbänder um beide Oberarme und Handgelenke; Runenreihe den Unterarm entlang; Krieger = Stirnknoten + Armbänder; „Keine“ = Arme frei |
| 27 | Fenster | Tätowierung, Alter, Schmutz umschalten | Kamera bleibt, wo sie ist (kein Sprung aufs Gesicht); Haar/Bart/Augen zoomen weiter aufs Gesicht |
| 28 | Fenster | Schmutz Stark, ganze Figur und Gesicht | Hals genauso fleckig wie Gesicht und Brust, keine saubere Kante am Hals |
| 29 | Fenster und Editor | Fenster öffnen; im Editor L_AshMainMenu ansehen | Figur nicht überstrahlt (Belichtung 27.10. dunkler); im Editor steht kein Platzhalter „Jess“ mehr |
| 30 | Fenster, Reiter ZEICHEN | Tätowierung 1, 2 und 3 je ein Motiv wählen, jede FARBE darunter umschalten (Schwarz, Rötel, Waid, Ocker, Moos …) | Drei Tattoos gleichzeitig sichtbar, jedes in seiner eigenen Naturfarbe; Körper-Motive (Ärmel, Brust-Rabe, Weltenbaum am Rücken, Rippen, Runenlinien ganz) sitzen sauber |
| 31 | Fenster | Reiter KÖRPER, HAAR, ZEICHEN anklicken | Jeder Reiter zeigt nur seine Zeilen, der gewählte Reiter ist golden; bei HAAR Kamera aufs Gesicht, sonst ganze Figur; Name, Knöpfe, Zurück und Ins Tal immer sichtbar |
| 32 | Fenster, Zufall | Mehrmals ZUFALL | Tattoo 2 und 3 nur ab und zu (etwa jedes vierte Mal) |

Bekannt und offen: Frau kommt als eigener Abend; Narben/Tätowierungen/Sommersprossen/Alter/Schmutz = Teil 2;
Köpfe K2–K4 erst nach der Gesichtswahl im Creator.
