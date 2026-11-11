# Prüfung Läden und Stall-Türen mit E (Entwurf docs/superpowers/specs/2026-11-01-fensterlaeden-mit-e-design.md), zwei Spieler. Urteil: ASH-LADENCHECK PASSED / FAILED (Teil, n Fehler).
# Kleine Stücke, je rund 20 s Play (Regel: keine Play-Ketten bei ausgeschaltetem Bildschirm, höchstens 3 Läufe am Stück, Grafikspeicher vorher ansehen). Teil steht in Ash/Saved/ash_laden_teil.txt:
#   bau                  Holz-Laden an gebauter Fensterwand (FinishBuild wie im Spiel): Griff von beiden Seiten, Nachbarwand setzbar, E auf und zu, Server und Gast schwenken
#   karte <n> [Hälfte]   Fensterwand n von der Testkarte (testkarte_v2/laeden.py, 0 Stroh, 1 Holz, 2 Holz groß, 3 Stein-Bogen, 4 Stein), Laden 0 oder 1: Griff außen, Hinweis, E, Bild. Bei n = 0 danach offen aufwerten und wieder E
#   weg                  gebauter Laden offen, Gast 150 m weg und zurück: bleibt offen; Wirt schließt, während der Gast weg ist. Gast tritt später bei: nur im Handtest (Bauteile Punkt 19)
#   weg stein            gebautes Stein-Fenster (Vorgabe der Klasse ist die Stroh-Lage), Gast 150 m weg und zurück: Modell, Lage und Winkel wie beim Wirt, E geht
#   stall <Art> oben     obere Läden einzeln vom Boden, Gegenprobe Tor aus 4 m ohne Ziel
#   stall <Art> tuer     ohne E bleibt bei 1 m alles zu, Seitentür und Tor mit beiden Flügeln, E auf den offenen Flügel schließt
#   stall <Art> fenster  Rückfenster einzeln, E auf die Stallwand öffnet das Stall-Fenster
#   stall <Art> innen    E von innen auf die Tür
# Python-Aufrufe von Netz-Ereignissen laufen im Editor nur am Ort: Das Skript stellt den Gast hin und meldet „TASTE E“, run_check_tasten.sh drückt die Taste im Gast-Fenster.
# Taste und Spielzeit kommen je nach Bildrate verschieden spät an (02.11.: 1 bis über 3 s), darum wartet die Prüfung auf den Zustand statt auf eine feste Zeit.
# Aufruf: echo "bau" > Ash/Saved/ash_laden_teil.txt; bash Tools/run_check_tasten.sh Tools/check_laden.py ASH-LADENCHECK   (L_AshTests_V2 offen, kein Play)
import json
import pathlib
import re
import traceback

import unreal

exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
TAG = "ASH-LADENCHECK"
TEIL, *REST = pathlib.Path("G:/Game/Ash/Saved/ash_laden_teil.txt").read_text().split()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
GS = unreal.GameplayStatics
SL = unreal.SystemLibrary
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
P = "/Game/EasySurvivalRPG/Blueprints/"
DTB = unreal.load_asset(P + "DataTables/DT_BuildingObjects")
ICC = unreal.load_asset(P + "Components/BP_InteractionComponent").generated_class()
BC = unreal.load_asset(P + "Components/BP_BuildingComponent").generated_class()
WARTEN = object()
EN = {"Öffnen": "Open", "Schließen": "Close"}   # Editor-Play zeigt Englisch, sobald die Hinweise übersetzt sind (editor-einstellungen.md)
fehler = []
st = {"t": 0.0, "i": 0, "v": 0.0, "wartezeit": 0.0}


def soll(ok, text):
    print(f"{TAG} {'OK' if ok else 'FEHLER'} {text}")
    if not ok:
        fehler.append(text)


def warte(bedingung, bericht, max_s=20.0):   # Schritt, der wiederholt wird, bis die Bedingung gilt; bericht(ok) meldet dann den Stand, auch bei Zeitablauf
    def f():
        if bedingung():
            st["wartezeit"] = 0.0
            bericht(True)
            return None
        if st["wartezeit"] > max_s:
            st["wartezeit"] = 0.0
            bericht(False)
            return None
        return WARTEN
    return f


def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: GS.get_game_mode(w) is None)


def gast_pc(w):   # Controller des Gasts: in der Gast-Welt der eigene, in der Server-Welt der nicht-örtliche
    return next(p for p in GS.get_all_actors_of_class(w, unreal.PlayerController) if p.is_local_controller() == (w == welten()[1]))


def wirt_pc():
    return GS.get_player_controller(welten()[0], 0)


def gleiche(a, w):   # dasselbe Bauteil in der anderen Welt: über Klasse und Ort
    return next((x for x in GS.get_all_actors_of_class(w, a.get_class()) if (x.get_actor_location() - a.get_actor_location()).length() < 5.0), None)


def tuer(a):
    return next(k for k in a.get_components_by_class(unreal.ActorComponent) if k.get_class().get_name().startswith("AC_AshStallTuer"))


def offen(a):
    return list(tuer(a).get_editor_property("Offen"))


def teil_von(a, n=0):
    return next(k for k in a.get_components_by_class(unreal.SceneComponent) if f"Beweg{n}" in [str(x) for x in k.component_tags])


def gier(a, n=0):
    return teil_von(a, n).get_editor_property("relative_rotation").yaw


def abstand(a, b):   # Winkelabstand 0..180
    return abs(((a - b + 180) % 360) - 180)


def oben(x, y, ab=60000.0):   # Standhöhe: oberster Treffer senkrecht von oben, ab dieser Höhe (am Stall unter dem Dachüberstand beginnen)
    hit = SL.line_trace_single(welten()[0], unreal.Vector(x, y, ab), unreal.Vector(x, y, -60000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit else 0.0


def hinstellen(w_ort):
    def f():
        o = w_ort()
        for w in welten():
            gast_pc(w).get_controlled_pawn().set_actor_location(o, False, True)
    return f


def richten(blick_auf, von_figur):   # Blickrichtung nur beim Gast setzen: Der Server soll die Kamera nehmen, die der Client ihm meldet
    def f():
        g = gast_pc(welten()[1])
        von = g.get_controlled_pawn().get_actor_location() + unreal.Vector(0, 0, 60) if von_figur else g.player_camera_manager.get_camera_location()
        g.set_control_rotation((blick_auf() - von).rotator())
    return f


def zielen(w_ort, blick_auf):   # hinstellen, landen lassen, dann zielen (fällt die Figur noch, wandert der Strahl beim E vom kleinen Fenster weg). Die Schulterkamera sitzt hoch hinter der Figur und wandert mit dem Blick: zuerst vom Kopf aus, dann von der Kamera aus nachziehen
    return [(0.1, hinstellen(w_ort))] + [(1.0 if i == 0 else 0.12, richten(blick_auf, i == 0)) for i in range(10)]


def strahl(w, pc):   # was trifft der Strahl dieses Spielers in dieser Welt? (Kamera, Komponente, Trefferpunkt)
    cm = pc.player_camera_manager
    c0 = cm.get_camera_location()
    hit = SL.line_trace_single(w, c0, c0 + cm.get_camera_rotation().get_forward_vector() * 1000.0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pc.get_controlled_pawn()], unreal.DrawDebugTrace.NONE, True)
    tup = hit.to_tuple() if hit else ()
    return c0, (tup[10] if tup else None), (tup[4] if tup else None)


def ziel_ist(erwartet, text):
    def f():
        g = gast_pc(welten()[1])
        z = g.get_components_by_class(ICC)[0].get_editor_property("TargetActor")
        soll(z is not None and erwartet(z), f"{text}: Gast zielt auf {z.get_class().get_name() if z else None}")
        for was, w in (("Gast", welten()[1]), ("Server", welten()[0])):   # Auf dem Server rechnet AshZielTeil mit der Kamera, die der Client meldet
            c0, k, ort = strahl(w, gast_pc(w))
            print(f"{TAG} {was}: Kamera {[round(v) for v in c0.to_tuple()]} Figur {[round(v) for v in gast_pc(w).get_controlled_pawn().get_actor_location().to_tuple()]} trifft {k.get_name() if k else None} {[str(t) for t in k.component_tags] if k else None} bei {[round(v) for v in ort.to_tuple()] if ort else None}")
    return f


def taste():
    print(f"{TAG} TASTE E")


def bild():
    SL.execute_console_command(welten()[1], "HighResShot 1280x720")


if TEIL in ("bau", "karte", "weg"):
    KLASSEN = {f: unreal.load_asset(klasse(f)).generated_class() for f in ("foundation", "wall", "wallwindow", "window", "windowl")}

    def griff_seite(w_, a, seite):   # 1,6 m vor der Wand, Seite +1 außen (Wand +y), -1 innen; Blick auf die Griff-Mitte
        def ort():
            o = w_().get_actor_location() + w_().get_actor_right_vector() * (seite * 160.0)
            return unreal.Vector(o.x, o.y, oben(o.x, o.y) + 100.0)

        def blick():
            return next(k for k in a().get_components_by_class(unreal.BoxComponent) if k.get_name().startswith("AshGriff")).get_world_location()
        return ort, blick

    def stand(a, soll_offen, text):   # a() = Laden auf dem Server; Zu-Winkel in st["zu"]; wartet, bis Merker und Winkel auf beiden Rechnern stimmen
        def ist():
            g = gleiche(a(), welten()[1])
            return g, abstand(gier(a()), st["zu"]), abstand(gier(g), st["zu"])

        def fertig():
            g, ws, wg = ist()
            return offen(a()) == [soll_offen] and offen(g) == [soll_offen] and (ws > 90 if soll_offen else ws < 5) and (wg > 90 if soll_offen else wg < 5)

        def bericht(ok):
            g, ws, wg = ist()
            soll(ok, f"{text}: Offen Server {offen(a())} Gast {offen(g)}, Winkel Server {ws:.0f} Gast {wg:.0f} (zu {st['zu']:.0f})")
        return warte(fertig, bericht)

    def hinweis(a, text):
        def f():
            t = str(gleiche(a(), welten()[1]).call_method("GetInteractionText_BPI", (gast_pc(welten()[1]),)))
            soll(t in (text, EN[text]), f"Hinweis: {t}")
        return f

    def merke_zu(a):
        def f():
            st["zu"] = gier(a())
        return f

    def griff_ruecken(w_, a):   # 02.11. Gegenlese: Figur dicht an der Wand, Blick von ihr weg, die Schulterkamera stößt an die Wand. Liegt sie dann im Griff, träfe jeder Strahl den Laden
        def griff():
            return next(k for k in a().get_components_by_class(unreal.BoxComponent) if k.get_name().startswith("AshGriff")).get_world_location()

        def ort():
            o = griff() - w_().get_actor_right_vector() * 60.0
            return unreal.Vector(o.x, o.y, oben(o.x, o.y) + 100.0)

        def blick():
            o = griff() - w_().get_actor_right_vector() * 1500.0
            return unreal.Vector(o.x, o.y, oben(griff().x, griff().y) + 160.0)
        return ort, blick

    def nicht_der_laden(a, text):
        def f():
            g = gast_pc(welten()[1])
            z = g.get_components_by_class(ICC)[0].get_editor_property("TargetActor")
            c0, k, ort = strahl(welten()[1], g)
            griff = next(x for x in a().get_components_by_class(unreal.BoxComponent) if x.get_name().startswith("AshGriff")).get_world_location()
            print(f"{TAG} {text}: Kamera {[round(v) for v in c0.to_tuple()]}, Griff {[round(v) for v in griff.to_tuple()]}, Strahl trifft {k.get_name() if k else None}")
            soll(z is None or z.get_class() != a().get_class(), f"{text}: Ziel {z.get_class().get_name() if z else None}, nicht der Laden")
        return f

    def punkte(a, dock):   # Welt-Lagen der Andockpunkte aus SocketTransforms (nur als Text lesbar)
        for k, v in a.get_editor_property("SocketTransforms").items():
            if str(k) == dock:
                out = []
                for m in re.finditer(r"(?:Rotation=\(X=([-\d.e]+),Y=([-\d.e]+),Z=([-\d.e]+),W=([-\d.e]+)\),)?Translation=\(X=([-\d.e]+),Y=([-\d.e]+),Z=([-\d.e]+)\)", v.export_text()):
                    q = unreal.Quat(*(float(m.group(i)) for i in range(1, 5))) if m.group(1) else unreal.Quat(0.0, 0.0, 0.0, 1.0)
                    out.append(unreal.Transform(location=unreal.Vector(*(float(m.group(i)) for i in range(5, 8))), rotation=q.rotator()))
                return out
        return []

    def bau():
        return wirt_pc().get_components_by_class(BC)[0]

    def bauen(form, stufe, tf, ziel=None):
        ok = bau().call_method("FinishBuild", (KLASSEN[form], unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile(form, stufe)), tf, ziel))
        soll(bool(ok), f"FinishBuild {bauzeile(form, stufe)} -> {ok}")

    def naechstes(form, ort, max_=300.0):
        r = sorted(GS.get_all_actors_of_class(welten()[0], KLASSEN[form]), key=lambda a: (a.get_actor_location() - ort).length())
        return r[0] if r and (r[0].get_actor_location() - ort).length() < max_ else None

    def grund():   # Fundament auf freier, ebener Stelle nahe dem Prüfpunkt im Hof Bauen: die Karte ändert sich, ein fester Ort wäre bald bebaut
        mitte = next(a for a in GS.get_all_actors_of_class(welten()[0], unreal.TargetPoint) if a.get_actor_label() == "V2_bauen_P1").get_actor_location()
        for dx, dy in sorted(((i * 1000.0, j * 1000.0) for i in range(-4, 5) for j in range(-4, 5)), key=lambda p: p[0] ** 2 + p[1] ** 2):
            x, y = mitte.x + dx, mitte.y + dy
            z = oben(x, y)
            if all(abs(oben(x + a, y + b) - z) < 30.0 for a in range(-500, 501, 100) for b in range(-500, 501, 100)):
                st["ort"] = unreal.Vector(x, y, z)
                bauen("foundation", "Holz", unreal.Transform(location=st["ort"]))
                return
        soll(False, "keine freie Stelle")

    def fertige_wand():
        st["f"] = naechstes("foundation", st["ort"])
        bauen("wallwindow", "Holz", punkte(st["f"], "WallSocket")[0], st["f"])

    def fertiger_laden():
        st["w"] = naechstes("wallwindow", punkte(st["f"], "WallSocket")[0].translation, 5.0)
        bauen("windowl", "Holz", punkte(st["w"], "AshShutterLSocket")[0], st["w"])

    def nachbar():   # Griff im Weg? Neben der Fensterwand lässt sich noch eine Wand setzen (echte Vorschau)
        st["l"] = naechstes("windowl", st["w"].get_actor_location())
        soll(st["l"] is not None, "Holz-Laden steht")
        st["zu"] = gier(st["l"])
        b_ = bau()
        b_.call_method("StartBuildObject", (unreal.DataTableRowHandle(data_table=DTB, row_name=bauzeile("wall", "Holz")),))
        v = b_.get_editor_property("BuildingObject")
        tf = punkte(st["f"], "WallSocket")[1]
        v.set_actor_location_and_rotation(tf.translation, tf.rotation.rotator(), False, True)
        soll(bool(v.call_method("CheckBuildStatus", (None,))), "Wand neben der Fensterwand mit Laden setzbar")
        b_.call_method("CancelBuild")

    def karten_teil(label):   # einmal suchen: je Aufruf über alle Actors der Karte wäre im Warte-Schritt zu teuer
        if label not in st:
            st[label] = next(a for a in GS.get_all_actors_of_class(welten()[0], unreal.Actor) if a.get_actor_label() == label)
        return st[label]

    if TEIL == "bau":
        w_, l_ = lambda: st["w"], lambda: gleiche(st["l"], welten()[1])
        l_s = lambda: st["l"]
        o1, b1 = griff_seite(w_, l_, 1)
        o2, b2 = griff_seite(w_, l_, -1)
        o3, b3 = griff_ruecken(w_, l_)
        ist_laden = lambda z: z.get_class() == KLASSEN["windowl"]
        STEPS = [(0.0, grund), (1.0, fertige_wand), (1.0, fertiger_laden), (1.0, nachbar), *zielen(o2, b2), (0.2, ziel_ist(ist_laden, "von innen")), *zielen(o3, b3), (0.3, nicht_der_laden(l_, "Rücken zum Laden")),
                 *zielen(o1, b1), (0.2, ziel_ist(ist_laden, "von außen")), (0.1, hinweis(l_s, "Öffnen")), (0.1, taste), (0.5, stand(l_s, True, "E auf")), (0.1, hinweis(l_s, "Schließen")), (0.1, bild), (0.5, taste), (0.5, stand(l_s, False, "E zu")), (0.5, None)]
    elif TEIL == "karte":
        wand, haelfte = int(REST[0]), int(REST[1]) if len(REST) > 1 else 0
        w_ = lambda: karten_teil(f"V2_Laden_Wand_{wand}")
        l_s = lambda: karten_teil(f"V2_Laden_{wand}_{haelfte}")
        l_ = lambda: gleiche(l_s(), welten()[1])
        o1, b1 = griff_seite(w_, l_, 1)
        ist_laden = lambda z: z.get_class() == l_s().get_class()
        STEPS = [(0.0, merke_zu(l_s)), *zielen(o1, b1), (0.2, ziel_ist(ist_laden, f"Wand {wand} Laden {haelfte}")), (0.1, hinweis(l_s, "Öffnen")), (0.1, taste), (0.5, stand(l_s, True, "E auf")), (0.1, hinweis(l_s, "Schließen")), (0.1, bild)]
        if wand == 0:   # Stroh offen aufwerten: Laden geht zu, Winkel der neuen Stufe gilt, danach E. CompleteUpgrade läuft am Ort des Servers wie TryUpgrade
            def aufwerten():
                ok = l_s().call_method("CompleteUpgrade", (wirt_pc(),))
                soll(bool(ok), f"Stroh-Fenster aufgewertet: {ok}")

            def nach_aufwerten():
                soll(offen(l_s()) == [False], f"nach dem Aufwerten zu: {offen(l_s())}")
                soll(l_s().get_component_by_class(unreal.StaticMeshComponent).static_mesh.get_name() == MESH["window"]["Stein"], "Modell ist jetzt Stein")
                st["zu"] = gier(l_s())
                soll(abstand(st["zu"], 0.0) < 5, f"Stein steht zu bei Gier 0: {st['zu']:.0f}")
            STEPS += [(0.8, aufwerten), (2.0, nach_aufwerten), (0.2, stand(l_s, False, "nach dem Aufwerten zu, auf beiden Rechnern")), (0.5, hinweis(l_s, "Öffnen")), *zielen(o1, b1), (0.2, taste), (0.5, stand(l_s, True, "Stein-Fenster nach dem Aufwerten E")), (0.1, bild), (0.5, None)]
        else:
            STEPS += [(0.5, None)]
    else:   # weg: gebauter Laden (Teile der Karte bleiben beim Gast stehen, gebaute verschwinden und kommen neu an)
        w_, l_ = lambda: st["w"], lambda: gleiche(st["l"], welten()[1])
        l_s = lambda: st["l"]
        o1, b1 = griff_seite(w_, l_, 1)

        def stein_wand():
            st["f"] = naechstes("foundation", st["ort"])
            bauen("wallwindow", "Stein", punkte(st["f"], "WallSocket")[0], st["f"])

        def stein_fenster():
            st["w"] = naechstes("wallwindow", punkte(st["f"], "WallSocket")[0].translation, 5.0)
            k = next(c for c in st["w"].get_components_by_class(unreal.SceneComponent) if c.get_name() == "WindowSocket").get_world_transform()
            bauen("window", "Stein", k, st["w"])

        def stein_steht():
            st["l"] = naechstes("window", st["w"].get_actor_location())
            soll(st["l"] is not None, "Stein-Fenster steht")
            st["zu"] = gier(st["l"])

        def gleich_wie_wirt(text):   # Modell, Lage und Winkel des Modell-Bauteils beim Gast
            def f():
                ks, kg = teil_von(l_s()), teil_von(l_())
                ls, lg = ks.get_editor_property("relative_location"), kg.get_editor_property("relative_location")
                soll(kg.static_mesh.get_name() == MESH["window"]["Stein"], f"{text}: Gast-Modell {kg.static_mesh.get_name()}")
                soll((ls - lg).length() < 1.0 and abstand(gier(l_s()), gier(l_())) < 2.0, f"{text}: Lage Wirt {[round(v, 1) for v in ls.to_tuple()]} Gast {[round(v, 1) for v in lg.to_tuple()]}, Winkel Wirt {gier(l_s()):.0f} Gast {gier(l_()):.0f}")
            return f

        def fort():
            p = w_().get_actor_location()
            for w in welten():
                gast_pc(w).get_controlled_pawn().set_actor_location(unreal.Vector(p.x, p.y + 16000, p.z + 3000), False, True)

        def zurueck():
            o = o1()
            for w in welten():
                gast_pc(w).get_controlled_pawn().set_actor_location(o, False, True)

        def wirt_schaltet():   # während der Gast weg ist
            l_s().call_method("TryInteract_BPI", (True, wirt_pc()))
        weg_ = warte(lambda: gleiche(l_s(), welten()[1]) is None, lambda ok: soll(ok, "150 m weg: Laden ist beim Gast ausgeblendet"), 25.0)
        da_ = warte(lambda: gleiche(l_s(), welten()[1]) is not None, lambda ok: soll(ok, "zurück: Laden ist beim Gast wieder da"), 25.0)
        if REST == ["stein"]:
            STEPS = [(0.0, grund), (1.0, stein_wand), (1.0, stein_fenster), (1.0, stein_steht), *zielen(o1, b1), (0.2, gleich_wie_wirt("neu gebaut")), (0.2, fort), (0.2, weg_), (0.2, zurueck), (0.2, da_),
                     (1.0, gleich_wie_wirt("nach 150 m und zurück")), *zielen(o1, b1), (0.2, taste), (0.5, stand(l_s, True, "E auf")), (0.1, gleich_wie_wirt("offen")), (0.5, None)]
        else:
            STEPS = [(0.0, grund), (1.0, fertige_wand), (1.0, fertiger_laden), (1.0, nachbar), *zielen(o1, b1), (0.2, taste), (0.5, stand(l_s, True, "vor dem Weggehen auf")),
                     (0.2, fort), (0.2, weg_), (0.2, zurueck), (0.2, da_), (0.2, stand(l_s, True, "nach 150 m und zurück: noch offen")),
                     (0.2, fort), (0.2, weg_), (0.2, wirt_schaltet), (1.5, zurueck), (0.2, da_), (0.2, stand(l_s, False, "Wirt schließt, während der Gast weg ist")), (0.5, None)]
elif TEIL == "stall":
    art, stueck = REST
    NAME = "V2_Zucht"

    def der_stall():
        if "stall" not in st:
            st["stall"] = next(a for a in GS.get_all_actors_of_class(welten()[0], unreal.load_asset("/Game/Ash/Systems/Farming/BP_AshStall").generated_class()) if a.get_actor_label() == NAME)
        return st["stall"]

    def mitte_von(n):   # Modellmitte statt Angel
        k = teil_von(der_stall(), n)
        b = k.static_mesh.get_bounding_box()
        return unreal.MathLibrary.transform_location(k.get_world_transform(), unreal.Vector((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2, (b.min.z + b.max.z) / 2))

    def vor_teil(n, weit):
        def ort():
            p, m = teil_von(der_stall(), n).get_world_location(), der_stall().get_actor_location()
            r = unreal.Vector(p.x - m.x, p.y - m.y, 0).normal()
            x, y = p.x + r.x * weit, p.y + r.y * weit
            return unreal.Vector(x, y, oben(x, y, m.z + 150.0) + 100.0)
        return ort, lambda: mitte_von(n)

    def erwartet(nrn):   # wartet, bis Merker und Winkel auf beiden Rechnern stimmen. Winkel, nicht nur der Merker: Die alte Automatik drehte, ohne Offen zu setzen
        def ist():
            s, g = der_stall(), gleiche(der_stall(), welten()[1])
            return s, g, [abstand(gier(s, n), st["zu"][n]) for n in range(10)], [abstand(gier(g, n), st["zu"][n]) for n in range(10)]

        def fertig():
            s, g, ws, wg = ist()
            return [i for i, v in enumerate(offen(s)) if v] == nrn and offen(g) == offen(s) and all((ws[n] > 60) == (n in nrn) and (wg[n] > 60) == (n in nrn) for n in range(10))

        def bericht(ok):
            s, g, ws, wg = ist()
            soll(ok, f"{NAME}: offen Server {[i for i, v in enumerate(offen(s)) if v]} Gast {[i for i, v in enumerate(offen(g)) if v]} (erwartet {nrn}), Winkel Server {[round(v) for v in ws]} Gast {[round(v) for v in wg]}")
        return warte(fertig, bericht)

    def merke_zu():
        st["zu"] = {n: gier(der_stall(), n) for n in range(10)}

    ist_stall = lambda z: z.get_actor_label() == NAME
    STEPS = [(0.0, merke_zu)]
    if stueck == "oben":
        STEPS += [*zielen(*vor_teil(0, 300.0)), (0.2, ziel_ist(ist_stall, "oberer Laden 0 vom Boden")), (0.1, taste), (0.5, erwartet([0])),
                  *zielen(*vor_teil(1, 300.0)), (0.2, ziel_ist(ist_stall, "oberer Laden 1 vom Boden")), (0.1, taste), (0.5, erwartet([0, 1])), (0.1, bild)]

        def fern_ort():   # Gegenprobe: 4 m vor dem Tor gibt es kein Ziel, die 6 m gelten nur für die Läden
            return vor_teil(8, 400.0)[0]()

        def kein_ziel():
            z = gast_pc(welten()[1]).get_components_by_class(ICC)[0].get_editor_property("TargetActor")
            soll(z is None or not ist_stall(z), f"Tor bleibt bei 3 m: aus 4 m Ziel {z.get_actor_label() if z else None}")
        STEPS += [*zielen(fern_ort, lambda: mitte_von(8)), (0.2, kein_ziel), (0.5, None)]
    elif stueck == "tuer":
        def text_teil(wort):   # 02.11. Gegenlese: Hinweis am Stall-Teil beim Gast (hängt an dessen Kamera, darum erst nach dem Zielen)
            def f():
                t = str(gleiche(der_stall(), welten()[1]).call_method("GetInteractionText_BPI", (gast_pc(welten()[1]),)))
                soll(t in (wort, EN[wort]), f"Hinweis am Stall-Teil: {t}")
            return f

        def nah():
            k = teil_von(der_stall(), 9).get_world_location()
            z = oben(k.x, k.y + 100, der_stall().get_actor_location().z + 150.0) + 100
            for w in welten():
                gast_pc(w).get_controlled_pawn().set_actor_location(unreal.Vector(k.x, k.y + 100, z), False, True)
        STEPS += [(0.2, nah), (2.8, erwartet([])), *zielen(*vor_teil(6, 200.0)), (0.2, ziel_ist(ist_stall, "Seitentür")), (0.1, text_teil("Öffnen")), (0.1, taste), (0.5, erwartet([6, 7])),
                  *zielen(*vor_teil(8, 100.0)), (0.2, ziel_ist(ist_stall, "Tor")), (0.1, taste), (0.5, erwartet([6, 7, 8, 9])), (0.1, bild),
                  *zielen(*vor_teil(9, 100.0)), (0.2, ziel_ist(ist_stall, "offener Flügel")), (0.1, text_teil("Schließen")), (0.1, taste), (0.5, erwartet([6, 7])), (0.5, None)]
    elif stueck == "fenster":
        STEPS += [*zielen(*vor_teil(2, 200.0)), (0.2, ziel_ist(ist_stall, "Rückfenster 2")), (0.1, taste), (0.5, erwartet([2])),
                  *zielen(*vor_teil(5, 200.0)), (0.2, ziel_ist(ist_stall, "Rückfenster 5")), (0.1, taste), (0.5, erwartet([2, 5])), (0.1, bild)]

        def wand_x():   # Ostwand neben der Seitentür per Strahl, die Ställe sind verschieden breit
            m = der_stall().get_actor_location()
            t = unreal.SystemLibrary.line_trace_single(welten()[0], unreal.Vector(m.x + 1200, m.y + 300, m.z + 150), unreal.Vector(m.x, m.y + 300, m.z + 150), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
            return t.to_tuple()[4].x

        def wand_ort():   # Seitenwand ohne bewegliche Teile, Abstand wie an der Seitentür
            m, x = der_stall().get_actor_location(), wand_x() + 185
            return unreal.Vector(x, m.y + 300, oben(x, m.y + 300, m.z + 150.0) + 100)

        def wand_blick():
            m = der_stall().get_actor_location()
            return unreal.Vector(wand_x() - 30, m.y + 300, m.z + 150)

        def text_wand():
            g = gleiche(der_stall(), welten()[1])
            t = str(g.call_method("GetInteractionText_BPI", (gast_pc(welten()[1]),)))
            soll(t in ("Holzstall", "Scheunenstall"), f"Hinweis an der Stallwand: {t}")

        def fenster_bericht(ok):
            soll(ok, "E auf die Stallwand öffnet das Stall-Fenster")
            print(f"{TAG} TASTE TAB")
        STEPS += [*zielen(wand_ort, wand_blick), (0.2, ziel_ist(ist_stall, "Stallwand")), (0.1, text_wand), (0.1, taste), (0.5, warte(lambda: gast_pc(welten()[1]).get_editor_property("show_mouse_cursor"), fenster_bericht)), (1.5, None)]
    elif stueck == "innen":
        def innen():
            m = der_stall().get_actor_location()
            return unreal.Vector(m.x - 95, m.y + 350, m.z + 100)
        STEPS += [*zielen(innen, lambda: mitte_von(8)), (0.2, ziel_ist(ist_stall, "Tor von innen")), (0.1, taste), (0.5, erwartet([8, 9])), (0.1, bild), (0.5, None)]
    else:
        raise RuntimeError(f"{TAG}: unbekanntes Stück {stueck}")
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {TEIL}")

VORHER = cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"]))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))


def bereit():   # beide Welten da, Gast hat eine Figur (die Karte lädt je nach Lage verschieden lang), dann 2 s setzen lassen
    if len(unreal.EditorLevelLibrary.get_pie_worlds(False)) < 2:
        return False
    try:
        return gast_pc(welten()[1]).get_controlled_pawn() is not None
    except StopIteration:
        return False


def takt(dt):
    try:
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                cfg.call_method("SetSectionProperties", (*SEC, VORHER))
                print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({' '.join([TEIL, *REST])}, {len(fehler)} Fehler) {fehler[:20]}")
            return
        if "bereit" not in st:
            if les.is_in_play_in_editor() and bereit():
                st["bereit"] = True
                st["t"] = -2.0
            return
        st["t"] += dt
        t_, fn = STEPS[st["i"]]
        if st["t"] < t_ + st["v"]:
            return
        if fn is None:
            st["i"] += 1
            les.editor_request_end_play()
        elif fn() is WARTEN:   # alles Folgende rückt um die Wartezeit nach hinten
            st["v"] += dt
            st["wartezeit"] += dt
        else:
            st["i"] += 1
    except Exception as e:
        fehler.append(f"Ausnahme: {e!r}")
        print(f"{TAG} FEHLER Ausnahme: {traceback.format_exc()}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


# Schritte stehen als Abstand zum vorigen Schritt; ein Warte-Schritt schiebt alles Folgende nach hinten
zeit = 0.0
for i, (d, fn) in enumerate(STEPS):
    zeit += d
    STEPS[i] = (zeit, fn)
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(f"{TAG} gestartet ({' '.join([TEIL, *REST])})")
