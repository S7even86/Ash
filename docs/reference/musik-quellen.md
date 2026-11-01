# Musik-Quellen

Stand 01.11.2026. Gesucht wurde in den Dateilisten aller sechs Laufwerke (C bis H), im Lager, im Epic-Speicher und in der Fab-Liste (Export vom 06.10., spätere Käufe fehlen also). Es wurde nichts angehört, kopiert oder eingebaut. Stilurteile beruhen nur auf Titeln. Laufzeiten stammen aus den Asset-Daten der Dateien.

## 1. Schon im Spielprojekt

| Paket | Inhalt | Laufzeit | Lizenz | Hinweis |
|---|---|---|---|---|
| Medieval Village (`Vendor/MedievalGameEnvironment/Audio/_Content/Music`) | 44 Stücke: Dorf und Wald in Schichten, Flöten- und Cello-Einwürfe, Hauptmenü-Stück, 8 kurze Einsätze (Stinger), 2 Warnstücke für Gebietsrand | 32 min | im Fab-Bestand | Bringt `BP_MusicManager` mit, der nach Ort wechselt. Nicht im Repo (Vendor ist git-ignoriert). |
| ESRPG (`EasySurvivalRPG/Audio/Sounds/Music`) | `SFX_Music_Track_001` 3:06, `SFX_Music_Dance_001` 0:27 | 3:33 | im Fab-Bestand | Track 001 hängt am Hauptmenü-Blueprint `UI_MainMenu` des Herstellers. |

Kein Blueprint unter `Ash/Content/Ash` verweist auf den Musikmanager oder die ESRPG-Musik. Die Karten sind nicht geprüft. Eigene Musikdateien hat Ash nicht.

## 2. Im Lager `G:\AshLager\AshLager\Content`

| Paket | Inhalt | Laufzeit | Lizenz |
|---|---|---|---|
| `CavesAndDungeons` (Sonus Novum) | 14 Titel, je voll und 2 Schleifen: Ancient Wilderness, Ash and Dust, Halls of the Damned, The Void, Decrepit Cathedral und weitere | 50 min, dazu Schleifen | Personal |
| `Medieval_Environment/Asset/Sounds/Music` (Medieval Castle, Dexsoft) | 10 Titel, je voll und als Schleife: Aftermath, Druid City, Eldruin Village, Final Stand, Home Away From Home, Journey, Orc vs Wizard, The End, Trickesters and Thieves, Triumphant Prince | 33:37, dazu Schleifen 18:30 | Personal; laut `lager-lizenzen.md` vor Verwendung besser frisch über den Launcher holen |
| `Vendor/Nanite_Env_Bundle_1/StunningNaturalPlace/Music` | `A_Kind_Roar` | 1:09 | Professional |

## 3. In Vorlagen auf den Platten

| Quelle | Inhalt | Laufzeit | Lizenz |
|---|---|---|---|
| Moore's RPG Template (`Downloads\Neuer Ordner\Ok\tamplet`) | Battle Theme, Medieval Castle, Mountain Knight, The Wild Wood | 10:27 | Titel in der Fab-Liste |
| Ultimate Multiplayer Survival Engine (gleicher Ordner) | Cataclysm, Eternal Battlefield, Shadows of War, 2 x Melancholic | 11:36 | nicht in der Fab-Liste; Herkunft vor Nutzung eintragen |
| Ultimate Survival Pack (Epic-Speicher, `E:\Projekte Clean Saves`, `G:\UnrealProjects`) | `WAV_MenuMusic` | 2:13 | in der Fab-Liste (Pack V6) |
| Hyper Combat Framework (`E:\Assets\CombatFramework_5.7`) | Wüsten-Musik, 13 Bausteine zu je 12 s | 2:48 | Hyper-Pakete nicht in der Fab-Liste |
| GASP (`G:\UnrealProjects\GameAnimationSample`) | `Starter_Music01` | 0:47 | Fab-Bestand |
| AGLS (`Downloads\AGLS v2 5.8`) | `Combat_Music` | 1:46 | nicht in der Fab-Liste |
| Complete Game Asset BOQOLA, Third Person Template (`F:\UnrealAssets\Templates`) | je ein kleiner Musikrest | nicht gemessen | nicht in der Fab-Liste |

**Nicht verwenden:** `Far_Out_-_Overdrive` und drei `Slleepwalker`-Titel im AGLS-Ordner tragen die Namen fremder Musiker. Eine Spielfreigabe ist nicht belegt.

## 4. Gekauft, aber nicht heruntergeladen

Diese 12 Pakete stehen in der Fab-Liste, liegen aber auf keiner Platte. Titelzahl und Laufzeit sind deshalb unbekannt.

| Paket | Hersteller | Lizenz | Erster Eindruck nach Titel |
|---|---|---|---|
| Sound Phenomenon Fantasy Orchestra | Taylor Brook Music | Personal, Professional, UE-Marktplatz | Konzept nennt es als Hauptquelle; Launcher führte es bis UE 5.4 |
| Dark Fantasy Music | MaxStack Music | Personal | passend |
| Fantasy Music and Ambience (Dark & Emotional) | juanjo_sound | Personal | passend |
| Dark Dungeon Ambient Music (Ultra Pack 1) | juanjo_sound | Personal | passend |
| Ambient Music Pack | juanjo_sound | Personal | passend |
| Fantasy Game Music – The Shimmering Expanse | juanjo_sound | Personal | prüfen |
| Atmospheric Worlds (No AI) | MarikaSchanz | Personal | prüfen |
| RPG Music Pack: Starter Pack I | Owl Theory Music | Personal | prüfen |
| Fantasy Music Collection FREE | Wiktoria Zac | CC-BY | prüfen |
| Free Action RPG Music Pack | Chimera Forge Productions | CC-BY | Kampf |
| Path of Adventure | Kounine | CC-BY | eher nicht, JRPG |
| Echo Fragments | Armazi Sounds | Personal | eher nicht, Sci-Fi |

CC-BY heißt: Der Urheber muss in den Credits stehen. Personal gilt laut `asset-inventory.md` bis 100.000 $ Jahresumsatz.

## 5. Selbst erzeugen

- **ElevenLabs Music:** Im angebundenen Arbeitsbereich verfügbar (Stand heute Modell 2.5, instrumental, bis 10 Minuten). Noch kein Stück erzeugt. Die Lizenz ist ungeklärt: Das Musikrechte-Dokument von ElevenLabs nimmt bei Selbstbedienungs-Tarifen kommerzielle Spiele auf mehr als einer Plattform aus („Studio Games“), die Produktbeschreibung nennt Gaming dagegen als erlaubt. Vor jeder Nutzung im Spiel bei ElevenLabs klären. Der Gratis-Tarif ist nie kommerziell. Quelle: [Musik-Bedingungen](https://elevenlabs.io/eleven-music-model-specific-terms).
- **FL Studio:** Installationsdatei, Datenordner (6.234 Tondateien, meist Klangbibliothek) und frühere Projekte liegen unter `F:\Ablage Unterlagen\Musik` und `OneDrive\Dokumente\Image-Line`. Eigene Stücke wären rechtlich am einfachsten; ob die Klangbibliothek frei nutzbar ist, ist nicht geprüft.
- **Technik:** Unreal bringt MetaSounds, Quartz und das Plugin Harmonix mit. Das sind Werkzeuge, keine Musik.

## 6. Nicht verwendbar

- Spiele-Musik auf den Platten: 7 Days To Die (496 Dateien), ARK, Kingdom Come, Hytale. Nur zum Hören als Stilvergleich.
- Eigene Tracks unter `F:\Ablage Unterlagen\Musik` (Aska, Askaban, Dilara): Der Stil passt nicht, und `Extracted_Hook_From_Original` und `Remix_on_Original_Beat` deuten auf fremde Vorlagen hin.
- Handy, Razer, Steam-Oberfläche: nur Systemtöne. Hörbücher unter `F:\Bücher` sind keine Musik.
- Death Stranding Soundtrack im Epic-Bestand: fremde Spielmusik.

## Neue Musikquellen

Im Netz wurden keine neuen Quellen gesucht. Das Lager und die 12 Fab-Pakete sollten zuerst angehört werden.
