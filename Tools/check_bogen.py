# Prüfungen Bogen-Kapitel (Plan docs/superpowers/plans/2026-10-17-bogen-kapitel.md). Wächst mit den Tasks.
# Aufruf: Tools/run_check.sh "Tools/check_bogen.py <Teil>" ASH-BOGEN   (Editor offen, kein Play, L_AshTests_V2 geladen)
#   kern (1 Spieler, Task 2+3): Haltung (AC_AshBogen.Zustand 0/1/2), ohne Pfeile kein Spannen, Spannen -> gespannt, Schuss (BP_AshPfeil
#        fliegt, Pfeil -1, Bogen-Haltbarkeit -1), Abbruch unter 0,25 und durch Loslassen der rechten Taste (nichts verbraucht),
#        Wechsel aufs Schwert beim Spannen (Zustand 0, nichts verbraucht, Drehregel zurück)
#   bewegung (1 Spieler, Task 4): Bein-Varianten (AshBogenBeine 0 Bogen-Satz / 1 normale Bewegung / 2 Kampfhaltungs-Beine) gesenkt
#        seitwärts + rückwärts: Tempo, Blick zur Kamera, Standfuß-Rutschen; zielen langsam (<= 210); geduckt: Schuss-Montage geduckt,
#        geduckt sprinten ohne Bow_Sprint; Sprung/Sitzen: kein Spannen; Zielen beendet den Sprint
#   koop_r1 (2 Spieler, ListenServer nur für den Lauf, Task 5): Gast zielt/spannt/schießt über die Server-Wege seines PlayerManagers
#        (Python kann den Netz-Befehl nicht als Gast auslösen – Gedächtnis „Python-RPC-Falle“): Pfeil fliegt, Gast-Pfeil -1; Host sieht
#        die Zielneigung des Gasts und der Gast die des Hosts; steckende Pfeile in beiden Welten an derselben Stelle (<= 5 cm)
#   schlag (1 Spieler, Task 7): Linksklick ohne Zielen x3 -> Bogen-Kombo B1-B2-B3 (AC_AshKampf Rollen 11..15), Kampf_Bandit_A verliert
#        Leben und weicht zurück; beim Zielen kein Schlag; kein Pfeil verbraucht
#   kamera_lang (1 Spieler, 18.10.): 12 s zielen bzw. gespannt ohne Maus, dann Maus-Eingabe – Kamera folgt der Steuerung
#   sparrow_bild (19.10.): Sparrow-Posen aus Vendor/ArcherySystem auf dem UE4-Mannequin (Körpermodell nur im Spiel getauscht), Bilder Bild_Sparrow_*
#   maus_gespannt (1 Spieler, 19.10.): Maus-Eingabe gleich nach dem vollen Spannen und 3 s danach – Steuerung und Kamera drehen mit
#   schiessstand (19.10.): an den Schießstand-Tisch, Jagdbogen, Schuss auf die 10-m-Scheibe -> Pfeil steckt darin (Bild Schiessstand)
#   zielpuppe (29.10., Testkarte V2): an den Startbalken der Schießbahn, Jagdbogen, drei Schüsse auf die Zielattrappe bei 10 m ->
#        Treffer gezählt, Pfeile stecken in der Puppe (Bild Zielpuppe)
#   wegstecken_haltung (19.10.): Bogen ziehen, dieselbe Taste = wegstecken -> Haltung zurück auf 0 (ohne Waffe)
#   zuglinie_ausrichten (18.10. abends): ÄNDERT die Hand-Sockel AshGrip_Bow_<…> – jeder Bogen minimal gedreht, bis die Zuglinie durch AshString_R läuft
#   sehne_alle (18.10. abends): alle vier Skelett-Bögen an ihren Hand-Sockeln, Sehne/Biegung/Zugweg/Seitenlage je Bogen (nur Messung)
#   sehne_vorschau_ruhe (18.10.): dasselbe in der Grundhaltung (Hand weit weg von der Zuglinie), Sehne bleibt in der Ruhelage
#   sehne_vorschau (18.10.): wie in der Animations-Übersicht – Körper ohne Spieler + Skelett-Bogen am Sockel, Sehne an den Fingern
#   sehne (1 Spieler, 18.10.): voll gespannt sitzt die Sehne am Finger-Sockel AshString_R (< 3 cm), Biegung > 0,8
#   ruecken_bogen (1 Spieler, 18.10.): weggesteckter Grundbogen hängt an AshHalter_Ruecken_Bow_Wood, Maßstab 0,8
#   vorschau (1 Spieler, 18.10.): Tools/bogen_vorschau.py zielen/spannen/aus hält die Haltung zum Einstellen
#   griff (1 Spieler, 18.10.): Grundbogen hängt an AshGrip_Bow_Wood, Nullpunkt des Bogens im Sockel, verschobener Sockel wirkt live
#   drall_bild (Bilder 18.10.): Stellknopf Unterarm-Drall 0/60/100/140°, zielend und gespannt (Ash/Saved/BogenRig/Bild_Drall_*)
#   arm_vergleich (Messhilfe 18.10.): Bilder Armtest_normal / _ohne_kleidung in Ash/Saved/BogenRig
#   schlag_kombo_ziel (1 Spieler, 18.10.): ganze Bogen-Kombo + Ende ohne Zughaltung (Zughand nie am Gesicht)
#   schlag_lauf (1 Spieler, 18.10.): Bogen-Schlag aus dem Lauf nur Oberkörper, Tempo bleibt über 60 % des Lauftempos
#   stance_zucken (1 Spieler, 18.10.): Jess-Schicht schaltet beim Montage-Start nie auf ESRPG-Haltung (Befund A Übergangs-Prüfung)
#   uebergaenge_lauf/_ziel/_kampf (1 Spieler, 18.10., frischer Prüfer): Pose-Sprünge je Übergang, Tabelle am Ende
#   schlag_einstieg (1 Spieler, 18.10.): Linksklick ohne Zielen aus dem Stand + zweiter Schlag – Zughand nie in Zielhaltung
#   schlag_kombo (1 Spieler, 17.10. nachmittags): fünf Klicks ohne Zielen -> B1..B5, B4/B5 = harte Paket-Schläge Bow_Melee04/05_Hard
#   ausweichen (1 Spieler, Task 8): mit Bogen hinten/links/rechts -> Bogen-Ausweichen (Bow_St_Dodge_*_Ash_MH, Weg >= 120 cm in die Richtung),
#        vorn die normale Rolle; Ausweichen beim Spannen bricht das Spannen ab (kein Pfeil weg)
#   treffer (1 Spieler, Task 8): Schaden von Kampf_Bandit_A (ESRPG ApplyAdvancedPointDamage) mit Bogen in der Hand -> Bogen-Treffer-Animation
#        der Richtung (vorn/hinten, geduckt Bow_Cr_Hit_*), Treffer beim Spannen bricht das Spannen ab (kein Pfeil weg)
#   ellbogen (1 Spieler, 17.10. nachmittags): beim Zielen/Spannen Bogenarm gebeugt (110–140° statt Mocap ~150°), danach wieder wie vorher
#   treffer_vorn (1 Spieler, 17.10. nachmittags): 6 Treffer von vorn mit Bogen -> mindestens zwei der drei Varianten
#        (Bow_St_Hit_Ligjt_F, Bow_MeleeHit06, Bow_MeleeHit08)
#   drehen (1 Spieler, Task 8, ab 17.10. nachmittags): beim Zielen folgt die Figur der Kamera direkt (stehend und geduckt), kein Dreh-Schritt;
#        ohne Zielen dreht sie nicht zur Kamera (Teil patrouille)
#   tod (1 Spieler, Task 8): Bogen in der Hand, Treffer von vorn, dann Leben 0 -> ESRPG-Tod spielt Bow_St_Death_B_MH (fällt nach hinten),
#        Figur liegt danach (Becken < 40 cm)
#   extras (1 Spieler): Sprung mit Bogen (in der Luft Bogen-Oberkörper an, Beine aus der normalen Bewegung, kein Zielen-Satz);
#        Stillstand mit gesenktem Bogen -> nach 8–12 s eine Leerlauf-Variante Bow_Patrol_Act_Idle0x_MH
#   ohne (1 Spieler, Rückfall): ohne Bogen Treffer von vorn -> allgemeine Treffer-Animation AS_BH_Hurt_Light_F_Seq_MH; Tod ohne Bogen
#        spielt keine Bogen-Animation und die Figur liegt
#   gefuehl (1 Spieler, Task 10): halb gespannt -> leichter Schuss (Archer Shoot_2_Aim, Tempo ~8100), voll -> starker Schuss
#        (Archer Shoot_2_Aim_02, Tempo ~12000); voll gespannt halten -> ab 4 s pendelt die Zielrichtung, nach 8 s Abbruch ohne Verbrauch
#   stecken_gegner (1 Spieler, Task 11): 10 halbe Schüsse auf Kampf_Bandit_A -> Pfeile hängen an Knochen (BP_AshPfeilSteckt), höchstens 8;
#        Tod -> 8 Holzpfeile in Beutesack oder neben der Leiche; Leiche weg -> keine steckenden Pfeile mehr (Bruch-Chance in der Prüfung 0)
#   kopf (1 Spieler, Task 11): Kopftreffer ~2x Rumpf-Schaden; halber Schuss = nur Zucken, voller Schuss = Rückstoß (>= 10 cm mehr)
#   material (1 Spieler, Task 11): Treffer-Töne/-Effekte am Pfeil laut ash_pfeil_treffer.csv; Holzwand -> Pfeil steckt, Steinwand -> prallt ab
#   zeitlupe (1 Spieler, Task 13): voll gespannt -> globale Zeit 0,4 höchstens 1,5 s (echte Zeit), Abklingzeit 6 s, Schuss beendet sie
#   koop_zeitlupe (2 Spieler, Task 11+13): Gast sieht den steckenden Pfeil am Banditen; Wirt spannt voll -> keine Zeitlupe, nur Fokus beim Wirt
#   biegen (1 Spieler, Task 12): alle vier Bögen – gesenkt gerade, voll gespannt liegt der Sehnen-Knochen an der rechten Hand und die
#        Bogenspitzen biegen sich (ABP_AshBogenBiegen am Skelett-Bogen AshBogenSK)
#   koecher (1 Spieler, Task 12): Bogen in der Schnellleiste -> Köcher (Quixel-Lederköcher 01) am Rücken, zeigt min(Pfeile der Art, 12) Pfeile, folgt Schüssen
#   archer_bewegung (1 Spieler, 18.10.): Stand wie Bow_InPlace_Idle_01, ohne und mit Zielen zur Kamera mit den Archer-Richtungen (Tempo je
#        Richtung, Fußrutschen wie ideale Wiedergabe + 15), Zielen-Pose wie Idle_Aim_01, Kopf folgt der Kamera-Neigung (Zielversatz)
#   archer_geduckt (1 Spieler, 18.10.): geduckt Haltung näher am Archer-Satz als am Mocap, Brust folgt der Kamera, seitwärts Tempo/Rutschen,
#        geduckt zielen Haltung + Tempo
#   archer_zielen (1 Spieler, 18.10.): Anheben Idle_2_Aim_Fast, Spannen Aim_Pull (Halte-Zeile ab 1,45 s), starker/normaler Schuss Shoot_2_Aim(_02),
#        Absenken Aim_2_Idle, geduckt Anheben + Schuss
#   archer_startstopp (1 Spieler, 18.10.): im Stand ohne Zielen bleibt die Figur bis 60° stehen, darüber Archer-Dreh-Schritt 90/180 links/rechts,
#        geduckt Crouch_Turn, beim Zielen direkt zur Kamera; Anlauf/Stopp-Montagen (Root Motion) seitwärts, beim Zielen, geduckt rückwärts,
#        neue Eingabe bricht den Stopp ab
#   uebergaenge_lauf / uebergaenge_ziel / uebergaenge_kampf (1 Spieler, Prüfer 18.10.): Knochenlagen im Mesh-Raum jedes Bild, Pose-Sprung =
#        Bild-Tempo eines Knochens deutlich über dem Median der Nachbarbilder (und über UE_MIN); dazu Kapsel-Ruck und Gier-Sprung. Tabelle am Ende
#   koecher_art (1 Spieler, Task 12): nur Stahlpfeile -> Köcher zeigt Stahlpfeile; Bild Ash/Saved/BogenRig/Bild_Koecher.png
#   pfeile (1 Spieler, Task 3, Ersatz für check_weapons pfeilarten/pfeil): nur Eisenpfeile -> AshLastAmmo Eisen, BP_AshPfeil trägt
#        AmmoItem Eisen und Schadens-Faktor 1,5 × Spann × Kraft, steckt als Eisenpfeil in der Prüfwand (Bruch 0 für den Lauf)
# Ruling Task 2/3: mehrere Plan-Teile laufen in einem Play-Lauf (Grafikspeicher, Gedächtnis „Keine Nacht-Play-Ketten“).
import json
import re
import sys
import unreal
import math

TAG = "ASH-BOGEN"
ARCHER = "/Game/Ash/Characters/Animations/Bewegung/MH/Archer/"   # Archer-Animationen auf dem MetaHuman (18.10.)
PART = sys.argv[1] if len(sys.argv) > 1 else "kern"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    raise RuntimeError(f"{TAG}: {MAP.split('/')[-1]} nicht geladen – Karte nicht aus dem Skript wechseln (ungespeicherte Arbeit von S7even)")
NORMAL = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
# Testwerte auf Klassen-Standardwerten ohne Benachrichtigung: sonst markiert schon das Setzen das Paket als ungespeichert (Weitergabe an abgeleitete Klassen läuft trotzdem)
NIE = unreal.PropertyAccessChangeNotifyMode.NEVER
GI = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance").generated_class())
OLD_CLASS = GI.get_editor_property("PlayerCharacterClass")
SPOT = unreal.Vector(600.0, -1300.0, 120.0)
PFEIL = "/Game/Ash/Items/Arrow/BP_AshPfeil"
ITEM_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"
SPOT_PLAYER = unreal.Vector(5600.0, -600.0, 120.0)   # freie Fläche aus weapons_7c_werte.py
SPOT_WALL = unreal.Vector(5600.0, -1400.0, 150.0)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
st = {"t": 0.0, "i": 0, "errs": []}

# Namensordnung 20.10. (Tools/anim_ordnung.py): alte Clip-Namen -> neue (A_Ash_…); Skripte bauen Namen noch aus den Quellnamen, darum nachschlagen
import json as _json
_NAMEN = _json.load(open("G:/Game/Tools/anim_namen.json", encoding="utf-8"))
def neu(name):
    return _NAMEN.get(name, name)


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def pawn():
    return unreal.GameplayStatics.get_player_controller(world(), 0).get_controlled_pawn()


def bogen():
    return next((c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshBogen"), None)


def zustand():
    b = bogen()
    return (b.get_editor_property("Zustand"), round(b.get_editor_property("SpannAnteil"), 2)) if b else (None, None)


def pcm():
    pc = pawn().get_controller()
    return pc, [c for c in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in c.get_class().get_name()][0]


def slots(c, n):
    # [(Zeile, Menge, Haltbarkeit)] je Platz
    out = []
    for k in range(n):
        try:
            t = c.call_method("GetItem", (k,)).export_text()
        except Exception:
            break
        row = re.search(r'RowName="([^"]*)"', t)
        amt = re.search(r'Amount_[^=]*=(\d+)', t)
        dur = re.search(r'Durability_[^=]*=([-\d.]+)', t)
        out.append((row.group(1) if row and row.group(1) != "None" else "", int(amt.group(1)) if amt else 0, float(dur.group(1)) if dur else None))
    return out


def behaelter():
    pc, man = pcm()
    return pc.call_method("GetInventoryContainer_BPI"), man.get_editor_property("PlayerHotbar")


def menge(row):
    inv, hb = behaelter()
    return sum(a for r, a, _ in slots(inv, 40) + slots(hb, 12) if r == row)


def geben(item, n):
    def fn():
        next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", (item, n))
    return fn


def equip(item):
    def fn():
        geben(item, 1)()
        pc, man = pcm()
        inv, hb = behaelter()
        hr = [r for r, _, _ in slots(hb, 12)]
        ir = [r for r, _, _ in slots(inv, 40)]
        if item not in hr and item in ir:
            hb.call_method("TryAddItemFromContainer", (inv, ir.index(item), True))
        hr = [r for r, _, _ in slots(hb, 12)]
        if item not in hr:
            err(f"{item} nicht in der Schnellleiste ({hr})")
            return
        st["slot"] = hr.index(item)
        man.call_method("TryToSelectHotbarSlot_Server", (st["slot"],))
    return fn


def rechts(release):
    # wie die rechte Maustaste: Manager-Server-Weg (ESRPG SetAimingMode)
    def fn():
        pc, man = pcm()
        man.call_method("TryHotbarSlotSubInteraction_Server", (release, st["slot"]))
    return fn


def links(release):
    # wie die linke Maustaste: ItemMainInteraction(Release, Schnellleiste, Platz) auf dem Server (1 Spieler = Wirt)
    def fn():
        inv, hb = behaelter()
        pawn().call_method("ItemMainInteraction", (release, hb, st["slot"]))
    return fn


def pfeile_im_flug():
    cls = unreal.load_asset(PFEIL)
    return len(unreal.GameplayStatics.get_all_actors_of_class(world(), cls.generated_class())) if cls else -1


def haltbarkeit():
    inv, hb = behaelter()
    return slots(hb, 12)[st["slot"]][2]


def diag(label):
    def fn():
        p, b = pawn(), bogen()
        werte = {k: p.get_editor_property(k) for k in ("ShouldCharging", "IsCharged", "ShouldAiming")}
        try:
            werte["ArtMenge_Holz"] = b.call_method("BgArtMenge", ("Ammo_Arrow_Wood",))
        except Exception as e:
            werte["ArtMenge_Holz"] = f"? {e}"
        werte["PfeilArt"] = str(b.get_editor_property("PfeilArt"))
        werte["Zustand"] = zustand()
        werte["Hand"] = p.get_editor_property("UsableItemActor").get_name() if p.get_editor_property("UsableItemActor") else None
        print(f"{TAG} Diagnose {label}: {werte}")
    return fn


def roh_bogen():
    inv, hb = behaelter()
    print(f"{TAG} Rohtext Bogen-Platz: {hb.call_method('GetItem', (st['slot'],)).export_text()[:700]}")


def merken(key):
    def fn():
        st[key] = {"holz": menge("Ammo_Arrow_Wood"), "flug": pfeile_im_flug(), "halt": haltbarkeit()}
        print(f"{TAG} Stand {key}: {st[key]} Zustand {zustand()}")
    return fn


def zustand_ist(label, want, spann_min=None):
    def fn():
        z, s = zustand()
        print(f"{TAG} Zustand {label}: {z} Spann {s}")
        if z != want:
            err(f"{label}: Zustand {z}, erwartet {want}")
        if spann_min is not None and (s is None or s < spann_min):
            err(f"{label}: SpannAnteil {s} < {spann_min}")
    return fn


def verbraucht(label, von, holz, flug, halt):
    # Unterschiede zum Stand `von`: Holzpfeile (-1 = einer weg), neue Pfeile im Flug, Bogen-Haltbarkeit
    def fn():
        a = st[von]
        b = {"holz": menge("Ammo_Arrow_Wood"), "flug": pfeile_im_flug(), "halt": haltbarkeit()}
        d = {"holz": b["holz"] - a["holz"], "flug": b["flug"] - a["flug"],
             "halt": None if a["halt"] is None or b["halt"] is None else round(b["halt"] - a["halt"], 2)}
        print(f"{TAG} Verbrauch {label}: {d}")
        if d["holz"] != holz:
            err(f"{label}: Holzpfeile {d['holz']:+d}, erwartet {holz:+d}")
        if d["flug"] < flug or (flug == 0 and d["flug"] != 0):
            err(f"{label}: Pfeile im Flug {d['flug']:+d}, erwartet {flug:+d}")
        if halt is not None and (d["halt"] is None or (halt < 0) != (d["halt"] < 0)):
            err(f"{label}: Bogen-Haltbarkeit {d['halt']}, erwartet {'weniger' if halt < 0 else 'gleich'}")
        if halt == 0 and d["halt"] not in (0, 0.0, None):
            err(f"{label}: Bogen-Haltbarkeit {d['halt']}, erwartet gleich")
    return fn


def drehregel_zurueck(label):
    def fn():
        cm = pawn().get_editor_property("character_movement")
        o, w = cm.get_editor_property("orient_rotation_to_movement"), cm.get_editor_property("use_controller_desired_rotation")
        print(f"{TAG} Drehregel {label}: OrientToMovement {o}, ControllerDesired {w}, AshBogenDreht {pawn().get_editor_property('AshBogenDreht')}")
        if pawn().get_editor_property("AshBogenDreht"):
            err(f"{label}: Bogen-Drehregel noch aktiv")
    return fn


def setup():
    GI.set_editor_property("PlayerCharacterClass", OLD_CLASS, NIE)
    p = pawn()
    p.set_actor_location(SPOT, False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    p.call_method("ChangeEnergy", (1000.0, False))
    if not bogen():
        err("Bauteil AshBogen fehlt an der Figur")
    st["holz_start"] = menge("Ammo_Arrow_Wood")
    print(f"{TAG} Figur {p.get_class().get_name()}, Holzpfeile beim Start {st['holz_start']}, Pfeile im Inventar "
          f"{[(r, menge(r)) for r in ('Ammo_Arrow', 'Ammo_Arrow_Wood', 'Ammo_Arrow_Iron', 'Ammo_Arrow_Steel')]}")


def ohne_pfeile():
    if any(menge(r) for r in ("Ammo_Arrow", "Ammo_Arrow_Wood", "Ammo_Arrow_Iron", "Ammo_Arrow_Steel")):
        print(f"{TAG} ohne Pfeile: übersprungen (Startinventar hat Pfeile)")
        st["ohne_skip"] = True


def ohne_pfeile_ist():
    if st.get("ohne_skip"):
        return
    zustand_ist("ohne Pfeile gedrückt", 2)()
    if pawn().get_editor_property("ShouldCharging"):
        err("ohne Pfeile: ShouldCharging bleibt an")


if PART == "kern":
    # Archer 18.10.: fester freier Platz – am Karten-Startpunkt steht ein Hindernis keinen Meter vor der Figur; die Archer-Spannhaltung hält den
    # Bogen 53 cm vor dem Körper, der Pfeil begann im Hindernis und steckte sofort
    # 19.10. spät: nach „Pfeile geben“ (9,3 s) lädt die Figur erst einen Pfeil (erstladen, ~0,8 s) – alle Schritte ab 9,6 s um 1 s verschoben
    STEPS = [(6.0, setup), (6.2, lambda: an_platz()), (6.5, equip("Weapon_Bow")), (8.0, zustand_ist("Bogen in der Hand", 1)),
             (8.1, rechts(False)), (8.6, zustand_ist("zielen", 2)),
             (8.65, roh_bogen), (8.7, ohne_pfeile), (8.8, links(False)), (9.2, ohne_pfeile_ist), (9.25, links(True)),
             (9.3, geben("Ammo_Arrow_Wood", 10)),
             # Schuss
             (10.60, merken("s0")), (10.70, links(False)), (10.90, diag("nach Drücken")), (11.00, zustand_ist("spannen", 3)), (12.40, zustand_ist("gespannt", 4, 0.99)),
             (12.50, links(True)), (12.51, lambda: print(f"{TAG} Schuss-Lage kern: Figur {[round(c) for c in pawn().get_actor_location().to_tuple()]} Gier {pawn().get_actor_rotation().yaw:.0f}, Kamera-Neigung {pawn().get_controller().get_control_rotation().pitch:.0f}, Pfeile {[[round(c) for c in x.get_actor_location().to_tuple()] for x in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(PFEIL).generated_class())]}")),
             (12.55, verbraucht("Schuss", "s0", -1, 1, -1)), (12.60, zustand_ist("nach dem Schuss", 6)),   # Essential 19.10.: erst nachladen (6), ~1,6 s später wieder zielen (2)
             (14.40, zustand_ist("nach dem Nachladen", 2)),
             # Abbruch unter 0,25
             (14.50, merken("a0")), (14.60, links(False)), (14.70, links(True)), (14.80, verbraucht("Abbruch kurz", "a0", 0, 0, 0)),
             (14.90, zustand_ist("nach Abbruch kurz", 2)),
             # Abbruch durch rechte Taste
             (14.50, links(False)), (16.20, rechts(True)), (16.50, zustand_ist("rechte Taste los", 1)), (16.60, links(True)),
             (16.70, verbraucht("Abbruch rechts", "a0", 0, 0, 0)),
             # Wechsel aufs Schwert beim Spannen
             (16.90, rechts(False)), (17.30, merken("w0")), (17.40, links(False)), (17.90, equip("Weapon_Sword")), (18.40, diag("nach Schwert")),
             (19.40, zustand_ist("Schwert", 0)), (19.50, verbraucht("Wechsel", "w0", 0, 0, None)), (19.60, drehregel_zurueck("Schwert")), (19.65, lambda: pawn().get_editor_property("ShouldCharging") and err("Schwert: ShouldCharging bleibt an")),
             (19.90, None)]

def direkt(label, fn_name, args=()):
    def fn():
        p = pawn()
        ziel = bogen() if fn_name == "BgEingabe" else p
        if fn_name == "BgEingabe":
            inv, hb = behaelter()
            args2 = (False, hb, st["slot"])
        else:
            args2 = args
        try:
            r = ziel.call_method(fn_name, args2)
        except Exception as e:
            r = f"? {e}"
        print(f"{TAG} Direkt {label}: {fn_name} -> {r}, Zustand {zustand()}, ShouldCharging {p.get_editor_property('ShouldCharging')}, PfeilArt {bogen().get_editor_property('PfeilArt')}")
    return fn


if PART == "diag":
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 10)), (8.0, rechts(False)), (8.5, zustand_ist("zielen", 2)),
             (8.6, direkt("Haken", "AshBogenSpannen")), (8.8, rechts(True)), (9.2, rechts(False)), (9.5, direkt("TryCharge", "TryChargeInteraction")),
             (9.8, rechts(True)), (10.2, rechts(False)), (10.5, direkt("Eingabe", "BgEingabe")), (11.0, None)]

def pfeil_cdo():
    return unreal.get_default_object(unreal.load_asset(PFEIL).generated_class())


def bruch(v):
    def fn():
        st.setdefault("bruch0", pfeil_cdo().get_editor_property("BreakChanceWorld"))
        pfeil_cdo().set_editor_property("BreakChanceWorld", v, NIE)
    return fn


def an_wand():
    p = pawn()
    p.set_actor_location(SPOT_PLAYER, False, True)
    yaw = unreal.MathLibrary.find_look_at_rotation(p.get_actor_location(), SPOT_WALL).yaw
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    p.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)


def flug_lesen():
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(PFEIL).generated_class()):
        st["flug"] = (str(a.get_editor_property("AmmoItem")), a.get_editor_property("MinDamageMultiplier"), a.get_editor_property("MaxDamageMultiplier"))


def pfeile_pruefen():
    cdo = pfeil_cdo()
    base = cdo.get_editor_property("MaxDamageMultiplier")
    last = str(pawn().get_editor_property("AshLastAmmo"))
    print(f"{TAG} Pfeile: AshLastAmmo {last}, Geschoss {st.get('flug')}, Standard Max {base}")
    if last != "Ammo_Arrow_Iron":
        err(f"AshLastAmmo {last} statt Ammo_Arrow_Iron")
    fl = st.get("flug")
    if not fl:
        err("kein BP_AshPfeil im Flug gesehen")
    else:
        if fl[0] != "Ammo_Arrow_Iron":
            err(f"Geschoss AmmoItem {fl[0]} statt Ammo_Arrow_Iron")
        if abs(fl[2] - base * 1.5) > 0.02:
            err(f"Geschoss MaxDamageMultiplier {fl[2]:.3f} statt {base * 1.5:.3f} (Eisen 1,5 × voll gespannt × Kraft 1)")
    rows = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(ITEM_C).generated_class()):
        m = re.search(r'RowName="([^"]*)"', a.get_editor_property("ItemData").export_text())
        if m and m.group(1).startswith("Ammo_Arrow") and (a.get_actor_location() - SPOT_WALL).length() < 400:
            rows.append(m.group(1))
    print(f"{TAG} Pfeile: an der Wand {rows}")
    if not rows or any(r != "Ammo_Arrow_Iron" for r in rows):
        err(f"Pfeile an der Wand {rows}, erwartet nur Ammo_Arrow_Iron")


def wand():
    a = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cube"), SPOT_WALL, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_scale3d(unreal.Vector(4.0, 0.5, 3.0))
    a.set_actor_label("AshPruefWand_Bogen")
    return [a]

def anim():
    return pawn().get_editor_property("mesh").get_anim_instance()


def montage_anim():
    m = anim().get_current_active_montage()
    try:
        return m.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference").get_name()
    except Exception:
        return None


def frei_seitlich():
    # freieste Richtung merken (Laufrichtung der Messungen); Startpunkt für jede Messung
    p = pawn()
    free = []
    for yaw in range(0, 360, 45):
        d = unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
        hit = unreal.SystemLibrary.line_trace_single(world(), p.get_actor_location(), p.get_actor_location() + d * 3000.0,
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [p], unreal.DrawDebugTrace.NONE, True)
        free.append((yaw, round((hit.to_tuple()[4] - p.get_actor_location()).length()) if hit else 3000))
    st["frei_yaw"] = max(free, key=lambda x: x[1])[0]
    st["start"] = p.get_actor_location()
    print(f"{TAG} frei je Gier {free} -> laufen nach {st['frei_yaw']}")


def zug(grad):
    # laufen relativ zur Kamera: 90 = rechts, 180 = zurück, 0 = vor; None = stehen. Kamera so, dass die Laufrichtung die freie ist
    def fn():
        p = pawn()
        if grad is None:
            st.pop("zug", None)
            return
        p.set_actor_location(st["start"], False, True)
        p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=st["frei_yaw"] - grad))
        st["zug"] = grad
        st["sp"] = []
    return fn


def probe():
    p = pawn()
    body = p.get_editor_property("mesh")
    # Fußballen statt Fußgelenk: beim Abrollen (Ferse -> Zehen) wandert das Gelenk nach vorn, der Ballen bleibt stehen (17.10.)
    fl, fr = body.get_socket_location("ball_l"), body.get_socket_location("ball_r")
    tief, seite = (fl, "l") if fl.z < fr.z else (fr, "r")
    d = abs((p.get_actor_rotation().yaw - p.get_controller().get_control_rotation().yaw + 180.0) % 360.0 - 180.0)
    st.setdefault("sp", []).append((st["t"], seite, tief, (p.get_velocity() * unreal.Vector(1, 1, 0)).length(), d))


def auswerten(name, tempo_min=None, tempo_max=None, rutsch_max=None, zur_kamera=True):
    def fn():
        sp = st.pop("sp", [])[5:]   # erste Bilder: Anlauf
        # nur Bildpaare, in denen der tiefere Fuß aufsteht (höchstens 4 cm über dem tiefsten gemessenen Fußpunkt) – in der Flugphase eines
        # Laufschritts ist auch der tiefere Fuß in der Luft und zählte sonst als Rutschen (17.10., Mocap-Lauf mit Flugphase)
        boden = min((x[2].z for x in sp), default=0.0) + 4.0
        rutsch = [((b - a) * unreal.Vector(1, 1, 0)).length() / (t1 - t0) for (t0, s0, a, _, _), (t1, s1, b, _, _) in zip(sp, sp[1:])
                  if s0 == s1 and t1 > t0 and a.z <= boden and b.z <= boden]
        tempo = sum(x[3] for x in sp) / max(len(sp), 1)
        blick = max((x[4] for x in sp), default=0.0)
        mittel = sum(rutsch) / max(len(rutsch), 1)
        st.setdefault("mess", {})[name] = (round(tempo), round(mittel), round(mittel / max(tempo, 1) * 100), round(blick))
        print(f"{TAG} Bewegung {name}: Tempo {tempo:.0f} cm/s, Standfuß rutscht {mittel:.0f} cm/s ({mittel / max(tempo, 1) * 100:.0f} %), Blick bis {blick:.0f}° neben der Kamera")
        if tempo_min is not None and tempo < tempo_min:
            err(f"{name}: Tempo {tempo:.0f} < {tempo_min:.0f}")
        if tempo_max is not None and tempo > tempo_max:
            err(f"{name}: Tempo {tempo:.0f} > {tempo_max:.0f}")
        if zur_kamera and blick > 10.0:
            err(f"{name}: Figur schaut bis {blick:.0f}° neben die Kamera (soll <= 10°)")
        if rutsch_max is not None and tempo > 50 and mittel > tempo * rutsch_max:
            err(f"{name}: Standfuß rutscht {mittel / tempo * 100:.0f} % (Grenze {rutsch_max * 100:.0f} %)")
    return fn


def ideal_rutsch(anim, v, richtung):
    # Rutsch-Messwert der idealen Wiedergabe: Mocap-Animation ohne Wurzelweg, Figur läuft mit v in richtung (Mesh-Koordinaten:
    # vorwärts +Y, links +X). Die Messung zeigt auch bei perfekter Wiedergabe etwas (Abrollen, Fußbewegung der Aufnahme) – Maßstab
    AL = unreal.AnimationLibrary
    seq = unreal.load_asset(anim if anim.startswith("/") else f"/Game/Ash/Characters/Animations/Bewegung/MH/Bogen/{anim}")
    def cs(bone, t):
        xf = unreal.Transform()
        for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
            xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
        return xf.translation
    L, t, roh = AL.get_sequence_length(seq), 0.0, []
    while t <= L:
        r = AL.get_bone_pose_for_time(seq, "root", t, False).translation
        bl, br = cs("ball_l", t) - r, cs("ball_r", t) - r
        seite, tief = ("l", bl) if bl.z < br.z else ("r", br)
        roh.append((t, seite, tief))
        t += 1.0 / 30.0
    boden = min(x[2].z for x in roh) + 4.0

    def rutsch(vv):
        pts = [(t_, s_, p_ + richtung * (vv * t_)) for t_, s_, p_ in roh]
        return [((b - a) * unreal.Vector(1, 1, 0)).length() / (t1 - t0) for (t0, s0, a), (t1, s1, b) in zip(pts, pts[1:]) if s0 == s1 and a.z <= boden and b.z <= boden]
    # 18.10.: läuft die Figur schneller als die Animation im Original (Bogen-Tempo = normales Tempo), spielt der Mischraum sie über die obere
    # Probenreihe schneller ab – das ideale Rutschen ist dann das bei ihrem eigenen Fuß-Tempo
    eigen = rutsch(0.0)
    vf = sum(eigen) / max(len(eigen), 1)
    if vf > 1.0 and v > vf:
        v = vf
    r = rutsch(v)
    return sum(r) / max(len(r), 1) / v


def beine(v):
    def fn():
        try:
            anim().set_editor_property("AshBogenBeine", v)
        except Exception as e:
            err(f"AshBogenBeine nicht setzbar: {e}")
    return fn


def run_speed():
    return pawn().get_editor_property("RunSpeed")


def sprint(an):
    def fn():
        pawn().call_method("SetShouldSprint_BPI", (an,))
    return fn


def wert_ist(label, getter, want):
    def fn():
        v = getter()
        print(f"{TAG} {label}: {v}")
        if v != want:
            err(f"{label}: {v}, erwartet {want}")
    return fn


def sitzen_kein_spannen():
    if zustand()[0] in (3, 4):
        err("Spannen im Sitzen")


if PART == "bewegung":
    STEPS = [(6.0, setup), (6.2, an_wand), (6.5, equip("Weapon_Bow")), (8.0, frei_seitlich)]
    t = 8.2
    # S7even 17.10. (nach Runde 3): Bewegung mit Bogen voll aus dem Mocap-Paket, keine Mischungen, Tempo wie Mocap
    # (Fuß-Tempo der Mocap-Läufe je Richtung, AshBogenTempoSt/Cr an der Figur) – Füße dürfen kaum rutschen
    # Sollwerte aus der Figur (bogen_setup.py mocap misst das Fuß-Tempo der Mocap-Läufe)
    FC = unreal.get_default_object(NORMAL)
    T_ST, T_CR, T_SPRINT, T_ZIEL = (list(FC.get_editor_property("AshBogenTempoSt")), list(FC.get_editor_property("AshBogenTempoCr")),
                                    FC.get_editor_property("SprintSpeed"), FC.get_editor_property("AshBogenZielAnteil"))   # Sprint wie ohne Bogen (18.10.)
    # Rutsch-Grenze = Messwert der idealen Wiedergabe + 15 Punkte (Archer-Läufe ohne Zielen + 20, Streuung 27–35 % bei ideal 17)
    V, R, LI = unreal.Vector(0, 1, 0), unreal.Vector(-1, 0, 0), unreal.Vector(0, -1, 0)
    # Archer 18.10.: gesenkt mit allen Richtungen zur Kamera (seitwärts/rückwärts prüft archer_bewegung), hier vorwärts im Tempo AshBogenTempoSt[0]
    I_VOR = ideal_rutsch(ARCHER + "A_Ash_BowMove_IP_Run_Fwd", T_ST[0], V)
    print(f"{TAG} Bewegung gesenkt: ideale Archer-Wiedergabe misst {I_VOR * 100:.0f} %")
    STEPS += [(t, zug(0))] + [(t + 0.3 + i / 30.0, probe) for i in range(40)] + \
             [(t + 1.7, zug(None)), (t + 1.75, auswerten("gesenkt vorwärts (Archer)", tempo_min=0.88 * T_ST[0], tempo_max=1.12 * T_ST[0], rutsch_max=I_VOR + 0.20))]
    t += 2.2
    for name, g, idx_, anims in (("seitwärts", 90, 2, (ARCHER + "A_Ash_BowMove_IP_Walk_Right_RF_Aim", ARCHER + "A_Ash_BowMove_IP_Run_Right_Aim_RF")),
                                 ("rückwärts", 180, 4, (ARCHER + "A_Ash_BowMove_IP_Walk_Bwd_Aim", ARCHER + "A_Ash_BowMove_IP_Run_Bwd_Aim"))):
        soll = T_ZIEL * T_ST[idx_]
        rv = R if g == 90 else LI
        STEPS += [(t, rechts(False)), (t + 0.3, zug(g))] + [(t + 0.6 + i / 30.0, probe) for i in range(30)] + \
                 [(t + 1.7, zug(None)), (t + 1.75, auswerten(f"zielen {name}", tempo_min=0.85 * soll, tempo_max=1.15 * soll,
                                                               rutsch_max=max(ideal_rutsch(anims[0], soll, rv), ideal_rutsch(anims[1], T_ST[idx_], rv)) + 0.15)), (t + 1.8, rechts(True))]
        t += 2.3
    # Sprint mit Bogen: Bow_Sprint im eigenen Tempo (AshBogenSprintTempo)
    # erst nach dem Anlauf messen (ESRPG beschleunigt auf das Sprint-Tempo)
    I_SPRINT = ideal_rutsch("A_Ash_BowMocap_Sprint", T_SPRINT, V)
    STEPS += [(t, sprint(True)), (t + 0.05, zug(0))] + [(t + 0.9 + i / 30.0, probe) for i in range(30)] + \
             [(t + 2.0, zug(None)), (t + 2.05, sprint(False)), (t + 2.1, auswerten("Sprint mit Bogen (Mocap)", tempo_min=0.88 * T_SPRINT, tempo_max=1.12 * T_SPRINT, rutsch_max=I_SPRINT + 0.18))]   # Streuung 17.10.: 19/20/20/22/22/19 % bei Grenze 22 -> +18 Punkte
    t += 2.7
    # geduckt seitwärts (Bow_Cr_Run_90, AshBogenTempoCr[2])
    # erst losgehen, dann ducken: zug() setzt die Figur an den Startpunkt (Steh-Höhe) – geduckt fiele sie kurz und ESRPG höbe das Ducken auf
    # geduckt (Richtungs-Animationen im Paket) weiter zur Kamera: seitwärts Bow_Cr_Run_90R im Tempo AshBogenTempoCr[2]
    STEPS += [(t, zug(90)), (t + 0.3, lambda: pawn().crouch(False)), (t + 0.7, lambda: st.update(sp=[]))] + [(t + 0.75 + i / 30.0, probe) for i in range(40)] + \
             [(t + 2.1, zug(None)), (t + 2.15, auswerten("geduckt seitwärts (Archer)", tempo_min=0.88 * T_CR[2], tempo_max=1.12 * T_CR[2], rutsch_max=ideal_rutsch(ARCHER + "A_Ash_BowMove_IP_Crouch_Right", T_CR[2], R) + 0.20)),   # schneller abgespielt (18.10.)
              (t + 2.2, lambda: pawn().un_crouch(False))]
    t += 2.8
    # zielen: langsam
    STEPS += [(t, rechts(False)), (t + 0.3, zug(0))] + [(t + 0.6 + i / 30.0, probe) for i in range(30)] + \
             [(t + 1.7, zug(None)), (t + 1.75, auswerten("zielen vorwärts", tempo_min=0.85 * T_ZIEL * T_ST[0], tempo_max=1.15 * T_ZIEL * T_ST[0],
                                                           rutsch_max=max(ideal_rutsch(ARCHER + "A_Ash_BowMove_IP_Walk_Fwd_Aim", T_ZIEL * T_ST[0], V), ideal_rutsch(ARCHER + "A_Ash_BowMove_IP_Run_Fwd_Aim", T_ZIEL * T_ST[0], V)) + 0.15)), (t + 1.8, rechts(True))]
    t += 2.3
    # geduckt: Schuss geduckt (1,3 s = voll gespannt -> seit Task 10 starker Schuss), Sprint geduckt ohne Bow_Sprint
    STEPS += [(t, geben("Ammo_Arrow_Wood", 5)), (t + 0.1, lambda: pawn().crouch(False)), (t + 0.6, rechts(False)), (t + 1.0, links(False)),
              (t + 2.3, links(True)), (t + 2.45, wert_ist("Schuss geduckt", montage_anim, "A_Ash_BowMove_IP_Crouch_Shoot_2_Aim_02")), (t + 2.6, rechts(True)),
              (t + 3.0, sprint(True)), (t + 3.05, zug(0)), (t + 3.75, lambda: print(f"{TAG} geduckt sprinten: geduckt {pawn().get_editor_property('character_movement').is_crouching()}, IsSprinting {pawn().get_editor_property('IsSprinting')}, AshIsCrouching {anim().get_editor_property('AshIsCrouching')}")),
              (t + 3.8, lambda: pawn().get_editor_property('character_movement').is_crouching() and anim().get_editor_property("AshBogenSprint") and err("geduckt sprinten spielt Bow_Sprint (AshBogenSprint an)")),
              (t + 3.9, zug(None)), (t + 3.95, sprint(False)), (t + 4.0, lambda: pawn().un_crouch(False))]
    t += 4.6
    # Sprung / Sitzen: kein Spannen; Zielen beendet den Sprint
    STEPS += [(t, rechts(False)), (t + 0.3, lambda: pawn().jump()), (t + 0.45, links(False)), (t + 0.6, lambda: zustand()[0] in (3, 4) and err(f"Spannen im Sprung: Zustand {zustand()}")), (t + 0.65, links(True)),
              (t + 1.6, rechts(True)), (t + 1.8, lambda: pawn().call_method("AshSitzenTaste")), (t + 3.5, rechts(False)), (t + 3.8, links(False)),
              (t + 4.0, sitzen_kein_spannen), (t + 4.05, links(True)), (t + 4.1, rechts(True)),
              (t + 4.2, lambda: pawn().call_method("AshAufstehen")), (t + 6.0, sprint(True)), (t + 6.05, zug(0)), (t + 6.8, rechts(False)),
              (t + 7.3, wert_ist("Sprint nach Zielen", lambda: pawn().get_editor_property("IsSprinting"), False)), (t + 7.4, zug(None)), (t + 7.45, sprint(False)),
              (t + 7.5, rechts(True)), (t + 7.8, lambda: print(f"{TAG} Messungen {st.get('mess')}")), (t + 8.0, None)]

if PART == "duck":
    def duck_info(label):
        def fn():
            p = pawn()
            print(f"{TAG} Duck {label}: geduckt {p.get_editor_property('character_movement').is_crouching()}, ShouldAiming {p.get_editor_property('ShouldAiming')}, "
                  f"Zustand {zustand()}, Montage {montage_anim()}, MaxWalk {p.get_editor_property('character_movement').get_editor_property('max_walk_speed'):.0f}, "
                  f"AshIsCrouching {anim().get_editor_property('AshIsCrouching')}, AshBogenSprint {anim().get_editor_property('AshBogenSprint')}")
        return fn
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 5)), (8.0, rechts(False)), (8.5, duck_info("stehend zielen")),
             (8.6, rechts(True)), (9.0, lambda: pawn().crouch(False)), (9.6, duck_info("geduckt")), (9.7, rechts(False)), (10.2, duck_info("geduckt zielen")),
             (10.3, links(False)), (10.8, duck_info("geduckt gedrückt")), (11.6, links(True)), (11.75, duck_info("geduckt losgelassen")), (12.0, rechts(True)),
             (12.3, sprint(True)), (12.4, lambda: st.update(frei_yaw=0.0, start=pawn().get_actor_location())), (12.45, zug(0)), (13.2, duck_info("geduckt sprint")),
             (13.3, zug(None)), (13.35, sprint(False)), (13.6, None)]

PUPPE = "Kampf_Bandit_A"   # Rückstoß gibt es nur über den Treffer-Haken von Bandit/Wolf (AshRueckstoss), Kampf_Puppe_A hat ihn nicht
K_NAMEN = ["None", "L1", "L2", "L3", "L4", "H0", "H1", "H2", "H3", "Lauf", "Konter", "B1", "B2", "B3", "B4", "B5"]


def puppe():
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor) if a.get_actor_label() == PUPPE), None)


def kampf():
    return pawn().get_component_by_class(unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshKampf").generated_class())


def vor_puppe():
    p, z = pawn(), puppe()
    if not z:
        err(f"{PUPPE} nicht gefunden")
        return
    tl = z.get_actor_location()
    p.set_actor_location(unreal.Vector(tl.x - 120.0, tl.y, p.get_actor_location().z), False, True)
    yaw = unreal.MathLibrary.find_look_at_rotation(p.get_actor_location(), tl).yaw
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    p.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)
    st["puppe0"] = (float(z.get_editor_property("Health")), z.get_actor_location())
    st["ks"] = []


def k_probe():
    k = kampf()
    n = K_NAMEN[k.get_editor_property("Schlag")] if k else "?"
    if not st.setdefault("ks", []) or st["ks"][-1] != n:
        st["ks"].append(n)


def schlag_pruefen():
    seq = [x for x in st.get("ks", []) if x != "None"]
    z = puppe()
    h0, l0 = st["puppe0"]
    h1, l1 = float(z.get_editor_property("Health")), z.get_actor_location()
    weg = ((l1 - l0) * unreal.Vector(1, 1, 0)).length()
    print(f"{TAG} Bogen-Schlag: Folge {seq}, Puppe Leben {h0:.0f} -> {h1:.0f}, zurück {weg:.0f} cm, Zustand {zustand()}")
    if seq[:3] != ["B1", "B2", "B3"]:
        err(f"Bogen-Schlag: Folge {seq} statt B1-B2-B3")
    if h1 >= h0:
        err("Bogen-Schlag: Puppe ohne Schaden")
    if weg < 15.0:
        err(f"Bogen-Schlag: Puppe weicht nur {weg:.0f} cm zurück (soll >= 15)")


def kein_schlag_beim_zielen():
    k = kampf()
    if k and k.get_editor_property("Schlag") != 0:
        err(f"beim Zielen startete ein Schlag ({K_NAMEN[k.get_editor_property('Schlag')]})")


def f_taste():
    # Essential 19.10.: Bogen-Schlag liegt auf F (AshNahkampf) -> AC_AshBogen.BgSchlagTaste (im Einzelspieler-Play = Server)
    b = bogen()
    if not b:
        err("F: kein Bogen-Bauteil")
        return
    b.call_method("BgSchlagTaste")


if PART == "schlag":
    # Taste F je Schlag (gemerkt wird nur der nächste – wie beim Faustkampf): B1 sofort, F in B1 -> B2 ab 40 %, F in B2 -> B3
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, vor_puppe), (8.2, f_taste), (8.7, f_taste), (9.5, f_taste)] + [(8.2 + i / 30.0, k_probe) for i in range(120)] + \
            [(12.3, schlag_pruefen), (12.5, rechts(False)), (12.9, f_taste), (13.2, kein_schlag_beim_zielen), (13.4, rechts(True)), (13.6, None)]
    STEPS.sort(key=lambda x: x[0])   # Proben zwischen die Klicks (ein Schritt je Bild)


def kombo_probe():
    k = kampf()
    n = K_NAMEN[k.get_editor_property("Schlag")] if k else "?"
    m = montage_anim()
    if n != "None" and (not st.setdefault("kombo", []) or st["kombo"][-1][0] != n):
        st["kombo"].append((n, m))


def kombo_pruefen():
    # S7even 17.10. nachmittags: Nahkampf als Kombo, harte Paket-Schläge dabei -> drei leichte, dann zwei harte (Bow_Melee04/05_Hard)
    folge = st.pop("kombo", [])
    print(f"{TAG} Bogen-Kombo: {folge}")
    if [r for r, _ in folge][:5] != ["B1", "B2", "B3", "B4", "B5"]:
        err(f"Bogen-Kombo: Folge {[r for r, _ in folge]} statt B1..B5")
    soll = {"B1": "A_Ash_BowMocap_Melee_1", "B2": "A_Ash_BowMocap_Melee_2_Light", "B3": "A_Ash_BowMocap_Melee_4_Light", "B4": "A_Ash_BowMocap_Melee_4_Hard", "B5": "A_Ash_BowMocap_Melee_5_Hard"}
    for r, m in folge[:5]:
        if m and not m.startswith(soll.get(r, "?").replace("_MH", "")):
            err(f"Bogen-Kombo {r}: spielt {m}, soll {soll.get(r)}")


if PART == "schlag_kombo":
    # fünf Klicks, je einer pro Schlag (gemerkt wird nur der nächste); Proben bis alle fünf durch sind
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, vor_puppe)]
    for i, t in enumerate((8.2, 8.7, 9.4, 10.2, 11.0)):
        STEPS += [(t, links(False)), (t + 0.05, links(True))]
    STEPS += [(8.2 + i / 30.0, kombo_probe) for i in range(210)] + [(15.3, kombo_pruefen), (15.5, None)]
    STEPS.sort(key=lambda x: x[0])

# S7even 18.10. morgens: „Wenn ich nur links klicke, zielt er zuerst kurz, bevor er den Nahkampf macht“ – die Mocap-Bogen-Schläge
# beginnen alle in der Zielhaltung (Zughand am Gesicht). Probe: Zughand relativ zum Becken im Mesh-Raum (vorn = +Y); Zughaltung =
# Hand hoch (z > 35) und hinter der Schulterlinie (y < -5)
def zughand_probe():
    m = pawn().get_editor_property("mesh")
    rs = unreal.RelativeTransformSpace.RTS_COMPONENT
    hr = m.get_socket_transform("hand_r", rs).translation - m.get_socket_transform("pelvis", rs).translation
    st.setdefault("zh", []).append((round(hr.y, 1), round(hr.z, 1), montage_anim()))


def zughand_pruefen():
    zh = st.get("zh", [])
    zug = [x for x in zh if x[1] > 35.0 and x[0] < -5.0]
    print(f"{TAG} Einstieg: {len(zh)} Proben, Zughaltung in {len(zug)}: {zug[:6]}, Montagen {sorted({x[2] for x in zh if x[2]})}")
    if not any(x[2] for x in zh):
        err("Einstieg: kein Bogen-Schlag gespielt")
    if zug:
        # Essential 19.10.: Attack_01 holt zu Beginn mit der Zughand am Kopf aus (Ausholen des Pakets, keine Mocap-Zielhaltung) -> nur melden
        if all("Attack" in (x[2] or "") for x in zug):
            print(f"{TAG} Einstieg: Ausholen mit der Zughand am Kopf in {len(zug)} Proben (Essential-Schlag, Handtest entscheidet)")
        else:
            err(f"Einstieg: Zughand {len(zug)} Proben in Zielhaltung vor dem Schlag ({zug[:3]})")


if PART == "schlag_einstieg":   # erster Schlag aus dem Stand und Übergang zum zweiten: nie Zughaltung
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, vor_puppe), (8.2, links(False)), (8.25, links(True)),
             (8.8, links(False)), (8.85, links(True))] + [(8.2 + k / 60.0, zughand_probe) for k in range(96)] + [(9.9, zughand_pruefen), (10.0, None)]
    STEPS.sort(key=lambda x: x[0])

if PART == "schlag_kombo_ziel":   # S7even 18.10. nachmittags: „aimt während den Schlägen kurz“ – ganze Kombo B1..B5 + Ende, nie Zughaltung
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, vor_puppe)]
    for i, t in enumerate((8.2, 8.9, 9.6, 10.4, 11.3)):
        STEPS += [(t, f_taste)]
    STEPS += [(8.2 + k / 60.0, zughand_probe) for k in range(330)] + [(13.8, zughand_pruefen), (14.0, None)]
    STEPS.sort(key=lambda x: x[0])

def k_spur(label):
    def fn():
        k = kampf()
        w = {v: k.get_editor_property(v) for v in ("Schlag", "Puffer", "Naechster", "SchlagZeit")}
        print(f"{TAG} Kampf {label}: {w}, Montage {montage_anim()}, Zustand {zustand()}, ShouldCharging {pawn().get_editor_property('ShouldCharging')}")
    return fn


if PART == "schlag_diag":
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, vor_puppe), (8.2, links(False)), (8.3, k_spur("nach Drücken")), (8.35, links(True)),
             (8.6, k_spur("0,4 s")), (9.2, k_spur("1 s")), (10.5, lambda: kampf().call_method("Eingabe", (False,))), (10.6, k_spur("direkt Eingabe")),
             (11.2, k_spur("direkt 0,6 s")), (12.5, None)]

DODGE_C = "/Game/Ash/Systems/Combat/AC_AshDodge"


def ausweichen(name, x, y, soll):
    def fn():
        import math
        p = pawn()
        p.call_method("ChangeEnergy", (1000.0, False))
        st["aw"] = {"name": name, "soll": soll, "ort": p.get_actor_location(), "gier": p.get_actor_rotation().yaw, "montage": []}
        p.get_component_by_class(unreal.load_asset(DODGE_C).generated_class()).call_method("AltDruck", (unreal.Vector2D(x, y),))
    return fn


def aw_probe():
    if "aw" in st:
        dg = abs((pawn().get_actor_rotation().yaw - st["aw"]["gier"] + 540.0) % 360.0 - 180.0)
        st["aw"]["dreh"] = max(st["aw"].get("dreh", 0.0), dg)
        m = montage_anim()
        if m and (not st["aw"]["montage"] or st["aw"]["montage"][-1] != m):
            st["aw"]["montage"].append(m)


def aw_soll(bogen_anim, weit_min=90.0, dreh_max=None):
    def fn():
        import math
        p, r = pawn(), st.pop("aw")
        # Prüfer 18.10.: schräg ausweichen mit Bogen riss die Figur in einem Bild 45° herum -> mit Bogen keine Drehung
        if dreh_max is not None and r.get("dreh", 0.0) > dreh_max:
            err(f"Ausweichen {r['name']}: Figur dreht sich um {r['dreh']:.0f}° (höchstens {dreh_max:.0f}°)")
        d = p.get_actor_location() - r["ort"]
        rot = unreal.Rotator(roll=0.0, pitch=0.0, yaw=r["gier"])
        vor, rechts = unreal.MathLibrary.get_forward_vector(rot), unreal.MathLibrary.get_right_vector(rot)
        w = math.degrees(math.atan2(d.x * rechts.x + d.y * rechts.y, d.x * vor.x + d.y * vor.y))
        weit = math.hypot(d.x, d.y)
        fehler = (w - r["soll"] + 540.0) % 360.0 - 180.0
        print(f"{TAG} Ausweichen {r['name']}: Richtung {w:.0f}° (soll {r['soll']}°), {weit:.0f} cm, Montagen {r['montage']}")
        if abs(fehler) > 30.0 or weit < weit_min:
            err(f"Ausweichen {r['name']}: Richtung {w:.0f}° statt {r['soll']}° oder zu kurz ({weit:.0f} cm, soll >= {weit_min:.0f})")
        if isinstance(bogen_anim, str):
            if bogen_anim not in r["montage"]:
                err(f"Ausweichen {r['name']}: {bogen_anim} lief nicht ({r['montage']})")
        elif any("Bow_" in m and "Dodge" in m for m in r["montage"]) != bogen_anim:
            err(f"Ausweichen {r['name']}: Bogen-Animation {'fehlt' if bogen_anim else 'gespielt, soll normale Rolle'} ({r['montage']})")
    return fn


def an_platz():
    p = pawn()
    p.set_actor_location(SPOT_PLAYER, False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0))


if PART == "ausweichen":
    STEPS = [(6.0, setup), (6.3, lambda: kamera_um(0.0)()), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 5))]
    t = 8.0
    # Archer 18.10.: alle vier Richtungen aus dem Archer-Satz (echter Wurzelweg vorn 210, hinten 98, links 94, rechts 132 cm). Prüfer 18.10.:
    # es kamen nur ~75 % an, weil EndRoll das Bogen-Ausweichen nach SchrittSekunden (0,45 s) abwürgte -> jetzt mindestens 90 % des Wegs
    for name, x, y, soll, mit_bogen, weit_min in (("zurück", 0.0, -1.0, 180.0, "A_Ash_BowMove_Dodge_B_01", 88.0), ("links", -1.0, 0.0, -90.0, "A_Ash_BowMove_Dodge_L_01", 85.0),
                                                  ("rechts", 1.0, 0.0, 90.0, "A_Ash_BowMove_Dodge_R_01", 119.0), ("vorn", 0.0, 1.0, 0.0, "A_Ash_BowMove_Dodge_F_01", 189.0)):
        # Kamera hinter die Figur (an_platz dreht nur die Figur – sonst Dreh-Schritt im Stand vor dem Ausweichen)
        STEPS += [(t, lambda: (an_platz(), kamera_um(0.0)())), (t + 0.3, ausweichen(name, x, y, soll))] + [(t + 0.35 + i / 30.0, aw_probe) for i in range(40)] + [(t + 1.8, aw_soll(mit_bogen, weit_min))]
        t += 2.3
    # schräg vorn-links: gerade vor, ohne Drehung
    STEPS += [(t, lambda: (an_platz(), kamera_um(0.0)())), (t + 0.3, ausweichen("schräg vorn-links", -0.7, 0.7, 0.0))] + [(t + 0.32 + i / 60.0, aw_probe) for i in range(80)] + \
             [(t + 1.8, aw_soll("A_Ash_BowMove_Dodge_F_01", 189.0, dreh_max=10.0))]
    t += 2.3
    STEPS += [(t, an_platz), (t + 0.05, lambda: kamera_um(0.0)()), (t + 0.3, rechts(False)), (t + 0.6, merken("aw0")), (t + 0.7, links(False)), (t + 1.2, zustand_ist("spannen vor dem Ausweichen", 3)),
              (t + 1.3, ausweichen("beim Spannen", 0.0, -1.0, 180.0))] + [(t + 1.35 + i / 30.0, aw_probe) for i in range(28)] + \
             [(t + 2.35, aw_soll("A_Ash_BowMove_Dodge_B_01_Aim", 60.0)), (t + 1.8, lambda: zustand()[0] in (3, 4) and err(f"Spannen läuft nach dem Ausweichen weiter {zustand()}")),
              (t + 1.9, links(True)), (t + 2.3, verbraucht("Ausweichen beim Spannen", "aw0", 0, 0, 0)), (t + 2.4, rechts(True)), (t + 2.7, None)]
    STEPS.sort(key=lambda x: x[0])

def _lib():
    return unreal.get_default_object(unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Game/Libraries/BP_DamageSystemLibrary").generated_class())


def _bpl(name, *args):
    try:
        return _lib().call_method(name, args + (world(),))
    except TypeError:
        return _lib().call_method(name, (world(),) + args)


def treffer_von(label, hinten=False):
    # Angreifer 150 cm vor (bzw. hinter) die Figur stellen und 10 Schaden über ESRPGs Schadensweg zufügen
    def fn():
        p = pawn()
        b = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor) if a.get_actor_label() == "Kampf_Bandit_A")
        rot = p.get_actor_rotation()
        vor = unreal.MathLibrary.get_forward_vector(rot)
        b.set_actor_location(p.get_actor_location() + vor * (-150.0 if hinten else 150.0), False, True)
        typ = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee").generated_class()
        data = _bpl("MakeCommonDamageData", 10.0, typ, False)
        data = data[-1] if isinstance(data, tuple) else data
        _bpl("ApplyAdvancedPointDamage", p, data, b.get_actor_location(), unreal.HitResult(), None, b)
        st["tr"] = {"label": label, "montage": []}
    return fn


def tr_probe():
    if "tr" in st:
        m = montage_anim()
        if m and (not st["tr"]["montage"] or st["tr"]["montage"][-1] != m):
            st["tr"]["montage"].append(m)


# Treffer von vorn mit Bogen (aufrecht, ohne Zielen): zufällig eine von drei Varianten; Archer 18.10.: Treffer auf der Stelle (der Rückstoß
# kommt vom Spiel, die großen Root-Motion-Taumler 1,1–1,5 m bleiben für schwere Treffer)
TREFFER_VORN = ("A_Ash_BowMove_Hit_Reaction_IP_F_01", "A_Ash_BowMove_Hit_Reaction_IP_F_02", "A_Ash_BowMove_Hit_Reaction_IP_F_03")


def tr_soll(anim):
    def fn():
        r = st.pop("tr", {"label": "?", "montage": []})
        print(f"{TAG} Treffer {r['label']}: Montagen {r['montage']}, Zustand {zustand()}")
        erlaubt = anim if isinstance(anim, tuple) else (anim,)
        if not any(a in r["montage"] for a in erlaubt):
            err(f"Treffer {r['label']}: {' / '.join(erlaubt)} lief nicht ({r['montage']})")
        st.setdefault("tr_alle", []).extend(m for m in r["montage"] if m in erlaubt)
    return fn


def tr_vielfalt():
    gesehen = sorted(set(st.pop("tr_alle", [])))
    print(f"{TAG} Treffer vorn: Varianten {gesehen}")
    if len(gesehen) < 2:
        err(f"Treffer vorn: nur {gesehen} in 6 Treffern (zufällig aus {TREFFER_VORN})")


if PART == "treffer":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 5)), (8.0, rechts(False)), (8.3, merken("tr0")),
             (8.4, links(False)), (9.0, zustand_ist("spannen vor dem Treffer", 3)), (9.1, treffer_von("vorn beim Spannen"))] + \
            [(9.12 + i / 30.0, tr_probe) for i in range(30)] + [(10.2, tr_soll("A_Ash_BowMove_Hit_Reaction_IP_F_01_Aim")),
             (10.25, lambda: zustand()[0] in (3, 4) and err(f"Spannen läuft nach dem Treffer weiter {zustand()}")), (10.3, links(True)),
             (10.6, verbraucht("Treffer beim Spannen", "tr0", 0, 0, 0)), (10.7, rechts(True)),
             (12.8, treffer_von("hinten", hinten=True))] + [(12.82 + i / 30.0, tr_probe) for i in range(30)] + [(13.9, tr_soll("A_Ash_BowMove_Hit_Reaction_IP_B_01")),
             (14.0, lambda: pawn().crouch(False)), (16.6, treffer_von("geduckt vorn"))] + [(16.62 + i / 30.0, tr_probe) for i in range(30)] + \
            [(17.7, tr_soll("A_Ash_BowMove_Crouch_Hit_Reaction_IP_01")), (17.8, lambda: pawn().un_crouch(False)), (18.2, None)]
    STEPS.sort(key=lambda x: x[0])

if PART == "treffer_vorn":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow"))]
    for k in range(6):
        t = 8.0 + k * 3.5   # ESRPG-Sperre zwischen zwei Treffer-Reaktionen: bei 2,2 s Abstand fiel jede zweite aus
        STEPS += [(t, treffer_von(f"vorn {k + 1}"))] + [(t + 0.02 + i / 30.0, tr_probe) for i in range(36)] + [(t + 1.3, tr_soll(TREFFER_VORN))]   # 6 x 10 Schaden überlebt die Figur
    STEPS += [(8.0 + 6 * 3.5, tr_vielfalt), (8.2 + 6 * 3.5, None)]
    STEPS.sort(key=lambda x: x[0])

def kamera_um(grad):
    def fn():
        c = pawn().get_controller()
        st["kam"] = pawn().get_actor_rotation().yaw + grad
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=st["kam"]))
        st["dr"] = []
    return fn


def dr_probe():
    m = montage_anim()
    if m and (not st.setdefault("dr", []) or st["dr"][-1] != m):
        st["dr"].append(m)


def dr_soll(label, anim):
    def fn():
        d = abs((pawn().get_actor_rotation().yaw - st["kam"] + 180.0) % 360.0 - 180.0)
        mont = st.pop("dr", [])
        print(f"{TAG} Drehen {label}: Montagen {mont}, Figur {d:.0f}° neben der Kamera")
        if anim and anim not in mont:
            err(f"Drehen {label}: {anim} lief nicht ({mont})")
        if not anim and any("Turn" in m for m in mont):
            err(f"Drehen {label}: Dreh-Schritt in Bewegung ({mont})")
        if d > 25.0:
            err(f"Drehen {label}: Figur {d:.0f}° neben der Kamera (soll <= 25)")
    return fn


if PART == "drehen":
    # Archer 18.10.: mit Bogen folgt die Figur immer der Kamera, ohne und mit Zielen, auch geduckt (Dreh-Schritte im Stand: Plan Aufgabe 4)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.0, rechts(False)), (8.5, kamera_um(70.0))] + [(8.55 + i / 30.0, dr_probe) for i in range(35)] + \
            [(9.8, dr_soll("beim Zielen", None)), (10.0, lambda: pawn().crouch(False)), (10.5, kamera_um(90.0))] + [(10.55 + i / 30.0, dr_probe) for i in range(35)] + \
            [(11.8, dr_soll("geduckt beim Zielen", None)), (11.9, rechts(True)), (12.0, lambda: pawn().un_crouch(False)), (12.3, None)]


def sterben():
    pawn().call_method("ChangeHealth", (-100000.0, False, None))
    st["dr"] = []


def liegt():
    p = pawn()
    body = p.get_editor_property("mesh")
    hit = unreal.SystemLibrary.line_trace_single(world(), body.get_socket_location("pelvis") + unreal.Vector(0, 0, 50), body.get_socket_location("pelvis") - unreal.Vector(0, 0, 300),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [p], unreal.DrawDebugTrace.NONE, True)
    pel = body.get_socket_location("pelvis").z - (hit.to_tuple()[4].z if hit else 0.0)
    mont = st.pop("dr", [])
    print(f"{TAG} Tod: Montagen {mont}, Becken {pel:.0f} cm über dem Boden")
    if "A_Ash_BowMove_Death_05" not in mont:   # Archer: Treffer von vorn -> fällt nach hinten (Becken -94 cm rückwärts)
        err(f"Tod mit Bogen: A_Ash_BowMove_Death_05 lief nicht ({mont})")
    if pel > 40.0:
        err(f"Tod mit Bogen: Figur liegt nicht (Becken {pel:.0f} cm)")


if PART == "tod":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.0, treffer_von("vorn")), (8.5, lambda: st.pop("tr", None)), (9.5, sterben)] +             [(9.55 + i / 30.0, dr_probe) for i in range(60)] + [(12.0, liegt), (12.3, None)]
    STEPS.sort(key=lambda x: x[0])


def luft_werte():
    a = anim()
    w = {k: a.get_editor_property(k) for k in ("AshBogen", "AshBogenBeineAnders", "AshBogenBeineFaust", "AshBogenZiel")}
    w["IsInAir"] = None
    for n in ("IsInAir", "Is In Air", "Is in Air", "bIsInAir", "IsFalling"):
        try:
            w["IsInAir"] = a.get_editor_property(n)
            break
        except Exception:
            pass
    if w["IsInAir"] is None:
        w["IsInAir"] = pawn().get_editor_property("character_movement").is_falling()
    m = montage_anim()
    print(f"{TAG} Sprung: {w}, Montage {m}")
    if not w["IsInAir"]:
        err("Sprung: Figur nicht in der Luft (Prüfweg)")
        return
    # S7even 17.10.: Sprung voll aus dem Mocap-Paket (Bow_St_Jump_*), keine Mischung Bogen-Oberkörper + normale Sprung-Beine
    if not (m or "").startswith("Bow_St_Jump_"):
        err(f"Sprung: in der Luft läuft keine Mocap-Sprung-Montage ({m})")


def landung_pruefen():
    m = montage_anim()
    luft = pawn().get_editor_property("character_movement").is_falling()
    print(f"{TAG} Landung: Montage {m}, in der Luft {luft}")
    if luft:
        err("Landung: Figur noch in der Luft")
    elif not (m or "").startswith("Bow_St_Jump_"):
        err(f"Landung: keine Mocap-Landung ({m})")


def leerlauf_pruefen():
    mont = st.pop("dr", [])
    print(f"{TAG} Leerlauf: Montagen {mont}")
    # S7even 18.10. (Auswahl): im Stand nach einer Weile B2 = Bow_InPlace_Idle_02 (Zeile Ash_Bogen_Archer_Leerlauf)
    if "A_Ash_BowMove_IP_Idle_02" not in mont:
        err(f"Leerlauf: Bow_InPlace_Idle_02 lief nicht nach 14 s ({mont})")


if PART == "extras":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.5, lambda: pawn().jump()), (8.85, luft_werte), (9.45, landung_pruefen),
             (10.5, lambda: st.update(dr=[]))] + \
            [(10.5 + i / 10.0, dr_probe) for i in range(140)] + [(24.6, leerlauf_pruefen), (24.8, None)]
    STEPS.sort(key=lambda x: x[0])


def tod_ohne_pruefen():
    mont = st.pop("dr", [])
    body = pawn().get_editor_property("mesh")
    hit = unreal.SystemLibrary.line_trace_single(world(), body.get_socket_location("pelvis") + unreal.Vector(0, 0, 50), body.get_socket_location("pelvis") - unreal.Vector(0, 0, 300),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pawn()], unreal.DrawDebugTrace.NONE, True)
    pel = body.get_socket_location("pelvis").z - (hit.to_tuple()[4].z if hit else 0.0)
    print(f"{TAG} Tod ohne Bogen: Montagen {mont}, Becken {pel:.0f} cm")
    if any("Bow_" in m for m in mont):
        err(f"Tod ohne Bogen spielt Bogen-Animation ({mont})")
    if pel > 40.0:
        err(f"Tod ohne Bogen: Figur liegt nicht ({pel:.0f} cm)")


if PART == "ohne":
    STEPS = [(6.0, setup), (6.2, an_platz), (8.0, treffer_von("vorn ohne Bogen"))] + [(8.02 + i / 30.0, tr_probe) for i in range(30)] +             [(9.1, tr_soll("AS_BH_Hurt_Light_F_Seq_MH")), (11.0, sterben)] + [(11.05 + i / 30.0, dr_probe) for i in range(60)] + [(13.5, tod_ohne_pruefen), (13.8, None)]
    STEPS.sort(key=lambda x: x[0])


def schuss_lesen(key):
    def fn():
        # Tempo merkt sich AC_AshBogen beim Schuss (LetztesTempo) – ein voller Schuss ist nach 2 Bildern schon gelandet
        st[key] = bogen().get_editor_property("LetztesTempo")
        m = montage_anim()
        if m and "Shoot" in m:
            st[key + "_m"] = m
    return fn


def schuss_soll(key, anim, tmin, tmax):
    def fn():
        v, m = st.get(key, 0.0), st.get(key + "_m")
        print(f"{TAG} Schuss {key}: Tempo {v:.0f}, Montage {m}")
        if m != anim:
            err(f"Schuss {key}: Montage {m}, erwartet {anim}")
        if not (tmin <= v <= tmax):
            err(f"Schuss {key}: Tempo {v:.0f}, erwartet {tmin:.0f}..{tmax:.0f}")
    return fn


def blick_merken():
    r = pawn().get_controller().get_control_rotation()
    st["blick0"] = (r.yaw, r.pitch)
    st["pendel"] = 0.0


def pendel_probe():
    r = pawn().get_controller().get_control_rotation()
    y0, p0 = st["blick0"]
    d = max(abs((r.yaw - y0 + 180.0) % 360.0 - 180.0), abs(r.pitch - p0))
    st["pendel"] = max(st["pendel"], d)


def pendel_soll():
    r = pawn().get_controller().get_control_rotation()
    y0, p0 = st["blick0"]
    rest = max(abs((r.yaw - y0 + 180.0) % 360.0 - 180.0), abs(r.pitch - p0))
    print(f"{TAG} Zittern: größtes Pendeln {st['pendel']:.2f}°, danach Rest {rest:.2f}°, Zustand {zustand()}")
    if st["pendel"] < 0.3:
        err(f"Zittern: Zielrichtung pendelt nicht ({st['pendel']:.2f}°)")
    if zustand()[0] in (3, 4):
        err("Zittern: nach 8 s voll gespannt läuft das Spannen noch")
    if rest > 0.2:
        err(f"Zittern: Zielrichtung nach dem Abbruch nicht zurück ({rest:.2f}°)")


if PART == "gefuehl":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 10)), (8.0, rechts(False)),
             (8.3, links(False)), (8.8, links(True))] + [(8.82 + i / 60.0, schuss_lesen("halb")) for i in range(20)] + \
            [(9.3, schuss_soll("halb", "A_Ash_BowMove_IP_Shoot_2_Aim", 7300.0, 10200.0)),
             (10.0, links(False)), (11.3, links(True))] + [(11.32 + i / 60.0, schuss_lesen("voll")) for i in range(20)] + \
            [(11.8, schuss_soll("voll", "A_Ash_BowMove_IP_Shoot_2_Aim_02", 10800.0, 12500.0)),
             (12.5, merken("z0")), (12.6, blick_merken), (12.7, links(False))] + [(17.0 + i / 10.0, pendel_probe) for i in range(25)] + \
            [(22.4, pendel_soll), (22.5, links(True)), (22.8, verbraucht("Zittern-Abbruch", "z0", 0, 0, 0)), (23.0, rechts(True)), (23.2, None)]
    STEPS.sort(key=lambda x: x[0])


def z_spur(label):
    def fn():
        b = bogen()
        r = pawn().get_controller().get_control_rotation()
        pf = [round(a.get_velocity().length()) for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(PFEIL).generated_class())]
        print(f"{TAG} Spur {label}: Zustand {b.get_editor_property('Zustand')}, VollSeit {b.get_editor_property('VollSeit'):.2f}, "
              f"Gier/Neigung {b.get_editor_property('ZitterGier'):.3f}/{b.get_editor_property('ZitterNeigung'):.3f}, Grad {b.get_editor_property('ZitternGrad')}, "
              f"Steuer {r.yaw:.2f}/{r.pitch:.2f}, Zeit {unreal.GameplayStatics.get_time_seconds(world()):.2f}, Pfeile {pf}")
    return fn


if PART == "gefuehl_diag":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 10)), (8.0, rechts(False)),
             (8.3, links(False)), (9.6, links(True))] + [(9.62 + i / 30.0, z_spur(f"Schuss {i}")) for i in range(6)] +             [(10.5, links(False))] + [(11.0 + i * 0.5, z_spur(f"halten {i}")) for i in range(20)] + [(21.5, links(True)), (21.8, rechts(True)), (22.0, None)]
    STEPS.sort(key=lambda x: x[0])


STECKT = "/Game/Ash/Items/Arrow/BP_AshPfeilSteckt"
LOOT_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer"


def ziel(label):
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor) if a.get_actor_label() == label), None)


def steckende(z=None):
    # nach Klassennamen: das Klassen-Objekt aus load_asset traf nach Neukompilieren in derselben Sitzung nicht (Spur 17.10.)
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor)
            if a.get_class().get_name().startswith("BP_AshPfeilSteckt") and (z is None or a.get_attach_parent_actor() == z)]


def bruch_figur(v):
    def fn():
        st.setdefault("bruchF0", pfeil_cdo().get_editor_property("BreakChanceCharacter"))
        pfeil_cdo().set_editor_property("BreakChanceCharacter", v, NIE)
    return fn


def zaeh(label):
    # Test-Bandit überlebt 10+ Treffer und greift nicht an; Gegenstände, die schon liegen (Waffenregal), zählen nicht mit
    def fn():
        z = ziel(label)
        # KI aus, falls die Eigenschaft sich setzen lässt (Leben: vor_ziel heilt vor jedem Schuss)
        try:
            z.set_editor_property("IsEnabledAI", False)
        except Exception as e:
            print(f"{TAG} KI bleibt an ({e})")
        st["items0"] = {a.get_name() for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(ITEM_C).generated_class())}
    return fn


def vor_ziel(label, abstand=400.0):
    def fn():
        p, z = pawn(), ziel(label)
        tl = z.get_actor_location()
        # vor den Banditen (er schaut nach -Y, Platz SPOT); in -X steht das Waffenregal. Vor jedem Schuss heilen: sein Leben (~100)
        # reicht sonst nur für ~6 Pfeile
        p.set_actor_location(unreal.Vector(tl.x, tl.y - abstand, p.get_actor_location().z), False, True)
        if z.get_editor_property("IsAlive"):
            z.call_method("ChangeHealth", (1000.0, False, None))
    return fn


def zielen(label, knochen="spine_03"):
    # Kamera auf den Knochen richten (ESRPG zielt über den Kamera-Strahl, GetAimVariables); Kopf: 8 cm über dem Kopfknochen = Schädelmitte
    def fn():
        z = ziel(label)
        cam = unreal.GameplayStatics.get_player_camera_manager(world(), 0).get_camera_location()
        pkt = z.get_editor_property("mesh").get_socket_location(knochen) + unreal.Vector(0.0, 0.0, 8.0 if knochen == "head" else 0.0)
        pawn().get_controller().set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cam, pkt))
        st["vor"] = (float(z.get_editor_property("Health")), z.get_actor_location(), pawn().get_actor_location())
    return fn


def schuss(label, t, spann, knochen="spine_03", abstand=400.0):
    return [(t, vor_ziel(label, abstand)), (t + 0.1, zielen(label, knochen)), (t + 0.15, links(False)), (t + 0.15 + spann, zielen(label, knochen)), (t + 0.2 + spann, links(True))]


def erster_steckt():
    z = ziel("Kampf_Bandit_A")
    sk = steckende(z)
    print(f"{TAG} Stecken: nach dem 1. Treffer {len(sk)} am Banditen, Knochen {[str(a.get_attach_parent_socket_name()) for a in sk]}")
    if len(sk) != 1:
        err(f"Stecken: nach dem 1. Treffer {len(sk)} steckende Pfeile am Banditen statt 1")
    elif str(sk[0].get_attach_parent_socket_name()) in ("None", ""):
        err("Stecken: Pfeil hängt an keinem Knochen")
    lose = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(ITEM_C).generated_class())
            if a.get_name() not in st["items0"] and (a.get_actor_location() - z.get_actor_location()).length() < 300]
    if lose:
        err(f"Stecken: {len(lose)} lose Pfeile neben dem Banditen (ESRPG-Ablage nicht ersetzt)")


def acht_stecken():
    n = len(steckende(ziel("Kampf_Bandit_A")))
    print(f"{TAG} Stecken: nach 13 Schüssen {n} am Banditen, Holzpfeile übrig {menge('Ammo_Arrow_Wood')}")
    if n != 8:
        err(f"Stecken: nach 13 Schüssen {n} steckende Pfeile statt 8 (höchstens 8; weniger = zu wenige Treffer)")


def toeten(label):
    def fn():
        z = ziel(label)
        st["leiche"] = z.get_actor_location()
        z.call_method("ChangeHealth", (-1000000.0, False, None))
    return fn


def beute_pfeile():
    n, wo = 0, []
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(LOOT_C).generated_class()):
        if (a.get_actor_location() - st["leiche"]).length() < 500:
            for c in a.get_components_by_class(unreal.ActorComponent):
                if "Container" in c.get_class().get_name():
                    for r, m, _ in slots(c, 40):
                        if r == "Ammo_Arrow_Wood":
                            n += m
                            wo += ["Sack"] * m
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(ITEM_C).generated_class()):
        if a.get_name() not in st["items0"] and (a.get_actor_location() - st["leiche"]).length() < 500:
            m = re.search(r'RowName="([^"]*)"', a.get_editor_property("ItemData").export_text())
            if m and m.group(1) == "Ammo_Arrow_Wood":
                n += 1
                wo.append("Boden")
    return n, wo


def beute_pruefen():
    # die 8 steckenden gehören in den Beutesack (Bruch-Chance 0); was vorher herausfiel oder danebenging, liegt am Boden
    n, wo = beute_pfeile()
    sack = wo.count("Sack")
    st["beute0"] = (sack, n - sack)
    print(f"{TAG} Stecken: nach dem Tod {sack} Holzpfeile im Sack, {n - sack} am Boden, noch sichtbar steckend {len(steckende())}")
    if sack != 8:
        err(f"Stecken: nach dem Tod {sack} Holzpfeile im Beutesack statt 8")


def leiche_treffer():
    # Prüfer 17.10.: Pfeil in die Leiche, die schon 8 abgelegte Pfeile trägt -> genau einer mehr im Sack (kein zweites Ablegen)
    n, wo = beute_pfeile()
    sack0, boden0 = st["beute0"]
    sack, boden = wo.count("Sack"), n - wo.count("Sack")
    print(f"{TAG} Stecken: Schuss in die Leiche -> Sack {sack0} -> {sack}, Boden {boden0} -> {boden}")
    if sack - sack0 != 1 or boden != boden0:
        err(f"Stecken: Schuss in die Leiche: Sack {sack - sack0:+d}, Boden {boden - boden0:+d} – erwartet Sack +1, Boden +0")


def leiche_weg():
    z = ziel("Kampf_Bandit_A")
    if z:
        z.destroy_actor()


def nichts_steckt():
    n = len(steckende())
    print(f"{TAG} Stecken: nach Entfernen der Leiche {n} steckende Pfeile")
    if n:
        err(f"Stecken: {n} steckende Pfeile ohne Figur übrig")


if PART == "stecken_gegner":
    # 13 Schüsse: der Bandit läuft (KI) und hält das Schwert vor sich, nicht jeder Pfeil trifft – für die Grenze 8 braucht es >= 9 Treffer
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 16)), (7.6, bruch_figur(0.0)), (7.7, zaeh("Kampf_Bandit_A")),
             (8.0, rechts(False))]
    for i in range(13):
        STEPS += schuss("Kampf_Bandit_A", 8.5 + i * 1.6, 0.6)
    STEPS += [(9.9, erster_steckt), (29.6, acht_stecken), (29.8, rechts(True)), (30.1, toeten("Kampf_Bandit_A")), (34.8, beute_pruefen),
              (35.0, rechts(False))] + schuss("Kampf_Bandit_A", 35.3, 0.6, "spine_03", 250.0) +              [(37.6, leiche_treffer), (37.8, rechts(True)), (38.0, leiche_weg), (39.3, nichts_steckt), (39.6, None)]
    STEPS.sort(key=lambda x: x[0])


def nach_schuss(key):
    def fn():
        z = ziel("Kampf_Bandit_A")
        h0, l0, p0 = st["vor"]
        # Weg in Schussrichtung (der Bandit läuft mit KI eher auf den Spieler zu – das zählt negativ)
        rich = ((l0 - p0) * unreal.Vector(1, 1, 0)).normal()
        st[key] = (h0 - float(z.get_editor_property("Health")), ((z.get_actor_location() - l0) * unreal.Vector(1, 1, 0)).dot(rich))
        print(f"{TAG} Kopf/Wucht {key}: Schaden {st[key][0]:.1f}, zurück {st[key][1]:.0f} cm")
    return fn


def kopf_pruefen():
    (d1, w1), (d2, _), (d3, w3) = st["rumpf"], st["kopf"], st["voll"]
    if d1 <= 0 or d2 <= 0:
        err(f"Kopf: kein Schaden (Rumpf {d1:.1f}, Kopf {d2:.1f})")
    elif not (1.9 <= d2 / d1 <= 2.1):
        err(f"Kopf: Kopftreffer {d2:.1f} = {d2 / d1:.2f}x Rumpf {d1:.1f}, erwartet 2x (ESRPG CriticalDamageMultiplier)")
    print(f"{TAG} Wucht: Bandit taumelt nach vollem Schuss {st.get('taumel')}")
    if not st.get("taumel"):
        err("Wucht: Bandit taumelt nach dem vollen Schuss nicht (AC_AshBandit.Stagger)")
    if w3 < w1 + 10.0:
        err(f"Wucht: voller Schuss stößt {w3:.0f} cm zurück, halber {w1:.0f} cm – voller soll >= 10 cm mehr")


def streuung_aus():
    # Schaden ohne Zufall (ESRPG RandomizeDamage 0,75..1,25): Kopf/Rumpf genau vergleichbar
    c = pfeil_cdo()
    st.setdefault("streu0", (c.get_editor_property("MinDamageMultiplier"), c.get_editor_property("MaxDamageMultiplier")))
    c.set_editor_property("MinDamageMultiplier", 1.0, NIE)
    c.set_editor_property("MaxDamageMultiplier", 1.0, NIE)


def taumelt():
    z = ziel("Kampf_Bandit_A")
    b = next((c for c in z.get_components_by_class(unreal.ActorComponent) if "AshBandit" in c.get_class().get_name()), None)
    # AC_AshBandit.Stagger(Sekunden) setzt StaggerUntil = jetzt + Sekunden
    st["taumel"] = bool(b and b.get_editor_property("StaggerUntil") > unreal.GameplayStatics.get_time_seconds(world()))


if PART == "kopf":
    STEPS = [(6.0, setup), (6.1, streuung_aus), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 10)), (7.7, zaeh("Kampf_Bandit_A")), (8.0, rechts(False))]
    STEPS += schuss("Kampf_Bandit_A", 8.5, 0.6) + [(10.0, nach_schuss("rumpf"))]
    STEPS += schuss("Kampf_Bandit_A", 10.5, 0.6, "head") + [(12.0, nach_schuss("kopf"))]
    STEPS += schuss("Kampf_Bandit_A", 12.5, 1.4) + [(14.25, taumelt), (14.8, nach_schuss("voll")), (15.0, kopf_pruefen), (15.2, rechts(True)), (15.4, None)]
    STEPS.sort(key=lambda x: x[0])


MAT_WAENDE = {"holz": ("/Game/EasySurvivalRPG/Blueprints/PhysicalMaterials/PM_Wood", unreal.Vector(5600.0, -1400.0, 150.0)),
              "stein": ("/Game/EasySurvivalRPG/Blueprints/PhysicalMaterials/PM_Rock", unreal.Vector(5100.0, -1400.0, 150.0))}


def mat_waende():
    out = []
    for name, (pm, ort) in MAT_WAENDE.items():
        a = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cube"), ort, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        a.set_actor_scale3d(unreal.Vector(3.0, 0.5, 3.0))
        a.set_actor_label(f"AshPruefWand_{name}")
        a.static_mesh_component.set_phys_material_override(unreal.load_asset(pm))
        out.append(a)
    return out


def mat_csv():
    import csv
    pc = pfeil_cdo()
    with open("G:/Game/Tools/ash_tables/ash_pfeil_treffer.csv", encoding="utf-8") as f:
        zeilen = list(csv.DictReader(f))
    for z in zeilen:
        ton = pc.get_editor_property(f"{z['flaeche']}HitSound")
        if (ton.get_name() if ton else "") != z["ton"].split("/")[-1].split(".")[0]:
            err(f"Material: {z['flaeche']}HitSound {ton.get_name() if ton else None} statt {z['ton']}")
    print(f"{TAG} Material: {len(zeilen)} CSV-Zeilen geprüft")


def vor_wand(name):
    def fn():
        p = pawn()
        ort = MAT_WAENDE[name][1]
        p.set_actor_location(unreal.Vector(ort.x, ort.y + 600.0, 120.0), False, True)
        st["wand"] = ort
    return fn


def auf_wand(name):
    def fn():
        cam = unreal.GameplayStatics.get_player_camera_manager(world(), 0).get_camera_location()
        pawn().get_controller().set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cam, MAT_WAENDE[name][1] + unreal.Vector(0.0, 30.0, 0.0)))
    return fn


def wand_pfeil(name, soll_steckt):
    def fn():
        ort = MAT_WAENDE[name][1]
        items = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(ITEM_C).generated_class())
                 if (a.get_actor_location() - ort).length() < 400 and "Ammo_Arrow" in a.get_editor_property("ItemData").export_text()]
        if not items:
            alle = [(round(a.get_actor_location().x), round(a.get_actor_location().y), round(a.get_actor_location().z))
                    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(ITEM_C).generated_class())
                    if "Ammo_Arrow" in a.get_editor_property("ItemData").export_text()]
            err(f"Material {name}: kein Pfeil an/vor der Wand (Pfeile liegen bei {alle[-4:]}, Figur {pawn().get_actor_location()})")
            return
        a = items[-1]
        fallt = a.get_editor_property("StaticMesh").is_simulating_physics()
        hoehe = a.get_actor_location().z
        print(f"{TAG} Material {name}: Pfeil Physik {fallt}, Höhe {hoehe:.0f} (Wandmitte {ort.z:.0f})")
        steckt = (not fallt) and hoehe > ort.z - 80.0
        if steckt != soll_steckt:
            err(f"Material {name}: Pfeil {'steckt' if steckt else 'steckt nicht'}, erwartet {'Stecken' if soll_steckt else 'Abprallen'}")
    return fn


if PART == "material":
    STEPS = [(6.0, setup), (6.1, bruch(0.0)), (6.2, mat_csv), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 6)), (8.0, vor_wand("holz")),
             (8.2, rechts(False)), (8.5, auf_wand("holz")), (8.6, links(False)), (9.4, auf_wand("holz")), (9.5, links(True)), (11.0, wand_pfeil("holz", True)),
             (11.2, vor_wand("stein")), (11.5, auf_wand("stein")), (11.6, links(False)), (12.4, auf_wand("stein")), (12.5, links(True)),
             (14.5, wand_pfeil("stein", False)), (14.7, rechts(True)), (15.0, None)]


def st_spur(label):
    def fn():
        z = ziel("Kampf_Bandit_A")
        alle = steckende()
        namen = [a.get_name() for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor) if "PfeilSteckt" in a.get_class().get_name()]
        print(f"{TAG} SPUR {label}: nach Name {namen}")
        print(f"{TAG} SPUR {label}: {len(alle)} BP_AshPfeilSteckt, Bandit lebt {z.get_editor_property('IsAlive') if z else None}")
        for a in alle[:4]:
            par = a.get_attach_parent_actor()
            print(f"{TAG} SPUR   {a.get_name()} Eltern {par.get_name() if par else None} Knochen {a.get_attach_parent_socket_name()} "
                  f"Ort {a.get_actor_location()} Abstand {(a.get_actor_location() - z.get_actor_location()).length() if z else -1:.0f} "
                  f"Tot {a.get_editor_property('Tot')} Fertig {a.get_editor_property('Fertig')} Row {a.get_editor_property('AmmoRow')}")
        for c in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(LOOT_C).generated_class()):
            for k in c.get_components_by_class(unreal.ActorComponent):
                if "Container" in k.get_class().get_name():
                    print(f"{TAG} SPUR   Sack {c.get_name()} {[x for x in slots(k, 40) if x[0]][:6]}")
    return fn


if PART == "stecken_diag":
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 4)), (7.6, bruch_figur(0.0)), (7.7, zaeh("Kampf_Bandit_A")),
             (8.0, rechts(False))] + schuss("Kampf_Bandit_A", 8.5, 0.6) +             [(9.35, st_spur("sofort")), (9.9, st_spur("0,6 s")), (10.6, st_spur("1,3 s")), (10.8, rechts(True)), (11.0, toeten("Kampf_Bandit_A")),
             (11.6, st_spur("Tod +0,6")), (13.0, st_spur("Tod +2")), (16.5, st_spur("Tod +5,5")), (16.8, None)]
    STEPS.sort(key=lambda x: x[0])


def zeitlupe_ist(label, soll):
    def fn():
        d = unreal.GameplayStatics.get_global_time_dilation(world())
        print(f"{TAG} Zeitlupe {label}: globale Zeit {d:.2f}, Zustand {zustand()}")
        if abs(d - soll) > 0.05:
            err(f"Zeitlupe {label}: globale Zeit {d:.2f} statt {soll}")
    return fn


if PART == "zeitlupe":
    # Prüfuhr = echte Zeit (Slate-Takt); Spannzeit 1 s Spielzeit
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 6)), (7.8, an_platz), (8.0, rechts(False)),
             (8.3, links(False)), (9.0, zeitlupe_ist("beim Spannen", 1.0)), (9.7, zeitlupe_ist("voll gespannt", 0.4)),
             (11.3, zeitlupe_ist("nach 1,5 s", 1.0)), (11.4, links(True)),
             (12.0, links(False)), (13.4, zeitlupe_ist("Abklingzeit", 1.0)), (13.5, links(True)),
             (17.6, links(False)), (19.0, zeitlupe_ist("nach Abklingzeit", 0.4)), (19.1, links(True)), (19.4, zeitlupe_ist("Schuss beendet", 1.0)),
             (19.6, rechts(True)), (19.9, None)]


def gast_steckt():
    alle = [a for a in unreal.GameplayStatics.get_all_actors_of_class(welten()[1], unreal.Actor) if a.get_class().get_name().startswith("BP_AshPfeilSteckt")]
    par = [a.get_attach_parent_actor() for a in alle]
    print(f"{TAG} Koop: Gast sieht {len(alle)} steckende Pfeile, Eltern {[x.get_name() if x else None for x in par]}")
    if not any(x and "Bandit" in x.get_class().get_name() for x in par):
        err("Koop: Gast sieht keinen steckenden Pfeil am Banditen")


def fokus_ist(label, soll):
    def fn():
        d = unreal.GameplayStatics.get_global_time_dilation(world())
        fk = bogen().get_editor_property("FkAn")
        print(f"{TAG} Koop {label}: globale Zeit {d:.2f}, Fokus beim Wirt {fk}, Zustand {zustand()}")
        if abs(d - 1.0) > 0.05:
            err(f"Koop {label}: globale Zeit {d:.2f} statt 1,0 (im Koop keine Zeitlupe)")
        if fk != soll:
            err(f"Koop {label}: Fokus {fk}, erwartet {soll}")
    return fn


if PART == "koop_zeitlupe":
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 6)), (7.6, bruch_figur(0.0)), (7.7, zaeh("Kampf_Bandit_A")),
             (8.0, rechts(False))] + schuss("Kampf_Bandit_A", 8.5, 0.6) +             [(10.2, gast_steckt), (10.4, links(False)), (11.8, fokus_ist("voll gespannt", True)), (11.9, links(True)), (12.5, fokus_ist("nach dem Schuss", False)),
             (12.7, rechts(True)), (13.0, None)]
    STEPS.sort(key=lambda x: x[0])


def faktor_ist(label):
    def fn():
        f = kampf().get_editor_property("AshSchadenFaktor")
        print(f"{TAG} Faktor {label}: {f:.2f}")
        if abs(f - 1.0) > 0.001:
            err(f"Faktor {label}: AshSchadenFaktor {f:.2f} statt 1,0 (spätere Schwert-/Fausthiebe stießen voll zurück)")
    return fn


def himmel():
    r = pawn().get_controller().get_control_rotation()
    pawn().get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=40.0, yaw=r.yaw))


if PART == "faktor":
    # Abschluss-Prüfer 17.10. (Wichtig 1): der Wucht-Faktor des starken Schusses darf nicht an späteren Hieben hängen bleiben
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 6)), (7.7, zaeh("Kampf_Bandit_A")), (8.0, rechts(False))]
    STEPS += schuss("Kampf_Bandit_A", 8.5, 1.4) + [(10.9, faktor_ist("nach starkem Treffer"))]
    STEPS += [(11.2, an_platz), (11.5, himmel), (11.6, links(False)), (13.0, himmel), (13.1, links(True)), (13.4, rechts(True)),
              (13.6, equip("Weapon_Sword")), (14.4, faktor_ist("starker Schuss ins Leere, dann Schwert")), (14.6, None)]
    STEPS.sort(key=lambda x: x[0])


def bruch_steckt():
    # Prüfer 17.10. (Wichtig 3): ESRPG/AshArrowFate würfelt den Bruch schon beim Aufprall – der steckende Pfeil würfelt nicht noch einmal
    sk = steckende(ziel("Kampf_Bandit_A"))
    br = [a.get_editor_property("Bruch") for a in sk]
    st["bruch_n"] = len(sk)
    print(f"{TAG} Bruch: {len(sk)} steckende Pfeile, ihre Bruch-Chance {br} (Pfeil {pfeil_cdo().get_editor_property('BreakChanceCharacter')})")
    if not sk:
        err("Bruch: kein Pfeil steckt (alle 6 gebrochen oder verfehlt?)")
    if any(b > 0.0 for b in br):
        err(f"Bruch: steckende Pfeile würfeln noch einmal ({br})")


def bruch_beute():
    n, wo = beute_pfeile()
    print(f"{TAG} Bruch: nach dem Tod {wo.count('Sack')} im Sack, {st.get('bruch_n')} steckten")
    if wo.count("Sack") != st.get("bruch_n"):
        err(f"Bruch: {wo.count('Sack')} Pfeile im Sack, aber {st.get('bruch_n')} steckten")


if PART == "stecken_bruch":
    # echte Bruch-Chance (0,25): Verlust nur beim Aufprall, alles was steckt, landet in der Beute
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 8)), (7.7, zaeh("Kampf_Bandit_A")), (8.0, rechts(False))]
    for i in range(6):
        STEPS += schuss("Kampf_Bandit_A", 8.5 + i * 1.6, 0.6)
    STEPS += [(18.4, bruch_steckt), (18.6, rechts(True)), (18.8, toeten("Kampf_Bandit_A")), (23.5, bruch_beute), (23.8, None)]
    STEPS.sort(key=lambda x: x[0])


def tempo_spur(label):
    def fn():
        p = pawn()
        cm = p.get_editor_property("character_movement")
        a = anim()
        acc = cm.get_current_acceleration()
        w = abs((unreal.MathLibrary.make_rot_from_x(acc).yaw - p.get_actor_rotation().yaw + 180.0) % 360.0 - 180.0) if acc.length() > 1 else -1.0
        vals = {}
        for k in ("Direction (Degree)", "Direction(Degree)", "Ground Speed (Length)", "GroundSpeed(Length)", "GroundSpeed (Length)", "Direction", "GroundSpeed", "AshBogen", "AshIsCrouching"):
            try:
                v = a.get_editor_property(k)
                vals[k] = round(v, 1) if isinstance(v, float) else v
            except Exception:
                pass
        body = p.get_editor_property("mesh")
        print(f"{TAG} TEMPO-SPUR {label}: geduckt {cm.is_crouching()} bIsCrouched {p.get_editor_property('is_crouched') if hasattr(p, 'get_editor_property') else '?'} AshIsCrouching {vals.get('AshIsCrouching')} WillDucken {cm.get_editor_property('wants_to_crouch') if False else '-'} MaxDuck {cm.get_editor_property('max_walk_speed_crouched'):.0f}, MaxWalk {cm.get_editor_property('max_walk_speed'):.0f}, Tempo {(p.get_velocity() * unreal.Vector(1, 1, 0)).length():.0f}, "
              f"Winkel {w:.0f}, ABP {vals}, Fuss l/r z {body.get_socket_location('foot_l').z:.0f}/{body.get_socket_location('foot_r').z:.0f}")
    return fn


if PART == "tempo_diag":
    STEPS = [(6.0, setup), (6.2, an_wand), (6.5, equip("Weapon_Bow")), (8.0, frei_seitlich), (8.2, zug(90))] + \
            [(8.4 + i * 0.1, tempo_spur("seitwärts")) for i in range(12)] + [(9.7, zug(0))] + [(9.9 + i * 0.1, tempo_spur("vorwärts")) for i in range(12)] + \
            [(11.2, zug(None)), (11.4, lambda: pawn().crouch(False)), (11.8, zug(90))] + [(12.1 + i * 0.2, tempo_spur("geduckt seitwärts")) for i in range(5)] +             [(13.2, zug(None)), (13.3, lambda: pawn().un_crouch(False)), (13.6, None)]


BOGEN_REIHEN = ["Weapon_Bow", "Ash_Bow_Hunter", "Ash_Bow_Legend"]   # Langbogen 19.10. gelöscht


def bogen_sk():
    it = pawn().get_editor_property("UsableItemActor")
    if not it:
        return None
    return next((c for c in it.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "AshBogenSK"), None)


def biege_mess(reihe, key):
    def fn():
        sk = bogen_sk()
        if not sk:
            err(f"Biegen {reihe}: Bogen ohne Skelett-Modell AshBogenSK ({pawn().get_editor_property('UsableItemActor')})")
            st[key] = None
            return
        hand = pawn().get_editor_property("mesh").get_socket_location("hand_r")
        sehne = sk.get_socket_location("sehne")
        spitze = sk.get_socket_transform("spitze_o", unreal.RelativeTransformSpace.RTS_COMPONENT).translation
        unten = sk.get_socket_transform("spitze_u", unreal.RelativeTransformSpace.RTS_COMPONENT).translation
        st[key] = ((sehne - hand).length(), spitze, (spitze - unten).length())
        ai = sk.get_anim_instance()
        werte = {}
        for k in ("Spann", "Zieht", "HandOrt"):
            try:
                werte[k] = ai.get_editor_property(k) if ai else None
            except Exception as e:
                werte[k] = "?"
        par = sk.get_owner().get_attach_parent_actor()
        alt = next((c for c in sk.get_owner().get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "AshMesh"), None)
        if alt and alt.is_visible() and not alt.get_editor_property("hidden_in_game"):
            err(f"Biegen {reihe}: altes statisches Modell AshMesh wird noch gezeichnet (zwei Bögen in der Hand)")
        # ESRPG-Bogen SK_Bow: ESRPG nimmt ihn nur aus dem Hauptdurchgang, im Tiefendurchgang bleibt er als schwarzer Umriss im Bild
        # (S7even 17.10.: „Farbe stimmt nicht“) -> muss ganz versteckt sein
        for c in sk.get_owner().get_components_by_class(unreal.SkeletalMeshComponent):
            if c.get_name() != "AshBogenSK" and c.is_visible() and not c.get_editor_property("hidden_in_game") and (
                    c.get_editor_property("render_in_main_pass") or c.get_editor_property("render_in_depth_pass")):
                err(f"Biegen {reihe}: ESRPG-Bogen {c.get_name()} wird noch gezeichnet (schwarzer zweiter Bogen)")
        print(f"{TAG} Biegen {reihe} {key}: Anim {ai.get_class().get_name() if ai else None}, Werte {werte}, Zustand {zustand()}, Bogen hängt an {par.get_name() if par else None}")
    return fn


def biege_soll(reihe):
    def fn():
        a, b = st.get("ruhe"), st.get("voll")
        if not a or not b:
            return
        weg = (b[1] - a[1]).length()
        print(f"{TAG} Biegen {reihe}: Sehne–Hand gesenkt {a[0]:.0f} cm, voll {b[0]:.0f} cm; Bogenspitze bewegt sich {weg:.1f} cm, Spitzen-Abstand {a[2]:.0f} -> {b[2]:.0f} cm")
        # richtig herum gebogen: die Spitzen rücken zusammen (falsches Vorzeichen der Wurfarm-Drehung spreizt sie)
        if b[2] > a[2] - 2.0:
            err(f"Biegen {reihe}: Spitzen rücken nicht zusammen ({a[2]:.0f} -> {b[2]:.0f} cm) – Wurfarme biegen falsch herum?")
        if a[0] < 15.0:
            err(f"Biegen {reihe}: gesenkt liegt die Sehne schon an der Hand ({a[0]:.0f} cm)")
        if b[0] > 6.0:
            err(f"Biegen {reihe}: voll gespannt Sehne {b[0]:.0f} cm von der rechten Hand (soll <= 6)")
        if weg < 2.0:
            err(f"Biegen {reihe}: Bogenspitze biegt sich nur {weg:.1f} cm (soll >= 2)")
    return fn


if PART == "biegen":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 10))]
    t = 6.5
    for reihe in BOGEN_REIHEN:
        STEPS += [(t, equip(reihe)), (t + 1.6, rechts(False)), (t + 1.9, biege_mess(reihe, "ruhe")), (t + 2.0, links(False)),
                  (t + 3.4, biege_mess(reihe, "voll")), (t + 3.45, biege_soll(reihe)), (t + 3.5, rechts(True)), (t + 3.7, links(True))]
        t += 4.2
    STEPS += [(t, None)]


def koecher_teile():
    p = pawn()
    k = next((c for c in p.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "AshKoecher"), None)
    f = next((c for c in p.get_components_by_class(unreal.InstancedStaticMeshComponent) if c.get_name() == "AshKoecherPfeile"), None)
    return k, f


def koecher_ist(label, sichtbar, anzahl=None, art=None):
    def fn():
        k, f = koecher_teile()
        if not k or not f:
            err(f"Köcher {label}: Bauteile AshKoecher/AshKoecherPfeile fehlen an der Figur")
            return
        n = f.get_instance_count() if f.is_visible() else 0
        mesh = f.get_editor_property("static_mesh")
        print(f"{TAG} Köcher {label}: sichtbar {k.is_visible()}, Pfeile {n}, Modell {mesh.get_name() if mesh else None}, Sockel {k.get_attach_socket_name()}")
        if k.is_visible() != sichtbar:
            err(f"Köcher {label}: sichtbar {k.is_visible()}, erwartet {sichtbar}")
        if anzahl is not None and n != anzahl:
            err(f"Köcher {label}: {n} Pfeile, erwartet {anzahl}")
        if art and (not mesh or mesh.get_name() != art):
            err(f"Köcher {label}: Pfeil-Modell {mesh.get_name() if mesh else None}, erwartet {art}")
        # S7even 17.10. nachmittags: Köcher auf den RÜCKEN, Modell Quixel-Lederköcher 01 (das Archery-Modell war zu grob)
        if sichtbar and str(k.get_attach_socket_name()) != "AshHalter_Ruecken_Koecher":
            err(f"Köcher {label}: hängt an {k.get_attach_socket_name()} statt AshHalter_Ruecken_Koecher")
        km = k.get_editor_property("static_mesh")
        if sichtbar and (not km or km.get_name() != "SM_xjsjdis_tier_1"):
            err(f"Köcher {label}: Modell {km.get_name() if km else None} statt Quixel-Lederköcher SM_xjsjdis_tier_1")
        if sichtbar:
            pw = pawn()
            body = pw.get_editor_property("mesh")
            mitte = unreal.SystemLibrary.get_component_bounds(k)[0]   # Köchermitte (Ursprung des Quixel-Modells ist der Boden)
            hinten = -(mitte - body.get_socket_location("spine_03")).dot(pw.get_actor_forward_vector())
            hoch = mitte.z - body.get_socket_location("pelvis").z
            print(f"{TAG} Köcher {label}: {hinten:.0f} cm hinter dem Rücken, {hoch:.0f} cm über dem Becken")
            if hinten < 5.0 or hoch < 15.0:
                err(f"Köcher {label}: nicht am Rücken ({hinten:.0f} cm hinter spine_03, {hoch:.0f} cm über dem Becken; soll >= 5 / >= 15)")
    return fn


if PART == "koecher":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.4, koecher_ist("ohne Bogen", False)), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 15)),
             (8.2, koecher_ist("15 Holzpfeile", True, 12, "SM_AshArrow_Wood")), (8.4, rechts(False))]
    for i in range(4):
        STEPS += [(8.8 + i * 1.4, links(False)), (9.4 + i * 1.4, links(True))]
    STEPS += [(15.0, rechts(True)), (15.5, koecher_ist("nach 4 Schüssen", True, 11, "SM_AshArrow_Wood")), (15.8, None)]

if PART == "koecher_art":
    # Pfeil-Modell folgt der Art (Holz ist auch das Startmodell des Bauteils -> eigene Probe mit Stahl) + Bild für die Ausrichtung
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Steel", 5)),
             (8.2, koecher_ist("5 Stahlpfeile", True, 5, "SM_AshArrow_Steel")), (8.4, lambda: bild("Koecher_hinten")()), (8.7, lambda: seitenkamera()),
             (9.2, lambda: bild("Koecher")()), (9.5, None)]


def bild(name):
    def fn():
        unreal.SystemLibrary.execute_console_command(world(), f"HighResShot 1 filename=G:/Game/Ash/Saved/BogenRig/Bild_{name}.png")
    return fn


def seitenblick():
    # Kamera schräg von vorn-seitlich auf die Figur (Bogen gut sichtbar), Figur bleibt zur Kamera gedreht
    p = pawn()
    r = p.get_controller().get_control_rotation()
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=-10.0, yaw=r.yaw))


def seitenkamera():
    # Spielerkamera 170 cm rechts neben die Figur auf Brusthöhe setzen, Blick auf die Bogenhand (nur für Bilder)
    p = pawn()
    rot = p.get_actor_rotation()
    rechts_v = unreal.MathLibrary.get_right_vector(rot)
    vor_v = unreal.MathLibrary.get_forward_vector(rot)
    ziel = p.get_editor_property("mesh").get_socket_location("hand_l")
    ort = ziel + rechts_v * 170.0 - vor_v * 30.0 + unreal.Vector(0, 0, 10)
    cam = p.get_component_by_class(unreal.CameraComponent)
    cam.set_world_location_and_rotation(ort, unreal.MathLibrary.find_look_at_rotation(ort, ziel), False, True)


def esrpg_bogen_aus():
    it = pawn().get_editor_property("UsableItemActor")
    for c in it.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_name() != "AshBogenSK":
            c.set_hidden_in_game(True)


if PART == "biegen_bild":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 10)), (6.5, equip("Weapon_Bow")), (7.8, lambda: bogen_teile()), (8.0, rechts(False)), (8.5, seitenkamera),
             (9.0, bild("Holz_gesenkt")), (9.2, links(False)), (10.8, bild("Holz_voll")), (10.9, esrpg_bogen_aus), (11.1, bild("Holz_voll_ohne_ESRPG")),
             (11.2, rechts(True)), (11.4, links(True)), (11.8, None)]


def bogen_teile():
    it = pawn().get_editor_property("UsableItemActor")
    for c in it.get_components_by_class(unreal.PrimitiveComponent):
        mesh = None
        for k in ("static_mesh", "skeletal_mesh_asset"):
            try:
                mesh = c.get_editor_property(k)
                break
            except Exception:
                pass
        mats = [m.get_name() if m else None for m in c.get_materials()] if hasattr(c, "get_materials") else []
        extra = {k: c.get_editor_property(k) for k in ("render_in_main_pass", "owner_no_see", "only_owner_see") if hasattr(c, "get_editor_property")}
        print(f"{TAG} TEIL {c.get_name()} {c.get_class().get_name()} sichtbar {c.is_visible()} versteckt {c.get_editor_property('hidden_in_game')} {extra} "
              f"Modell {mesh.get_name() if mesh else None} Materialien {mats}")


if PART == "bogen_teile":
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (8.0, bogen_teile), (8.2, None)]


def arm_winkel(label):
    # Ellbogen im Spiel (180 = ganz gestreckt); Mocap Bow_St_Idle01: links 159, umgerechnet 148 (S7even 17.10.: „Arm beim Zielen sehr
    # weit ausgestreckt, wirkt künstlich“)
    def fn():
        import math
        m = pawn().get_editor_property("mesh")
        out = []
        for sd in ("l", "r"):
            o, u, h = (m.get_socket_location(f"{n}_{sd}") for n in ("upperarm", "lowerarm", "hand"))
            a, b = (o - u).normal(), (h - u).normal()
            out.append(round(math.degrees(math.acos(max(-1.0, min(1.0, a.dot(b))))), 1))
        print(f"{TAG} Arm {label}: Ellbogen links {out[0]}, rechts {out[1]}, Zustand {zustand()}")
    return fn


def ellbogen_links():
    import math
    m = pawn().get_editor_property("mesh")
    o, u, h = (m.get_socket_location(f"{n}_l") for n in ("upperarm", "lowerarm", "hand"))
    a_, b_ = (o - u).normal(), (h - u).normal()
    return math.degrees(math.acos(max(-1.0, min(1.0, a_.dot(b_)))))


def ellbogen_merken(key):
    def fn():
        st[key] = ellbogen_links()
        print(f"{TAG} Ellbogen {key}: {st[key]:.0f}°, Zustand {zustand()}")
    return fn


def ellbogen_soll():
    # S7even 17.10. nachmittags: „Arm beim Zielen sehr weit ausgestreckt, wirkt künstlich“ – Mocap 148–151°; gebeugt <= 140°, nicht
    # eingeknickt (>= 110°); ohne Zielen keine Beugung (ABP_AshFigur.AshEllbogenAlpha zurück auf 0 – der Winkel selbst schwankt im
    # Patrouille-Leerlauf 123–138°)
    z, v, n = st["zielen"], st["voll"], st["danach"]
    alpha = anim().get_editor_property("AshEllbogenAlpha")
    print(f"{TAG} Ellbogen: gesenkt {st['gesenkt']:.0f}°, zielen {z:.0f}°, voll {v:.0f}°, danach {n:.0f}° (Beugung {alpha:.2f})")
    for label, w in (("zielen", z), ("voll", v)):
        if not (110.0 <= w <= 140.0):
            err(f"Ellbogen {label}: {w:.0f}° (soll 110–140, Mocap 148–151 wirkt zu gestreckt)")
    if alpha > 0.05:
        err(f"Ellbogen: nach dem Zielen noch Beugung {alpha:.2f} (soll 0)")


if PART == "ellbogen":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (8.0, ellbogen_merken("gesenkt")),
             (8.1, rechts(False)), (9.0, ellbogen_merken("zielen")), (9.1, links(False)), (10.6, ellbogen_merken("voll")), (10.7, links(True)),
             (11.2, rechts(True)), (12.4, ellbogen_merken("danach")), (12.5, ellbogen_soll), (12.7, None)]


def kamera_halten():
    # AC_AshCameraMode stellt beim Zielen die Kamera jedes Bild hinter die Schulter -> für Seitenbilder anhalten
    for c in pawn().get_components_by_class(unreal.ActorComponent):
        if "CameraMode" in c.get_class().get_name():
            c.set_component_tick_enabled(False)
    seitenkamera()


if PART == "ellbogen_bild":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (8.0, rechts(False)), (8.8, kamera_halten),
             (9.2, lambda: bild("Ellbogen_zielen")()), (9.4, links(False)), (10.8, lambda: seitenkamera()), (11.1, lambda: bild("Ellbogen_voll")()),
             (11.3, links(True)), (11.5, rechts(True)), (11.8, None)]

def schraegkamera():
    # Spielerkamera schräg von vorn links (Brust, Bogen und Gesicht im Bild; nur für Bilder)
    p = pawn()
    rot = p.get_actor_rotation()
    ziel = p.get_editor_property("mesh").get_socket_location("spine_05")
    ort = ziel + unreal.MathLibrary.get_forward_vector(rot) * 210.0 - unreal.MathLibrary.get_right_vector(rot) * 120.0 + unreal.Vector(0, 0, 15)
    cam = p.get_component_by_class(unreal.CameraComponent)
    cam.set_world_location_and_rotation(ort, unreal.MathLibrary.find_look_at_rotation(ort, ziel), False, True)


if PART == "ziel_bild":   # S7even 18.10. nachts: Bild der Zielhaltung (Spielersicht, seitlich, schräg vorn, voll gespannt)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (8.0, rechts(False)),
             (9.0, lambda: bild("Ziel_Spielersicht")()), (9.3, kamera_halten), (9.6, lambda: bild("Ziel_seitlich")()), (9.8, schraegkamera),
             (10.1, lambda: bild("Ziel_schraeg")()), (10.3, links(False)), (11.8, lambda: seitenkamera()), (12.1, lambda: bild("Ziel_gespannt_seitlich")()),
             (12.3, schraegkamera), (12.6, lambda: bild("Ziel_gespannt_schraeg")()), (12.8, links(True)), (13.0, rechts(True)), (13.3, None)]

# Umrechner-Probe 19.10. (S7even: „am schlimmsten ist das Zielen und Spannen im Spiel“): der Umrechner ist nicht die Ursache
# (docs/analysis/2026-10-19-umrechner-probe-arme.md) -> dieselbe Haltung im Spiel dreimal: alles an / ohne Sehnen-Griff (SehneHand 0) /
# ohne Sehnen-Griff und ohne Ellbogen-Beugung (AshEllbogenRot + AshEllbogenGegenRot 0). Je Fassung: zielend seitlich, gespannt seitlich,
# gespannt schräg; Messung Ellbogen l/r und Handabstand. Bilder Ash/Saved/BogenRig/Bild_Eingriff_<fassung>_<pose>.png
EINGRIFFE = {"eingriffe_bild": "alles_an", "eingriffe_ohne_sehne": "ohne_sehne", "eingriffe_ohne_sehne_ellbogen": "ohne_sehne_ellbogen"}
ABP_FIGUR = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur"


def eingriff_vorbereiten():
    # SehneHand und AshEllbogenRot sind an Instanzen nicht setzbar -> Standardwerte vor Play ändern, restore() stellt sie zurück
    f = EINGRIFFE[PART]
    if f != "alles_an":
        st["sehne0"] = BOGEN_CDO.get_editor_property("SehneHand")
        BOGEN_CDO.set_editor_property("SehneHand", 0.0, NIE)
    if f == "ohne_sehne_ellbogen":
        cdo = unreal.get_default_object(unreal.load_asset(ABP_FIGUR).generated_class())
        st["ell0"] = tuple(cdo.get_editor_property(k) for k in ("AshEllbogenRot", "AshEllbogenGegenRot"))
        for k in ("AshEllbogenRot", "AshEllbogenGegenRot"):
            cdo.set_editor_property(k, unreal.Rotator(0.0, 0.0, 0.0), NIE)
    return []


def eingriff_setzen(fassung):
    def fn():
        print(f"{TAG} Eingriffe {fassung}: SehneHand {bogen().get_editor_property('SehneHand')}, EllbogenRot {anim().get_editor_property('AshEllbogenRot')}")
    return fn


def eingriff_mess(fassung, pose):
    def fn():
        import math
        m = pawn().get_editor_property("mesh")
        out = []
        for sd in ("l", "r"):
            o, u, h = (m.get_socket_location(f"{n}_{sd}") for n in ("upperarm", "lowerarm", "hand"))
            a, b = (o - u).normal(), (h - u).normal()
            out.append(round(math.degrees(math.acos(max(-1.0, min(1.0, a.dot(b))))), 0))
        hand = (m.get_socket_location("hand_r") - m.get_socket_location("hand_l")).length()
        print(f"{TAG} Eingriffe {fassung} {pose}: Ellbogen l/r {out[0]:.0f}/{out[1]:.0f}°, Hände {hand:.0f} cm, Zustand {zustand()}")
    return fn


if PART in EINGRIFFE:
    f = EINGRIFFE[PART]
    t = 8.0
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 10)), (6.5, equip("Weapon_Bow")),
             (t, eingriff_setzen(f)), (t + 0.2, rechts(False)), (t + 1.0, kamera_halten), (t + 1.4, eingriff_mess(f, "zielen")),
             (t + 1.5, lambda: bild(f"Eingriff_{f}_zielen")()), (t + 1.7, links(False)), (t + 3.1, lambda: seitenkamera()),
             (t + 3.4, eingriff_mess(f, "gespannt")), (t + 3.5, lambda: bild(f"Eingriff_{f}_gespannt_seite")()), (t + 3.7, schraegkamera),
             (t + 4.0, lambda: bild(f"Eingriff_{f}_gespannt_schraeg")()), (t + 4.2, links(True)), (t + 4.4, rechts(True)), (t + 5.0, None)]


def kamera_gier(grad):
    def fn():
        pawn().get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=grad))
    return fn


def nahkamera():
    # nah von vorn rechts auf Brust und Bogenhand, enger Bildwinkel (Hintergrund = offenes Feld, wenn die Figur nach Gier 180 zielt)
    p = pawn()
    rot = p.get_actor_rotation()
    m = p.get_editor_property("mesh")
    ziel = (m.get_socket_location("spine_05") + m.get_socket_location("hand_l")) * 0.5
    ort = ziel + unreal.MathLibrary.get_right_vector(rot) * 150.0 + unreal.MathLibrary.get_forward_vector(rot) * 80.0 + unreal.Vector(0, 0, 5)
    cam = p.get_component_by_class(unreal.CameraComponent)
    cam.set_world_location_and_rotation(ort, unreal.MathLibrary.find_look_at_rotation(ort, ziel), False, True)
    cam.set_field_of_view(55.0)


if PART == "ziel_bild2":   # S7even 18.10. nachts: deutlichere Bilder – Spielersicht und seitlich von vorn, je zielen und voll gespannt, Blick ins offene Feld
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (7.8, kamera_gier(90.0)), (8.6, rechts(False)),
             (9.6, lambda: bild("Ziel2_Spielersicht_zielen")()), (9.8, links(False)), (11.3, lambda: bild("Ziel2_Spielersicht_gespannt")()), (11.5, links(True)),
             (12.0, rechts(True)), (12.3, kamera_gier(180.0)), (13.3, rechts(False)), (14.1, kamera_halten), (14.2, nahkamera),
             (14.5, lambda: bild("Ziel2_vorn_zielen")()), (14.7, links(False)), (16.1, nahkamera), (16.4, lambda: bild("Ziel2_vorn_gespannt")()),
             (16.6, links(True)), (16.8, rechts(True)), (17.1, None)]

def brust_vorn():
    # Brust-Richtung aus der Schulterlinie (Bogenschütze steht beim Zielen seitlich zur Schussrichtung)
    m = pawn().get_editor_property("mesh")
    d = m.get_socket_location("upperarm_r") - m.get_socket_location("upperarm_l")
    v = unreal.Vector(d.y, -d.x, 0.0)   # cross(d, oben)
    return v * (1.0 / max(v.length(), 0.01))


def brust_zur_kamera(blick_gier):
    # Figur so drehen, dass die Brust der Kamera zugewandt ist, die nach blick_gier schaut (Hintergrund = offenes Feld)
    def fn():
        p = pawn()
        bv = brust_vorn()
        versatz = math.degrees(math.atan2(bv.y, bv.x)) - p.get_actor_rotation().yaw
        p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=blick_gier + 180.0 - versatz))
    return fn


def frontkamera():
    p = pawn()
    m = p.get_editor_property("mesh")
    ziel = m.get_socket_location("spine_05") * 0.6 + m.get_socket_location("hand_l") * 0.4
    ort = ziel + brust_vorn() * 190.0 + unreal.Vector(0, 0, 8)
    cam = p.get_component_by_class(unreal.CameraComponent)
    cam.set_world_location_and_rotation(ort, unreal.MathLibrary.find_look_at_rotation(ort, ziel), False, True)
    cam.set_field_of_view(60.0)


def kamera_zurueck():
    # Spielerkamera (nach kamera_halten) 70 cm zurück und 15 cm höher – Schulter und Zughand im Bild
    cam = pawn().get_component_by_class(unreal.CameraComponent)
    ort, rot = cam.get_world_location(), cam.get_world_rotation()
    cam.set_world_location_and_rotation(ort - unreal.MathLibrary.get_forward_vector(rot) * 70.0 + unreal.Vector(0, 0, 15), rot, False, True)


if PART == "ziel_bild3":   # S7even 18.10. nachts: deutlichere Bilder (Spielersicht nah und weiter, von vorn auf die Brust), je zielen und gespannt
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (7.8, kamera_gier(90.0)), (8.6, rechts(False)),
             (9.6, lambda: bild("Ziel3_Spieler_zielen")()), (9.8, links(False)), (11.3, lambda: bild("Ziel3_Spieler_gespannt")()),
             (11.4, lambda: [c.set_component_tick_enabled(False) for c in pawn().get_components_by_class(unreal.ActorComponent) if "CameraMode" in c.get_class().get_name()]),
             (11.5, kamera_zurueck), (11.8, lambda: bild("Ziel3_Spieler_weiter_gespannt")()), (12.0, links(True)), (12.4, rechts(True)),
             (13.0, rechts(False)), (13.9, brust_zur_kamera(90.0)), (15.0, frontkamera), (15.3, lambda: bild("Ziel3_vorn_zielen")()), (15.5, links(False)),
             (17.3, lambda: bild("Ziel3_vorn_gespannt")()), (17.5, links(True)), (17.8, rechts(True)), (18.1, None)]

if PART == "arm_bild":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (7.8, arm_winkel("gesenkt")),
             (8.0, rechts(False)), (8.5, lambda: seitenkamera()), (9.2, arm_winkel("zielen")), (9.3, lambda: bild("Arm_zielen")()),
             (9.5, links(False)), (11.0, arm_winkel("voll")), (11.1, lambda: bild("Arm_voll")()), (11.3, links(True)), (11.5, rechts(True)), (11.8, None)]


def pose(name, anteil):
    # Animation einzeln auf der Figur abspielen, bei anteil der Länge anhalten (Bilder zur Auswahl, S7even 17.10. nachmittags)
    def fn():
        seq = unreal.load_asset(f"/Game/Ash/Characters/Animations/Bewegung/MH/Bogen/{name}_MH")
        m = pawn().get_editor_property("mesh")
        m.play_animation(seq, False)
        m.set_position(seq.get_play_length() * anteil, False)
        m.set_play_rate(0.0)
    return fn


HALTUNG_BILDER = [("Bow_St_Idle02", 0.3), ("Bow_Patrol_Idle01", 0.3), ("Bow_Patrol_Act_Idle01", 0.3), ("Bow_Patrol_Walk", 0.3),
                  ("Bow_Patrol_Act_Walk", 0.3), ("Bow_MeleeHit01", 0.4), ("Bow_MeleeHit04", 0.4), ("Bow_MeleeHit07", 0.4)]
if PART == "haltung_bild":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.0, lambda: seitenkamera())]
    for k, (n, a) in enumerate(HALTUNG_BILDER):
        STEPS += [(8.3 + k * 0.6, pose(n, a)), (8.6 + k * 0.6, lambda n=n: bild(f"Haltung_{n}")())]
    STEPS.append((8.4 + len(HALTUNG_BILDER) * 0.6, None))


# Winkelabstand in Grad (0..180)
def winkel(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


# --- Archer-Bewegung (Plan docs/superpowers/plans/2026-10-18-bogen-archer-bewegung.md, Aufgabe 2; ARCHER steht oben) ---


def pose_abstand(pfad, knochen):
    # bestes Bild (alle 0,1 s) der Animation pfad gegen die Haltung der Figur, relativ zum Becken im Komponentenraum -> (Zeit, {Knochen: cm})
    AL = unreal.AnimationLibrary
    seq = unreal.load_asset(pfad)
    def cs(bone, t):
        xf = unreal.Transform()
        for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
            xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
        return xf.translation
    m = pawn().get_editor_property("mesh")
    becken = m.get_socket_transform("pelvis", unreal.RelativeTransformSpace.RTS_COMPONENT).translation
    ist = {b: m.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_COMPONENT).translation - becken for b in knochen}
    bestes, L, t = None, AL.get_sequence_length(seq), 0.0
    while t <= L:
        d = {b: round((ist[b] - (cs(b, t) - cs("pelvis", t))).length(), 1) for b in knochen}
        if bestes is None or max(d.values()) < max(bestes[1].values()):
            bestes = (round(t, 2), d)
        t += 0.1
    return bestes


def pose_naeher(label, archer, mocap, knochen=("hand_l", "hand_r", "spine_05", "thigh_l", "calf_r")):
    # Haltung näher an der Archer-Animation als an der bisherigen Mocap-Animation (unabhängig von festen Abweichungen der Messung)
    def fn():
        a = pose_abstand(ARCHER + archer, knochen)
        m_ = pose_abstand("/Game/Ash/Characters/Animations/Bewegung/MH/Bogen/" + mocap, knochen)
        print(f"{TAG} Archer-Haltung {label}: zu {archer} {max(a[1].values()):.0f} cm {a[1]}, zu {mocap} {max(m_[1].values()):.0f} cm, Zustand {zustand()}")
        if max(a[1].values()) >= max(m_[1].values()):
            err(f"Archer-Haltung {label}: näher an {mocap} ({max(m_[1].values()):.0f} cm) als an {archer} ({max(a[1].values()):.0f} cm)")
    return fn


def pose_ist(label, anim, knochen=("hand_l", "hand_r", "spine_05"), grenze=12.0):
    # Haltung der Figur gegen die Archer-Animation, relativ zum Becken im Komponentenraum; Vergleich mit dem nächstgelegenen Bild (der Leerlauf
    # bewegt sich). Kopf nicht (Blick-Knoten LookAt), beim Zielen Ellbogen statt Bogenhand (gewollte Beugung um 20°, ellbogen_knoten)
    def fn():
        bestes = pose_abstand(ARCHER + anim, knochen)
        print(f"{TAG} Archer-Pose {label}: nächstes Bild von {anim} bei {bestes[0]} s, Abstand {bestes[1]}, Zustand {zustand()}, Montage {montage_anim()}")
        if max(bestes[1].values()) > grenze:
            err(f"Archer-Pose {label}: bis {max(bestes[1].values()):.0f} cm neben {anim} (soll <= {grenze:.0f})")
    return fn


def kopf_merken(key, knochen="head"):
    def fn():
        st[key] = pawn().get_editor_property("mesh").get_socket_rotation(knochen).pitch
    return fn


def kamera_neigung(grad):
    def fn():
        c = pawn().get_controller()
        r = c.get_control_rotation()
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=grad, yaw=r.yaw))
    return fn


def kopf_soll(label, was="Kopf", grenze=8.0):
    def fn():
        d = abs(winkel(st["kopf_hoch"], st["kopf_gerade"]))
        print(f"{TAG} Archer-Blickrichtung {label}: {was} neigt sich um {d:.0f}° bei Kamera +35°")
        if d < grenze:
            err(f"Archer-Blickrichtung {label}: {was} folgt der Kamera nur {d:.0f}° (soll >= {grenze:.0f}, Zielversatz aus den LookAt-Posen)")
    return fn


if PART == "archer_bewegung":
    FC = unreal.get_default_object(NORMAL)
    T_ST, T_ZIEL = list(FC.get_editor_property("AshBogenTempoSt")), FC.get_editor_property("AshBogenZielAnteil")
    R, LI = unreal.Vector(-1, 0, 0), unreal.Vector(0, -1, 0)
    # Blickrichtung ohne Zielen: Brust (spine_05) – den Kopf neigt schon der Blick-Knoten, der Zielversatz bewegt den Oberkörper
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (8.0, pose_naeher("Stand", "A_Ash_BowMove_IP_Idle_01", "A_Ash_BowMocap_Patrol_Idle")),
             (8.05, kamera_neigung(0.0)), (8.4, kopf_merken("kopf_gerade", "spine_05")), (8.45, kamera_neigung(35.0)), (8.9, kopf_merken("kopf_hoch", "spine_05")),
             (8.95, kopf_soll("ohne Zielen", "Brust", 5.0)), (9.0, kamera_neigung(0.0)), (9.3, frei_seitlich)]
    t = 9.5
    RUN = FC.get_editor_property("RunSpeed")   # S7even 18.10. morgens: mit Bogen so schnell wie ohne
    for name, g, i, lauf_anim, rv in (("seitwärts", 90, 2, "A_Ash_BowMove_IP_Run_Right_RF", R), ("rückwärts", 180, 4, "A_Ash_BowMove_IP_Run_Bwd", LI)):
        soll = RUN
        STEPS += [(t, zug(g))] + [(t + 0.4 + k / 30.0, probe) for k in range(36)] + \
                 [(t + 1.7, zug(None)), (t + 1.75, auswerten(f"Archer ohne Zielen {name}", tempo_min=0.88 * soll, tempo_max=1.12 * soll,
                                                               rutsch_max=ideal_rutsch(ARCHER + lauf_anim, soll, rv) + 0.20))]   # Streuung 27–35 % bei ideal 17 (18.10.)
        t += 2.2
    STEPS += [(t, rechts(False)), (t + 0.8, pose_naeher("Zielen", "A_Ash_BowMove_IP_Idle_Aim_01", "A_Ash_BowMocap_Idle", ("lowerarm_l", "hand_r", "spine_05", "thigh_l", "calf_r"))), (t + 0.9, zug(90))] + \
             [(t + 1.3 + k / 30.0, probe) for k in range(30)] + \
             [(t + 2.4, zug(None)), (t + 2.45, auswerten("Archer zielen seitwärts", tempo_min=0.85 * T_ZIEL * T_ST[2], tempo_max=1.15 * T_ZIEL * T_ST[2])),
              (t + 3.0, kamera_neigung(0.0)), (t + 3.5, kopf_merken("kopf_gerade")), (t + 3.6, kamera_neigung(35.0)), (t + 4.2, kopf_merken("kopf_hoch")),
              (t + 4.25, kopf_soll("beim Zielen")), (t + 4.3, kamera_neigung(0.0)), (t + 4.4, rechts(True)), (t + 4.8, None)]


if PART in ("archer_seite", "archer_seite_ziel"):   # Messhilfe 18.10.: seitwärts rechts/links getrennt; _ziel = mit Zielen im vollen Tempo
    FC = unreal.get_default_object(NORMAL)
    T_ST = list(FC.get_editor_property("AshBogenTempoSt"))
    ZA_ALT = FC.get_editor_property("AshBogenZielAnteil")
    if PART == "archer_seite_ziel":   # Vorlage vor dem Play-Start, am Ende zurück
        FC.set_editor_property("AshBogenZielAnteil", 1.0, NIE)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.0, frei_seitlich)] + ([(8.1, rechts(False))] if PART == "archer_seite_ziel" else [])
    t = 8.3
    for name, g, lauf_anim, rv in (("rechts", 90, "A_Ash_BowMove_IP_Run_Right_RF", unreal.Vector(-1, 0, 0)), ("links", -90, "A_Ash_BowMove_IP_Run_Left_LF", unreal.Vector(1, 0, 0))):
        ideal = ideal_rutsch(ARCHER + lauf_anim, T_ST[2], rv)
        print(f"{TAG} Archer seitwärts {name}: ideal {ideal * 100:.0f} %")
        STEPS += [(t, zug(g))] + [(t + 0.4 + k / 30.0, probe) for k in range(36)] + [(t + 0.41 + k / 30.0, lambda: fuss_koerper_probe()) for k in range(36)] +                  [(t + 1.65, lambda name=name: fuss_koerper_soll(name)()), (t + 1.0, lambda name=name: archer_diag(name)()), (t + 1.7, zug(None)),
                  (t + 1.75, auswerten(f"Archer {name}", rutsch_max=ideal + 0.15))]
        t += 2.2
    STEPS += [(t, lambda: FC.set_editor_property("AshBogenZielAnteil", ZA_ALT, NIE)), (t + 0.1, None)]
    STEPS.sort(key=lambda x: x[0])


def archer_diag(label):
    def fn():
        a_ = anim()
        werte = {}
        jess = [x for x in unreal.ObjectIterator(unreal.AnimInstance) if x.get_class().get_name() == "ABP_AshJessSchicht_C" and x.get_outer() == a_.get_outer()]
        for ins, ks in ((a_, ("Direction(Degree)", "GroundSpeed(Length)", "AshBogenZiel", "AshBogenSprint", "AshIsCrouching", "AshBogen", "AshGASP", "AshGASPOben")),
                        (jess[0] if jess else None, ("AshPaketDirekt", "IsSwimming", "AshHaltung", "IsSleep", "IsAlive"))):
            for k in ks:
                try:
                    v = ins.get_editor_property(k)
                    werte[k] = round(v, 1) if isinstance(v, float) else v
                except Exception:
                    werte[k] = "?"
        werte["Montage"] = montage_anim()
        werte["Montage Jess"] = jess[0].get_current_active_montage().get_name() if jess and jess[0].get_current_active_montage() else None
        pw = pawn()
        print(f"{TAG} Archer-Diag {label}: {werte}, Gier Figur {pw.get_actor_rotation().yaw:.0f}, Kamera {pw.get_controller().get_control_rotation().yaw:.0f}, "
              f"Tempo {(pw.get_velocity() * unreal.Vector(1, 1, 0)).length():.0f}")
    return fn


def fuss_koerper_probe():
    # Standfuß relativ zum Körper (Komponentenraum, Mesh: vorwärts +Y, links +X): Richtung und Tempo der Beinbewegung selbst
    m = pawn().get_editor_property("mesh")
    l = m.get_socket_transform("ball_l", unreal.RelativeTransformSpace.RTS_COMPONENT).translation
    r = m.get_socket_transform("ball_r", unreal.RelativeTransformSpace.RTS_COMPONENT).translation
    tief = l if l.z < r.z else r
    seite = "l" if l.z < r.z else "r"
    try:
        st.setdefault("dg", []).append((round(anim().get_editor_property("Direction(Degree)")), round(anim().get_editor_property("GroundSpeed(Length)"))))
    except Exception:
        pass
    fk = st.setdefault("fk", [])
    if fk and fk[-1][1] == seite and tief.z < 8 and fk[-1][2].z < 8 and st["t"] > fk[-1][0]:
        st.setdefault("fkv", []).append((tief - fk[-1][2]) * (1.0 / (st["t"] - fk[-1][0])))
    fk.append((st["t"], seite, tief))


def fuss_koerper_soll(label):
    def fn():
        v = st.pop("fkv", [])
        fk = st.pop("fk", [])
        dg = st.pop("dg", [])
        if dg:
            print(f"{TAG} Eingänge {label}: Richtung {min(d[0] for d in dg)}..{max(d[0] for d in dg)}, Tempo {min(d[1] for d in dg)}..{max(d[1] for d in dg)}, "
                  f"Folge {[d[0] for d in dg[:12]]}")
        wechsel = [fk[i][0] for i in range(1, len(fk)) if fk[i][1] != fk[i - 1][1]]
        if len(wechsel) > 1:
            xs = [x[2].x for x in fk]
            print(f"{TAG} Takt {label}: Fußwechsel alle {(wechsel[-1] - wechsel[0]) / (len(wechsel) - 1):.2f} s ({len(wechsel)} Wechsel), "
                  f"Standfuß-x von {min(xs):.0f} bis {max(xs):.0f}")
        if not v:
            print(f"{TAG} Fuß gegen Körper {label}: keine Standphase")
            return
        m = unreal.Vector(sum(x.x for x in v) / len(v), sum(x.y for x in v) / len(v), 0)
        print(f"{TAG} Fuß gegen Körper {label}: Standfuß wandert mit {m.length():.0f} cm/s nach (x links {m.x:.0f}, y vorwärts {m.y:.0f}) – Körper läuft entgegengesetzt")
    return fn


if PART == "archer_seite_direkt":   # Messhilfe 18.10.: Run_Right_RF direkt auf der Figur (am ABP vorbei), dabei seitwärts laufen
    FC = unreal.get_default_object(NORMAL)
    T_ST = list(FC.get_editor_property("AshBogenTempoSt"))

    def direkt_an():
        m = pawn().get_editor_property("mesh")
        m.play_animation(unreal.load_asset(ARCHER + "A_Ash_BowMove_IP_Run_Right_RF"), True)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.0, frei_seitlich), (8.2, direkt_an), (8.3, zug(90))] +             [(8.7 + k / 30.0, probe) for k in range(36)] + [(8.71 + k / 30.0, fuss_koerper_probe) for k in range(36)] + [(9.95, fuss_koerper_soll("direkt")),
             (10.0, zug(None)), (10.05, auswerten("Archer rechts direkt",
             rutsch_max=ideal_rutsch(ARCHER + "A_Ash_BowMove_IP_Run_Right_RF", T_ST[2], unreal.Vector(-1, 0, 0)) + 0.15)), (10.3, None)]


if PART == "archer_geduckt":   # Plan Aufgabe 3: geduckt stehen, gehen und zielen mit dem Archer-Satz, Tempo je Richtung, Blickrichtung ohne Zielen
    FC = unreal.get_default_object(NORMAL)
    T_CR, ZA = list(FC.get_editor_property("AshBogenTempoCr")), FC.get_editor_property("AshBogenZielAnteil")
    R = unreal.Vector(-1, 0, 0)
    T_CR = [FC.get_editor_property("CrouchSpeed")] * 5   # S7even 18.10. morgens: so schnell wie geduckt ohne Bogen
    ideal_cr = lambda: ideal_rutsch(ARCHER + "A_Ash_BowMove_IP_Crouch_Right", T_CR[2], R)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (7.5, lambda: pawn().crouch(False)),
             (8.6, pose_naeher("geduckt", "A_Ash_BowMove_IP_Crouch_Idle", "A_Ash_BowMocap_Idle_Crouch")),
             (8.65, kamera_neigung(0.0)), (9.0, kopf_merken("kopf_gerade", "spine_05")), (9.05, kamera_neigung(35.0)), (9.5, kopf_merken("kopf_hoch", "spine_05")),
             (9.55, kopf_soll("geduckt ohne Zielen", "Brust", 5.0)), (9.6, kamera_neigung(0.0)), (9.8, frei_seitlich), (10.0, zug(90))] +             [(10.4 + k / 30.0, probe) for k in range(36)] +             [(11.7, zug(None)), (11.75, lambda: auswerten("Archer geduckt seitwärts", tempo_min=0.88 * T_CR[2], tempo_max=1.12 * T_CR[2], rutsch_max=ideal_cr() + 0.20)()),
             (12.2, rechts(False)), (13.0, pose_naeher("geduckt zielen", "A_Ash_BowMove_IP_Crouch_Aim", "A_Ash_BowMocap_Idle_Crouch", ("lowerarm_l", "hand_r", "spine_05", "thigh_l", "calf_r"))),
             (13.1, zug(90))] + [(13.5 + k / 30.0, probe) for k in range(30)] +             [(14.6, zug(None)), (14.65, auswerten("Archer geduckt zielen seitwärts", tempo_min=0.85 * ZA * T_CR[2], tempo_max=1.15 * ZA * T_CR[2])),
             (14.8, rechts(True)), (15.0, lambda: pawn().un_crouch(False)), (15.3, None)]


def bleibt_soll(label, mindest):
    # Figur ist der Kamera NICHT gefolgt (im Stand unter der Dreh-Schwelle) und es lief kein Dreh-Schritt
    def fn():
        d = abs((pawn().get_actor_rotation().yaw - st["kam"] + 180.0) % 360.0 - 180.0)
        mont = st.pop("dr", [])
        print(f"{TAG} Drehen {label}: Montagen {mont}, Figur {d:.0f}° neben der Kamera")
        if d < mindest:
            err(f"Drehen {label}: Figur ist der Kamera gefolgt ({d:.0f}° daneben, soll >= {mindest:.0f} – im Stand erst ab 60° ein Dreh-Schritt)")
        if any("Rotate" in m or "Turn" in m for m in mont):
            err(f"Drehen {label}: Dreh-Schritt unter der Schwelle ({mont})")
    return fn


if PART == "archer_startstopp":   # Plan Aufgabe 4: Dreh-Schritte im Stand (gesenkt, aufrecht und geduckt), beim Zielen direkt
    def dreh(t, grad, label, anim, dauer=1.6):
        return [(t, kamera_um(grad))] + [(t + 0.05 + i / 30.0, dr_probe) for i in range(int(dauer * 30))] + [(t + dauer + 0.1, dr_soll(label, anim))]
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, kamera_um(0.0)), (6.5, equip("Weapon_Bow")), (8.0, kamera_um(40.0))] + [(8.05 + i / 30.0, dr_probe) for i in range(24)] + \
            [(8.9, bleibt_soll("40° im Stand", 30.0))] + dreh(9.2, 90.0, "90° rechts", "A_Ash_BowMove_Rotate_90_R") + dreh(11.2, -100.0, "100° links", "A_Ash_BowMove_Rotate_90_L") + \
            dreh(13.2, 170.0, "170° rechts", "A_Ash_BowMove_Rotate_180_R", 1.9) + [(15.4, lambda: pawn().crouch(False))] + \
            dreh(16.2, 90.0, "geduckt 90° rechts", "A_Ash_BowMove_Crouch_Turn_90_R") + [(18.1, lambda: pawn().un_crouch(False)), (18.6, rechts(False))] + \
            dreh(19.4, 80.0, "beim Zielen", None, 1.2) + [(20.8, rechts(True))]

    # Anlauf/Stopp (Root-Motion-Montagen): Figur steht zur Kamera, dann Eingabe relativ zur Kamera; Stopp beim Loslassen
    def bereit(g):
        def fn():
            p = pawn()
            p.set_actor_location(st["start"], False, True)
            r = unreal.Rotator(roll=0.0, pitch=0.0, yaw=st["frei_yaw"] - g)
            p.get_controller().set_control_rotation(r)
            p.set_actor_rotation(r, True)
            st["dr"] = []
        return fn

    def los(g):
        def fn():
            st["zug"] = g
            st["sp"] = []
        return fn

    def halt():
        st.pop("zug", None)
        st["halt_ort"] = pawn().get_actor_location()
        st["halt_v"] = (pawn().get_velocity() * unreal.Vector(1, 1, 0)).length()
        st["stopp_v"] = []

    def v_probe():
        if "stopp_v" in st:
            st["stopp_v"].append((pawn().get_velocity() * unreal.Vector(1, 1, 0)).length())

    def as_soll(label, anlauf, stopp, weg_min):
        def fn():
            mont = st.pop("dr", [])
            p = pawn()
            v = (p.get_velocity() * unreal.Vector(1, 1, 0)).length()
            weg = ((p.get_actor_location() - st["halt_ort"]) * unreal.Vector(1, 1, 0)).length()
            print(f"{TAG} Anlauf/Stopp {label}: Montagen {mont}, nach dem Loslassen {weg:.0f} cm geglitten, Tempo jetzt {v:.0f}, "
                  f"fällt {p.get_editor_property('character_movement').is_falling()}, Höhe {p.get_actor_location().z - st['start'].z:.0f}")
            if anlauf not in mont:
                err(f"Anlauf {label}: {anlauf} lief nicht ({mont})")
            if not any(m.startswith(stopp) for m in mont):
                err(f"Stopp {label}: keine {stopp}*-Montage ({mont})")
            if v > 5.0:
                err(f"Stopp {label}: Figur steht nicht (Tempo {v:.0f})")
            if weg < weg_min:
                err(f"Stopp {label}: nur {weg:.0f} cm nach dem Loslassen (Root Motion soll ausgleiten, >= {weg_min:.0f})")
            spitze = max(st.pop("stopp_v", [0.0]) or [0.0])
            print(f"{TAG} Anlauf/Stopp {label}: Tempo beim Loslassen {st['halt_v']:.0f}, schnellstes danach {spitze:.0f}")
            if spitze > 1.25 * st["halt_v"] + 10.0:
                err(f"Stopp {label}: Ruck beim Stopp – {spitze:.0f} cm/s nach dem Loslassen bei {st['halt_v']:.0f} (soll <= 125 %)")
        return fn

    def as_spur(label):
        def fn():
            p = pawn()
            cm = p.get_editor_property("character_movement")
            bk = [c for c in p.get_components_by_class(unreal.ActorComponent) if "AshBogen" in c.get_class().get_name()][0]
            w = {}
            for k in ("AsLaeuft", "AsWarEingabe", "AsFrisch", "Zustand", "StoppAn", "LeerlaufLaeuft"):
                try:
                    w[k] = bk.get_editor_property(k)
                except Exception:
                    w[k] = "?"
            print(f"{TAG} Spur {label}: Tempo {(p.get_velocity() * unreal.Vector(1, 1, 0)).length():.0f}, Beschl. {cm.get_current_acceleration().length():.0f}, "
                  f"Ort {((p.get_actor_location() - st['start']) * unreal.Vector(1, 1, 0)).length():.0f}, Montage {montage_anim()}, {w}")
        return fn

    def ziel_im_stopp():
        m = montage_anim()
        print(f"{TAG} Anlauf/Stopp Zielen im Stopp: Montage {m}, Zustand {zustand()}")
        if m and "_Stop_" in m:
            err(f"Stopp: Zielen beendet den Stopp nicht ({m}) – die Zielhaltung bliebe verdeckt")

    def abbruch_soll():
        m = montage_anim()
        v = (pawn().get_velocity() * unreal.Vector(1, 1, 0)).length()
        print(f"{TAG} Anlauf/Stopp neue Eingabe im Stopp: Montage {m}, Tempo {v:.0f}")
        if m and "_Stop_" in m:
            err(f"Stopp: neue Eingabe bricht den Stopp nicht ab ({m})")
        if v < 150.0:
            err(f"Stopp: nach neuer Eingabe nur {v:.0f} cm/s (soll >= 150)")

    def runde(t, g, label, anlauf, stopp, weg_min, lauf=1.0, duck=False):
        return [(t, bereit(g))] + ([(t + 0.1, lambda: pawn().crouch(False))] if duck else []) + [(t + 0.5, los(g))] + [(t + 0.52 + i / 30.0, dr_probe) for i in range(int((lauf + 1.9) * 30))] + \
               [(t + 0.5 + lauf, halt), (t + 0.5 + lauf + 2.0, as_soll(label, anlauf, stopp, weg_min))] + \
               [(t + 0.53 + lauf + i / 30.0, v_probe) for i in range(50)]
    STEPS += [(21.3, kamera_um(0.0)), (21.5, frei_seitlich)] + \
             runde(21.7, 90, "Lauf rechts", "A_Ash_BowMove_Run_Right_RF_Start", "Bow_Run_Right_Stop_", 40.0) + \
             [(26.0, rechts(False))] + runde(26.3, 90, "Zielen rechts", "A_Ash_BowMove_Walk_Right_RF_Start_Aim", "Bow_Walk_Right_Aim_Stop_", 10.0) + \
             [(30.6, rechts(True))] + runde(31.4, 180, "geduckt zurück", "A_Ash_BowMove_Crouch_Bwd_Start", "Bow_Crouch_Bwd_Stop_", 5.0, duck=True) + \
             [(35.7, lambda: pawn().un_crouch(False)), (36.0, bereit(0)), (36.5, los(0)), (37.5, halt), (37.8, los(0)), (38.9, abbruch_soll), (39.0, halt), (39.24, lambda: st.update(dr=[])), (39.25, rechts(False)), (39.55, ziel_im_stopp)] + \
             [(39.27 + i / 30.0, dr_probe) for i in range(18)] + [(39.9, lambda: mit_soll("Zielen im Stopp hebt an", "A_Ash_BowMove_IP_Idle_2_Aim_Fast")()), (40.0, rechts(True))]

    # Abschluss-Prüfung 18.10. (frischer Prüfer): Randfälle
    def mit_soll(label, teil):
        def fn():
            mont = st.get("dr", [])
            print(f"{TAG} Randfall {label}: Montagen {mont}")
            if not any(teil in m for m in mont):
                err(f"Randfall {label}: keine Montage mit {teil} ({mont})")
        return fn

    def ohne_soll(label, teil):
        def fn():
            mont = st.get("dr", [])
            print(f"{TAG} Randfall {label}: Montagen {mont}")
            if any(teil in m for m in mont):
                err(f"Randfall {label}: {teil} lief ({mont})")
        return fn

    def proben(t, dauer):
        return [(t, lambda: st.update(dr=[]))] + [(t + 0.02 + i / 30.0, dr_probe) for i in range(int(dauer * 30))]

    def verdreht():
        p = pawn()
        p.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=p.get_controller().get_control_rotation().yaw - 45.0), True)

    def hoch():
        p = pawn()
        # 1,8 m: bei 3 m landet die Figur auf der Deckenplatte über dem Prüfplatz (Messhilfe as_diag); ohne Anstoß fällt sie nicht los;
        # aus 1,2 m fällt sie nur 0,37 s – der Dreh-Schritt kommt erst mit der Landung (richtig so)
        p.set_actor_location(p.get_actor_location() + unreal.Vector(0, 0, 180.0), False, True)
        p.launch_character(unreal.MathLibrary.get_forward_vector(p.get_actor_rotation()) * 50.0, True, True)

    def fps(n):
        return lambda: unreal.SystemLibrary.execute_console_command(world(), f"t.MaxFPS {n}")
    # Dreh-Schritt während des Stopps darf den Stopp nicht abwürgen
    # 18.10.: seit dem Tempo 515 sind Stopps kürzer (mind. 0,5 s) – der Dreh-Schritt darf kommen, sobald der Stopp ausblendet (letzte 0,25 s),
    # nicht vorher; geprüft wird der Start gegen das Stopp-Ende (AC_AshBogen.AsBis) statt eines festen Fensters
    def stopp_dreh_probe():
        bk = bogen()
        m = montage_anim() or "-"
        st.setdefault("sd", []).append((unreal.GameplayStatics.get_time_seconds(world()), m, bk.get_editor_property("AsBis")))

    def stopp_dreh_soll():
        sd = st.get("sd", [])
        bis = max((b for t, m, b in sd if "_Stop_" in m), default=None)
        rot = next((t for t, m, b in sd if "Rotate" in m), None)
        print(f"{TAG} Randfall Kamera dreht im Stopp: Stopp bis {bis}, Dreh-Schritt ab {rot}, Montagen {sorted({m for t, m, b in sd})}")
        if bis is None:
            err("Randfall Kamera dreht im Stopp: kein Stopp")
        elif rot is not None and rot < bis - 0.3:
            err(f"Randfall Kamera dreht im Stopp: Dreh-Schritt {bis - rot:.2f} s vor dem Stopp-Ende")
    STEPS += [(41.0, bereit(0)), (41.5, los(0)), (42.5, halt), (42.75, kamera_um(90.0)), (42.4, lambda: st.update(sd=[]))] + \
             [(42.42 + i / 60.0, stopp_dreh_probe) for i in range(90)] + [(43.95, stopp_dreh_soll)]
    # in der Luft kein Dreh-Schritt
    def faellt_soll():
        f = pawn().get_editor_property("character_movement").is_falling()
        print(f"{TAG} Randfall Kamera dreht im Fallen: fällt {f}")
        if not f:
            err("Randfall Kamera dreht im Fallen: Figur fällt nicht (Prüfaufbau)")
    STEPS += [(46.0, bereit(0)), (46.3, hoch), (46.35, kamera_um(90.0)), (46.45, faellt_soll)] + proben(46.36, 0.35) + [(46.75, ohne_soll("Kamera dreht im Fallen", "Rotate"))]
    # Figur 45° neben der Kamera: kein schräger Anlauf
    STEPS += [(48.5, bereit(0)), (48.6, verdreht)] + proben(48.9, 0.7) + [(49.0, los(0)), (49.65, ohne_soll("Losgehen mit verdrehter Figur", "_Start")), (50.0, halt)]
    # Sprint aus dem Stand: kein Anlauf, aus dem Sprint kein Stopp
    STEPS += [(51.5, bereit(0)), (52.0, sprint(True))] + proben(51.9, 0.7) + [(52.05, los(0)), (52.65, ohne_soll("Sprint aus dem Stand", "_Start")),
             (53.5, halt)] + proben(53.45, 0.75) + [(54.25, ohne_soll("Anhalten aus dem Sprint", "_Stop_")), (54.3, sprint(False))]
    # geduckt zielend stoppen (Tempo ~97 cm/s)
    STEPS += [(55.5, bereit(0)), (55.6, lambda: pawn().crouch(False)), (55.9, rechts(False)), (56.4, los(0)), (57.6, halt)] + proben(57.55, 0.85) + \
             [(58.45, mit_soll("geduckt zielend anhalten", "_Stop_")), (58.6, rechts(True)), (58.8, lambda: pawn().un_crouch(False))]
    # zielend mit Neigung: kein Anlauf/Stopp (der Kanal StateSlot läge über der Zielneigung)
    STEPS += [(60.0, bereit(0)), (60.2, rechts(False)), (60.4, kamera_neigung(30.0))] + proben(60.5, 0.7) + [(60.6, los(0)),
             (61.25, ohne_soll("zielend mit Neigung losgehen", "_Start")), (61.85, halt)] + proben(61.8, 0.7) + \
             [(62.55, ohne_soll("zielend mit Neigung anhalten", "_Stop_")), (62.6, kamera_neigung(0.0)), (62.7, rechts(True))]
    # niedrige Bildrate: der Anlauf kommt trotzdem
    STEPS += [(64.0, bereit(0)), (64.1, fps(20))] + proben(64.4, 0.8) + [(64.5, los(0)), (65.25, mit_soll("Losgehen bei 20 Bildern/s", "_Start")),
             (65.3, fps(0)), (65.5, halt), (67.0, None)]
    STEPS.sort(key=lambda x: x[0])   # Proben, Loslassen und Spur greifen ineinander


if PART == "archer_fallen":   # Plan Aufgabe 5c: 3 m über dem Boden loslassen -> Archer-Fallschleife, Landung Bow_Landing; Schwung nach vorn bleibt
    def hoch():
        p = pawn()
        p.set_actor_location(p.get_actor_location() + unreal.Vector(0, 0, 300.0), False, True)
        p.launch_character(unreal.MathLibrary.get_forward_vector(p.get_actor_rotation()) * 200.0, True, True)
        st["dr"] = []
        st["fall_ort"] = p.get_actor_location()

    def fall_soll():
        mont = st.pop("dr", [])
        p = pawn()
        weg = ((p.get_actor_location() - st["fall_ort"]) * unreal.Vector(1, 1, 0)).length()
        print(f"{TAG} Fallen: Montagen {mont}, in der Luft {p.get_editor_property('character_movement').is_falling()}, vorwärts {weg:.0f} cm")
        if "A_Ash_BowMove_Falling_Loop_Edit" not in mont:
            err(f"Fallen: A_Ash_BowMove_Falling_Loop_Edit lief nicht ({mont})")
        if "A_Ash_BowMove_Landing" not in mont:
            err(f"Landung nach dem Fallen: A_Ash_BowMove_Landing lief nicht ({mont})")
        if weg < 60.0:
            err(f"Fallen: Schwung nach vorn verloren (nur {weg:.0f} cm)")
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, lambda: kamera_um(0.0)()), (6.5, equip("Weapon_Bow")), (9.0, hoch)] + \
            [(9.03 + i / 30.0, dr_probe) for i in range(60)] + [(11.1, fall_soll), (11.4, None)]


if PART == "archer_zielen":   # Plan Aufgabe 5d: Anheben, Spannen (hält), Schuss (stark/normal), Absenken – stehend und geduckt
    def mont_seit(key):
        def fn():
            st[key] = []
        return fn

    def mont_probe(key):
        def fn():
            m = montage_anim()
            if key in st and m and (not st[key] or st[key][-1] != m):
                st[key].append(m)
        return fn

    def mont_soll(key, label, anim):
        def fn():
            mont = st.pop(key, [])
            print(f"{TAG} Zielen-Ablauf {label}: Montagen {mont}, Zustand {zustand()}")
            if anim not in mont:
                err(f"Zielen-Ablauf {label}: {anim} lief nicht ({mont})")
        return fn

    def arm_laenge():
        m = pawn().get_editor_property("mesh")
        sh, el, ha = (m.get_socket_location(b) for b in ("upperarm_r", "lowerarm_r", "hand_r"))
        return (el - sh).length(), (ha - el).length()

    def arm_merken():
        st["arm0"] = arm_laenge()

    def haelt_soll():
        # S7even 18.10. morgens: „fetter Unterarm“ – die Halte-Kopie stauchte die Armknochen auf 72 %; jetzt das Original am Endstand angehalten
        m = montage_anim()
        o, u = arm_laenge()
        o0, u0 = st["arm0"]
        print(f"{TAG} Zielen-Ablauf hält gespannt: Montage {m}, Zustand {zustand()}, Arm rechts {o:.1f}/{u:.1f} cm (Stand {o0:.1f}/{u0:.1f})")
        if m != "A_Ash_BowMove_IP_Aim_Pull":
            err(f"Zielen-Ablauf: beim Halten läuft {m} statt A_Ash_BowMove_IP_Aim_Pull (Oberkörper fiele aus der Spannung)")
        if o < 0.95 * o0 or u < 0.95 * u0:
            err(f"Zielen-Ablauf: rechter Arm gestaucht ({o:.1f}/{u:.1f} statt {o0:.1f}/{u0:.1f} cm)")

    def schritt(t, aktion, key, label, anim, dauer=0.8):
        return [(t - 0.02, mont_seit(key)), (t, aktion)] + [(t + 0.03 + i / 30.0, mont_probe(key)) for i in range(int(dauer * 30))] + [(t + dauer + 0.05, mont_soll(key, label, anim))]
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, lambda: kamera_um(0.0)()), (6.4, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow"))] + \
            [(8.5, arm_merken)] + schritt(9.0, rechts(False), "z1", "anheben", "A_Ash_BowMove_IP_Idle_2_Aim_Fast", 0.6) + \
            schritt(10.0, links(False), "z2", "spannen", "A_Ash_BowMove_IP_Aim_Pull", 0.6) + [(13.0, haelt_soll), (18.6, haelt_soll)] + \
            schritt(18.8, links(True), "z3", "starker Schuss", "A_Ash_BowMove_IP_Shoot_2_Aim_02", 0.5) + \
            [(20.6, links(False))] + schritt(21.1, links(True), "z4", "normaler Schuss", "A_Ash_BowMove_IP_Shoot_2_Aim", 0.5) + \
            schritt(22.9, rechts(True), "z5", "absenken", "A_Ash_BowMove_IP_Aim_2_Idle", 0.6) + [(24.1, lambda: pawn().crouch(False))] + \
            schritt(25.1, rechts(False), "z6", "geduckt anheben", "A_Ash_BowMove_IP_Crouch_Idle_2_Aim_Fast", 0.6) + [(26.1, links(False))] + \
            schritt(26.6, links(True), "z7", "geduckt normaler Schuss", "A_Ash_BowMove_IP_Crouch_Shoot_2_Aim", 0.5) + \
            [(28.1, rechts(True)), (28.4, lambda: pawn().un_crouch(False)), (28.8, None)]
    STEPS.sort(key=lambda x: x[0])


if PART == "archer_ziehen":   # Plan Aufgabe 5e: Ziehen/Wegstecken vom Rücken mit Archer Equip_Quick/Unequip_Quick (Halterung, Kanal UpperBody)
    def zieh_soll(label, anim):
        def fn():
            mont = st.pop("dr", [])
            print(f"{TAG} Ziehen {label}: Montagen {mont}")
            if anim not in mont:
                err(f"Ziehen {label}: {anim} lief nicht ({mont})")
        return fn
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, lambda: kamera_um(0.0)()), (6.45, lambda: st.update(dr=[])), (6.5, equip("Weapon_Bow"))] + \
            [(6.55 + i / 30.0, dr_probe) for i in range(75)] + [(9.1, zieh_soll("Bogen ziehen", "A_Ash_BowMove_IP_Equip_Quick")),
             (9.45, lambda: st.update(dr=[])), (9.5, equip("Weapon_Sword"))] + [(9.55 + i / 30.0, dr_probe) for i in range(75)] + \
            [(12.1, zieh_soll("Bogen wegstecken", "A_Ash_BowMove_IP_Unequip_Quick")), (12.4, None)]


# S7even 19.10.: „wenn man den Bogen wegsteckt, ist er weg, aber die Bogen-Animation ist noch da – erst Fackel und zurück hilft“
def haltung_soll(label, soll):
    def fn():
        a_ = anim()
        jess = [x for x in unreal.ObjectIterator(unreal.AnimInstance) if x.get_class().get_name() == "ABP_AshJessSchicht_C" and x.get_outer() == a_.get_outer()]
        h = jess[0].get_editor_property("AshHaltung") if jess else -1
        stance = jess[0].get_editor_property("Stance") if jess else None
        it = pawn().get_editor_property("UsableItemActor")
        print(f"{TAG} Haltung {label}: AshHaltung {h}, Stance {stance}, Gegenstand {it.get_name() if it else None}, Bogen-Zustand {zustand()}")
        if h != soll:
            err(f"Haltung {label}: AshHaltung {h} statt {soll}")
    return fn


def gleiche_taste():
    pc, man = pcm()
    man.call_method("TryToSelectHotbarSlot_Server", (st["slot"],))   # dieselbe Taste noch einmal = wegstecken


# S7even 19.10.: „die Pfeile sitzen nicht richtig – wir hatten ihn um 90° Richtung Mitte gedreht, jetzt schaut er nach rechts zur Seite“
def pfeil_lage():
    p = pawn()
    m = p.get_editor_property("mesh")
    it = p.get_editor_property("UsableItemActor")
    hr, hl = m.get_socket_location("hand_r"), m.get_socket_location("hand_l")
    soll = (hl - hr).normal()
    for c in (it.get_components_by_class(unreal.StaticMeshComponent) if it else []):
        if c.get_name() != "Arrow" or not c.get_editor_property("static_mesh"):
            continue
        sm = c.get_editor_property("static_mesh")
        b = sm.get_bounding_box()
        ext = b.max - b.min
        lang = max(("x", ext.x), ("y", ext.y), ("z", ext.z), key=lambda e: e[1])[0]
        xf = c.get_world_transform()
        achse = {"x": xf.get_forward_vector() if hasattr(xf, "get_forward_vector") else unreal.MathLibrary.get_forward_vector(xf.rotation.rotator()),
                 "y": unreal.MathLibrary.get_right_vector(xf.rotation.rotator()), "z": unreal.MathLibrary.get_up_vector(xf.rotation.rotator())}[lang]
        spitze = "+" if (b.max.x if lang == "x" else b.max.y if lang == "y" else b.max.z) > -(b.min.x if lang == "x" else b.min.y if lang == "y" else b.min.z) else "-"
        print(f"{TAG} Pfeil: Modell {sm.get_name()}, Länge {round(max(ext.x, ext.y, ext.z), 1)} cm entlang {lang} (weiter nach {spitze}), sichtbar {c.is_visible()}, "
              f"Winkel Längsachse zur Linie rechte->linke Hand {math.degrees(math.acos(max(-1, min(1, abs(achse.dot(soll)))))):.0f}°")
        if math.degrees(math.acos(max(-1, min(1, abs(achse.dot(soll)))))) > 15:
            err(f"Pfeil: Längsachse {lang} steht schräg zur Zuglinie")


def pfeil_sichtbar(label, soll):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        ist = bool(pf and pf.is_visible())
        print(f"{TAG} Pfeil {label}: sichtbar {ist}, Zustand {zustand()}")
        if ist != soll:
            err(f"Pfeil {label}: sichtbar {ist}, erwartet {soll}")
    return fn


# Essential 19.10. (Aufgabe 4; abends: Pfeil liegt schon gesenkt eingelegt, sobald Vorrat da ist – BgPfeilRuhe): Zielen zeigt den Pfeil, Spannen -> gespannt -> Schuss -> Nachladen (6, Pfeil weg, ab 1,1 s wieder da) -> zielen;
# Schnellschuss ohne Zielen (7) -> Schuss -> Nachladen -> gesenkt (1)
def schlag_folge_merken():
    k = next((c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshKampf"), None)
    print(f"{TAG} Schuss-Kombo: Schlag jetzt {k.get_editor_property('Schlag') if k else '?'} (16..18 = S1..S3)")


if PART == "ess_ablauf":
    # 19.10. spät: nach dem Ziehen lädt die Figur erst einen Pfeil (Erstladen ~8,75–9,5 s) – alle Schritte ab 8,3 s um 1,5 s verschoben
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 10)), (6.5, equip("Weapon_Bow")), (9.80, zustand_ist("bereit", 1)), (9.85, pfeil_sichtbar("bereit", True)),
             (10.00, rechts(False)), (10.70, zustand_ist("zielen", 2)), (10.75, pfeil_sichtbar("zielen", True)),
             (10.80, merken("e0")), (10.90, links(False)), (11.30, zustand_ist("spannen", 3)), (12.20, zustand_ist("gespannt", 4, 0.99)),
             (12.30, links(True)), (12.33, verbraucht("Schuss", "e0", -1, 1, -1)), (12.40, zustand_ist("Schuss -> nachladen", 6)), (12.70, pfeil_sichtbar("nach dem Schuss", False)),
             (13.70, pfeil_sichtbar("beim Nachladen", True)), (14.10, zustand_ist("nach dem Nachladen zielen", 2)),
             (14.20, rechts(True)), (14.70, zustand_ist("gesenkt", 1)), (14.75, pfeil_sichtbar("gesenkt", True)),
             # Schuss-Kombo (Linksklick ohne Zielen, wie im Paket: Attack_10 -> 13 -> 14, Pfeil bei 0,34/0,16/0,15 s je Schlag, Tempo 1,0; Weiter-Fenster ab 0,5 s)
             (15.00, merken("q0")), (15.10, links(False)), (15.15, links(True)), (15.30, zustand_ist("Schuss-Kombo Schlag", 5)), (15.25, pfeil_sichtbar("Schuss-Kombo Start", True)),
             (15.60, verbraucht("Schuss-Kombo 1", "q0", -1, 1, -1)), (15.80, merken("q1")), (15.90, links(False)), (15.95, links(True)),
             (16.20, verbraucht("Schuss-Kombo 2", "q1", -1, 1, -1)), (17.00, schlag_folge_merken), (19.00, zustand_ist("nach der Schuss-Kombo gesenkt", 1)), (19.30, None)]



# Essential Aufgabe 5 (S7even 19.10. Punkt 1 „linke Hand viel zu hoch“): Bogen-Neigung (Zuglinie Sehne-Ruhelage -> Griff, Welt) gegen die
# Kamera-Neigung bei -20/0/+20°, zielend und gespannt; Abweichung > 5° = Zielversatz-Spanne prüfen. Bilder Bild_Neigung_<grad>_<zustand>.png
def kamera_neigung(grad):
    def fn():
        c = pawn().get_controller()
        r = c.get_control_rotation()
        c.set_control_rotation(unreal.Rotator(roll=0.0, pitch=float(grad), yaw=r.yaw))
    return fn


def neigung_mess(label, grad):
    def fn():
        import math
        m, it, sk, pf = sh_bogen_teile()
        if not sk:
            err(f"Neigung {label}: kein Skelett-Bogen")
            return
        v = sk.get_world_location() - sk.get_socket_location("StringRest")   # Zuglinie nach vorn
        neig = math.degrees(math.atan2(v.z, (v.x ** 2 + v.y ** 2) ** 0.5))
        kam = pawn().get_controller().get_control_rotation().pitch
        kam = kam - 360.0 if kam > 180.0 else kam
        d = neig - kam
        print(f"{TAG} Neigung {label}: Bogen {neig:.1f}°, Kamera {kam:.1f}°, Abweichung {d:+.1f}°, Zustand {zustand()}")
        st.setdefault("neig", []).append((label, round(d, 1)))
        if abs(d) > 5.0:
            err(f"Neigung {label}: Bogen {neig:.1f}° gegen Kamera {kam:.1f}° ({d:+.1f}°)")
    return fn


if PART == "neigung":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 10)), (6.5, equip("Weapon_Bow")), (8.0, rechts(False))]
    t = 8.6
    for g in (-20, 0, 20):
        STEPS += [(t, kamera_neigung(g)), (t + 0.8, neigung_mess(f"zielen {g:+d}", g)), (t + 0.85, lambda g=g: bild(f"Neigung_{g:+d}_zielen")())]
        t += 1.2
    STEPS += [(t, links(False))]
    t += 1.3
    for g in (-20, 0, 20):
        STEPS += [(t, kamera_neigung(g)), (t + 0.8, neigung_mess(f"gespannt {g:+d}", g)), (t + 0.85, lambda g=g: bild(f"Neigung_{g:+d}_gespannt")())]
        t += 1.2
    STEPS += [(t, links(True)), (t + 0.2, rechts(True)), (t + 0.5, None)]


if PART == "pfeil_lage":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Ash_Bow_Hunter")), (8.5, rechts(False)), (9.3, links(False)),
             (10.8, pfeil_lage), (11.0, links(True)), (11.4, rechts(True)), (11.8, None)]


# S7even 19.10.: „nur zielen sieht aus, als hätte er die Sehne schon durchgezogen, ohne Pfeil – die Hand soll beim Zielen weiter vorn sein,
# zurück erst mit Pfeil beim Spannen“ und „der Pfeil passt im gespannten Zustand nicht genau zu den Bögen“. Je Bogen: zielen -> Finger-Sockel
# AshString_R an der Ruhelage der Sehne (StringRest); voll gespannt -> Hände wieder weit auseinander, Pfeil-Kerbe an AshString_R, Pfeil-Achse
# durch den Griff (Nullpunkt des Bogens im Hand-Sockel)
def sh_bogen_teile():
    p = pawn()
    it = p.get_editor_property("UsableItemActor")
    sk = next((c for c in (it.get_components_by_class(unreal.SkeletalMeshComponent) if it else []) if c.get_name() == "AshBogenSK"), None)
    pf = next((c for c in (it.get_components_by_class(unreal.StaticMeshComponent) if it else []) if c.get_name() == "Arrow"), None)
    return p.get_editor_property("mesh"), it, sk, pf


def sh_zielen(name):
    def fn():
        m, it, sk, _ = sh_bogen_teile()
        if not sk:
            err(f"{name}: kein AshBogenSK in der Hand ({it.get_name() if it else None})")
            return
        d = (m.get_socket_location("AshString_R") - sk.get_socket_location("StringRest")).length()
        h = (m.get_socket_location("hand_r") - m.get_socket_location("hand_l")).length()
        print(f"{TAG} Sehnenhand {name} zielen: Finger–Ruhelage {d:.1f} cm, Hände {h:.0f} cm, Zustand {zustand()}")
        if d > 3.0:
            err(f"{name} zielen: Finger {d:.1f} cm von der Sehne (soll < 3)")
    return fn


def sh_gespannt(name):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        h = (m.get_socket_location("hand_r") - m.get_socket_location("hand_l")).length()
        if not pf or not pf.is_visible() or not pf.get_editor_property("static_mesh"):
            err(f"{name} gespannt: kein sichtbarer Pfeil")
            return
        b = pf.get_editor_property("static_mesh").get_bounding_box()
        xf = pf.get_world_transform()
        a, e = xf.transform_location(unreal.Vector(b.min.x, 0.0, 0.0)), xf.transform_location(unreal.Vector(b.max.x, 0.0, 0.0))
        fing = m.get_socket_location("AshString_R")
        kerbe, spitze = (a, e) if (a - fing).length() < (e - fing).length() else (e, a)
        griff = it.get_actor_location()
        achse = (spitze - kerbe).normal()
        v = griff - kerbe
        seit = (v - achse * v.dot(achse)).length()
        dk = (kerbe - fing).length()
        ruhe, voll = sk.get_socket_location("StringRest"), sk.get_socket_location("StringFull")
        lin = (ruhe - griff).normal()
        anteil = (fing - ruhe).dot(lin) / max((voll - ruhe).length(), 1.0)
        fv = fing - griff
        fseit = (fv - lin * fv.dot(lin)).length()
        print(f"{TAG} Pfeil {name} gespannt: Kerbe–Finger {dk:.1f} cm, Achse–Griff {seit:.1f} cm, Hände {h:.0f} cm, Finger auf der Zuglinie bei "
              f"{anteil:.3f} des Zugwegs, seitlich {fseit:.1f} cm, Zustand {zustand()}")
        if dk > 3.0:
            err(f"{name} gespannt: Pfeil-Kerbe {dk:.1f} cm neben den Fingern (soll < 3)")
        if seit > 2.0:
            err(f"{name} gespannt: Pfeil-Achse {seit:.1f} cm am Griff vorbei (soll < 2)")
        if h < 60.0:
            err(f"{name} gespannt: Hände nur {h:.0f} cm auseinander – Hand nicht zurückgezogen")
    return fn


# S7even 19.10. mittags: „beim Ziehen wird der Pfeil irgendwie krumm, komplett gespannt passt er wieder“ – während des Spannens: Finger auf der
# Zuglinie (Griff -> Ruhelage der Sehne), Pfeil entlang der Linie
def sh_ziehen(name):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        if not sk:
            return
        griff, ruhe, fing = it.get_actor_location(), sk.get_socket_location("StringRest"), m.get_socket_location("AshString_R")
        linie = (ruhe - griff).normal()
        v = fing - griff
        seit = (v - linie * v.dot(linie)).length()
        winkel = None
        if pf and pf.is_visible() and pf.get_editor_property("static_mesh"):
            xf = pf.get_world_transform()
            achse = (xf.transform_location(unreal.Vector(1.0, 0.0, 0.0)) - xf.transform_location(unreal.Vector(0.0, 0.0, 0.0))).normal()
            winkel = math.degrees(math.acos(max(-1.0, min(1.0, abs(achse.dot(linie))))))
        st.setdefault("sh_zug", []).append((name, round(zustand()[1] or 0.0, 2), round(seit, 1), None if winkel is None else round(winkel, 1)))
    return fn


def sh_ziehen_soll(name):
    def fn():
        pr = [x for x in st.get("sh_zug", []) if x[0] == name]
        print(f"{TAG} Ziehen {name}: (Spann-Anteil, Finger seitlich der Zuglinie cm, Pfeil-Winkel zur Linie °) {[x[1:] for x in pr]}")
        if not pr:
            err(f"{name} ziehen: keine Proben")
        for _, s, seit, w in pr:
            if seit > 2.0 or (w is not None and w > 2.0):
                err(f"{name} ziehen bei Spann-Anteil {s}: Finger {seit} cm neben der Zuglinie, Pfeil {w}° schräg (soll < 2)")
                break
    return fn


# Messung 19.10.: wo liegt der Anker der Zughand gespannt zur Zuglinie des Bogens (Anteil des Zugwegs, seitlich)? Ergebnis: mit Ellbogen-Beugung
# 0,863 / 21,2 cm, ohne Beugung 1,000 / 0,0 cm, mit Ausgleich am Handgelenk (add_bogen.mjs ellbogen_gegen) 0,927 / 8,5 cm -> SehneVoll 0,927.
# Für die Messung SehneHand in AC_AshBogen vorher auf 0 setzen (sonst hält der Sehnen-Griff die Finger auf der Linie)
if PART == "zuglinie_spiel":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 10)), (6.4, lambda: kamera_gier(0.0)()), (6.5, equip("Ash_Bow_Hunter")),
             (9.3, rechts(False)), (10.3, links(False)), (12.0, sh_gespannt("Anker")), (13.0, rechts(True)), (13.1, links(True)), (13.5, None)]


# Probebild 19.10. (S7even: „richtige Richtung, aber noch weit weg von gut“): echte Archer-Haltung „Hand an der Sehne“ aus Shoot_2_Aim_02
# (0,92 s, nach dem Schuss neu angelegt) und das echte Durchziehen (1,1 s) – fast angehalten im Oberkörper-Kanal, Sehnen-Griff wie im Spiel
def probe_pose(zeit, name):
    def fn():
        anim().play_slot_animation_as_dynamic_montage(unreal.load_asset(ARCHER + "A_Ash_BowMove_IP_Shoot_2_Aim_02"), "UpperBody", 0.2, 0.2, 0.0001, 1, -1.0, zeit)
        st["pp"] = name
    return fn


if PART == "bereit_bild":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Ash_Bow_Hunter")), (7.8, kamera_gier(90.0)), (8.6, rechts(False)),
             (9.6, probe_pose(0.92, "bereit")), (10.4, lambda: bild("Probe_bereit")()), (10.6, probe_pose(1.12, "mitte")), (11.4, lambda: bild("Probe_mitte")()),
             (11.6, rechts(True)), (12.0, None)]


# Sichtung 19.10. (S7even: „schau dir die Sparrow-Animationen aus dem ArcherySystem an und zeig mir Probebilder“): Original-Bewegung auf dem
# UE4-Mannequin des Pakets (keine neuen Dateien, nur im Spiel erzeugt), Spielfigur ausgeblendet, Seiten- und Rückansicht.
# Bilder Ash/Saved/BogenRig/Bild_Sparrow_<Nr>_<Name>_<seite|hinten>.png
SP = "/Game/Vendor/ArcherySystem/Assets/Characters/Animations/Retargetted/"
SP_POSEN = [("1_zielen", "AimingCustom", 0.0), ("2_ziehen", "Primary_Fire_Slow_Altered", 0.12), ("3_gespannt", "Primary_Fire_Slow_Altered", 0.26),
            ("4_tief_halb", "RMB_Drawback", 1.2), ("5_tief_voll", "RMB_Loop", 0.0), ("6_schuss", "Fire_Arrow", 0.21), ("7_nachgreifen", "Fire_Arrow", 0.52),
            ("8_stand", "idle", 2.0)]


def sp_puppe():
    # Python kann im Spiel weder Akteure noch Bauteile erzeugen -> nur in diesem Spiel-Lauf: Körpermodell der Spielfigur gegen das Mannequin
    # tauschen (Einzel-Animation statt ABP), alle anderen Teile (Kopf, Kleidung, Köcher …) ausblenden
    p = pawn()
    m = p.get_editor_property("mesh")
    for k in p.get_components_by_class(unreal.PrimitiveComponent):
        if k != m:
            k.set_visibility(False, False)
    m.set_skinned_asset_and_update(unreal.load_asset("/Game/Vendor/ArcherySystem/Assets/Characters/Mesh/SK_Mannequin"))
    m.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    st["sp"], st["sp_rot"] = m, m.get_relative_transform().rotation.rotator()


def sp_pose(anim, zeit, ansicht):
    # Puppe schaut nach +X (Schussrichtung); Kamera nah auf Brusthöhe: rechts daneben (Zughand-Seite) oder schräg von vorn rechts
    def fn():
        m = st["sp"]
        m.set_world_rotation(unreal.Rotator(0.0, 0.0, -90.0), False, True)   # Mannequin schaut im Modell nach +Y
        # im Spiel wechselt override_animation_data die Animation nur beim ersten Mal (Messung 19.10.: Hände blieben 27 cm) -> abspielen, Zeit, anhalten
        m.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        m.play_animation(unreal.load_asset(SP + anim), False)
        m.set_position(zeit, False)
        m.set_play_rate(0.0)
        st["sp_mess"] = (anim, zeit)
        brust = m.get_world_location() + unreal.Vector(0, 0, 130.0)   # Bauteil sitzt an den Füßen
        ort = brust + (unreal.Vector(0.0, 280.0, 10.0) if ansicht == "seite" else unreal.Vector(200.0, 200.0, 20.0))
        cam = pawn().get_component_by_class(unreal.CameraComponent)
        cam.set_world_location_and_rotation(ort, unreal.MathLibrary.find_look_at_rotation(ort, brust), False, True)
    return fn


def sp_hand_mess():
    m = st["sp"]
    print(f"{TAG} Sparrow {st['sp_mess']}: Hände {(m.get_socket_location('hand_r') - m.get_socket_location('hand_l')).length():.0f} cm")


if PART == "sparrow_bild":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.4, kamera_gier(0.0)), (6.8, sp_puppe)]
    t = 7.4
    for name, anim, zeit in SP_POSEN:
        for ansicht in ("seite", "vorn"):
            STEPS += [(t, sp_pose(anim, zeit, ansicht)), (t + 0.5, sp_hand_mess), (t + 0.6, lambda n=name, a=ansicht: bild(f"Sparrow_{n}_{a}")())]
            t += 1.0
    STEPS += [(t + 0.5, None)]


if PART == "sehne_hand":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 10)), (6.4, lambda: kamera_gier(0.0)())]
    for i, b in enumerate(BOGEN_REIHEN):
        t = 6.5 + 7.0 * i
        STEPS += [(t, equip(b)), (t + 2.8, rechts(False)), (t + 3.9, sh_zielen(b)), (t + 4.0, links(False))] + \
                 [(t + 4.1 + k * 0.1, sh_ziehen(b)) for k in range(9)] + \
                 [(t + 5.05, sh_ziehen_soll(b)), (t + 5.6, sh_gespannt(b)), (t + 5.8, rechts(True)), (t + 5.9, links(True))]
    STEPS += [(6.5 + 7.0 * len(BOGEN_REIHEN), None)]


if PART == "wegstecken_haltung":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (9.0, haltung_soll("gezogen", 4)), (9.2, gleiche_taste),
             (12.5, haltung_soll("weggesteckt", 0)), (12.8, None)]


if PART == "schuss_diag":   # Messhilfe 18.10.: wo startet der Pfeil, woran steckt er (kern: 0,05 s nach dem Schuss kein Pfeil mehr im Flug)
    def lage(label):
        def fn():
            p = pawn()
            pl = p.get_actor_location()
            it = p.get_editor_property("UsableItemActor")
            arrow = [c for c in it.get_components_by_class(unreal.SceneComponent) if c.get_name() == "Arrow"] if it else []
            cam = p.get_component_by_class(unreal.CameraComponent)
            rel = lambda v: [round(x) for x in unreal.MathLibrary.less_less(unreal.MathLibrary.inverse_transform_location(p.get_actor_transform(), v), unreal.Rotator()).to_tuple()] if False else [round(c) for c in (unreal.MathLibrary.inverse_transform_location(p.get_actor_transform(), v)).to_tuple()]
            print(f"{TAG} Schuss-Lage {label}: Pfeil-Bauteil {rel(arrow[0].get_world_location()) if arrow else None}, Kamera {rel(cam.get_world_location())}, "
                  f"Hand r {rel(p.get_editor_property('mesh').get_socket_location('hand_r'))}, Hand l {rel(p.get_editor_property('mesh').get_socket_location('hand_l'))}")
            for cls_p in (PFEIL, "/Game/Ash/Items/Arrow/BP_AshPfeilSteckt"):
                cls = unreal.load_asset(cls_p)
                for x in unreal.GameplayStatics.get_all_actors_of_class(world(), cls.generated_class()):
                    par = x.get_attach_parent_actor()
                    print(f"{TAG} Schuss-Lage {label}: {x.get_class().get_name()} bei {rel(x.get_actor_location())}, steckt an {par.get_name() if par else None}")
        return fn
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (9.0, rechts(False)), (9.8, links(False)),
             (11.4, lage("gespannt")), (11.5, links(True)), (11.51, lage("+0,01")), (11.6, lage("+0,1")), (12.0, rechts(True)), (12.3, None)]


if PART == "as_diag":   # Messhilfe 18.10.: geduckter Rückwärts-Stopp Bild für Bild; fällt die Figur nach dem Hochsetzen, dreht sie in der Luft?
    def spur(label):
        def fn():
            p = pawn()
            bk = [c for c in p.get_components_by_class(unreal.ActorComponent) if "AshBogen" in c.get_class().get_name()][0]
            am = bk.get_editor_property("AsMontage")
            print(f"{TAG} Spur {label}: Montage {montage_anim()}, AsLaeuft {bk.get_editor_property('AsLaeuft')}, AsMontage {am.get_name() if am else None}, "
                  f"Tempo {(p.get_velocity() * unreal.Vector(1, 1, 0)).length():.0f}, fällt {p.get_editor_property('character_movement').is_falling()}, Zustand {zustand()}")
        return fn

    def hoch():
        p = pawn()
        p.set_actor_location(p.get_actor_location() + unreal.Vector(0, 0, 120.0), False, True)
        p.launch_character(unreal.MathLibrary.get_forward_vector(p.get_actor_rotation()) * 50.0, True, True)

    def rueck_bereit():
        p = pawn()
        p.set_actor_location(st["start"], False, True)
        r = unreal.Rotator(roll=0.0, pitch=0.0, yaw=st["frei_yaw"] - 180.0)
        p.get_controller().set_control_rotation(r)
        p.set_actor_rotation(r, True)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, lambda: kamera_um(0.0)()), (6.5, equip("Weapon_Bow")), (8.0, frei_seitlich), (8.2, rueck_bereit),
             (8.3, lambda: pawn().crouch(False)), (8.7, lambda: st.update(zug=180)), (9.7, lambda: st.pop("zug", None))] + \
            [(9.68 + i / 30.0, spur(f"Stopp {i}")) for i in range(14)] + [(10.8, lambda: pawn().un_crouch(False)),
             (11.5, hoch), (11.55, lambda: kamera_um(90.0)())] + [(11.51 + i / 30.0, spur(f"Luft {i}")) for i in range(30)] + [(12.6, None)]
    STEPS.sort(key=lambda x: x[0])


if PART == "as_diag2":   # Messhilfe 18.10.: geduckte Rückwärts-Stopp-Zeilen direkt abspielen (laufen sie durch?)
    def zeile_spielen(name):
        def fn():
            p = pawn()
            bk = [c for c in p.get_components_by_class(unreal.ActorComponent) if "AshBogen" in c.get_class().get_name()][0]
            dt = unreal.load_asset("/Game/Ash/Characters/Animations/DT_AshAnimations_Player")
            bk.call_method("BgSpielen", (unreal.DataTableRowHandle(data_table=dt, row_name=name),))
            st["dr"] = []
            print(f"{TAG} Zeile {name} gestartet")
        return fn

    def zeile_soll(name):
        def fn():
            print(f"{TAG} Zeile {name}: Montagen {st.pop('dr', [])}")
        return fn
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, lambda: kamera_um(0.0)()), (6.5, equip("Weapon_Bow")), (8.0, lambda: pawn().crouch(False))]
    t = 9.0
    for n in ("Ash_Bogen_Archer_Stopp_Crouch_Bwd_Stop_LU", "Ash_Bogen_Archer_Stopp_Crouch_Bwd_Stop_RU", "Ash_Bogen_Archer_Stopp_Run_Right_Stop_LU"):
        STEPS += [(t, zeile_spielen(n))] + [(t + 0.02 + i / 30.0, dr_probe) for i in range(30)] + [(t + 1.05, zeile_soll(n))]
        t += 1.5
    STEPS += [(t, None)]
    STEPS.sort(key=lambda x: x[0])


if PART == "befund_diag":   # Messhilfe 18.10. morgens (S7even): rechter Arm beim Zielen, Linksklick ohne Zielen zielt kurz
    def werte(label):
        def fn():
            p = pawn()
            ai = anim()
            w = {}
            for k in ("AshIKAlpha", "AshLinksAlpha", "AshEllbogenAlpha", "AshBlickAlpha", "AshBogenZiel", "AshBogenYaw", "AshBogenPitch"):
                try:
                    v = ai.get_editor_property(k)
                    w[k] = round(v, 2) if isinstance(v, float) else v
                except Exception:
                    w[k] = "?"
            m = p.get_editor_property("mesh")
            sh, el, ha = (m.get_socket_location(b) for b in ("upperarm_r", "lowerarm_r", "hand_r"))
            print(f"{TAG} Befund {label}: {w}, ShouldAiming {p.get_editor_property('ShouldAiming')}, Zustand {zustand()}, Montage {montage_anim()}, "
                  f"Oberarm {round((el - sh).length())} Unterarm {round((ha - el).length())}")
        return fn

    def hinten_rechts():
        # wie S7evens Bild: Kamera hinter der rechten Schulter
        p = pawn()
        rot = p.get_actor_rotation()
        ziel = p.get_editor_property("mesh").get_socket_location("upperarm_r")
        ort = ziel - unreal.MathLibrary.get_forward_vector(rot) * 110.0 + unreal.MathLibrary.get_right_vector(rot) * 45.0 + unreal.Vector(0, 0, 15)
        cam = p.get_component_by_class(unreal.CameraComponent)
        cam.set_world_location_and_rotation(ort, unreal.MathLibrary.find_look_at_rotation(ort, ziel + unreal.MathLibrary.get_forward_vector(rot) * 60.0), False, True)
        cam.set_field_of_view(60.0)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, lambda: kamera_um(0.0)()), (6.4, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")),
             (9.0, rechts(False)), (10.0, werte("Zielen")), (10.1, kamera_halten), (10.2, hinten_rechts), (10.5, lambda: bild("Befund_Arm_zielen")()),
             (10.6, links(False)), (12.0, werte("gespannt")), (12.05, hinten_rechts), (12.3, lambda: bild("Befund_Arm_gespannt")()), (12.5, links(True)),
             (13.0, rechts(True)), (14.5, werte("gesenkt vor Klick")), (14.6, links(False)), (14.65, links(True))] + \
            [(14.6 + i / 30.0, werte(f"Klick +{i}")) for i in range(1, 24)] + [(15.6, None)]
    STEPS.sort(key=lambda x: x[0])


if PART == "crziel_diag":   # Messhilfe 18.10.: geduckt zielend seitwärts (167 cm/s) – Rutschen 466 %?
    def m_probe():
        m = montage_anim()
        st.setdefault("cm", [])
        if m and (not st["cm"] or st["cm"][-1] != m):
            st["cm"].append(m)
    # erst losgehen (zug setzt die Figur in Stehhöhe zurück), dann ducken und zielen – sonst fällt sie kurz und das Ducken endet
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, lambda: kamera_um(0.0)()), (6.5, equip("Weapon_Bow")), (8.0, frei_seitlich), (9.6, zug(90)),
             (9.65, lambda: pawn().crouch(False)), (9.7, rechts(False))] + \
            [(10.4 + k / 30.0, probe) for k in range(24)] + [(10.41 + k / 30.0, fuss_koerper_probe) for k in range(24)] + [(9.62 + k / 30.0, m_probe) for k in range(50)] + \
            [(11.25, fuss_koerper_soll("geduckt zielend")), (11.3, zug(None)), (11.35, auswerten("geduckt zielend seitwärts")),
             (11.4, lambda: print(f"{TAG} Montagen {st.get('cm')}")), (11.6, rechts(True)), (11.8, lambda: pawn().un_crouch(False)), (12.2, None)]
    STEPS.sort(key=lambda x: x[0])


if PART == "archer_seite_slot":   # Messhilfe 18.10.: Run_Right_RF als Montage im DefaultSlot (durch die ganze ABP-Kette), dabei seitwärts laufen
    FC = unreal.get_default_object(NORMAL)
    T_ST = list(FC.get_editor_property("AshBogenTempoSt"))

    def slot_an():
        anim().play_slot_animation_as_dynamic_montage(unreal.load_asset(ARCHER + "A_Ash_BowMove_IP_Run_Right_RF"), "DefaultSlot", 0.1, 0.1, 1.0, 20)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.0, frei_seitlich), (8.2, slot_an), (8.3, zug(90))] +             [(8.7 + k / 30.0, probe) for k in range(36)] + [(8.71 + k / 30.0, fuss_koerper_probe) for k in range(36)] + [(9.95, fuss_koerper_soll("Slot")),
             (10.0, zug(None)), (10.3, None)]


if PART == "archer_bs_direkt":   # Messhilfe 18.10.: Mischraum BS_Ash_BowMove_Stand direkt auf der Figur (am ABP vorbei) bei (90°, Lauftempo)
    FC = unreal.get_default_object(NORMAL)
    T_ST = list(FC.get_editor_property("AshBogenTempoSt"))

    def bs_an():
        m = pawn().get_editor_property("mesh")
        m.play_animation(unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/BS_Ash_BowMove_Stand"), True)
        m.get_anim_instance().set_blend_space_position(unreal.Vector(90.0, T_ST[2], 0.0))
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.0, frei_seitlich), (8.2, bs_an), (8.3, zug(90))] +             [(8.7 + k / 30.0, probe) for k in range(36)] + [(8.71 + k / 30.0, fuss_koerper_probe) for k in range(36)] + [(9.95, fuss_koerper_soll("Mischraum direkt")),
             (10.0, zug(None)), (10.3, None)]




# ---- Übergänge (frischer Prüfer 18.10., S7even „Übergänge unsauber – irgendwie alles“): jedes Bild Knochenlagen im Mesh-Komponentenraum;
# Pose-Sprung = Bild-Tempo eines Knochens > UE_MIN und > UE_FAKTOR x Median der Nachbarbilder (± UE_FENSTER). Zeit = Spielzeit der PIE-Welt
# (die Animation läuft mit ihr). Kapsel: Beschleunigung aus GetVelocity, Gier-Tempo. Abschnitte mit ue_an(label) … ue_aus / nächstes ue_an.
UE_KNOCHEN = ("hand_l", "hand_r", "head", "foot_l", "foot_r", "pelvis")
UE_MIN, UE_FAKTOR, UE_FENSTER = 150.0, 3.0, 8
UE_GIER_MAX = 900.0   # °/s; Bogen-Drehtempo 540


def ue_an(label):
    def fn():
        st["ue_lauf"] = label
        st.setdefault("ue", {})[label] = []
    return fn


def ue_aus():
    st.pop("ue_lauf", None)


def ue_montage():
    ai = anim()
    m = ai.get_current_active_montage()
    return f"{(montage_anim() or m.get_name()).replace('_MH', '')}@{ai.montage_get_position(m):.2f}" if m else "-"


def ue_probe():
    # aus tick(), jedes Bild (Slate nach dem Welt-Bild); doppelte Aufrufe ohne neue Spielzeit fallen weg
    proben = st["ue"][st["ue_lauf"]]
    t = unreal.GameplayStatics.get_time_seconds(world())
    if proben and t - proben[-1][0] < 1e-4:
        return
    p = pawn()
    m = p.get_editor_property("mesh")
    rs = unreal.RelativeTransformSpace.RTS_COMPONENT
    proben.append((t, [m.get_socket_transform(b, rs).translation for b in UE_KNOCHEN], ue_montage(), p.get_velocity(), p.get_actor_rotation().yaw))
    if PART == "uebergaenge_diag" and not st["ue_lauf"].startswith("+"):
        ue_diag_zeile(proben)


def ue_diag_zeile(proben):
    # Messhilfe: je Bild Montage, Gewichte der Kanäle, ABP-Werte, Weg von hand_r/head seit dem letzten Bild
    ai = anim()
    m = ai.get_current_active_montage()
    if m and m.get_name() != st.get("ue_m"):
        st["ue_m"] = m.get_name()
        bi = m.get_editor_property("blend_in")
        try:
            mode = str(m.get_editor_property("blend_mode_in"))
        except Exception:
            mode = "?"
        print(f"{TAG} Diag neue Montage {montage_anim()}: BlendIn {bi.get_editor_property('blend_time'):.2f} {bi.get_editor_property('blend_option')}, Modus {mode}")
    w = {}
    for s in ("StateSlot", "UpperBody", "DefaultSlot"):
        w[s[:5] + "A"] = ai.is_slot_active(s)
    if "ue_jess" not in st:
        st["ue_jess"] = next((x for x in unreal.ObjectIterator(unreal.AnimInstance) if x.get_class().get_name() == "ABP_AshJessSchicht_C" and x.get_outer() == ai.get_outer()), None)
    for ins, ks in ((ai, ("AshBogenZiel", "AshEllbogenAlpha", "AshIKAlpha", "AshLinksAlpha", "AshIsCrouching", "AshBogen", "AshBogenPitch", "AshBogenYaw")),
                    (st["ue_jess"], ("FPAlpha", "AshPaketDirekt", "AshUseStanceLayer", "AshHasItem", "MeshSpaceBlending", "IsCrouching", "AshHaltung"))):
        for k in ks:
            try:
                v = ins.get_editor_property(k)
                w[k[3:] if k.startswith("Ash") else k] = round(v, 2) if isinstance(v, float) else v
            except Exception:
                pass
    me = pawn().get_editor_property("mesh")
    hr = me.get_socket_transform("hand_r", unreal.RelativeTransformSpace.RTS_COMPONENT).translation
    w["hr"] = [round(hr.x), round(hr.y), round(hr.z)]
    hd = me.get_socket_transform("head", unreal.RelativeTransformSpace.RTS_COMPONENT).translation
    w["kopf"] = [round(hd.x), round(hd.y), round(hd.z)]
    w["meshZ"] = round(me.get_editor_property("relative_location").z, 1)
    hl = me.get_socket_transform("hand_l", unreal.RelativeTransformSpace.RTS_COMPONENT).translation
    w["hl"] = [round(hl.x), round(hl.y), round(hl.z)]
    d = [round((proben[-1][1][k] - proben[-2][1][k]).length(), 1) if len(proben) > 1 else 0.0 for k in (1, 2)]
    print(f"{TAG} Diag {st['ue_lauf']} {proben[-1][0] - proben[0][0]:.3f}: {proben[-1][2]} hand_r/head +{d} {w}")


def ue_werten(label, proben):
    import statistics
    n = len(proben)
    if n < 12:
        err(f"Übergang {label}: nur {n} Bilder gemessen")
        return f"{label} | keine Messung | ?"
    ts = [x[0] for x in proben]
    dts = [max(ts[i] - ts[i - 1], 1e-4) for i in range(1, n)]
    fps = 1.0 / statistics.median(dts)
    funde = []
    for k, b in enumerate(UE_KNOCHEN):
        v = [None] + [(proben[i][1][k] - proben[i - 1][1][k]).length() / dts[i - 1] for i in range(1, n)]
        for i in range(1, n):
            med = statistics.median([v[j] for j in range(max(1, i - UE_FENSTER), min(n, i + UE_FENSTER + 1)) if j != i])
            if v[i] > UE_MIN and v[i] > UE_FAKTOR * max(med, 20.0):
                funde.append(((v[i] - med) * dts[i - 1], b, i, v[i], med))
    funde.sort(reverse=True)
    # Kapsel: Beschleunigung (Bild zu Bild) und Gier-Tempo
    acc = [((proben[i][3] - proben[i - 1][3]) * unreal.Vector(1, 1, 0)).length() / dts[i - 1] for i in range(1, n)]
    gier = [abs((proben[i][4] - proben[i - 1][4] + 180.0) % 360.0 - 180.0) / dts[i - 1] for i in range(1, n)]
    ia, ig = max(range(n - 1), key=lambda i: acc[i]), max(range(n - 1), key=lambda i: gier[i])
    kapsel_ruck = acc[ia] > st["ue_acc_max"]
    gier_ruck = gier[ig] > UE_GIER_MAX
    sauber = not funde and not kapsel_ruck and not gier_ruck
    zt = lambda i: f"{ts[i] - ts[0]:.2f}s"
    if funde:
        cm, b, i, vv, med = funde[0]
        groesst = f"{b} {vv:.0f} cm/s (Umgebung {med:.0f}) = +{cm:.1f} cm in 1 Bild bei {zt(i)}, {proben[i - 1][2]} -> {proben[i][2]}"
    else:
        groesst = "kein Pose-Sprung"
    print(f"{TAG} Übergang {label}: {groesst}; Sprünge {len(funde)}; Kapsel max {acc[ia]:.0f} cm/s² bei {zt(ia + 1)} ({proben[ia][2]} -> {proben[ia + 1][2]}); "
          f"Gier max {gier[ig]:.0f}°/s bei {zt(ig + 1)}; {fps:.0f} Bilder/s ({n} Bilder)")
    for cm, b, i, vv, med in funde[1:4]:
        print(f"{TAG}   weiter {label}: {b} {vv:.0f} (Umg. {med:.0f}) +{cm:.1f} cm bei {zt(i)}, {proben[i - 1][2]} -> {proben[i][2]}")
    if not sauber:
        err(f"Übergang {label} unsauber: {groesst}" + (f"; Kapsel-Ruck {acc[ia]:.0f} cm/s²" if kapsel_ruck else "") + (f"; Gier {gier[ig]:.0f}°/s" if gier_ruck else ""))
    kurz = f"{funde[0][1]} +{funde[0][0]:.1f} cm ({funde[0][3]:.0f} gg. {funde[0][4]:.0f} cm/s)" if funde else "–"
    if kapsel_ruck:
        kurz += f", Kapsel {acc[ia]:.0f} cm/s²"
    if gier_ruck:
        kurz += f", Gier {gier[ig]:.0f}°/s"
    return f"{label} | {kurz} | {'ja' if sauber else 'nein'} ({fps:.0f} B/s)"


def ue_tabelle():
    st.pop("ue_lauf", None)
    cm = pawn().get_editor_property("character_movement")
    a0, b0 = cm.get_editor_property("max_acceleration"), cm.get_editor_property("braking_deceleration_walking")
    st["ue_acc_max"] = max(4000.0, 2.5 * max(a0, b0))
    print(f"{TAG} Kapsel-Grenze {st['ue_acc_max']:.0f} cm/s² (MaxAcceleration {a0:.0f}, Bremsen {b0:.0f}), Pose-Sprung > {UE_MIN:.0f} cm/s und > {UE_FAKTOR:g}x Umgebung")
    zeilen = [ue_werten(lab, pr) for lab, pr in st.get("ue", {}).items()]
    print(f"{TAG} Tabelle {PART}: Übergang | größter Sprung | sauber")
    for z in zeilen:
        print(f"{TAG} | {z}")


def ue_bereit(g=0.0):
    # an den freien Startpunkt, Figur und Kamera so, dass Laufrichtung g (relativ zur Kamera) die freie ist; stehen
    def fn():
        st.pop("zug", None)
        p = pawn()
        p.set_actor_location(st["start"], False, True)
        r = unreal.Rotator(roll=0.0, pitch=0.0, yaw=st["frei_yaw"] - g)
        p.get_controller().set_control_rotation(r)
        p.set_actor_rotation(r, True)
    return fn


def ue_geh(g):
    return lambda: st.update(zug=g)


def ue_halt():
    st.pop("zug", None)


def ue_ausweichen(x, y):
    def fn():
        p = pawn()
        p.call_method("ChangeEnergy", (1000.0, False))
        p.get_component_by_class(unreal.load_asset(DODGE_C).generated_class()).call_method("AltDruck", (unreal.Vector2D(x, y),))
    return fn


def ue_platz(leer):
    # leerer Schnellleisten-Platz = Bogen wegstecken; Bogen-Platz = ziehen
    def fn():
        pc, man = pcm()
        inv, hb = behaelter()
        hr = [r for r, _, _ in slots(hb, 12)]
        i = next((k for k, r in enumerate(hr) if not r), None) if leer else hr.index("Weapon_Bow")
        if i is None:
            err("kein leerer Schnellleisten-Platz")
            return
        man.call_method("TryToSelectHotbarSlot_Server", (i,))
    return fn


UE_START = [(6.0, setup), (6.2, an_platz), (6.3, kamera_um(0.0)), (6.4, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (8.0, frei_seitlich)]

if PART == "uebergaenge_lauf":   # Losgehen/Anhalten vorn, seitlich, rückwärts; Sprint an/aus im Lauf
    STEPS = list(UE_START)
    t = 8.3
    for name, g in (("vorn", 0), ("seitlich rechts", 90), ("rückwärts", 180)):
        STEPS += [(t, ue_bereit(g)), (t + 0.8, ue_an(f"Losgehen {name}")), (t + 1.0, ue_geh(g)), (t + 2.2, ue_an(f"Anhalten {name}")), (t + 2.4, ue_halt), (t + 3.9, ue_aus)]
        t += 4.3
    STEPS += [(t, ue_bereit(0)), (t + 0.5, ue_geh(0)), (t + 1.0, ue_an("Sprint an (im Lauf)")), (t + 1.2, sprint(True)), (t + 2.0, ue_an("Sprint aus (im Lauf)")),
              (t + 2.2, sprint(False)), (t + 3.0, ue_halt), (t + 3.05, ue_aus), (t + 3.6, ue_tabelle), (t + 3.8, None)]

if PART == "uebergaenge_ziel":   # Zielen an/aus im Stand und im Lauf, Ducken/Aufstehen mit Bogen, Spannen -> Halten -> Schuss -> Absenken
    STEPS = UE_START + [(8.2, ue_bereit(0)),
             (9.0, ue_an("Zielen an (Stand)")), (9.2, rechts(False)), (10.2, ue_an("Zielen aus (Stand)")), (10.4, rechts(True)), (11.4, ue_aus),
             (11.8, ue_bereit(0)), (12.3, ue_geh(0)), (13.1, ue_an("Zielen an (Lauf)")), (13.3, rechts(False)), (14.2, ue_an("Zielen aus (Lauf)")), (14.4, rechts(True)),
             (15.3, ue_halt), (15.35, ue_aus),
             (15.8, ue_bereit(0)), (16.6, ue_an("Ducken (Stand)")), (16.8, lambda: pawn().crouch(False)), (18.0, ue_an("Aufstehen (Stand)")),
             (18.2, lambda: pawn().un_crouch(False)), (19.4, ue_aus),
             (19.8, rechts(False)), (20.6, ue_an("Spannen")), (20.8, links(False)), (21.3, ue_an("Spannen -> Halten")), (22.1, ue_aus),
             (22.8, ue_an("Schuss (voll)")), (23.0, links(True)), (24.0, ue_an("Absenken nach Schuss")), (24.2, rechts(True)), (25.2, ue_aus),
             (25.6, ue_tabelle), (25.8, None)]

if PART == "uebergaenge_kampf":   # Dreh-Schritte im Stand, Bogen-Schlag aus Stand/Lauf + Kombo, Ausweichen, Wegstecken/Ziehen
    STEPS = UE_START + [(8.2, ue_bereit(0)),
             (9.0, ue_an("Drehen 90° (Stand)")), (10.9, ue_an("Drehen 180° (Stand)")), (13.0, ue_aus),
             (13.4, ue_bereit(0)), (14.2, ue_an("Schlag B1 aus dem Stand")), (14.4, links(False)), (14.45, links(True)), (14.9, ue_an("Kombo B1 -> B2")),
             (15.0, links(False)), (15.05, links(True)), (15.9, ue_an("Kombo-Ende -> Stand")), (17.2, ue_aus),
             (17.6, ue_bereit(0)), (18.1, ue_geh(0)), (18.9, ue_an("Schlag aus dem Laufen")), (19.1, links(False)), (19.15, links(True)), (20.1, ue_halt), (20.8, ue_aus),
             (21.2, ue_bereit(0)), (22.0, ue_an("Ausweichen zurück (Stand)")), (22.2, ue_ausweichen(0.0, -1.0)), (23.6, ue_aus),
             (23.8, ue_bereit(0)), (24.6, ue_an("Ausweichen links (Stand)")), (24.8, ue_ausweichen(-1.0, 0.0)), (26.2, ue_aus),
             (26.4, ue_bereit(0)), (26.9, ue_geh(0)), (27.7, ue_an("Ausweichen vorn (Lauf)")), (27.9, ue_ausweichen(0.0, 1.0)), (29.0, ue_halt), (29.4, ue_aus),
             (29.8, ue_an("Wegstecken")), (30.0, ue_platz(True)), (32.0, ue_an("Ziehen")), (32.2, ue_platz(False)), (34.2, ue_aus),
             (34.6, ue_tabelle), (34.8, None)]
    # Kamera stetig drehen wie mit der Maus (180°/s bzw. 360°/s) – ein Sprung um 90° in einem Bild riss den Zielversatz mit (18.10.)
    def kam_merken():
        st["kam0"] = pawn().get_actor_rotation().yaw

    def kam_abs(grad):
        return lambda: pawn().get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=st["kam0"] + grad))
    STEPS += [(9.19, kam_merken)] + [(9.2 + k / 60.0, kam_abs(90.0 * k / 30)) for k in range(1, 31)] +              [(11.09, kam_merken)] + [(11.1 + k / 60.0, kam_abs(180.0 * k / 30)) for k in range(1, 31)]
    STEPS.sort(key=lambda x: x[0])

# Messhilfe: Bild für Bild um das Losgehen und Zielen an/aus (Kanäle aktiv, ABP-/Schicht-Werte, hand_r). Befund 18.10.: AshPaketDirekt der
# Jess-Schicht fällt im ersten Bild jeder Montage für ein Bild auf false (IsSlotActive hinkt ein Bild hinter MontageIsActive)
if PART == "uebergaenge_diag":
    STEPS = UE_START + [(11.5, ue_bereit(0)), (12.3, ue_an("Losgehen")), (12.5, ue_geh(0)), (12.8, ue_aus), (13.4, ue_halt),
             (15.0, ue_bereit(0)), (15.8, ue_an("Zielen an")), (16.0, rechts(False)), (16.3, ue_aus), (17.4, ue_an("Zielen aus")), (17.6, rechts(True)),
             (17.95, ue_aus), (18.6, ue_an("Ducken")), (18.8, lambda: pawn().crouch(False)), (19.2, ue_aus), (19.6, lambda: pawn().un_crouch(False)), (20.2, None)]


# Befund A des Prüfers 18.10.: im ersten Bild einer Montage schaltete die Jess-Schicht ein Bild lang auf ESRPGs Haltung
# (AshUseStanceLayer wahr, weil IsSlotActive ein Bild hinter Montage_IsActive hinkt) -> Hand zuckt. Mit Bogen darf das nie passieren.
def stance_probe():
    ai = anim()
    if "ue_jess" not in st:
        st["ue_jess"] = next((x for x in unreal.ObjectIterator(unreal.AnimInstance) if x.get_class().get_name() == "ABP_AshJessSchicht_C" and x.get_outer() == ai.get_outer()), None)
    j = st["ue_jess"]
    t = unreal.GameplayStatics.get_time_seconds(world())
    sp = st.setdefault("stance", [])
    if sp and t - sp[-1][0] < 1e-4:
        return
    sp.append((t, j.get_editor_property("AshUseStanceLayer"), ue_montage()))


def stance_pruefen():
    sp = st.get("stance", [])
    an = [(round(t - sp[0][0], 3), m) for t, w, m in sp if w]
    print(f"{TAG} Stance-Zucken: {len(sp)} Bilder, Schicht auf ESRPG-Haltung in {len(an)}: {an[:6]}")
    if len(sp) < 30:
        err(f"Stance-Zucken: nur {len(sp)} Bilder gemessen")
    if an:
        err(f"Stance-Zucken: Jess-Schicht {len(an)} Bilder auf ESRPG-Haltung beim Montage-Start ({an[:3]})")


if PART == "stance_zucken":   # Losgehen (Anlauf-Montage), Zielen an/aus, Dreh-Schritt – jedes Bild AshUseStanceLayer der Jess-Schicht
    STEPS = UE_START + [(8.2, ue_bereit(0)), (8.8, lambda: st.update(stance_an=True)), (9.0, ue_geh(0)), (10.0, ue_halt), (11.2, rechts(False)),
             (12.2, rechts(True)), (13.2, kamera_um(90.0)), (15.0, lambda: st.pop("stance_an", None)), (15.2, stance_pruefen), (15.4, None)]

# S7even 18.10. mittags (Prüfer-Befund F): Bogen-Schlag aus vollem Lauf stoppte die Figur schlagartig (Root Motion übernimmt, Kapsel
# 515 -> 0). Wie beim Faustkampf: im Laufen nur der Oberkörper schlägt (Zeile Faust_B*_Oben), die Beine laufen weiter
def lauf_probe():
    p = pawn()
    st.setdefault("ls", []).append(((p.get_velocity() * unreal.Vector(1, 1, 0)).length(), montage_anim() or "-"))


def lauf_soll():
    ls = st.get("ls", [])
    run = unreal.get_default_object(NORMAL).get_editor_property("RunSpeed")
    vmin = min((v for v, m in ls[3:]), default=0.0)
    mont = sorted({m for v, m in ls if m != "-"})
    print(f"{TAG} Schlag aus dem Lauf: Tempo min {vmin:.0f} (Lauf {run:.0f}), Montagen {mont}")
    if not any("Melee" in m or "Attack" in m for m in mont):   # Essential 19.10.: Bogen-Schläge heißen UE5_Attack_*
        err(f"Schlag aus dem Lauf: kein Bogen-Schlag ({mont})")
    if not any(m.endswith("_Oben_MH") or "_Oben" in m or m.endswith("_Upper") for m in mont):   # seit 20.10. heißen die Kopien _Upper
        err(f"Schlag aus dem Lauf: keine Oberkörper-Fassung ({mont})")
    if vmin < 0.6 * run:
        err(f"Schlag aus dem Lauf: Figur bremst auf {vmin:.0f} cm/s (soll >= {0.6 * run:.0f})")


if PART == "schlag_lauf":   # laufen, Linksklick ohne Zielen -> Oberkörper-Schlag, Tempo bleibt
    STEPS = UE_START + [(8.2, ue_bereit(0)), (8.6, ue_geh(0)), (9.6, lambda: st.update(ls=[])), (9.62, f_taste)] + \
            [(9.64 + i / 30.0, lauf_probe) for i in range(22)] + [(10.4, ue_halt), (10.45, lauf_soll), (11.0, None)]

# Messhilfe 18.10. (S7even: „der Arm sieht noch immer gebrochen aus“): Spielfigur in Zielhaltung, Spielersicht – normal, ohne Kleidung,
# (Ergebnis 18.10.: unter dem Hemd hat der MetaHuman keinen Rumpf – die Falte sitzt am Übergang Arm/Hemd-Armloch; Nachbearbeitung
# abschalten macht die Figur unsichtbar, darum nicht mehr drin)
def armtest_teile(was):
    def fn():
        p = pawn()
        haupt = p.get_editor_property("mesh")
        teile = [c for c in p.get_components_by_class(unreal.SkeletalMeshComponent) if c != haupt]
        print(f"{TAG} Armtest {was}: Teile {[c.get_name() + ':' + (c.get_skeletal_mesh_asset().get_name() if c.get_skeletal_mesh_asset() else '-') for c in teile]}")
        if was == "ohne_kleidung":
            for c in teile:
                if "Outfit" in c.get_name() or "Torso" in c.get_name() or "Cloth" in c.get_name() or (c.get_skeletal_mesh_asset() and "Outfit" in c.get_skeletal_mesh_asset().get_name()):
                    c.set_visibility(False, True)
    return fn


if PART == "arm_vergleich":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (7.8, kamera_gier(90.0)), (8.6, rechts(False)),
             (9.6, armtest_teile("normal")), (9.7, lambda: bild("Armtest_normal")()), (10.0, armtest_teile("ohne_kleidung")), (10.3, lambda: bild("Armtest_ohne_kleidung")()),
             (10.6, rechts(True)), (11.0, None)]

# S7even 18.10. nachmittags: „wenn man lange zeit aimt und die maus nicht bewegt und sie dann wieder bewegen will dreht sich die kamera
# nicht, nur der spieler“ – lange zielen, dann Maus-Eingabe (AddYawInput wie die Maus) und messen: Steuerdrehung, Kamera, Figur
def kl_maus(an):
    return lambda: st.update(kl_maus=an)


def kl_probe(label):
    def fn():
        p = pawn()
        pc = p.get_controller()
        if st.get("kl_maus"):
            pc.add_yaw_input(1.5)   # wie eine gleichmäßige Mausbewegung nach rechts
        cam = p.get_component_by_class(unreal.CameraComponent)
        st.setdefault("kl", {}).setdefault(label, []).append((pc.get_control_rotation().yaw, cam.get_world_rotation().yaw, p.get_actor_rotation().yaw,
                                                              unreal.GameplayStatics.get_global_time_dilation(world())))
    return fn


def kl_soll(label):
    def fn():
        pr = st.get("kl", {}).get(label, [])
        if len(pr) < 10:
            err(f"Kamera lang {label}: zu wenig Proben")
            return
        w = lambda a, b: (b - a + 540.0) % 360.0 - 180.0
        dc, dk, df = (w(pr[0][i], pr[-1][i]) for i in range(3))
        print(f"{TAG} Kamera lang {label}: Steuerung {dc:.0f}°, Kamera {dk:.0f}°, Figur {df:.0f}°, Zeitlupe {min(x[3] for x in pr):.2f}..{max(x[3] for x in pr):.2f}")
        if abs(dc) < 20.0:
            err(f"Kamera lang {label}: Maus dreht die Steuerung nicht ({dc:.0f}°)")
        elif abs(dk) < 0.6 * abs(dc):
            err(f"Kamera lang {label}: Kamera folgt nicht ({dk:.0f}° bei Steuerung {dc:.0f}°)")
    return fn


if PART == "kamera_lang":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (7.8, kamera_gier(90.0)),
             (8.0, rechts(False)), (20.0, kl_maus(True))] + [(20.0 + k / 30.0, kl_probe("nur zielen")) for k in range(30)] + \
            [(21.1, kl_maus(False)), (21.2, kl_soll("nur zielen")), (21.4, rechts(True)),
             (22.0, rechts(False)), (22.8, links(False)), (35.0, kl_maus(True))] + [(35.0 + k / 30.0, kl_probe("gespannt")) for k in range(30)] + \
            [(36.1, kl_maus(False)), (36.2, kl_soll("gespannt")), (36.4, links(True)), (36.8, rechts(True)), (37.2, None)]
    STEPS.sort(key=lambda x: x[0])

# S7even 19.10.: „wenn man mehr als 3 Sekunden aimt, reagiert die Maussteuerung eine Zeit nicht mehr“ – kamera_lang prüfte „gespannt“ erst
# nach dem Ablassen (ZitternEnde); hier Maus-Eingabe direkt nach dem vollen Spannen und 3 s danach (Zustand 4)
if PART == "maus_gespannt":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (7.8, kamera_gier(90.0)),
             (8.0, rechts(False)), (8.8, links(False)), (10.4, zustand_ist("voll gespannt", 4)), (10.5, kl_maus(True))] + \
            [(10.5 + k / 30.0, kl_probe("gespannt sofort")) for k in range(30)] + \
            [(11.6, kl_maus(False)), (11.7, kl_soll("gespannt sofort")), (13.0, zustand_ist("3 s gespannt", 4)), (13.0, kl_maus(True))] + \
            [(13.0 + k / 30.0, kl_probe("gespannt 3 s")) for k in range(30)] + \
            [(14.1, kl_maus(False)), (14.2, kl_soll("gespannt 3 s")), (14.4, links(True)), (14.8, rechts(True)), (15.2, None)]
    STEPS.sort(key=lambda x: x[0])

# S7even 18.10.: Vergleichsbilder Stellknopf Unterarm-Drall (bogen_setup.py DRALL_GRAD), zielend und gespannt, Spielersicht
def drall_setzen(grad, name):
    def fn():
        ai = pawn().get_editor_property("mesh").get_anim_instance()
        ai.set_editor_property("AshDrallArmRot", unreal.Rotator(roll=-grad, pitch=0.0, yaw=0.0))
        ai.set_editor_property("AshDrallHandRot", unreal.Rotator(roll=grad, pitch=0.0, yaw=0.0))
        st["db_name"] = name
    return fn


DRALL_BILDER = (0.0, 60.0, 100.0, 140.0)
# 19.10. (Block D, Unterarm-Drall in den Daten, bogen_drall.py): Bilder Zielen/Spannen von der Seite mit Namenszusatz (vorher/nachher)
ARM_BILD = next((x.split("=")[1] for x in sys.argv if x.startswith("--name=")), "jetzt")
if PART == "arm_bild":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Ash_Bow_Hunter")), (7.8, kamera_gier(90.0)), (8.6, rechts(False)),
             (9.8, lambda: bild(f"Arm_{ARM_BILD}_zielen")()), (10.2, links(False)), (10.65, lambda: bild(f"Arm_{ARM_BILD}_ziehen")()), (11.8, lambda: bild(f"Arm_{ARM_BILD}_gespannt")()),
             (12.2, links(True)), (12.6, rechts(True)), (13.0, None)]

# S7even 19.10.: Schießstand (Tools/place_schiessstand.py) – an den Tisch, Jagdbogen, auf die 10-m-Scheibe schießen: Pfeil steckt in der Scheibe
def ss_an_tisch():
    tisch = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.StaticMeshActor) if a.get_actor_label() == "Ash_Schiessstand_Tisch_2")
    p = pawn()
    ort = tisch.get_actor_location() - unreal.Vector(110.0, 0.0, 0.0) + unreal.Vector(0.0, 0.0, 100.0)
    p.set_actor_location(ort, False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=2.0, yaw=0.0))
    st["ss_scheibe"] = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.StaticMeshActor) if a.get_actor_label() == "Ash_Schiessstand_Scheibe_10m")


def ss_treffer():
    sch = st["ss_scheibe"]
    flug = list(unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset(PFEIL).generated_class()))
    gelandet = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item").generated_class())
                if "Ammo_Arrow" in str(a.get_editor_property("ItemHandle").row_name) and not a.get_actor_label().startswith("Ash_Schiessstand")]
    pf = [(a.get_actor_location() - sch.get_actor_location()).length() for a in steckende() + flug + gelandet]
    if gelandet:
        print(f"{TAG} Schießstand: gelandete Pfeile relativ zur 10-m-Scheibe (vor/seitlich/hoch cm) "
              f"{[[round(c) for c in (a.get_actor_location() - sch.get_actor_location()).to_tuple()] for a in gelandet if (a.get_actor_location() - sch.get_actor_location()).length() < 4000]}")
    print(f"{TAG} Schießstand: Holzpfeile übrig {menge('Ammo_Arrow_Wood')}, Geschosse {[(round((a.get_actor_location() - sch.get_actor_location()).length()), round(a.get_velocity().length())) for a in flug]}, "
          f"steckend {len(steckende())}; Abstände zur 10-m-Scheibe {[round(d) for d in pf]} cm")
    if not any(d < 90 for d in pf):
        err(f"Schießstand: kein Pfeil in der 10-m-Scheibe ({[round(d) for d in pf]})")


def ss_zielen():
    # Kamera genau auf die Scheibenmitte (die Zielhilfe schießt dorthin, wo die Bildmitte hinzeigt)
    cam = pawn().get_controller().player_camera_manager.get_camera_location()
    mitte = unreal.SystemLibrary.get_component_bounds(st["ss_scheibe"].static_mesh_component)[0]
    pawn().get_controller().set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cam, mitte))


if PART == "schiessstand":
    STEPS = [(6.0, setup), (6.2, ss_an_tisch), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Ash_Bow_Hunter")), (8.0, rechts(False)), (8.6, ss_zielen)]
    t = 9.0
    for i in range(3):
        STEPS += [(t, ss_zielen), (t + 0.1, links(False)), (t + 1.3, ss_zielen), (t + 1.6, links(True))]
        t += 2.6
    STEPS += [(t, ss_treffer), (t + 0.2, lambda: bild("Schiessstand")()), (t + 0.7, rechts(True)), (t + 1.1, None)]

# S7even 29.10.: Pfeile bleiben in der Zielattrappe stecken (Testkarte V2, Schießbahn, Puppe bei 10 m)
def zp_puppe():
    return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor) if a.get_actor_label() == "V2_Zielpuppe_Schiessbahn_10m")


def zp_an_start():
    z = zp_puppe()
    p = pawn()
    p.set_actor_location(unreal.Vector(-4080.0, z.get_actor_location().y, z.get_actor_location().z + 100.0), False, True)
    p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=2.0, yaw=0.0))
    st["zp_nr0"] = z.get_editor_property("AshTrefferNr")


def zp_zielen():
    cam = pawn().get_controller().player_camera_manager.get_camera_location()
    o, e = zp_puppe().get_actor_bounds(False)
    pawn().get_controller().set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cam, unreal.Vector(o.x, o.y, o.z + e.z * 0.25)))


def zp_treffer():
    z = zp_puppe()
    nr = z.get_editor_property("AshTrefferNr") - st["zp_nr0"]
    gelandet = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item").generated_class())
                if "Ammo_Arrow" in str(a.get_editor_property("ItemHandle").row_name)]
    nah = [a for a in steckende() + gelandet if (a.get_actor_location() - z.get_actor_location()).length() < 250]
    print(f"{TAG} Zielpuppe: {nr} Treffer gezählt, Pfeile an der Puppe {len(nah)}: "
          f"{[(a.get_class().get_name()[:20], [round(c) for c in (a.get_actor_location() - z.get_actor_location()).to_tuple()], a.get_attach_parent_actor().get_name() if a.get_attach_parent_actor() else None) for a in nah]}")
    if nr < 1:
        err("Zielpuppe: kein Treffer gezählt")
    if len([a for a in nah if a.get_attach_parent_actor() == z]) < 1:
        err("Zielpuppe: kein Pfeil steckt in der Puppe")


def zp_nah():
    # Nahbild: Figur schräg vor die Puppe, Kamera auf die Brust (dort stecken die Pfeile)
    z = zp_puppe().get_actor_location()
    p = pawn()
    p.set_actor_location(unreal.Vector(z.x - 230.0, z.y + 120.0, z.z + 100.0), False, True)
    cam = p.get_controller().player_camera_manager.get_camera_location()
    p.get_controller().set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cam, unreal.Vector(z.x, z.y, z.z + 120.0)))


if PART == "zielpuppe":
    STEPS = [(6.0, setup), (6.2, zp_an_start), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Ash_Bow_Hunter")), (8.0, rechts(False)), (8.6, zp_zielen)]
    t = 9.0
    for i in range(3):
        STEPS += [(t, zp_zielen), (t + 0.1, links(False)), (t + 1.3, zp_zielen), (t + 1.6, links(True))]
        t += 2.6
    STEPS += [(t + 0.5, zp_treffer), (t + 0.7, lambda: bild("Zielpuppe")()), (t + 1.2, rechts(True)), (t + 1.5, zp_nah), (t + 2.3, lambda: bild("Zielpuppe_nah")()), (t + 2.8, None)]

if PART == "drall_bild":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (7.8, kamera_gier(90.0)), (8.6, rechts(False))]
    t = 9.8
    for grad in DRALL_BILDER:
        n = f"{grad:.0f}_zielen"
        STEPS += [(t, drall_setzen(grad, n)), (t + 0.4, lambda n=n: bild(f"Drall_{n}")())]
        t += 0.7
    STEPS += [(t, links(False))]
    t += 1.6
    for grad in DRALL_BILDER:
        n = f"{grad:.0f}_gespannt"
        STEPS += [(t, drall_setzen(grad, n)), (t + 0.4, lambda n=n: bild(f"Drall_{n}")())]
        t += 0.7
    STEPS += [(t, links(True)), (t + 0.4, rechts(True)), (t + 0.8, None)]

# S7even 18.10.: Hand-Sockel AshGrip_Bow_<Hunter|Wood|Legend> je Bogen (Tools/bogen_griff.py je_bogen) – hängt der Bogen an seinem
# Sockel, sitzt der Nullpunkt des Bogen-Modells im Sockel (Versatz steckt im Sockel), und wirkt ein verschobener Sockel sofort im Spiel?
def griff_pruefen(label):
    def fn():
        p = pawn()
        it = p.get_editor_property("UsableItemActor")
        m = p.get_editor_property("mesh")
        if not it:
            err(f"Griff {label}: kein Bogen in der Hand")
            return
        sock = str(it.get_attach_parent_socket_name())
        am = next(c for c in it.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "AshMesh")
        griff = am.get_world_location()   # 18.10.: der Versatz steckt im Hand-Sockel, Nullpunkt des Bogens = Sockel
        st["griff_sockel"] = sock
        hand = m.get_socket_transform(sock, unreal.RelativeTransformSpace.RTS_WORLD).translation
        st.setdefault("griff", {})[label] = (griff, hand)
        print(f"{TAG} Griff {label}: Bogen {it.get_class().get_name()} hängt an {sock}, Nullpunkt–Hand-Sockel {(griff - hand).length():.2f} cm")
        if sock != "AshGrip_Bow_Wood":   # Weapon_Bow = Grundbogen
            err(f"Griff {label}: Bogen hängt an {sock} statt AshGrip_Bow_Wood")
        if (griff - hand).length() > 0.5:
            err(f"Griff {label}: Nullpunkt des Bogens {(griff - hand).length():.1f} cm neben dem Hand-Sockel")
    return fn


def griff_sockel_versetzen(cm):
    def fn():
        skm = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
        s = skm.find_socket(st.get("griff_sockel", "AshGrip_Bow_Wood"))
        xf = s.get_socket_local_transform()
        s.set_socket_local_transform(unreal.Transform(xf.translation + unreal.Vector(0.0, 0.0, cm), xf.rotation.rotator(), xf.scale3d))
    return fn


def griff_live_soll():
    g = st.get("griff", {})
    if "vorher" in g and "versetzt" in g:
        d = (g["versetzt"][0] - g["vorher"][0]).length()
        print(f"{TAG} Griff live: Bogen bewegt sich mit dem versetzten Sockel um {d:.1f} cm (Sockel 10 cm)")
        if d < 5.0:
            err(f"Griff live: verschobener Sockel wirkt im laufenden Spiel nicht ({d:.1f} cm)")


if PART == "griff":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.0, griff_pruefen("vorher")), (8.1, griff_sockel_versetzen(10.0)),
             (8.4, griff_pruefen("versetzt")), (8.5, griff_sockel_versetzen(-10.0)), (8.8, griff_pruefen("zurück")), (8.9, griff_live_soll), (9.2, None)]

def vorschau(befehl):
    # Tools/bogen_vorschau.py so ausführen wie S7even im Output Log (py <Datei> <Befehl>)
    def fn():
        import runpy
        alt = sys.argv
        sys.argv = ["G:/Game/Tools/bogen_vorschau.py", befehl]
        try:
            runpy.run_path("G:/Game/Tools/bogen_vorschau.py", run_name="__main__")
        finally:
            sys.argv = alt
    return fn


def vz_soll(label, erlaubt):
    return lambda: None if zustand()[0] in erlaubt else err(f"Vorschau {label}: Zustand {zustand()} statt {erlaubt}")


if PART == "vorschau":   # S7even 18.10.: Haltung festhalten zum Einstellen (zielen, spannen, aus)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (8.0, vorschau("zielen")),
             (9.0, vz_soll("zielen", (2,))), (9.2, vorschau("spannen")), (11.0, vz_soll("spannen", (4,))), (12.0, vorschau("aus")),
             (12.8, vz_soll("aus", (1,))), (13.0, lambda: print(f"{TAG} Vorschau Pfeile {menge('Ammo_Arrow_Wood')}")), (13.3, None)]

# S7even 18.10.: Rücken-Sockel je Bogen AshHalter_Ruecken_Bow_<…> (bogen_griff.py je_bogen) – weggesteckt hängt der Grundbogen an _Wood,
# sichtbar, Grundbogen im Maßstab 0,8 (aus LageXF, add_holster.mjs TeilZeigen)
def ruecken_pruefen():
    p = pawn()
    teile = [c for c in p.get_components_by_class(unreal.StaticMeshComponent)
             if c.get_editor_property("static_mesh") and c.get_editor_property("static_mesh").get_name() == "SM_xiwkeab_tier_1" and c.is_visible()]
    info = [(str(c.get_attach_socket_name()), round(c.get_editor_property("relative_scale3d").x, 2)) for c in teile]
    print(f"{TAG} Rücken: sichtbare Grundbögen am Körper {info}")
    if not any(sock == "AshHalter_Ruecken_Bow_Wood" and abs(sc - 0.8) < 0.01 for sock, sc in info):
        err(f"Rücken: Grundbogen nicht an AshHalter_Ruecken_Bow_Wood mit Maßstab 0,8 ({info})")


if PART == "ruecken_bogen":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.0, ue_platz(True)), (11.0, ruecken_pruefen), (11.3, None)]

# S7even 18.10.: Sehne an die Finger der rechten Hand (Sockel AshString_R), Biegung nach dem Zugweg (bogen_griff.py sehne, ABP_AshBogenBiegen)
def sehne_pruefen(label, voll):
    def fn():
        p = pawn()
        m = p.get_editor_property("mesh")
        it = p.get_editor_property("UsableItemActor")
        sk = next((c for c in it.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "AshBogenSK"), None) if it else None
        if not sk:
            err(f"Sehne {label}: kein Skelett-Bogen")
            return
        sehne = sk.get_socket_location("sehne")
        finger = m.get_socket_location("AshString_R")   # S7evens Finger-Sockel ist der Maßstab (18.10. abends selbst gesetzt)
        ai = sk.get_anim_instance()
        spann = ai.get_editor_property("Spann") if ai else -1
        d = (sehne - finger).length()
        print(f"{TAG} Sehne {label}: Abstand Sehne–Finger {d:.1f} cm, Biegung {spann:.2f}")
        if voll and d > 3.0:
            err(f"Sehne {label}: Sehne {d:.1f} cm neben den Fingern")
        if voll and spann < 0.8:
            err(f"Sehne {label}: Biegung nur {spann:.2f} bei voller Spannung")
    return fn


if PART == "sehne":
    # 20.10.: Zeiten hinter das Erstladen (Pfeil ziehen 8,75–9,5 s, vorher kein Spannen) gelegt
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Ash_Bow_Hunter")), (10.0, rechts(False)), (10.6, links(False)),
             (12.8, sehne_pruefen("voll gespannt", True)), (13.0, links(True)), (13.4, rechts(True)), (13.8, None)]

# Vorschau wie in der Animations-Übersicht: Körper ohne Spielfigur spielt die Spannhaltung, der Skelett-Bogen ist ein Bauteil am Sockel
# AshGrip_Bow_Hunter ohne eigenes Animations-Blueprint – nur die Nachbearbeitung ABP_AshBogenBiegen läuft (S7even 18.10.)
SV_ORT = SPOT_PLAYER + unreal.Vector(0.0, 700.0, -95.0)


def sv_koerper():
    a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, SV_ORT, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"))
    a.set_actor_label("AshSV_Koerper")
    # Bogen als eigenes Objekt ohne Animations-Blueprint (nur die Nachbearbeitung des Modells läuft) – wie der Vorschau-Bogen im Editor
    b = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, SV_ORT, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    b.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset("/Game/Ash/Items/HunterBow/SK_AshBow_Hunter"))
    b.set_actor_label("AshSV_Bogen")
    return [a, b]


# Ruhe = Grundhaltung ohne Animation: in Archer Animset Pro hält die rechte Hand den Pfeil fast immer an der Sehne (auch im Lauf, ~9 cm)
SV_ANIM, SV_ZEIT = (None, 0.0) if PART == "sehne_vorschau_ruhe" else ("A_Ash_BowMove_IP_Aim_Pull", 1.45)


def sv_aufbau():
    k = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.SkeletalMeshActor) if a.get_actor_label() == "AshSV_Koerper")
    m = k.skeletal_mesh_component
    # in einem Aufruf: play_animation + set_position griff nicht jedes Mal (Körper blieb bei 0 s)
    if SV_ANIM:
        m.override_animation_data(unreal.load_asset(f"{ARCHER}{SV_ANIM}"), False, False, SV_ZEIT, 0.0)
    ba = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.SkeletalMeshActor) if a.get_actor_label() == "AshSV_Bogen")
    b = ba.skeletal_mesh_component
    # wie der Vorschau-Bogen in der Animations-Übersicht: Haupt-Instanz AnimPreviewAttacheInstance, darüber die Nachbearbeitung des Modells
    if hasattr(unreal, "AnimPreviewAttacheInstance"):
        b.set_anim_instance_class(unreal.AnimPreviewAttacheInstance.static_class())
    ba.attach_to_component(m, "AshGrip_Bow_Hunter", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_RELATIVE, False)
    # beide stehen außerhalb des Kamerabilds: ohne das rechnet Unreal nur die Logik, nicht die Knochen (im Editor-Fenster ist der Bogen im Bild)
    for c in (m, b):
        c.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    st["sv"] = (m, b)


def sv_pruefen():
    m, b = st["sv"]
    sehne = b.get_socket_location("sehne")
    finger = m.get_socket_location("AshString_R")   # S7evens Finger-Sockel ist der Maßstab (18.10. abends selbst gesetzt)
    pp = b.get_post_process_instance() if hasattr(b, "get_post_process_instance") else None
    spann = pp.get_editor_property("Spann") if pp else -1
    d = (sehne - finger).length()
    print(f"{TAG} Vorschau-Sehne: Abstand Sehne–Finger {d:.1f} cm, Biegung {spann:.2f}, Nachbearbeitung {'läuft' if pp else 'fehlt'}")
    print(f"{TAG} Vorschau-Körper: {SV_ANIM} bei {m.get_position():.2f} s, Modus {m.get_animation_mode()}, "
          f"Finger–Ruhelage {(m.get_socket_location('AshString_R') - b.get_socket_location('StringRest')).length():.1f} cm")
    if PART == "sehne_vorschau_ruhe":
        # Hand weit weg (Ruhehaltung): Sehne bleibt in der Ruhelage statt quer zur Hand
        ruhe, null, f = b.get_socket_location("StringRest"), b.get_world_location(), m.get_socket_location("AshString_R")
        r = (sehne - ruhe).length()
        achse = (ruhe - null).normal()
        seite = ((f - ruhe) - achse * (f - ruhe).dot(achse)).length()
        print(f"{TAG} Vorschau-Sehne in Ruhe: Sehne {r:.1f} cm aus der Ruhelage, Finger seitlich der Zuglinie {seite:.1f} cm, Zieht {pp.get_editor_property('Zieht') if pp else -1:.2f}")
        if r > 2.0:
            err(f"Vorschau-Sehne in Ruhe: Sehne {r:.1f} cm aus der Ruhelage gezogen")
    else:
        if d > 3.0:
            err(f"Vorschau-Sehne: Sehne {d:.1f} cm neben den Fingern")
        # volle Spannung: Finger–Ruhelage = Zuglänge (die Offline-Rechnung lag 20 cm daneben, 18.10.) – bei Abweichung neu eintragen
        zg = (m.get_socket_location("AshString_R") - b.get_socket_location("StringRest")).length()
        # Zugweg je Bogen: Abstand StringRest -> StringFull am Bogen (fehlt der Sockel: ZugLaenge im ABP)
        zs = (b.get_socket_location("StringFull") - b.get_socket_location("StringRest")).length() if b.does_socket_exist("StringFull") else (pp.get_editor_property("ZugLaenge") if pp else -1)
        print(f"{TAG} Zuglänge gemessen {zg:.1f} cm, eingetragen {zs:.1f} cm")
        if abs(zg - zs) > 3.0:
            err(f"Zugweg: am Bogen {zs:.1f} cm, gemessen {zg:.1f} cm → bogen_griff.py zugweg Hunter={zg:.1f}")


if PART in ("sehne_vorschau", "sehne_vorschau_ruhe"):
    STEPS = [(6.0, setup), (6.5, sv_aufbau), (7.5, sv_pruefen), (7.8, None)]

# S7even 18.10. abends: „Sehne weicht von Bogen zu Bogen ab“ – alle vier Skelett-Bögen gleichzeitig an ihren Hand-Sockeln in der vollen
# Spannhaltung (wie im Animationsfenster, Maßstab 1): Sehne–Finger, Biegung, Zugweg je Bogen (gegen ZugLaenge), Finger seitlich der Zuglinie
SVA = (("Hunter", "/Game/Ash/Items/HunterBow/SK_AshBow_Hunter"), ("Wood", "/Game/Ash/Items/SK_AshBow_Wood"),
       ("Legend", "/Game/Ash/Items/LegendBow/SK_AshBow_Legend"))


def sva_koerper():
    a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, SV_ORT, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"))
    a.set_actor_label("AshSV_Koerper")
    out = [a]
    for k, pfad in SVA:
        b = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, SV_ORT, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        b.skeletal_mesh_component.set_skeletal_mesh_asset(unreal.load_asset(pfad))
        b.set_actor_label(f"AshSV_Bogen_{k}")
        out.append(b)
    return out


ESSENTIAL = "/Game/Ash/Characters/Animations/Bewegung/MH/EssentialBow/"   # Essential Bow auf dem MetaHuman (19.10., Aufgabe 1)


def sva_aufbau(anim=f"{ARCHER}A_Ash_BowMove_IP_Aim_Pull", zeit=1.45):
    alle = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.SkeletalMeshActor)}
    m = alle["AshSV_Koerper"].skeletal_mesh_component
    m.override_animation_data(unreal.load_asset(anim), False, False, zeit, 0.0)
    m.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    bs = []
    for k, _ in SVA:
        ba = alle[f"AshSV_Bogen_{k}"]
        b = ba.skeletal_mesh_component
        b.set_anim_instance_class(unreal.AnimPreviewAttacheInstance.static_class())
        b.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        ba.attach_to_component(m, f"AshGrip_Bow_{k}", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_RELATIVE, False)
        bs.append((k, b))
    st["sva"] = (m, bs)


def sva_pruefen():
    m, bs = st["sva"]
    finger = m.get_socket_location("AshString_R")   # S7evens Finger-Sockel ist der Maßstab (18.10. abends selbst gesetzt)
    f = m.get_socket_location("AshString_R")
    for k, b in bs:
        pp = b.get_post_process_instance()
        sehne, ruhe, null = b.get_socket_location("sehne"), b.get_socket_location("StringRest"), b.get_world_location()
        achse = (ruhe - null).normal()
        seite = ((f - ruhe) - achse * (f - ruhe).dot(achse)).length()
        print(f"{TAG} Sehne {k}: Sehne–Finger {(sehne - finger).length():.1f} cm, Biegung {pp.get_editor_property('Spann') if pp else -1:.2f}, "
              f"Zugweg {(f - ruhe).length():.1f} cm (Bogen {(b.get_socket_location('StringFull') - ruhe).length() if b.does_socket_exist('StringFull') else -1:.1f}), Finger seitlich der Zuglinie {seite:.1f} cm, "
              f"Ruhe-Sehne vor dem Griff {(ruhe - null).length():.1f} cm")


if PART == "sehne_alle":
    STEPS = [(6.0, setup), (6.5, sva_aufbau), (7.5, sva_pruefen), (7.8, None)]


def sva_anim(name, zeit):
    # im Spiel wechselt override_animation_data die Animation nur beim ersten Mal (Sparrow 19.10.) -> abspielen, Zeit, anhalten
    def fn():
        m, _ = st["sva"]
        m.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        m.play_animation(unreal.load_asset(f"{ESSENTIAL}{neu(name + '_MH')}"), False)
        m.set_position(zeit, False)
        m.set_play_rate(0.0)
        print(f"{TAG} Haltung {name} bei {zeit:.2f} s")
    return fn


# Essential Bow (19.10., Plan Aufgabe 2): Zugweg je Bogen in der gespannten Haltung Stil A (Draw_A_Loop), dazu Zielen A (Finger an der
# Ruhelage?) und gespannt Stil C (Schnellschuss). Werte -> bogen_griff.py zugweg Hunter=… (Stil A ist der Maßstab)
if PART == "sehne_essential":
    STEPS = [(6.0, setup), (6.5, lambda: sva_aufbau(f"{ESSENTIAL}A_Ash_Bow_Draw_Loop", 1.0)), (7.5, sva_pruefen),
             (7.7, sva_anim("UE5_Aim_A_Loop_Seq", 1.0)), (8.5, sva_pruefen),
             (8.7, sva_anim("UE5_Draw_C_Loop_Seq", 1.0)), (9.5, sva_pruefen),
             (9.7, sva_anim("UE5_Draw_Crouch_A_Loop_Seq", 1.0)), (10.5, sva_pruefen), (10.8, None)]


# S7even 18.10. abends: „dreh alle vier Hand-Sockel minimal auf die Zuglinie, Griff bleibt in der Faust“ – live in der vollen Spannhaltung
# (Offline-Posen liegen beim MetaHuman bis 20 cm daneben): Linie Griff -> Ruhelage der Sehne soll durch den Finger-Sockel AshString_R
# laufen. Kleinste Drehung um den Griffpunkt (Sockel-Ursprung bleibt), Rolle um die Zuglinie bleibt. ÄNDERT die Sockel AshGrip_Bow_<…>
# am Körper (danach speichern: bogen_griff.py liste / Speicher-Skript).
def _q(t):
    r = t.rotation
    return (r.x, r.y, r.z, r.w)


def _mul(a, b):
    return (a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
            a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2])


def zuglinie_ausrichten():
    m, bs = st["sva"]
    skm = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    f = m.get_socket_location("AshString_R")
    hand = m.get_socket_transform("hand_l", unreal.RelativeTransformSpace.RTS_WORLD)
    for k, b in bs:
        name = f"AshGrip_Bow_{k}"
        so = skm.find_socket(name)
        lok = so.get_socket_local_transform()
        o, r = b.get_world_location(), b.get_socket_location("StringRest")
        a_, d_ = (r - o).normal(), (f - o).normal()
        ach = a_.cross(d_)
        sin_w, cos_w = ach.length(), max(-1.0, min(1.0, a_.dot(d_)))
        w = math.atan2(sin_w, cos_w)
        if math.degrees(w) < 0.2:   # liegt schon auf der Zuglinie – nicht anfassen
            continue
        ach = ach * (1.0 / sin_w)
        dq = (ach.x * math.sin(w / 2), ach.y * math.sin(w / 2), ach.z * math.sin(w / 2), math.cos(w / 2))
        welt = m.get_socket_transform(name, unreal.RelativeTransformSpace.RTS_WORLD)
        neu_welt = _mul(dq, _q(welt))
        hq = _q(hand)
        neu_lok = _mul((-hq[0], -hq[1], -hq[2], hq[3]), neu_welt)
        so.set_socket_local_transform(unreal.Transform(lok.translation, unreal.Quat(*neu_lok).rotator(), lok.scale3d))
        st.setdefault("zug_dreh", []).append((k, round(math.degrees(w), 1)))
    print(f"{TAG} Zuglinie: Sockel gedreht (Grad) {st.get('zug_dreh')}")


# S7even 18.10. abends: „Sehne beim Spannen“ sieht je Bogen verschieden aus – alle vier Bögen über den Zug messen
def sz_zeit(t):
    def fn():
        m, _ = st["sva"]
        m.set_position(t, False)   # override_animation_data griff während des Laufs nicht (18.10.)
        st["sz_t"] = t
    return fn


def sz_messen():
    m, bs = st["sva"]
    f = m.get_socket_location("AshString_R")
    zeile = []
    for k, b in bs:
        pp = b.get_post_process_instance()
        sehne, ruhe, null = b.get_socket_location("sehne"), b.get_socket_location("StringRest"), b.get_world_location()
        achse = (ruhe - null).normal()
        seite = ((f - ruhe) - achse * (f - ruhe).dot(achse)).length()
        zeile.append(f"{k}: Sehne–Finger {(sehne - f).length():.1f}, Zieht {pp.get_editor_property('Zieht'):.2f}, Biegung {pp.get_editor_property('Spann'):.2f}, "
                     f"seitlich {seite:.1f}, Zug {(f - ruhe).length():.1f}")
    wood = next(b for k, b in bs if k == "Wood")
    print(f"{TAG} Spannen {st['sz_t']:.2f} s (Animation bei {m.get_position():.2f} s) | " + " | ".join(zeile))
    if st["sz_t"] == 1.45:
        so = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh").find_socket("AshGrip_Bow_Wood").get_socket_local_transform().rotation.rotator()
        print(f"{TAG} Wood-Sockel {[round(v, 2) for v in (so.pitch, so.yaw, so.roll)]}, hängt an {wood.get_attach_socket_name()}, Maßstab {wood.get_world_scale().x:.2f}")


if PART == "sehne_zug":
    STEPS = [(6.0, setup), (6.5, sva_aufbau)]
    for i, t in enumerate((0.3, 0.6, 0.8, 1.0, 1.2, 1.45)):
        STEPS += [(7.0 + i * 0.8, sz_zeit(t)), (7.6 + i * 0.8, sz_messen)]
    STEPS += [(7.0 + 6 * 0.8, None)]

if PART == "zuglinie_ausrichten":
    STEPS = [(6.0, setup), (6.5, sva_aufbau), (7.5, sva_pruefen), (7.6, zuglinie_ausrichten), (8.3, sva_pruefen), (8.6, None)]

# Essential (19.10., Aufgabe 2): Griff-Sockel auf die Essential-Spannhaltung Stil A drehen, danach A zielend, C und geduckt gegenprüfen.
# ÄNDERT die Sockel AshGrip_Bow_* am Körper – danach speichern: ue_remote "bogen_griff.py speichern_koerper"
if PART == "zuglinie_essential":
    STEPS = [(6.0, setup), (6.5, lambda: sva_aufbau(f"{ESSENTIAL}A_Ash_Bow_Draw_Loop", 1.0)), (7.5, sva_pruefen), (7.6, zuglinie_ausrichten),
             (8.3, sva_pruefen), (8.5, sva_anim("UE5_Aim_A_Loop_Seq", 1.0)), (9.3, sva_pruefen),
             (9.5, sva_anim("UE5_Draw_C_Loop_Seq", 1.0)), (10.3, sva_pruefen),
             (10.5, sva_anim("UE5_Draw_Crouch_A_Loop_Seq", 1.0)), (11.3, sva_pruefen), (11.6, None)]

PREPARE = {}
if PART in ("sehne_vorschau", "sehne_vorschau_ruhe"):
    PREPARE[PART] = sv_koerper
if PART in ("sehne_alle", "zuglinie_ausrichten", "sehne_zug", "sehne_essential", "zuglinie_essential"):
    PREPARE[PART] = sva_koerper
if PART in EINGRIFFE:
    PREPARE[PART] = eingriff_vorbereiten
if PART == "material":
    PREPARE["material"] = mat_waende
if PART == "pfeile":
    PREPARE["pfeile"] = wand
    STEPS = [(6.0, setup), (6.2, an_wand), (6.3, bruch(0.0)), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Iron", 6)),
             (8.0, an_wand), (8.2, rechts(False)), (9.5, links(False)), (11.2, zustand_ist("gespannt", 4, 0.99)), (11.3, links(True))] +             [(11.3 + 0.02 * i, flug_lesen) for i in range(1, 30)] + [(13.5, pfeile_pruefen), (13.8, None)]   # 01.11.: nach dem Zielen erst erstladen (~0,8 s), wie im Teil kern

def welten():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def gast_pc():
    host = unreal.GameplayStatics.get_player_controller(welten()[0], 0)
    return [x for x in unreal.GameplayStatics.get_all_actors_of_class(welten()[0], unreal.PlayerController) if x != host][0]


def gast_mgr():
    return [x for x in gast_pc().get_components_by_class(unreal.ActorComponent) if "PlayerManager" in x.get_class().get_name()][0]


def gast_menge(row):
    pc = gast_pc()
    inv, hb = pc.call_method("GetInventoryContainer_BPI"), gast_mgr().get_editor_property("PlayerHotbar")
    return sum(a for r, a, _ in slots(inv, 40) + slots(hb, 12) if r == row)


def gast_start():
    gp = gast_pc().get_controlled_pawn()
    w = next(c for c in gp.get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater")
    w.call_method("DebugGiveItem", ("Weapon_Bow", 1))
    w.call_method("DebugGiveItem", ("Ammo_Arrow_Wood", 5))
    pc, mgr = gast_pc(), gast_mgr()
    inv, hb = pc.call_method("GetInventoryContainer_BPI"), mgr.get_editor_property("PlayerHotbar")
    ir = [r for r, _, _ in slots(inv, 40)]
    if "Weapon_Bow" not in [r for r, _, _ in slots(hb, 12)] and "Weapon_Bow" in ir:
        hb.call_method("TryAddItemFromContainer", (inv, ir.index("Weapon_Bow"), True))
    hr = [r for r, _, _ in slots(hb, 12)]
    st["gslot"] = hr.index("Weapon_Bow")
    mgr.call_method("TryToSelectHotbarSlot_Server", (st["gslot"],))
    ort = SPOT_PLAYER + unreal.Vector(150.0, 0.0, 0.0)
    gp.set_actor_location(ort, False, True)
    rot = unreal.MathLibrary.find_look_at_rotation(ort, SPOT_WALL + unreal.Vector(150.0, 0.0, 0.0))
    gp.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=rot.yaw), False)
    gast_blick(0.0)()
    st["g0"] = gast_menge("Ammo_Arrow_Wood")


def gast_blick(neigung):
    def fn():
        ort = SPOT_PLAYER + unreal.Vector(150.0, 0.0, 0.0)
        rot = unreal.MathLibrary.find_look_at_rotation(ort, SPOT_WALL + unreal.Vector(150.0, 0.0, 0.0))
        r = unreal.Rotator(roll=0.0, pitch=neigung, yaw=rot.yaw)
        unreal.GameplayStatics.get_player_controller(welten()[1], 0).set_control_rotation(r)   # eigenes Fenster des Gasts
        gast_pc().set_control_rotation(r)                                                        # Server-Kopie (Python-RPC-Falle)
    return fn


def gast_taste(main, release):
    def fn():
        m = gast_mgr()
        m.call_method("TryHotbarSlotMainInteraction_Server" if main else "TryHotbarSlotSubInteraction_Server", (release, st["gslot"]))
    return fn


def host_neigung(n):
    def fn():
        pawn().get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=n, yaw=pawn().get_controller().get_control_rotation().yaw))
    return fn


def neigungen_pruefen():
    # Host-Welt: Gast-Figur; Gast-Welt: Host-Figur (Neigung über GetBaseAimRotation, repliziert)
    gp = gast_pc().get_controlled_pawn()
    g_auf_host = gp.get_base_aim_rotation().pitch
    eigene = unreal.GameplayStatics.get_player_controller(welten()[1], 0).get_controlled_pawn()   # Gast-Figur im Gast-Fenster
    hp_c = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(welten()[1], pawn().get_class()) if a != eigene), None)
    h_auf_gast = hp_c.get_base_aim_rotation().pitch if hp_c else None
    norm = lambda v: None if v is None else ((v + 180.0) % 360.0) - 180.0
    print(f"{TAG} Koop Neigung: Gast auf dem Host {norm(g_auf_host):.1f} (soll -10), Host beim Gast {norm(h_auf_gast) if h_auf_gast is not None else None} (soll -15)")
    if abs(norm(g_auf_host) + 10.0) > 3.0:
        err(f"Host sieht die Zielneigung des Gasts nicht ({norm(g_auf_host):.1f})")
    if h_auf_gast is None or abs(norm(h_auf_gast) + 15.0) > 3.0:
        err(f"Gast sieht die Zielneigung des Hosts nicht ({h_auf_gast})")


def koop_pfeile():
    sw, cw = welten()[0], welten()[1]
    item = unreal.load_asset(ITEM_C).generated_class()

    def steckend(w):
        out = []
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, item):
            m = re.search(r'RowName="([^"]*)"', a.get_editor_property("ItemData").export_text())
            if m and m.group(1).startswith("Ammo_Arrow") and (a.get_actor_location() - SPOT_WALL).length() < 500:
                out.append(a.get_actor_location())
        return sorted(out, key=lambda v: (round(v.x), round(v.y), round(v.z)))
    s_, c_ = steckend(sw), steckend(cw)
    used = st["g0"] - gast_menge("Ammo_Arrow_Wood")
    print(f"{TAG} Koop: Gast-Pfeile verbraucht {used}, steckend Server {len(s_)}, Gast {len(c_)}, Zustand Gast {gast_pc().get_controlled_pawn().get_component_by_class(unreal.load_asset('/Game/Ash/Systems/Combat/AC_AshBogen').generated_class()).get_editor_property('Zustand')}")
    if used != 1:
        err(f"Gast: {used} Pfeile verbraucht, erwartet 1")
    if not s_:
        err("kein steckender Pfeil an der Wand (Server)")
    if len(s_) != len(c_) or any((a - b).length() > 5.0 for a, b in zip(s_, c_)):
        err(f"Gast sieht {len(c_)} steckende Pfeile statt {len(s_)} oder an anderer Stelle")


if PART == "koop_r1":
    PREPARE["koop_r1"] = wand
    STEPS = [(7.0, setup), (7.2, an_wand), (7.4, bruch(0.0)), (7.6, gast_start), (9.0, host_neigung(-15.0)), (9.1, gast_blick(-10.0)),
             (10.0, neigungen_pruefen), (10.1, gast_blick(0.0)), (10.2, gast_taste(False, False)), (10.8, gast_taste(True, False)),
             (12.2, gast_blick(0.0)), (12.3, gast_taste(True, True)), (14.5, koop_pfeile), (14.8, None)]


def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0 and st["t"] == 0.0:
        return
    st["t"] += dt
    if "zug" in st and les.is_in_play_in_editor():
        p = pawn()
        p.add_movement_input(unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0.0, pitch=0.0, yaw=p.get_control_rotation().yaw + st["zug"])), 1.0, False)
    if "stance_an" in st and les.is_in_play_in_editor():
        try:
            stance_probe()
        except Exception as e:
            err(f"Stance-Probe: {e}")
            st.pop("stance_an", None)
    if "ue_lauf" in st and les.is_in_play_in_editor():
        try:
            ue_probe()
        except Exception as e:
            err(f"Übergang-Probe: {e}")
            st.pop("ue_lauf", None)
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            restore()
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} {PART} ({len(st['errs'])} Fehler)")
        return
    tt, fn = STEPS[st["i"]]
    if st["t"] < tt:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
st["before"] = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"} if PART.startswith("koop") else {"PlayNumberOfClients": 1})))
# Grafik leicht (Muster check_gasp_bewegung.py, Abstürze E_OUTOFMEMORY 16.10.)
LEICHT = {"r.ScreenPercentage": 50, "r.TSR.History.ScreenPercentage": 100, "r.Shadow.Virtual.Enable": 0,
          "r.DynamicGlobalIlluminationMethod": 0, "r.ReflectionMethod": 0}
st["cvars"] = {n: unreal.SystemLibrary.get_console_variable_float_value(n) for n in LEICHT}


def cvars_setzen(werte):
    for n, v in werte.items():
        unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), f"{n} {v:g}")


def restore():
    GI.set_editor_property("PlayerCharacterClass", OLD_CLASS, NIE)
    if "bruch0" in st:
        pfeil_cdo().set_editor_property("BreakChanceWorld", st.pop("bruch0"), NIE)
    if "zl0" in st:
        BOGEN_CDO.set_editor_property("ZeitlupeFaktor", st.pop("zl0"), NIE)
    if "sehne0" in st:
        BOGEN_CDO.set_editor_property("SehneHand", st.pop("sehne0"), NIE)
    if "ell0" in st:
        cdo = unreal.get_default_object(unreal.load_asset(ABP_FIGUR).generated_class())
        for k, v in zip(("AshEllbogenRot", "AshEllbogenGegenRot"), st.pop("ell0")):
            cdo.set_editor_property(k, v, NIE)
    if "streu0" in st:
        mn, mx = st.pop("streu0")
        pfeil_cdo().set_editor_property("MinDamageMultiplier", mn, NIE)
        pfeil_cdo().set_editor_property("MaxDamageMultiplier", mx, NIE)
    if "bruchF0" in st:
        pfeil_cdo().set_editor_property("BreakChanceCharacter", st.pop("bruchF0"), NIE)
    if st.pop("vorbereitet", []):   # Rückgängig nimmt die Prüfobjekte samt Markierung „ungespeichert“ der Karte zurück
        unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "TRANSACTION UNDO")
    if "before" in st:
        cfg.call_method("SetSectionProperties", (*SEC, json.dumps(st.pop("before"))))
    if "cvars" in st:
        cvars_setzen(st.pop("cvars"))


# S7even 19.10. abends: „beim Zielen und Spannen wird der Pfeil zu weit vorne gegriffen – die Spitze ist hinter der linken Hand“ und
# „beim Zielen zuckt die Animation kurz“. Messen: Pfeil-Spitze/Kerbe gegen Bogen-Nullpunkt, Finger (AshString_R) und hand_l (zielend, gespannt);
# Zughand-Weg je Bild ab dem Zielen-Beginn (Tempo-Spitze/Umkehr = Zucken)
def pfeil_mass(label):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        if not pf or not pf.get_editor_property("static_mesh"):
            err(f"{label}: kein Pfeil-Bauteil"); return
        sm = pf.get_editor_property("static_mesh")
        b = sm.get_bounding_box()
        xf = pf.get_world_transform()
        spitze = xf.transform_location(unreal.Vector(b.max.x, 0, 0))
        kerbe = xf.transform_location(unreal.Vector(b.min.x, 0, 0))
        achse = (spitze - kerbe).normal()
        hl, fin, nul = m.get_socket_location("hand_l"), m.get_socket_location("AshString_R"), it.get_actor_location()
        ueber_hand = (spitze - hl).dot(achse)
        ueber_bogen = (spitze - nul).dot(achse)
        kerbe_finger = (kerbe - fin).dot(achse)
        print(f"{TAG} Pfeil {label}: Länge {b.max.x - b.min.x:.0f} cm, Finger->Bogen-Nullpunkt {(nul - fin).length():.0f} cm, Finger->hand_l {(hl - fin).length():.0f} cm, "
              f"Spitze vor hand_l {ueber_hand:+.0f} cm, vor Bogen-Nullpunkt {ueber_bogen:+.0f} cm, Kerbe vor den Fingern {kerbe_finger:+.0f} cm, Zustand {zustand()}")
        if ueber_hand < 5:
            err(f"{label}: Pfeilspitze nur {ueber_hand:+.0f} cm vor hand_l (soll >= 5)")
        # 19.10. abends: Achse durch den Auflage-Sockel AshArrowRest_L (Zeigefinger der Bogenhand), Kerbe auf dem Sehnen-Punkt
        # 19.10. abends (S7even: „bei Legend und Hartholz passt die Pfeilspitze nicht“): Pfeilachse gegen die Längsachse des Bogens (griff -> spitze_o),
        # engster Abstand und seine Lage im Griff-Raum des Bogens (x/y/z des Knochens griff) – Vergleich Wood (passt) gegen Hunter/Legend
        if sk:
            g, so, su = sk.get_socket_location("griff"), sk.get_socket_location("spitze_o"), sk.get_socket_location("spitze_u")
            bd = (so - su).normal()
            w0 = kerbe - g; aa = achse.dot(achse); bb = bd.dot(bd); ab = achse.dot(bd); ad = achse.dot(w0); bdd = bd.dot(w0)
            den = aa * bb - ab * ab
            tp = (ab * bdd - bb * ad) / den if abs(den) > 1e-6 else 0.0
            tb = (aa * bdd - ab * ad) / den if abs(den) > 1e-6 else 0.0
            pa, pb = kerbe + achse * tp, g + bd * tb
            rel = unreal.MathLibrary.inverse_transform_direction(sk.get_socket_transform("griff", unreal.RelativeTransformSpace.RTS_WORLD), pa - pb)
            print(f"{TAG} Pfeil {label}: Achse kreuzt die Bogen-Längsachse {(pa - pb).length():.1f} cm daneben (Griff-Raum x {rel.x:+.1f} y {rel.y:+.1f} z {rel.z:+.1f}), "
                  f"{tb:+.1f} cm über dem Knochen griff, Winkel Achse/Bogen {math.degrees(math.acos(min(1.0, abs(ab)))):.0f}°")
        if m.does_socket_exist("AshArrowRest_L"):
            auf = m.get_socket_location("AshArrowRest_L")
            ab = (auf - (kerbe + achse * (auf - kerbe).dot(achse))).length()
            # 19.10. abends: Achse liegt je Bogen AC_AshBogen.PfeilSeite cm neben der Auflage (halbe Bogendicke + halber Pfeil, links vom Holz)
            bk = pawn().get_editor_property("AshBogen")
            bi = bk.call_method("BgBogenIndex")
            ps = list(bk.get_editor_property("PfeilSeite"))
            soll = ps[bi] if 0 <= bi < len(ps) else 0.0
            print(f"{TAG} Pfeil {label}: Achse {ab:.1f} cm neben der Auflage AshArrowRest_L (PfeilSeite {soll:.1f}), Spitze vor der Auflage {(spitze - auf).dot(achse):+.0f} cm")
            if abs(ab - soll) > 1.5:
                err(f"{label}: Pfeilachse {ab:.1f} cm neben der Auflage (soll PfeilSeite {soll:.1f} ± 1,5)")
    return fn


def zuck_probe():
    m = pawn().get_editor_property("mesh")
    st.setdefault("zuck", []).append((unreal.SystemLibrary.get_game_time_in_seconds(world()), m.get_socket_location("hand_r"), m.get_socket_location("hand_l")))
    ai = m.get_anim_instance()
    mo = ai.get_current_active_montage() if ai else None
    if mo and mo.get_name() not in st.setdefault("mo_seen", set()):
        st["mo_seen"].add(mo.get_name())
        try:
            seg = mo.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0]
            print(f"{TAG} Montage {mo.get_name()}: Länge {mo.get_play_length():.2f} s, Clip {seg.get_editor_property('anim_reference').get_name()}, Rate {seg.get_editor_property('anim_play_rate')}, "
                  f"Start {seg.get_editor_property('anim_start_time')}, Ende {seg.get_editor_property('anim_end_time')}, Schleifen {seg.get_editor_property('looping_count')}, Slot {mo.get_editor_property('slot_anim_tracks')[0].get_editor_property('slot_name')}, BlendIn {mo.get_editor_property('blend_in').get_editor_property('blend_time')}, BlendOut {mo.get_editor_property('blend_out').get_editor_property('blend_time')}")
        except Exception as e:
            print(f"{TAG} Montage {mo.get_name()}: ? {e}")
    abp_alpha = round(ai.get_editor_property("AshZielAlpha"), 2) if ai else -1
    st.setdefault("abst", []).append((round(st["zuck"][-1][0] - st["zuck"][0][0], 2), round((m.get_socket_location("hand_r") - m.get_socket_location("hand_l")).length(), 1), zustand()[0], round(zustand()[1], 2),
                                      (mo.get_name()[:22] if mo else "-"), round(ai.montage_get_position(mo), 2) if mo else -1, abp_alpha))


def zuck_auswerten():
    A = st.pop("abst", [])
    print(f"{TAG} Handabstand je Bild (t, cm, Zustand, Anteil, Montage, Position, ZielAlpha): {A[::2]}")
    L = st.pop("zuck", [])
    out = []
    for (t0, r0, l0), (t1, r1, l1) in zip(L, L[1:]):
        dt = max(t1 - t0, 1e-3)
        out.append((round(t1 - L[0][0], 2), round((r1 - r0).length() / dt), round((l1 - l0).length() / dt)))
    print(f"{TAG} Zughand/Bogenhand Tempo cm/s ab Zielen-Beginn (t, rechts, links): {out}")
    # Umkehr: Tempo fällt unter 20 % der Spitze und steigt danach wieder über 50 % der Spitze
    v = [o[1] for o in out]
    if v:
        sp = max(v); i = v.index(sp)
        rest = v[i:]
        tief = next((k for k, x in enumerate(rest) if x < 0.2 * sp), None)
        if tief is not None and any(x > 0.5 * sp for x in rest[tief:]):
            print(f"{TAG} Zucken: Tempo-Spitze {sp:.0f} cm/s, danach Ruhe und erneut >{0.5 * sp:.0f} cm/s bei t={out[i + tief + next(k for k, x in enumerate(rest[tief:]) if x > 0.5 * sp)][0]} s")


if PART == "pfeil_mass":   # 19.10. abends: Bogen wählbar, z. B. „pfeil_mass Ash_Bow_Legend“ (S7even: Pfeilspitze bei Legend/Hartholz passt nicht)
    PM_BOGEN = next((a for a in sys.argv[2:] if a in BOGEN_REIHEN), "Weapon_Bow")
    # 21.10.: Zeiten hinter das Erstladen (Pfeil ziehen 8,75–9,5 s) gelegt, „bereit“ erst bei 10,0 s
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip(PM_BOGEN)), (10.0, zustand_ist("bereit", 1)),
             (10.2, rechts(False))] + [(10.2 + i / 60.0, zuck_probe) for i in range(1, 75)] + [(11.5, zuck_auswerten), (11.6, pfeil_mass("zielend")),
             (11.61, bild(f"Pfeil_{PM_BOGEN}_zielend_hinten")), (11.62, seitenkamera), (11.66, bild(f"Pfeil_{PM_BOGEN}_zielend")),
             (11.7, links(False)), (13.0, pfeil_mass("gespannt")), (13.05, bild(f"Pfeil_{PM_BOGEN}_gespannt")), (14.3, pfeil_mass("gespannt spät")), (14.4, links(True)), (14.9, rechts(True)), (15.3, None)]


# S7even 19.10. abends (Bild): „Finger nicht an der Sehne und am Pfeilende“ – AshString_R liegt fest an hand_r, die Finger krümmen sich in der
# Essential-Haltung anders. Messen: Finger-Sockel gegen Fingerknochen (zielend, gespannt), dazu Sehnen-Ende und Pfeil-Kerbe
def finger_mass(label):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        f = m.get_socket_location("AshString_R")
        out = {}
        for b in ("hand_r", "index_01_r", "index_02_r", "index_03_r", "middle_01_r", "middle_02_r", "middle_03_r", "thumb_03_r"):
            if m.does_socket_exist(b):
                out[b] = round((m.get_socket_location(b) - f).length(), 1)
        mitte = (m.get_socket_location("index_02_r") + m.get_socket_location("middle_02_r")) * 0.5
        rel = m.get_socket_transform("middle_02_r", unreal.RelativeTransformSpace.RTS_WORLD).inverse_transform_location(mitte)
        relf = m.get_socket_transform("middle_02_r", unreal.RelativeTransformSpace.RTS_WORLD).inverse_transform_location(f)
        sehne = sk.get_socket_location("sehne") if sk else None
        print(f"{TAG} Finger {label}: Abstand AshString_R zu {out}; Mitte index_02/middle_02 im Raum von middle_02_r ({rel.x:.1f}, {rel.y:.1f}, {rel.z:.1f}), "
              f"AshString_R dort ({relf.x:.1f}, {relf.y:.1f}, {relf.z:.1f}); Sehnen-Ende zu AshString_R {(sehne - f).length() if sehne else -1:.1f} cm, zur Fingermitte {(sehne - mitte).length() if sehne else -1:.1f} cm, Zustand {zustand()}")
    return fn


if PART == "finger_mass":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (8.3, zustand_ist("bereit", 1)),
             (8.5, rechts(False)), (9.9, finger_mass("zielend")), (10.0, links(False)), (11.3, finger_mass("gespannt")), (11.4, links(True)), (11.9, rechts(True)), (12.3, None)]


# S7even 19.10. abends: „kurz bevor er voll geladen ist, ein Fehler in der Animation“ – Zughand-Tempo je Bild ab dem Spannbeginn (1,5 s)
if PART in ("spann_zuck", "spann_zuck_neigung0"):
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (8.3, zustand_ist("bereit", 1))] +             ([(8.4, kamera_neigung(0))] if PART.endswith("neigung0") else []) + [(8.5, rechts(False)), (9.8, links(False))] + [(9.8 + i / 60.0, zuck_probe) for i in range(1, 100)] + [(11.6, zuck_auswerten), (11.7, links(True)), (12.2, rechts(True)), (12.6, None)]


# S7even 19.10. abends: „ohne Munition soll auch die Linksklick-Kombo nicht gehen“ – Startinventar ohne Pfeile: Linksklick -> bleibt 1, kein Schlag;
# mit Pfeilen -> Zustand 5 (Schuss-Kombo)
def schlag_ist(label, soll_min, soll_max):
    def fn():
        k = next((c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshKampf"), None)
        s = k.get_editor_property("Schlag") if k else -1
        print(f"{TAG} Schlag {label}: {s}, Zustand {zustand()}")
        if not (soll_min <= s <= soll_max):
            err(f"{label}: Schlag {s}, erwartet {soll_min}..{soll_max}")
    return fn


if PART == "kombo_ohne_pfeile":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow")), (8.3, zustand_ist("bereit", 1)), (8.35, ohne_pfeile),
             (8.5, links(False)), (8.55, links(True)), (9.1, zustand_ist("ohne Pfeile nach Linksklick", 1)), (9.15, schlag_ist("ohne Pfeile", 0, 0)),
             # seit 3cece8d47 (Langbogen-Sitzung): kommen Pfeile dazu, zieht die Figur erst einen (Zustand 6, ErstladenAb 1,6 s) -> Klick erst danach
             (9.3, geben("Ammo_Arrow_Wood", 5)), (12.3, links(False)), (12.35, links(True)), (12.7, zustand_ist("mit Pfeilen nach Linksklick", 5)), (12.75, schlag_ist("mit Pfeilen", 16, 18)),
             (15.2, None)]


# S7even 19.10. abends (Bild): „die Spitze soll immer über die Hand bzw. den Finger gehen, das Ende auf die Sehne“ – Lage des Zeigefingers der
# Bogenhand (index_01_l/index_02_l) zur Pfeilachse; Bogen-Hochachse aus den Sehnen-Enden (Sockel am Skelett-Bogen) oder Modell-Ausdehnung
def rest_mass(label):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        sm = pf.get_editor_property("static_mesh"); b = sm.get_bounding_box(); xf = pf.get_world_transform()
        spitze, kerbe = xf.transform_location(unreal.Vector(b.max.x, 0, 0)), xf.transform_location(unreal.Vector(b.min.x, 0, 0))
        achse = (spitze - kerbe).normal()
        i1, i2, hl = m.get_socket_location("index_01_l"), m.get_socket_location("index_02_l"), m.get_socket_location("hand_l")
        th = m.get_socket_location("thumb_02_l")
        fin = m.get_socket_location("AshString_R")
        # Bogen-Hochachse: Verbindung der Wurfarm-Enden (Bounds des Skelett-Bogens, längste Achse)
        bb = sk.get_editor_property("skeletal_mesh_asset").get_bounds() if sk else None
        ext = (bb.box_extent if bb else unreal.Vector(0, 0, 0))
        lang = max(("x", ext.x), ("y", ext.y), ("z", ext.z), key=lambda e: e[1])[0]
        rot = sk.get_world_rotation() if sk else unreal.Rotator()
        hoch = {"x": unreal.MathLibrary.get_forward_vector(rot), "y": unreal.MathLibrary.get_right_vector(rot), "z": unreal.MathLibrary.get_up_vector(rot)}[lang]
        if hoch.z < 0: hoch = hoch * -1.0
        def naechst(pkt):
            return kerbe + achse * (pkt - kerbe).dot(achse)
        for n, pkt in (("index_01_l", i1), ("index_02_l", i2), ("hand_l", hl), ("thumb_02_l", th)):
            d = pkt - naechst(pkt)
            print(f"{TAG} Auflage {label}: {n} {d.length():.1f} cm von der Pfeilachse, davon hoch {d.dot(hoch) * -1:.1f} cm (positiv = Achse liegt über dem Punkt)")
        mitte = (i1 + i2) * 0.5
        soll = mitte + hoch * 2.0
        xf1 = m.get_socket_transform("index_01_l", unreal.RelativeTransformSpace.RTS_WORLD)
        rel = xf1.inverse_transform_location(soll)
        quer = unreal.MathLibrary.cross_vector_vector(hoch, achse).normal()
        if quer.dot(pawn().get_actor_right_vector()) < 0: quer = quer * -1.0
        q_rel = xf1.inverse_transform_direction(quer)
        auf = m.get_socket_location("AshArrowRest_L") if m.does_socket_exist("AshArrowRest_L") else soll
        print(f"{TAG} Auflage {label}: Querachse nach rechts (Figur) im Raum von index_01_l ({q_rel.x:.3f}, {q_rel.y:.3f}, {q_rel.z:.3f}); Auflage-Sockel zum Bogen-Nullpunkt quer {(auf - it.get_actor_location()).dot(quer):+.1f} cm (positiv = rechts vom Bogen)")
        print(f"{TAG} Auflage {label}: Soll-Auflage = Mitte index_01/02 + 2 cm hoch, im Raum von index_01_l ({rel.x:.2f}, {rel.y:.2f}, {rel.z:.2f}); "
              f"Finger->Soll {(soll - fin).length():.0f} cm, Finger->Bogen-Nullpunkt {(it.get_actor_location() - fin).length():.0f} cm, Hochachse {lang} {hoch}, Zustand {zustand()}")
    return fn


if PART == "rest_mass":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (8.3, zustand_ist("bereit", 1)),
             (8.5, rechts(False)), (9.9, rest_mass("zielend")), (10.0, links(False)), (11.3, rest_mass("gespannt")), (11.4, links(True)), (11.9, rechts(True)), (12.3, None)]


# Unbekannter Teil -> abbrechen, bevor Standardwerte verändert werden oder Play startet (17.10.: ein Lauf ohne STEPS hing, sein Aufräumen
# lief nie, ZeitlupeFaktor 1,0 blieb am Bogen-Bauteil stehen und wurde später mitgespeichert)

# S7even 19.10. spät (Video): „kurz nach dem Schuss, nach dem Pfeil-Auflegen buggt etwas“ – Figur dreht sich beim Nachladen ~0,5 s weg und springt
# zurück. Messhilfe: nach dem Schuss alle 0,05 s Zustand, Gier der Figur, der Kamera, des Beckens und der Brust, laufende Montagen
def nl_probe():
    p = pawn(); m = p.get_editor_property("mesh"); ai = m.get_anim_instance()
    ms = []
    for sl in ("UpperBody", "FullBody", "DefaultSlot", "StateSlot"):
        try:
            mo = ai.get_current_active_montage()
            if mo:
                ms.append(mo.get_name()); break
        except Exception:
            pass
    extra = {}
    try:
        mo = ai.get_current_active_montage()
        extra["pos"] = round(ai.montage_get_position(mo), 2) if mo else None
        extra["alpha"] = round(ai.get_editor_property("AshZielAlpha"), 2)
        extra["nachl"] = ai.get_editor_property("AshBogenNachladen")
        extra["gesp"] = ai.get_editor_property("AshBogenGespannt")
        extra["hand_r"] = [round(v) for v in m.get_socket_location("hand_r").to_tuple()]
    except Exception as e:
        extra["fehler"] = str(e)[:60]
    st.setdefault("nl", []).append((round(unreal.SystemLibrary.get_game_time_in_seconds(world()), 2), zustand()[0], round(p.get_actor_rotation().yaw),
                                    round(p.get_control_rotation().yaw), round(m.get_socket_rotation("pelvis").yaw), round(m.get_socket_rotation("spine_03").yaw), ms, extra))


def nl_auswerten():
    L = st.pop("nl", [])
    t0 = L[0][0] if L else 0
    for t, z, ay, cy, py, sy, ms, ex in L:
        print(f"{TAG} NL t={t - t0:.2f} Zustand {z} Figur {ay} Kamera {cy} Becken {py} Brust {sy} Montage {ms} {ex}")
    gier = [a for _, _, a, _, _, _, _, _ in L]
    if gier and max(gier) - min(gier) > 15:
        err(f"Figur dreht sich nach dem Schuss um {max(gier) - min(gier)}° (Gier {min(gier)}..{max(gier)})")
    # Brust-Sprung zwischen zwei Proben (Lücke ohne Montage zeigte die Grundhaltung: 130 -> -69 in einem Bild)
    brust = [(t, sy) for t, _, _, _, _, sy, _, _ in L]
    for (t0_, a), (t1_, b) in zip(brust, brust[1:]):
        d = abs((b - a + 180) % 360 - 180)
        if d > 90:
            err(f"Brust springt bei t={t1_ - t0:.2f} s um {d}° ({a} -> {b}): Lücke zwischen Nachlade-Clip und Ziel-Schleife (NachladenDauer)")


if PART == "nachladen_diag":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (8.3, zustand_ist("bereit", 1)),
             (8.5, rechts(False)), (9.9, links(False)), (11.3, links(True))] + [(11.3 + i * 0.05, nl_probe) for i in range(0, 24)] +             [(12.5 + i * 0.016, nl_probe) for i in range(0, 50)] + [(13.4, nl_auswerten), (13.5, rechts(True)), (13.9, None)]



# S7even 19.10. spät: „beim ersten Ziehen und Zielen fehlt der Pfeil“ – Bauteil Arrow am Bogen muss gesenkt (1) und zielend (2) sichtbar sein, ohne Schuss
def pfeil_sichtbar(label):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        if not pf:
            err(f"{label}: kein Pfeil-Bauteil am Bogen ({it.get_name() if it else None})"); return
        sicht = pf.is_visible() and not pf.get_editor_property("hidden_in_game")
        bk = pawn().get_editor_property("AshBogen")
        print(f"{TAG} Pfeil {label}: sichtbar {sicht}, Modell {pf.get_editor_property('static_mesh').get_name() if pf.get_editor_property('static_mesh') else None}, "
              f"PfeilAn {bk.get_editor_property('PfeilAn')}, Zustand {zustand()}")
        if not sicht:
            err(f"{label}: Pfeil am Bogen nicht sichtbar")
    return fn


if PART == "pfeil_erst":   # Bogen wählbar: pfeil_erst Ash_Bow_Legend
    PE_BOGEN = next((a for a in sys.argv[2:] if a in BOGEN_REIHEN), "Weapon_Bow")
    # 19.10. spät: nach dem Ziehen lädt die Figur erst einen Pfeil (Zustand 6, ~0,8 s) – darum erst ab 9,5 s prüfen
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip(PE_BOGEN)), (10.0, zustand_ist("bereit", 1)),
             (10.1, pfeil_sichtbar("gesenkt")), (10.2, rechts(False)), (10.7, pfeil_sichtbar("zielend früh")), (11.6, pfeil_sichtbar("zielend")),
             (11.8, rechts(True)), (12.5, pfeil_sichtbar("gesenkt danach")), (12.7, None)]   # Erstladen 8,75–9,5 s

if PART == "pfeil_erst_schnell":   # sofort nach dem Ziehen zielen (wie S7even: Bogen ziehen und gleich aimen)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (6.7, rechts(False)),
             (9.5, pfeil_sichtbar("zielend nach dem Ziehen")), (10.3, pfeil_sichtbar("zielend spät")), (10.5, rechts(True)), (11.2, pfeil_sichtbar("gesenkt danach")), (11.4, None)]


# S7even 19.10. spät: nach dem Ziehen des Bogens erst Pfeil ziehen und einlegen (Nachlade-Clip), vorher kein Schuss
def el_auswerten():
    # Spur statt fester Zeiten (der Zieh-Clip endet je Lauf 6,6–7,0 s): erst Zustand 6 mit verstecktem Pfeil, dann 1 mit Pfeil; die Klicks bei
    # 7,0/7,2 s dürfen während des Ladens weder spannen (3/4) noch schlagen (5)
    L = st.pop("el", [])
    sechs = [x for x in L if x[1] == 6]
    if not sechs:
        err(f"nach dem Ziehen kein Nachladen (Zustände {[x[1] for x in L]})"); return
    if sechs[0][3]:
        err("Pfeil beim Start des Ladens schon sichtbar")
    erst6 = L.index(sechs[0])
    danach = [x for x in L[erst6:] if x[1] != 6]
    if not danach or danach[0][1] != 1 or danach[0][2] or not danach[0][3]:
        err(f"nach dem Laden erwartet Zustand 1, LadenNoetig aus, Pfeil sichtbar – ist {danach[0] if danach else None}")
    if any(x[1] in (3, 4, 5, 7) for x in L):
        err(f"Linksklick während des Ladens hat gespannt/geschlagen (Zustände {[x[1] for x in L]})")
    if sechs[0][0] < 8.0:
        err(f"Laden begann bei {sechs[0][0]} s, noch während des Zieh-Clips (ErstladenAb 1,6 s nach dem Bogen-in-die-Hand ~6,9 s)")
    print(f"{TAG} Erstladen: Laden {sechs[0][0]}–{sechs[-1][0]}, Pfeil ab {next((x[0] for x in L if x[1] == 6 and x[3]), None)}, danach {danach[0] if danach else None}")


def el_probe(label):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        bk = pawn().get_editor_property("AshBogen")
        if not bk or not it:
            return
        sicht = bool(pf) and pf.is_visible() and not pf.get_editor_property("hidden_in_game")
        st.setdefault("el", []).append((label, zustand()[0], bk.get_editor_property("LadenNoetig"), sicht))
    return fn


if PART == "erstladen":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow"))] +             [(6.6 + i * 0.05, el_probe(round(6.6 + i * 0.05, 2))) for i in range(76)] +             [(7.0, links(False)), (7.1, links(True)), (8.7, links(False)), (8.8, links(True)), (10.5, el_auswerten), (10.7, None)]   # Klicks beim Ziehen und beim Laden (ErstladenAb 1,6 -> Laden ~8,5–9,3 s)



# S7even 19.10. spät: „kurzer Glitch beim Erstladen, wahrscheinlich im Animations-Übergang“ – Hände und Brust alle 16 ms um den Lade-Einstieg
def eg_probe():
    m = pawn().get_editor_property("mesh")
    bk = pawn().get_editor_property("AshBogen")
    ai = m.get_anim_instance()
    try:
        w = round(ai.blueprint_get_slot_montage_local_weight("UpperBody"), 2)
        li = ai.get_linked_anim_graph_instance_by_tag("AshJessSchicht") or ai
        z2 = {k: li.get_editor_property(k) for k in ("AshUseStanceLayer", "AshStanceVorher", "AshHaltung", "AshHasItem", "AshPaketDirekt")}
        z2["alpha"] = round(ai.get_editor_property("AshZielAlpha"), 2)
        mo = ai.get_current_active_montage()
        z2["montage"] = ai.is_any_montage_playing(); z2["gew"] = w; z2["mo"] = mo.get_name() if mo else None
        z2["pos"] = round(ai.montage_get_position(mo), 3) if mo else None
        z2["rate"] = round(ai.montage_get_play_rate(mo), 2) if mo else None
        z2["blend"] = round(ai.montage_get_blend_time(mo), 2) if mo else None
    except Exception as e:
        z2 = {"fehler": str(e)[:50]}
    st.setdefault("eg2", []).append((round(unreal.SystemLibrary.get_game_time_in_seconds(world()), 2), z2))
    st.setdefault("eg", []).append((unreal.SystemLibrary.get_game_time_in_seconds(world()), bk.get_editor_property("Zustand"),
                                    m.get_socket_location("hand_r"), m.get_socket_location("hand_l"), round(m.get_socket_rotation("spine_03").yaw)))


def eg_auswerten():
    L = st.pop("eg", [])
    out = []
    for (t0, z0, r0, l0, s0), (t1, z1, r1, l1, s1) in zip(L, L[1:]):
        dt = max(t1 - t0, 1e-3)
        out.append((round(t1, 2), z1, round((r1 - r0).length() / dt), round((l1 - l0).length() / dt), abs((s1 - s0 + 180) % 360 - 180)))
    for t, z, vr, vl, ds in out:
        if vr > 150 or vl > 150 or ds > 20:
            print(f"{TAG} EG t={t} Zustand {z}: Zughand {vr} cm/s, Bogenhand {vl} cm/s, Brust {ds}°")
    spitze = max(out, key=lambda o: max(o[2], o[3])) if out else None
    if spitze:
        for t2, z2 in st.pop("eg2", []):
            if abs(t2 - spitze[0]) <= 0.2:
                print(f"{TAG} EG2 t={t2}: {z2}")
    print(f"{TAG} EG Spitze: {spitze} (t, Zustand, Zughand cm/s, Bogenhand cm/s, Brust °); Proben {len(out)}")
    # Übergänge (außerhalb des Nachlade-Clips, Zustand != 6) dürfen nicht springen; im Clip selbst ist der Griff zum Köcher schnell (700–1500 cm/s, Clip-Inhalt)
    ueb = [o for o in out if o[1] != 6]
    sp2 = max(ueb, key=lambda o: max(o[2], o[3])) if ueb else None
    print(f"{TAG} EG Übergänge (ohne Zustand 6): Spitze {sp2}")
    # Grenze: 400 cm/s; direkt nach dem Reload (Zustand 2, Ziel-Schleife blendet 0,25 s ein, der Reload-Clip bewegt die Zughand noch mit ~700) 800
    for o in ueb:
        if max(o[2], o[3]) > (800 if o[1] == 2 else 400):
            err(f"Hand springt am Übergang mit {max(o[2], o[3])} cm/s (t={o[0]}, Zustand {o[1]})"); break


if PART == "erstladen_glitch":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow"))] + \
            [(8.3 + i * 0.016, eg_probe) for i in range(110)] + [(10.2, eg_auswerten), (10.4, None)]



if PART == "zielaus_glitch":   # Vergleich: Senken nach normalem Zielen (rechte Taste los) – springen die Hände am Ende von ZielAus genauso?
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (11.5, rechts(True))] + \
            [(11.5 + i * 0.016, eg_probe) for i in range(80)] + [(13.0, eg_auswerten), (13.2, None)]



if PART == "nachladen_glitch":   # Vergleich: Nachladen nach einem Schuss (zielend gehalten) – dieselbe Hand-Messung wie erstladen_glitch
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (11.0, links(False)), (12.3, links(True))] +             [(12.3 + i * 0.016, eg_probe) for i in range(110)] + [(14.2, eg_auswerten), (14.3, rechts(True)), (14.6, None)]


# S7even 20.10. Handtest 5.3: ohne Pfeile ziehen, dann Pfeile geben – „er lädt nicht, hat den Pfeil auf einmal in der Hand“
def eo_auswerten(t_geben=10.0):
    L = st.pop("el", [])
    vor = [x for x in L if x[0] < t_geben]
    nach = [x for x in L if x[0] >= t_geben]
    if any(x[3] for x in vor):
        err(f"ohne Pfeile schon ein Pfeil sichtbar ({[x for x in vor if x[3]][:2]})")
    if not all(x[2] for x in vor):
        err("LadenNoetig fiel ohne Pfeile weg")
    sechs = [x for x in nach if x[1] == 6]
    if not sechs:
        err(f"nach der Pfeilgabe kein Laden (Zustände {sorted(set(x[1] for x in nach))}, Pfeil ab {next((x[0] for x in nach if x[3]), None)})")
    else:
        if sechs[0][3]:
            err("Pfeil beim Start des Ladens schon sichtbar")
        erst = next((x[0] for x in nach if x[3]), None)
        if erst is not None and erst < sechs[0][0]:
            err(f"Pfeil sichtbar ({erst}) vor dem Laden ({sechs[0][0]})")
        print(f"{TAG} Laden nach leerem Köcher: Pfeile bei {t_geben} s, Laden {sechs[0][0]}–{sechs[-1][0]}, Pfeil ab {erst}")


def eo_diag():
    bk = pawn().get_editor_property("AshBogen")
    ai = anim()
    mo = ai.get_current_active_montage()
    w = {k: bk.get_editor_property(k) for k in ("Zustand", "LadenNoetig", "HatteBogen", "LadenAb", "PfeilArt", "LetzteMontage")}
    try:
        w["waehlen"] = bk.call_method("BgPfeilWaehlen")
        w["menge_wood"] = bk.call_method("BgArtMenge", ("Ammo_Arrow_Wood",))
    except Exception as e:
        w["call"] = str(e)[:80]
    w["montage"] = mo.get_name() if mo else None
    w["t"] = round(unreal.GameplayStatics.get_time_seconds(world()), 2)
    print(f"{TAG} EO Diag {w}")


if PART == "erstladen_ohne":   # Pfeilgabe erzeugt einen Lade-Ruckler (~1 s), darum die Proben bis 16 s
    STEPS = [(6.0, setup), (6.2, an_platz), (6.5, equip("Weapon_Bow"))] + [(6.6 + i * 0.1, el_probe(round(6.6 + i * 0.1, 2))) for i in range(95)] + \
            [(10.0, geben("Ammo_Arrow_Wood", 5)), (16.3, eo_auswerten), (16.5, None)]
    STEPS.sort(key=lambda x: x[0])   # Schritte laufen in Listenreihenfolge, darum nach Zeit sortieren


def eo_spur(label):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        bk = pawn().get_editor_property("AshBogen")
        sicht = bool(pf) and pf.is_visible() and not pf.get_editor_property("hidden_in_game")
        print(f"{TAG} EO {label} t={unreal.GameplayStatics.get_time_seconds(world()):.2f} Zustand {bk.get_editor_property('Zustand') if bk else None} LadenNoetig {bk.get_editor_property('LadenNoetig') if bk else None} "
              f"Aktor {it.get_name() if it else None} Pfeil {sicht} Montage {montage_anim()} wood {menge('Ammo_Arrow_Wood')}")
    return fn


if PART == "nachladen_leer_diag":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 1)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (11.0, links(False)),
             (12.3, links(True)), (13.5, rechts(True)), (15.5, eo_spur(15.5)), (16.0, geben("Ammo_Arrow_Wood", 5))] +             [(16.05 + i * 0.25, eo_spur(round(16.05 + i * 0.25, 2))) for i in range(20)] + [(21.5, None)]


if PART == "nachladen_leer":   # S7evens Weg zu 5.3: einen Pfeil, verschießen, Bogen senken, dann Pfeile geben -> erst Reload-Clip, dann Pfeil
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 1)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (11.0, links(False)),
             (12.3, links(True)), (13.5, rechts(True))] + [(14.0 + i * 0.1, el_probe(round(14.0 + i * 0.1, 2))) for i in range(75)] + \
            [(16.0, geben("Ammo_Arrow_Wood", 5)), (21.8, lambda: eo_auswerten(16.0)), (22.0, None)]
    STEPS.sort(key=lambda x: x[0])


# S7even 20.10. Handtest 5.1 + Befund 2: „kurz die Schieß-Animation vor dem Nachladen“, „beim ersten Ausrüsten zuckt er kurz“ –
# Montage-Wechsel, Zustand und Handtempo je Bild vom Ausrüsten bis nach dem Laden
def ed_probe():
    m = pawn().get_editor_property("mesh")
    bk = pawn().get_editor_property("AshBogen")
    ai = m.get_anim_instance()
    t = unreal.SystemLibrary.get_game_time_in_seconds(world())
    mo = ai.get_current_active_montage()
    name = (montage_anim() or (mo.get_name() if mo else None))
    try:
        li = ai.get_linked_anim_graph_instance_by_tag("AshJessSchicht") or ai
        halt = (li.get_editor_property("AshHaltung"), round(ai.get_editor_property("AshBogenYaw")), round(ai.get_editor_property("AshBogenPitch")), round(ai.get_editor_property("AshZielAlpha"), 2),
                round(ai.blueprint_get_slot_montage_local_weight("UpperBody"), 2), li.get_editor_property("AshUseStanceLayer"), ai.get_editor_property("AshBogen"),
                round(ai.blueprint_get_slot_montage_local_weight("StateSlot"), 2), round(ai.blueprint_get_slot_montage_local_weight("DefaultSlot"), 2))
    except Exception as e:
        halt = str(e)[:40]
    rs = unreal.RelativeTransformSpace.RTS_COMPONENT
    it = pawn().get_editor_property("UsableItemActor")
    try:
        bog = (it.get_actor_location() - m.get_socket_location("hand_l")).length() if it else None
        hol = [(c.get_name(), round((c.get_socket_location("AshGrip_Bow_Hunter") - m.get_socket_location("hand_l")).length())) for c in [m] if c.does_socket_exist("AshGrip_Bow_Hunter")]
        if "ed_clips" not in st:
            st["ed_clips"] = [c for c in (unreal.load_asset(f"/Game/Ash/Characters/Animations/Bewegung/MH/AS_{n}_Seq_MH") for n in ("Equip_BH-To-1H", "Equip_BH-To-2H", "Unequip_1H-To-BH", "Unequip_2H-To-BH")) if c]
            st["ed_clips"] += [c for c in (unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/MH/Archer/A_Ash_BowMove_IP_Equip_Quick"),) if c]
        spielt = [f"{c.get_name()[:22]}@{sl[:3]}" for c in st["ed_clips"] for sl in ("DefaultSlot", "UpperBody", "StateSlot") if ai.is_playing_slot_animation(c, sl)]
        halt = halt + (spielt, it.get_name() if it else None, round(bog) if bog is not None else None, it.get_attach_parent_actor().get_name() if it and it.get_attach_parent_actor() else None,
                       it.get_editor_property("root_component").get_attach_socket_name() if it else None)
    except Exception as e:
        halt = halt + (str(e)[:60],)
    st.setdefault("ed", []).append((t, bk.get_editor_property("Zustand") if bk else None, name, round(ai.montage_get_position(mo), 2) if mo else None,
                                    m.get_socket_transform("hand_r", rs).translation, m.get_socket_transform("hand_l", rs).translation, halt))


def ed_auswerten():
    L = st.pop("ed", [])
    letzt = None
    for a, b in zip(L, L[1:]):
        dt = max(b[0] - a[0], 1e-3)
        vr, vl = round((b[4] - a[4]).length() / dt), round((b[5] - a[5]).length() / dt)
        k = (b[1], b[2], b[6])
        if k != letzt or vr > 300 or vl > 300 or 6.85 <= b[0] <= 7.25:
            hl, hr = b[5], b[4]
            print(f"{TAG} ED t={b[0]:.2f} Zustand {b[1]} Montage {b[2]}@{b[3]} Haltung/Item/ZielAlpha/UpperBody {b[6]} | Zughand {vr} Bogenhand {vl} cm/s"
                  f" | hand_l ({hl.x:.1f},{hl.y:.1f},{hl.z:.1f}) hand_r ({hr.x:.1f},{hr.y:.1f},{hr.z:.1f})")
            letzt = k
    print(f"{TAG} ED Proben {len(L)}")


if PART == "erstladen_diag":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow"))] + \
            [(6.3 + i * 0.016, ed_probe) for i in range(245)] + [(10.3, ed_auswerten), (10.5, None)]
    STEPS.sort(key=lambda x: x[0])


# S7even 20.10. Befund 1: zielen, kurz links klicken (unter MinSpann) -> kein Schuss, Pfeil bleibt eingelegt
if PART == "pfeil_kurzklick":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (11.0, pfeil_sichtbar("zielend vor dem Klick")),
             (11.2, links(False)), (11.3, links(True)), (11.9, pfeil_sichtbar("zielend nach kurzem Klick")), (12.5, pfeil_sichtbar("zielend 1,2 s danach")),
             (12.7, rechts(True)), (13.5, pfeil_sichtbar("gesenkt danach")), (13.7, None)]


# S7even 20.10. Handtest 5.17: Kombo-Sehne löst an der Schuss-Marke (ABP_AshBogenBiegen Zieht fällt nach SchussGetan)
def ks_probe(label):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        bk = pawn().get_editor_property("AshBogen")
        ai = sk.get_anim_instance() if sk else None
        st.setdefault("ks", []).append((label, bk.get_editor_property("SchussRolle"), bk.get_editor_property("SchussGetan"), round(ai.get_editor_property("Zieht"), 2) if ai else None))
    return fn


def ks_auswerten():
    L = st.pop("ks", [])
    t0 = next((x[0] for x in L if x[2]), None)
    if t0 is None:
        err(f"kein Abschuss in der Kombo (Rollen {sorted(set(x[1] for x in L))})"); return
    vor = [x for x in L if x[0] < t0 and x[1] > 0]
    nach = [x for x in L if x[0] >= t0 + 0.3 and x[0] < t0 + 0.6]
    zmax = max((x[3] or 0) for x in vor) if vor else 0
    znach = max((x[3] or 0) for x in nach) if nach else None
    print(f"{TAG} Kombo-Sehne: Abschuss bei {t0}, Zieht vorher max {zmax}, 0,3–0,6 s danach max {znach}")
    if zmax < 0.5:
        err(f"Sehne vor dem Abschuss nicht an der Hand (Zieht max {zmax})")
    if znach is None or znach > 0.3:
        err(f"Sehne nach dem Abschuss noch gezogen (Zieht {znach})")


if PART == "kombo_sehne":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (10.0, links(False)), (10.1, links(True))] +             [(10.0 + i * 0.03, ks_probe(round(10.0 + i * 0.03, 2))) for i in range(60)] + [(12.0, ks_auswerten), (12.2, None)]
    STEPS.sort(key=lambda x: x[0])


# S7even 20.10. E2 „Schweif: hat sich nichts geändert“: Schweif-Bauteil (Partikel) am zuletzt verschossenen Pfeil, gezielt und Kombo
def schweif_probe(label):
    def fn():
        bk = pawn().get_editor_property("AshBogen")
        pf = bk.get_editor_property("LetzterPfeil")
        if not pf:
            err(f"Schweif {label}: kein LetzterPfeil"); return
        ps = pf.get_components_by_class(unreal.ParticleSystemComponent)
        ns = pf.get_components_by_class(unreal.NiagaraComponent) if hasattr(unreal, "NiagaraComponent") else []
        namen = [c.get_editor_property("template").get_name() if c.get_editor_property("template") else "?" for c in ps]
        try:
            print(f"{TAG} Schweif {label}: SchweifFX am Bauteil {bk.get_editor_property('SchweifFX')}, MuendungFX {bk.get_editor_property('MuendungFX')}, Wurzel {pf.get_editor_property('root_component')}")
            sb = bk.get_editor_property("SchweifBauteil")
            ok2 = bool(sb) and unreal.SystemLibrary.is_valid(sb)
            print(f"{TAG} Schweif {label}: Rückgabe des Knotens {sb.get_name() if sb else None}, gültig {ok2}, Besitzer {sb.get_owner().get_name() if ok2 and sb.get_owner() else None}, "
                  f"Eltern {sb.get_attach_parent().get_name() if ok2 and sb.get_attach_parent() else None}, Vorlage {sb.get_editor_property('template').get_name() if ok2 and sb.get_editor_property('template') else None}")
            if ok2 and sb.get_attach_parent() and sb.get_attach_parent().get_owner() == pf:
                return
        except Exception as e:
            print(f"{TAG} Schweif {label}: Rückgabe ? {e}")
        print(f"{TAG} Schweif {label}: Pfeil {pf.get_name()}, Partikel {namen}, Niagara {len(ns)}, Lage {pf.get_actor_location()}")
        if not any("Trail" in n for n in namen):
            err(f"Schweif {label}: kein P_Trail am Pfeil ({namen})")
    return fn


if PART == "schweif_mass":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (10.6, links(False)), (12.0, links(True)),
             (12.1, schweif_probe("gezielt")), (12.4, rechts(True)), (14.0, links(False)), (14.1, links(True)), (14.5, schweif_probe("Kombo")), (15.5, None)]


def schweif_versuch():
    # Versuch: Schweif aus Python am zuletzt verschossenen Pfeil anhängen (ohne AutoDestroy) – bleibt er, liegt es am Blueprint-Knoten
    bk = pawn().get_editor_property("AshBogen")
    pf = bk.get_editor_property("LetzterPfeil")
    ps = unreal.load_asset("/Game/Vendor/EssentialBowAndArrow/Demo/Particles/P_Trail")
    c = unreal.GameplayStatics.spawn_emitter_attached(ps, pf.get_editor_property("root_component"), "None", unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1),
                                                      unreal.AttachLocation.SNAP_TO_TARGET, False)
    st["schweif_c"] = c
    print(f"{TAG} Schweif-Versuch: Bauteil {c.get_name() if c else None}, aktiv {c.is_active() if c else None}, Pfeil {pf.get_name()}, "
          f"Liste am Pfeil {[x.get_name() for x in pf.get_components_by_class(unreal.ParticleSystemComponent)]}, Besitzer {c.get_owner().get_name() if c and c.get_owner() else None}, Eltern {c.get_attach_parent().get_name() if c and c.get_attach_parent() else None}")


def schweif_nachsehen():
    c = st.get("schweif_c")
    bk = pawn().get_editor_property("AshBogen")
    pf = bk.get_editor_property("LetzterPfeil")
    ok = bool(c) and unreal.SystemLibrary.is_valid(c)
    print(f"{TAG} Schweif-Versuch 0,5 s später: Bauteil gültig {ok}, aktiv {c.is_active() if ok else None}, am Pfeil {[x.get_name() for x in pf.get_components_by_class(unreal.ParticleSystemComponent)] if pf else None}, Pfeil gültig {bool(pf) and unreal.SystemLibrary.is_valid(pf)}")


def himmel():
    pc = pawn().get_controller()
    r = pc.get_control_rotation(); pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=35.0, yaw=r.yaw))


if PART == "schweif_bild":   # Pfeil in den Himmel, Bilder im Flug (Schweif sichtbar?)
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (10.3, himmel), (10.6, links(False)), (12.0, links(True)),
             (12.12, bild("Schweif_gezielt_1")), (12.3, bild("Schweif_gezielt_2")), (12.6, rechts(True)), (13.5, himmel), (14.0, links(False)), (14.1, links(True)), (14.55, bild("Schweif_kombo_1")), (14.75, bild("Schweif_kombo_2")), (15.5, None)]


if PART == "schweif_seite":   # gezielter Schuss von der Seite: Schweif bei vollem Tempo sichtbar?
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (10.6, links(False)), (12.0, seitenkamera), (12.05, links(True)),
             (12.12, bild("Schweif_seite_1")), (12.2, bild("Schweif_seite_2")), (12.6, rechts(True)), (13.5, None)]


def schweif_zaehl(label):
    def fn():
        pfe = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor) if "AshPfeil_C" in a.get_class().get_name()]
        for pf in pfe:
            if "+0.1" in label or "+0.4" in label:
                print(f"{TAG} Zaehl {label}: Modelle " + str([(m.get_name(), m.get_editor_property("static_mesh").get_name() if m.get_editor_property("static_mesh") else None, m.get_attach_parent().get_name() if m.get_attach_parent() else None) for m in pf.get_components_by_class(unreal.StaticMeshComponent)]))
            for c in pf.get_components_by_class(unreal.ParticleSystemComponent):
                print(f"{TAG} Zaehl {label}: {pf.get_name()} Tempo {pf.get_velocity().length():.0f} aktiv {c.is_active()} Partikel {c.get_num_active_particles()} Vorlage {c.get_editor_property('template')} sichtbar {c.is_visible()} Eltern {c.get_attach_parent().get_name() if c.get_attach_parent() else None} versteckt {pf.get_editor_property('hidden')}")
    return fn


if PART == "schweif_zaehl":   # gezielt und Kombo: lebt der Schweif, wie viele Teilchen?
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (10.6, links(False)), (12.0, links(True))] +             [(12.0 + 0.1 * i, schweif_zaehl(f"gezielt +{0.1*i:.1f}")) for i in range(1, 8)] + [(12.8, rechts(True)), (13.5, links(False)), (13.6, links(True))] +             [(13.6 + 0.1 * i, schweif_zaehl(f"kombo +{0.1*i:.1f}")) for i in range(1, 10)] + [(15.0, None)]


# S7even 21.10. abends: „Pfeil schlägt immer etwas links vom Ziel ein“ – Zielpunkt der Kamera (Fadenkreuz) gegen Einschlag messen
def tm_ziel():
    cm = unreal.GameplayStatics.get_player_camera_manager(world(), 0)
    zo, zr = cm.get_camera_location(), cm.get_camera_rotation()
    fern = zo + unreal.MathLibrary.get_forward_vector(zr) * 10000.0
    h = unreal.SystemLibrary.line_trace_single(world(), zo, fern, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pawn()], unreal.DrawDebugTrace.NONE, True)
    ziel = h.to_tuple()[4] if h.to_tuple()[0] else fern
    st["tm"] = {"zo": zo, "rechts": unreal.MathLibrary.get_right_vector(zr), "oben": unreal.MathLibrary.get_up_vector(zr), "vor": unreal.MathLibrary.get_forward_vector(zr), "ziel": ziel, "lage": []}
    unreal.SystemLibrary.draw_debug_sphere(world(), ziel, 15.0, 12, unreal.LinearColor(0, 1, 0, 1), 15.0, 2.0)
    try:
        vp = unreal.WidgetLayoutLibrary.get_viewport_size(world())
        for w in unreal.ObjectIterator(unreal.UserWidget):
            if "HUD" not in w.get_class().get_name() or not w.is_in_viewport():
                continue
            try:
                ci = w.get_editor_property("CrosshairImage")
            except Exception:
                continue
            sl = ci.get_editor_property("slot"); an = sl.get_anchors(); al = sl.get_alignment(); po = sl.get_position(); sz = sl.get_size()
            print(f"{TAG} TM Fadenkreuz {w.get_class().get_name()}: sichtbar {ci.get_visibility()} / gezeichnet {ci.is_visible()}, Anker {an.minimum.x:.2f}/{an.minimum.y:.2f}-{an.maximum.x:.2f}/{an.maximum.y:.2f}, Ausrichtung {al.x:.2f}/{al.y:.2f}, Versatz {po.x:.0f}/{po.y:.0f}, Größe {sz.x:.0f}x{sz.y:.0f}, Viewport {vp.x:.0f}/{vp.y:.0f}")
    except Exception as e:
        print(f"{TAG} TM Fadenkreuz ? {e}")
    print(f"{TAG} TM Zielpunkt der Kamera {[round(c) for c in ziel.to_tuple()]}, Entfernung {(ziel - zo).length():.0f} cm, Kamera-Gier {zr.yaw:.1f} Figur-Gier {pawn().get_actor_rotation().yaw:.1f}")


def tm_flug():
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if "AshPfeil_C" in a.get_class().get_name():
            st["tm"]["lage"].append(a.get_actor_location())
            if len(st["tm"]["lage"]) == 1:
                v = a.get_velocity(); d = st["tm"]["ziel"] - a.get_actor_location(); tm = st["tm"]
                vn = v / max(v.length(), 1.0); dn = d / max(d.length(), 1.0)
                print(f"{TAG} TM Start {[round(c) for c in a.get_actor_location().to_tuple()]} (rechts von der Kamera {(a.get_actor_location() - tm['zo']).dot(tm['rechts']):.0f} cm), Tempo {v.length():.0f}; Abweichung der Flugrichtung vom Weg Start→Ziel: seitlich {unreal.MathLibrary.degrees_to_radians(0) + (vn - dn).dot(tm['rechts']) * 57.3:.2f}° (minus = links), hoch {(vn - dn).dot(tm['oben']) * 57.3:.2f}°")


def tm_ende():
    tm = st["tm"]; ende = None
    stk = steckende()
    if stk:
        ende = stk[-1].get_actor_location(); quelle = "steckender Pfeil"
    elif tm["lage"]:
        ende = tm["lage"][-1]; quelle = f"letzte Pfeil-Lage ({len(tm['lage'])} Proben)"
    if not ende:
        err("TM kein Einschlag gefunden"); return
    d = ende - tm["ziel"]
    print(f"{TAG} TM Einschlag {[round(c) for c in ende.to_tuple()]} ({quelle}); gegen Zielpunkt: seitlich {d.dot(tm['rechts']):+.0f} cm (minus = links), hoch {d.dot(tm['oben']):+.0f} cm, tief {d.dot(tm['vor']):+.0f} cm")


if PART == "treffer_mitte":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (10.3, lambda: blick(-6.0)()), (10.6, links(False)), (11.9, tm_ziel), (12.02, links(True))] +             [(12.02 + 0.04 * i, tm_flug) for i in range(1, 40)] + [(11.96, lambda: unreal.SystemLibrary.execute_console_command(world(), "Shot showui")), (14.0, tm_ende), (14.1, rechts(True)), (14.5, None)]
    STEPS.sort(key=lambda x: x[0])


# S7even 21.10. abends (Bild): Zielpunkt auf dem Kopf des Banditen, Pfeil zieht links vorbei? Kamera-Strahl und Einschlag je Schuss
def tk_strahl(label):
    def fn():
        cm = unreal.GameplayStatics.get_player_camera_manager(world(), 0)
        zo, zr = cm.get_camera_location(), cm.get_camera_rotation()
        h = unreal.SystemLibrary.line_trace_single(world(), zo, zo + unreal.MathLibrary.get_forward_vector(zr) * 10000.0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pawn()], unreal.DrawDebugTrace.NONE, True).to_tuple()
        z = ziel("Kampf_Bandit_A"); kopf = z.get_editor_property("mesh").get_socket_location("head")
        st["tk0"] = len(steckende(z)); st["tkz"] = (z.get_actor_location(), zo, unreal.MathLibrary.get_right_vector(zr)); st["tk_alle0"] = len(steckende())
        print(f"{TAG} TK {label}: Strahl trifft {h[9].get_name() if h[0] and h[9] else 'nichts'} Knochen {h[11] if h[0] else '-'} in {h[3]:.0f} cm; Kopf des Banditen {(kopf - zo).length():.0f} cm weit, Strahl geht {(h[5] - kopf).dot(unreal.MathLibrary.get_right_vector(zr)) if h[0] else 0:+.0f} cm rechts / {(h[5].z - kopf.z) if h[0] else 0:+.0f} cm über dem Kopfknochen")
    return fn


def tk_flug():
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.Actor):
        if "AshPfeil_C" in a.get_class().get_name():
            st.setdefault("tk_flug", []).append(a.get_actor_location())


def tk_ergebnis(label):
    def fn():
        z = ziel("Kampf_Bandit_A"); sk = steckende(z)
        kopf = z.get_editor_property("mesh").get_socket_location("head"); fl = st.pop("tk_flug", [])
        if fl:
            naeh = min(fl, key=lambda l: (l - kopf).length()); d = naeh - kopf
            print(f"{TAG} TK {label}: Flug {len(fl)} Proben, nächste Probe zum Kopf {d.length():.0f} cm (x {d.x:+.0f} y {d.y:+.0f} z {d.z:+.0f}), letzte Probe {[round(c) for c in fl[-1].to_tuple()]}, Kopf {[round(c) for c in kopf.to_tuple()]}")
        neu = sk[st["tk0"]:] if len(sk) > st["tk0"] else []
        if neu:
            a = neu[-1]; d = a.get_actor_location() - st["tkz"][0]
            print(f"{TAG} TK {label}: TREFFER, Pfeil steckt am Knochen {a.get_attach_parent_socket_name()}, {d.dot(st['tkz'][2]):+.0f} cm rechts der Banditen-Mitte")
        else:
            alle = steckende(); kopf = z.get_editor_property("mesh").get_socket_location("head")
            wo = [(a.get_attach_parent_actor().get_name() if a.get_attach_parent_actor() else "frei", [round(c) for c in (a.get_actor_location() - kopf).to_tuple()]) for a in alle[-2:]]
            print(f"{TAG} TK {label}: KEIN Treffer am Banditen ({len(sk)} steckend wie vorher); steckende Pfeile gesamt {len(alle)}, die letzten (Halter, Lage relativ zum Kopf x/y/z) {wo}")
            if "15 m" in label:   # 8 m / 18 m nur Hinweis: die KI des Banditen bleibt an (IsEnabledAI nicht setzbar), er läuft los und greift an
                err(f"TK {label}: Pfeil hat den Banditen verfehlt")
    return fn


if PART == "treffer_kopf":
    # Zielkamera braucht nach dem Zielen ~1,5 s (sonst Strahl 20–30 cm daneben); Nachladen nach dem Schuss ~2 s -> 4,5 s je Schuss
    STEPS = [(6.0, setup), (6.5, equip("Weapon_Bow")), (7.5, geben("Ammo_Arrow_Wood", 16)), (7.6, bruch_figur(0.0)), (7.7, zaeh("Kampf_Bandit_A")), (8.0, rechts(False))]
    t = 10.5
    def bandit_vor(ab):
        # Bandit auf den freien Platz (an_platz, Blick +Y, 19 m frei) in ab cm vor die Figur stellen – am Kampfplatz steht ab 15 m eine Wand im Strahl
        def fn():
            an_platz(); z = ziel("Kampf_Bandit_A")
            z.set_actor_location(SPOT_PLAYER + unreal.Vector(0.0, ab, 0.0), False, True); z.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0), False)
            if z.get_editor_property("IsAlive"):
                z.call_method("ChangeHealth", (1000.0, False, None))
        return fn
    for label, kn, ab in (("Kopf 8 m", "head", 800.0), ("Kopf 15 m", "head", 1500.0), ("Brust 15 m", "spine_03", 1500.0), ("Kopf 18 m", "head", 1800.0)):
        STEPS += [(t, bandit_vor(ab)), (t + 0.1, zielen("Kampf_Bandit_A", kn)), (t + 0.15, links(False)), (t + 1.3, zielen("Kampf_Bandit_A", kn)), (t + 1.35, tk_strahl(label)),
                  (t + 1.4, links(True)), (t + 3.2, tk_ergebnis(label))] + [(t + 1.4 + 0.03 * k, tk_flug) for k in range(1, 30)]
        t += 4.5
    STEPS += [(t, rechts(True)), (t + 0.3, None)]
    STEPS.sort(key=lambda x: x[0])


if PART == "schweif_versuch":
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Weapon_Bow")), (10.0, rechts(False)), (10.6, links(False)), (12.0, links(True)),
             (12.05, schweif_versuch), (12.55, schweif_nachsehen), (12.8, rechts(True)), (13.2, None)]


# S7even 20.10. 5.19 „Bogen liegt beim Schlagen nicht ganz in der Hand – noch immer“: Bilder mitten in B1, B3, B4, B5 (Kette wie Teil schlag)
if PART == "schlag_bild":
    STEPS = [(6.0, setup), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Ash_Bow_Hunter")), (10.0, vor_puppe), (10.1, seitenkamera), (10.2, f_taste), (10.55, bild("Schlag_B1")),
             (10.7, f_taste), (11.5, f_taste), (11.9, bild("Schlag_B3")), (12.4, f_taste), (12.9, bild("Schlag_B4")), (13.4, f_taste), (14.0, bild("Schlag_B5")), (14.4, bild("Schlag_B5b")), (16.0, None)]


# S7even 20.10. 5.19 (Bild: Bogen hinter der Schulter, „verdreht zu stark den Körper“): Hand auf der Bogenachse? Lage des Bogen-Actors je Bild im Schlag
def sm_probe(label):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        bk = pawn().get_editor_property("AshBogen")
        k = pawn().get_editor_property("AshKampf")
        if not sk:
            return
        g, o, u = (sk.get_socket_location(n) for n in ("griff", "spitze_o", "spitze_u"))
        hl = m.get_socket_location("hand_l")
        ax = (o - u); L = ax.length(); ax = ax / L
        t = (hl - u).dot(ax)
        d = ((hl - u) - ax * t).length()
        rel = it.get_editor_property("root_component").get_editor_property("relative_location") if it else None
        if label == 10.1:
            print(f"{TAG} SM Ruhe: spitze_o höher als spitze_u um {o.z - u.z:.0f} cm; Griff-Sockel 'griff' {(g - u).dot(ax):.0f} cm über spitze_u")
        st.setdefault("sm", []).append((label, k.get_editor_property("Schlag") if k else None, round(bk.get_editor_property("SchlagVersatzAlpha"), 2), round(d, 1), round(t - (g - u).dot(ax), 1), round(L),
                                        [round(v, 1) for v in (rel.x, rel.y, rel.z)] if rel else None, round(m.get_socket_rotation("spine_03").yaw - pawn().get_actor_rotation().yaw)))
    return fn


def sm_auswerten(alle=True):
    L = st.pop("sm", [])
    for x in L:
        if alle or x[3] > 22:
            print(f"{TAG} SM t={x[0]} Schlag {x[1]} Alpha {x[2]} | Hand von der Bogenachse {x[3]} cm, längs {x[4]:+} cm vom Griff (Bogen {x[5]} cm) | Actor relativ {x[6]} | Brust gegen Figur {x[7]}°")
    je = {}
    for x in L:
        je.setdefault(x[1], []).append(x[3])
    print(f"{TAG} SM je Schlag: Hand von der Bogenachse min/max cm {{k: (min(v), max(v)) for k, v in je.items()}}")


def sd_probe(label):
    def fn():
        m = pawn().get_editor_property("mesh"); ai = m.get_anim_instance()
        rs = unreal.RelativeTransformSpace.RTS_COMPONENT
        import math
        def vorn(b):   # Vorwärtsrichtung des Knochens in der Waagerechten (Bauteil-Raum; Knochen-Y zeigt bei MH nach vorn-ähnlich – wir nehmen die Achse, die beim Becken am ehesten nach vorn (-Y Bauteil) zeigt)
            q = m.get_socket_transform(b, rs).rotation
            best = None
            for ax in (unreal.Vector(1, 0, 0), unreal.Vector(0, 1, 0), unreal.Vector(0, 0, 1), unreal.Vector(-1, 0, 0), unreal.Vector(0, -1, 0), unreal.Vector(0, 0, -1)):
                v = q.rotate_vector(ax); v.z = 0.0
                if best is None or abs(v.y) > abs(best.y):
                    best = v
            return best
        def gier(v):
            return math.degrees(math.atan2(v.x, -v.y))
        pv, sv, hv = vorn("pelvis"), vorn("spine_03"), vorn("head")
        w = {sl: round(ai.blueprint_get_slot_montage_local_weight(sl), 2) for sl in ("UpperBody", "DefaultSlot", "StateSlot")}
        print(f"{TAG} SD t={label} Montage {montage_anim()} Kanäle {w} | Becken {gier(pv):+.0f}° Brust {gier(sv):+.0f}° Kopf {gier(hv):+.0f}° gegen die Figur; Brust-Becken {((gier(sv) - gier(pv) + 180) % 360) - 180:+.0f}°")
    return fn


if PART == "schlag_drehung":   # S7even 20.10.: „beim Schlagen verdreht er zu stark den Körper“ – Becken gegen Brust im Spiel, Kanalgewichte
    STEPS = [(6.0, setup), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Ash_Bow_Hunter")), (10.0, vor_puppe), (10.1, sd_probe(0.0)), (10.2, f_taste)] +             [(10.2 + i * 0.1, sd_probe(round(i * 0.1, 1))) for i in range(1, 11)] + [(11.4, None)]
    STEPS.sort(key=lambda x: x[0])


if PART == "schlag_mass_kette":   # ganze Kette B1–B5 mit Standardkamera, Bilder 0,3 s nach jedem Druck
    STEPS = [(6.0, setup), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Ash_Bow_Hunter")), (10.0, vor_puppe), (10.2, f_taste), (10.5, bild("Kette_B1")), (10.7, f_taste), (11.3, bild("Kette_B2")),
             (11.5, f_taste), (12.1, bild("Kette_B3")), (12.4, f_taste), (12.9, bild("Kette_B4")), (13.4, f_taste), (14.0, bild("Kette_B5")), (14.5, bild("Kette_B5b"))] +             [(10.2 + i * 0.05, sm_probe(round(10.2 + i * 0.05, 2))) for i in range(96)] + [(15.3, lambda: sm_auswerten(False)), (15.6, None)]
    STEPS.sort(key=lambda x: x[0])


if PART == "schlag_mass":
    STEPS = [(6.0, setup), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip("Ash_Bow_Hunter")), (10.0, vor_puppe), (10.1, sm_probe(10.1)), (10.2, f_taste)] +             [(10.25 + i * 0.05, sm_probe(round(10.25 + i * 0.05, 2))) for i in range(22)] + [(11.4, sm_auswerten), (11.6, None)]
    STEPS.sort(key=lambda x: x[0])


# S7even 20.10. spät: „Handposition beim Zielen hat sich bei allen Bögen geändert“ – absolute Lage der Hände/Ellbogen/Kopf im Figurenraum beim Zielen
def zp_probe(label):
    def fn():
        m = pawn().get_editor_property("mesh")
        rs = unreal.RelativeTransformSpace.RTS_COMPONENT
        out = []
        for b in ("hand_l", "hand_r", "lowerarm_l", "lowerarm_r", "upperarm_l", "head", "spine_03"):
            t = m.get_socket_transform(b, rs); v = t.translation; r = t.rotation.rotator()
            out.append(f"{b} ({v.x:.0f},{v.y:.0f},{v.z:.0f}) R{r.roll:.0f}/P{r.pitch:.0f}/Y{r.yaw:.0f}")
        print(f"{TAG} ZP {label} Zustand {zustand()[0]}: " + " | ".join(out))
    return fn


def kant_probe(label):
    def fn():
        import math
        m, it, sk, pf = sh_bogen_teile()
        if not sk:
            return
        o, u, g = (sk.get_socket_location(n) for n in ("spitze_o", "spitze_u", "griff"))
        ax = (o - u); ax = ax / ax.length()
        # Neigung der Bogen-Längsachse gegen die Senkrechte, und Richtung der Kippung relativ zur Figur (rechts/links, vorn/hinten)
        p = pawn(); f = p.get_actor_forward_vector(); r = p.get_actor_right_vector()
        kant = math.degrees(math.acos(max(-1.0, min(1.0, abs(ax.z)))))
        print(f"{TAG} KANT {label}: Bogenachse {kant:.0f}° aus der Senkrechten (Spitze oben kippt {ax.dot(r) * (1 if ax.z >= 0 else -1):+.2f} nach rechts, {ax.dot(f) * (1 if ax.z >= 0 else -1):+.2f} nach vorn), Zustand {zustand()[0]}")
    return fn


if PART == "kant":
    K_BOGEN = next((a for a in sys.argv[2:] if a in BOGEN_REIHEN), "Ash_Bow_Hunter")
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip(K_BOGEN)), (10.0, kant_probe("gesenkt")), (10.1, rechts(False)), (11.6, kant_probe("zielend")),
             (11.7, links(False)), (13.2, kant_probe("gespannt")), (13.3, links(True)), (13.8, rechts(True)), (14.2, None)]


# S7even 20.10. spät (Nachtmodus): „die Bögen sitzen nicht richtig in der linken Hand – Ego-Perspektive, Foto je Bogen gespannt“
def ego(an):
    def fn():
        cm = next((c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshCameraMode"), None)
        if not cm:
            err("Ego: kein AshCameraMode"); return
        cm.call_method("SetFirstPerson", (an, False))
    return fn


def blick(pitch):
    def fn():
        pc = pawn().get_controller(); r = pc.get_control_rotation()
        pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=r.yaw))
    return fn


if PART == "ego_bild":
    EG_BOGEN = next((a for a in sys.argv[2:] if a in BOGEN_REIHEN), "Ash_Bow_Hunter")
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip(EG_BOGEN)), (10.0, ego(True)), (10.3, rechts(False)), (11.5, links(False)),
             (13.0, blick(0.0)), (13.2, bild(f"Ego_{EG_BOGEN}_gespannt")), (13.5, blick(-25.0)), (13.7, bild(f"Ego_{EG_BOGEN}_gespannt_unten")), (14.0, links(True)), (14.4, rechts(True)),
             (15.2, bild(f"Ego_{EG_BOGEN}_gesenkt")), (15.4, ego(False)), (15.6, None)]


# Faustmitte (Mittelglieder der vier Finger) gegen die Bogenachse: Versatz quer (im Sockel-Raum) und längs vom Griff-Sockel
def faust_mass(label):
    def fn():
        m, it, sk, pf = sh_bogen_teile()
        if not sk:
            err(f"{label}: kein Bogen"); return
        fing = [m.get_socket_location(f"{f}_02_l") for f in ("index", "middle", "ring", "pinky")]
        # Faustmitte tiefer: Mitte zwischen Grundgelenk (01) und Mittelglied (02) – der Griff sitzt am Handteller, nicht an den Fingerspitzen (S7even 21.10.: „zu weit vorne“)
        fing = [(m.get_socket_location(f"{f}_01_l") + f2) / 2.0 for f, f2 in zip(("index", "middle", "ring", "pinky"), fing)]
        fm = sum(fing[1:], fing[0]) / 4.0
        o, u, g = (sk.get_socket_location(n) for n in ("spitze_o", "spitze_u", "griff"))
        ax = (o - u); ax = ax / ax.length()
        t = (fm - g).dot(ax)
        quer = (fm - g) - ax * t
        # in den Raum des Griff-Sockels am Körper (Bogen hängt daran mit Versatz 0)
        rc = it.get_editor_property("root_component")
        sock = rc.get_attach_socket_name()
        q = m.get_socket_transform(str(sock), unreal.RelativeTransformSpace.RTS_WORLD).rotation
        ql = unreal.MathLibrary.quat_unrotate_vector(q, quer)
        p_ = pawn(); fw, rw = p_.get_actor_forward_vector(), p_.get_actor_right_vector()
        print(f"{TAG} FAUST {label}: Faustmitte {quer.length():.1f} cm neben der Bogenachse (Achse liegt {-quer.dot(fw):+.1f} cm vor und {-quer.dot(rw):+.1f} cm rechts der Faustmitte), Versatz im Sockelraum {sock} ({ql.x:+.1f}, {ql.y:+.1f}, {ql.z:+.1f}), längs {t:+.1f} cm vom Griff-Sockel; Finger-Mittelglieder zur Achse {[round(((f - g) - ax * (f - g).dot(ax)).length(), 1) for f in fing]}")
        st.setdefault("faust", {})[label] = (sock, (ql.x, ql.y, ql.z), t)
    return fn


if PART == "faust_mass":
    FM_BOGEN = next((a for a in sys.argv[2:] if a in BOGEN_REIHEN), "Ash_Bow_Hunter")
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip(FM_BOGEN)), (10.0, faust_mass("gesenkt")), (10.1, rechts(False)), (11.6, faust_mass("zielend")),
             (11.7, links(False)), (13.2, faust_mass("gespannt")), (13.3, links(True)), (13.8, rechts(True)), (14.2, None)]


if PART == "ziel_pose":
    ZP_BOGEN = next((a for a in sys.argv[2:] if a in BOGEN_REIHEN), "Ash_Bow_Hunter")
    STEPS = [(6.0, setup), (6.2, an_platz), (6.3, geben("Ammo_Arrow_Wood", 5)), (6.5, equip(ZP_BOGEN)), (10.0, zp_probe("gesenkt")), (10.1, rechts(False)), (11.6, zp_probe("zielend")),
             (11.7, links(False)), (13.2, zp_probe("gespannt")), (13.3, links(True)), (13.8, rechts(True)), (14.2, None)]


# S7even 20.10. spät (Koop-Bilder: Figur des Mitspielers zielt, Bogen gesenkt, Sehne/Pfeil an der Hand): Zielhaltung des anderen Spielers in beiden Welten
def kz_mess(label, p, w):
    m = p.get_editor_property("mesh"); ai = m.get_anim_instance()
    mo = ai.get_current_active_montage()
    try:
        nm = mo.get_editor_property("slot_anim_tracks")[0].get_editor_property("anim_track").get_editor_property("anim_segments")[0].get_editor_property("anim_reference").get_name() if mo else None
    except Exception:
        nm = mo.get_name() if mo else None
    rs = unreal.RelativeTransformSpace.RTS_COMPONENT
    hl = m.get_socket_transform("hand_l", rs).translation; hr = m.get_socket_transform("hand_r", rs).translation
    bk = next((c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshBogen"), None)
    z = bk.get_editor_property("Zustand") if bk else None
    it = p.get_editor_property("UsableItemActor")
    bog = ""
    try:
        import math
        sk = next((c for c in it.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == "AshBogenSK"), None) if it else None
        if sk:
            o, u, g = (sk.get_socket_location(n) for n in ("spitze_o", "spitze_u", "griff"))
            ax = (o - u); ax = ax / ax.length()
            kant = math.degrees(math.acos(max(-1.0, min(1.0, abs(ax.z)))))
            rc = it.get_editor_property("root_component")
            bog = (f", Bogen: {kant:.0f}° aus der Senkrechten, Griff-Sockel zu hand_l {(g - m.get_socket_location('hand_l')).length():.0f} cm, hängt an {rc.get_attach_socket_name()}"
                   f" von {rc.get_attach_parent().get_owner().get_name() if rc.get_attach_parent() else None}, relativ {[round(v, 1) for v in (rc.get_editor_property('relative_location').x, rc.get_editor_property('relative_location').y, rc.get_editor_property('relative_location').z)]}")
    except Exception as e:
        bog = f", Bogen ? {str(e)[:60]}"
    print(f"{TAG} KZ {label}: Montage {nm}, Zustand {z}, hand_l z {hl.z:.0f} (y {hl.y:.0f}), hand_r z {hr.z:.0f}, Bogen-Actor {it.get_name() if it else None}, Rolle {'Server' if w == welten()[0] else 'Gast'}, Netz {p.get_local_role()}{bog}")
    return hl.z


def kz_probe(label):
    def fn():
        sw, cw = welten()[0], welten()[1]
        host_s = pawn()
        gast_s = gast_pc().get_controlled_pawn()
        eigene_c = unreal.GameplayStatics.get_player_controller(cw, 0).get_controlled_pawn()
        host_c = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(cw, host_s.get_class()) if a != eigene_c), None)
        z1 = kz_mess(label + " Host in Host-Welt", host_s, sw)
        z2 = kz_mess(label + " Host in Gast-Welt", host_c, cw) if host_c else None
        z3 = kz_mess(label + " Gast in Host-Welt", gast_s, sw)
        z4 = kz_mess(label + " Gast in Gast-Welt", eigene_c, cw)
        st.setdefault("kz", {})[label] = (z1, z2, z3, z4)
    return fn


def kz_auswerten():
    for label, (z1, z2, z3, z4) in st.pop("kz", {}).items():
        if z2 is not None and abs(z1 - z2) > 15:
            err(f"{label}: Host-Figur beim Gast anders als beim Host (hand_l z {z1:.0f} gegen {z2:.0f})")
        if abs(z3 - z4) > 15:
            err(f"{label}: Gast-Figur beim Host anders als beim Gast (hand_l z {z3:.0f} gegen {z4:.0f})")


if PART == "koop_ziel":
    STEPS = [(7.0, setup), (7.2, an_platz), (7.3, geben("Ammo_Arrow_Wood", 5)), (7.5, equip("Weapon_Bow")), (7.8, gast_start), (11.5, kz_probe("gesenkt")), (11.6, rechts(False)), (11.7, gast_taste(False, False)),
             (13.5, kz_probe("zielend")), (13.6, links(False)), (13.7, gast_taste(True, False)), (15.2, kz_probe("gespannt")), (15.3, links(True)), (15.4, gast_taste(True, True)), (15.8, rechts(True)), (15.9, gast_taste(False, True)),
             (17.0, kz_probe("danach gesenkt")), (17.2, kz_auswerten), (17.4, None)]


# STAND Punkt 11 (Koop): kommt die Geh-Taste beim Server an? Gast drückt (AshGehenTaste in seiner Welt), Host-Welt muss AshGehen + Gehtempo zeigen
def kg_taste():
    # 01.11.: echte Taste im Gast-Fenster (run_check_tasten.sh), ein Python-Aufruf bliebe am Ort und erreichte den Server nie
    print(f"{TAG} TASTE Y")


def kg_pruefen(label, soll):
    def fn():
        gs = gast_pc().get_controlled_pawn()
        gc = unreal.GameplayStatics.get_player_controller(welten()[1], 0).get_controlled_pawn()
        out = {}
        for n, p in (("Host-Welt", gs), ("Gast-Welt", gc)):
            out[n] = (p.get_editor_property("AshGehen"), round(p.get_editor_property("RunSpeed")), round(p.get_editor_property("WalkSpeed")))
        print(f"{TAG} Koop Gehen {label}: {out}, Höchsttempo Host-Welt {round(gs.get_editor_property('character_movement').get_editor_property('max_walk_speed'))}, Gast-Welt {round(gc.get_editor_property('character_movement').get_editor_property('max_walk_speed'))}")
        for n, (g, run, walk) in out.items():
            if g != soll:
                err(f"Koop Gehen {label}: AshGehen in der {n} {g}, erwartet {soll}")
            if soll and run != walk:
                err(f"Koop Gehen {label}: Lauftempo in der {n} {run}, erwartet Gehtempo {walk}")
    return fn


def kg_direkt():
    gs = gast_pc().get_controlled_pawn(); gc = unreal.GameplayStatics.get_player_controller(welten()[1], 0).get_controlled_pawn()
    for n, p in (("Host-Welt", gs), ("Gast-Welt", gc)):
        try:
            p.call_method("AshGehenTempo")
        except Exception as e:
            print(f"{TAG} Koop Gehen direkt {n}: Aufruf ? {e}")
        print(f"{TAG} Koop Gehen direkt {n}: AshGehen {p.get_editor_property('AshGehen')}, LaufTempo {p.get_editor_property('AshLaufTempo')}, RunSpeed {p.get_editor_property('RunSpeed')}, MaxWalk {p.get_editor_property('character_movement').get_editor_property('max_walk_speed')}")


if PART == "koop_gehen_diag":
    STEPS = [(7.0, setup), (7.6, gast_start), (9.6, kg_taste), (10.6, kg_pruefen("Gehen an", True)), (10.7, kg_direkt), (11.0, None)]


if PART == "koop_gehen":
    # 01.11.: ohne Bogen in der Hand; mit gezogenem Bogen bleibt das Tempo trotz AshGehen bei 515
    STEPS = [(7.0, setup), (9.5, kg_pruefen("vorher", False)), (9.6, kg_taste), (16.0, kg_pruefen("Gehen an", True)), (16.1, kg_taste), (22.5, kg_pruefen("Gehen aus", False)), (23.0, None)]


# Wartet auf S7even: „Halterungen: Koop-Test“ – Gast steckt den Bogen weg: zeigt die Host-Welt ihn am Rücken des Gasts (AC_AshHolster-Teile)?
def kh_teile(p):
    h = next((c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshHolster"), None)
    if not h:
        return None
    out = []
    for c in h.get_editor_property("Teile"):
        sm = c.get_editor_property("static_mesh")
        if sm and c.is_visible() and not c.get_editor_property("hidden_in_game"):
            out.append((sm.get_name(), str(c.get_attach_socket_name())))
    return out


def kh_pruefen(label, soll_sichtbar):
    def fn():
        gs = gast_pc().get_controlled_pawn()
        gc = unreal.GameplayStatics.get_player_controller(welten()[1], 0).get_controlled_pawn()
        a, b = kh_teile(gs), kh_teile(gc)
        print(f"{TAG} Koop Halter {label}: Host sieht am Gast {a}, Gast selbst {b}")
        if a is None or b is None:
            err(f"Koop Halter {label}: kein AshHolster"); return
        if bool(a) != soll_sichtbar or bool(b) != soll_sichtbar:
            err(f"Koop Halter {label}: sichtbar Host {bool(a)} / Gast {bool(b)}, erwartet {soll_sichtbar}")
        if sorted(a) != sorted(b):
            err(f"Koop Halter {label}: Host und Gast sehen Verschiedenes")
    return fn


def gast_leer():
    def fn():
        m = gast_mgr(); hb = m.get_editor_property("PlayerHotbar")
        leer = next(i for i, (r, _, _) in enumerate(slots(hb, 12)) if not r or r == "None")
        m.call_method("TryToSelectHotbarSlot_Server", (leer,))
    return fn


if PART == "koop_halter":
    STEPS = [(7.0, setup), (7.6, gast_start), (10.5, kh_pruefen("Bogen in der Hand", False)), (10.6, gast_leer()), (13.0, kh_pruefen("Bogen weggesteckt", True)),
             (13.1, lambda: gast_mgr().call_method("TryToSelectHotbarSlot_Server", (st["gslot"],))), (15.5, kh_pruefen("wieder gezogen", False)), (15.8, None)]


if "STEPS" not in globals():
    raise RuntimeError(f"{TAG}: unbekannter Teil {PART} – nichts verändert, kein Play")
GI.set_editor_property("PlayerCharacterClass", NORMAL, NIE)
# Zeitlupe (Task 13) verschiebt echte gegen Spielzeit – nur die Zeitlupen-Teile lassen sie an (Faktor 1,0 = Ablauf läuft, Zeit bleibt)
BOGEN_CDO = unreal.get_default_object(unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshBogen").generated_class())
if "zeitlupe" not in PART:
    st["zl0"] = BOGEN_CDO.get_editor_property("ZeitlupeFaktor")
    BOGEN_CDO.set_editor_property("ZeitlupeFaktor", 1.0, NIE)
with unreal.ScopedEditorTransaction("AshPruefung"):
    st["vorbereitet"] = PREPARE[PART]() if PART in PREPARE else []
cvars_setzen(LEICHT)
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet {PART}")
