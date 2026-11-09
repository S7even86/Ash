# Anspielen der fünf Bewegungspakete (für den Abend des 09.11.2026)

Bezug: [Sichtung](../analysis/2026-11-09-bewegung-metahuman-vergleich.md), [Vergleichsseite](https://claude.ai/artifact/Qu6bJNNSh2acf1u83bb31E) mit Urteils-Knöpfen je Paket. Alle Projekte sind Testprojekte, nichts davon liegt in H:\ASH. Immer nur **einen** Editor offen halten (RAM 31 GB, zwei Editoren haben am 07.10. den Grafikspeicher gesprengt). Play ist überall auf **1 Spieler** gestellt; für Koop im Play-Menü (Pfeil neben Play → Number of Players) auf 2 stellen, Netzmodus steht auf Listen Server.

| Nr | Paket | Öffnen | Karte beim Start | Play | Worauf achten |
|---|---|---|---|---|---|
| 1 | Epic GASP 5.8 | `G:\UnrealProjects\GameAnimationSample\GameAnimationSample.uproject` | `DefaultLevel` (Sandbox mit Hindernisparcours) | Play, sofort spielbar; Tastenbelegung steht auf dem Schild „View Controls“ im Level | Starts/Stopps/Drehungen, Ducken, Rutschen (Sprint + Ducken), Hindernisse (Vault/Mantle), Sichtwechsel auf den MetaHuman (Taste laut Schild), Ragdoll-Karte `RagdollLevel` |
| 2 | Action Adventure Movement 2.0.17 | `E:\Testprojekte\ActionAdventureMovement\ActionAdventureMovement.uproject` | `AAMSShowcase` | Play, sofort spielbar; Zonen sind beschriftet (Vaulting/Mantling, Ledges, Ropes, Swimming) | Kanten greifen, Mantling, Seile, Balken, Wandlauf, Schwimmen/Tauchen; MetaHuman-Beispiel per `BP_RetargetedMetaHuman_MM` (Spielmodus-Pawn tauschen, falls gewünscht) |
| 3 | ACF Ultimate 4.5 | `G:\ACFTest\ACFTest.uproject` | `L_UltOpenWorld` (offene Demo-Welt) | Play → Dialog „Blueprint Asset Compilation Errors“ (13 Oberflächen-Widgets) mit **Play in Editor** bestätigen | Kampf (Kombos, Block, Parade), Reiten (Pferd am Stall), Schwimmen (Meer), Klettern, Händler; Fehlerzeilen zur Umrechnung im Log sind bekannt |
| 4 | AGLS v2.0.0 | `C:\Users\s7eve\Downloads\AGLS v2 5.8\AGLS v2.0.0  UE5.8\AGLS.uproject` | `DefaultLevel` (Blockout) | Play, sofort spielbar; Steuerung auf den Tafeln | Klettern (Kanten, freies Hängen, Pickel), Leitern, Schwimmen, Deckung, Faustkampf (`MeleeCombatTesting`), MetaHuman-Beispiel `ALS_Taro_CharacterBP` |
| 5 | GASP_MP 5.7 + Mutable | `E:\Testprojekte\GASP_MP57_MUTABLE\GASP_MP.uproject` | `MainMenu_Map` (Menü → Host → Karte) | **In 5.8 nicht spielbar:** Dialog mit 15 Kompilierfehlern (Mover-Figur, Mutable); der Spielmodus spawnt die Figur erst über die Sitzung/Lobby, im Play auf `DefaultLevel` bleibt nur der Zuschauer (zwei Versuche 09.11. abends, auch mit CMC-Figur als Standard und `DDCvar.PawnClass 0`). Nur ansehen: Karte öffnen, Play, als Zuschauer fliegen | Was GASP 5.7 kann, zeigt Paket 1 besser; hier nur Lobby-, Mutable- und Waffen-Aufbau im Editor anschauen |

## Bekannte Stolpersteine
- Erster Editorstart je Projekt dauert 1–5 Minuten (Cache ist seit heute warm).
- ACF: Dialog beim Play-Start ist bekannt, einfach „Play in Editor“. GASP_MP bleibt in 5.8 Zuschauer-Flug (siehe Zeile 5); Änderungen dort heute: `GM_Sandbox` Standard-Pawn auf die CMC-Figur, `DDCvar.PawnClass=0` in `DefaultEngine.ini`, Python-Fernsteuerung an. Alle fünf Projekte haben seit heute die Python-Fernsteuerung in `Config/DefaultEngine.ini` (harmlos).
- ACF: zweiter Spieler spawnt im Meer (schwimmt), erster an Land.
- AGLS: zweiter Spieler steckt mit der Kamera im Blockout; Einzelspieler-Paket.
- Bildschirm an lassen, solange Play läuft (Grafikspeicher).

## Urteile
Je Paket auf der [Vergleichsseite](https://claude.ai/artifact/Qu6bJNNSh2acf1u83bb31E): „Ja, als Quelle“ / „Nein“ / „Später“ plus Notiz (dort auch Kaufnachweise eintragen), unten die Wahl der Mischung. Danach „auslesen“ sagen.
