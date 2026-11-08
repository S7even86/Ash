"""Fenster- und Tastenprüfung für H:\\ASH (Gesamtprüfung 07.11.): öffnet und schließt alle Spielfenster im Play mit echten
Tasten (Slate PressKey) und prüft nach jedem Schritt den Zustand. Nach jedem Umbau an Fenstern, Tasten oder Stationen laufen lassen.

Aufruf (Git Bash, Editor H:\\ASH offen mit L_AshTests, kein Play):
  MSYS_NO_PATHCONV=1 "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ash_fenster_pruefung.py
Ablauf: Spielstände nach H:/ASH/Saved/qa/fp_sicherung, fester Prüf-Spielstand aus H:/ASH/Saved/qa/saves_v2 hinein, Play 1 Spieler im eigenen Fenster 1600x900 (Lumen aus), Schritte, Play aus,
Einstellungen und Spielstände zurück (Byte-Vergleich). Ausgabe je Schritt „ok“/„FALSCH“, am Ende ASH-FENSTER PASSED n/n bzw. FAILED.
Grenzen: Esc nur, wenn ein Fenster den Fokus hat (sonst beendet Esc das Editor-Play); Halte-Interaktionen (Händler, 0,5 s) werden
direkt ausgelöst; das Rechtsklick-Menü wird direkt geöffnet, die Tasten darin sind echt."""
import json, os, shutil, subprocess, sys, tempfile, time, urllib.request, filecmp
sys.stdout.reconfigure(encoding="utf-8")

TAG = "ASH-FENSTER"
MCP = "http://127.0.0.1:8000/mcp"
LOCK = "H:/ASH/Saved/ash_pie.lock"
SAVES = "H:/ASH/Saved/SaveGames"
BACKUP = "H:/ASH/Saved/qa/fp_sicherung"
TESTSAVES = "H:/ASH/Saved/qa/saves_v2"  # fester Prüf-Spielstand (07.11. 13:49), damit S7evens aktueller Stand (z. B. Durst 0) die Prüfung nicht stört
PY = sys.executable
WORLD = "unreal.EditorLevelLibrary.get_pie_worlds(False)[0]"

# Im Editor vor jeder Prüfung: Namen für die Ausdrücke
PRE = """import unreal, math, re
w = %s
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
hud = pc.call_method("BPI_GetMainUI")
wih = hud.get_editor_property("W_InventoryHUD")
wi = wih.get_editor_property("W_Inventory")
INVC = unreal.load_class(None, "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent.BPC_PlayerInventoryComponent_C")
inv = pc.get_component_by_class(INVC) or pawn.get_component_by_class(INVC)
def items():
    out = []
    for i, s in enumerate(inv.get_editor_property("Inventory")):
        m = re.search(r'ID_[^=]*="?([^",]*)"?,Amount_[^=]*=(\\d+)', s.export_text())
        if m and m.group(1) not in ("None", "") and int(m.group(2)) > 0: out.append(m.group(1))
    return out
def offen(): return hud.call_method("Is Interactable Widget Visible")
def lay(): return wi.get_editor_property("AshLayoutState")
def reiter(): return wih.get_editor_property("AshTab")
def actor(l): return [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if x.get_actor_label() == l][0]
def sicht(path):
    c = unreal.load_class(None, path + "." + path.rsplit("/", 1)[1] + "_C")
    return any(x.is_visible() for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, c, False))
def goto(l, dist=170, pitch=-15, ang=90):
    t = actor(l).get_actor_location()
    p = unreal.Vector(t.x + dist * math.cos(math.radians(ang)), t.y + dist * math.sin(math.radians(ang)), t.z + 100)
    pawn.set_actor_location(p, False, True)
    pc.set_control_rotation(unreal.Rotator(0, pitch, math.degrees(math.atan2(t.y - p.y, t.x - p.x))))
def zu():
    if offen():
        [c for c in pc.get_components_by_class(unreal.ActorComponent) if "SharedActions" in c.get_class().get_name()][0].call_method("Close Inventory Menu")
def amt(i):
    m = re.search(r'ID_[^=]*="?([^",]*)"?,Amount_[^=]*=(\d+)', inv.get_editor_property("Inventory")[i].export_text())
    return int(m.group(2)) if m and m.group(1) not in ("None", "") else 0
def leer(): return [i for i in range(len(inv.get_editor_property("Inventory"))) if amt(i) == 0 and i not in getattr(unreal, "ash_s", ())][0]
def holz(): return [i for i in range(len(inv.get_editor_property("Inventory"))) if "Ash_Wood" in inv.get_editor_property("Inventory")[i].export_text() and amt(i) > 3][0]
def optionen(i): wi.call_method("Toggle Item Options Widget", (i, inv, wi.call_method("Get Slot", (i,))))
def alle(path): return list(unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.load_class(None, path + "." + path.rsplit("/", 1)[1] + "_C"), False))
def shop(): return [x for x in alle("/Game/Ash/UI/W_Shop") if x.is_visible()][0]
def ware(id_, kauf=True): return [x for x in alle("/Game/Ash/UI/W_Shop_Item") if str(x.get_editor_property("Item ID")) == id_ and x.get_editor_property("Purchase") == kauf and not x.get_editor_property("ImKorb")][0]
def muenzen(): return sum(amt(i) for i in range(len(inv.get_editor_property("Inventory"))) if '"Cash"' in inv.get_editor_property("Inventory")[i].export_text() or "=Cash," in inv.get_editor_property("Inventory")[i].export_text())
def leiste(): return hud.get_editor_property("W_PlayerStats").get_editor_property("Hotbar").get_visibility()
""" % WORLD

# Schritte: ("K", Taste) echte Taste | ("P", Python) Vorbereitung | ("C", Name, Ausdruck) muss True ergeben
OPT, FRAGE = 'wi.get_editor_property("W_Inventory_ItemOptions").is_visible()', 'wi.get_editor_property("AshConfirmBox").is_visible()'
STEPS = [
    ("P", 'inv.call_method("Add Item or Drop", ("Ash_Wood", 30, unreal.Vector(0, 0, 0))); inv.call_method("Add Item or Drop", ("Ash_Stone", 6, unreal.Vector(0, 0, 0)))'),
    ("K", "Tab"), ("C", "Tab öffnet den Rucksack", "offen() and lay() == 0"),
    ("K", "E"), ("C", "E wechselt zu Herstellen", "reiter() == 1"),
    ("P", 'wc = wi.get_editor_property("W_Crafting"); wc.call_method("Update Crafting Information", ("Ash_Stick",)); inv.call_method("Add Item or Drop", ("Ash_Wood", 2, unreal.Vector(0, 0, 0))); wc.call_method("Craft"); q = wc.get_editor_property("CraftingQueue").get_all_children()[-1]; q.set_editor_property("Repair", True); q.set_editor_property("At Index", leer()); q.set_editor_property("Crafting Listing ID", "Ash_Hatchet_Stone"); q.call_method("AshRepCheck")'),
    ("C", "Abbruch-Meldung liegt über dem offenen Fenster", "len(hud.get_editor_property('SpaceForTask').get_all_children()) > 0 and hud.get_editor_property('SpaceForTask').get_parent().get_all_children()[-1] == hud.get_editor_property('SpaceForTask')"),
    ("K", "Equals"), ("K", "Equals"), ("C", "+ erhöht die Menge", 'wi.get_editor_property("W_Crafting").get_editor_property("Amount") == 3'),
    ("K", "Q"), ("C", "Q zurück zum Rucksack", "reiter() == 0"),
    ("P", "optionen([i for i, s in enumerate(inv.get_editor_property('Inventory')) if 'Ash_Stone' in s.export_text()][0])"),
    ("C", "Rechtsklick-Menü offen", OPT),
    ("K", "Escape"), ("C", "Esc schließt nur das Menü", f"not {OPT} and offen()"),
    ("P", "optionen([i for i, s in enumerate(inv.get_editor_property('Inventory')) if 'Ash_Stone' in s.export_text()][0])"),
    ("K", "Delete"), ("C", "Del im Menü fragt Destroy", FRAGE),
    ("K", "Escape"), ("C", "Esc auf die Frage zerstört nichts", f"not {FRAGE} and 'Ash_Stone' in items()"),
    ("K", "Tab"), ("C", "Tab schließt", "not offen()"),
    ("K", "Enter"), ("P", 'chat = unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.load_class(None, "/Game/Ash/UI/Chat/W_Chat.W_Chat_C"), False)[0]; chat.get_editor_property("EditableTextBox_0").set_text(unreal.Text("Pruefung"))'),
    ("K", "Enter"), ("C", "Chat-Nachricht wird gesendet und angezeigt", "len(unreal.WidgetLibrary.get_all_widgets_of_class(w, unreal.load_class(None, '/Game/Ash/UI/Chat/W_ChatMsg.W_ChatMsg_C'), False)) > 0"),
    ("K", "Enter"), ("K", "Enter"), ("K", "Tab"), ("C", "Chat ohne Text schließt, Tab geht danach", "offen()"),
    ("K", "Tab"), ("K", "M"), ("C", "M öffnet die Karte mit Fokus", 'offen() and reiter() == 4 and (wih.has_keyboard_focus() or alle("/Game/Ash/UI/W_Bigmap")[0].has_keyboard_focus())'),
    ("C", "Karte zeigt die Ash-Legende mit 6 Arten", 'all(alle("/Game/Ash/UI/W_Bigmap")[0].get_editor_property(f"L{i}").is_visible() for i in range(6))'),
    ("P", 'unreal.ash_k = len(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Game/Ash/World/Actors/BP_Checkpoint.BP_Checkpoint_C")))'),
    ("K", "SpaceBar"), ("C", "Leertaste auf der Karte schaltet den eigenen Marker um", 'len(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.load_class(None, "/Game/Ash/World/Actors/BP_Checkpoint.BP_Checkpoint_C"))) != unreal.ash_k'),
    ("K", "E"), ("C", "E auf der Karte wechselt den Reiter", "reiter() == 0"),
    ("K", "Tab"), ("C", "Tab schließt die Karte", "not offen()"),
    ("K", "P"), ("C", "P öffnet das Pausenmenü", 'sicht("/Game/Ash/UI/Mission/W_PauseMenu")'),
    ("C", "Pause zeigt das Ash-Band", 'sicht("/Game/Ash/UI/Menus/WBP_AshMenuBand")'),
    ("K", "P"), ("C", "P schließt das Pausenmenü", 'not sicht("/Game/Ash/UI/Mission/W_PauseMenu")'),
    ("K", "C"), ("C", "Spieltaste C (Ducken) kommt an", 'pawn.get_editor_property("character_movement").is_crouching()'),
    ("K", "C"),
    ("P", 'goto("AshT_9_Truhe_Voll", 130, -25)'), ("K", "E"), ("C", "Kiste öffnet mit E", "offen() and lay() == 2"),
    ("K", "Q"), ("C", "Q blättert an der Kiste nicht", "offen() and lay() == 2"),
    ("K", "Shift+G"), ("C", "Shift+G lagert alles ein", "'Ash_Wood' not in items()"),
    ("K", "T"), ("C", "T nimmt alles", "'Ash_Wood' in items()"),
    ("K", "Tab"), ("C", "Tab schließt die Kiste", "not offen()"),
    ("P", 'goto("AshT_12_Werkbank")'), ("K", "E"), ("C", "Werkbank öffnet Herstellen", "offen() and lay() == 1"),
    ("K", "E"), ("C", "E blättert an der Werkbank nicht", "offen() and lay() == 1 and reiter() == 1"), ("P", "zu()"),
    ("P", 'goto("AshT_6_TailorBench")'), ("K", "E"), ("C", "Tailor's Bench ohne Reparatur", "offen() and lay() == 1 and not wi.call_method('AshRepOk')"), ("P", "zu()"),
    ("P", 'goto("AshT_6_Anvil")'), ("K", "E"), ("C", "Anvil mit Reparatur", "offen() and lay() == 1 and wi.call_method('AshRepOk')"),
    ("P", "zu()"),
    ("P", 'goto("AshT_6_Furnace")'), ("K", "E"), ("C", "Furnace öffnet", "offen()"), ("P", "zu()"),
    ("P", 'goto("AshT_11_Lagerfeuer", 170, -45)'), ("K", "E"), ("C", "Lagerfeuer Platz 11 öffnet", "offen() and lay() == 3"),
    ("C", "Feuer zeigt Brennstoff- und Kochfächer", 'len([x for x in alle("/Game/Ash/UI/Menus/WBP_AshFeuerFach") if x.is_visible()]) >= 4'),
    ("P", 'inv.call_method("Add Item or Drop", ("Ash_Wood", 2, unreal.Vector(0, 0, 0))); unreal.ash_f = [x for x in alle("/Game/Ash/UI/W_Refinery") if x.is_visible()][0].get_editor_property("Current Fuel"); [x for x in alle("/Game/Ash/UI/Menus/WBP_AshFeuerFach") if str(x.get_editor_property("ItemID")) == "Ash_Wood"][0].call_method("LegenK")'),
    ("C", "Klick auf das Holz-Fach legt Brennstoff nach", '[x for x in alle("/Game/Ash/UI/W_Refinery") if x.is_visible()][0].get_editor_property("Current Fuel") > unreal.ash_f + 40'),
    ("K", "Q"), ("C", "Q blättert am Lagerfeuer nicht", "offen() and lay() == 3"), ("K", "Tab"),
    ("P", 'actor("AshT_12_Haendler").call_method("BPI_Interaction_Interact", (pc, 0))'), ("C", "Händler-Fenster offen", 'sicht("/Game/Ash/UI/W_Shop")'),
    ("C", "Schnellleiste im Laden ausgeblendet", "leiste() == unreal.SlateVisibility.HIDDEN"),
    ("P", 'inv.call_method("Add Item or Drop", ("Cash", 60, unreal.Vector(0, 0, 0))); unreal.ash_c = muenzen(); shop().call_method("InKorbK", (ware("Ash_Bread"),))'),
    ("C", "Wie viele? bei mehreren möglichen Käufen", 'shop().get_editor_property("WieViele").is_visible()'),
    ("P", 'shop().get_editor_property("WieVieleSchieber").set_value(2.0); shop().call_method("WahlOkK")'),
    ("C", "Korb: Brot ×2, Summe −48 Kupfer", 'shop().get_editor_property("KorbListe").get_children_count() == 1 and str(shop().get_editor_property("SummeBetrag").get_editor_property("K_T").get_text()) == "48"'),
    ("P", 'shop().call_method("AbschliessenK")'), ("C", "Handel abschließen: 48 Münzen weniger, Korb leer", "muenzen() == unreal.ash_c - 48 and shop().get_editor_property('KorbListe').get_children_count() == 0 and 'Ash_Bread' in items()"),
    ("P", 'shop().call_method("KaufSetzenK", (4,)); shop().get_editor_property("KaufSuche").set_text(unreal.Text("Br"))'),
    ("C", "Filter Nahrung und Suche „Br“: Brot hell, Apfel abgedunkelt", 'ware("Ash_Bread").get_render_opacity() == 1.0 and ware("Ash_Apple").get_render_opacity() < 0.5'),
    ("K", "Tab"), ("C", "Tab schließt den Händler", 'not sicht("/Game/Ash/UI/W_Shop")'),
    ("C", "Schnellleiste nach dem Laden wieder da", "leiste() != unreal.SlateVisibility.HIDDEN"),
    ("K", "B"), ("C", "B nimmt den Bauplan", 'pawn.get_editor_property("Holdable Actor") and "BuildingPlan" in pawn.get_editor_property("Holdable Actor").get_class().get_name()'),
    ("P", 'unreal.ash_s = (); a = holz(); n = amt(a); e = leer(); unreal.ash_s = (a, e, n); inv.call_method("SERVER Split Stack", (a, inv, -2 - e, inv))'),
    ("C", "Alt-Teilen legt ein Stück ab", "amt(unreal.ash_s[1]) == 1 and amt(unreal.ash_s[0]) == unreal.ash_s[2] - 1"),
    ("P", 'a, e1, n = unreal.ash_s; e = leer(); unreal.ash_s = (a, e1, n, e); inv.call_method("SERVER Split Stack", (a, inv, e, inv))'),
    ("C", "Shift-Teilen legt die Hälfte ab", "amt(unreal.ash_s[3]) == (unreal.ash_s[2] - 1 + 1) // 2 and amt(unreal.ash_s[0]) == (unreal.ash_s[2] - 1) // 2"),
    ("P", 'a, e1, n, e2 = unreal.ash_s; inv.call_method("SERVER Split Stack", (a, inv, -2 - e1, inv))'),
    ("C", "Alt-Teilen auf denselben Stapel legt eins dazu", "amt(unreal.ash_s[1]) == 2 and amt(unreal.ash_s[0]) == (unreal.ash_s[2] - 1) // 2 - 1"),
    ("P", 'a, e1, n, e2 = unreal.ash_s; inv.call_method("SERVER Swap Items", (e1, inv, a, inv)); inv.call_method("SERVER Swap Items", (e2, inv, a, inv))'),
    ("C", "Ziehen auf denselben Gegenstand legt zusammen", "amt(unreal.ash_s[0]) == unreal.ash_s[2] and amt(unreal.ash_s[1]) == 0 and amt(unreal.ash_s[3]) == 0"),
    ("K", "Tab"), ("P", 'inv.call_method("Add Item or Drop", ("Ash_Torch", 1, unreal.Vector(0, 0, 0))); i = [k for k in range(len(inv.get_editor_property("Inventory"))) if "Ash_Torch" in inv.get_editor_property("Inventory")[k].export_text()][0]; wi.call_method("AshUseOwn", (wi.call_method("Get Slot", (i,)),)); import time; time.sleep(1.5)'),
    ("C", "Doppelklick-Weg: Torch kommt in die Hand", 'pawn.get_editor_property("Holdable Actor") is not None and "Torch" in pawn.get_editor_property("Holdable Actor").get_class().get_name()'), ("K", "Tab"),
    ("K", "Tab"), ("P", 'unreal.ash_s = (); a = holz(); n = amt(a); b = leer(); unreal.ash_m = (a, n, b); wi.call_method("Get Slot", (a,)).call_method("Start Split Action"); wi.call_method("Get Slot", (b,)).call_method("Stop Split Action")'),
    ("C", "Verschieben auf ein leeres Fach", "amt(unreal.ash_m[0]) == 0 and amt(unreal.ash_m[2]) == unreal.ash_m[1]"),
    ("P", 'a, n, b = unreal.ash_m; unreal.ash_s = (b,); c = leer(); unreal.ash_m = (b, n, c); wi.call_method("Get Slot", (b,)).call_method("Start Split Action"); wi.call_method("Get Slot", (c,)).call_method("Stop Split Action")'),
    ("C", "Gleich noch einmal verschieben (Zieh-Bild aufgeräumt)", "amt(unreal.ash_m[0]) == 0 and amt(unreal.ash_m[2]) == unreal.ash_m[1]"), ("K", "Tab"),
    ("P", 'unreal.ash_s = (); a = holz(); unreal.ash_t = (a, amt(a), [i for i in range(len(inv.get_editor_property("Inventory"))) if "Ash_Wood" in inv.get_editor_property("Inventory")[i].export_text() and amt(i) > 0]); inv.call_method("SERVER Split Item Amount", (a, inv, 2))'),
    ("C", "Teilen über das Menü legt in ein freies Rucksackfach (nicht in die Leiste)", 'amt(unreal.ash_t[0]) == unreal.ash_t[1] - 2 and [i for i in [i for i in range(len(inv.get_editor_property("Inventory"))) if "Ash_Wood" in inv.get_editor_property("Inventory")[i].export_text() and amt(i) > 0] if i not in unreal.ash_t[2]] and min(i for i in [i for i in range(len(inv.get_editor_property("Inventory"))) if "Ash_Wood" in inv.get_editor_property("Inventory")[i].export_text() and amt(i) > 0] if i not in unreal.ash_t[2]) >= 10'),
]


def editor(code):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(code)
    try:
        for _ in range(5):
            r = subprocess.run([PY, "G:/Game/Tools/ue_remote.py", f.name, "--project", "Ash", "--timeout", "60"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode == 0 or "Remote party failed" not in r.stderr:
                break
            time.sleep(5)
    finally:
        os.unlink(f.name)
    if r.returncode != 0:
        raise RuntimeError((r.stdout + r.stderr).strip()[-600:])
    return r.stdout


class Mcp:
    def __init__(self):
        self.session, self.id = None, 10
        self.rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                  "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "ash-fenster", "version": "1"}}})
        self.rpc({"jsonrpc": "2.0", "method": "notifications/initialized"}, answer=False)

    def rpc(self, body, answer=True):
        h = {"content-type": "application/json", "accept": "application/json, text/event-stream"}
        if self.session:
            h["mcp-session-id"] = self.session
        req = urllib.request.Request(MCP, data=json.dumps(body).encode(), headers=h, method="POST")
        with urllib.request.urlopen(req, timeout=120) as resp:
            self.session = self.session or resp.headers.get("mcp-session-id")
            text = resp.read().decode("utf-8", "replace")
        if answer:
            return json.loads(next((l[6:] for l in text.splitlines() if l.startswith("data: ")), text))

    def call(self, toolset, tool, args):
        self.id += 1
        return self.rpc({"jsonrpc": "2.0", "id": self.id, "method": "tools/call",
                         "params": {"name": "call_tool", "arguments": {"toolset_name": toolset, "tool_name": tool, "arguments": args}}})


def main():
    before = editor("""import json, unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft schon")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
old = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "NewWindowWidth", "NewWindowHeight", "NewWindowPosition"])))
old["cvars"] = {n: unreal.SystemLibrary.get_console_variable_string_value(n) for n in ("r.Lumen.DiffuseIndirect.Allow", "r.Lumen.Reflections.Allow")}
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1, "NewWindowWidth": 1600, "NewWindowHeight": 900, "NewWindowPosition": {"x": 60, "y": 60}})))
for n in old["cvars"]:
    unreal.SystemLibrary.execute_console_command(None, n + " 0")
print(json.dumps(old))
""").strip().splitlines()[-1]
    shutil.rmtree(BACKUP, ignore_errors=True)
    shutil.copytree(SAVES, BACKUP)
    for f in os.listdir(TESTSAVES):
        shutil.copy2(f"{TESTSAVES}/{f}", f"{SAVES}/{f}")
    ok, bad, mcp = 0, [], None
    try:
        mcp = Mcp()
        mcp.call("EditorToolset.EditorAppToolset", "StartPIE", {"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 8}})
        for st in STEPS:
            if st[0] == "K":
                mcp.call("SlateInspectorToolset.SlateInspectorToolset", "PressKey", {"key": st[1]})
                time.sleep(1.5)
            elif st[0] == "P":
                editor(PRE + st[1] + "\n")
                time.sleep(1.0)
            else:
                out = editor(PRE + f"print('ERG', bool({st[2]}))\n")
                good = "ERG True" in out
                ok += good
                if not good:
                    bad.append(st[1])
                print(f"{TAG} {'ok    ' if good else 'FALSCH'} {st[1]}", flush=True)
    finally:
        try:
            if mcp:
                mcp.call("EditorToolset.EditorAppToolset", "StopPIE", {})
        except Exception as e:
            print(f"{TAG} StopPIE: {e}")
        time.sleep(3)
        editor(f"""import json, unreal
old = json.loads(r'''{before}''')
cvars = old.pop("cvars")
unreal.get_default_object(unreal.ConfigSettingsToolset).call_method("SetSectionProperties", ("Editor", "LevelEditor", "PlayIn", json.dumps(old)))
for n, v in cvars.items():
    unreal.SystemLibrary.execute_console_command(None, n + " " + v)
""")
        for f in os.listdir(BACKUP):
            shutil.copy2(f"{BACKUP}/{f}", f"{SAVES}/{f}")
        same = all(filecmp.cmp(f"{BACKUP}/{f}", f"{SAVES}/{f}", shallow=False) for f in os.listdir(BACKUP))
        print(f"{TAG} Spielstände zurück: {'byte-gleich' if same else 'ABWEICHUNG'}")
    n = sum(1 for s in STEPS if s[0] == "C")
    print(f"{TAG} {'PASSED' if not bad and ok == n else 'FAILED'} {ok}/{n}" + (f" falsch: {'; '.join(bad)}" if bad else ""))
    return 0 if not bad and ok == n else 1


if __name__ == "__main__":
    for _ in range(180):
        if os.path.isfile(LOCK) and time.time() - os.path.getmtime(LOCK) < 900:
            time.sleep(5)
        else:
            break
    open(LOCK, "w").write(f"fenster_pruefung {os.getpid()} {time.strftime('%H:%M:%S')}\n")
    try:
        sys.exit(main())
    except Exception as e:
        print(f"{TAG} FAILED: {e}")
        sys.exit(1)
    finally:
        os.remove(LOCK) if os.path.exists(LOCK) else None
