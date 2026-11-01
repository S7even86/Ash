# Prüfung Wasser (Plan docs/superpowers/plans/2026-10-04-wasser.md): Play auf L_AshTests_V2 am Testbecken (Tools/setup_water_test.py).
# Aufruf: Tools/run_check.sh "Tools/check_water.py <teil>" ASH-WATERCHECK   (Editor offen, kein Play, 2 Fenster)
# Alle Teile nacheinander, je eigene Play-Sitzung: Tools/check_water_all.sh
# Teile:
#   becken   – im Becken schwimmt die Figur, unter Wasser sinkt die Luft, außerhalb schwimmt sie nicht mehr
#   trinken  – watend am Becken: E (kurz) -> Durst +25; schwimmend -> nichts; zweites Trinken erst nach 2 s
#   krug     – E halten: leere ESRPG-Krüge werden volle Glasflaschen (8 Schlucke), getrunken wird dabei nicht
#   behaelter – Crafting Task 10: Trinkschlauch 3, Tonkrug 5, Glasflasche 8 Schlucke; ein Schluck wirkt wie früher ein Krug;
#              leer bleibt der Behälter liegen und lässt sich nicht mehr benutzen; E halten füllt alle Behälter (auch Schnellleiste)
#   schlauch_leck – gemeinsame Leck-Uhr (Uhr vorgestellt): alle 40 min verliert jeder Trinkschlauch überall einen Schluck
#              (Host, Mitspieler, Werkbank-Behälter), Tonkrug und Glasflasche nicht; Füllen am Wasser macht ihn wieder voll
#   brunnen_knopf / brunnen_knopf_host – Brunnen über den echten Weg öffnen (TryInteract), im Fenster des Mitspielers bzw. Hosts
#              „Behälter füllen“ klicken -> Trinkschlauch und Tonkrug voll
#   naesse   – Waten macht bis 50 % nass, Schwimmen 100 %, danach trocknet es (100 % in 6 min; am Feuer in 1 min)
#   kaelte   – im 3-Grad-Wasser fällt die Körpertemperatur schneller und tiefer als an der Luft; nass = Kleidung wärmt halb
#   unterwasser – Kamera unter Wasser: Bild-Effekt und Ton an, Farbe/Sichtweite von der Wasserfläche, je Fenster getrennt
#   sprung – Sprung aus 4 m: Kopf taucht höchstens 80 cm ein
#   tod – tote Figur verliert die Nässe (Tod über ESRPG ChangeHealth; Wiedereinstieg ist Handtest)
#   ausdauer – Schwimmen kostet 2 Ausdauer je Sekunde ohne Erholung; bei leerer Ausdauer geht auch an der Oberfläche Luft
#              verloren; an Land erholen sich Ausdauer und Luft wieder
#   benutzen – Gegenstand benutzen läuft weiter über die Überschreibung ItemUsed_Server (Host und Mitspieler): Glasflasche ->
#              Durst steigt, ein Schluck weniger (8 -> 7, auch im Fenster des Mitspielers), die Flasche bleibt, kein leerer Krug;
#              Fleisch -> Hunger steigt, verbraucht
#   aufheben – 09.10. (wa31): watend auf einen Gegenstand unter dem Spiegel schauen -> er ist das Ziel (nicht das Wasser), E hebt
#              ihn auf; ohne Gegenstand und danach zielt E wieder aufs Wasser (Trinken)
#   trinken_koop – Mitspieler trinkt: sein Durst steigt auf dem Server und in seinem Fenster, der des Hosts nicht
#   tal_naht – Tal, Teststrecke am Fluss: längs durch alle Abschnitte bleibt die Figur im Schwimm-Modus (oben und getaucht)
#   tal_ufer – Tal: vom Ufer ins Wasser laufen, Wassertiefe beim Umschalten auf Schwimmen 0,6–1,2 m
#   tal_koop – Tal: Mitspieler schwimmt, Server und sein Fenster sehen denselben Modus
#   tal_fluss – Tal: an fünf Stellen über die ganze Flusslänge schwimmt die Figur
#   tal_luft – Tal, Fluss: an der Oberfläche bleibt die Luft voll (eigene Wasserfläche wird erkannt), beim Tauchen sinkt sie
#   tal_teich – Tal: Teich hat Wasser (Fläche vom Typ Water); Schwimmen nur, wo er tiefer als 1,3 m ist (04.10.: 0,5 m = Waten)
#   v2_fluss – 29.10. Wasser-Plugins, Testkarte V2, Riverology-Fluss: schwimmen, tauchen (Luft sinkt), Unterwasser-Bild vom Plugin
#              (eigenes aus, Ton an), nass; am Ufer watend trinken (+25) und Trinkschlauch füllen
#   v2_meer  – Oceanology-Meer: schwimmen, tauchen, eigenes Unterwasser-Bild (Typ Meer, Oceanology-Bild fehlt im Spiel); Meeresboden hinter der Landschaft; Salzwasser trinken -> Durst −10
#              (durstiger), Behälter füllen geht nicht
#   v2_see   – Badeteich (Oceanology-See): schwimmen, tauchen, Bild vom Plugin; Gegenprobe ohne Kennzeichen: eigenes Bild an
#   v2_koop  – Mitspieler schwimmt im Meer (Server und sein Fenster) und trinkt Salzwasser: Durst sinkt auf dem Server und bei ihm
#   v2_ton  – 29.10.: schwimmen an der Oberfläche platscht (Fluss, Badeteich, Mitspieler auch beim Host hörbar), getaucht nicht;
#              Brandung am Strand und Plätschern am Badeteich spielen
#   v2_stroemung – 29.10.: ohne Eingabe treibt die Figur im Fluss flussabwärts, im Badeteich nicht; der Mitspieler treibt auch,
#              Server und sein Fenster bleiben beisammen
#   v2_fx    – 30.10.: Sprung ins Meer -> großer Spritzer (beim Host und im Fenster des Mitspielers gezählt), getaucht Kopfblasen
#              am Kopf, aufgetaucht weg; watend erkennt der ESRPG-Schritt Wasser (Platsch-Schritt), an Land nicht; Kontrollbilder
#              Ash/Saved/Screenshots/WindowsEditor (Spritzer vom Strand aus)
#   v2_nass  – 30.10.: nasse Haut: bei 100 % Nässe Rauheit/Glanz der MetaHuman-Haut (Körper, Gesicht) × 0,4 / × 1,6, auch im Fenster
#              des Mitspielers; trocken wieder 1; Kontrollbilder trocken/nass
#   v2_treiben – 30.10.: herausgefallene Gegenstände (BP_Item mit Physik, AC_AshFloat) treiben an der Oberfläche von Meer,
#              Badeteich und Fluss statt zu sinken; im Fluss nimmt die Strömung sie mit, im Teich nicht; beim Mitspieler gleiche Lage
#   v2_ufer  – 30.10.: Oceanology-Manager (Tools/wasser_ufer.py) gibt beim Spielstart Meer und See die Höhenaufnahme der Küste
#              (RVT.T_Heightmap gesetzt); Kontrollbilder vom Strand (aufs Meer, die Uferlinie entlang)
#   v2_leistung – 30.10.: Bildzeit am Strand mit Blick über Meer und Dorf, je 3 s: alles Wasser, ohne Meer, ohne Meer+Fluss,
#              ohne Wasser (nur Messung; Bildrate kurz ohne Grenze, danach zurück)
#   v2_welle – 30.10.: im Meer folgt der Körper der eigenen Figur der Oceanology-Wellenhöhe (AC_AshWater.WaveBob), getaucht und
#              im Badeteich nicht, an Land wieder auf der Grundlage; beim Mitspieler im eigenen Fenster ja, beim Host unberührt
# Teile mit tal_ laufen auf L_AshValley (Strecke der Flusslinie: STRETCH), v2_ auf L_AshTests_V2, alle anderen auf L_AshTests_V2.
# Speichert nichts.
import sys
import unreal

TAG = "ASH-WATERCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "becken"
MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt" if PART.startswith("tal_") else "/Game/Ash/Dev/Maps/L_AshTests_V2" if PART.startswith("v2_") else "/Game/Ash/Dev/Maps/L_AshTests_V2"
STRETCH = (105000.0, 115000.0)      # cm entlang der Flusslinie (Teststrecke; ganzer Fluss: siehe check_water_volumes.py)
W = unreal.SplineCoordinateSpace.WORLD
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen ({dirty})")
    les.load_level(MAP)
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}
# Teile mit Mitspieler brauchen Play mit 2 Spielern (30.10.: die Einstellung stand auf 1, z. B. nach Tools/shots_uds.py);
# danach wird der alte Wert zurückgesetzt (finish)
import json as _json
_CFG, _SEC = unreal.get_default_object(unreal.ConfigSettingsToolset), ("Editor", "LevelEditor", "PlayIn")
_CLIENTS = _json.loads(_CFG.call_method("GetSectionPropertyValues", (*_SEC, ["PlayNumberOfClients"])))["PlayNumberOfClients"]
if PART in ("v2_koop", "v2_stroemung", "v2_ton", "v2_welle", "v2_fx", "v2_nass", "v2_treiben") and _CLIENTS != 2:
    _CFG.call_method("SetSectionProperties", (*_SEC, _json.dumps({"PlayNumberOfClients": 2})))


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host():
    return unreal.GameplayStatics.get_player_controller(worlds()[0], 0).get_controlled_pawn()


def part(a, name):
    for c in a.get_components_by_class(unreal.ActorComponent):
        if c.get_name() == name:
            return c
    return None


def basin_center():
    # Mitte des tiefen Teils auf Spiegelhöhe. Marker AshWaterTestCenter gibt Spiegel und Linie vor; S7even hat das Becken
    # umgebaut (09.10.: unter dem Marker ist es flach) – darum entlang der Marker-Linie in X den Boden abtasten und die Mitte
    # der Stellen nehmen, an denen er mindestens 2,5 m unter dem Spiegel liegt
    if "center" in st["m"]:
        return st["m"]["center"]
    found = unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshWaterTestCenter")
    if not found:
        raise RuntimeError("kein Testbecken (Marker mit Tag AshWaterTestCenter fehlt) – Tools/setup_water_test.py ausführen")
    m = found[0].get_actor_location()
    o, e = water_actor().get_actor_bounds(False)
    skip = water_actors() + list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Character))
    deep = []
    for i in range(int(2 * e.x / 50.0)):
        x = o.x - e.x + 50.0 + 50.0 * i
        hit = unreal.SystemLibrary.line_trace_single(worlds()[0], unreal.Vector(x, m.y, m.z + 100.0), unreal.Vector(x, m.y, m.z - 1000.0),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, skip, unreal.DrawDebugTrace.NONE, True)
        if hit and m.z - hit.to_tuple()[4].z >= 250.0:
            deep.append(x)
    if not deep:
        raise RuntimeError("Testbecken: keine Stelle mit 2,5 m Tiefe auf der Marker-Linie")
    st["m"]["center"] = unreal.Vector(deep[len(deep) // 2], m.y, m.z)
    print(f"{TAG} tiefer Teil: Mitte x {st['m']['center'].x:.0f} (Marker x {m.x:.0f}, {len(deep)} tiefe Stellen)")
    return st["m"]["center"]


def mode(ch):
    return str(ch.get_movement_component().get_editor_property("movement_mode")).upper()


def put(ch, dx, dz):
    c = basin_center()
    ch.set_actor_location(unreal.Vector(c.x + dx, c.y, c.z + dz), False, True)


# ---------------------------------------------------------------- Teil becken
def becken_start():
    put(host(), 0.0, 150.0)          # über der Mitte loslassen, fällt ins Wasser


def becken_swim():
    ch = host()
    m = mode(ch)
    print(f"{TAG} im Becken: Modus {m}")
    if "SWIMMING" not in m:
        err(f"Figur schwimmt nicht im Becken (Modus {m})")
    st["m"]["o2"] = ch.get_editor_property("Oxygen")
    print(f"{TAG} Luft an der Oberfläche: {st['m']['o2']:.1f}")


def becken_dive():
    # Ohne gehaltene Tauch-Taste taucht die Figur von selbst wieder auf (Messung 04.10.: nach 0,5 s oben, Luft 50/s zurück;
    # ShouldDive ist von außen nicht setzbar). Darum hält die Prüfung sie 6 s lang in jedem Bild 1,8 m unter dem Spiegel.
    st["hold"] = (st["t"] + 6.0, -180.0)
    put(host(), 0.0, -180.0)
    st["m"]["dive_t"] = unreal.GameplayStatics.get_time_seconds(worlds()[0])


def becken_o2():
    ch = host()
    o2 = ch.get_editor_property("Oxygen")
    print(f"{TAG} Luft nach 6 s Tauchen: {st['m']['o2']:.1f} -> {o2:.1f} (Modus {mode(ch)[-12:]})")
    lost = st["m"]["o2"] - o2             # 45 s Luft (Entscheidung 04.10.) = 2,22 je Sekunde, in Spielzeit gemessen
    dt = unreal.GameplayStatics.get_time_seconds(worlds()[0]) - st["m"]["dive_t"]
    rate = ch.get_editor_property("OxygenConsumption")
    print(f"{TAG} Tauchzeit {dt:.1f} s Spielzeit, Verbrauch laut Figur {rate:.3f} je Sekunde, gemessen {lost / max(dt, 0.1):.3f}")
    if abs(rate - 100.0 / 45.0) > 0.01 or abs(lost - dt * 100.0 / 45.0) > 1.5:
        err(f"Luft beim Tauchen: -{lost:.1f} in {dt:.1f} s (Verbrauch {rate:.2f}), erwartet -{dt * 100.0 / 45.0:.1f} (45 s Luft = 2,22 je Sekunde)")


def becken_up():
    ch = host()
    o2 = ch.get_editor_property("Oxygen")
    c = basin_center()
    head = part(ch, "BreathPoint").get_world_location().z - c.z
    print(f"{TAG} 3 s nach dem Auftauchen: Luft {o2:.1f}, Kopf {head:+.0f} cm zum Spiegel")
    if o2 < 99.0:
        err(f"Luft füllt sich an der Oberfläche nicht auf ({o2:.1f})")
    hs = st["m"].get("heads", [])
    st["m"]["heads_on"] = False
    mean = sum(hs) / max(len(hs), 1)
    print(f"{TAG} Schwimmlage über 2 s ({len(hs)} Messungen): Kopf im Mittel {mean:+.0f} cm, {min(hs, default=0):+.0f} bis {max(hs, default=0):+.0f} cm")
    # 05.10.: 12 cm tiefer als ESRPG (dort im Mittel +32 cm; zuerst 20 cm, nach dem Handtest etwas höher); die Figur wippt um etwa 12 cm
    if len(hs) < 20 or not 12.0 <= mean <= 27.0:
        err(f"Schwimmlage: Kopf im Mittel {mean:+.0f} cm zum Spiegel, erwartet +12 bis +27 cm (12 cm tiefer als ESRPG)")


# ---------------------------------------------------------------- Sprung ins Wasser (Testbecken)
def sprung_start():
    put(host(), 0.0, 150.0)


def sprung_drop():
    # aus 4 m Höhe fallen lassen (rund 9 m/s beim Auftreffen), dann je Bild die tiefste Lage des Kopfes merken
    put(host(), 0.0, 400.0)
    st["m"]["sprung"] = {"until": st["t"] + 4.0, "min": 9999.0, "vz": 0.0}


def sprung_run():
    sp = st["m"].get("sprung")
    if not sp or st["t"] > sp["until"]:
        return
    ch = host()
    head = part(ch, "BreathPoint").get_world_location().z - basin_center().z
    sp["min"] = min(sp["min"], head)
    sp["vz"] = min(sp["vz"], ch.get_velocity().z)
    sp.setdefault("log", []).append((round(st["t"] - sp["until"] + 4.0, 2), round(head), round(ch.get_velocity().z), mode(ch)[-4:-1]))


def sprung_eval():
    sp = st["m"]["sprung"]
    ch = host()
    head = part(ch, "BreathPoint").get_world_location().z - basin_center().z
    print(f"{TAG} Sprung aus 4 m: schnellstes Fallen {sp['vz']:.0f} cm/s, Kopf am tiefsten {sp['min']:+.0f} cm zum Spiegel, 4 s später {head:+.0f} cm ({mode(ch)[-12:]})")
    wc = wcomp(ch)
    print(f"{TAG} Sprung, Bauteil: Tick an {wc.is_component_tick_enabled()}, bWasSwimmingLocal {wc.get_editor_property('bWasSwimmingLocal')}, EntryMaxSinkSpeed {wc.get_editor_property('EntryMaxSinkSpeed')}")
    log = sp.get("log", [])
    first = next((i for i, x in enumerate(log) if "4" in x[3]), len(log))
    print(f"{TAG} Sprung, Verlauf um das Eintauchen (Zeit s, Kopf cm, Tempo cm/s, Modus): {log[max(first - 3, 0):first + 14]}")
    if sp["vz"] > -600.0:
        err(f"Sprung: Figur fiel nur mit {sp['vz']:.0f} cm/s (Versuch ungültig)")
    if sp["min"] < -80.0:
        err(f"Sprung: Kopf taucht {-sp['min']:.0f} cm tief ein, erwartet höchstens 80 cm")
    if sp["min"] > -5.0:
        err(f"Sprung: Kopf taucht gar nicht unter ({sp['min']:+.0f} cm) – zu hart gebremst")


# ---------------------------------------------------------------- Unterwasser-Bild und Ton (Testbecken)
def uw_state(ch):
    """(Kamera unter Wasser?, Bild-Effekt an?, Ton läuft?, Farbe im Material, Sichtweite im Material)"""
    wc = wcomp(ch)
    pp, snd = part(ch, "AshUnderwaterPP"), part(ch, "AshUnderwaterSound")
    mpc = unreal.load_asset("/Game/Ash/Systems/Water/MPC_AshUnderwater")
    tint = unreal.MaterialLibrary.get_vector_parameter_value(ch.get_world(), mpc, "Tint")
    vis = unreal.MaterialLibrary.get_scalar_parameter_value(ch.get_world(), mpc, "Visibility")
    return (wc.get_editor_property("bCameraUnderwater"), bool(pp and pp.get_editor_property("enabled")), bool(snd and snd.is_playing()),
            (round(tint.r, 2), round(tint.g, 2), round(tint.b, 2)), vis)


def mate_server():
    others = [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Character)
              if p != host() and isinstance(p.get_controller(), unreal.PlayerController)]
    if not others:
        raise RuntimeError("kein Mitspieler")
    return others[0]


def mate_local():
    return unreal.GameplayStatics.get_player_controller(worlds()[1], 0).get_controlled_pawn()


def uw_start():
    to_slab(host())


def uw_dry():
    s0 = uw_state(host())
    print(f"{TAG} an Land (unter Wasser, Bild, Ton, Farbe, Sichtweite): {s0}")
    if s0[0] or s0[1] or s0[2]:
        err(f"an Land ist der Unterwasser-Effekt an: {s0}")
    # Teil prüft das eigene Bild: im V2-Badeteich zeigt sonst Oceanology seins (bPluginUnderwater, das prüft v2_see); nur in Play
    lbl = water_actor().get_actor_label()                # in jedem Fenster: der Mitspieler hat eine eigene Kopie
    for w in worlds():
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, water_actor().get_class()):
            if a.get_actor_label() == lbl:
                a.set_editor_property("bPluginUnderwater", False)
    water_actor().set_editor_property("UnderwaterTint", unreal.LinearColor(0.9, 0.1, 0.1, 1.0))     # je Wasserfläche einstellbar
    water_actor().set_editor_property("UnderwaterVisibility", 7.0)
    st["hold"] = (st["t"] + 4.0, -180.0)
    put(host(), 0.0, -180.0)


def uw_wet():
    s1 = uw_state(host())
    m1 = uw_state(mate_local())
    print(f"{TAG} Host 1,8 m getaucht: {s1}; Mitspieler an Land in seinem Fenster: {m1}")
    if not (s1[0] and s1[1] and s1[2]):
        err(f"getaucht fehlt der Unterwasser-Effekt (unter Wasser, Bild, Ton): {s1[:3]}")
    if s1[3] != (0.9, 0.1, 0.1) or s1[4] is None or abs(s1[4] - 700.0) > 1.0:
        err(f"Farbe/Sichtweite der Wasserfläche kommen nicht im Material an: {s1[3]}, {s1[4]} (erwartet (0.9, 0.1, 0.1), 700)")
    if m1[0] or m1[1]:
        err(f"Mitspieler an Land sieht den Effekt des Hosts: {m1}")
    # jetzt taucht der Mitspieler, der Host steht an Land
    st["hold"] = None
    to_slab(host())
    c = basin_center()
    st["hold_abs"] = None
    st["m"]["mate_hold"] = st["t"] + 4.0


def uw_mate_run():
    until = st["m"].get("mate_hold")
    if until and st["t"] < until:
        c = basin_center()
        mate_server().set_actor_location(unreal.Vector(c.x, c.y, c.z - 180.0), False, True)


def uw_unpossess():
    # wie nach dem Tod unter Wasser: die Figur bleibt im Wasser, wird aber nicht mehr gesteuert
    ch = host()
    st["m"]["uw_old"] = ch
    st["m"]["uw_pc"] = pc_of(ch)
    st["hold"] = (st["t"] + 2.0, -180.0)
    put(ch, 0.0, -180.0)


def uw_unpossess2():
    ch = st["m"]["uw_old"]
    before = uw_state(ch)
    st["m"]["uw_pc"].un_possess()
    st["m"]["uw_before"] = before


def uw_unpossess3():
    ch = st["m"]["uw_old"]
    after = uw_state(ch)
    print(f"{TAG} getauchte Figur: gesteuert {st['m']['uw_before'][:3]}, nach Abgabe der Steuerung {after[:3]}")
    if not st["m"]["uw_before"][1]:
        err("Versuch ungültig: Effekt war vor der Abgabe nicht an")
    if after[0] or after[1] or after[2]:
        err(f"nicht mehr gesteuerte Figur unter Wasser behält Bild/Ton: {after[:3]} (Tod unter Wasser, Befund wa26)")
    st["m"]["uw_pc"].possess(ch)


def uw_mate():
    s2 = uw_state(host())
    m2 = uw_state(mate_local())
    print(f"{TAG} Mitspieler getaucht (sein Fenster): {m2}; Host an Land: {s2}")
    if not (m2[0] and m2[1] and m2[2]):
        err(f"Mitspieler getaucht: Effekt fehlt in seinem Fenster {m2[:3]}")
    if s2[0] or s2[1] or s2[2]:
        err(f"Host an Land hat den Effekt noch: {s2[:3]}")
    st["m"]["mate_hold"] = None
    c = basin_center()
    mate_server().set_actor_location(unreal.Vector(c.x + 2500.0, c.y + 300.0, c.z + 150.0), False, True)


def uw_end():
    m3 = uw_state(mate_local())
    print(f"{TAG} Mitspieler wieder an Land: {m3}")
    if m3[0] or m3[1] or m3[2]:
        err(f"Mitspieler an Land hat den Effekt noch: {m3[:3]}")


def becken_heads():
    st["m"]["heads"] = []
    st["m"]["heads_on"] = True


def heads_run():
    if st["m"].get("heads_on"):
        st["m"]["heads"].append(part(host(), "BreathPoint").get_world_location().z - basin_center().z)


def becken_out():
    put(host(), 2500.0, 150.0)       # 25 m neben das Becken


def becken_land():
    m = mode(host())
    print(f"{TAG} außerhalb: Modus {m}")
    if "SWIMMING" in m:
        err("Figur schwimmt noch außerhalb des Beckens")


def diag():
    # Messwerte für die Fehlersuche (kein Urteil): Lage zum Spiegel, ESRPG-Luftwerte
    ch = host(); c = basin_center()
    vals = {}
    for n in ("Oxygen", "MaxOxygen", "ConsumeOxygen", "OxygenConsumption", "OxygenRegeneration", "ShouldDive"):
        try:
            vals[n] = ch.get_editor_property(n)
        except Exception as e:
            vals[n] = f"? ({type(e).__name__})"
    bp = part(ch, "BreathPoint")
    head = bp.get_world_location().z - c.z if bp else None
    print(f"{TAG} diag t={st['t']:.0f}s Figur z {ch.get_actor_location().z - c.z:+.0f} cm, Kopf {head if head is None else round(head)} cm zum Spiegel, {mode(ch)[-12:]}, {vals}")


def diag_down():
    put(host(), 0.0, -200.0)
    diag()


# ---------------------------------------------------------------- Tal: Fluss
def river_spline(w=None):
    r = unreal.GameplayStatics.get_all_actors_of_class(w or worlds()[0], unreal.WaterBodyRiver)
    if not r:
        raise RuntimeError("kein WaterBodyRiver in der Spielwelt")
    return r[0].get_water_spline()


def river_point(s):
    return river_spline().get_location_at_distance_along_spline(s, W)


def ground_z(x, y, top):
    hit = unreal.SystemLibrary.line_trace_single(worlds()[0], unreal.Vector(x, y, top + 300.0), unreal.Vector(x, y, top - 3000.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [host()] + water_actors(), unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple()[4].z if hit else None


def water_actors():
    # die Wasserflächen blocken Visibility (zum Anschauen fürs Trinken) – der Boden-Strahl muss sie überspringen
    if "water_actors" not in st["m"]:
        cls = unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume").generated_class()
        st["m"]["water_actors"] = list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], cls))
    return st["m"]["water_actors"]


def tal_goto():
    p = river_point(STRETCH[0] + 300.0)
    host().set_actor_location(unreal.Vector(p.x, p.y, p.z + 200.0), False, True)   # Umgebung lädt, Figur fällt ins Wasser


def naht_begin(depth):
    def f():
        st["m"]["naht"] = {"s": STRETCH[0] + 300.0, "depth": depth, "modes": [], "next": st["t"]}
    return f


def naht_run():
    # je Bild aufgerufen (über st["every"]): alle 0,4 s 5 m weiter entlang der Linie setzen, vorher Modus notieren
    n = st["m"].get("naht")
    if not n or st["t"] < n["next"]:
        return
    ch = host()
    if n["modes"] or n["s"] > STRETCH[0] + 300.0:
        n["modes"].append("SWIMMING" in mode(ch))
    if n["s"] > STRETCH[1] - 300.0:
        st["m"]["naht_done"] = (n["depth"], n["modes"])
        st["m"]["naht"] = None
        return
    p = river_point(n["s"])
    ch.set_actor_location(unreal.Vector(p.x, p.y, p.z + n["depth"]), False, True)
    n["s"] += 500.0
    n["next"] = st["t"] + 0.4


def naht_eval(name):
    def f():
        depth, modes = st["m"].get("naht_done", (None, []))
        bad = [i for i, ok in enumerate(modes) if not ok]
        print(f"{TAG} Nähte {name}: {len(modes)} Messpunkte auf {(STRETCH[1] - STRETCH[0]) / 100:.0f} m, nicht schwimmend an {bad}")
        if len(modes) < 15:
            err(f"Nähte {name}: nur {len(modes)} Messpunkte")
        if bad:
            err(f"Nähte {name}: Figur schwimmt nicht an Messpunkt(en) {bad} (je 5 m ab {STRETCH[0] / 100 + 3:.0f} m)")
    return f


def ufer_begin(i):
    def f():
        sp = river_spline()
        s = STRETCH[0] + (1500.0, 5000.0, 8500.0)[i]
        p = sp.get_location_at_distance_along_spline(s, W)
        d = sp.get_direction_at_distance_along_spline(s, W)
        l = (d.x ** 2 + d.y ** 2) ** 0.5 or 1.0
        nx, ny = -d.y / l, d.x / l                               # quer zum Fluss
        sx, sy = p.x + nx * 1500.0, p.y + ny * 1500.0            # 15 m neben der Mitte = am Ufer
        gz = ground_z(sx, sy, p.z + 2000.0)
        if gz is None:
            raise RuntimeError(f"kein Boden am Ufer (Station {i})")
        ch = host()
        ch.set_actor_location(unreal.Vector(sx, sy, gz + 110.0), False, True)
        st["m"]["ufer"] = {"dir": unreal.Vector(-nx, -ny, 0.0), "wz": p.z, "i": i, "until": st["t"] + 14.0, "start_gz": gz}
        print(f"{TAG} Ufer {i}: Start 15 m neben der Flussmitte, Boden {gz - p.z:+.0f} cm zum Spiegel")
    return f


def ufer_run():
    u = st["m"].get("ufer")
    if not u:
        return
    ch = host()
    if "SWIMMING" in mode(ch):
        loc = ch.get_actor_location()
        gz = ground_z(loc.x, loc.y, u["wz"] + 500.0)
        depth = (u["wz"] - gz) / 100.0 if gz is not None else None
        st["m"].setdefault("ufer_res", {})[u["i"]] = depth
        st["m"]["ufer"] = None
        return
    if st["t"] > u["until"]:
        st["m"].setdefault("ufer_res", {})[u["i"]] = "nie"
        st["m"]["ufer"] = None
        return
    ch.add_movement_input(u["dir"], 1.0, False)


def ufer_eval():
    res = st["m"].get("ufer_res", {})
    print(f"{TAG} Ufer: Wassertiefe beim Umschalten auf Schwimmen je Station: {res}")
    for i in range(3):
        d = res.get(i)
        if d is None or d == "nie":
            err(f"Ufer {i}: Figur kommt in 14 s nicht ins Schwimmen ({d})")
        elif not 0.6 <= d <= 1.2:
            err(f"Ufer {i}: Schwimmen beginnt bei {d:.2f} m Wassertiefe, erwartet 0,6–1,2 m")


def koop_put():
    w = worlds()[0]
    own = host()
    others = [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Character)
              if p != own and isinstance(p.get_controller(), unreal.PlayerController)]
    if not others:
        raise RuntimeError("kein Mitspieler")
    p = river_point(STRETCH[0] + 5000.0)
    own.set_actor_location(unreal.Vector(p.x + 300.0, p.y, p.z + 150.0), False, True)
    others[0].set_actor_location(unreal.Vector(p.x, p.y, p.z + 150.0), False, True)
    st["m"]["mate"] = others[0]


def koop_eval():
    srv = mode(st["m"]["mate"])
    ws = worlds()
    if len(ws) < 2:
        err("kein Mitspieler-Fenster")
        return
    cl = unreal.GameplayStatics.get_player_controller(ws[1], 0).get_controlled_pawn()
    cm = mode(cl)
    print(f"{TAG} Koop: Mitspieler auf dem Server {srv[-12:]}, in seinem Fenster {cm[-12:]}, Host {mode(host())[-12:]}")
    if "SWIMMING" not in srv or "SWIMMING" not in cm:
        err(f"Koop: Mitspieler schwimmt nicht überall (Server {srv}, Fenster {cm})")
    if "SWIMMING" not in mode(host()):
        err("Koop: Host schwimmt nicht")


def fluss_goto(frac):
    def f():
        sp = river_spline()
        p = sp.get_location_at_distance_along_spline(sp.get_spline_length() * frac, W)
        host().set_actor_location(unreal.Vector(p.x, p.y, p.z + 150.0), False, True)
    return f


def fluss_check(frac):
    def f():
        m = mode(host())
        st["m"].setdefault("fluss", []).append((frac, "SWIMMING" in m))
        if "SWIMMING" not in m:
            err(f"Fluss bei {frac * 100:.0f} % der Länge: Figur schwimmt nicht (Modus {m})")
    return f


def fluss_eval():
    print(f"{TAG} Fluss, Stellen (Anteil der Länge, schwimmt): {st['m'].get('fluss')}")


def pond_actor():
    cls = unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume").generated_class()
    ponds = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], cls) if str(a.get_editor_property("WaterType")) == "Teich"]
    if not ponds:
        raise RuntimeError("kein BP_AshWaterVolume mit WaterType Teich")
    return ponds[0]


def water_above(x, y, z_from, z_to):
    """Wasserfläche (Objekttyp Water, wie ESRPG CheckSwimming) senkrecht zwischen z_from und z_to? -> (Höhe, Actor) oder None"""
    hit = unreal.SystemLibrary.line_trace_single_for_objects(worlds()[0], unreal.Vector(x, y, z_from), unreal.Vector(x, y, z_to),
                                                             [unreal.ObjectTypeQuery.ECC_WATER], False, [], unreal.DrawDebugTrace.NONE, True)
    if not hit:
        return None
    t = hit.to_tuple()
    return t[4].z, t[9]


def teich_goto():
    a = pond_actor()
    o, e = a.get_actor_bounds(False)
    surface = a.get_actor_location().z
    host().set_actor_location(unreal.Vector(o.x, o.y, surface + 300.0), False, True)
    st["m"]["pond"] = (o, e, surface)


def teich_deep():
    # tiefste Stelle im 3-m-Raster suchen (Umgebung ist jetzt geladen), Figur dort hinstellen
    o, e, surface = st["m"]["pond"]
    best = None
    x = o.x - e.x + 300.0
    while x < o.x + e.x:
        y = o.y - e.y + 300.0
        while y < o.y + e.y:
            g = ground_z(x, y, surface)
            if g is not None and (best is None or g < best[2]):
                best = (x, y, g)
            y += 300.0
        x += 300.0
    if best is None:
        raise RuntimeError("kein Boden unter dem Teich gefunden")
    st["m"]["pond_spot"] = best
    st["m"]["pond_depth"] = (surface - best[2]) / 100.0
    print(f"{TAG} Teich: Spiegel z {surface / 100:.2f} m, tiefste Stelle {st['m']['pond_depth']:.2f} m bei ({best[0] / 100:.0f}, {best[1] / 100:.0f}) m")
    host().set_actor_location(unreal.Vector(best[0], best[1], best[2] + 110.0), False, True)


def teich_eval():
    ch = host()
    m = mode(ch)
    depth = st["m"]["pond_depth"]
    x, y, g = st["m"]["pond_spot"]
    o, e, surface = st["m"]["pond"]
    w = water_above(x, y, surface + 200.0, g - 10.0)
    names = None if w is None else (round(w[0] - surface), w[1].get_class().get_name() if w[1] else None)
    print(f"{TAG} Teich: Modus {m[-12:]}, Wasserfläche über dem Grund: {names} (Abweichung cm, Klasse)")
    if depth < 0.2:
        err(f"Teich: an der tiefsten Stelle nur {depth:.2f} m Wasser")
    if w is None:
        err("Teich: keine Wasserfläche vom Typ Water über der tiefsten Stelle")
    swims = "SWIMMING" in m
    if depth >= 1.3 and not swims:
        err(f"Teich: {depth:.2f} m tief, aber die Figur schwimmt nicht")
    if depth <= 0.9 and swims:
        err(f"Teich: nur {depth:.2f} m tief, aber die Figur schwimmt (Volume-Oberkante zu hoch?)")


def luft_goto():
    p = river_point(STRETCH[0] + 5000.0)
    host().set_actor_location(unreal.Vector(p.x, p.y, p.z + 150.0), False, True)


def luft_surface():
    ch = host()
    o2 = ch.get_editor_property("Oxygen")
    p = river_point(STRETCH[0] + 5000.0)
    head = part(ch, "BreathPoint").get_world_location().z - p.z
    print(f"{TAG} Fluss, 5 s an der Oberfläche: Luft {o2:.1f}, Kopf {head:+.0f} cm zum Spiegel, {mode(ch)[-12:]}")
    if "SWIMMING" not in mode(ch):
        err("Fluss: Figur schwimmt nicht")
    if o2 < 99.0:
        err(f"Fluss: an der Oberfläche geht Luft verloren ({o2:.1f}) – Wasserfläche wird nicht erkannt")
    st["m"]["o2"] = o2
    st["hold_abs"] = (st["t"] + 5.0, unreal.Vector(p.x, p.y, p.z - 170.0))


def luft_dive():
    o2 = host().get_editor_property("Oxygen")
    print(f"{TAG} Fluss, 5 s getaucht: Luft {st['m']['o2']:.1f} -> {o2:.1f}")
    if not o2 < st["m"]["o2"] - 6.0:
        err(f"Fluss: Luft sinkt beim Tauchen nicht ({st['m']['o2']:.1f} -> {o2:.1f})")


FRACS = (0.03, 0.25, 0.5, 0.75, 0.97)
# ---------------------------------------------------------------- Trinken und Krug (Testbecken)
def water_actor():
    cls = unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume").generated_class()
    found = unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], cls)
    if not found:
        raise RuntimeError("kein BP_AshWaterVolume in der Spielwelt")
    # V2 hat viele Wasserflächen (Fluss, Meer): die am Testbecken-Marker nehmen, nicht die erste
    m = unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshWaterTestCenter")
    if m:
        return min(found, key=lambda a: (a.get_actor_location() - m[0].get_actor_location()).length())
    return found[0]


def shallow():
    found = unreal.GameplayStatics.get_all_actors_with_tag(worlds()[0], "AshWaterTestShallow")
    if not found:
        raise RuntimeError("Marker AshWaterTestShallow fehlt")
    return found[0].get_actor_location()


def to_shallow(ch, dx=0.0):
    p = shallow()                                  # Marker liegt auf Spiegelhöhe, Flachzone 0,5 m darunter
    # Versatz entlang x: im V2-Badeteich ist das Flache ein schmaler Streifen am Nordufer (y 99 m), der in x verläuft
    ch.set_actor_location(unreal.Vector(p.x + dx, p.y, p.z + 60.0), False, True)


def pc_of(ch):
    return ch.get_controller()


def set_thirst(ch, value):
    ch.call_method("ChangeThirst", (value - ch.get_editor_property("Thirst"), False))


def interact(ch, release):
    water_actor().call_method("TryInteract_BPI", (release, pc_of(ch)))


def wcomp(ch):
    c = part(ch, "AshWater")
    if c is None:
        raise RuntimeError("Figur hat kein Bauteil AshWater")
    return c


def hold_fill(ch):
    # E gehalten (09.10.): ESRPG schickt pro Druck nur ein Signal (interact(..., False) = vorgemerkt); beim Halten schickt der
    # Spieler RequestFill -> Server ServerFill -> FillAtStation, das am vorgemerkten Wasser füllt. Hier direkt auf dem Server.
    wcomp(ch).call_method("FillAtStation")


def count(ch, item):
    return wcomp(ch).call_method("DebugCountItem", (item,))


def trinken_start():
    ch = host()
    to_shallow(ch)
    set_thirst(ch, 20.0)


def trinken_tap():
    ch = host()
    st["m"]["mode"] = mode(ch)
    st["m"]["t0"] = ch.get_editor_property("Thirst")
    interact(ch, False)
    interact(ch, True)


def trinken_check():
    ch = host()
    t = ch.get_editor_property("Thirst")
    print(f"{TAG} Trinken watend ({st['m']['mode'][-11:]}): Durst {st['m']['t0']:.1f} -> {t:.1f}")
    if "SWIMMING" in st["m"]["mode"]:
        err("Figur schwimmt in der Flachzone (sollte waten)")
    if abs(t - (st["m"]["t0"] + 25.0)) > 1.0:
        err(f"Trinken: Durst {st['m']['t0']:.1f} -> {t:.1f}, erwartet +25")
    st["m"]["t1"] = t
    can = water_actor().call_method("CheckCanInteract_BPI", (pc_of(ch),))
    print(f"{TAG} beim Trinken: Hinweis watend sichtbar {can}")
    if not can:
        err("watend fehlt der Trinken-Hinweis (CheckCanInteract_BPI falsch)")
    interact(ch, False)                              # sofort noch einmal: Sperre 2 s
    interact(ch, True)


def trinken_cooldown():
    ch = host()
    t = ch.get_editor_property("Thirst")
    print(f"{TAG} zweites Trinken nach 0,5 s: Durst {st['m']['t1']:.1f} -> {t:.1f} (erwartet unverändert)")
    if t > st["m"]["t1"] + 1.0:
        err(f"Trinken ohne Pause möglich ({st['m']['t1']:.1f} -> {t:.1f})")


def trinken_deep():
    ch = host()
    put(ch, 0.0, 100.0)


def trinken_swim_tap():
    ch = host()
    st["m"]["mode2"] = mode(ch)
    st["m"]["t2"] = ch.get_editor_property("Thirst")
    interact(ch, False)
    interact(ch, True)


def trinken_swim_check():
    ch = host()
    t = ch.get_editor_property("Thirst")
    print(f"{TAG} Trinken schwimmend ({st['m']['mode2'][-11:]}): Durst {st['m']['t2']:.1f} -> {t:.1f} (erwartet unverändert)")
    if "SWIMMING" not in st["m"]["mode2"]:
        err("Figur schwimmt in der Beckenmitte nicht")
    if t > st["m"]["t2"] + 1.0:
        err(f"Trinken im Schwimmen möglich ({st['m']['t2']:.1f} -> {t:.1f})")
    if water_actor().call_method("CheckCanInteract_BPI", (pc_of(ch),)):
        err("schwimmend erscheint der Trinken-Hinweis noch (CheckCanInteract_BPI wahr)")


def charges(ch, item):
    """(Anzahl, kleinste, größte Schluckzahl) eines Gegenstands in Inventar und Schnellleiste; ohne Treffer (0, 9999, -1)"""
    return tuple(wcomp(ch).call_method("DebugCharges", (item,)))


def krug_start():
    ch = host()
    to_shallow(ch)
    set_thirst(ch, 20.0)
    wcomp(ch).call_method("DebugGiveItem", ("Component_Jar", 2))


def krug_press():
    ch = host()
    st["m"]["jars"] = (count(ch, "Component_Jar"), charges(ch, "Usable_WaterJar"))
    st["m"]["t0"] = ch.get_editor_property("Thirst")
    interact(ch, False)


def krug_release():
    hold_fill(host())


def krug_check():
    ch = host()
    jars, bottles = count(ch, "Component_Jar"), charges(ch, "Usable_WaterJar")
    t = ch.get_editor_property("Thirst")
    print(f"{TAG} Füllen (E 0,8 s gehalten): leere Krüge {st['m']['jars'][0]} -> {jars}, Glasflaschen {st['m']['jars'][1]} -> {bottles}, "
          f"Durst {st['m']['t0']:.1f} -> {t:.1f}")
    if st["m"]["jars"][0] != 2:
        err(f"Vorbereitung: {st['m']['jars'][0]} leere Krüge statt 2")
    if jars != 0 or bottles != (2, 8, 8):
        err(f"Füllen: leere Krüge {jars} (erwartet 0), Glasflaschen {bottles} (erwartet 2 Stück mit je 8 Schlucken)")
    if abs(t - st["m"]["t0"]) > 1.0:
        err("Füllen hat auch getrunken")


# ---------------------------------------------------------------- Behälter mit Schlucken (Crafting Task 10)
CONTAINERS = (("Ash_Waterskin", 3), ("Ash_ClayJug", 5), ("Usable_WaterJar", 8))


def beh_start():
    ch = host()
    to_shallow(ch)
    set_thirst(ch, 20.0)
    for it, _ in CONTAINERS:
        wcomp(ch).call_method("DebugGiveCharged", (it, -1, False))


def beh_first():
    ch = host()
    got = {it: charges(ch, it) for it, _ in CONTAINERS}
    print(f"{TAG} Behälter neu (voll): {got}")
    for it, n in CONTAINERS:
        if got[it] != (1, n, n):
            err(f"{it}: {got[it]}, erwartet 1 Stück mit {n} Schlucken")
    st["m"]["t0"] = ch.get_editor_property("Thirst")
    if not use_item(ch, "Ash_Waterskin"):
        err("Trinkschlauch: Benutzen meldet Fehlschlag")


def beh_more():
    ch = host()
    t = ch.get_editor_property("Thirst")
    sk = charges(ch, "Ash_Waterskin")
    print(f"{TAG} ein Schluck aus dem Trinkschlauch: Durst {st['m']['t0']:.1f} -> {t:.1f} (erwartet +10 bis +20), Trinkschlauch {sk}")
    if sk != (1, 2, 2):
        err(f"Trinkschlauch nach einem Schluck {sk}, erwartet 1 Stück mit 2 Schlucken")
    if not (st["m"]["t0"] + 10.0 <= t <= st["m"]["t0"] + 20.0):
        err(f"ein Schluck wirkt nicht wie ein Krug (Durst {st['m']['t0']:.1f} -> {t:.1f})")
    res = [use_item(ch, it) for it in ("Ash_ClayJug", "Usable_WaterJar", "Ash_Waterskin", "Ash_Waterskin")]
    if not all(res):
        err(f"Benutzen Tonkrug, Glasflasche, 2× Trinkschlauch: {res}, erwartet alles wahr")


def beh_empty():
    ch = host()
    got = {it: charges(ch, it) for it, _ in CONTAINERS}
    print(f"{TAG} nach je einem Schluck aus Tonkrug und Glasflasche und dem Trinkschlauch leer getrunken: {got}")
    for it, want in (("Ash_Waterskin", (1, 0, 0)), ("Ash_ClayJug", (1, 4, 4)), ("Usable_WaterJar", (1, 7, 7))):
        if got[it] != want:
            err(f"{it}: {got[it]}, erwartet {want} (leer bleibt der Behälter liegen)")
    st["m"]["t2"] = ch.get_editor_property("Thirst")
    if use_item(ch, "Ash_Waterskin"):
        err("leerer Trinkschlauch lässt sich noch benutzen")


def beh_fill_prep():
    ch = host()
    t = ch.get_editor_property("Thirst")
    print(f"{TAG} vierter Schluck aus dem leeren Schlauch: Durst {st['m']['t2']:.1f} -> {t:.1f} (erwartet unverändert)")
    if abs(t - st["m"]["t2"]) > 1.0:
        err("aus dem leeren Trinkschlauch wurde getrunken")
    st["m"]["t3"] = t
    wcomp(ch).call_method("DebugGiveItem", ("Component_Jar", 2))
    wcomp(ch).call_method("DebugGiveCharged", ("Ash_ClayJug", 1, True))     # zweiter Tonkrug mit 1 Schluck in der Schnellleiste
    interact(ch, False)


def beh_fill_release():
    hold_fill(host())


def beh_fill_check():
    ch = host()
    got = {it: charges(ch, it) for it, _ in CONTAINERS}
    jars, t = count(ch, "Component_Jar"), ch.get_editor_property("Thirst")
    print(f"{TAG} nach E halten: {got}, leere Krüge {jars}, Durst {st['m']['t3']:.1f} -> {t:.1f}")
    for it, want in (("Ash_Waterskin", (1, 3, 3)), ("Ash_ClayJug", (2, 5, 5)), ("Usable_WaterJar", (3, 8, 8))):
        if got[it] != want:
            err(f"Füllen: {it} {got[it]}, erwartet {want} (alle Behälter in Inventar und Schnellleiste voll, 2 Krüge -> Flaschen)")
    if jars != 0:
        err(f"Füllen: noch {jars} leere Krüge")
    if abs(t - st["m"]["t3"]) > 1.0:
        err("Füllen hat auch getrunken")


# ---------------------------------------------------------------- selbst hergestellte Behälter füllen (Abnahme cf14, 09.10.)
def prof_of(ch):
    cls = unreal.load_asset("/Game/Ash/Systems/Crafting/AC_AshProfessions").generated_class()
    return ch.get_component_by_class(cls)


def gc_start():
    ch = host()
    for it, n in (("Ash_Leather", 2), ("Ash_Sinew", 1), ("Ash_ClayJug_Raw", 1)):
        wcomp(ch).call_method("DebugGiveItem", (it, n))
    prof_of(ch).call_method("DebugCraft", (unreal.Name("Ash_Recipe_Waterskin"), 1))    # echter ESRPG-Weg, 10 s
    prof_of(ch).call_method("DebugCraft", (unreal.Name("Ash_Recipe_ClayJug"), 1))      # danach, 20 s


def gc_fill_prep():
    ch = host()
    st["m"]["gc_before"] = {it: charges(ch, it) for it in ("Ash_Waterskin", "Ash_ClayJug")}
    print(f"{TAG} hergestellt: {st['m']['gc_before']}")
    to_shallow(ch)


def gc_press():
    interact(host(), False)


def gc_release():
    hold_fill(host())


def gc_check():
    ch = host()
    got = {it: charges(ch, it) for it in ("Ash_Waterskin", "Ash_ClayJug")}
    print(f"{TAG} hergestellt und gefüllt: {got}")
    for it, want in (("Ash_Waterskin", (1, 3, 3)), ("Ash_ClayJug", (1, 5, 5))):
        if got[it] != want:
            err(f"selbst hergestellt {it}: {got[it]}, erwartet {want}")


# ---------------------------------------------------------------- Leck-Uhr des Trinkschlauchs (gemeinsamer Takt)
LEAK = 2400.0


def mate_pawn():
    own = host()
    others = [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Character)
              if p != own and isinstance(p.get_controller(), unreal.PlayerController)]
    if not others:
        raise RuntimeError("kein Mitspieler")
    return others[0]


def bench_cont():
    cls = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Workbench").generated_class()
    found = unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], cls)
    if not found:
        raise RuntimeError("keine Werkbank auf L_AshTests_V2")
    cc = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent").generated_class()
    return found[0].get_component_by_class(cc)


def leak_state():
    own, mate = host(), mate_pawn()
    return {"Host": charges(own, "Ash_Waterskin"), "Mitspieler": charges(mate, "Ash_Waterskin"),
            "Werkbank": tuple(wcomp(own).call_method("DebugChargesIn", (bench_cont(), "Ash_Waterskin"))),
            "Tonkrug": charges(own, "Ash_ClayJug"), "Glasflasche": charges(own, "Usable_WaterJar")}


def leak_expect(label, skin):
    got = leak_state()
    print(f"{TAG} {label}: {got}")
    for k in ("Host", "Mitspieler", "Werkbank"):
        if got[k] != (1, skin, skin):
            err(f"{label}: Trinkschlauch {k} {got[k]}, erwartet 1 Stück mit {skin} Schlucken")
    if got["Tonkrug"] != (1, 5, 5) or got["Glasflasche"] != (1, 8, 8):
        err(f"{label}: Tonkrug {got['Tonkrug']} / Glasflasche {got['Glasflasche']} haben Wasser verloren")


def leck_start():
    own, mate = host(), mate_pawn()
    to_shallow(own)
    for it, _ in CONTAINERS:
        wcomp(own).call_method("DebugGiveCharged", (it, -1, False))
    wcomp(mate).call_method("DebugGiveCharged", ("Ash_Waterskin", -1, False))
    wcomp(own).call_method("DebugGiveChargedTo", (bench_cont(), "Ash_Waterskin", -1))


def leck_before():
    wcomp(host()).call_method("DebugSetLeakClock", (LEAK - 10.0,))


def leck_one():
    leak_expect("Uhr kurz vor 40 min", 3)
    wcomp(host()).call_method("DebugSetLeakClock", (LEAK + 1.0,))


def leck_many():
    leak_expect("Uhr nach 40 min", 2)
    wcomp(host()).call_method("DebugSetLeakClock", (4 * LEAK + 1.0,))


def leck_empty():
    leak_expect("Uhr nach 160 min", 0)
    interact(host(), False)


def leck_fill_release():
    hold_fill(host())


def leck_refill():
    got = leak_state()
    print(f"{TAG} nach E halten am Wasser: {got}")
    if got["Host"] != (1, 3, 3):
        err(f"Trinkschlauch des Hosts nach dem Füllen {got['Host']}, erwartet voll (3)")
    if got["Werkbank"] != (1, 0, 0) or got["Mitspieler"] != (1, 0, 0):
        err(f"Füllen am Wasser hat auch Werkbank {got['Werkbank']} oder Mitspieler {got['Mitspieler']} gefüllt")


# ---------------------------------------------------------------- Knopf „Behälter füllen“ am Brunnen (Crafting Task 10)
def brunnen(i):
    """Brunnen über den echten Weg öffnen (AC_AshProfessions.DebugQueueOpenBench -> TryInteract), im Fenster des Spielers
    (i = 1 Mitspieler, 0 Host) „Behälter füllen“ klicken -> leerer Trinkschlauch und Tonkrug mit 1 Schluck werden voll"""
    def pawn():
        return mate_pawn() if i else host()

    def a():
        ch = pawn()
        wcomp(ch).call_method("DebugGiveCharged", ("Ash_Waterskin", 0, False))
        wcomp(ch).call_method("DebugGiveCharged", ("Ash_ClayJug", 1, False))
        st["m"]["w0"] = (charges(ch, "Ash_Waterskin"), charges(ch, "Ash_ClayJug"))
        cls = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_Well").generated_class()
        wells = unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], cls)
        if not wells:
            raise RuntimeError("kein Brunnen (BP_Well) auf L_AshTests_V2")
        part(ch, "AshProfessions").call_method("DebugQueueOpenBench", (wells[0],))

    def b():
        cls = unreal.load_asset("/Game/Ash/UI/WBP_AshWellContainer").generated_class()
        found = list(unreal.WidgetLibrary.get_all_widgets_of_class(worlds()[i], cls, False))
        print(f"{TAG} Brunnen-Fenster beim {'Mitspieler' if i else 'Host'}: {len(found)}× WBP_AshWellContainer")
        if not found:
            raise RuntimeError("kein Brunnen-Fach WBP_AshWellContainer offen")
        if not found[0].get_editor_property("BtnFill").get_editor_property("tool_tip_widget"):
            raise RuntimeError("BtnFill ohne Ash-Tooltip (SetAshTip)")
        found[0].call_method("DebugQueueFillClick")

    def c():
        ch = pawn()
        got = (charges(ch, "Ash_Waterskin"), charges(ch, "Ash_ClayJug"))
        print(f"{TAG} nach dem Klick: Trinkschlauch {st['m']['w0'][0]} -> {got[0]} (erwartet voll 3), Tonkrug {st['m']['w0'][1]} -> {got[1]} (erwartet 5)")
        if got != ((1, 3, 3), (1, 5, 5)):
            err(f"Knopf „Behälter füllen“ hat nicht gefüllt: {got}")
    return [(12.0, a), (13.5, b), (15.5, c), (16.5, None)]


def koop_start():
    w = worlds()[0]
    own = host()
    others = [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Character)
              if p != own and isinstance(p.get_controller(), unreal.PlayerController)]
    if not others:
        raise RuntimeError("kein Mitspieler")
    mate = others[0]
    st["m"]["mate"] = mate
    to_shallow(own, -200.0)
    to_shallow(mate, 200.0)
    set_thirst(own, 20.0)
    set_thirst(mate, 30.0)


def koop_tap():
    own, mate = host(), st["m"]["mate"]
    st["m"]["k0"] = (own.get_editor_property("Thirst"), mate.get_editor_property("Thirst"))
    interact(mate, False)
    interact(mate, True)
    interact(own, False)                             # beide im selben Bild
    interact(own, True)


def koop_check():
    own, mate = host(), st["m"]["mate"]
    k1 = (own.get_editor_property("Thirst"), mate.get_editor_property("Thirst"))
    ws = worlds()
    cl = unreal.GameplayStatics.get_player_controller(ws[1], 0).get_controlled_pawn() if len(ws) > 1 else None
    ct = cl.get_editor_property("Thirst") if cl else None
    print(f"{TAG} Koop-Trinken: Host {st['m']['k0'][0]:.1f} -> {k1[0]:.1f}, Mitspieler {st['m']['k0'][1]:.1f} -> {k1[1]:.1f}, im Fenster des Mitspielers {ct}")
    if abs(k1[0] - (st["m"]["k0"][0] + 25.0)) > 1.0 or abs(k1[1] - (st["m"]["k0"][1] + 25.0)) > 1.0:
        err("Koop: nicht beide haben +25 Durst bekommen")
    if ct is None or abs(ct - k1[1]) > 1.5:
        err(f"Koop: Fenster des Mitspielers zeigt {ct}, Server {k1[1]:.1f}")


def use_item(ch, item):
    found = wcomp(ch).call_method("DebugPrepareUse", (item,))
    if not found:
        raise RuntimeError(f"{item} nicht im Inventar")
    return ch.call_method("ItemUsed_Server")


def benutzen_start():
    w = worlds()[0]
    own = host()
    others = [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Character)
              if p != own and isinstance(p.get_controller(), unreal.PlayerController)]
    if not others:
        raise RuntimeError("kein Mitspieler")
    st["m"]["mate"] = others[0]
    for ch in (own, others[0]):
        set_thirst(ch, 20.0)
        ch.call_method("ChangeHunger", (20.0 - ch.get_editor_property("Hunger"), False))
        wcomp(ch).call_method("DebugGiveItem", ("Usable_WaterJar", 1))
        wcomp(ch).call_method("DebugGiveItem", ("Usable_CookedMeat", 1))


def benutzen_use():
    for name, ch in (("Host", host()), ("Mitspieler", st["m"]["mate"])):
        before = (ch.get_editor_property("Thirst"), ch.get_editor_property("Hunger"), charges(ch, "Usable_WaterJar"), count(ch, "Component_Jar"), count(ch, "Usable_CookedMeat"))
        r1 = use_item(ch, "Usable_WaterJar")
        r2 = use_item(ch, "Usable_CookedMeat")
        st["m"]["use_" + name] = (before, r1, r2)


def benutzen_check():
    for name, ch in (("Host", host()), ("Mitspieler", st["m"]["mate"])):
        before, r1, r2 = st["m"]["use_" + name]
        after = (ch.get_editor_property("Thirst"), ch.get_editor_property("Hunger"), charges(ch, "Usable_WaterJar"), count(ch, "Component_Jar"), count(ch, "Usable_CookedMeat"))
        print(f"{TAG} Benutzen {name}: Rückgabe {r1}/{r2}; Durst {before[0]:.1f} -> {after[0]:.1f}, Hunger {before[1]:.1f} -> {after[1]:.1f}, "
              f"Glasflasche {before[2]} -> {after[2]}, leerer Krug {before[3]} -> {after[3]}, Fleisch {before[4]} -> {after[4]}")
        if not (r1 and r2):
            err(f"{name}: ItemUsed_Server meldet Fehlschlag ({r1}/{r2})")
        if not after[0] > before[0] + 5.0:
            err(f"{name}: Durst steigt nach dem Wasserkrug nicht")
        if not after[1] > before[1] + 5.0:
            err(f"{name}: Hunger steigt nach dem Fleisch nicht")
        if before[2] != (1, 8, 8) or after[2] != (1, 7, 7):
            err(f"{name}: Glasflasche {before[2]} -> {after[2]}, erwartet (1, 8, 8) -> (1, 7, 7): ein Schluck weniger, Flasche bleibt")
        if after[4] != before[4] - 1:
            err(f"{name}: Fleisch nicht verbraucht")
        if after[3] != before[3]:
            err(f"{name}: leerer Krug {before[3]} -> {after[3]}, erwartet unverändert (seit Task 10 kein Krug zurück)")
    ws = worlds()
    cl = unreal.GameplayStatics.get_player_controller(ws[1], 0).get_controlled_pawn() if len(ws) > 1 else None
    if cl is None or abs(cl.get_editor_property("Thirst") - st["m"]["mate"].get_editor_property("Thirst")) > 1.5:
        err("Fenster des Mitspielers zeigt seinen Durst nicht wie der Server")
    seen = charges(cl, "Usable_WaterJar") if cl else None
    print(f"{TAG} Glasflasche im Fenster des Mitspielers: {seen}")
    if seen != (1, 7, 7):
        err(f"Fenster des Mitspielers zeigt die Glasflasche als {seen}, erwartet (1, 7, 7)")


# ---------------------------------------------------------------- Nässe und Kälte (Testbecken)
def tcomp(ch):
    c = part(ch, "AshTemperature")
    if c is None:
        raise RuntimeError("Figur hat kein Bauteil AshTemperature")
    return c


def wet(ch):
    return wcomp(ch).get_editor_property("Wetness")


def to_slab(ch):
    # trockene Stelle neben dem Becken (fern vom Lagerfeuer der Testkarte). 10.10.: nicht mehr fest 11 m seitlich und 3 m unter dem
    # Spiegel – seit S7evens Becken-Umbau und der Suche nach dem tiefen Teil lag dieser Punkt im Wasser (Ausdauer/Nässe/Kälte rot).
    # Gesucht wird ein Boden außerhalb aller Wasserflächen (Grenzen + 1 m), erst seitlich, dann längs der Beckenlinie
    if "slab" not in st["m"]:
        c = basin_center()
        boxes = [w.get_actor_bounds(False) for w in water_actors()]
        def wet_xy(x, y):
            return any(abs(x - o.x) < e.x + 100.0 and abs(y - o.y) < e.y + 100.0 for o, e in boxes)
        skip = water_actors() + list(unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.Character))
        cands = [(0.0, dy) for dy in (1100.0, 1400.0, 1800.0, -1100.0, -1400.0, -1800.0)] + \
                [(dx, 0.0) for dx in (1500.0, 2000.0, 2500.0, -1500.0, -2000.0, -2500.0)]
        for dx, dy in cands:
            x, y = c.x + dx, c.y + dy
            if wet_xy(x, y):
                continue
            hit = unreal.SystemLibrary.line_trace_single(worlds()[0], unreal.Vector(x, y, c.z + 600.0), unreal.Vector(x, y, c.z - 800.0),
                                                         unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, skip, unreal.DrawDebugTrace.NONE, True)
            if hit:
                st["m"]["slab"] = unreal.Vector(x, y, hit.to_tuple()[4].z + 110.0)
                print(f"{TAG} trockene Stelle neben dem Becken: dx {dx:+.0f}, dy {dy:+.0f}, Boden {hit.to_tuple()[4].z - c.z:+.0f} cm zum Spiegel")
                break
        else:
            raise RuntimeError("keine trockene Stelle neben dem Testbecken gefunden")
    ch.set_actor_location(st["m"]["slab"], False, True)


def naesse_start():
    ch = host()
    wcomp(ch).call_method("ForceWetness", (0.0,))
    to_shallow(ch)


def naesse_wade():
    ch = host()
    w = wet(ch)
    inw = wcomp(ch).get_editor_property("bInWater")
    print(f"{TAG} Nässe nach 7 s Waten: {w:.1f} (im Wasser {inw}, {mode(ch)[-11:]})")
    if "SWIMMING" in mode(ch):
        err("Figur schwimmt in der Flachzone")
    if not 45.0 <= w <= 55.0:
        err(f"Waten: Nässe {w:.1f}, erwartet 50")
    if not inw:
        err("Waten: bInWater ist falsch")
    put(ch, 0.0, 100.0)


def naesse_swim():
    ch = host()
    w = wet(ch)
    print(f"{TAG} Nässe nach 3 s Schwimmen: {w:.1f}")
    if w < 99.0:
        err(f"Schwimmen: Nässe {w:.1f}, erwartet 100")
    # dieselbe Figur im Fenster des Mitspielers: Nässe muss dort ankommen (Replikation des Bauteils)
    seen = [wet(a) for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[1], ch.get_class()) if part(a, "AshWater")]
    print(f"{TAG} Nässe der Figuren im Fenster des Mitspielers: {[round(x, 1) for x in seen]}")
    if not seen or max(seen) < 99.0:
        err(f"Nässe kommt beim Mitspieler nicht an ({seen}, erwartet eine Figur mit 100)")
    to_slab(ch)


def naesse_out():
    ch = host()
    st["m"]["w0"] = wet(ch)
    st["m"]["inw"] = wcomp(ch).get_editor_property("bInWater")
    st["m"]["heat"] = tcomp(ch).call_method("GetHeatFromSources")
    st["m"]["heats"] = []
    st["m"]["gt0"] = unreal.GameplayStatics.get_time_seconds(worlds()[0])
    st["sample"] = {"next": st["t"] + 0.5, "until": st["t"] + 18.0}


def naesse_dry():
    ch = host()
    w = wet(ch)
    d = st["m"]["w0"] - w
    hs = st["m"]["heats"]
    # Spielzeit statt Echtzeit: läuft der Editor nicht im Vordergrund, weichen beide ab (04.10.: bis Faktor 2,7)
    game = unreal.GameplayStatics.get_time_seconds(worlds()[0]) - st["m"]["gt0"]
    air, fire = 100.0 / 360.0, 100.0 / 60.0
    mean = sum(hs) / max(len(hs), 1)
    want = game * (air + (fire - air) * min(max(mean / 12.5, 0.0), 1.0))
    print(f"{TAG} Trocknen in {game:.1f} s Spielzeit: {st['m']['w0']:.1f} -> {w:.1f} = -{d:.1f}; erwartet -{want:.1f} (Wärme {min(hs):.1f}..{max(hs):.1f}; ohne Wärme -{game * air:.1f})")
    ws = st["m"].get("wets", [])
    print(f"{TAG} Nässe je Sekunde: {ws}")
    print(f"{TAG} Schritte: {[round(a - b, 2) for a, b in zip(ws, ws[1:])]}")
    if len(hs) < 10 or abs(d - want) > max(2.0, 0.12 * want):
        err(f"Trocknen: {d:.1f} in 18 s, erwartet {want:.1f}")
    if st["m"]["inw"]:
        err("an Land meldet bInWater weiter wahr")
    r0 = wcomp(ch).call_method("GetDryRate", (0.0,))
    r1 = wcomp(ch).call_method("GetDryRate", (25.0,))
    r2 = wcomp(ch).call_method("GetDryRate", (6.25,))
    print(f"{TAG} Trocken-Tempo je Sekunde: ohne Wärme {r0:.3f}, am Lagerfeuer {r1:.3f}, halbe Wärme {r2:.3f}")
    if abs(r0 - air) > 0.01 or abs(r1 - fire) > 0.01 or abs(r2 - (air + fire) / 2) > 0.01:
        err(f"Trocken-Tempo {r0:.3f} / {r1:.3f} / {r2:.3f}, erwartet 0,278 / 1,667 / 0,972")


def kaelte_start():
    ch = host()
    water_actor().set_editor_property("WaterTemperatureOverride", 3.0)
    wcomp(ch).call_method("ForceWetness", (0.0,))
    to_slab(ch)


def kaelte_land0():
    tcomp(host()).call_method("ForceBodyTemperature", (50.0,))


def kaelte_land1():
    ch = host()
    t = tcomp(ch)
    st["m"]["land"] = (50.0 - t.get_editor_property("BodyTemperature"), t.get_editor_property("TargetTemperature"))
    infl = wcomp(ch).call_method("GetTemperatureInfluence")
    st["m"]["infl_dry"] = infl
    wcomp(ch).call_method("ForceWetness", (100.0,))


def kaelte_wet():
    ch = host()
    infl = wcomp(ch).call_method("GetTemperatureInfluence")
    print(f"{TAG} Einfluss (im Wasser, Wassertemperatur, Faktor Kleidung, Faktor Tempo): trocken {st['m']['infl_dry']}, nass an Land {infl}")
    if abs(st["m"]["infl_dry"][2] - 1.0) > 0.01 or abs(infl[2] - 0.5) > 0.03:
        err(f"Kleidung: Faktor trocken {st['m']['infl_dry'][2]}, nass {infl[2]}, erwartet 1,0 / 0,5")
    if infl[0]:
        err("nass an Land gilt als im Wasser")
    text = wcomp(ch).call_method("GetWetnessText")
    line = tcomp(ch).call_method("GetFatigueText")
    print(f"{TAG} Anzeige bei 100 % Nässe: Zusatz '{text}', Zeile '{line}'")
    if not ("nass 9" in text or "nass 100" in text) or text.strip() not in line or "digkeit" not in line:
        err(f"Anzeige: Nässe fehlt in der Zeile ('{line}')")
    put(ch, 0.0, 100.0)


def kaelte_water0():
    tcomp(host()).call_method("ForceBodyTemperature", (50.0,))


def kaelte_water1():
    ch = host()
    t = tcomp(ch)
    drop = 50.0 - t.get_editor_property("BodyTemperature")
    target = t.get_editor_property("TargetTemperature")
    infl = wcomp(ch).call_method("GetTemperatureInfluence")
    land_drop, land_target = st["m"]["land"]
    print(f"{TAG} Kälte in 5 s: an Land -{land_drop:.1f} (Ziel {land_target:.1f}), im 3-Grad-Wasser -{drop:.1f} (Ziel {target:.1f}), Einfluss {infl}")
    if not infl[0] or abs(infl[1] - 3.0) > 0.1 or abs(infl[3] - 3.0) > 0.1:
        err(f"im Wasser: Einfluss {infl}, erwartet (True, 3.0, …, 3.0)")
    if not target <= 36.0:
        err(f"Zielwert im 3-Grad-Wasser {target:.1f}, erwartet höchstens 36 (50 + (3 - 15) x 1,5 = 32)")
    if not drop >= max(2.0 * land_drop, 10.0):
        err(f"im Wasser fällt die Temperatur nicht deutlich schneller ({drop:.1f} gegen {land_drop:.1f} an Land)")
    water_actor().set_editor_property("WaterTemperatureOverride", -999.0)


# ---------------------------------------------------------------- Schwimm-Ausdauer (Testbecken)
def gtime():
    return unreal.GameplayStatics.get_time_seconds(worlds()[0])


def ausdauer_start():
    ch = host()
    ch.call_method("ChangeEnergy", (1000.0, False))
    put(ch, 0.0, 100.0)


def ausdauer_a():
    ch = host()
    st["m"]["e0"] = (ch.get_editor_property("Energy"), gtime(), mode(ch))


def ausdauer_b():
    ch = host()
    e0, t0, m0 = st["m"]["e0"]
    e1, dt = ch.get_editor_property("Energy"), gtime() - t0
    rate = wcomp(ch).get_editor_property("SwimStaminaPerSecond")
    print(f"{TAG} Ausdauer beim Schwimmen ({m0[-11:]}): {e0:.1f} -> {e1:.1f} in {dt:.1f} s Spielzeit (erwartet -{rate * dt:.1f}, {rate} je Sekunde)")
    if "SWIMMING" not in m0:
        err("Figur schwimmt nicht")
    if abs(rate - 1.25) > 0.01:
        err(f"Schwimm-Verbrauch {rate} je Sekunde, erwartet 1,25 (05.10.: 80 s statt 50 s)")
    if abs((e0 - e1) - rate * dt) > 2.5:
        err(f"Schwimmen: Ausdauer {e0 - e1:.1f} in {dt:.1f} s, erwartet {rate * dt:.1f} (keine Erholung)")
    ch.call_method("ChangeEnergy", (-1000.0, False))
    st["m"]["o0"] = (ch.get_editor_property("Oxygen"), gtime())


def ausdauer_c():
    ch = host()
    o0, t0 = st["m"]["o0"]
    o1, dt = ch.get_editor_property("Oxygen"), gtime() - t0
    c = basin_center()
    head = part(ch, "BreathPoint").get_world_location().z - c.z
    print(f"{TAG} Ausdauer leer, {dt:.1f} s an der Oberfläche (Kopf {head:+.0f} cm): Luft {o0:.1f} -> {o1:.1f} (erwartet -{100.0 / 45.0 * dt:.1f}), Ausdauer {ch.get_editor_property('Energy'):.1f}")
    if abs((o0 - o1) - 100.0 / 45.0 * dt) > 4.0:
        err(f"erschöpft: Luft {o0 - o1:.1f} in {dt:.1f} s, erwartet {100.0 / 45.0 * dt:.1f}")
    to_slab(ch)


def ausdauer_d():
    ch = host()
    e, o, regen = ch.get_editor_property("Energy"), ch.get_editor_property("Oxygen"), ch.get_editor_property("OxygenRegeneration")
    print(f"{TAG} 6 s an Land: Ausdauer {e:.1f}, Luft {o:.1f}, Luft-Erholung {regen:.1f}")
    if e < 20.0:
        err(f"an Land erholt sich die Ausdauer nicht ({e:.1f})")
    if o < 99.0 or regen < 49.0:
        err(f"an Land erholt sich die Luft nicht (Luft {o:.1f}, Erholung {regen:.1f}, erwartet 100 / 50)")


# ---------------------------------------------------------------- Tod: Nässe weg (Testbecken; der echte Tod ist Handtest)
def tod_start():
    ch = host()
    to_slab(ch)
    wcomp(ch).call_method("ForceWetness", (100.0,))


def tod_a():
    ch = host()
    st["m"]["w_alive"] = wcomp(ch).get_editor_property("Wetness")
    st["m"]["dead"] = ch
    ch.call_method("ChangeHealth", (-100000.0, False, None))


def tod_b():
    ch = st["m"]["dead"]
    alive = ch.get_editor_property("IsAlive")
    w = wcomp(ch).get_editor_property("Wetness")
    print(f"{TAG} Nässe lebend nach 2 s {st['m']['w_alive']:.1f}, 2,5 s nach dem Tod {w:.1f} (erwartet 0), IsAlive {alive}")
    if alive:
        err("Figur lebt noch (Schaden kam nicht an)")
    if st["m"]["w_alive"] < 90.0:
        err(f"Nässe vor dem Tod {st['m']['w_alive']:.1f}, erwartet nahe 100")
    if w > 0.01:
        err(f"Nässe nach dem Tod {w:.1f}, erwartet 0")


# ---------------------------------------------------------------- Teil aufheben (09.10., Abnahme wa31)
ITEM_CLS = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"


def icomp(ch):
    for c in pc_of(ch).get_components_by_class(unreal.ActorComponent):
        if c.get_class().get_name().startswith("BP_InteractionComponent"):
            return c
    raise RuntimeError("kein BP_InteractionComponent am Controller")


def target(ch):
    t = icomp(ch).get_editor_property("TargetActor")
    return t.get_class().get_name() if t else None


def auf_start():
    to_shallow(host())


def auf_aim():
    # Blick zur Beckenmitte (-X) und schräg nach unten; die Kamera der dritten Person steht hinter der Figur
    pc_of(host()).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-45.0, yaw=180.0))


def cam_ray():
    cm = unreal.GameplayStatics.get_player_camera_manager(worlds()[0], 0)
    return cm.get_camera_location(), cm.get_camera_rotation().get_forward_vector()


def auf_water():
    ch = host()
    t = target(ch)
    cam, fwd = cam_ray()
    # Stelle = wo der Blick 40 cm unter dem Spiegel ankommt (Gegenstand schwebt dort, Physik aus)
    z = shallow().z - 40.0
    k = (z - cam.z) / fwd.z if fwd.z < -0.05 else 0.0
    st["m"]["spot"] = cam + fwd * k
    o, e = water_actor().get_actor_bounds(False)
    inside = abs(st["m"]["spot"].x - o.x) < e.x - 50.0 and abs(st["m"]["spot"].y - o.y) < e.y - 50.0
    print(f"{TAG} Kamera {cam.x:.0f}/{cam.y:.0f}/{cam.z:.0f}, Stelle {st['m']['spot'].x:.0f}/{st['m']['spot'].y:.0f}/{z:.0f} im Becken {inside}")
    if not inside:
        raise RuntimeError("Blick-Stelle liegt nicht im Becken – Testaufbau anpassen")
    print(f"{TAG} Blick ins Wasser ohne Gegenstand: Ziel {t}")
    if not t or "AshWaterVolume" not in t:
        err(f"ohne Gegenstand zielt E nicht aufs Wasser ({t})")
    # Gegenstand: einer der Test-Tisch-Gegenstände (BP_Item, liegt fest) wird an die Stelle versetzt – auf dem Host = Server
    items = unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.load_asset(ITEM_CLS).generated_class())
    if not items:
        raise RuntimeError("kein BP_Item in der Karte (Test-Tisch fehlt?)")
    it = items[0]
    st["m"]["row"] = str(it.get_editor_property("ItemHandle").get_editor_property("row_name"))
    st["m"]["amt"] = it.get_editor_property("Amount")
    it.set_actor_location(st["m"]["spot"], False, True)
    st["m"]["item"] = it
    st["m"]["w0"] = count(ch, st["m"]["row"])


def auf_look():
    # genau auf die Mitte des Modells schauen (der Ursprung einer Fackel liegt neben dem dünnen Stiel)
    mesh = st["m"]["item"].get_component_by_class(unreal.StaticMeshComponent)
    c = unreal.SystemLibrary.get_component_bounds(mesh)[0]
    cam, _ = cam_ray()
    pc_of(host()).set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cam, c))


def auf_item():
    ch = host()
    t = target(ch)
    print(f"{TAG} Blick auf Gegenstand unter Wasser: Ziel {t}")
    wc, ic = wcomp(ch), icomp(ch)
    cam, fwd = cam_ray()
    rng = ic.get_editor_property("TraceRangefromCamera")
    hit = unreal.SystemLibrary.line_trace_single(worlds()[0], cam, cam + fwd * rng, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                 False, [ch, water_actor()], unreal.DrawDebugTrace.NONE, True)
    hp = hit.to_tuple() if hit else None
    print(f"{TAG} Messung: SeeHit {wc.get_editor_property('SeeHit')}, SeeThrough {wc.get_editor_property('SeeThrough')}, SeeWater {wc.get_editor_property('SeeWater')}, "
          f"Reichweite {rng}, Strahl ohne Wasser trifft {hp[9].get_actor_label() if hp and hp[9] else None} bei {hp[4] if hp else None}, Kamera {cam}")
    if not t or not t.startswith("BP_Item"):
        err(f"Gegenstand unter Wasser wird nicht anvisiert ({t})")
        return
    # E: ESRPG schickt das Ziel des Spielers an den Server, der ruft dort TryInteract_BPI am Ziel (wie hier)
    icomp(ch).get_editor_property("TargetActor").call_method("TryInteract_BPI", (True, pc_of(ch)))


def auf_check():
    ch = host()
    w1, t, row, amt = count(ch, st["m"]["row"]), target(ch), st["m"]["row"], st["m"]["amt"]
    print(f"{TAG} nach E: {row} {st['m']['w0']} -> {w1} (erwartet +{amt}), Ziel danach {t} (erwartet wieder Wasser)")
    if w1 != st["m"]["w0"] + amt:
        err(f"aufgehoben: {row} {st['m']['w0']} -> {w1}, erwartet +{amt}")
    if not t or "AshWaterVolume" not in t:
        err(f"nach dem Aufheben zielt E nicht wieder aufs Wasser ({t})")


# ---------------------------------------------------------------- Testkarte V2 mit Wasser-Plugins (29.10.)
import math as _m


def v2_fy(x):                                        # Mittellinie des Flusses wie testkarte_v2/landschaft.py (Meter)
    return 138 + 5 * _m.sin(2 * _m.pi * (x + 170) / 120)


V2_ORTE = {"fluss": (0.0, v2_fy(0.0)), "meer": (190.0, 0.0), "see": (-28.0, 82.0)}
V2_PLUGIN_BILD = {"fluss": True, "meer": True, "see": True}            # Meer: eigenes Bild (Oceanology-Bild fehlt im Spiel, 29.10.)
V2_FLACH = {"fluss": (20.0, v2_fy(20.0) + 7.2), "meer": (169.0, -40.0)}   # watend, Wasser etwa 0,45 m tief


def v2_put(ch, x, y, z):
    ch.set_actor_location(unreal.Vector(x * 100, y * 100, z * 100), False, True)


def v2_water(ch):
    # Wasserfläche (BP_AshWaterVolume), über der die Figur steht: deren Grenzen enthalten sie, bei mehreren die mit der nächsten Mitte
    # (Strahl auf dem Kanal WaterTrace geht in Python nicht: die Aufzählung kennt nur die ersten zwei Kanäle)
    p = ch.get_actor_location()
    best = None
    for a in unreal.GameplayStatics.get_all_actors_of_class(ch.get_world(), unreal.load_asset("/Game/Ash/Systems/Water/BP_AshWaterVolume").generated_class()):
        o, e = a.get_actor_bounds(False)
        if abs(p.x - o.x) <= e.x and abs(p.y - o.y) <= e.y:
            d = (p.x - o.x) ** 2 + (p.y - o.y) ** 2
            if best is None or d < best[0]:
                best = (d, a)
    if best is None:
        raise RuntimeError(f"keine Wasserfläche bei {p}")
    return best[1]


def v2_go(ort, z=1.0):
    def f():
        x, y = V2_ORTE[ort]
        v2_put(host(), x, y, z)
        st["m"]["ort"] = ort
    return f


def v2_swim():
    ch = host()
    m = mode(ch)
    st["m"]["o2"] = ch.get_editor_property("Oxygen")
    print(f"{TAG} {st['m']['ort']}: Modus {m[-12:]}, Luft {st['m']['o2']:.1f}")
    if "SWIMMING" not in m:
        err(f"{st['m']['ort']}: Figur schwimmt nicht (Modus {m})")
    x, y = V2_ORTE[st["m"]["ort"]]
    st["hold_abs"] = (st["t"] + 5.0, unreal.Vector(x * 100, y * 100, -200.0))      # 5 s 2 m unter der Oberfläche halten


def v2_dive():
    ch = host()
    o2 = ch.get_editor_property("Oxygen")
    s = uw_state(ch)
    w = v2_water(ch)
    print(f"{TAG} {st['m']['ort']}, 5 s getaucht: Luft {st['m']['o2']:.1f} -> {o2:.1f}, unter Wasser/eigenes Bild/Ton {s[:3]}, "
          f"Fläche {w.get_actor_label()} Typ {w.get_editor_property('WaterType')} Plugin-Bild {w.get_editor_property('bPluginUnderwater')}, nass {wet(ch):.0f}")
    if not o2 < st["m"]["o2"] - 6.0:
        err(f"{st['m']['ort']}: Luft sinkt beim Tauchen nicht ({st['m']['o2']:.1f} -> {o2:.1f})")
    plugin = V2_PLUGIN_BILD[st["m"]["ort"]]
    if not s[0] or s[1] == plugin or not s[2]:
        err(f"{st['m']['ort']}: getaucht erwartet Kamera unter Wasser, eigenes Bild {'AUS (Plugin zeigt seins)' if plugin else 'AN'}, Ton an – ist {s[:3]}")
    if w.get_editor_property("bPluginUnderwater") != plugin:
        err(f"{st['m']['ort']}: Wasserfläche {w.get_actor_label()} Plugin-Kennzeichen {w.get_editor_property('bPluginUnderwater')}, erwartet {plugin}")
    if wet(ch) < 99.0:
        err(f"{st['m']['ort']}: nach dem Schwimmen nicht ganz nass ({wet(ch):.0f})")


def v2_shallow(ort):
    def f():
        ch = host()
        x, y = V2_FLACH[ort]
        v2_put(ch, x, y, 0.6)
        set_thirst(ch, 20.0)
        wcomp(ch).call_method("DebugGiveCharged", ("Ash_Waterskin", 0, False))
    return f


def v2_drink():
    ch = host()
    w = v2_water(ch)
    st["m"]["mode"], st["m"]["t0"], st["m"]["w"] = mode(ch), ch.get_editor_property("Thirst"), w
    w.call_method("TryInteract_BPI", (False, pc_of(ch)))
    w.call_method("TryInteract_BPI", (True, pc_of(ch)))


def v2_drink_check(erwartet):
    def f():
        ch = host()
        t = ch.get_editor_property("Thirst")
        print(f"{TAG} {st['m']['ort']} watend ({st['m']['mode'][-11:]}) an {st['m']['w'].get_actor_label()}: Durst {st['m']['t0']:.1f} -> {t:.1f} (erwartet {erwartet:+.0f})")
        if "SWIMMING" in st["m"]["mode"]:
            err(f"{st['m']['ort']}: Figur schwimmt an der Flachstelle (sollte waten)")
        if abs(t - (st["m"]["t0"] + erwartet)) > 1.0:
            err(f"{st['m']['ort']}: Durst {st['m']['t0']:.1f} -> {t:.1f}, erwartet {erwartet:+.0f}")
    return f


def v2_fill():
    ch = host()                                     # E halten (nach der 2-s-Sperre des Trinkens): vormerken, dann füllen
    st["m"]["w"].call_method("TryInteract_BPI", (False, pc_of(ch)))
    wcomp(ch).call_method("FillAtStation")


def v2_fill_check(voll):
    def f():
        n, lo, hi = charges(host(), "Ash_Waterskin")
        print(f"{TAG} {st['m']['ort']}: Trinkschlauch nach E halten {lo}..{hi} Schlucke (erwartet {'3' if voll else '0'})")
        if (hi != 3) if voll else (hi != 0):
            err(f"{st['m']['ort']}: Trinkschlauch {lo}..{hi} Schlucke, erwartet {'voll (3)' if voll else 'leer (0, Meerwasser)'}")
    return f


def v2_floor():
    # unsichtbarer Meeresboden (BlockingVolume, blockt Figuren, nicht Sichtstrahlen): da, Oberkante −8 m, reicht weit hinaus
    fl = [a for a in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.BlockingVolume) if a.get_actor_label() == "AshWater_Meer_Boden"]
    if not fl:
        err("kein Meeresboden AshWater_Meer_Boden")
        return
    o, e = fl[0].get_actor_bounds(False)
    blockt = fl[0].get_component_by_class(unreal.PrimitiveComponent).get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)
    print(f"{TAG} Meeresboden: Oberkante {(o.z + e.z) / 100:.2f} m, x {(o.x - e.x) / 100:.0f}..{(o.x + e.x) / 100:.0f} m, Figuren {blockt}")
    if abs((o.z + e.z) / 100 + 8.0) > 0.2 or o.x + e.x < 60000 or blockt != unreal.CollisionResponseType.ECR_BLOCK:
        err(f"Meeresboden falsch: Oberkante {(o.z + e.z) / 100:.2f} m, bis x {(o.x + e.x) / 100:.0f} m, Figuren {blockt}")


def v2_eigen():
    # Gegenprobe ohne Plugin-Kennzeichen (nur in der Spielwelt umgestellt): dann gilt wieder das eigene Unterwasser-Bild
    ch = host()
    v2_water(ch).set_editor_property("bPluginUnderwater", False)
    wcomp(ch).call_method("UnderwaterOff")
    x, y = V2_ORTE[st["m"]["ort"]]
    st["hold_abs"] = (st["t"] + 1.5, unreal.Vector(x * 100, y * 100, -200.0))    # weiter getaucht halten


def v2_eigen_check():
    s = uw_state(host())
    print(f"{TAG} ohne Plugin-Kennzeichen getaucht: unter Wasser/eigenes Bild/Ton {s[:3]}")
    if not (s[0] and s[1] and s[2]):
        err(f"ohne Plugin-Kennzeichen fehlt das eigene Unterwasser-Bild: {s[:3]}")


def v2_koop_put():
    st["m"]["mate"] = mate_server()
    x, y = V2_ORTE["meer"]
    v2_put(st["m"]["mate"], x, y + 5.0, 1.0)


def v2_koop_swim():
    srv, cl = mode(st["m"]["mate"]), mode(mate_local())
    print(f"{TAG} Koop Meer: Mitspieler auf dem Server {srv[-12:]}, in seinem Fenster {cl[-12:]}")
    if "SWIMMING" not in srv or "SWIMMING" not in cl:
        err(f"Koop: Mitspieler schwimmt im Meer nicht überall (Server {srv}, Fenster {cl})")
    m = st["m"]["mate"]
    x, y = V2_FLACH["meer"]
    v2_put(m, x, y, 0.6)
    set_thirst(m, 50.0)
    st["m"]["h0"] = host().get_editor_property("Thirst")


def v2_koop_drink():
    m = st["m"]["mate"]
    st["m"]["t0"] = m.get_editor_property("Thirst")
    w = v2_water(m)
    w.call_method("TryInteract_BPI", (False, pc_of(m)))
    w.call_method("TryInteract_BPI", (True, pc_of(m)))


def v2_koop_check():
    m, cl = st["m"]["mate"], mate_local()
    ts, tc, h = m.get_editor_property("Thirst"), cl.get_editor_property("Thirst"), host().get_editor_property("Thirst")
    print(f"{TAG} Koop Salzwasser: Mitspieler-Durst Server {st['m']['t0']:.1f} -> {ts:.1f}, in seinem Fenster {tc:.1f}; Host {st['m']['h0']:.1f} -> {h:.1f}")
    if abs(ts - (st["m"]["t0"] - 10.0)) > 1.0 or abs(tc - ts) > 1.0:
        err(f"Koop: Salzwasser beim Mitspieler Server {ts:.1f} / Fenster {tc:.1f}, erwartet {st['m']['t0'] - 10.0:.1f}")
    if abs(h - st["m"]["h0"]) > 1.0:
        err(f"Koop: Host-Durst hat sich mitverändert ({st['m']['h0']:.1f} -> {h:.1f})")

def v2_drift_start(who, ort):
    # who: "host" oder "mate"; Figur ohne Eingabe ins Wasser setzen, Lage später messen
    def f():
        ch = host() if who == "host" else mate_server()
        x, y = V2_ORTE[ort]
        v2_put(ch, x, y + (4.0 if who == "mate" else 0.0), 1.0)
        st["m"]["drift"] = (who, ort)
    return f


def v2_drift_mark():
    who, ort = st["m"]["drift"]
    ch = host() if who == "host" else mate_server()
    st["m"]["p0"], st["m"]["t0"] = ch.get_actor_location(), st["t"]


def v2_drift_check(min_ms, max_ms):
    def f():
        who, ort = st["m"]["drift"]
        ch = host() if who == "host" else mate_server()
        w = v2_water(ch)
        fwd = w.get_actor_forward_vector()
        d = ch.get_actor_location() - st["m"]["p0"]
        dt = max(st["t"] - st["m"]["t0"], 0.1)
        along = (d.x * fwd.x + d.y * fwd.y) / 100 / dt
        side = abs(d.x * fwd.y - d.y * fwd.x) / 100 / dt
        txt = (f"{ort} ({'Mitspieler' if who == 'mate' else 'Host'}): treibt {along:.2f} m/s flussabwärts, quer {side:.2f} m/s, "
               f"Fläche {w.get_actor_label()} FlowInput {w.get_editor_property('FlowInput'):.2f}, MaxSwim {ch.get_editor_property('character_movement').get_editor_property('max_swim_speed'):.0f}")
        if who == "mate":
            cl = mate_local().get_actor_location()
            gap = (cl - ch.get_actor_location()).length() / 100
            txt += f", Abstand Server/Fenster {gap:.2f} m"
            if gap > 0.5:
                err(f"Strömung Koop: Mitspieler auf dem Server und in seinem Fenster {gap:.2f} m auseinander")
        print(f"{TAG} Strömung {txt}")
        if "SWIMMING" not in mode(ch):
            err(f"Strömung {ort}: Figur schwimmt nicht ({mode(ch)})")
        if not min_ms <= along <= max_ms:
            err(f"Strömung {ort}: treibt {along:.2f} m/s, erwartet {min_ms}–{max_ms}")
    return f


def ton_run():
    # Schwimm-Eingabe für v2_ton: st["push"] = (Ende, Figur, Richtung)
    p = st.get("push")
    if p and st["t"] < p[0]:
        p[1].add_movement_input(p[2], 1.0, True)


def strokes(ch, w=None):
    # Platscher, die dieser Rechner für die Figur ch gezählt hat (Bauteil AC_AshWater)
    return wcomp(ch).get_editor_property("StrokeCount")


def v2_ton_swim(who, ort, dz=1.0, dive=False):
    def f():
        ch = host() if who == "host" else mate_server()
        x, y = V2_ORTE[ort]
        v2_put(ch, x, y + (4.0 if who == "mate" else 0.0), dz)
        st["m"]["ton"] = (who, ort, dive)
    return f


def v2_ton_mark():
    who, ort, dive = st["m"]["ton"]
    ch = host() if who == "host" else mate_server()
    # gezählt wird beim Host-Rechner: eigene Figur bzw. die Kopie des Mitspielers in der Host-Welt (die Eingabe kommt beim Mitspieler
    # aus seinem eigenen Fenster)
    mover = ch if who == "host" else mate_local()
    st["push"] = (st["t"] + 4.0, mover, unreal.Vector(-1.0, 0.0, 0.0))
    if dive:
        p = ch.get_actor_location()
        st["hold_abs"] = (st["t"] + 4.0, unreal.Vector(p.x, p.y, -250.0))
    st["m"]["s0"] = strokes(ch)


def v2_ton_check(lo, hi):
    def f():
        who, ort, dive = st["m"]["ton"]
        ch = host() if who == "host" else mate_server()
        n = strokes(ch) - st["m"]["s0"]
        print(f"{TAG} Ton {ort} {'getaucht ' if dive else ''}({'Mitspieler, gezählt beim Host' if who == 'mate' else 'Host'}): {n} Platscher in 4 s, Modus {mode(ch)[-12:]}")
        if not lo <= n <= hi:
            err(f"Ton {ort}{' getaucht' if dive else ''}: {n} Platscher in 4 s, erwartet {lo}–{hi}")
    return f


def v2_ton_ambient(label, x, y):
    def f():
        v2_put(host(), x, y, 1.0)
        st["m"]["amb"] = label
    return f


def v2_ton_ambient_check():
    w = worlds()[0]
    label = st["m"]["amb"]
    a = [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.AmbientSound) if x.get_actor_label() == label]
    on = bool(a) and a[0].get_editor_property("audio_component").is_playing()
    print(f"{TAG} Ton {label}: {'spielt' if on else 'still' if a else 'fehlt'}")
    if not on:
        err(f"Ton {label} spielt nicht")


def fx_counts(ch):
    c = wcomp(ch)
    return c.get_editor_property("EntryFxCount"), c.get_editor_property("bBubbles"), c.get_editor_property("BubbleCount")


def mate_view_of_host():
    # Kopie der Host-Figur im Fenster des Mitspielers
    w = worlds()[1]
    me = mate_local()
    hp = host().get_actor_location()
    o = [p for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Character) if p != me and part(p, "AshWater")]
    return min(o, key=lambda p: (p.get_actor_location() - hp).length()) if o else None


def v2_fx_jump():
    ch = host()
    x, y = V2_ORTE["meer"]
    st["m"]["fx0"] = (fx_counts(ch)[0], fx_counts(mate_view_of_host())[0])
    v2_put(ch, x, y, 8.0)                      # 8 m über dem Wasser fallen lassen (> 3 m/s beim Eintauchen)


def v2_fx_jump_check():
    ch = host()
    h, m = fx_counts(ch)[0] - st["m"]["fx0"][0], fx_counts(mate_view_of_host())[0] - st["m"]["fx0"][1]
    print(f"{TAG} Fx Sprung ins Meer: Spritzer beim Host {h}, im Fenster des Mitspielers {m}, Modus {mode(ch)[-12:]}")
    if h != 1 or m != 1:
        err(f"Fx: Sprung ins Meer gibt Spritzer Host {h} / Mitspieler-Fenster {m}, erwartet je 1")


def v2_fx_dive():
    p = host().get_actor_location()
    st["hold_abs"] = (st["t"] + 3.0, unreal.Vector(p.x, p.y, -300.0))


def v2_fx_dive_check(unter):
    def f():
        ch = host()
        e, b, n = fx_counts(ch)
        fx = wcomp(ch).get_editor_property("BubblesFx")
        an = bool(fx) and fx.is_active() and fx.get_attach_socket_name() == "head"
        print(f"{TAG} Fx {'getaucht' if unter else 'aufgetaucht'}: Blasen {b}, Effekt aktiv am Kopf {an}, bisher {n}x angelegt, Kopf z {ch.get_editor_property('mesh').get_socket_location('head').z / 100:.2f} m")
        if unter and not (b and an):
            err(f"Fx: getaucht keine Kopfblasen (Blasen {b}, Effekt am Kopf {an})")
        if not unter and (b or an):
            err(f"Fx: aufgetaucht noch Kopfblasen (Blasen {b}, Effekt {an})")
    return f


def v2_fx_up():
    x, y = V2_ORTE["meer"]
    v2_put(host(), x, y, 0.5)


def v2_fx_step(ort):
    # ESRPG-Schritt-Bauteile der Figur (je Fuß eins): Untergrund prüfen, 4. Wert = Platscher
    def f():
        ch = host()
        if ort == "land":
            v2_put(ch, 120.0, 0.0, 3.0)
        else:
            x, y = V2_FLACH[ort]
            v2_put(ch, x, y, 0.6)
        st["m"]["step"] = ort
    return f


def v2_fx_step_check():
    ch, ort = host(), st["m"]["step"]
    fs = [c for c in ch.get_components_by_class(unreal.ActorComponent) if "Footstep" in c.get_class().get_name()]
    res = [c.call_method("CheckSurface") for c in fs]
    splash = [bool(r[3]) for r in res if r and r[0]]
    print(f"{TAG} Fx Schritt {ort}: {len(fs)} Schritt-Bauteile, Platscher {splash}, Modus {mode(ch)[-12:]}")
    if not splash:
        err(f"Fx Schritt {ort}: kein Untergrund gefunden")
    elif ort == "land" and any(splash):
        err(f"Fx Schritt an Land meldet Wasser {splash}")
    elif ort != "land" and not all(splash):
        err(f"Fx Schritt {ort} (watend) erkennt kein Wasser {splash}")


def v2_fx_bild_start():
    # vom Strand aufs Meer schauen; Spritzer werden 6 m vor der Figur wiederholt gesetzt
    ch = host()
    v2_put(ch, 163.0, 0.0, 2.0)
    pc_of(ch).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-12.0, yaw=0.0))
    st["m"]["bild"] = 0


def v2_fx_bild(name, fx, scale):
    def f():
        w = worlds()[0]
        sys_ = unreal.load_asset(f"/Game/Vendor/EasySwim/WaterVisuals/EpicContent/{fx}")
        unreal.GameplayStatics.spawn_emitter_at_location(w, sys_, unreal.Vector(16900.0, 0.0, -50.0), unreal.Rotator(), unreal.Vector(scale, scale, scale))
        st["m"]["shot"] = (st["t"] + (0.2 if fx == "P_SmallSplash" else 0.35), name)
    return f


def fx_shot_run():
    s_ = st["m"].get("shot") if st.get("m") else None
    if s_ and st["t"] >= s_[0]:
        st["m"]["shot"] = None
        unreal.SystemLibrary.execute_console_command(worlds()[0], "HighResShot 1280x720")
        print(f"{TAG} Fx Bild {s_[1]} aufgenommen")


def haut(ch):
    # (Rauheit, Glanz) je Haut-Material (Körper, Gesicht) der Figur
    out = []
    for c in ch.get_components_by_class(unreal.SkeletalMeshComponent):
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if isinstance(m, unreal.MaterialInstanceDynamic) and m.get_base_material().get_name() in ("M_AshSkinBaked", "M_AshFaceBaked", "M_skin_unified_baked"):
                out.append((c.get_name(), round(m.get_scalar_parameter_value("Roughness Global Multiply Post-Bake"), 2),
                            round(m.get_scalar_parameter_value("Specular Global Multiply Post-Bake"), 2)))
    return out


def v2_nass_start():
    ch = host()
    v2_put(ch, 163.0, 0.0, 2.0)
    pc_of(ch).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-10.0, yaw=180.0))
    wcomp(ch).call_method("DebugSetWetness", (0.0,))


def v2_nass_set(wert, bild):
    def f():
        wcomp(host()).call_method("DebugSetWetness", (wert,))
        st["m"]["shot"] = (st["t"] + 1.0, bild)
    return f


def v2_nass_check(soll_r, soll_s):
    def f():
        r, sp = soll_r, soll_s
        if r is None:                                              # nass: Tuning-Werte des Bauteils
            r, sp = (round(wcomp(host()).get_editor_property(n), 2) for n in ("WetSkinRoughness", "WetSkinSpecular"))
        h, m = haut(host()), haut(mate_view_of_host())
        print(f"{TAG} Nass {r}/{sp}: Host {h}; im Fenster des Mitspielers {m}")
        teile = {x[0] for x in h}
        if len(teile) < 2:
            err(f"Nass: Haut nicht an Körper und Gesicht gefunden ({sorted(teile)})")
        for name, xs in (("Host", h), ("Mitspieler-Fenster", m)):
            bad = [x for x in xs if abs(x[1] - r) > 0.05 or abs(x[2] - sp) > 0.05]
            if not xs or bad:
                err(f"Nass {name}: Haut erwartet Rauheit {r} / Glanz {sp}, ist {bad or 'keine'}")
    return f


ITEM_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item"


def treib_items(w):
    return list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_asset(ITEM_C).generated_class()))


def treib_row(a):
    return str(a.get_editor_property("ItemHandle").get_editor_property("row_name"))


def v2_treib_start():
    # drei Gegenstände mit verschiedenen Zeilen aus der Karte nehmen und 1,5 m über Meer, Badeteich und Fluss fallen lassen
    seen, pick = set(), []
    for a in sorted(treib_items(worlds()[0]), key=treib_row):
        if treib_row(a) not in seen:
            seen.add(treib_row(a)); pick.append(a)
        if len(pick) == 3:
            break
    st["m"]["treib"] = []
    for a, ort in zip(pick, ("meer", "see", "fluss")):
        x, y = V2_ORTE[ort]
        a.set_actor_location(unreal.Vector(x * 100 + 300.0, y * 100, 100.0), False, True)
        a.get_editor_property("root_component").set_simulate_physics(True)
        st["m"]["treib"].append((a, ort, treib_row(a)))
    print(f"{TAG} Treiben: {[(r, o) for _, o, r in st['m']['treib']]}")


def treib_run():
    # Höhen des Meer-Gegenstands zwischen Messbeginn und Prüfung (Wellen heben und senken ihn)
    tr = st["m"].get("treib") if st.get("m") else None
    if tr and "treib0" in st["m"]:
        st["m"].setdefault("meer_z", []).append(tr[0][0].get_actor_location().z)


def v2_treib_mark():
    st["m"]["treib0"] = [a.get_actor_location() for a, _, _ in st["m"]["treib"]]


def v2_treib_check():
    mz = st["m"].get("meer_z", [0.0])
    print(f"{TAG} Treiben Meer-Welle: Höhe {min(mz) / 100:.2f}..{max(mz) / 100:.2f} m in {len(mz)} Bildern")
    if max(mz) - min(mz) < 5.0:
        err(f"Treiben Meer: Gegenstand geht nicht mit den Wellen (Spanne {max(mz) - min(mz):.1f} cm)")
    for (a, ort, r), p0 in zip(st["m"]["treib"], st["m"]["treib0"]):
        p = a.get_actor_location()
        body = a.get_editor_property("root_component")
        v = body.get_physics_linear_velocity()
        w = v2_water(a)
        fwd = w.get_actor_forward_vector()
        along = ((p.x - p0.x) * fwd.x + (p.y - p0.y) * fwd.y) / 100
        side = abs((p.x - p0.x) * fwd.y - (p.y - p0.y) * fwd.x) / 100
        cli = [c for c in treib_items(worlds()[1]) if treib_row(c) == r]
        gap = min(((c.get_actor_location() - p).length() for c in cli), default=9999.0) / 100
        fl = part(a, "AshFloat")
        inw = fl.get_editor_property("bInWater") if fl else None
        print(f"{TAG} Treiben {ort} ({r}): Höhe {p.z / 100:.2f} m, in 4 s {along:.2f} m flussabwärts / {side:.2f} m quer, "
              f"Tempo senkrecht {v.z / 100:.2f} m/s, im Wasser {inw}, beim Mitspieler {gap:.2f} m daneben")
        if fl is None:
            err(f"Treiben {ort}: BP_Item hat kein Bauteil AshFloat")
        if not -1.1 <= p.z / 100 <= -0.1 or (ort != "meer" and abs(v.z) > 30.0):     # im Meer hebt und senkt die Welle
            err(f"Treiben {ort}: Gegenstand schwimmt nicht an der Oberfläche (Höhe {p.z / 100:.2f} m, senkrecht {v.z / 100:.2f} m/s)")
        if ort == "fluss" and along < 1.0:
            err(f"Treiben Fluss: Strömung nimmt den Gegenstand nicht mit ({along:.2f} m in 4 s)")
        if ort != "fluss" and (abs(along) > 0.6 or side > 0.6):
            err(f"Treiben {ort}: Gegenstand treibt im stehenden Wasser davon ({along:.2f} / {side:.2f} m)")
        if gap > 0.5:
            err(f"Treiben {ort}: beim Mitspieler {gap:.2f} m woanders")


def v2_ufer_check():
    w = worlds()[0]
    z = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.OceanologyWaterParent):
        rvt = a.get_editor_property("rvt")
        hm = rvt.get_editor_property("t_heightmap")
        z.append((a.get_actor_label(), hm.get_name() if hm else None, round(rvt.get_editor_property("water_z_min"))))
    print(f"{TAG} Ufer: Höhenaufnahme je Gewässer {z}")
    if not z or any(h is None for _, h, _ in z):
        err(f"Ufer: Gewässer ohne Höhenaufnahme {z}")


def v2_ufer_blick(yaw, pitch, name):
    def f():
        ch = host()
        v2_put(ch, 163.0, -30.0, 2.0)
        pc_of(ch).set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
        st["m"]["shot"] = (st["t"] + 1.5, name)
    return f


LEIST = [("alles Wasser", []), ("ohne Meer", ["Ash_Meer"]), ("ohne Meer und Fluss", ["Ash_Meer", "Ash_Fluss"]),
         ("ohne Wasser", ["Ash_Meer", "Ash_Fluss", "Ash_Badeteich"])]


def leist_run(dt):
    m = st.get("m", {})
    if m.get("leist_on"):
        m.setdefault("leist_dt", []).append(dt)


def v2_leist_start():
    w = worlds()[0]
    st["m"]["maxfps"] = unreal.SystemLibrary.get_console_variable_float_value("t.MaxFPS")
    unreal.SystemLibrary.execute_console_command(w, "t.MaxFPS 1000")
    ch = host()
    v2_put(ch, 150.0, -20.0, 3.0)
    pc_of(ch).set_control_rotation(unreal.Rotator(roll=0.0, pitch=-8.0, yaw=60.0))
    st["m"]["leist"] = []


def v2_leist_stage(i):
    def f():
        w = worlds()[0]
        name, hide = LEIST[i]
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
            if a.get_actor_label() in ("Ash_Meer", "Ash_Fluss", "Ash_Badeteich"):
                a.set_actor_hidden_in_game(a.get_actor_label() in hide)
        st["m"]["leist_dt"] = []
        st["m"]["leist_on"] = False
        st["m"]["leist_name"] = name
    return f


def v2_leist_measure():
    st["m"]["leist_on"] = True


def v2_leist_note():
    xs = sorted(st["m"].get("leist_dt", []))[2:-2] or [0.0]
    ms = sum(xs) / len(xs) * 1000
    st["m"]["leist"].append((st["m"]["leist_name"], ms))
    st["m"]["leist_on"] = False
    print(f"{TAG} Leistung {st['m']['leist_name']}: {ms:.2f} ms je Bild ({1000 / max(ms, 0.01):.0f} Bilder/s, {len(xs)} Bilder)")


def v2_leist_end():
    unreal.SystemLibrary.execute_console_command(worlds()[0], f"t.MaxFPS {st['m']['maxfps']:.0f}")
    r = dict(st["m"]["leist"])
    print(f"{TAG} Leistung Anteile: Meer {r['alles Wasser'] - r['ohne Meer']:.2f} ms, Fluss {r['ohne Meer'] - r['ohne Meer und Fluss']:.2f} ms, "
          f"Badeteich {r['ohne Meer und Fluss'] - r['ohne Wasser']:.2f} ms; MaxFPS zurück auf {st['m']['maxfps']:.0f}")


def v2_ufer_blick_von(x, y, yaw, pitch, name):
    def f():
        ch = host()
        v2_put(ch, x, y, 2.0)
        pc_of(ch).set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
        st["m"]["shot"] = (st["t"] + 1.5, name)
    return f


def welle_state(ch):
    # (Versatz in AC_AshWater, Körper-Höhe über der Grundlage, Soll = Wellenhöhe über dem ruhigen Spiegel −50 cm, ±WaveBobMax)
    off = wcomp(ch).get_editor_property("WaveBobOffset")
    rel = ch.get_editor_property("mesh").get_editor_property("relative_location").z - ch.get_base_translation_offset().z
    sea = [a for a in unreal.GameplayStatics.get_all_actors_of_class(ch.get_world(), unreal.OceanologyWaterParent) if a.get_actor_label() == "Ash_Meer"]
    soll = sea[0].get_editor_property("wave_solver").get_wave_height_at_location(ch.get_actor_location()).z + 50.0 if sea else 0.0
    return off, rel, max(-40.0, min(40.0, soll))


def welle_run():
    # sammelt jedes Bild (v2_welle) für st["welle"] = [Figur, Liste]
    w = st.get("welle")
    if w:
        w[1].append(welle_state(w[0]))


def v2_welle_start(who, ort, dz=1.0, dive=False):
    def f():
        ch = host() if who == "host" else mate_server()
        x, y = V2_ORTE[ort]
        v2_put(ch, x, y + (4.0 if who == "mate" else 0.0), dz)
        st["m"]["welle"] = (who, ort, dive)
        st["welle"] = None
    return f


def v2_welle_mark():
    who, ort, dive = st["m"]["welle"]
    if dive:
        p = host().get_actor_location()
        st["hold_abs"] = (st["t"] + 4.0, unreal.Vector(p.x, p.y, -250.0))
    # gemessen wird die Figur so, wie ihr steuernder Rechner sie sieht: Host in seiner Welt, Mitspieler in seinem Fenster
    st["welle"] = [host() if who == "host" else mate_local(), []]


def v2_welle_check(bewegt):
    def f():
        who, ort, dive = st["m"]["welle"]
        ch, xs = st["welle"]
        st["welle"] = None
        n = len(xs)
        spanne = max(x[0] for x in xs) - min(x[0] for x in xs) if n else 0.0
        folgt = sum(abs(x[0] - x[2]) for x in xs[n // 2:]) / max(n - n // 2, 1)      # zweite Hälfte (Einschwingen vorbei)
        koerper = max((abs(x[0] - x[1]) for x in xs), default=99.0)
        if koerper > 0.5:
            i = max(range(n), key=lambda k: abs(xs[k][0] - xs[k][1]))
            print(f"{TAG} Welle Abweichung bei Bild {i}: {[tuple(round(v, 2) for v in x) for x in xs[max(i - 2, 0):i + 3]]}")
        letzt = xs[-1] if xs else (99.0, 99.0, 0.0)
        txt = (f"{ort}{' getaucht' if dive else ''} ({'Mitspieler, sein Fenster' if who == 'mate' else 'Host'}): {n} Bilder, Versatz "
               f"{min(x[0] for x in xs) if n else 0:.1f}..{max(x[0] for x in xs) if n else 0:.1f} cm (Spanne {spanne:.1f}), Abstand zur Welle "
               f"{folgt:.1f} cm, Körper weicht {koerper:.2f} cm vom Versatz ab, zuletzt Versatz {letzt[0]:.1f} / Körper {letzt[1]:.1f}, Modus {mode(ch)[-12:]}")
        print(f"{TAG} Welle {txt}")
        if n < 20:
            err(f"Welle {ort}: zu wenige Messungen ({n})")
        if koerper > 0.5:
            err(f"Welle {ort}: Körper-Höhe folgt dem Versatz nicht (Abweichung {koerper:.2f} cm)")
        if bewegt:
            if spanne < 8.0 or folgt > 8.0:
                err(f"Welle {ort}: Körper treibt nicht mit den Wellen (Spanne {spanne:.1f} cm, Abstand zur Welle {folgt:.1f} cm)")
        elif abs(letzt[0]) > 1.0 or abs(letzt[1]) > 1.0:
            err(f"Welle {ort}{' getaucht' if dive else ''}: Körper sollte ruhig auf der Grundlage liegen (Versatz {letzt[0]:.1f}, Körper {letzt[1]:.1f} cm)")
    return f


def v2_welle_land():
    v2_put(host(), 120.0, 0.0, 3.0)           # Strand, trocken
    st["welle"] = None


def v2_welle_land_check():
    off, rel, _ = welle_state(host())
    m, mo, mr = mate_server(), *welle_state(mate_server())[:2]
    print(f"{TAG} Welle an Land: Host Versatz {off:.1f} / Körper {rel:.1f} cm, Modus {mode(host())[-12:]}; Mitspieler in der Host-Welt Versatz {mo:.1f} / Körper {mr:.1f} cm")
    if abs(off) > 0.5 or abs(rel) > 0.5:
        err(f"Welle: an Land liegt der Körper nicht auf der Grundlage (Versatz {off:.1f}, Körper {rel:.1f} cm)")
    if abs(mo) > 0.5 or abs(mr) > 0.5:
        err(f"Welle: beim Host ist der Körper des Mitspielers verschoben (Versatz {mo:.1f}, Körper {mr:.1f} cm)")


PARTS = {
    # Figur watet, schaut zur Beckenmitte auf eine Stelle 40 cm unter dem Spiegel: erst Wasser als Ziel, mit Gegenstand dort der Gegenstand;
    # E hebt ihn auf, danach ist wieder das Wasser das Ziel
    "aufheben": [(12.0, auf_start), (14.0, auf_aim), (15.0, auf_water), (15.1, auf_look), (15.7, auf_item), (16.9, auf_check),
                 (17.0, None)],
    "tod": [(12.0, tod_start), (14.0, tod_a), (16.5, tod_b), (17.0, None)],
    "ausdauer": [(12.0, ausdauer_start), (16.0, ausdauer_a), (26.0, ausdauer_b), (32.0, ausdauer_c), (38.0, ausdauer_d), (39.0, None)],
    "naesse": [(12.0, naesse_start), (19.0, naesse_wade), (22.0, naesse_swim), (24.0, naesse_out), (42.0, naesse_dry), (43.0, None)],
    "kaelte": [(12.0, kaelte_start), (15.0, kaelte_land0), (20.0, kaelte_land1), (22.0, kaelte_wet), (26.0, kaelte_water0),
               (31.0, kaelte_water1), (32.0, None)],
    "benutzen": [(12.0, benutzen_start), (14.0, benutzen_use), (24.0, benutzen_check), (25.0, None)],
    "trinken": [(12.0, trinken_start), (15.0, trinken_tap), (15.5, trinken_check), (16.0, trinken_cooldown), (16.5, trinken_deep),
                (19.5, trinken_swim_tap), (20.5, trinken_swim_check), (21.0, None)],
    "krug": [(12.0, krug_start), (15.0, krug_press), (15.8, krug_release), (16.5, krug_check), (17.5, None)],
    "behaelter": [(12.0, beh_start), (13.0, beh_first), (24.0, beh_more), (36.0, beh_empty), (38.0, beh_fill_prep), (38.8, beh_fill_release),
                  (40.0, beh_fill_check), (41.0, None)],
    "gecraftet": [(12.0, gc_start), (46.0, gc_fill_prep), (48.0, gc_press), (48.8, gc_release), (50.0, gc_check), (51.0, None)],
    "schlauch_leck": [(12.0, leck_start), (13.0, leck_before), (15.0, leck_one), (17.5, leck_many), (20.0, leck_empty), (20.8, leck_fill_release),
                      (22.0, leck_refill), (23.0, None)],
    "brunnen_knopf": brunnen(1),
    "brunnen_knopf_host": brunnen(0),
    "trinken_koop": [(12.0, koop_start), (15.0, koop_tap), (17.0, koop_check), (18.0, None)],
    "tal_fluss": [(14.0, tal_goto)] + [st_ for i, fr in enumerate(FRACS) for st_ in ((20.0 + i * 8.0, fluss_goto(fr)), (26.0 + i * 8.0, fluss_check(fr)))]
                 + [(20.0 + len(FRACS) * 8.0, fluss_eval), (21.0 + len(FRACS) * 8.0, None)],
    "tal_luft": [(14.0, tal_goto), (20.0, luft_goto), (26.0, luft_surface), (30.8, luft_dive), (32.0, None)],
    "tal_teich": [(14.0, teich_goto), (22.0, teich_deep), (26.0, teich_eval), (27.0, None)],
    "tal_naht": [(14.0, tal_goto), (22.0, naht_begin(-30.0)), (34.0, naht_eval("an der Oberfläche")),
                 (35.0, naht_begin(-150.0)), (47.0, naht_eval("getaucht")), (48.0, None)],
    "tal_ufer": [(14.0, tal_goto), (22.0, ufer_begin(0)), (38.0, ufer_begin(1)), (54.0, ufer_begin(2)), (70.0, ufer_eval), (71.0, None)],
    "tal_koop": [(14.0, tal_goto), (22.0, koop_put), (28.0, koop_eval), (29.0, None)],
    "diag": [(12.0, becken_start), (15.0, diag), (16.0, diag_down), (17.0, diag), (18.0, diag), (19.0, diag_down), (20.0, diag), (21.0, diag), (22.0, None)],
    "unterwasser": [(12.0, uw_start), (14.0, uw_dry), (17.0, uw_wet), (20.0, uw_mate), (23.0, uw_end),
                    (24.0, uw_unpossess), (25.5, uw_unpossess2), (26.5, uw_unpossess3), (27.5, None)],
    "sprung": [(12.0, sprung_start), (15.0, sprung_drop), (19.5, sprung_eval), (20.0, None)],
    "v2_fluss": [(12.0, v2_go("fluss")), (16.0, v2_swim), (21.5, v2_dive), (23.0, v2_shallow("fluss")), (26.0, v2_drink),
                 (27.0, v2_drink_check(25.0)), (29.5, v2_fill), (30.5, v2_fill_check(True)), (31.0, None)],
    "v2_meer": [(12.0, v2_floor), (12.5, v2_go("meer")), (16.0, v2_swim), (21.5, v2_dive), (23.0, v2_shallow("meer")), (26.0, v2_drink),
                (27.0, v2_drink_check(-10.0)), (29.5, v2_fill), (30.5, v2_fill_check(False)), (31.0, None)],
    "v2_see": [(12.0, v2_go("see")), (16.0, v2_swim), (21.5, v2_dive), (21.6, v2_eigen), (22.5, v2_eigen_check), (23.0, None)],
    "v2_koop": [(12.0, v2_koop_put), (16.0, v2_koop_swim), (19.0, v2_koop_drink), (21.0, v2_koop_check), (22.0, None)],
    "v2_stroemung": [(12.0, v2_drift_start("host", "fluss")), (16.0, v2_drift_mark), (20.0, v2_drift_check(0.4, 3.0)),
                     (20.5, v2_drift_start("host", "see")), (24.5, v2_drift_mark), (28.5, v2_drift_check(-0.15, 0.15)),
                     (29.0, v2_drift_start("mate", "fluss")), (33.0, v2_drift_mark), (37.0, v2_drift_check(0.4, 3.0)), (38.0, None)],
    "v2_ton": [(12.0, v2_ton_swim("host", "fluss")), (15.0, v2_ton_mark), (19.0, v2_ton_check(3, 9)),
               (19.5, v2_ton_swim("host", "see")), (22.5, v2_ton_mark), (26.5, v2_ton_check(3, 9)),
               (27.0, v2_ton_swim("host", "see", dive=True)), (30.0, v2_ton_mark), (34.0, v2_ton_check(0, 0)),
               (35.0, v2_ton_swim("mate", "fluss")), (38.0, v2_ton_mark), (42.0, v2_ton_check(3, 9)),
               (42.5, v2_ton_ambient("AshTon_Brandung_0", 175.0, 0.0)), (44.5, v2_ton_ambient_check),
               (45.0, v2_ton_ambient("AshTon_Badeteich", -28.0, 72.0)), (47.0, v2_ton_ambient_check), (48.0, None)],
    "v2_fx": [(12.0, v2_fx_jump), (15.0, v2_fx_jump_check), (15.5, v2_fx_dive), (17.5, v2_fx_dive_check(True)),
              (18.6, v2_fx_up), (20.5, v2_fx_dive_check(False)),
              (21.0, v2_fx_step("meer")), (22.0, v2_fx_step_check), (22.5, v2_fx_step("fluss")), (23.5, v2_fx_step_check),
              (24.0, v2_fx_step("land")), (25.0, v2_fx_step_check),
              (25.5, v2_fx_bild_start), (27.0, v2_fx_bild("gross", "P_BigSplash", 1.0)), (29.0, v2_fx_bild("klein", "P_SmallSplash", 1.0)),
              (31.0, None)],
    "v2_nass": [(12.0, v2_nass_start), (13.0, v2_nass_set(100.0, "nass")), (15.5, v2_nass_check(None, None)),
                (16.0, v2_nass_set(0.0, "trocken")), (18.5, v2_nass_check(1.0, 1.0)), (19.0, None)],
    "v2_treiben": [(12.0, v2_treib_start), (18.0, v2_treib_mark), (22.0, v2_treib_check), (23.0, None)],
    "v2_ufer": [(12.0, v2_ufer_check), (12.5, v2_ufer_blick(0.0, -12.0, "ufer_meer")), (15.0, v2_ufer_blick(80.0, -15.0, "ufer_linie")), (18.0, None)],
    "v2_leistung": [(12.0, v2_leist_start), (14.0, v2_leist_stage(0)), (15.0, v2_leist_measure), (18.0, v2_leist_note), (18.5, v2_leist_stage(1)), (19.5, v2_leist_measure), (22.5, v2_leist_note), (23.0, v2_leist_stage(2)), (24.0, v2_leist_measure), (27.0, v2_leist_note), (27.5, v2_leist_stage(3)), (28.5, v2_leist_measure), (31.5, v2_leist_note), (32.0, v2_leist_end), (32.5, None)],
    "v2_schild": [(12.0, v2_ufer_blick_von(150.0, -30.0, 0.0, -5.0, "schild_meer")), (15.0, None)],
    "v2_welle": [(12.0, v2_welle_start("host", "meer")), (15.0, v2_welle_mark), (19.0, v2_welle_check(True)),
                 (19.5, v2_welle_start("host", "meer", dive=True)), (20.5, v2_welle_mark), (24.5, v2_welle_check(False)),
                 (25.0, v2_welle_start("host", "see")), (28.0, v2_welle_mark), (31.0, v2_welle_check(False)),
                 (31.5, v2_welle_start("mate", "meer")), (35.0, v2_welle_mark), (39.0, v2_welle_check(True)),
                 (39.5, v2_welle_land), (42.0, v2_welle_land_check), (43.0, None)],
    "becken": [(12.0, becken_start), (15.0, becken_swim), (16.0, becken_dive), (22.0, becken_o2), (23.0, becken_heads), (25.0, becken_up), (26.0, becken_out), (29.0, becken_land), (30.0, None)],
}
if PART not in PARTS:
    raise RuntimeError(f"{TAG}: unbekannter Teil {PART} (bekannt: {sorted(PARTS)})")
STEPS = PARTS[PART]


def finish():
    unreal.unregister_slate_post_tick_callback(h)
    _CFG.call_method("SetSectionProperties", (*_SEC, _json.dumps({"PlayNumberOfClients": _CLIENTS})))
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} Teil {PART} ({len(st['errs'])} Fehler)")


def tick(dt):
    st["t"] += dt
    leist_run(dt)
    # Prüf-Uhr = Spielzeit des Servers (Durchsicht 07.10.: dieses Skript fehlte beim Umstellen fd0289176); vor dem Play zählt
    # weiter die Slate-Zeit, ein Setzen von st["t"] von außen verankert neu
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    hold = st.get("hold")
    if hold and les.is_in_play_in_editor():
        if st["t"] < hold[0]:
            try:
                put(host(), 0.0, hold[1])
            except Exception:
                pass
        else:
            st["hold"] = None
    smp = st.get("sample")
    if smp and les.is_in_play_in_editor():
        if st["t"] >= smp["until"]:
            st["sample"] = None
        elif st["t"] >= smp["next"]:
            smp["next"] += 1.0
            try:
                st["m"]["heats"].append(tcomp(host()).call_method("GetHeatFromSources"))
                st["m"].setdefault("wets", []).append(round(wet(host()), 2))
            except Exception:
                pass
    ha = st.get("hold_abs")
    if ha and les.is_in_play_in_editor():
        if st["t"] < ha[0]:
            try:
                host().set_actor_location(ha[1], False, True)
            except Exception:
                pass
        else:
            st["hold_abs"] = None
    if les.is_in_play_in_editor() and st["step"] < len(STEPS):
        try:
            naht_run()
            ufer_run()
            sprung_run()
            heads_run()
            ton_run()
            welle_run()
            fx_shot_run()
            treib_run()
            uw_mate_run()
        except Exception as e:
            err(f"Ausnahme im Lauf: {e}")
            st["m"]["naht"] = st["m"]["ufer"] = None
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            finish()
        return
    t, fn = STEPS[st["step"]]
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        if fn:
            fn()
        else:
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet Teil {PART}")
