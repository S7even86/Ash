"""Crafting-Prüfungen im laufenden Spiel (2 Spieler, Listen Server) – Plan docs/superpowers/plans/2026-10-05-crafting-stufe1.md.
Aufruf: Tools/run_check.sh "Tools/check_crafting.py <Teil>" ASH-CRAFTCHECK      (Editor offen, kein Play, keine ungespeicherte Karte)
Teile:
#   spike – Task 1: trägt das Freischalten? Ein Rezept, das NICHT in der Werkbank-Liste steht, wird nur dem Mitspieler für die
#           Liste Workbench beigebracht (ESRPG AddBlueprintToList_BPI): er sieht es an der Werkbank, der Host nicht; es bleibt
#           nach Tod und Wiedereinstieg; dasselbe für die Liste der Figur (Character). Ändert keine Tabelle, speichert nichts.
#   lernen – Task 4: AC_AshProfessions.LearnRecipe bringt dem Mitspieler den Bogen bei (Liste Workbench), nur ihm; doppelt lernen
#           legt keinen zweiten Eintrag an
#   beruf  – Task 5: die Figur stellt 2 scharfe Steine her (echter ESRPG-Weg) -> Beruf Holz +10, Charakter-Erfahrung unverändert
#   station_xp – Task 6: der Mitspieler startet an der Werkbank 2 Truhen, schließt das Fenster und läuft weg -> nach Fertigstellung
#           hat er +10 Holz, der Host nichts
#   figur  – Task 6: Herstellen an der Figur über den echten Fenster-Weg (ESRPG StartCrafting_Server) zählt genau einmal (+5)
#   auto   – Task 6: Auftrag ohne StartCrafting_Server (wie Autocrafting bei Ofen/Lagerfeuer) gehört dem, der das Fenster zuletzt
#           offen hatte (Mitspieler) -> +5 Holz für eine Truhe
#   bauplan – Task 7: Bauplan „Teppich 1“ benutzen -> Rezept für die Werkbank gelernt, Bauplan verbraucht; ein zweiter Bauplan
#           derselben Art bleibt liegen (kennst du schon)
#   qualitaet – Task 8: gutes Steinbeil herstellen (Zutaten ×1,5) -> Gegenstand Tool_StoneHatchet_Gut im Inventar, mehr Erfahrung als
#           das einfache (7,5 statt 5); meisterhafter Bauplan lehrt das meisterhafte Rezept
#   reparatur – Task 9: Steinbeil mit halber Haltbarkeit in der Werkbank, Material (2 Holz, 1 scharfer Stein, 1 Leinen) in der
#           Werkbank -> repariert (50/50), Material weg; nochmal reparieren (voll) -> nichts verbraucht; zu wenig Material -> nichts
#   reparatur_inv – 06.10. nachts (S7even: „man muss es in die Werkbank legen“): beschädigte Keule im Inventar, Material im Inventar,
#           Werkbank offen -> NICHT repariert, Holz bleibt
#   anzeige – Task 11: Host Holz 150/Schmieden 300, Mitspieler Leder 50; jeder öffnet mit B seine Berufs-Übersicht ->
#           eigene Stufen und Balken (Holz Stufe 2 zu 25 %, Leder Stufe 1 zu 50 % …); zweites B schließt nur beim Host
#   behaelter_rezepte – Task 10: Mitspieler formt einen Tonkrug aus 4 Lehm und stellt einen Trinkschlauch her (2 Leder, 1 Sehne) ->
#           Trinkschlauch kommt leer (0 Schlucke), Leder-Erfahrung +5
#   reparatur_knopf / reparatur_knopf_host – 06.10.: Werkbank über den echten Weg öffnen (TryInteract), im Fenster des Mitspielers
#           bzw. Hosts den Knopf „Reparieren“ drücken -> Keule im Werkbank-Fach repariert, 2 Holz aus dem Inventar weg
#   abbrechen – Task 6: 3 Aufträge (Truhe), den mittleren abbrechen -> +10 für 2 Truhen, Holz für eine zurück
#   aufstieg – Task 5: Holz knapp unter Stufe 2, ein Auftrag -> Stufe 2, Bogen und Palisaden gelernt; nach Tod bleibt beides
#   mehrstufig – Durchsicht 06.10.: Holz 0 -> 400 in einem Schritt -> Rezepte von Stufe 2 UND 3 gelernt
#   bogen_schnur – S7even 17.10.: Holz Stufe 3 -> auch die Pflanzenschnur-Rezepte für Jagd- und Langbogen gelernt; Jagdbogen aus
#           8 Holz + 3 Pflanzenschnur (ohne Sehnen) hergestellt
#   nachlernen_tod – Durchsicht 06.10.: Holz-Erfahrung 150 ohne Lernen (alter Spielstand), Tod, „Wiederbeleben“ -> neue Figur,
#           Stufe 2, Bogen nachgelernt und an der Werkbank angeboten
#   koop_merkliste – Durchsicht 06.10.: Host-Truhe wird fertig, der Mitspieler klickt, bevor der Abgleich läuft -> je +5
#   mischen / mischen_zuwenig – 09.10. (cf9): Truhe aus 10 Holz im Werkbank-Fach + 5 im Inventar startet; mit nur 4 im Inventar
#           startet nichts und nichts wandert ins Fach
"""
import sys
import unreal

TAG = "ASH-CRAFTCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "spike"
MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"{TAG}: ungespeicherte Karten-Änderungen ({len(dirty)} Pakete)")
    les.load_level(MAP)
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}
LISTS = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_CraftingLists")
RECIPES = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints")
WORKBENCH = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Workbench"


def err(text):
    st["errs"].append(text)
    print(f"{TAG} FEHLER {text}")


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def handle(table, row):
    return unreal.DataTableRowHandle(data_table=table, row_name=row)


def part(a, name):
    for c in a.get_components_by_class(unreal.ActorComponent):
        if c.get_name() == name:
            return c
    return None


def crafting_comp(actor):
    for c in actor.get_components_by_class(unreal.ActorComponent):
        if c.get_class().get_name().startswith("BP_CraftingComponent"):
            return c
    return None


def controllers_server():
    """(Host-Controller, Mitspieler-Controller) in der Server-Welt"""
    pcs = [p for p in unreal.GameplayStatics.get_all_actors_of_class(worlds()[0], unreal.PlayerController)]
    host = unreal.GameplayStatics.get_player_controller(worlds()[0], 0)
    mates = [p for p in pcs if p != host]
    if not mates:
        raise RuntimeError("kein Mitspieler")
    return host, mates[0]


def local_pc(i):
    """der eigene Controller im Fenster i (0 = Host, 1 = Mitspieler)"""
    return unreal.GameplayStatics.get_player_controller(worlds()[i], 0)


def manager(pc):
    m = part(pc, "ManagerComponent")
    if m is None:
        raise RuntimeError(f"{pc.get_name()}: kein ManagerComponent")
    return m


def bench(i):
    cls = unreal.load_asset(WORKBENCH).generated_class()
    found = unreal.GameplayStatics.get_all_actors_of_class(worlds()[i], cls)
    return found[0] if found else None


def offered(i, comp):
    """Rezeptnamen, die der Spieler von Fenster i an diesem Herstell-Bauteil angeboten bekommt (ESRPG GetAvailableBlueprints)"""
    hs = manager(local_pc(i)).call_method("GetAvailableBlueprints", (comp,))
    return {str(h.get_editor_property("row_name")) for h in hs}


# ---------------------------------------------------------------- Teil spike
A, B = "Weapon_Bone_Hammer", "Workbench_MetalHatchet"      # A steht nur in der Liste Character, B nur in Workbench


def spike_setup():
    if bench(0) is None:
        host, _ = controllers_server()
        loc = host.get_controlled_pawn().get_actor_location() + unreal.Vector(300.0, 0.0, 0.0)
        worlds()[0].spawn_actor(unreal.load_asset(WORKBENCH).generated_class(), loc) if hasattr(worlds()[0], "spawn_actor") else \
            unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.load_asset(WORKBENCH).generated_class(), loc)
        print(f"{TAG} Werkbank für den Versuch gesetzt")


def spike_base():
    b0, b1 = bench(0), bench(1)
    if b0 is None or b1 is None:
        raise RuntimeError(f"keine Werkbank in beiden Fenstern (Host {b0}, Mitspieler {b1})")
    o0, o1 = offered(0, crafting_comp(b0)), offered(1, crafting_comp(b1))
    print(f"{TAG} Werkbank bietet an: Host {len(o0)}, Mitspieler {len(o1)} Rezepte; {A} dabei: {A in o0}/{A in o1}")
    if A in o0 or A in o1:
        err(f"Versuch ungültig: {A} steht schon in der Werkbank-Liste")
    if not o0 or o0 != o1:
        err(f"Host und Mitspieler sehen vor dem Lernen verschiedene Listen ({len(o0)} / {len(o1)})")
    _, mate = controllers_server()
    mate.call_method("AddBlueprintToList_BPI", (handle(LISTS, "Workbench"), handle(RECIPES, A)))
    mate.call_method("AddBlueprintToList_BPI", (handle(LISTS, "Character"), handle(RECIPES, B)))


def char_comp(i):
    pc = local_pc(i)
    return crafting_comp(pc.get_controlled_pawn()) or crafting_comp(pc)


def spike_learned():
    o0, o1 = offered(0, crafting_comp(bench(0))), offered(1, crafting_comp(bench(1)))
    print(f"{TAG} nach dem Lernen an der Werkbank: {A} beim Host {A in o0}, beim Mitspieler {A in o1}")
    if A in o0:
        err("der Host sieht ein Rezept, das nur der Mitspieler gelernt hat")
    if A not in o1:
        err("der Mitspieler sieht sein gelerntes Rezept an der Werkbank nicht (Replikation von AdditionalBlueprints?)")
    c0, c1 = char_comp(0), char_comp(1)
    if c0 is None or c1 is None:
        err(f"Herstell-Bauteil der Figur nicht gefunden (Host {c0}, Mitspieler {c1})")
    else:
        p0, p1 = offered(0, c0), offered(1, c1)
        print(f"{TAG} Liste der Figur: {B} beim Host {B in p0}, beim Mitspieler {B in p1} ({len(p0)} / {len(p1)} Rezepte)")
        if B in p0 or B not in p1:
            err(f"Liste Character: {B} Host {B in p0}, Mitspieler {B in p1} (erwartet nein / ja)")
    _, mate = controllers_server()
    st["m"]["pawn"] = mate.get_controlled_pawn()
    st["m"]["pawn"].call_method("ChangeHealth", (-100000.0, False, None))


def spike_dead():
    _, mate = controllers_server()
    p = mate.get_controlled_pawn()
    alive = p.get_editor_property("IsAlive") if p else None
    print(f"{TAG} 10 s nach dem Tod: Figur des Mitspielers {p.get_name() if p else None}, lebt {alive}, neue Figur {p != st['m']['pawn']}")
    o1 = offered(1, crafting_comp(bench(1)))
    print(f"{TAG} nach Tod und Wiedereinstieg: {A} beim Mitspieler {A in o1}")
    if A not in o1:
        err("gelerntes Rezept ist nach dem Tod weg")
    if not alive:
        print(f"{TAG} Hinweis: Figur ist nach 10 s noch nicht wieder im Spiel – Wiedereinstieg selbst ungeprüft")


# ---------------------------------------------------------------- Berufe (Task 4, 5)
def prof(pawn):
    c = part(pawn, "AshProfessions")
    if c is None:
        raise RuntimeError("Figur hat kein Bauteil AshProfessions")
    return c


def learned(pc):
    """Rezeptnamen, die der Spieler zusätzlich gelernt hat, je Liste: {(Liste, Rezept), …}"""
    out = set()
    for e in manager(pc).get_editor_property("AdditionalBlueprints"):
        t = e.export_text()                         # str() zeigt bei Blueprint-Strukturen keine Felder
        rows = [x.split('"')[0] for x in t.split('RowName="')[1:]]
        if len(rows) >= 2:
            out.add((rows[0], rows[1]))
    return out


def char_xp(pc):
    return manager(pc).get_editor_property("CurrentExperience")


def give(pawn, item, n):
    part(pawn, "AshWater").call_method("DebugGiveItem", (item, n))


def lernen_a():
    host, mate = controllers_server()
    st["m"]["l0"] = (learned(host), learned(mate))
    ok = prof(mate.get_controlled_pawn()).call_method("LearnRecipe", ("Weapon_Bow",))
    prof(mate.get_controlled_pawn()).call_method("LearnRecipe", ("Weapon_Bow",))
    print(f"{TAG} LearnRecipe(Weapon_Bow) beim Mitspieler: {ok}")
    if not ok:
        err("LearnRecipe meldet falsch")


def lernen_b():
    host, mate = controllers_server()
    h0, m0 = st["m"]["l0"]
    h1, m1 = learned(host), learned(mate)
    new_m, new_h = m1 - m0, h1 - h0
    arr = manager(mate).get_editor_property("AdditionalBlueprints")
    # der Bogen steht in zwei Listen (Figur und Werkbank) -> je Liste genau ein Eintrag, auch nach zweimal Lernen
    n_bow = sum(1 for e in arr if 'RowName="Weapon_Bow"' in e.export_text() and 'RowName="Workbench"' in e.export_text())
    print(f"{TAG} neu gelernt: Mitspieler {sorted(new_m)}, Host {sorted(new_h)}; Einträge Bogen beim Mitspieler {n_bow}")
    if ("Workbench", "Weapon_Bow") not in m1:
        err("der Mitspieler hat den Bogen für die Werkbank nicht gelernt")
    if new_h:
        err(f"der Host hat etwas gelernt, obwohl nur der Mitspieler lernte: {new_h}")
    if n_bow != 1:
        err(f"Bogen steht {n_bow}-mal für die Werkbank in der Liste des Mitspielers (doppelt lernen)")


def beruf_a():
    host, _ = controllers_server()
    pawn = host.get_controlled_pawn()
    give(pawn, "Component_Stone", 6)
    st["m"]["b0"] = (prof(pawn).call_method("GetXP", ("Holz",)), char_xp(host))
    prof(pawn).call_method("DebugCraft", ("Character_SharpStone", 2))


def beruf_b():
    host, _ = controllers_server()
    pawn = host.get_controlled_pawn()
    x0, c0 = st["m"]["b0"]
    x1, c1 = prof(pawn).call_method("GetXP", ("Holz",)), char_xp(host)
    print(f"{TAG} 2 scharfe Steine: Beruf Holz {x0:.0f} -> {x1:.0f} (erwartet +10), Charakter-Erfahrung {c0:.0f} -> {c1:.0f} (erwartet gleich)")
    if abs((x1 - x0) - 10.0) > 0.01:
        err(f"Beruf Holz: +{x1 - x0:.0f}, erwartet +10")
    if c1 != c0:
        err(f"Charakter-Erfahrung stieg um {c1 - c0:.0f} (Herstellen soll nur Berufs-Erfahrung geben)")


def aufstieg_a():
    host, _ = controllers_server()
    pawn = host.get_controlled_pawn()
    prof(pawn).call_method("SetProfessionXP", ("Holz", 99.0))
    st["m"]["a0"] = (prof(pawn).call_method("GetLevel", ("Holz",)), learned(host))
    give(pawn, "Component_Stone", 3)
    prof(pawn).call_method("DebugCraft", ("Character_SharpStone", 1))


def aufstieg_b():
    host, _ = controllers_server()
    pawn = host.get_controlled_pawn()
    l0, k0 = st["m"]["a0"]
    l1 = prof(pawn).call_method("GetLevel", ("Holz",))
    new = learned(host) - k0
    print(f"{TAG} Aufstieg: Holz Stufe {l0} -> {l1}, neu gelernt {len(new)}: {sorted(r for _, r in new)[:8]}")
    if not (l0 == 1 and l1 == 2):
        err(f"Stufe {l0} -> {l1}, erwartet 1 -> 2")
    for want in (("Workbench", "Weapon_Bow"), ("Workbench", "Building_SpikedWall"), ("Character", "Character_StoneHatchet_Gut")):
        if want not in new:
            err(f"mit Holz 2 nicht gelernt: {want[1]}")
    if any(r.startswith("Workbench_Metal") or r == "Weapon_Crossbow" for _, r in new):
        err("Stufe 2 hat auch Rezepte höherer Stufen gelernt")
    st["m"]["dead"] = pawn
    pawn.call_method("ChangeHealth", (-100000.0, False, None))


def aufstieg_c():
    host, _ = controllers_server()
    l = prof(st["m"]["dead"]).call_method("GetLevel", ("Holz",))
    k = learned(host)
    print(f"{TAG} nach dem Tod: Holz Stufe {l}, Bogen gelernt {('Workbench', 'Weapon_Bow') in k}")
    if l != 2:
        err(f"nach dem Tod Holz Stufe {l}, erwartet 2 (Erfahrung hängt am Controller)")
    if ("Workbench", "Weapon_Bow") not in k:
        err("nach dem Tod ist der Bogen vergessen")


# ---------------------------------------------------------------- Stations-Aufträge (Task 6)
def station_start(n_jobs, amount):
    host, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    comp = crafting_comp(bench(0))
    give(pawn, "Component_Wood", 15 * n_jobs * amount)
    st["m"]["sx0"] = (prof(pawn).call_method("GetXP", ("Holz",)), prof(host.get_controlled_pawn()).call_method("GetXP", ("Holz",)))
    prof(pawn).call_method("DebugSetStation", (comp,))                        # Fenster der Werkbank offen
    for _ in range(n_jobs):
        prof(pawn).call_method("DebugStationCraft", ("Character_Chest", amount))
    st["m"]["qlen"] = len(comp.call_method("GetBlueprintsQueue"))
    print(f"{TAG} Werkbank-Warteschlange nach dem Start: {st['m']['qlen']} Zeilen")


def station_away():
    _, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    prof(pawn).call_method("DebugSetStation", (None,))                        # Fenster zu
    pawn.set_actor_location(pawn.get_actor_location() + unreal.Vector(3000.0, 0.0, 0.0), False, True)


def station_check(expect, label):
    def f():
        host, mate = controllers_server()
        m0, h0 = st["m"]["sx0"]
        m1 = prof(mate.get_controlled_pawn()).call_method("GetXP", ("Holz",))
        h1 = prof(host.get_controlled_pawn()).call_method("GetXP", ("Holz",))
        q = len(crafting_comp(bench(0)).call_method("GetBlueprintsQueue"))
        print(f"{TAG} {label}: Holz Mitspieler {m0:.0f} -> {m1:.0f} (erwartet +{expect}), Host {h0:.0f} -> {h1:.0f} (erwartet +0), Warteschlange jetzt {q}")
        if abs((m1 - m0) - expect) > 0.01:
            err(f"{label}: Mitspieler +{m1 - m0:.0f}, erwartet +{expect}")
        if h1 != h0:
            err(f"{label}: Host bekam {h1 - h0:.0f} Erfahrung für fremde Aufträge")
        if q:
            err(f"{label}: Warteschlange nicht leer ({q})")
    return f


def station_xp_start():
    station_start(1, 2)
    if st["m"]["qlen"] != 1:
        err(f"Auftrag kam nicht in die Warteschlange ({st['m']['qlen']} Zeilen)")


def abbrechen_start():
    station_start(3, 1)
    if st["m"]["qlen"] != 3:
        err(f"3 Aufträge erwartet, Warteschlange {st['m']['qlen']}")
    _, mate = controllers_server()
    prof(mate.get_controlled_pawn()).call_method("DebugStationCancel", (1,))
    print(f"{TAG} mittleren Auftrag abgebrochen, Warteschlange {len(crafting_comp(bench(0)).call_method('GetBlueprintsQueue'))}")


def figur_start():
    host, _ = controllers_server()
    pawn = host.get_controlled_pawn()
    give(pawn, "Component_Stone", 3)
    st["m"]["fx0"] = prof(pawn).call_method("GetXP", ("Holz",))
    prof(pawn).call_method("DebugSetStation", (crafting_comp(pawn),))
    prof(pawn).call_method("DebugStationCraft", ("Character_SharpStone", 1))


def figur_check():
    host, _ = controllers_server()
    x = prof(host.get_controlled_pawn()).call_method("GetXP", ("Holz",))
    print(f"{TAG} scharfer Stein über das Fenster der Figur: Holz {st['m']['fx0']:.0f} -> {x:.0f} (erwartet +5, nicht doppelt)")
    if abs((x - st["m"]["fx0"]) - 5.0) > 0.01:
        err(f"Figur: +{x - st['m']['fx0']:.0f}, erwartet +5")


def auto_open():
    host, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    give(pawn, "Component_Wood", 15)
    st["m"]["ax0"] = (prof(pawn).call_method("GetXP", ("Holz",)), prof(host.get_controlled_pawn()).call_method("GetXP", ("Holz",)))
    prof(pawn).call_method("DebugSetStation", (crafting_comp(bench(0)),))


def auto_start():
    _, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    prof(pawn).call_method("DebugAutoStart", (crafting_comp(bench(0)), "Character_Chest"))
    prof(pawn).call_method("DebugSetStation", (None,))
    print(f"{TAG} Autostart: Warteschlange {len(crafting_comp(bench(0)).call_method('GetBlueprintsQueue'))}")


def auto_check():
    host, mate = controllers_server()
    m0, h0 = st["m"]["ax0"]
    m1 = prof(mate.get_controlled_pawn()).call_method("GetXP", ("Holz",))
    h1 = prof(host.get_controlled_pawn()).call_method("GetXP", ("Holz",))
    print(f"{TAG} Autocrafting: Holz Mitspieler {m0:.0f} -> {m1:.0f} (erwartet +5), Host {h0:.0f} -> {h1:.0f}")
    if abs((m1 - m0) - 5.0) > 0.01 or h1 != h0:
        err(f"Autocrafting: Mitspieler +{m1 - m0:.0f}, Host +{h1 - h0:.0f}, erwartet +5 / +0")


# ---------------------------------------------------------------- Baupläne (Task 7)
PLAN = "Ash_Plan_Building_Decoration_Carpet_001"


def water(pawn):
    return part(pawn, "AshWater")


def use(pawn, item):
    if not water(pawn).call_method("DebugPrepareUse", (item,)):
        raise RuntimeError(f"{item} nicht im Inventar")
    return pawn.call_method("ItemUsed_Server")


def bauplan_a():
    host, _ = controllers_server()
    pawn = host.get_controlled_pawn()
    give(pawn, PLAN, 2)
    st["m"]["p0"] = (water(pawn).call_method("DebugCountItem", (PLAN,)), learned(host))
    r = use(pawn, PLAN)
    print(f"{TAG} Bauplan benutzt: Rückgabe {r}")


def bauplan_b():
    host, _ = controllers_server()
    pawn = host.get_controlled_pawn()
    n0, k0 = st["m"]["p0"]
    n1, k1 = water(pawn).call_method("DebugCountItem", (PLAN,)), learned(host)
    print(f"{TAG} nach dem ersten Bauplan: {n0} -> {n1} Baupläne, neu gelernt {sorted(k1 - k0)}")
    if ("Workbench", "Building_Decoration_Carpet_001") not in k1:
        err("Teppich 1 nach dem Bauplan nicht gelernt")
    if n1 != n0 - 1:
        err(f"Bauplan nicht verbraucht ({n0} -> {n1})")
    st["m"]["p1"] = n1
    use(pawn, PLAN)


def bauplan_c():
    host, _ = controllers_server()
    n2 = water(host.get_controlled_pawn()).call_method("DebugCountItem", (PLAN,))
    print(f"{TAG} zweiter Bauplan (schon bekannt): {st['m']['p1']} -> {n2}")
    if n2 != st["m"]["p1"]:
        err(f"bekannter Bauplan wurde verbraucht ({st['m']['p1']} -> {n2})")


# ---------------------------------------------------------------- Qualität (Task 8)
def qualitaet_a():
    host, _ = controllers_server()
    pawn = host.get_controlled_pawn()
    for it, n in (("Component_Wood", 8), ("Tool_SharpStone", 2), ("Ash_Linen", 2), ("Ash_Plan_Character_StoneHatchet_Meister", 1)):
        give(pawn, it, n)
    st["m"]["q0"] = (water(pawn).call_method("DebugCountItem", ("Tool_StoneHatchet_Gut",)), prof(pawn).call_method("GetXP", ("Holz",)))
    prof(pawn).call_method("DebugCraft", ("Character_StoneHatchet_Gut", 1))
    use(pawn, "Ash_Plan_Character_StoneHatchet_Meister")


def qualitaet_b():
    host, _ = controllers_server()
    pawn = host.get_controlled_pawn()
    n0, x0 = st["m"]["q0"]
    n1, x1 = water(pawn).call_method("DebugCountItem", ("Tool_StoneHatchet_Gut",)), prof(pawn).call_method("GetXP", ("Holz",))
    k = learned(host)
    print(f"{TAG} gutes Steinbeil: {n0} -> {n1} im Inventar, Holz {x0:.1f} -> {x1:.1f} (erwartet +7,5); meisterhaftes Rezept gelernt "
          f"{('Character', 'Character_StoneHatchet_Meister') in k}")
    if n1 != n0 + 1:
        err(f"gutes Steinbeil nicht hergestellt ({n0} -> {n1})")
    if abs((x1 - x0) - 7.5) > 0.01:
        err(f"Erfahrung +{x1 - x0:.1f}, erwartet +7,5")
    if ("Character", "Character_StoneHatchet_Meister") not in k:
        err("meisterhafter Bauplan hat das Rezept nicht gelehrt")


# ---------------------------------------------------------------- Reparatur (Task 9)
def scount(item):
    _, mate = controllers_server()
    return prof(mate.get_controlled_pawn()).call_method("DebugStationCount", (crafting_comp(bench(0)), item))


def rep_a():
    _, mate = controllers_server()
    pawn, cc = mate.get_controlled_pawn(), crafting_comp(bench(0))
    for it, n, d in (("Tool_StoneHatchet", 1, 25.0), ("Component_Wood", 2, -1.0), ("Tool_SharpStone", 1, -1.0), ("Ash_Linen", 1, -1.0)):
        prof(pawn).call_method("DebugGiveToStation", (cc, it, n, d))
    prof(pawn).call_method("DebugSetStation", (cc,))
    st["m"]["r0"] = {it: scount(it) for it in ("Tool_StoneHatchet", "Component_Wood", "Tool_SharpStone", "Ash_Linen")}
    print(f"{TAG} vorher in der Werkbank: {st['m']['r0']}")
    prof(pawn).call_method("RepairAtStation")


def rep_b():
    _, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    r1 = {it: scount(it) for it in st["m"]["r0"]}
    print(f"{TAG} nach dem Reparieren: {r1}")
    if abs(r1["Tool_StoneHatchet"][1] - 50.0) > 0.5:
        err(f"Steinbeil Haltbarkeit {r1['Tool_StoneHatchet'][1]}, erwartet 50")
    for it in ("Component_Wood", "Tool_SharpStone", "Ash_Linen"):
        if r1[it][0] != 0:
            err(f"{it}: noch {r1[it][0]} in der Werkbank, erwartet verbraucht (Kosten 2 Holz, 1 Stein, 1 Leinen)")
    cost = str(prof(pawn).get_editor_property("LastRepairCost"))          # Durchsicht 06.10.: Kosten in der Meldung
    print(f"{TAG} gemeldete Kosten: '{cost}'")
    if not all(w in cost for w in ("2", "1")) or cost.count(",") != 2:
        err(f"Reparatur-Kosten nicht gemeldet oder unvollständig: '{cost}' (erwartet 3 Posten: 2 Holz, 1 Stein, 1 Leinen)")
    prof(pawn).call_method("DebugGiveToStation", (crafting_comp(bench(0)), "Component_Wood", 5, -1.0))
    st["m"]["r1"] = scount("Component_Wood")[0]
    prof(pawn).call_method("RepairAtStation")                 # alles heil -> nichts verbrauchen


def rep_c():
    _, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    w = scount("Component_Wood")[0]
    print(f"{TAG} zweites Reparieren (alles heil): Holz {st['m']['r1']} -> {w}")
    if w != st["m"]["r1"]:
        err("bei voller Haltbarkeit wurde Material verbraucht")
    cc = crafting_comp(bench(0))
    prof(pawn).call_method("DebugGiveToStation", (cc, "Tool_StonePickaxe", 1, 10.0))   # Hacke fast kaputt, nur Holz da
    st["m"]["r2"] = (scount("Component_Wood")[0], scount("Tool_StonePickaxe")[1])
    prof(pawn).call_method("RepairAtStation")


def rep_d():
    w, d = scount("Component_Wood")[0], scount("Tool_StonePickaxe")[1]
    print(f"{TAG} zu wenig Material (kein Stein, kein Leinen): Holz {st['m']['r2'][0]} -> {w}, Hacke {st['m']['r2'][1]} -> {d}")
    if w != st["m"]["r2"][0] or abs(d - st["m"]["r2"][1]) > 0.5:
        err("ohne vollständiges Material wurde trotzdem verbraucht oder repariert")


def repinv_a():
    _, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    prof(pawn).call_method("DebugGiveDamaged", ("Weapon_Club_001", 35.0))
    give(pawn, "Component_Wood", 2)
    prof(pawn).call_method("DebugSetStation", (crafting_comp(bench(0)),))
    st["m"]["ri0"] = (prof(pawn).call_method("DebugInvDurability", ("Weapon_Club_001",)), water(pawn).call_method("DebugCountItem", ("Component_Wood",)))
    prof(pawn).call_method("RepairAtStation")


def repinv_b():
    _, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    d0, w0 = st["m"]["ri0"]
    d1, w1 = prof(pawn).call_method("DebugInvDurability", ("Weapon_Club_001",)), water(pawn).call_method("DebugCountItem", ("Component_Wood",))
    print(f"{TAG} Keule im Inventar: Haltbarkeit {d0} -> {d1} (erwartet unverändert), Holz {w0} -> {w1} (erwartet unverändert)")
    if abs(d1 - d0) > 0.5:
        err(f"Keule im Inventar wurde repariert ({d0} -> {d1}) – repariert werden soll nur, was im Werkbank-Fach liegt")
    if w0 != w1:
        err(f"Holz {w0} -> {w1}, erwartet unverändert")


# ---------------------------------------------------------------- Knopf „Reparieren“ im Werkbank-Fach (06.10.)
WB_UI = "/Game/Ash/UI/WBP_AshWorkbenchContainer"


def knopf(i):
    """Teil reparatur_knopf (i = 1, Mitspieler) bzw. reparatur_knopf_host (i = 0): Werkbank über den echten Weg (TryInteract) öffnen,
    im Fenster des Spielers den Knopf „Reparieren“ drücken -> beschädigte Keule im Werkbank-Fach repariert, 2 Holz aus dem Inventar weg"""
    def ctrl():
        host, mate = controllers_server()
        return mate if i else host

    def a():
        pawn = ctrl().get_controlled_pawn()
        prof(pawn).call_method("DebugGiveToStation", (crafting_comp(bench(0)), "Weapon_Club_001", 1, 35.0))   # Keule ins Werkbank-Fach
        give(pawn, "Component_Wood", 2)
        st["m"]["k0"] = (scount("Weapon_Club_001")[1], water(pawn).call_method("DebugCountItem", ("Component_Wood",)))
        prof(pawn).call_method("DebugQueueOpenBench", (bench(0),))

    def b():
        cls = unreal.load_asset(WB_UI).generated_class()
        found = list(unreal.WidgetLibrary.get_all_widgets_of_class(worlds()[i], cls, False))
        old = list(unreal.WidgetLibrary.get_all_widgets_of_class(
            worlds()[i], unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/UI_LootContainer").generated_class(), False))
        print(f"{TAG} Werkbank-Fenster beim {'Mitspieler' if i else 'Host'}: {len(found)}× WBP_AshWorkbenchContainer, {len(old)}× ESRPG UI_LootContainer")
        if not found:
            raise RuntimeError("kein Werkbank-Fach WBP_AshWorkbenchContainer offen")
        found[0].call_method("DebugQueueRepairClick")

    def c():
        pawn = ctrl().get_controlled_pawn()
        d0, w0 = st["m"]["k0"]
        d1, w1 = scount("Weapon_Club_001")[1], water(pawn).call_method("DebugCountItem", ("Component_Wood",))
        print(f"{TAG} nach dem Klick: Keule im Fach {d0} -> {d1} (erwartet 70), Holz {w0} -> {w1} (erwartet -2)")
        if abs(d1 - 70.0) > 0.5:
            err(f"Keule nach dem Klick nicht repariert ({d0} -> {d1})")
        if w0 - w1 != 2:
            err(f"Holz {w0} -> {w1}, erwartet 2 weniger")
    return [(12.0, a), (13.5, b), (15.5, c), (16.5, None)]


def einzeln():
    """Teil reparatur_einzeln (07.10., S7even „Auswählen + Knopf“, Host): Steinbeil (Platz 0) und Keule (Platz 1) beschädigt ins
    Werkbank-Fach, im Fenster Platz 1 wählen, „Reparieren“ -> nur die Keule ist repariert, das Steinbeil nicht; danach
    „Alle reparieren“ -> auch das Steinbeil"""
    def ctrl():
        return controllers_server()[0]

    def a():
        pawn = ctrl().get_controlled_pawn()
        cc = crafting_comp(bench(0))
        prof(pawn).call_method("DebugGiveToStation", (cc, "Tool_StoneHatchet", 1, 25.0))
        prof(pawn).call_method("DebugGiveToStation", (cc, "Weapon_Club_001", 1, 35.0))
        give(pawn, "Component_Wood", 10)
        give(pawn, "Tool_SharpStone", 3)
        st["m"]["e0"] = (scount("Tool_StoneHatchet")[1], scount("Weapon_Club_001")[1])
        print(f"{TAG} vorher: Steinbeil {st['m']['e0'][0]}, Keule {st['m']['e0'][1]}")
        prof(pawn).call_method("DebugQueueOpenBench", (bench(0),))

    def win():
        found = list(unreal.WidgetLibrary.get_all_widgets_of_class(worlds()[0], unreal.load_asset(WB_UI).generated_class(), False))
        if not found:
            raise RuntimeError("kein Werkbank-Fach WBP_AshWorkbenchContainer offen")
        return found[0]

    def b():
        w = win()
        w.call_method("AshSelectSlot", (0,))   # Steinbeil braucht Leinen, das noch fehlt -> Zeile nennt es
        line = str(w.get_editor_property("RepairInfo").get_text())
        print(f"{TAG} Steinbeil gewählt, Zeile: {line}")
        if "fehlt" not in line:
            err(f"Kosten-Zeile nennt nicht, was fehlt: {line}")
        w.call_method("AshSelectSlot", (1,))
        print(f"{TAG} gewählt: Platz {w.get_editor_property('AshSelPlus1') - 1}, Zeile: {w.get_editor_property('RepairInfo').get_text()}")
        w.call_method("DebugQueueRepairOneClick")

    def c():
        h, k = scount("Tool_StoneHatchet")[1], scount("Weapon_Club_001")[1]
        print(f"{TAG} nach „Reparieren“: Steinbeil {h} (erwartet unverändert), Keule {k} (erwartet 70)")
        if abs(k - 70.0) > 0.5:
            err(f"Keule (gewählt) nicht repariert: {k}")
        if abs(h - st["m"]["e0"][0]) > 0.5:
            err(f"Steinbeil (nicht gewählt) wurde mit repariert: {st['m']['e0'][0]} -> {h}")
        give(ctrl().get_controlled_pawn(), "Ash_Linen", 2)   # jetzt reicht es auch fürs Steinbeil
        win().call_method("DebugQueueRepairClick")

    def d():
        h = scount("Tool_StoneHatchet")[1]
        print(f"{TAG} nach „Alle reparieren“: Steinbeil {h}")
        if h <= st["m"]["e0"][0] + 0.5:
            err(f"Steinbeil nach „Alle reparieren“ nicht repariert: {h}")
    return [(12.0, a), (13.5, b), (15.5, c), (17.5, d), (18.5, None)]


# ---------------------------------------------------------------- Behälter-Rezepte (Task 10)
def rez_a():
    _, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    for it, n in (("Component_Clay", 4), ("Ash_Leather", 2), ("Ash_Sinew", 1)):
        give(pawn, it, n)
    st["m"]["z0"] = (water(pawn).call_method("DebugCountItem", ("Ash_ClayJug_Raw",)), water(pawn).call_method("DebugCountItem", ("Component_Clay",)),
                     prof(pawn).call_method("GetXP", ("Leder",)))
    prof(pawn).call_method("DebugCraft", ("Ash_Recipe_ClayJugRaw", 1))
    prof(pawn).call_method("DebugCraft", ("Ash_Recipe_Waterskin", 1))


def rez_b():
    _, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    raw0, clay0, xp0 = st["m"]["z0"]
    raw1, clay1 = water(pawn).call_method("DebugCountItem", ("Ash_ClayJug_Raw",)), water(pawn).call_method("DebugCountItem", ("Component_Clay",))
    xp1 = prof(pawn).call_method("GetXP", ("Leder",))
    skin = tuple(water(pawn).call_method("DebugCharges", ("Ash_Waterskin",)))
    print(f"{TAG} Behälter-Rezepte: ungebrannter Krug {raw0} -> {raw1}, Lehm {clay0} -> {clay1}, Trinkschlauch {skin} (erwartet leer), "
          f"Leder {xp0:.1f} -> {xp1:.1f} (erwartet +5)")
    if raw1 != raw0 + 1 or clay1 != clay0 - 4:
        err(f"ungebrannter Tonkrug nicht aus 4 Lehm geformt ({raw0} -> {raw1}, Lehm {clay0} -> {clay1})")
    if skin != (1, 0, 0):
        err(f"Trinkschlauch nach dem Herstellen {skin}, erwartet 1 Stück mit 0 Schlucken (neu = leer)")
    if abs((xp1 - xp0) - 5.0) > 0.01:
        err(f"Leder-Erfahrung +{xp1 - xp0:.1f}, erwartet +5")


# ---------------------------------------------------------------- Berufs-Übersicht (Task 11)
PROF_UI = "/Game/Ash/UI/WBP_AshProfessions"
# erwartet je Fenster: (Balken-Anteil, Anfang des Stufen-Texts) für Holz, Leder, Schmieden
WANT_HOST = ((0.25, "Stufe 2"), (0.0, "Stufe 1"), (0.0, "Stufe 3"))
WANT_MATE = ((0.0, "Stufe 1"), (0.5, "Stufe 1"), (0.0, "Stufe 1"))


def prof_widgets(i):
    """angezeigte Berufs-Fenster im Fenster i (ein ausgeblendetes bleibt als Objekt bestehen und zählt nicht)"""
    cls = unreal.load_asset(PROF_UI).generated_class()
    return [w for w in unreal.WidgetLibrary.get_all_widgets_of_class(worlds()[i], cls, False) if w.is_in_viewport()]


def anz_a():
    host, mate = controllers_server()
    prof(host.get_controlled_pawn()).call_method("SetProfessionXP", ("Holz", 150.0))
    prof(host.get_controlled_pawn()).call_method("SetProfessionXP", ("Schmieden", 300.0))
    prof(mate.get_controlled_pawn()).call_method("SetProfessionXP", ("Leder", 50.0))


def anz_b():
    for i in (0, 1):                                  # jeder in seinem eigenen Fenster: Taste B
        local_pc(i).get_controlled_pawn().call_method("AshProfessionsToggle")


def anz_c():
    for i, want in ((0, WANT_HOST), (1, WANT_MATE)):
        ws = prof_widgets(i)
        who = "Mitspieler" if i else "Host"
        if len(ws) != 1:
            err(f"{who}: {len(ws)} Berufs-Fenster offen, erwartet 1")
            continue
        rows = [tuple(ws[0].call_method("DebugRow", (r,))) for r in range(3)]
        print(f"{TAG} Berufs-Übersicht {who}: {rows}")
        for r, ((frac, text), (pct, shown)) in enumerate(zip(want, rows)):
            if abs(pct - frac) > 0.01 or not str(shown).startswith(text):
                err(f"{who} Zeile {r}: Balken {pct:.2f} / „{shown}“, erwartet {frac:.2f} / „{text} …“")
    local_pc(0).get_controlled_pawn().call_method("AshProfessionsToggle")   # Host schließt wieder


def anz_d():
    n0, n1 = len(prof_widgets(0)), len(prof_widgets(1))
    print(f"{TAG} nach zweitem B beim Host: Host {n0}, Mitspieler {n1} Fenster")
    if n0 != 0 or n1 != 1:
        err(f"zweites B schließt nicht (Host {n0}) oder wirkt beim Mitspieler mit ({n1})")


# ---------------------------------------------------------------- Durchsicht 06.10.: Nachlernen, Wiedereinstieg, Merkliste im Koop
def mehr_a():
    _, mate = controllers_server()
    st["m"]["mk0"] = learned(mate)
    prof(mate.get_controlled_pawn()).call_method("SetProfessionXP", ("Holz", 400.0))      # Stufe 1 -> 3 in einem Schritt


def mehr_b():
    _, mate = controllers_server()
    new = learned(mate) - st["m"]["mk0"]
    print(f"{TAG} Sprung Holz 1 -> 3: neu gelernt {len(new)}, Bogen {('Workbench', 'Weapon_Bow') in new}, Armbrust {('Workbench', 'Weapon_Crossbow') in new}")
    for want in (("Workbench", "Weapon_Bow"), ("Workbench", "Building_SpikedWall"), ("Workbench", "Weapon_Crossbow")):
        if want not in new:
            err(f"nach dem Sprung auf Stufe 3 nicht gelernt: {want[1]}")


def tod_a():
    host, _ = controllers_server()
    pawn = host.get_controlled_pawn()
    prof(pawn).call_method("DebugSetXPRaw", ("Holz", 150.0))          # alter Spielstand: Stufe 2, Rezepte aber nicht gelernt
    k = learned(host)
    st["m"]["t0"] = (pawn, ("Workbench", "Weapon_Bow") in k)
    print(f"{TAG} vorher: Holz Stufe {prof(pawn).call_method('GetLevel', ('Holz',))}, Bogen gelernt {('Workbench', 'Weapon_Bow') in k}")
    pawn.call_method("ChangeHealth", (-100000.0, False, None))


def tod_b():
    host, _ = controllers_server()
    manager(host).call_method("RespawnPlayerCharacter_Server")       # wie der Knopf „Wiederbeleben“


def tod_c():
    host, _ = controllers_server()
    old, had_bow = st["m"]["t0"]
    pawn = host.get_controlled_pawn()
    lvl = prof(pawn).call_method("GetLevel", ("Holz",)) if pawn else None
    k = learned(host)
    shown = offered(0, crafting_comp(bench(0)))
    print(f"{TAG} nach Tod und Wiedereinstieg: neue Figur {pawn is not None and pawn != old}, Holz Stufe {lvl}, Bogen gelernt {('Workbench', 'Weapon_Bow') in k}, "
          f"an der Werkbank angeboten {'Weapon_Bow' in shown} (vorher gelernt {had_bow})")
    if pawn is None or pawn == old:
        err("keine neue Figur nach dem Wiedereinstieg")
    if lvl != 2:
        err(f"Berufsstufe nach dem Wiedereinstieg {lvl}, erwartet 2")
    if had_bow:
        err("Versuch ungültig: Bogen war schon vor dem Tod gelernt")
    if ("Workbench", "Weapon_Bow") not in k or "Weapon_Bow" not in shown:
        err("Rezepte der erreichten Stufe wurden nach dem Wiedereinstieg nicht nachgelernt")


def tracker_of(i):
    cls = unreal.load_asset("/Game/Ash/Systems/Crafting/AC_AshCraftTracker").generated_class()
    return bench(i).get_component_by_class(cls)


def km_a():
    host, mate = controllers_server()
    comp = crafting_comp(bench(0))
    st["m"]["km0"] = (prof(host.get_controlled_pawn()).call_method("GetXP", ("Holz",)), prof(mate.get_controlled_pawn()).call_method("GetXP", ("Holz",)))
    give(host.get_controlled_pawn(), "Component_Wood", 15)
    prof(host.get_controlled_pawn()).call_method("DebugSetStation", (comp,))
    prof(host.get_controlled_pawn()).call_method("DebugStationCraft", ("Character_Chest", 1))   # 7 s


def km_b():
    tracker_of(0).call_method("DebugPausePoll", (True,))              # Abgleich bleibt stehen, bis B klickt


def km_c():
    host, mate = controllers_server()
    comp = crafting_comp(bench(0))
    q = len(comp.call_method("GetBlueprintsQueue"))
    print(f"{TAG} Truhe des Hosts fertig (Warteschlange {q}); jetzt klickt der Mitspieler, bevor der Abgleich läuft")
    if q:
        err(f"Versuch ungültig: Auftrag des Hosts noch nicht fertig ({q})")
    prof(host.get_controlled_pawn()).call_method("DebugSetStation", (None,))
    give(mate.get_controlled_pawn(), "Component_Wood", 15)
    prof(mate.get_controlled_pawn()).call_method("DebugSetStation", (comp,))
    prof(mate.get_controlled_pawn()).call_method("DebugStationCraft", ("Character_Chest", 1))
    tracker_of(0).call_method("DebugPausePoll", (False,))


def km_d():
    host, mate = controllers_server()
    h0, m0 = st["m"]["km0"]
    h1, m1 = prof(host.get_controlled_pawn()).call_method("GetXP", ("Holz",)), prof(mate.get_controlled_pawn()).call_method("GetXP", ("Holz",))
    print(f"{TAG} Merkliste im Koop: Host {h0:.0f} -> {h1:.0f} (erwartet +5), Mitspieler {m0:.0f} -> {m1:.0f} (erwartet +5)")
    if abs((h1 - h0) - 5.0) > 0.01 or abs((m1 - m0) - 5.0) > 0.01:
        err(f"Erfahrung falsch verteilt: Host +{h1 - h0:.0f}, Mitspieler +{m1 - m0:.0f}, erwartet je +5")


# ---------------------------------------------------------------- Teil mischen (cf9, 09.10.)
def inv_wood(pawn):
    return part(pawn, "AshWater").call_method("DebugCountItem", ("Component_Wood",))


def mix_start(in_station, in_inv):
    def f():
        _, mate = controllers_server()
        pawn, cc = mate.get_controlled_pawn(), crafting_comp(bench(0))
        st["m"]["w0"] = inv_wood(pawn)
        prof(pawn).call_method("DebugGiveToStation", (cc, "Component_Wood", in_station, -1.0))
        give(pawn, "Component_Wood", in_inv)
        prof(pawn).call_method("DebugSetStation", (cc,))
        prof(pawn).call_method("DebugStationCraft", ("Character_Chest", 1))
    return f


def mix_check(started, station_left, inv_used, label):
    def f():
        _, mate = controllers_server()
        pawn, cc = mate.get_controlled_pawn(), crafting_comp(bench(0))
        q = len(cc.call_method("GetBlueprintsQueue"))
        s = scount("Component_Wood")[0]
        print(f"{TAG} {label}: Warteschlange {q}, Holz im Fach {s} (erwartet {station_left}), Inventar {st['m']['w0']} -> {inv_wood(pawn)}")
        if (q > 0) != started:
            err(f"{label}: Auftrag {'nicht ' if started else ''}gestartet")
        if s != station_left:
            err(f"{label}: {s} Holz im Fach, erwartet {station_left}")
        if inv_wood(pawn) != st["m"]["w0"] + (0 if started else inv_used):
            err(f"{label}: Inventar-Holz {inv_wood(pawn)}, erwartet {st['m']['w0'] + (0 if started else inv_used)}")
        prof(pawn).call_method("DebugSetStation", (None,))
    return f


# ---------------------------------------------------------------- Bögen auch aus Pflanzenschnur (S7even 17.10.: „zusätzlich“)
SCHNUR_REZEPTE = ("Ash_Recipe_HunterBow_Pflanzenschnur",)   # Langbogen 19.10. gelöscht


def schnur_a():
    _, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    prof(pawn).call_method("SetProfessionXP", ("Holz", 400.0))      # Stufe 3: Hartholzbogen (2) frei
    for it, n in (("Ash_Wood_Oak", 2), ("Ash_PlantString", 1)):    # keine Sehnen (S7even 19.10.: 2 Hartholz + 1 Pflanzenschnur)
        give(pawn, it, n)
    w = water(pawn)
    st["m"]["s0"] = tuple(w.call_method("DebugCountItem", (i,)) for i in ("Ash_Bow_Hunter", "Ash_PlantString", "Ash_Wood_Oak", "Ash_Sinew"))
    prof(pawn).call_method("DebugCraft", (SCHNUR_REZEPTE[0], 1))


def schnur_b():
    _, mate = controllers_server()
    pawn = mate.get_controlled_pawn()
    k = learned(mate)
    w = water(pawn)
    s0 = st["m"]["s0"]
    s1 = tuple(w.call_method("DebugCountItem", (i,)) for i in ("Ash_Bow_Hunter", "Ash_PlantString", "Ash_Wood_Oak", "Ash_Sinew"))
    print(f"{TAG} Bogen aus Pflanzenschnur: gelernt {[r for r in SCHNUR_REZEPTE if ('Workbench', r) in k]}, Hartholzbogen/Schnur/Hartholz/Sehnen {s0} -> {s1}")
    for r in SCHNUR_REZEPTE:
        if ("Workbench", r) not in k:
            err(f"Holz Stufe 3: {r} nicht gelernt")
    if s1[0] != s0[0] + 1 or s1[1] != s0[1] - 1 or s1[2] != s0[2] - 2 or s1[3] != s0[3]:
        err(f"Hartholzbogen nicht aus 2 Hartholz + 1 Pflanzenschnur hergestellt ({s0} -> {s1})")


PARTS = {
    # Truhe = 15 Holz: 10 im Fach + 5 im Inventar startet (Fach leer, Inventar-Holz weg); 10 + 4 startet nicht, nichts wandert
    "mischen": [(12.0, mix_start(10, 5)), (13.0, mix_check(True, 0, 5, "10 Fach + 5 Inventar")), (14.0, None)],
    "mischen_zuwenig": [(12.0, mix_start(10, 4)), (13.0, mix_check(False, 10, 4, "10 Fach + 4 Inventar")), (14.0, None)],
    "mehrstufig": [(12.0, mehr_a), (14.0, mehr_b), (15.0, None)],
    "nachlernen_tod": [(12.0, tod_a), (15.0, tod_b), (21.0, tod_c), (22.0, None)],
    "koop_merkliste": [(12.0, km_a), (12.5, km_b), (21.0, km_c), (31.0, km_d), (32.0, None)],
    "anzeige": [(12.0, anz_a), (13.0, anz_b), (15.0, anz_c), (16.0, anz_d), (17.0, None)],
    "behaelter_rezepte": [(12.0, rez_a), (32.0, rez_b), (33.0, None)],
    "bogen_schnur": [(12.0, schnur_a), (45.0, schnur_b), (46.0, None)],   # Jagdbogen braucht 30 s
    "reparatur_knopf": knopf(1),
    "reparatur_knopf_host": knopf(0),
    "reparatur_einzeln": einzeln(),
    "reparatur_inv": [(12.0, repinv_a), (14.0, repinv_b), (15.0, None)],
    "reparatur": [(12.0, rep_a), (14.0, rep_b), (16.0, rep_c), (18.0, rep_d), (19.0, None)],
    "qualitaet": [(12.0, qualitaet_a), (22.0, qualitaet_b), (23.0, None)],
    "bauplan": [(12.0, bauplan_a), (14.0, bauplan_b), (16.0, bauplan_c), (17.0, None)],
    "auto": [(12.0, auto_open), (13.5, auto_start), (24.0, auto_check), (25.0, None)],
    "figur": [(12.0, figur_start), (22.0, figur_check), (23.0, None)],
    "station_xp": [(12.0, station_xp_start), (13.0, station_away), (30.0, station_check(10, "2 Truhen an der Werkbank")), (31.0, None)],
    "abbrechen": [(12.0, abbrechen_start), (13.0, station_away), (30.0, station_check(10, "3 Truhen, eine abgebrochen")), (31.0, None)],
    "lernen": [(12.0, lernen_a), (14.0, lernen_b), (15.0, None)],
    "beruf": [(12.0, beruf_a), (24.0, beruf_b), (25.0, None)],
    "aufstieg": [(12.0, aufstieg_a), (20.0, aufstieg_b), (24.0, aufstieg_c), (25.0, None)],
    "spike": [(12.0, spike_setup), (15.0, spike_base), (18.0, spike_learned), (28.0, spike_dead), (29.0, None)],
}
STEPS = PARTS[PART]


def finish():
    unreal.unregister_slate_post_tick_callback(h)
    print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} Teil {PART} ({len(st['errs'])} Fehler)")


def tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: ein Editor im Hintergrund läuft mit 3–15 Bildern/s, die Slate-Zeit misst
    # dann zu kurz); vor dem Play zählt weiter die Slate-Zeit, ein Setzen von st["t"] von außen verankert neu
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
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


# 2 Spieler als Listen Server (17.10.: die Bogen-Prüfungen stellen vor jedem Lauf 1 Spieler ein -> sonst „kein Mitspieler“)
import json as _json
unreal.get_default_object(unreal.ConfigSettingsToolset).call_method("SetSectionProperties", ("Editor", "LevelEditor", "PlayIn",
    _json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet Teil {PART}")
