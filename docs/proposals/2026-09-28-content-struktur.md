# Vorschlag: Ordnerstruktur unter `Ash/Content`

> Stand 2026-09-28 · Status: **zur Entscheidung durch S7even** · Bis zur Entscheidung legt Claude keine neuen Content-Ordner an.

## Ausgangslage heute

```
Content/
├─ EasySurvivalRPG/        ESRPG-Vorlage (4.576 Dateien, bleibt unangetastet)
├─ Ash/                    unser Ordner
│  ├─ Maps/L_AshValley     die Tal-Karte
│  └─ Spike/Demo_WP        Wegwerf-Test (nicht im Repo)
├─ Audio/ Blueprints/ Cinematics/ Effects/ Environment/ Maps/ Materials/
│  Megascans/ Meshes/ MSPresets/ PhysMat/ Textures/ ThirdParty/
│                          ← alles Medieval Game Environment (Quixel), liegt verstreut im Wurzelordner
├─ __ExternalActors__/ __ExternalObjects__/   von World Partition verwaltet, nie von Hand anfassen
└─ Collections/ Developers/ Splash/           Unreal- bzw. ESRPG-Standard
```

Das Problem: Die Quixel-Ordner heißen so allgemein (`Blueprints`, `Maps`, `Materials`), dass man sie später mit eigenen Sachen verwechselt. Und für unsere eigenen Inhalte gibt es noch keine Ordnung.

Es sind **zwei Entscheidungen**: (1) wie wir **unsere** Sachen unter `Ash/` sortieren, (2) wohin **gekaufte Pakete** kommen.

---

## Entscheidung 1: Unsere Inhalte unter `Ash/`

### Variante A: nach Spielsystem (Feature-Ordner)

```
Ash/
├─ Core/          GameMode-Kind, Bibliotheken, Interfaces, Einstellungen
├─ Characters/    Spieler, MetaHumans, NPCs, Animationen
├─ Survival/      Temperatur, Hunger/Durst-Anpassungen, Lagerfeuer
├─ Combat/        Ausweichen, Waffen, Gegner
├─ Building/      Bauteile, Statik
├─ Magic/         Zauber, Mana
├─ Quests/        Quests, Dialoge, Abstimmung
├─ World/         Karten, Wetter, Tag/Nacht
├─ UI/            HUD, Menüs
└─ Dev/           Tests, Versuche (nicht im fertigen Spiel)
```

- **Vorteil:** Alles zu einem Thema liegt beisammen, z. B. „Temperatur“ mit Logik, Werten und HUD-Anzeige. Passt genau zu unserem Plan, der nach Systemen aufgeteilt ist. Löschen oder Ausbauen eines Systems ist einfach.
- **Nachteil:** Gemeinsam genutzte Dinge (ein Material, ein Sound für mehrere Systeme) brauchen einen eigenen Ort, sonst liegen sie doppelt.

### Variante B: nach Asset-Typ

```
Ash/
├─ Blueprints/   Animations/   Maps/        Meshes/
├─ Materials/    Textures/     DataTables/  UI/
├─ Audio/        VFX/          Dev/
```

- **Vorteil:** So sind viele Tutorials und Marketplace-Pakete aufgebaut, man findet „alle Materialien“ an einer Stelle.
- **Nachteil:** Ein System ist über 5 bis 8 Ordner verstreut. Wenn wir z. B. die Temperatur umbauen, muss man in `Blueprints`, `DataTables`, `UI` und `Textures` suchen.

### Variante C: Mischform ⭐ meine Empfehlung

```
Ash/
├─ Core/                GameMode-Kind, Bibliotheken (BFL_), Interfaces (BPI_), Spielstand
├─ Systems/
│  ├─ Survival/         Temperatur, Lagerfeuer-Logik, zugehörige DataTables und HUD-Teile
│  ├─ Combat/           Ausweichen, Gegner-Logik
│  ├─ Building/         Statik, Bauteil-Blueprints
│  ├─ Magic/            Zauber, Mana
│  ├─ Quests/           Quests, Dialoge, Abstimmung
│  └─ Camera/           First-Person-Umschaltung
├─ Characters/
│  ├─ Player/           BP_AshPlayerCharacter
│  ├─ MetaHumans/       MH_Ash_M, MH_Ash_F
│  ├─ Enemies/          Wolf, Skelett, Boss
│  ├─ NPCs/             Dorfbewohner, Händler
│  └─ Animations/       IK Rigs, Retargeter, retargetete Animationen
├─ Items/               Item-Blueprints und Icons
├─ World/
│  ├─ Maps/             L_AshValley, später weitere Karten
│  └─ Weather/          Tag/Nacht, Wetter
├─ UI/                  HUD, Menüs, Widgets, die kein System allein gehört
├─ Shared/              Materialien, VFX, Sounds, die mehrere Systeme nutzen
└─ Dev/                 Tests (L_AshTests, Functional Tests), Versuche
```

- **Warum:** Logik und Daten eines Systems bleiben zusammen (wie A), aber Figuren, Gegenstände und die Welt haben ihre natürlichen Orte, und `Shared/` löst das Doppelt-Problem.
- **Folge heute:** `Ash/Maps/L_AshValley` zieht nach `Ash/World/Maps/L_AshValley` (per Editor-„Move“, der Verweise automatisch anpasst). `Ash/Spike` wird zu `Ash/Dev/Spike` oder gelöscht.

---

## Entscheidung 2: Gekaufte Pakete (Fab/Marketplace)

### Option 1: Pakete bleiben, wo Fab sie ablegt
Jedes Fab-Paket bringt meist einen eigenen Wurzelordner mit (z. B. `MedievalHousesVol2/`). Nur das Quixel-Dorf ist die Ausnahme mit seinen allgemeinen Ordnernamen.
- **Vorteil:** Kein Umzug, Updates aus Fab lassen sich einfach drüberspielen.
- **Nachteil:** Der Wurzelordner wird mit jedem Paket voller. Die Quixel-Ordner bleiben verwechselbar.

### Option 2: Alles Fremde unter `Vendor/` ⭐ meine Empfehlung
```
Content/
├─ Ash/                         unsere Inhalte
├─ Vendor/
│  ├─ EasySurvivalRPG/          (bleibt vorerst an der alten Stelle, siehe unten)
│  ├─ MedievalGameEnvironment/  die 13 Quixel-Ordner hier gesammelt
│  └─ <weitere Pakete>/
├─ MetaHumans/                  muss laut Epic an dieser Stelle bleiben
└─ __ExternalActors__/ …        nie anfassen
```
- **Vorteil:** Auf einen Blick klar, was von uns ist und was gekauft. Das Aufräumen passiert einmal, per Editor-„Move“ (Unreal passt alle Verweise an).
- **Nachteil:** Der Umzug der Quixel-Inhalte dauert (17 GB, einige Minuten Rechenzeit), und ein späteres Fab-Update landet wieder im Wurzelordner und muss erneut verschoben werden.
- **Ausnahme ESRPG:** `EasySurvivalRPG/` bleibt, wo es ist. Die Vorlage enthält viele feste Pfade in Blueprints und Tabellen; ein Umzug brächte Risiko ohne Nutzen.

---

## Regeln, die in jedem Fall gelten sollen

1. **Keine Nicht-Asset-Dateien in `Content/`** (CSV, JSON, Notizen, Skripte). Die liegen in `Tools/` oder `docs/`.
2. **Namens-Präfixe** nach Epic-Stil: `BP_` Blueprint, `AC_` Komponente, `BPI_` Interface, `BFL_` Funktionsbibliothek, `WBP_` Widget, `DT_` DataTable, `ST_` StringTable, `L_` Karte, `SM_` Static Mesh, `SK_` Skeletal Mesh, `M_`/`MI_` Material/Instanz, `T_` Textur, `ABP_` Anim-Blueprint, `AM_` Montage, `A_` Animation, `NS_` Niagara, `IK_`/`RTG_` IK Rig/Retargeter. Eigene neue Assets zusätzlich mit `Ash` im Namen, z. B. `AC_AshTemperature`.
3. **Englische Ordnernamen** (passt zur Engine und zu den Vorlagen).
4. **`Dev/` kommt nicht ins fertige Spiel** und wird beim Packen ausgeschlossen.
5. **Neue Ordner nur nach dieser Struktur;** Grenzfälle fragt Claude vorher.

---

## Was ich von dir brauche

1. **Unsere Inhalte:** Variante A, B oder C?
2. **Gekaufte Pakete:** Option 1 oder 2?
3. **`Ash/Dev/Spike`:** behalten (als Spielwiese, nicht im Repo) oder löschen?
4. Irgendwelche Wünsche, die hier fehlen (z. B. eigene Ordner für Sounds oder Musik)?

Sobald du entschieden hast, schreibe ich die Struktur als festen Teil in die Spezifikation und verschiebe die vorhandenen Dateien im Editor. Du schaust dabei zu.
