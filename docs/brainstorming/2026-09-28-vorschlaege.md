# Brainstorming: Alleinstellungsmerkmal, weitere Völker, Lore

> Stand 2026-09-28 · Status: **Vorschläge von Claude, nichts davon ist entschieden** · Der Umfang des Vertical Slice ändert sich dadurch nicht, außer du sagst es ausdrücklich.

Das sind die drei Themen, die du in der Fragerunde auf „Brainstorming später“ gelegt hast. Zu jedem gibt es mehrere Vorschläge mit Begründung und Aufwand, dazu meine Empfehlung. Am Ende stehen die Fragen, die du beantworten solltest.

---

## 1. Alleinstellungsmerkmal (USP)

Deine Vorgaben: Es soll Spaß machen, spürbaren Fortschritt geben, realistisch und nicht zu leicht sein. Survival-RPGs gibt es viele (Valheim, Enshrouded, V Rising). Ein USP muss darum etwas sein, das man in einem Satz im Steam-Text sagen kann und das die anderen so nicht haben.

### A. „Die Asche wandert“: Land zurückerobern ⭐ Empfehlung

Eine Verderbnis (die Asche) breitet sich langsam über die Karte aus. Befallene Gebiete werden grau, gefährlicher und kälter, Tiere verschwinden. Die Spieler drängen sie zurück, indem sie Leuchtfeuer entzünden und Bosse besiegen. Ein befreites Gebiet blüht wieder auf, und **Siedler ziehen zurück**: aus einer Ruine wird ein Dorf mit Händlern, Aufträgen und Bewohnern, die man vorher gerettet hat.

- **Warum:** Fortschritt wird auf der Karte sichtbar, nicht nur in Zahlen. Das verbindet deine Säulen: Überleben (Asche ist gefährlich), Bauen (Stützpunkte an der Front), lebendige Welt (Dörfer wachsen) und Koop (gemeinsam eine Region befreien).
- **Steam-Satz:** „Erobert eine von Asche verschlungene Welt zurück und seht zu, wie sie wieder zum Leben erwacht.“
- **Aufwand:** mittel. Technisch ist das kein Voxel- oder Terrain-Trick, sondern ein Zustand pro Region (befallen / umkämpft / befreit). Jede Region tauscht dann Nebel, Farben, Gegner-Tabellen und Siedler-Actors aus. Das geht in Blueprints und passt zu World Partition.
- **Titel:** Passt genau zu „Ash“.

### B. Koop-Entscheidungen mit Folgen

Große Story-Entscheidungen trifft die Gruppe per Abstimmung (das ist schon geplant). Als USP würde das ausgebaut: Jede Abstimmung ändert die Welt dauerhaft, zum Beispiel welches Dorf überlebt oder welche Fraktion euch hilft.

- **Warum:** Koop-Story mit echten Folgen ist im Survival-Genre selten.
- **Aufwand:** hoch, weil jede Folge eigene Inhalte braucht (Dialoge, Orte, Quests).
- **Meine Sicht:** Stark als **zweite Säule neben A**, als alleiniger USP zu teuer.

### C. Das Wetter als Gegner

Ascheregen, Glutstürme und Kälteeinbrüche kündigen sich an und zwingen die Gruppe, Schutz zu bauen oder zu fliehen. Das Wetter ist dann eine eigene Bedrohung und nicht nur Kulisse.

- **Warum:** Verbindet Temperatur, Bauen und Tag/Nacht zu Momenten, über die Spieler später reden („der Sturm in der ersten Nacht“).
- **Aufwand:** mittel. Das Wettersystem kommt ohnehin; hier bekommt es zusätzlich Spielwirkung.
- **Meine Sicht:** Als **Würze zu A** sehr gut, weil sich die Asche so auch als Wetter zeigt.

### D. Runen-Handwerk

Waffen, Rüstungen und Zauber lassen sich mit Runen kombinieren und verändern (zum Beispiel Feuer-Rune + Schild = brennender Schildstoß).

- **Warum:** Tiefe beim Crafting, viel Stoff für „Build“-Diskussionen.
- **Aufwand:** mittel bis hoch (Balancing).
- **Meine Sicht:** Nett, aber austauschbar. Frühestens nach dem Slice.

**Empfehlung:** **A als Kern, C als Würze, B als zweite Säule** (später). D zurückstellen.

---

## 2. Weitere spielbare Völker

Gesetzt sind Menschen, Elfen, Zwerge und Orks; im Slice gibt es nur Menschen. Entscheidend für uns ist der Aufwand: Alles, was **menschliche Proportionen** hat, geht mit MetaHuman und den vorhandenen Animationen. Alles andere braucht eigene Modelle, eigene Animationen und passt oft nicht durch Türen und Bauteile.

| Vorschlag | Idee | Spielwirkung | Aufwand | Meine Sicht |
|---|---|---|---|---|
| **Aschgeborene** ⭐ | Menschen, die die Asche überlebt haben: graue Haut, glühende Adern, Augen wie Kohle | widerstehen Hitze und Asche, frieren schneller; manche NPCs misstrauen ihnen (Ruf-Startnachteil) | **niedrig**: MetaHuman mit eigenem Hautmaterial und Augen | Empfohlen. Günstig, und die Lore trägt sie direkt |
| **Moorvolk** | Amphibische Sumpfbewohner | schwimmen und tauchen länger, Gift-Resistenz | hoch: nicht-menschlicher Kopf und Körper | Besser als **NPC-Fraktion** im Sumpf-Biom, nicht spielbar |
| **Tierblütige** | Menschen mit Tiererbe (Wolf, Bär, Rabe) | Sinne, Nachtsicht, Stärke je nach Linie | mittel bis hoch: Fell, Ohren, Schwanz als eigene Meshes | Beliebt, aber teuer. Frühestens nach Early Access |
| **Halbriesen** | Große Bergvölker | Tragkraft, Stärke | hoch: Größe bricht Türen, Bauteile, Kamera, Animationen | Nicht empfohlen |

**Empfehlung:** **Aschgeborene als fünftes Volk** (nach dem Slice), Moorvolk als NPC-Fraktion, Tierblütige nur, falls das Spiel gut läuft.

---

## 3. Lore: Grundgerüst

Nur ein Gerüst, damit Quests, Fraktionen und Biome zusammenpassen. Namen sind Arbeitsnamen.

### Die Welt und der Aschfall

- Vor etwa 300 Jahren brach der große Vulkan im Süden aus: **der Aschfall**. Unter ihm schläft eine uralte Kraft, **die Glut**. Sie ist Ursprung von Feuer und Leben, aber was sie verbrennt, wird zu Asche, und diese Asche verdirbt alles Lebendige.
- Die Reiche der Menschen zerbrachen, die Elfen verloren ihre Wälder an die Sümpfe, die Zwerge versiegelten ihre Hallen in den Bergen, und die Orks passten sich in der Wüste am Vulkan an.
- **Jetzt wandert die Asche wieder.** Damit beginnt das Spiel.

**Die Biome sind die Geschichte:** Wald (die Asche erreicht das Tal) → Berge (in den Zwergenhallen liegt das Wissen über den ersten Aschfall) → Sümpfe (die Elfen und eine unbequeme Wahrheit über die Ursache) → Vulkan (die Quelle). Die Boss-Stufen aus der Vision werden so zu Kapiteln.

### Warum Spieler nach dem Tod zurückkehren

Die Spieler sind **Wiederkehrer**: an einen Glutschrein gebunden, der sie nach dem Tod zurückholt. Ihr Körper und ihr Gepäck bleiben als Grab liegen. Das erklärt das Grab-mit-Inventar-System in der Spielwelt und kostet nichts extra.

### Fraktionen (Vorschlag)

- **Glutwacht:** Orden, der die Leuchtfeuer hütet. Verbündet, aber hart und misstrauisch gegenüber Aschgeborenen.
- **Aschpilger:** Kult, der die Asche als Erlösung verehrt. Gegner, aber mit nachvollziehbaren Gründen, nicht einfach „die Bösen“.
- **Freie Siedler:** Menschen, die in befreite Gebiete zurückkehren. Sie sind das sichtbare Ergebnis des USP.
- Dazu die Völker in ihren Biomen: Zwerge (Berge), Elfen (Sumpf), Orks (Wüste am Vulkan).

### Hauptquest (Gerüst)

1. **Prolog (Vertical Slice):** Die Gruppe erreicht ein Dorf im Tal, das von der Asche bedroht ist. Sie entzündet das erste Leuchtfeuer und besiegt den ersten Boss. **Koop-Abstimmung:** die Flüchtlinge ins Dorf holen (mehr Hilfe, aber knappe Vorräte) oder die Vorräte sichern (sicherer Start, aber die Flüchtlinge ziehen weiter).
2. **Akt 1, Wald:** Das Tal zurückerobern, die Glutwacht kennenlernen, erste Spuren der Aschpilger.
3. **Akt 2, Berge:** Die Zwergenhallen öffnen und erfahren, wie der erste Aschfall gestoppt wurde, und zu welchem Preis.
4. **Akt 3, Sümpfe:** Bei den Elfen zeigt sich, dass der Aschfall nicht nur Natur war: Ein Ritual hat die Glut geweckt.
5. **Akt 4, Vulkan:** **Letzte Abstimmung:** die Glut wieder versiegeln (die Welt bleibt, wie sie ist, ein Opfer ist nötig) oder sie zerstören (die Asche verschwindet, aber mit ihr das Feuer, auf dem Magie und Schreine beruhen). Daraus ergeben sich zwei Enden.

### Ton

Düster, moralisch grau, Entscheidungen haben Folgen. Humor nur trocken und aus Figuren heraus. Leitmotiv: **„Aus Asche wächst Neues.“**

---

## Was ich von dir brauche

1. **USP:** Gefällt dir „Die Asche wandert“ (A) als Kern? Oder lieber B, C oder D?
2. **Fünftes Volk:** Aschgeborene ja oder nein? Andere Wünsche?
3. **Lore:** Passt die Richtung (Glut und Asche, Wiederkehrer, zwei Enden)? Was soll auf keinen Fall hinein?
4. **Prolog-Abstimmung:** Ist „Flüchtlinge oder Vorräte“ ein guter Kandidat für die Koop-Abstimmung im Slice?

Wenn du dich entschieden hast, übernehme ich das Ergebnis in die Vision (Spezifikation) und plane nur das ein, was in den Slice gehört.
