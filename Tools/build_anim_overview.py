"""Baut die Übersichtsseite „Ash Animationen“ (Animations-Kapitel, 11.10.) aus Ash/Saved/anim_inventory/liste.json
(Tools/anim_inventory.py + anim_inventory_sort.py). Aufruf: python Tools/build_anim_overview.py <ziel.html>"""
import json
import sys

items = json.load(open("G:/Game/Ash/Saved/anim_inventory/liste.json", encoding="utf-8"))
for o in items:
    o.pop("p", None)

# Quellen: Wo, Anzahl, Skelett, Lizenz, Inhalt, taugt für (Stand 11.10.: Lager-Zählung lager_anim_sources.py, Fab-Export 06.10.)
SOURCES = [
    ["ESRPG (Jess, auf MetaHuman umgerechnet)", "Ash", "449 MetaHuman / 407 Jess", "Jess → MetaHuman", "ESRPG-Kauf", "Alles, was deine Figur heute spielt: Bewegung, 25 Gegenstands-Haltungen, Angriffe, Sprünge, Treffer, Benutzen, Schlafen, Tod", "läuft jetzt; Stil „Spiel-Vorlage“"],
    ["Game Animation Sample (GASP)", "Ash (Probe) + Lager (Auszug)", "≈500 in Ash, 1879 im Lager", "UEFN / Manny", "Standard, NoAI-Kennzeichen", "Bewegung als Motion Matching: Stehen, Gehen, Laufen, Sprinten, Ducken, Springen, Drehen, Start/Stopp, Klettern über Hindernisse, Rutschen, Schubsen, Aufstehen nach Sturz", "Bewegung (Probe läuft)"],
    ["Quaternius Universal Animation Library 1+2", "Lager", "172 (86 + 86 mit Wurzelbewegung)", "eigenes, 1 Skelett", "CC0 (frei)", "Schwert-Kombos, Block, Fackel- und Laternen-Haltung, Aufstehen aus dem Liegen, Truhe öffnen, Essen/Trinken, Säen/Gießen/Ernten, Baum fällen, Tragen, 1-m-Klettern, Schwimmen, Sitzen, Treffer, Tod, Schild-Haltung, Werfen", "Einzel-Aktionen, Schwert; stilisiert, erst ansehen"],
    ["Mega Spear Animation Pack", "Lager", "344 + 56 Mischräume", "UE4-Puppe + Speer", "Standard (Personal)", "Speer ein- und beidhändig: Stehen, Gehen, Laufen, Ducken, Stiche hoch/mitte/tief, Schwünge, Treffer, Haltungswechsel, Speerwurf", "Speer komplett inkl. Wurf"],
    ["Flexible Combat System", "Ash + Lager", "82 + 28 Montagen", "UE4-Puppe", "Standard", "Zweihänder (Angriffe A–D, Parieren, Ziehen/Wegstecken, Laufen 8 Richtungen), Axt mit Schild, Beidhändig, Fäuste, Ducken, Rolle, Meuchel-Angriffe", "Zweihänder, Axt, Beidhändig (P1)"],
    ["Close Combat Animset", "Ash + Lager", "99", "UE4-Puppe", "Standard", "Faustkampf (Schläge, Tritte), Block, Ausweichen, Treffer je Körperteil, Niederschlag", "Unbewaffnet, Treffer (Ash nutzt schon 4)"],
    ["Combat Magic Animations", "Lager", "132", "Manny", "Professional", "Zaubern, Stab-Angriffe, kniend zaubern, Schweben, Tod-Varianten (vorne/hinten/seitlich)", "Magie, Tod"],
    ["Motifect Locomotion", "Lager", "45", "eigenes", "unklar – bitte Herkunft nennen", "Kriechen, Kante/Treppe klettern, über Hindernis springen, harte Landung mit Abrollen, Stolpern, 90°/180°-Wenden, müde/vorsichtig gehen, schwer tragen, Sprint-Start, Stopp", "Bewegungs-Ergänzung"],
    ["Motifect Magic", "Lager", "40", "eigenes", "unklar – bitte Herkunft nennen", "Bogen: Zielen in Bewegung, Pfeil anlegen + spannen, Schnellschuss, Loslassen, Ausweich-Rolle; Zauber; Pferd auf-/absteigen; Schildschlag", "Bogen"],
    ["Fantasy Characters Pack", "Ash + Lager", "122", "UE4-Puppe", "Standard", "Krieger/Barbar: Angriffe 1–8, Tod, Treffer, Laufen, Sitzen, Waffe ziehen", "Banditen"],
    ["Bitpart Medieval", "Lager", "86 + 66 Montagen", "Manny", "Personal", "Dorf-Abläufe: Fegen, Trinken, Anlehnen, Tanzen, Glas/Flasche greifen", "Dorf-NPCs"],
    ["RamsterZ Free Anims Vol. 1", "Lager", "44", "UE4-Puppe", "Personal", "Faust/Tritte, Schleich-Haltung, Paar-Aktionen (Messer-Meucheln, Würgen, Stoßen)", "Unbewaffnet, Meucheln"],
    ["MCO Mocap Basics", "Lager", "39", "UE4-Puppe", "❓ kein Fab-Eintrag", "Gehen/Joggen/Rennen mit Stopp, Ducken, Kampfhaltung, Tod, Gespräch, ängstlich gehen", "Bewegung, NPC"],
    ["Free Anims Mix / RIGIPO", "Lager", "10 + 38", "Manny", "Personal", "Schwertschwung, Fechten, an Wunden sterben, Graben, Stuhl setzen/aufstehen, Zombie", "Einzelstücke"],
    ["Animal Variety Pack / Quadraped Creatures", "Ash + Lager", "146 / 186", "je Tier", "Standard", "Wolf, Fuchs, … / Zentaur, Drache", "Tiere, Gegner"],
    ["Third Person Archery", "Lager (neu 11.10.)", "265 + 5 Bogen", "UE4-Puppe + Bogen", "Standard/Professional", "Bogen-System: Ziehen, Anlegen, Spannen, Schuss, Gehen mit Bogen; Bogen mit Knochen", "Bogen"],
    ["Archer Animset Pro", "Lager (neu 11.10.)", "657 (51 Bogen)", "UE4-Puppe + Bogen", "❓ laut S7even vorhanden, Nachweis fehlt", "großer Bogen-Satz in alle Richtungen, geduckt, Treffer, Blick-Posen; Bogen mit Knochen", "Bogen"],
    ["Bow MocapAnimPack", "Lager (neu 11.10.)", "236", "eigenes", "❓ wie oben", "Bogen-Mocap stehend/geduckt, Zielhaltungen", "Bogen"],
    ["Open World Locomotion / Open World Animset", "Lager (neu 11.10.)", "432 / 413", "Manny / UE4-Puppe", "❓ wie oben", "Bewegung, Klettern, Kriechen, Türen, Deckung", "Bewegung, Klettern"],
    ["Orca Games Full Bundle", "Lager (neu 11.10.)", "377", "UE4-Puppe", "❓ wie oben", "gemischt: Bewegung, Kampf, Klettern (Schusswaffen ausgefiltert)", "gemischt"],
    ["Dead Bodies Poses / Dynamic Falling / ActorCore", "Lager (neu 11.10.)", "30 / 10 / 26", "Manny / ActorCore", "Standard", "Liegen am Boden, Fallen und Abrollen, Stehen/Gehen/Sitzen", "Liegen (7e), Fallen"],
    ["Aussortiert von S7even (11.10.)", "Lager, nicht auf den Karten", "216", "–", "–", "Motifect Magic, Motifect Locomotion, Free Crawl, Character Emotes, Bitpart", "nicht verwenden"],
]
FAB_NOT_LOADED = ["Sit, Squat & Kneel (knien – Trinken am Ufer)", "FREE Dramatic Death (CC BY)",
                  "Zombie Animation Pack: Standard", "MoCap Online Free Animation Pack",
                  "Various Attitudes (Motion Cast)", "10 Variety Game Animations", "MC Sample Animation Pack",
                  "Look Through Window", "Free Animation Set (Zipline, Gleiten, Fallen)", "Free Animation Library (voxel vision)",
                  "Free Sample Animation Set", "Free Animation Pack", "Free Animations Pack", "Easy Swim Component", "Advanced Locomotion System V4",
                  "Animation Starter Pack", "Slay Animation Sample", "Titan Climbing (Plugin)"]

# Wunschliste (Plan Teil 2, Animations-Kapitel + Memory) gegen Quellen; Stand: ok / teils / fehlt
GAPS = [
    ["Waffen-Sätze", "Unbewaffnet (Faust)", "ok", "Close Combat, Flexible Combat (Fäuste), RamsterZ"],
    ["Waffen-Sätze", "Messer/Dolch", "fehlt", "kein eigener Messer-Satz; nur Meuchel-Paare (RamsterZ). Kauf oder Werkzeug-Schläge anpassen"],
    ["Waffen-Sätze", "Einhandschwert", "ok", "Quaternius (Kombos, Block), ESRPG-Schwert; Stil am MetaHuman prüfen"],
    ["Waffen-Sätze", "Axt als Waffe", "teils", "Flexible Combat „Axt mit Schild“ (Schild-Haltung), ESRPG Stangenwaffe"],
    ["Waffen-Sätze", "Speer inkl. Wurf", "ok", "Mega Spear Pack (Stiche, Schwünge, Wurf)"],
    ["Waffen-Sätze", "Zweihänder", "ok", "Flexible Combat 2H (Angriffe, Parieren, Ziehen/Wegstecken)"],
    ["Waffen-Sätze", "Bogen (Ziehen, Anlegen, Spannen, Schießen)", "ok", "Third Person Archery (✅) und Archer Animset Pro (❓) im Lager, beide mit Bogen mit Knochen (Sehne geht mit); ESRPG-Bogen; Bow Mocap (❓)"],
    ["Waffen-Sätze", "Ziehen/Wegstecken je Waffe", "teils", "Flexible Combat (2H, Axt, Beidhändig), Speer-Wechsel; Einhandschwert und Bogen fehlen"],
    ["Waffen-Sätze", "Treffer-Reaktionen je Waffe", "ok", "Close Combat (je Körperteil), Speer, ESRPG"],
    ["Werkzeuge", "Spitzhacke, Beil, Hammer", "ok", "ESRPG (Hatchet/Pickaxe/Mallet), Quaternius Baum fällen"],
    ["Werkzeuge", "Fackel / Laterne halten", "ok", "Quaternius Idle_Torch / Idle_Lantern, ESRPG-Fackel"],
    ["Einzel-Aktionen", "Trinken am Wasser (knien, schöpfen)", "teils", "Quaternius Fixing_Kneeling + Consume; „Sit, Squat & Kneel“ (Fab, noch nicht geladen)"],
    ["Einzel-Aktionen", "Hinlegen / Aufstehen (Schlafrolle) + liegen am Boden (Tod 7e)", "ok", "Quaternius LayToIdle (aufstehen); Dead Bodies Poses (liegen, seit 11.10. im Lager)"],
    ["Einzel-Aktionen", "Ernten, Säen, Gießen", "ok", "Quaternius Farm-Satz"],
    ["Einzel-Aktionen", "Truhe öffnen", "ok", "Quaternius Chest_Open"],
    ["Einzel-Aktionen", "Tragen", "ok", "Quaternius Walk_Carry, Motifect schwer tragen"],
    ["Einzel-Aktionen", "Aufheben", "ok", "Quaternius PickUp_Table, Interact"],
    ["Bewegung", "Stehen mit Variationen, Gehen/Laufen/Sprinten mit Start, Stopp, Drehen", "ok", "GASP (Probe läuft)"],
    ["Bewegung", "Ducken / Schleichen", "ok", "GASP (in der Probe angeschlossen)"],
    ["Bewegung", "Springen / Landen hart-weich, Abrollen nach Sturz", "ok", "GASP, Motifect harte Landung + Rolle, Dynamic Falling & Rolling (Fab)"],
    ["Bewegung", "Klettern / über Hindernis", "ok", "GASP Traversal, Open World Animset (❓), Quaternius 1 m"],
    ["Bewegung", "Schwimmen", "teils", "ESRPG + Quaternius Schwimmen; GASP hat kein Schwimmen"],
    ["Bewegung", "Tauchen", "fehlt", "keine Quelle"],
    ["Bewegung", "Hänge (Gehen bergauf/bergab)", "teils", "GASP Fuß-Anpassung; eigene Hang-Animationen fehlen"],
    ["Gegner", "Banditen (Nahkampf, Bogen, Anführer)", "teils", "laufen noch auf ESRPG-Jess; Fantasy Pack (Krieger) vorhanden"],
    ["Gegner", "Wolf", "ok", "Animal Variety Pack (Ash nutzt 8)"],
    ["Gegner", "Ausholen mit Ton (Banditen)", "teils", "Angriffe vorhanden; Ausholen-Pose + Ton fehlen"],
    ["P1 (später)", "Schild", "teils", "Quaternius Schild-Haltung, Flexible Combat Axt+Schild"],
    ["P1 (später)", "Beidhändig", "ok", "Flexible Combat DualWield (Angriffe A–D, Block, Ziehen)"],
]

QUESTIONS = ["Kaufnachweise für Archer Animset Pro, Open World Locomotion, Open World Animset, Orca Games Bundle, Bow MocapAnimPack (von der Platte, ❓)?",
             "Woher stammt „MCO Mocap Basics“? In der Fab-Liste vom 06.10. gibt es keinen passenden Eintrag.",
             "Sollen Fab-Pakete, die du besitzt, aber noch nicht geladen sind (z. B. Third Person Archery, Sit Squat & Kneel, Dead Bodies Lying Poses), ins Lager?",
             "Hast du Animationen gekauft, die nach dem 06.10. dazukamen, oder Quellen außerhalb von Fab (Mixamo, Cosmos/Hyper v4 Combat)?"]

data = {"items": items, "sources": SOURCES, "fab": FAB_NOT_LOADED, "gaps": GAPS, "questions": QUESTIONS}
tpl = open("G:/Game/Tools/anim_overview_template.html", encoding="utf-8").read()
open(sys.argv[1], "w", encoding="utf-8").write(tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)))
print("geschrieben", sys.argv[1], len(items), "Animationen")
