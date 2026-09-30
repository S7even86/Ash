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

Außerdem können Kreaturen Nachfahren wahrnehmen.

Besonders deutlich wird dies, wenn ein Nachfahre Magie nutzt.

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

---

# 32. Magiesystem

Die Spielfigur startet ohne nutzbare Magie.

Sie ist aber **immer ein Nachfahre der alten Zivilisation**, unabhängig von Volk oder Beruf.

Magie ist optional.

Ein kompletter Durchlauf ohne aktive Zaubernutzung soll möglich bleiben.

## Erwachen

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

Keine Gut/Böse-Anzeige für Magie.

Folgen entstehen systemisch.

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

---

# 34. Story – Prolog und erster Handlungsbogen

## Ausgangspunkt

Die Spielfigur hat von einem Händler/Auftraggeber einen normalen Auftrag erhalten:

**Banditen oder Diebe vertreiben.**

Der Auftrag ist real, hatte aber zusätzlich einen unbekannten zweiten Zweck.

Nachdem der Spieler den Auftrag erledigt hat, kehrt er zurück, um die Belohnung einzulösen.

Der Auftraggeber ist verschwunden.

## Erster Hinweis

Der Spieler findet:

- ein zurückgelassenes Pergament / eine Notiz
- darauf ein unbekanntes Symbol
- plus einen kurzen Hinweis

Der Hinweis führt zu:

- einer verlassenen Siedlung
- die auf keiner normalen Karte verzeichnet ist

## Die Siedlung

Sie gehörte zu der alten magiebegabten Zivilisation.

Die Zivilisation hatte den alten Kampf gegen die böse Macht verloren bzw. musste sich opfern, um sie einzuschließen.

Der Auftraggeber hat dort Spuren hinterlassen.

---

# 35. Der Auftraggeber

Der Auftraggeber ist selbst ein Nachfahre der alten Zivilisation.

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

Grund:

- sein Blut als Nachfahre kann benutzt werden, um ein Siegel zu brechen

Grundsätzlich reicht das Blut jedes echten Nachfahren.

## Rettung

Der Spieler findet ihn gefangen und befreit ihn.

Zustand:

- körperlich schwer verletzt
- geistig klar

Nach der Rettung verrät er zunächst:

1. Kreaturen wollten sein Blut für ein Siegel
2. es gibt mehrere Siegel
3. die Spielfigur ist ebenfalls ein Nachfahre

Den Zusammenhang zwischen Magienutzung und Siegeln kennt/erklärt er zu diesem Zeitpunkt noch nicht vollständig.

---

# 36. Erstes Siegel-Artefakt

Nach seiner Rettung bittet der Auftraggeber den Spieler, ein Artefakt zu finden, mit dem ein beschädigtes Siegel repariert werden kann.

Der Auftraggeber kann nicht selbst gehen, weil:

- schwer verletzt
- von Kreaturen gejagt
- muss Wissen zusammentragen

Artefakt befindet sich in:

- einer alten Ruine der untergegangenen Zivilisation

Die Ruine ist:

- stark überwuchert
- von Natur zurückerobert
- schwer zugänglich

Zugang erschwert durch:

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
- gezeigt wird ein Ausschnitt des ursprünglichen Kampfes gegen das uralte Wesen

Vision:

- bruchstückhaft
- verstörend
- reine Beobachtung
- nicht spielbar

Danach erkennt der Auftraggeber, dass der Spieler eine besondere Verbindung zu den Siegeln besitzt.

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

## Midpoint-Wendepunkt

In der Mitte der Story erfährt der Spieler über eine Vision an einem beschädigten Siegel:

**Magienutzung entzieht der Welt Mana und schwächt dadurch die Siegel.**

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

Später:

- wird sie von der uralten Macht manipuliert
- glaubt, dass die Siegel falsch/überholt sind
- möchte Macht eines Schlüsselartefakts für sich nutzen

Sie zerstört oder missbraucht ein zentrales Schlüsselartefakt.

Dadurch beginnt das uralte Wesen direkt in die Welt überzutreten.

Der Verrat wird:

- zuerst durch Unstimmigkeiten in Aufzeichnungen angedeutet
- vollständig erst erkannt, nachdem der Schaden bereits entstanden ist

Im Finale:

- erkennt die Figur, was sie angerichtet hat
- Spieler kann sie töten oder verschonen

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

Endphase startet:

- uraltes Wesen beginnt direkt in die Welt überzutreten

Finaler Kampf:

- klassischer großer Bosskampf
- mehrere Phasen

## Enden

Mehrere deutlich unterschiedliche Enden.

Mögliche Lösungen:

- Wesen erneut vollständig versiegeln
- endgültig vernichten
- nur zurückdrängen
- durch Opfer stoppen
- binden/kontrollieren

Welche Enden möglich sind, hängt unter anderem ab von:

- geretteten/verlorenen Siegeln
- gefundenen/zerstörten Artefakten
- Umfang eigener Magienutzung
- getöteten/verschonten Generälen
- wichtigen Entscheidungen aus Haupt- und Nebenquests

Magienutzung erhält keine simple moralische Bewertung.

Sie verändert Weltzustand und Konsequenzen.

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

Der Spieler kann Bedrohung zurückdrängen, aber **nie vollständig aus der Welt entfernen**.

---

# 43. Wissen und Lore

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
- genauer ursprünglicher Zweck des Banditenauftrags im Hintergrund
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
