# ASH – Konzeptstand V1 / Übergabedokument für Claude

## Zweck dieses Dokuments

Dieses Dokument fasst den aktuellen gemeinsam erarbeiteten Konzeptstand von **ASH** zusammen.

**Deine Aufgabe als Claude im vorhandenen ASH-/Unreal-Projekt:**

1. Lies zuerst den **Ist-Zustand des vorhandenen Projekts** vollständig genug, um zu verstehen, was bereits umgesetzt, vorbereitet, verworfen oder technisch vorgesehen ist.
2. Vergleiche den Ist-Zustand **systematisch mit diesem Soll-Konzept**.
3. Markiere für jeden relevanten Bereich:
   - bereits vorhanden / nutzbar,
   - teilweise vorhanden,
   - fehlt,
   - widerspricht dem neuen Konzept,
   - technisch riskant,
   - für einen Solo-Entwickler zu groß bzw. sollte vereinfacht werden.
4. **Nichts blind neu bauen**, wenn im Projekt bereits ein brauchbares System existiert.
5. Zeige, welche vorhandenen Systeme, Blueprints, C++-Klassen, Plugins, Marketplace-Assets, Datenstrukturen oder Frameworks wiederverwendet werden können.
6. Identifiziere Widersprüche zwischen bestehendem Projekt und diesem Konzept und schlage jeweils eine konkrete Entscheidung vor.
7. Erstelle danach eine realistische Umsetzungsstrategie für **Unreal Engine 5**, zugeschnitten auf:
   - Solo-Entwicklung,
   - starke Nutzung von KI,
   - Marketplace-Assets,
   - Plugins,
   - fertige Systeme,
   - PC zuerst,
   - mögliche Konsolenfassung später.
8. Noch **keinen großflächigen Umbau** durchführen, bevor Bestandsaufnahme und Zielarchitektur klar sind.
9. Am Ende eine priorisierte Roadmap erstellen:
   - **P0 – Vertical Slice / unverzichtbare Kernsysteme**
   - **P1 – Hauptspiel**
   - **P2 – Ausbau / Nice-to-have**
10. Zusätzlich klar benennen, welche Features für Version 1 zu groß oder riskant sind und zunächst vereinfacht, simuliert oder verschoben werden sollten.
11. Offene Punkte aus diesem Dokument nicht eigenmächtig als entschieden behandeln. Sie separat auflisten.

---

# 1. Spielvision

**ASH** ist ein großes, düsteres mittelalterliches Fantasy-Spiel mit starkem Sandbox- und Survival-Anteil.

Kernmischung:

- Survival
- Open World
- klassisches RPG
- Erkundung
- Basebuilding
- Sandbox

Das Spiel soll kein reines Action-RPG und kein reines Soulslike sein. Der Kampf übernimmt Soulslike-Elemente, aber das Gesamtspiel besteht ebenso stark aus Überleben, Reisen, Erkunden, Crafting, Siedlungsbau, Quests, Lore und Weltveränderung.

## Zielgefühl

Die Welt soll:

- rau und glaubwürdig,
- gefährlich,
- gleichzeitig episch und märchenhaft sein,
- ruhige, schöne, teilweise idyllische Orte als Kontrast zu den dunklen Gebieten besitzen.

Magie ist selten und geheimnisvoll.

Die Welt soll groß wirken und echte Wildnis enthalten, nicht nur dicht an dicht gesetzte Points of Interest.

---

# 2. Plattform, Engine und Entwicklungsrahmen

- **Engine:** Unreal Engine 5
- **Hauptplattform:** PC
- Konsolen später grundsätzlich denkbar
- Solo vollständig spielbar
- Koop wird technisch von Anfang an mitgedacht
- Entwicklung zunächst als Solo-Projekt
- starke Unterstützung durch KI, Marketplace-Assets, Plugins und fertige Systeme
- Zielumfang Hauptstory: ungefähr **40–70 Stunden**
- darüber hinaus deutlich mehr Sandbox-Spielzeit

---

# 3. Perspektive und Koop

## Perspektive

Freier Wechsel zwischen:

- First Person
- Third Person

## Koop

- vollständig solo spielbar
- Koop als echte Option mitdenken
- gemeinsame persistente Welt für die Gruppe
- jeder Spieler besitzt:
  - eigenen Charakter
  - eigenes Inventar
  - eigene Skills
- gemeinsam:
  - Weltzustand
  - Story
  - Siedlungen
  - Ordensfortschritt
- maximale Spielerzahl ist noch offen
- Koop-Skalierung:
  - Gegner erhalten mehr Lebenspunkte
  - Ressourcen und Loot werden an Gruppengröße angepasst
- wichtige Questgegenstände gelten für die Gruppe
- Beute kann frei getauscht werden
- wichtige Storyentscheidungen benötigen Zustimmung aller Spieler
- jeder Spieler darf in der gemeinsamen Welt bauen und umbauen
- zum Überspringen der Zeit müssen alle Spieler schlafen

---

# 4. Welt

## Grundsetting

Mittelalterliche Fantasy + Dark Fantasy.

Es gibt:

- einige große Königreiche/Reiche
- mehrere kleinere Fraktionen, Stadtstaaten, Orden und regionale Machtgruppen
- große Teile der Welt bestehen aus kaum kontrollierter Wildnis

Politisch gibt es:

- Grenzkonflikte
- Machtkämpfe
- wechselnde Bündnisse
- Intrigen
- kleinere Kriege

Politik ist vorhanden, bleibt für den Spieler aber überwiegend Hintergrund.

## Gesellschaft

Soziale Unterschiede sind klar sichtbar:

- Adel
- Händler
- Handwerker
- Bauern
- Tagelöhner
- arme Bevölkerung

## Völker

Es sollen viele klassische und eigene Fantasyvölker existieren, unter anderem:

- Menschen
- Elfen
- Zwerge
- Orks
- Halblinge
- Goblins
- Riesen
- Tiermenschen
- Untote
- drachen-/reptilienartige Wesen
- weitere eigene Völker möglich

Nicht alle sind spielbar.

Spielbar:

- Menschen
- einige ausgewählte weitere Völker

Jedes spielbare Volk soll echte Vor- und Nachteile besitzen.

Die Volkswahl beeinflusst:

- Optik
- Startwerte bzw. Eigenschaften
- Fähigkeiten und Schwächen
- Reaktionen von NPCs und Fraktionen
- Hintergrunddetails
- einzelne Quests

Der gemeinsame Hauptstart bleibt grundsätzlich gleich.

Nichtmenschliche Völker leben teils in eigenen Gebieten, teils als Minderheiten in anderen Reichen.

Zwischen den Völkern herrscht überwiegend Frieden, aber alte Vorurteile und Misstrauen existieren.

---

# 5. Regionen und Open World

Die Welt soll sehr groß wirken.

Vorgesehen sind unter anderem:

- dichte Wälder
- Berge und Hochland
- Sümpfe
- Küsten
- Inseln
- große Ebenen und Felder
- verschneite Regionen
- trockene Ödlande
- Ruinen alter Zivilisationen
- Höhlensysteme / Unterwelt
- große Städte
- Burgen
- kleine Dörfer
- abgelegene Höfe

Alles soll geografisch glaubwürdig verteilt sein.

## Weltaufbau

- handgebaute Kernregionen, Städte, Ruinen und wichtige Story-Orte
- prozedural unterstützte/erzeugte Wildnisbereiche
- die Welt selbst bleibt bei einem neuen Spiel gleich
- keine jedes Mal neu generierte Welt

## Wildnis

- hohe Gefahr
- Gefahr hängt ab von:
  - Region
  - Tageszeit
  - Wetter
  - Jahreszeit
  - Gegnern
  - Vorbereitung
- manche Gegner und Gebiete sollen anfangs schlicht zu gefährlich sein
- kein vollständiges Level-Scaling der Welt

---

# 6. Jahreszeiten, Wetter und Tag/Nacht

## Jahreszeiten

Echter Wechsel zwischen:

- Frühling
- Sommer
- Herbst
- Winter

Jahreszeiten beeinflussen stark:

- Nahrung
- Landwirtschaft
- Ressourcen
- Reisen
- Temperaturen
- Krankheiten
- Tierwelt

Winter kann eine echte Überlebensphase werden.

## Wetter

Beeinflusst:

- Temperatur
- Sicht
- Reisen
- Jagd
- Feuer

Möglich sind extreme Wetterlagen wie:

- Sturm
- Schneesturm
- starke Hitze

## Tag/Nacht

Echter Zyklus.

Nachts:

- höhere Gefahr
- andere Kreaturen
- andere NPC-Routinen
- schlechtere Sicht
- andere Temperaturen
- erhöhtes Reiserisiko

---

# 7. Survival

Survival ist ein Kernsystem und darf nicht nur kosmetisch sein.

Vorgesehen:

- Hunger
- Durst
- Kälte
- Hitze
- Wetter
- Schlaf
- Erschöpfung
- Verletzungen
- Blutungen/Krankheiten grundsätzlich als Themen
- Nahrung kann verderben
- Vorratshaltung
- Inventargewicht
- Volumen
- Ausrüstungsverschleiß
- Feuer/Wärme
- Schutzplätze
- Reisevorbereitung
- Jagd
- Angeln
- Sammeln

## Nahrung

- verschiedene Lebensmittel
- feste Kochrezepte
- Ernährung kann Gesundheit, Ausdauer oder andere Werte beeinflussen
- keine freie Rezeptsimulation

## Schlaf

- Schlafdauer frei wählbar
- längerer Schlaf = stärkere Erholung
- Zeit vergeht
- Hunger/Durst verändern sich
- Qualität des Schlafplatzes beeinflusst Regeneration
- bessere Betten können kleine Komfortboni geben

Camping ist **noch offen**.

---

# 8. Verletzung und Heilung

## Verletzungen

- einzelne Körperbereiche können verletzt werden
- das System soll nicht unnötig überkompliziert werden

## Heilung

Überwiegend glaubwürdig durch:

- Verbände
- Kräuter
- Salben
- Schienen
- Ruhe
- gezielte Behandlung

Schwere Verletzungen benötigen Zeit.

Magische Heilung existiert, ist aber selten.

Heilkunde-Skill beeinflusst:

- Erfolg
- Dauer
- Qualität der Behandlung

Krankheiten können spezielle Heilmittel oder längere Erholung benötigen.

---

# 9. Inventar und Ausrüstung

## Inventar

- Gewicht
- Volumen
- verschiedene Behälter:
  - Rucksäcke
  - Taschen
  - Köcher
  - Satteltaschen

## Sichtbare Ausrüstung

Waffen, Rucksack, Köcher und wichtige Werkzeuge sollen möglichst glaubwürdig sichtbar sein, ohne den Charakter optisch zu überladen.

## Rüstung

- klassische Slots
- mehrere Kleidungsschichten möglich
- Material
- Zustand
- Trefferzone
- Gewicht
- Schutz
- Beweglichkeit
- einzelne Rüstungsteile können unterschiedlich beschädigt werden
- beschädigte Rüstung schützt schlechter

## Kleidung

Normale Kleidung beeinflusst vor allem:

- Kälteschutz
- Hitzeschutz

---

# 10. Kampf

Kampf soll:

- langsam
- schwer
- taktisch
- fordernd
- fair
- relativ tödlich

sein.

Soulslike-Elemente:

- Ausweichen
- Parieren
- Ausdauer
- präzises Timing

Wenige gute Treffer können einen Kampf entscheiden.

## Waffen

Breites Arsenal:

- Schwerter
- Äxte
- Streitkolben
- Speere
- Stangenwaffen
- Bögen
- Armbrüste
- Schilde
- Dolche
- leichte Waffen
- Zweihandwaffen
- improvisierte Waffen/Werkzeuge

## Bosskämpfe

- selten
- besonders inszeniert
- mehrere Phasen
- Vorbereitung soll helfen
- Schwächen können vorab erforscht werden
- Wissen aus Büchern/Chroniken ist spielerisch relevant

---

# 11. Progression

Keine festen Klassen.

Kein klassisches Gesamtlevel.

Fortschritt über:

- einzelne Fähigkeiten
- Nutzung
- Training
- Bücher
- Lehrer
- Quests
- Ausrüstung
- Wissen

Bereiche wie z. B.:

- Schwertkampf
- Bogenschießen
- Überleben
- Schmieden
- Heilkunde
- Schleichen
- Handwerk

### Wichtige offene Konsistenzfrage

Früher wurde zusätzlich „Skillpunkte durch Levelaufstieg“ ausgewählt, später aber bewusst **kein Gesamtlevel** festgelegt.

Bitte bei der Ist-/Soll-Analyse prüfen und ein konsistentes Modell vorschlagen, ohne ein klassisches Charakterlevel einzuführen.

---

# 12. Loot und Item-Philosophie

Kein Loot-Shooter-System.

Wichtig sind:

- Material
- Zustand
- Qualität
- Handwerkskunst

Besondere Waffen und Rüstungen dürfen eine eigene Geschichte besitzen.

Normale Gegner tragen nur Dinge, die glaubwürdig bei ihnen zu finden sind.

Kreaturen liefern:

- Körperteile
- Materialien
- Zutaten

Besondere Gegner können einzigartige Gegenstände besitzen.

---

# 13. Verschleiß und Herstellung

## Waffen

- verlieren Haltbarkeit
- Verschleiß hängt von Material und Einsatz ab
- können bei sehr schlechtem Zustand zerbrechen
- Reparatur benötigt Werkzeuge + Materialien
- Waffen werden nicht nachträglich „hochgelevelt“
- bessere Waffen entstehen durch bessere Herstellung oder Funde
- Waffenqualität hängt vor allem ab von:
  - Material
  - Können des Schmieds

Der Spieler kann selbst zu einem sehr guten Schmied werden.

Schmieden erfolgt über ein einfaches Menü, kein Minispiel.

## Rüstung

Herstellung:

- Menü
- Materialien
- je nach Rüstung unterschiedliche Werkbänke
- Qualität abhängig von Material + Handwerksskill

---

# 14. Crafting und Berufe

Crafting soll tief sein, aber keine Hardcore-Handwerkssimulation.

Wichtige Bereiche:

- Schmieden
- Holzverarbeitung
- Lederverarbeitung
- Kochen
- Alchemie
- Bogenbau
- Schneidern
- Bauhandwerk
- Landwirtschaft
- Fallenbau
- Heilkunde

## Alchemie

Feste Rezepte.

Neue Rezepte über:

- Bücher
- Quests
- Funde
- Entdeckungen

Produkte:

- Heiltränke
- Gegengifte
- Ausdauer-/Stärkungstränke
- Waffengifte
- Salben
- Öle
- Mittel gegen Kälte
- Mittel gegen Hitze
- Mittel gegen Krankheiten
- seltene magische Elixiere

---

# 15. Sammeln, Jagd und Ökologie

## Jagd

- Spurenlesen
- Windrichtung
- Geräusche
- Tierverhalten
- Reviere
- Tagesrhythmen
- Tiere müssen anschließend zerlegt und verwertet werden
- Zerlegen manuell mit Werkzeug, aber einfach gehalten

## Tierwelt

Glaubwürdig, aber keine vollständige Ökosimulation.

- Rudel
- Fluchtverhalten
- Jagd
- Tagesrhythmen
- begrenzte Nahrungsketten-Simulation

## Angeln

- verschiedene Köder
- unterschiedliche Fischarten
- abhängig von Region
- Jahreszeit
- Tageszeit
- Nutzung als Nahrung/Zutat

## Kräuter/Pflanzen

- regional unterschiedlich
- jahreszeitabhängig
- teils abhängig von Wetter/Tageszeit
- seltene Pflanzen für:
  - Alchemie
  - Heilung
  - Quests

## Bergbau

- passende Werkzeuge
- verschiedene Erze nach Region/Tiefe
- seltene Erze in gefährlichen Gebieten
- Werkzeugverschleiß

## Holz

- Baumarten liefern unterschiedliche Hölzer
- unterschiedliche Eignung für:
  - Bau
  - Bögen
  - Möbel
  - Werkzeuge
- Wälder wachsen langsam nach
- Übernutzung wirkt sich hauptsächlich optisch und über längere Regenerationszeiten aus

---

# 16. Landwirtschaft und Tierhaltung

## Landwirtschaft

- echte Jahreszeiten
- unterschiedliche Wachstumszeiten
- Bodenqualität
- Bewässerung
- Wetter

## Tierhaltung

Vorgesehen:

- füttern
- versorgen
- Produkte erhalten
- Krankheit
- Tod
- passende Ställe
- Weiden
- Schutz
- Arbeit/Tiertransport

Nicht vorgesehen:

- komplexes Zuchtsystem mit individuellen Genetik-/Eigenschaftswerten

---

# 17. Basebuilding und Siedlung

Basebuilding ist ein zentraler Bestandteil.

## Bau

- grundsätzlich freie Platzierung
- Hauptbasis frei wählbar
- Kombination aus:
  - freien Bauteilen
  - fertigen Gebäudevorlagen
- Gebäude können erweitert und umgebaut werden
- Bewohner helfen beim Bau, wenn Material vorhanden ist

## Siedlungsentwicklung

Die Basis kann sich bis zu einer richtigen Siedlung entwickeln.

Siedlung soll aktiv verwaltet werden:

- Bewohner
- Nahrung
- Berufe
- Ressourcen
- Sicherheit
- Versorgung

Die Wirtschaft selbst soll **bewusst eher einfach bleiben**.

Keine unnötig komplizierte Produktionsketten-Simulation.

## Bewohner

Neue Bewohner hauptsächlich durch:

- Rettungsaktionen
- Quests

Jeder Bewohner besitzt:

- Name
- Persönlichkeit
- kleine Hintergrundgeschichte

Ob Bewohner dauerhaft sterben können, ist noch offen.

## Verteidigung

- Mauern
- Tore
- Türme
- Fallen
- Bewohner können als Wachen ausgebildet/ausgerüstet werden
- Lage und Gelände beeinflussen Verteidigung

---

# 18. Bauen außerhalb der Siedlung

- Bauen geht nur im Bereich einer eigenen **Flagge/Fahne** (Landanspruch; ersetzt das Claim-Totem aus ESRPG; Entscheidung 30.09.2026)
- Gelände und Besitzrechte setzen Grenzen
- in der Wildnis darf die Flagge frei gesetzt werden
- Ausnahme: **Schlafrolle und Lagerfeuer** gehen überall, auch ohne Flagge
- bewohnte/kontrollierte Gebiete benötigen Erlaubnis oder Besitzrecht

In Städten/Dörfern können Häuser und Grundstücke gekauft werden.

Gekaufte Häuser dienen als:

- Schlafplatz
- Lager
- kleine Handwerksbasis
- dekorierbarer Außenstützpunkt

Möbel:

- frei platzierbar
- sammelbar
- herstellbar
- besondere Trophäen/Funde ausstellbar

---

# 19. Reisen

Fortbewegung:

- zu Fuß
- Reittiere
- Karren/Wagen
- Boote

## Reittiere

- mehrere Arten nach Volk/Region
- benötigen Futter
- Pflege
- Ruhe
- tragen Gepäck
- können verletzt werden oder sterben
- Unterschiede vor allem bei:
  - Geschwindigkeit
  - Ausdauer
  - Traglast
- erhalten über:
  - Quests
  - besondere Ereignisse

## Karren/Wagen

- große Material- und Warentransporte
- selbst baubar/verbesserbar
- Zugtiere nötig
- können beschädigt werden
- können im Gelände stecken bleiben

## Boote

- wichtig für Inseln und abgelegene Gebiete
- selbst baubar
- verbesserbar
- reparierbar

## Schwimmen/Tauchen

- normales Schwimmen
- begrenztes Tauchen
- Unterwassererkundung
- Höhlen
- Ruinen
- Ressourcen

## Klettern

Relativ frei, ähnlich modernen Open-World-Spielen.

---

# 20. Schnellreise und Navigation

## Schnellreise

Eingeschränkt.

Nur:

- bekannte Orte
- sichere Orte
- glaubwürdige Systeme wie:
  - Kutschen
  - Schiffe
  - vergleichbare Reisepunkte

Kein freies Teleportieren überallhin.

## Karte

- wird durch Erkunden aufgedeckt
- Karten können bei Händlern/Kartografen gekauft werden
- Kartenfragmente können gefunden werden
- Questziele eher ungefähr markiert
- Orientierung über:
  - Landmarken
  - Wegweiser
  - Beschreibungen

## Questlog

- Hauptquests
- Nebenquests
- Siedlung
- Orden
- Erkundung
- Fraktionen
- gefundene Hinweise werden gespeichert
- eigene Notizen/Marker möglich

---

# 21. Tod und Speichern

## Tod

- Respawn an sicherem Punkt
- ein Teil von Ausrüstung/Ressourcen bleibt am Todesort
- kann wiedergeholt werden

## Speichern

- Autosave
- manuelles Speichern nur an sicheren Orten wie:
  - Bett
  - Lager
  - Siedlung

## Schwierigkeitsgrade

Mehrere klassische Stufen wie:

- Leicht
- Normal
- Schwer

Permadeath nur als optionaler Hardcore-Modus.

---

# 22. Schleichen, Diebstahl und Recht

## Schleichen

Berücksichtigt:

- Licht
- Schatten
- Geräusche
- Untergrund
- Kleidung/Ausrüstung
- Gegner bemerken:
  - offene Türen
  - Spuren
  - verschwundene Wachen

## Diebstahl

- Taschendiebstahl
- Behälter
- Einbrechen
- Schlösser knacken
- NPCs reagieren auf verschwundene Gegenstände
- gestohlene Ware kann erkannt werden
- Wachen/Ruf reagieren

## Rechtssystem

- Kopfgeld
- Zeugen müssen Taten sehen/melden
- unterschiedliche Gesetze nach Region
- Gefängnis
- Geldstrafen
- Beschlagnahmung
- schwere Verbrechen können Jagd durch Fraktionen auslösen

---

# 23. Dialoge, Ruf und Quests

## Quests

Mischung aus:

- klassischen Questgebern
- klaren Zielen
- organischen Aufgaben durch:
  - Gespräche
  - Gerüchte
  - Entdeckungen
- mehrere Lösungswege

## Dialoge

- klassische Antwortoptionen
- Skills/Werte können zusätzliche Optionen öffnen
- Ruf/Beziehungen beeinflussen Reaktionen
- Lügen
- Einschüchtern
- Überreden
- wichtige Entscheidungen direkt im Dialog

## Beziehungen

Einfaches Ruf-/Sympathiesystem.

Verändert sich durch:

- Taten
- Dialoge

Begleiter:

- normalerweise allein unterwegs
- zeitweise Begleiter für bestimmte Quests

---

# 24. Story-Grundlage

## Alte Bedrohung

In der Welt kehren uralte Wesen zurück.

Sie sind unterschiedlich:

- manche bestialisch
- manche intelligent
- manche organisiert

Die meisten Menschen glauben den ersten Berichten nicht und halten sie für Legenden oder Übertreibungen.

## Das eigentliche Wesen

Hinter den Kreaturen steht:

- ein einzelnes uraltes Wesen
- aus einer anderen Ebene/Welt

Es will:

- in die Welt zurückkehren
- sie beherrschen
- Mana/Lebenskraft verschlingen

Seine wahre Natur und sein vollständiges Ziel bleiben lange unklar.

Verschlungenes Mana:

- stärkt das Wesen
- erlaubt ihm, mehr Kreaturen in die Welt zu schicken

Wird es geschwächt/versiegelt:

- verlieren viele Kreaturen ihre Verbindung
- werden unkontrollierbar

## Der machtbesessene Zauberer

Ein weiterer Gegenspieler ist ein Zauberer, der große Macht, Unsterblichkeit und die Kontrolle über alles anstrebt. Er ist eine eigene Figur und nicht der später verräterische Archivar des Ordens.

Er hat bereits sehr viel Magie gewirkt. Der dadurch verursachte hohe Manaentzug beschleunigt den bestehenden Verfall der Siegel und erklärt mit, warum sich die Lage gerade jetzt verschärft.

Er weiß, dass sein hoher Magieverbrauch die Siegel schwächt, und nimmt diese Folgen bewusst in Kauf. Er glaubt, so mächtig werden zu können, dass er sogar das uralte Wesen unterwerfen kann. Seine angestrebte Rolle gegenüber dem Wesen ist die des Beherrschers.

Er hat Teile des ursprünglichen Wissens über die Erschaffung der Siegel entdeckt. Dass die alten Hüter das Wesen binden konnten, ist für ihn der Ausgangspunkt: Er will ihre Technik so verändern, dass sie dessen Macht auf ihn überträgt. Seine Experimente untersuchen die dauerhafte Speicherung von Mana, die Erhaltung eines alternden Körpers und die Bindung fremder Kräfte.

Er versteht die Technik zunehmend, unterschätzt aber den eigenen Willen des Wesens. Er behandelt es wie eine gewaltige Energiequelle, die er mit ausreichend Wissen kontrollieren kann. Sein Können, sein Ehrgeiz und bewusst überschrittene Grenzen machen ihn gefährlich. Für seine angestrebte Unsterblichkeit nimmt er den Raub fremder Lebenskraft in Kauf (siehe Abschnitt 32).

Er arbeitet mit dem späteren Archivar des neuen Ordens zusammen: Der Zauberer übernimmt die praktische Magie und Experimente, der Archivar erschließt Aufzeichnungen und rekonstruiert Rituale (siehe Abschnitt 40).

## Öffentliche Rolle des Zauberers

Nach außen ist er ein wohlhabender Gutsherr und Förderer der Region. Er finanziert Werkstätten, unterstützt Handelswege und beschäftigt viele Menschen. Seltene Materialien für seine Experimente lässt er über gewöhnliche Aufträge beschaffen. Sein Ansehen schützt ihn vor Nachfragen.

Seine Hilfe ist nicht ausschließlich Tarnung: Er will eine wohlhabende, geordnete Region, allerdings unter seiner Kontrolle. Menschen haben nachvollziehbare Gründe, ihn zu schätzen und später zu verteidigen, weil sie ihm tatsächlich etwas verdanken. Nicht jede seiner guten Taten gehört zu einem geheimen Plan.

Dass er ein mächtiger Zauberer ist und besondere Experimente durchführt, bleibt zunächst geheim. Die konkreten Experimente sowie Zeitpunkt und Art ihrer Entdeckung sind noch offen. Ebenfalls offen bleiben Zeitpunkt und Umfang des persönlichen Kontakts zwischen ihm und dem Spieler.

Noch offen sind die genauen Schritte seines Plans, mögliche Kontakte zum uralten Wesen und seine Rolle im Handlungsverlauf. Eine Zusammenarbeit mit dem Wesen ist nicht festgelegt. Sein Glaube an die eigene künftige Überlegenheit ist keine Bestätigung, dass sein Plan tatsächlich funktionieren kann.

---

# 25. Kreaturenhierarchie

Alle Kreaturen:

- spüren den Einfluss des uralten Wesens
- besitzen trotzdem eigenen Willen

Es existiert eine Hierarchie.

## Generäle

- wenige einzigartige Generäle
- einige kämpften bereits im ersten Krieg
- eigene Persönlichkeit
- eigene Erinnerungen
- können sprechen
- können mit heutigen Völkern verhandeln
- manche loyal
- manche zweifeln
- manche verfolgen eigene Ziele

Im Spiel:

- vor allem große Bossgegner
- vorher über:
  - Spuren
  - Gerüchte
  - zerstörte Orte
  - Auswirkungen auf die Welt
  aufgebaut

---

# 26. Alte Zivilisation

Eine frühere Zivilisation war besonders eng mit Magie verbunden.

Sie kämpfte gegen das uralte Wesen.

Ein kleiner Kreis mächtiger Magier/Hüter opferte sich und erschuf **mehrere Siegel an verschiedenen Orten der Welt**.

Die übrige Zivilisation:

- überlebte zunächst
- zerstreute sich
- verlor ihre gemeinsame Identität
- ging über Generationen in anderen Völkern auf

Heute ist diese Zivilisation:

- fast vergessen
- teilweise nur Mythos
- über Ruinen und wenige Gelehrte bekannt

Die genaue Zahl der großen Siegel ist noch offen.

## Bekannte Überreste und verborgene Siegelanlagen

Viele Überreste wurden längst entdeckt, untersucht, geplündert oder als Baumaterial genutzt. Manche heutigen Siedlungen stehen auf alten Fundamenten. Verloren ging vor allem das Wissen über ihre ursprüngliche Funktion und ihren Zusammenhang mit den Siegeln. Gelehrte kennen Teile der Geschichte, sind sich aber über die Grenze zwischen Überlieferung und historischen Ereignissen uneinig.

Die eigentlichen Siegelanlagen wurden von den Hütern bewusst verborgen und ihre Zugänge gesichert, um versehentliche Beschädigung und gezielte Angriffe zu verhindern. Unter einer bekannten Ruine können deshalb unbekannte Kammern liegen. Der alte Orden bewahrte Karten und Zugangswissen; mit seinem Zerfall gingen diese verloren oder wurden verstreut.

Weitere Orte sind durch verschüttete Täler, eingestürzte Bergpässe, Überflutung oder gefährliche Wildnis schwer erreichbar. Es gab frühere Besucher und Expeditionen, aber keine vollständige, verlässliche Erfassung aller Anlagen. Einzelne verborgene Regionen sind möglich; eine allgemeine unsichtbare Weltgrenze ist nicht vorgesehen.

## Warum jetzt neue Entdeckungen möglich werden

Die Siegel werden durch schleichenden Verfall schwächer. Über Generationen ging ihre Pflege verloren: Quellen versandeten, schützende Haine wurden gerodet und einzelne Anlagen beschädigt. Lange konnten die übrigen Siegel Schwächen im Verbund ausgleichen. Der hohe Magieverbrauch des machtbesessenen Zauberers entzieht der Welt zusätzlich Mana und beschleunigt diesen Verfall gerade jetzt. Inzwischen sind erste Schwachstellen groß genug, dass Kreaturen hindurchgelangen und weiteren Schaden anrichten. Vernachlässigung und zusätzlicher Manaentzug wirken zusammen; ein einzelnes auslösendes Ereignis ist dafür nicht nötig.

Die nachlassende Wirkung der Siegel verändert manche Orte und macht bisher verborgene Zusammenhänge erkennbar. Mögliche Erscheinungen sind erwachende alte Mechanismen, durch Kreaturen freigelegte Zugänge oder ungewöhnliche Phänomene an bisher unscheinbaren Orten. Welche davon konkret auftreten, wird pro Ort festgelegt.

Der Auftraggeber hat bereits über Jahre verstreute Hinweise zusammengetragen. Der Spieler setzt diese Suche fort und ist nicht der erste Mensch, der die Ruinen entdeckt. Seine Nachfahrenbegabung hilft beim Wahrnehmen von Mana und beim Verstehen der Zusammenhänge. Wichtige Orte bleiben auch über Wissen, Werkzeuge oder alternative Wege ohne aktive Zaubernutzung zugänglich.

---

# 27. Mana und Magie – zentrale Lore

## Was ist Mana?

Mana ist die **Lebenskraft der Welt selbst**.

Alles Lebende trägt dazu bei.

Nach dem Tod fließt Lebensenergie grundsätzlich wieder in den Kreislauf zurück.

## Magie

Magie wird nicht aus einer persönlichen Manareserve erzeugt.

Magier **weben Magie aus dem Mana der Welt**.

Dieser Entzug schwächt indirekt die uralten Siegel, weil auch die Siegel Mana benötigen.

Eine gesunde Region verkraftet normale Magienutzung durch Regeneration. Gefährlich werden dauerhafte Überlastung, beschädigte Landschaften und besonders große Entnahmen. Der machtbesessene Zauberer überschreitet diese Grenzen wissentlich.

Das ist ein zentraler Konflikt der Welt.

## Mana-Regeneration

- regeneriert langsam
- regional unterschiedlich
- natürliche Manaquellen existieren
- Pflanzen, Tiere und anderes Leben tragen zur Regeneration bei
- Siegel ziehen ebenfalls Mana

Übermäßiger Entzug kann Gebiete schädigen.

Anzeichen:

- Pflanzen verdorren oder wachsen unnatürlich
- Tiere verschwinden/verhalten sich anders
- Wetter/Temperatur verändern sich
- Magie wird instabil
- mehr Kreaturen erscheinen
- Mana-Adern werden sichtbar schwächer

In völlig toten Gebieten:

- kaum Eigenregeneration
- Mana kann langsam aus Nachbarregionen nachströmen
- neues Leben ist wichtig für Erholung

---

# 28. Nachfahren und Magiebegabung

Nur Nachfahren der alten Zivilisation können Mana weben.

Die Abstammung kann in allen möglichen heutigen Völkern vorkommen.

## Vererbung

- nicht jeder Nachfahre erbt aktive Begabung
- Begabung kann Generationen überspringen
- später wieder auftreten

Nachfahren sind insgesamt nicht extrem selten.

Viele wissen nur nichts von ihrer Herkunft.

Magiebegabung ist unter Nachfahren relativ häufig, wird aber oft nie entdeckt.

Warum?

- starker Auslöser nötig
- ohne Ausbildung bleibt sie unbemerkt
- erste Anzeichen werden als Zufall/Krankheit/Aberglaube gedeutet
- manche Fähigkeiten zeigen sich erst nahe Manaquellen/Siegeln

---

# 29. Fähigkeiten der Nachfahren

Nachfahren können grundsätzlich:

- Siegel wahrnehmen/spüren
- alte Symbole/Mechanismen besser verstehen
- beschädigte Siegel stabilisieren/reparieren
- alte Artefakte aktivieren
- die uralte Macht erneut einschließen
- Siegel bewusst zerstören

Kreaturen können vor allem erwachte Begabung und aktive Magienutzung wahrnehmen. Sie erkennen nicht automatisch jeden unerkannten Nachfahren in ihrer Umgebung.

Wiederholte Magienutzung kann dazu führen, dass intelligente Kreaturen gezielt nach dem Spieler suchen.

In der Nähe von Siegeln ist dieses Risiko höher.

---

# 30. Siegel und Verderbnis

Wenn ein Siegel vollständig bricht:

- viele alte Kreaturen können in die Welt gelangen
- Umgebung wird dauerhaft verändert/verdorben

Verderbnis zeigt sich durch:

- sterbende Pflanzen
- groteskes Wachstum
- verdorbenes Wasser
- ungewöhnliches Wetter
- Nester
- kranke/veränderte Menschen und Tiere

## Heilung verdorbener Gebiete

Teilweise möglich.

Schwere Kernverderbnis kann seltenes Wissen/Artefakte/Rituale erfordern.

Ökologische Erholung durch:

- Aufforstung
- Wiederansiedlung von Tieren
- Zerstörung von Nestern
- Reinigung der Region

Wiederbelebung soll:

- sichtbar
- dauerhaft
- langsam

sein.

Folgen:

- Pflanzen kehren zurück
- Tiere siedeln sich wieder an
- NPCs/Händler nutzen Region wieder
- Ressourcen/Wege können zurückkehren

---

# 31. Siegel-Artefakte

Jedes Siegel benötigt ein **eigenes, einzigartiges Artefakt** zur Reparatur.

Artefakte haben unterschiedliche Geschichten.

Sie können:

- in Ruinen liegen
- bei Fraktionen/Sammlern sein
- versteckt worden sein
- verloren gelten

## Schutz und Zerstörung der Artefakte

Normale Gewalt kann ein Siegel-Artefakt beschädigen, seinen magischen Kern aber nicht zerstören. Dazu ist ein Ritual nötig, das den Schutz mithilfe des Blutes eines erwachten Nachfahren aufhebt. Bloße Abstammung ohne Erwachen reicht nicht.

Das Blut allein ist kein Universalschlüssel: Die Angreifer müssen das passende Artefakt, den erforderlichen Zugang zur Anlage und das Ritualwissen zusammenbringen. Deshalb bewachen Generäle erbeutete Artefakte, während sie die weiteren Voraussetzungen beschaffen.

Die Zerstörung eines Reparaturartefakts verhindert zunächst die Reparatur des zugehörigen Siegels. Sie öffnet nicht automatisch sofort das Siegel; dessen bestehender Verfall kann weitergehen.

---

# 32. Magiesystem

Die Spielfigur startet ohne nutzbare Magie.

Anfangs stehen ihr auch kein nutzbares Mana und keine Mana-Wahrnehmung zur Verfügung. Die Einführung von Mana und seinen Regeln folgt erst im späteren Handlungsverlauf (siehe Abschnitt 39).

Sie ist aber **immer ein Nachfahre der alten Zivilisation**, unabhängig von Volk oder Beruf.

Die Abstammung ermöglicht bestimmte Interaktionen, macht sie aber nicht automatisch zu einem einzigartigen Auserwählten. Ihre Bedeutung entsteht durch Entdeckungen, Verbündete und Entscheidungen. Andere Nachfahren können grundsätzlich ebenfalls helfen; dies gilt auch für die Spieler im Koop.

Magie ist optional.

Ein kompletter Durchlauf ohne aktive Zaubernutzung soll möglich bleiben.

## Erwachen

Das Erwachen geschieht nach einer ersten Erholungsphase des geretteten Auftraggebers bei der gemeinsamen Untersuchung des beschädigten Siegels. Dieses liegt in einem zugänglichen Teil der alten Anlage. Dessen Mechanismus reagiert auf den Spieler, der erstmals Mana-Ströme wahrnimmt. Der Auftraggeber erkennt die Zeichen aus seinem eigenen Erwachen und versteht erst dadurch, dass auch der Spieler ein Nachfahre ist. Die Erkenntnis entsteht aus diesem Erlebnis, nicht aus einer Prophezeiung oder einer einzigartigen Auserwähltenrolle.

Beim Kontakt mit einem Siegel:

- Spieler sieht/spürt Mana
- Siegel reagiert sichtbar

Mana-Wahrnehmung:

- leuchtende Ströme/Adern
- besonders sichtbar an manareichen Orten

Später einsetzbar zum Finden von:

- Manaquellen
- Siegeln
- Artefakten
- ausgelaugten/verdorbenen Gebieten

## Lernen

Magie wird gelernt durch:

- Artefakte
- Ruinen der alten Zivilisation
- eigenes Training

Keine klassische Magierschule/Lehrer als Hauptsystem.

## Zauber

Feste Zauber.

Keine frei zusammengesetzten Zauber.

Schwerpunkte:

- Elementarmagie
- Heil-/Schutzmagie
- Naturmagie

## Kosten

Normale Magie:

- relativ geringer Manaentzug
- normalerweise keine direkten körperlichen Folgen

Starke Magie:

- hoher Manaentzug
- kann Kreaturen/Generäle aufmerksam machen
- verursacht starke Erschöpfung oder Verletzungen

## Gute und böse Magie

Die Unterscheidung beruht auf der Wirkungsweise, nicht allein auf dem sichtbaren Ergebnis oder der Zauberschule.

- Gute Magie nutzt frei verfügbares Mana innerhalb des natürlichen Kreislaufs. Die Umgebung kann sich davon erholen. Dazu können Heilung, Schutz, Pflanzenwachstum und gewöhnliche Elementarmagie gehören.
- Böse Magie erzwingt Macht, indem sie Lebenskraft raubt, Seelen bindet oder den Kreislauf dauerhaft beschädigt. Beispiele sind Lebensentzug, erzwungene Beherrschung, Seelenbindung und bestimmte Formen von Nekromantie.

Ein Feuerzauber ist nicht automatisch böse. Umgekehrt ist eine Heilung, die einem Unbeteiligten Lebensjahre raubt, böse Magie. Auch gute Magie kann durch übermäßige Nutzung eine Region erschöpfen; böse Magie überschreitet zusätzlich die genannten Grenzen.

Die genauen Zauber, Kosten und Folgen bleiben auszuarbeiten. Eine Gut/Böse-Anzeige ist nicht festgelegt. Die Folgen der Magienutzung bleiben Teil des Weltzustands.

---

# 33. Magie außerhalb des Kampfes

Magie kann verwendet werden für:

- Erkundung
- Öffnen alter Bereiche
- Heilung
- Überleben
- Mana-/Siegel-/Artefakt-Suche

Magie darf alternative Wege öffnen.

Aber:

**Kein wichtiger Ort darf zwingend Magie voraussetzen.**

Nichtmagische Alternativen:

- Werkzeuge
- Handwerk
- alternative Wege

Siegelreparaturen können über die Bedienung eines Artefakts oder Mechanismus erfolgen und verlangen keine aktive Zaubernutzung oder Ausbildung zum Magier.

---

# 34. Story – Prolog und erster Handlungsbogen

## Ausgangspunkt

Das Spiel beginnt mit unterschiedlichen, alltäglichen RPG-Quests. Zunächst soll der Eindruck entstehen, dass in der Welt alles normal ist. Der Banditenauftrag ist nicht die Einstiegsquest, sondern folgt erst später.

Diese frühen Quests führen nebenbei in Crafting und weitere grundlegende Spielsysteme ein. Der Spieler lernt sie schrittweise durch die Aufgaben kennen. Welche Quests welche Systeme erklären und in welcher Reihenfolge, ist noch offen.

Der spätere Auftraggeber begegnet dem Spieler bereits mehrfach in diesem Alltag: Er vermittelt Arbeit, hält Zusagen und hilft ihm auch einmal persönlich. Dadurch entsteht vor seinem Verschwinden eine Beziehung.

## Späterer Banditenauftrag

Im weiteren Verlauf erhält die Spielfigur von einem Händler/Auftraggeber einen scheinbar normalen Auftrag:

**Eine von Banditen geraubte Lieferung zurückholen.**

Zwischen gewöhnlichen Handelswaren befinden sich alte Aufzeichnungen, die der Auftraggeber für seine Suche nach den Siegeln benötigt. Der Auftrag ist real. Der Auftraggeber verschweigt dem Spieler zunächst die Bedeutung der Schriften, weil er seine Nachforschungen geheim hält. Der Spieler soll zunächst nur die gestohlenen Waren zurückbringen.

Nachdem der Spieler den Auftrag erledigt hat, kehrt er zurück, um die Belohnung einzulösen.

Der Auftraggeber ist verschwunden.

## Erster Hinweis

Die aus der geraubten Lieferung zurückgeholten Aufzeichnungen liefern nach dem Verschwinden des Auftraggebers einen Hinweis, wo der Spieler nach ihm suchen sollte. Damit entsteht die Spur aus dem zuvor erledigten Auftrag.

Die genaue Form und Auswertung dieses Hinweises sind noch offen. Eine Karte kann Teil der Unterlagen sein, ist aber nicht festgelegt. Die frühere Idee einer eigens zurückgelassenen Symbolnotiz ist nicht mehr die verbindliche Grundlage.

Der Spieler sucht zunächst einen vertrauten Menschen und die noch ausstehende Belohnung. Die persönliche Beziehung trägt die Suche; eine Karte wäre ein Hilfsmittel, nicht die alleinige Motivation. Sie könnte über einen aus einer früheren Aufgabe bekannten Ort verständlich werden, muss aber nicht absichtlich als Rätsel hinterlassen worden sein. Die konkrete Spur bleibt offen.

Als bisheriges Ziel der Spur bleibt vorgesehen:

- eine verlassene Siedlung
- ihre ursprüngliche Bedeutung und verborgenen Bereiche sind unbekannt; die oberirdischen Ruinen müssen nicht völlig unentdeckt oder auf allen Karten fehlend sein

## Die Siedlung

Sie gehörte zu der alten magiebegabten Zivilisation.

Die Zivilisation hatte den alten Kampf gegen die böse Macht verloren bzw. musste sich opfern, um sie einzuschließen.

Der Auftraggeber hat dort Spuren hinterlassen.

Einheimische können die Ruinen etwa als „alte Mauern im Wald“ kennen, ohne ihre Verbindung zu einer verborgenen Siegelanlage zu verstehen. Der genaue Zugang und die Spur dorthin bleiben auszuarbeiten.

---

# 35. Der Auftraggeber

Der Auftraggeber ist selbst ein bereits erwachter Nachfahre der alten Zivilisation.

Er weiß sehr viel über:

- die alte Zivilisation
- Siegel
- Nachfahren

Sein Wissen stammt vor allem aus eigenen Reisen zu:

- Ruinen
- vergessenen Orten
- Hinterlassenschaften der alten Zivilisation

Er suchte vor seiner Entführung:

- Siegel-Artefakte
- andere Nachfahren

Ziel:

- gemeinsam die Siegel schützen

## Entführung

Er wurde von intelligenten Kreaturen der alten Bedrohung verschleppt.

Auf einer seiner Reisen musste er in der Nähe einer geschwächten Siegelanlage Magie einsetzen. Ein möglicher konkreter Anlass ist die Rettung eines verletzten Begleiters; die genaue Szene bleibt auszuarbeiten. Die Kreaturen konnten dabei seine erwachte Begabung wahrnehmen, verfolgten ihn und entführten ihn später gezielt für ihr Ritual.

Die Entführung ist ein eigenständiger Plan der Kreaturen. Der Gutsherr hat sie nicht veranlasst.

Grund:

- sein Blut als erwachter Nachfahre wird für das Ritual zur Zerstörung eines Siegel-Artefakts benötigt

Seine Rettung unterbricht diese Vorbereitung. Das Blut eines beliebigen, nicht erwachten Nachfahren genügt nicht; auch das Blut eines Erwachten allein öffnet kein Siegel (siehe Abschnitt 31).

## Rettung

Der Spieler findet ihn gefangen und befreit ihn.

Zustand:

- körperlich schwer verletzt
- geistig klar

Nach der Rettung verrät er zunächst:

1. Kreaturen wollten sein Blut für ein Ritual gegen ein Siegel-Artefakt
2. es gibt mehrere Siegel

Die Abstammung des Spielers kennt er bei der Rettung noch nicht. Erst die Reaktion des beschädigten Siegels und das gemeinsame Erleben des Erwachens liefern ihm dafür einen Beweis (siehe Abschnitt 32).

Den Zusammenhang zwischen Magienutzung und Siegeln kennt/erklärt er zu diesem Zeitpunkt noch nicht vollständig.

---

# 36. Erstes Siegel-Artefakt

Nach seiner Rettung erholt sich der Auftraggeber zunächst. Sobald sein Zustand es zulässt, begleitet er den Spieler zu einem zugänglichen Teil der alten Anlage. Dort untersuchen sie das beschädigte Siegel und erleben das Erwachen des Spielers.

Anschließend bittet der Auftraggeber den Spieler, das Artefakt zu bergen, mit dem das Siegel repariert werden kann. Es befindet sich tiefer im gefährlichen Teil derselben Ruine beim General.

Der Auftraggeber kann nicht selbst gehen, weil:

- schwer verletzt
- von Kreaturen gejagt
- muss Wissen zusammentragen

Seine Verletzungen erlauben nach der ersten Erholung den Weg zum zugänglichen Siegel, aber noch nicht die gefährliche Suche nach dem Artefakt. Er bleibt im zugänglichen Teil zurück und untersucht die Anlage, während der Spieler in den tieferen Bereich vordringt.

Artefakt befindet sich in:

- einer alten Ruine der untergegangenen Zivilisation

Die Ruine ist:

- stark überwuchert
- von Natur zurückerobert
- schwer zugänglich

Der Weg in den tieferen Teil und zum Artefakt wird erschwert durch:

- dichten gefährlichen Wald
- eingenistete Kreaturen

In der Ruine findet man zusätzlich:

- Hinweise auf alte Zivilisation
- Hinweise auf Siegel/Standorte
- Hinweise auf das uralte Wesen
- Darstellungen/Chroniken des alten Kriegs

Informationen sind:

- fragmentarisch
- teilweise widersprüchlich
- nicht vollständig verständlich

## Boss

Das Artefakt wird bewacht von:

- mehreren kleineren Kreaturen
- einem General

Der Spieler tötet diesen General.

Folgen:

- uraltes Wesen nimmt den Spieler erstmals bewusst wahr
- Region wird vorübergehend sicherer

---

# 37. Erste Vision

Bei der Reparatur des beschädigten Siegels:

- wird eine Vision ausgelöst
- gezeigt wird ein Ausschnitt des ursprünglichen Kriegs gegen das uralte Wesen

Der Spieler sieht die Anlage während des Kriegs: Menschen fliehen, während einige Hüter zurückbleiben. Einer von ihnen verabschiedet sich von einem Angehörigen, bevor die Gruppe das Siegel aktiviert. Dann bricht die Erinnerung ab. Das Opfer der Hüter wird als menschliche Entscheidung erfahrbar.

Vor längeren Reisen berühren Menschen im heutigen Dorf einen alten Wegstein und wünschen einander, heil zurückzukehren. Der Spieler erlebt diesen Brauch schon bei einer alltäglichen frühen Aufgabe. In der Vision wiederholt ein Hüter die Geste beim Abschied von einem Angehörigen, obwohl er weiß, dass er selbst nicht zurückkehren wird. Dadurch erhält die vertraute Handlung eine neue Bedeutung. Die genauen Worte bleiben offen.

Vision:

- bruchstückhaft
- verstörend
- reine Beobachtung
- nicht spielbar

Die Vision erklärt weder den Ausbruch des alten Kriegs noch die volle Natur des Wesens oder die Rolle des Mana-Kreislaufs. Diese Erkenntnisse folgen später aus weiteren Hinweisen.

Die Vision gibt dem Spieler und dem Auftraggeber einen weiteren Hinweis auf die alte Geschichte. Sie beweist keine einzigartige Auserwähltenrolle des Spielers; seine Verbindung zu den Siegeln beruht auf seiner erwachten Nachfahrenbegabung.

Er erzählt mehr, kennt aber selbst nur Teile der Wahrheit.

---

# 38. Der alte Orden

Früher existierte ein Orden der Nachfahren.

Aufgabe:

- Schutz der Siegel

Der Orden zerfiel, weil:

- die Welt die Bedrohung irgendwann nur noch für Legende hielt
- Nachfahren scheinbar seltener wurden

Heute existieren vor allem:

- Schriften
- Symbole
- Ausrüstung
- geheime Depots

Depots enthalten:

- besondere Waffen/Rüstungen
- Karten
- Hinweise auf Siegel
- Artefakte
- Aufzeichnungen
- seltene Materialien/Baupläne

Standorte:

- Auftraggeber kennt einige Hinweise
- alte Schriften enthalten weitere Hinweise
- manche Depots wurden von heutigen Fraktionen gefunden, ohne deren Bedeutung zu kennen

## Wiederaufbau

Der Wiederaufbau des Ordens ist ein wichtiger Teil der Hauptstory.

Der Spieler gründet ihn praktisch neu.

Gestaltung zunächst nur:

- Name
- Wappen
- Optik

Kein komplexes Organisationsmanagement.

## Ordenssitz

Hauptsitz:

- alte Ordensruine

Sie ist:

- stark beschädigt
- teilweise intakt
- teilweise verschüttet/versiegelt
- besitzt alte Kammern/Archive darunter

Beim Wiederaufbau werden freigeschaltet:

- Bereiche
- Funktionen
- Geheimnisse

Angriffe auf den Ordenssitz:

- nur bei wichtigen Story-Ereignissen

Ordensfortschritt über:

- Hauptquests
- Rekrutierung von Nachfahren
- geborgenes Wissen
- Artefakte

---

# 39. Hauptstory-Struktur

- klare große Kapitel
- innerhalb der Kapitel viel Freiheit
- Threat-Slow-Burn
- anfangs einzelne merkwürdige Vorfälle
- erst nach der Quest um den verschwundenen Auftraggeber wird klar, dass dieselbe uralte Macht dahintersteht

## Schrittweise Einführung und Enthüllung

1. Zu Beginn: normale RPG-Quests, keine nutzbare Magie, kein zugängliches Mana und keine Mana-Wahrnehmung.
2. Nach dem Erwachen: Der Spieler lernt, dass Magie Mana kostet und die Umgebung sich davon erholen kann.
3. Später, ungefähr zur Storymitte: Er erkennt, dass auch die Siegel von diesem Kreislauf abhängen und übermäßiger Entzug ihren Verfall beschleunigt. Die Zusammenhänge der regionalen Schäden und ihre bewusste Beschleunigung werden aufgedeckt; die genaue Reihenfolge der Enthüllung des Zauberers bleibt offen.

Visionen liefern Hinweise. Beobachtungen, Aufzeichnungen und Untersuchungen bestätigen die Zusammenhänge, damit eine einzelne Vision nicht alle Antworten liefern muss.

Danach kann der Spieler:

- Magie meiden
- vorsichtiger nutzen
- Mana-Regeneration fördern
- alternative Energiequellen für Siegel suchen

## Alternative Energie

Existiert.

Quelle:

- alte Artefakte der untergegangenen Zivilisation

Problem:

- extrem selten
- nur begrenzt verfügbar

---

# 40. Verräterischer Nachfahre / Archivar

Ungefähr zur Mitte der Story wird eine zunächst eher unauffällige Figur eingeführt.

Sie ist:

- Nachfahre
- Archivar/Historiker des neu aufgebauten Ordens
- respektiert, weil sie wertvolles Wissen besitzt

## Zusammenarbeit mit dem Zauberer

Der Archivar ist ein freiwilliger Mitverschwörer des machtbesessenen Zauberers. Er will an dessen Entdeckungen teilhaben; der Zauberer verspricht ihm Zugang zu verbotenem Wissen und später auch zur Lebensverlängerung. Mit jeder Beteiligung wächst seine Abhängigkeit.

Während der Zauberer die praktische Magie und die Experimente übernimmt, erschließt der Archivar alte Aufzeichnungen, rekonstruiert Rituale und beschafft Informationen. Der neu gegründete Orden eröffnet ihm Zugang zu Wissen und Artefakten, die zuvor verstreut oder unerreichbar waren.

Die Zusammenarbeit kann bereits vor seinem Eintritt in den Orden bestehen; ihr genauer Beginn ist noch offen. Sobald der Orden wichtige Funde zusammenträgt, hält er Informationen zurück und gibt sie an den Zauberer weiter. Seine Rolle wird für den Spieler nicht sofort als die eines Spions erkennbar.

Sie zerstört oder missbraucht ein zentrales Schlüsselartefakt.

Dadurch öffnet sich ein begrenzter Zugang, durch den das uralte Wesen in die Welt überzutreten beginnt. Wie weit es hindurchkommt und wie mächtig es hier wird, hängt vom übrigen Siegelverbund ab. Reparierte Siegel schützen Regionen, begrenzen den Übertritt und ermöglichen bessere Lösungen. Der Verrat setzt die bisherigen Erfolge des Spielers nicht außer Kraft.

Der Verrat wird zunächst durch konkrete Unstimmigkeiten angedeutet: abgeschriebene Pläne, fehlende Fundstücke und veränderte Übersetzungen. Sein ganzer Umfang wird erst erkannt, nachdem der Schaden bereits entstanden ist.

Im Finale:

- Spieler kann sie töten oder verschonen
- ob die Figur ihre Taten bereut, bleibt offen

Verschonen kann:

- zusätzliche Informationen/Hilfe liefern
- Wiedergutmachung ermöglichen
- Epilog des Ordens beeinflussen

---

# 41. Finale

Finale Vorbereitung über:

- möglichst viele Siegel stabilisieren
- wichtige Artefakte sichern
- Orden wieder aufbauen
- mehrere Generäle ausschalten

## Verkörperung und Verbindung

Das uralte Wesen kann in seiner Herkunftsebene nicht einfach mit einer Waffe getötet werden. Um in der Spielwelt unmittelbar zu herrschen, benötigt es eine Verkörperung und eine Verbindung zu seiner Herkunftsebene.

Die Endphase beginnt, wenn dieser Übertritt einsetzt. Im Finale kämpft der Spieler gegen die Verkörperung. Die vorher reparierten Siegel begrenzen, wie viel Macht durch die Verbindung strömen kann.

Finaler Kampf:

- klassischer großer Bosskampf
- mehrere Phasen

Der Sieg über die Verkörperung allein beendet die Gefahr nicht. Anschließend muss die Verbindung geschlossen oder dauerhaft durchtrennt werden. Wissen, gesicherte Artefakte und gerettete Siegel entscheiden darüber, ob nur Zeit gewonnen oder die Rückkehr tatsächlich verhindert wird.

## Enden

Mehrere deutlich unterschiedliche Enden.

Bestätigte Grundrichtungen:

- Verbindung schließen bzw. erneut versiegeln; die Rückkehr wird aufgehalten
- Verbindung dauerhaft durchtrennen; die Rückkehr wird tatsächlich verhindert
- nur die Verkörperung zurückdrängen und Zeit gewinnen

Die konkreten Bedingungen und Epiloge sind noch auszuarbeiten. Eine vollständige Vernichtung des Wesens selbst ist nicht mehr als gesicherte Lösung festgelegt und müsste gesondert begründet werden. Die früher erwogenen Opfer- und Kontrollenden bleiben zu prüfen; insbesondere darf eine Kontrolle nicht ohne Erklärung denselben Plan des Zauberers beim Spieler problemlos gelingen lassen.

Welche Enden möglich sind, hängt unter anderem ab von:

- geretteten/verlorenen Siegeln
- gefundenen/zerstörten Artefakten
- Umfang eigener Magienutzung
- getöteten/verschonten Generälen
- wichtigen Entscheidungen aus Haupt- und Nebenquests

Bei Magie zählen Wirkungsweise und tatsächliche Folgen, nicht allein die Anzahl gewirkter Zauber. Die Unterscheidung zwischen guter und böser Magie aus Abschnitt 32 gilt auch für die Konsequenzen im Finale.

---

# 42. Weltreaktion auf Bedrohung

Die Welt wird im Verlauf dynamischer, hauptsächlich weil die Bedrohung stärker wird.

Sichtbar durch:

- stärkere Kreaturen
- gefährlichere Handelswege
- Angriffe auf Orte
- verdorbene Regionen
- Nester/Brutstätten/Portale
- Flüchtlinge
- sichtbare NPC-Reaktionen

Während der Handlung kann der Spieler die Bedrohung regional zurückdrängen. Im Finale kann er je nach Ausgang Zeit gewinnen, die Verbindung schließen oder die Rückkehr durch dauerhaftes Durchtrennen verhindern (siehe Abschnitt 41). Die frühere pauschale Vorgabe, dass diese Bedrohung niemals enden könne, gilt damit nicht mehr. Der genaue Zustand und die Spielmöglichkeiten der Welt nach dem jeweiligen Ende bleiben auszuarbeiten.

---

# 43. Wissen und Lore

## Bräuche als überliefertes Wissen

Kleine Alltagstraditionen können Wissen der alten Zivilisation oder des Schutzordens bewahren, obwohl ihre ursprüngliche Bedeutung vergessen wurde. Diese Richtung ist bestätigt; konkrete Quests und örtliche Ausprägungen bleiben auszuarbeiten.

Passende Ansätze sind ein gemeinsamer Quelltag zur Reinigung einer Quelle und ein geschützter Hain, in dem keine Bäume gefällt werden dürfen. Beide können zunächst als normale Dorfaufgaben begegnen und später einen Zusammenhang mit dem Mana der Region erhalten. Festgelegt ist außerdem der Abschiedsbrauch am alten Wegstein: Vor längeren Reisen berührt man ihn und wünscht einander eine sichere Rückkehr. Dieselbe Geste erscheint in der ersten Vision (Abschnitt 37). Ein weiterer möglicher Brauch ist das Gedenken an Menschen, die nicht heimkehrten.

Nicht jeder Brauch hat einen magischen Hintergrund. Manche dienen einfach der Gemeinschaft, Erinnerung oder beruhen auf Aberglauben.

## Wissen finden

Schwächen großer Gegner werden vor allem über:

- Bücher
- Chroniken
- persönliche Aufzeichnungen

gefunden.

Wissen liegt hauptsächlich in:

- Bibliotheken
- Archiven
- persönlichen Aufzeichnungen früherer Kämpfer/Magier

Texte:

- automatisch verständlich
- kein Runen-/Übersetzungs-Minispiel

Präsentation:

- wichtige Hinweise kurz und prägnant
- optionale Lore deutlich ausführlicher

---

# 44. Handel und Wirtschaft

## Weltwirtschaft

Bewusst einfach halten.

- klassische Händler
- feste Sortimente
- bestimmte Waren nur in bestimmten Regionen
- Spieler kann gelegentlich Waren zwischen Regionen handeln
- Handel ist Zusatzsystem, keine Handelssimulation
- eine einheitliche Währung für die bekannte Welt

## Siedlungswirtschaft

Eher einfach.

Versorgung und Berufe sollen wichtig sein, aber keine extrem tiefen Produktionsketten.

---

# 45. Sound, Musik und Grafik

## Grafik

- realistisch
- düster
- leicht stilisiert
- eigene visuelle Identität
- nicht reine Fotorealismus-Demo

Farb-/Lichtstimmung variiert stark nach Region.

## Musik

- eher zurückhaltend
- atmosphärisch
- dynamisch nach:
  - Region
  - Gefahr
  - Situation
- eigene Themen für:
  - wichtige Orte
  - Fraktionen
  - Generäle

## Sounddesign

Gameplay-relevant.

- Gegner/Tiere über Geräusche ortbar
- Wetter/Wind/Schritte/Untergrund beeinflussen Schleichen
- bestimmte Kreaturen haben unverwechselbare Warn-Geräusche

---

# 46. HUD

Klassisches dauerhaft sichtbares HUD.

Wichtige Informationen wie:

- Leben
- Ausdauer
- Hunger
- Durst
- Status

sollen jederzeit klar erkennbar sein.

---

# 47. Core Gameplay Loop

Der zentrale Loop ist:

**Erkunden → Ressourcen sammeln → überleben → jagen/handwerken → Ausrüstung verbessern → Quests lösen → Wissen finden → Siegel schützen → Bewohner retten → Siedlung und Orden ausbauen → gefährlichere Regionen erschließen**

---

# 48. Bewusst offene Punkte

Nicht eigenmächtig festlegen:

- konkrete Hauptfigur-Persönlichkeit
- genaue Zahl der großen Siegel
- konkrete Namen von:
  - Welt
  - Reichen
  - Völkern
  - Generälen
  - Orden
  - Artefakten
- genaue Ursache/Mechanik des ursprünglichen Kontakts der alten Zivilisation mit dem Wesen
- konkreter Inhalt und Auswertung der alten Aufzeichnungen aus der geraubten Lieferung (der verborgene Zweck des Banditenauftrags ist festgelegt: Unterlagen für die Siegelsuche zurückholen)
- exakte maximale Koop-Spielerzahl
- Bewohner-Permadeath
- Camping-System
- endgültige Vertonung der Spielfigur
- genaue Endgame-Struktur nach Abschluss der Hauptstory
- genaue Anzahl der Story-Kapitel
- konkrete Behandlung von Magiebegabten in heutiger Gesellschaft
- genauer Preis/Mechanik mancher spezieller Magie
- genaue Trennung zwischen eigener Siedlung und politischer eigener Fraktion
- Detailtiefe der Siedlungswirtschaft
- exakte Anzahl/Verteilung spielbarer Völker
- genaue Liste früherer Berufe
- genaue Menge und Art der Zauber
- finale Namensgebung aller Lore-Begriffe

---

# 49. Wichtige Designprinzipien

Bitte beim Vergleich und bei der technischen Planung immer beachten:

1. **Glaubwürdigkeit vor Spielsystem-Überladung.**
2. Survival soll spürbar sein, aber nicht aus hundert Mikrosystemen bestehen.
3. Magie ist mächtig, selten und hat echte ökologische Folgen.
4. Kein klassisches Gesamtlevel.
5. Kein Loot-Shooter.
6. Kein beliebiges Level-Scaling der Welt.
7. Weltveränderungen sollen sichtbar bleiben.
8. Der Spieler darf ASH komplett ohne aktive Magienutzung durchspielen.
9. Story und Sandbox ungefähr 50/50.
10. Basebuilding/Siedlung sind Kernsysteme.
11. Koop darf Solo nicht verschlechtern.
12. Das Projekt muss trotz großer Vision auf einen Solo-Entwickler herunterbrechbar bleiben.
13. Vorhandene Projektarbeit möglichst wiederverwenden.
14. Erst Vertical Slice, dann Skalierung.
15. Kein System bauen, nur weil es auf dem Papier cool klingt – immer Aufwand/Nutzen prüfen.

---

# 50. Gewünschte Analyse von Claude

Bitte antworte nach Prüfung des vorhandenen Projekts in dieser Struktur:

## A. Ist-Zustand des Projekts

Für jeden relevanten Bereich:
- vorhanden
- teilweise vorhanden
- fehlt
- Qualität/Reifegrad
- relevante Dateien/Blueprints/C++-Klassen/Plugins/Assets

## B. Soll-vs.-Ist-Gap-Analyse

Tabelle mit:
- Feature
- Soll laut ASH-Konzept
- aktueller Stand
- wiederverwendbar?
- Aufwand
- Risiko
- Empfehlung

## C. Konflikte

Liste aller Punkte, an denen aktueller Projektstand und neues Konzept kollidieren.

Zu jedem Konflikt:
- was existiert aktuell?
- was verlangt das Konzept?
- welche Variante ist technisch/spielerisch sinnvoller?
- welche Änderung wäre nötig?

## D. Technische Zielarchitektur

Für UE5 bitte konkrete Architektur vorschlagen für:

- Character System
- Inventory
- Equipment
- Survival
- Skills
- Combat
- AI
- Creatures/Generals
- Quests
- Dialogue
- Reputation
- World State
- Seasons
- Weather
- Mana ecology
- Seals
- Corruption
- Basebuilding
- Settlement NPCs
- Farming
- Crafting
- Savegame
- Multiplayer/Replication
- World Partition
- Data Assets / Data Tables
- Gameplay Tags
- GAS nur falls wirklich sinnvoll
- Modular Game Features nur falls sinnvoll

## E. Solo-Dev-Risikoanalyse

Kennzeichne Features als:
- realistisch
- ambitioniert
- sehr riskant
- für V1 streichen/vereinfachen

Besonders kritisch prüfen:
- große Open World
- Survival
- freie Bauwelt
- Siedlungsmanagement
- persistenter Koop
- dynamische Jahreszeiten
- Ökologie/Mana-System
- Weltveränderung
- große Anzahl Völker
- 40–70 h Story
- viele Questpfade

## F. Vertical Slice

Schlage einen Vertical Slice vor, der die Identität von ASH zeigt, aber technisch klein genug bleibt.

Der Vertical Slice sollte möglichst enthalten:

- eine kleine Region
- eine Siedlung oder Basis
- Survival
- Jagd/Sammeln
- einfachen Bau
- einen Queststrang
- den verschwundenen Auftraggeber
- erste Kreaturen
- eine kleine Ruine
- ein Siegel
- erstes Artefakt
- einen General/Boss
- erste Mana-Wahrnehmung
- Savegame
- grundlegendes First-/Third-Person-System

Koop nur dann im ersten Slice, wenn die aktuelle Projektbasis es realistisch erlaubt.

## G. Roadmap

Erstelle:
- P0
- P1
- P2

Mit konkreter Reihenfolge und Abhängigkeiten.

## H. Nächste Schritte

Am Ende bitte maximal 10 konkrete nächste Arbeitsschritte.

Keine allgemeine Theorie.
Keine komplette Neuentwicklung vorschlagen, bevor der Ist-Zustand geprüft wurde.
