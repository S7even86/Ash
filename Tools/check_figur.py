"""Play-Prüfung Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md). Muster Tools/check_kleidung.py.
Teile (jeder Teil ein eigener Play-Lauf):
  standard       – Grundfigur kahl: MH_Face = SKM_MH_Ash_M_K1_FaceMesh, fünf Grooms mit Bindung *_Kopf_K1 auf dieses Gesicht, MH_Outfit = Bruche.
  teile          – SetzeFigurLokal mit Testwahl -> Kopf, Grooms, Bindung, Haut-/Haar-/Augen-Parameter an der Figur; Haar_Keins -> Groom leer.
  unbekannt      – unbekannte Zeilennamen -> Standard (K1, erstes Haar mit Asset), keine Fehlerzeile mit AshFigur im Protokoll.
  ich_sicht      – Ich-Sicht an, nach Anwenden Kopf und Grooms unsichtbar, Körper sichtbar.
  datei          – SpeichereFigurDatei -> Ash/Saved/SaveGames/AshFigur.sav; LadeFigurDatei liefert dieselben Werte.
  name           – NamePruefen kürzt auf 16 Zeichen, entfernt Umbrüche; leer -> Spielername.
  respawn        – Figur-Datei mit Testwahl schreiben und anwenden; Tod -> neue Figur trägt die Datei (Abgleich schickt sie an den Server, 26.10.).
  koop           – zwei Fenster: Gast-Figur beim Host, Host-Figur beim Gast (siehe Plan Aufgabe 4 Schritt 5).
  koop_ohne_datei– Gast ohne Datei -> Standardfigur, AshFigurGesetzt false, keine Fehler.
  koop_spaet     – Host setzt Figur, Gast tritt danach bei -> Gast sieht die Host-Figur.
Aufruf: ue_remote.py "G:/Game/Tools/check_figur.py <Teil>" --project Ash --timeout 240   (Editor offen, kein Play; startet Play selbst)
  oder bash Tools/run_check.sh "Tools/check_figur.py <Teil>" ASH-FIGURCHECK
Letzte Zeile: ASH-FIGURCHECK PASSED <Teil> | FAILED <Teil> (n Fehler)"""
import csv
import os
import sys

import unreal

TAG = "ASH-FIGURCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "teile"
FELDER = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Sommersprossen", "Alter", "Schmutz",
          "Taetowierung2", "Taetowierung3", "Tattoofarbe", "Tattoofarbe2", "Tattoofarbe3"]   # 27.10.
TEILE = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8")))
FARBEN = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_farben.csv", encoding="utf-8")))
GROOMS_KOPF = {(g["kopf"], g["groom"]): g["asset"] for g in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8"))} if os.path.exists("G:/Game/Tools/ash_tables/ash_figur_grooms.csv") else {}
SAVE = "G:/Game/Ash/Saved/SaveGames/AshFigur.sav"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
st = {"t": 0.0, "i": 0, "errs": []}


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def pawn():
    return unreal.GameplayStatics.get_player_controller(world(), 0).get_controlled_pawn()


def figur(p=None):
    """Bauteil AC_AshFigur der Figur."""
    p = p or pawn()
    return next((c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("AC_AshFigur")), None)


def teil(name, p=None):
    p = p or pawn()
    return next((c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def wahl(**felder):
    """Wahl-Liste in Feldfolge, nicht genannte Felder leer."""
    return [unreal.Name(felder.get(f, "")) for f in FELDER]


def zeile(row):
    return next((r for r in TEILE if r["row"] == row), None) or next((r for r in FARBEN if r["row"] == row), None)


def name_of(path):
    return path.split("/")[-1].split(".")[0] if path else None


def setze(w):
    def f():
        ac = figur()
        if ac is None:
            err("AC_AshFigur fehlt an der Figur"); return
        ac.call_method("SetzeFigurLokal", (w, "Prüfling"))
    return f


def nicht_gebaut(was):
    def f():
        err(f"{was}: noch nicht gebaut (Plan Aufgabe offen)")
    return f


# ---- Teile ---------------------------------------------------------------------------------------------------------
K1_FACE = "SKM_MH_Ash_M_K1_FaceMesh"
GROOM_BIND = {"MH_Hair": "Std_Hair_S_BrushCut_K1", "MH_Beard": "Std_Beard_S_Curly_K1", "MH_Eyebrows": "Std_Eyebrows_M_FlatThick_K1",
              "MH_Eyelashes": "Std_Eyelashes_S_Sparse_K1", "MH_Mustache": "Std_Mustache_M_Curly_K1"}


def standard():
    """Grundfigur kahl gebacken (25.10. abends): Gesicht = K1 ohne gebackene Frisur, alle Grooms an das K1-Gesicht gebunden, Bruche an."""
    p = pawn()
    face = teil("MH_Face", p)
    m = face.get_editor_property("skeletal_mesh_asset") if face else None
    if not m or m.get_name() != K1_FACE:
        err(f"MH_Face trägt {m.get_name() if m else None}, erwartet {K1_FACE}")
    for name, bind in GROOM_BIND.items():
        g = teil(name, p)
        b = g.get_editor_property("binding_asset") if g else None
        ga = g.get_editor_property("groom_asset") if g else None
        if not g or not ga:
            err(f"{name}: kein Groom")
        elif not b or b.get_name() != bind:
            err(f"{name}: Bindung {b.get_name() if b else None}, erwartet {bind}")
        elif b.get_editor_property("target_skeletal_mesh") is not m:
            err(f"{name}: Bindung zielt nicht auf {K1_FACE}")
    outfit = teil("MH_Outfit", p)
    om = outfit.get_editor_property("skeletal_mesh_asset") if outfit else None
    if not om or "Bruche" not in om.get_name():
        err(f"MH_Outfit trägt {om.get_name() if om else None}, erwartet Bruche")


if PART == "standard":
    STEPS = [(8.0, standard), (8.5, None)]
elif PART == "teile":
    # Aufgabe 3: SetzeFigurLokal mit Testwahl -> Kopf, Grooms (angepasste Kopie je Kopf), Bindung, Farben; Haar_Keins -> Groom leer
    TESTWAHL = dict(Kopf="Kopf_K1", Hautton="Haut_Dunkel", Haar="Haar_BuzzCut", Haarfarbe="Haarfarbe_Rot", Bart="Bart_Kurz",
                    Bartfarbe="Haarfarbe_Schwarz", Brauen="Brauen_Dense", Augenfarbe="Augen_Blau",
                    Narbe="Narbe_Braue", Taetowierung="Taetowierung_Krieger", Sommersprossen="Sommersprossen_Stark", Alter="Alter_Jung", Schmutz="Schmutz_Stark",
                    Taetowierung2="Taetowierung_BrustRabe", Taetowierung3="Taetowierung_Waid",
                    Tattoofarbe="Tattoo_Schwarz", Tattoofarbe2="Tattoo_Roetel", Tattoofarbe3="Tattoo_Waid")
    ROT_P1 = float(zeile("Haarfarbe_Rot")["p1"]); BLAU_HUE = float(zeile("Augen_Blau")["p1"])   # Sollwerte aus der Farbtabelle (26.10.: hairMelanin, eigene Augen-Instanz)

    def param_skalar(comp, slot_name, param):
        idx = comp.get_material_index(slot_name)
        m = comp.get_material(idx)
        return m.get_scalar_parameter_value(param) if isinstance(m, unreal.MaterialInstanceDynamic) else None

    def pruefe_teile():
        p = pawn(); ac = figur(p)
        face = teil("MH_Face", p); m = face.get_editor_property("skeletal_mesh_asset") if face else None
        if not m or m.get_name() != K1_FACE:
            err(f"Kopf: {m.get_name() if m else None}, erwartet {K1_FACE}")
        for comp, zeile_name in (("MH_Hair", "Haar_BuzzCut"), ("MH_Beard", "Bart_Kurz"), ("MH_Eyebrows", "Brauen_Dense")):
            g = teil(comp, p); ga = g.get_editor_property("groom_asset") if g else None; b = g.get_editor_property("binding_asset") if g else None
            z = zeile(zeile_name); erwartet = name_of(GROOMS_KOPF.get(("Kopf_K1", zeile_name), z["asset"] if z else ""))   # angepasste Kopie je Kopf, sonst Plugin-Groom
            if not ga or ga.get_name() != erwartet:
                err(f"{comp}: Groom {ga.get_name() if ga else None}, erwartet {erwartet}")
            if not b or b.get_editor_property("target_skeletal_mesh") is not m or b.get_editor_property("groom") is not ga:
                err(f"{comp}: Bindung {b.get_name() if b else None} passt nicht zu Kopf und Groom")
        # Haut: Körper-MID AshSkinTint ≠ weiß; Haar: Melanin der Haarfarbe Rot (0,45); Augen: Hue Blau (0,60)
        body = p.get_editor_property("mesh"); bm = body.get_material(0)
        try:
            tint = bm.get_vector_parameter_value("Basecolor Global Multiply Post-Bake")
            if abs(tint.r - 1.0) < 0.01 and abs(tint.g - 1.0) < 0.01 and abs(tint.b - 1.0) < 0.01:
                err("Körper: Hautton-Multiplikator noch weiß (Hautton nicht angewendet)")
        except Exception as e:
            err(f"Körper: AshSkinTint nicht lesbar ({e})")
        hair = teil("MH_Hair", p)
        mel = hair.get_material(0).get_scalar_parameter_value("hairMelanin") if hair and isinstance(hair.get_material(0), unreal.MaterialInstanceDynamic) else None
        if mel is None or abs(mel - ROT_P1) > 0.02:
            err(f"Haarfarbe: hairMelanin {mel}, erwartet {ROT_P1} (Rot)")
        hue = param_skalar(face, "eyeLeft_shader_shader", "Iris Primary Color Hue")
        if hue is None or abs(hue - BLAU_HUE) > 0.02:
            err(f"Augenfarbe: Hue {hue}, erwartet {BLAU_HUE} (Blau)")
        em = face.get_material(face.get_material_index("eyeLeft_shader_shader"))
        if not isinstance(em, unreal.MaterialInstanceDynamic) or "MI_AshEye_L" not in em.get_name():
            err(f"Augen: Material {em.get_name() if em else None}, erwartet Instanz von MI_AshEye_L")
        # Teil 2: Kopf-Instanz und Auflagen am Haut-Platz (dynamische Instanz), Schmutz auch am Körper
        hm = face.get_material(face.get_material_index("head_LOD1_shader_shader"))
        if not isinstance(hm, unreal.MaterialInstanceDynamic) or "MI_AshFace_K1" not in hm.get_name():
            err(f"Haut: Material {hm.get_name() if hm else None}, erwartet Instanz von MI_AshFace_K1")
        else:
            for pn, soll in (("AshScarStrength", float(zeile("Narbe_Braue")["staerke"])), ("AshTattooStrength", float(zeile("Taetowierung_Krieger")["staerke"])),
                             ("AshFrecklesStrength", float(zeile("Sommersprossen_Stark")["staerke"])), ("AshDirtStrength", float(zeile("Schmutz_Stark")["staerke"])), ("AshAge", 0.0)):
                v = hm.get_scalar_parameter_value(pn)
                if abs(v - soll) > 0.02:
                    err(f"Auflage {pn} = {v}, erwartet {soll}")
            for pn, row in (("AshScar", "Narbe_Braue"), ("AshTattoo", "Taetowierung_Krieger"), ("AshFreckles", "Sommersprossen_Stark"), ("AshDirt", "Schmutz_Stark")):
                t = hm.get_texture_parameter_value(pn)
                if not t or t.get_name() != name_of(zeile(row)["asset"]):
                    err(f"Auflage {pn}: Maske {t.get_name() if t else None}, erwartet {name_of(zeile(row)['asset'])}")
        if not isinstance(bm, unreal.MaterialInstanceDynamic) or abs(bm.get_scalar_parameter_value("AshDirtStrength") - float(zeile("Schmutz_Stark")["staerke"])) > 0.02:
            err("Körper: AshDirtStrength nicht gesetzt")
        # Arm-Tätowierung (27.10.): Krieger trägt die Körpermaske aus der Spalte material
        bt = bm.get_texture_parameter_value("AshTattoo") if isinstance(bm, unreal.MaterialInstanceDynamic) else None
        if not bt or bt.get_name() != name_of(zeile("Taetowierung_Krieger")["material"]) or abs(bm.get_scalar_parameter_value("AshTattooStrength") - 1.0) > 0.02:
            err(f"Körper: Arm-Tätowierung fehlt (Maske {bt.get_name() if bt else None})")
        # 27.10.: Tattoo 2 (Brust-Rabe, Körper, Rötel), Tattoo 3 (Waidstreifen, Gesicht, Waidblau), Tattoo 1 in Schwarz
        farb = {r["row"]: r["hex"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_farben.csv", encoding="utf-8"))}
        def lin(h):
            h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
            return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        for mat, n, row, maske_spalte, farbe in ((bm, "2", "Taetowierung_BrustRabe", "material", "Tattoo_Roetel"),
                                                (hm, "3", "Taetowierung_Waid", "asset", "Tattoo_Waid"),
                                                (hm, "", "Taetowierung_Krieger", "asset", "Tattoo_Schwarz")):
            if not isinstance(mat, unreal.MaterialInstanceDynamic):
                err(f"Tattoo {n or 1}: keine dynamische Instanz"); continue
            t = mat.get_texture_parameter_value(f"AshTattoo{n}")
            if not t or t.get_name() != name_of(zeile(row)[maske_spalte]) or abs(mat.get_scalar_parameter_value(f"AshTattooStrength{n}") - 1.0) > 0.02:
                err(f"Tattoo {n or 1}: Maske {t.get_name() if t else None} / Stärke {mat.get_scalar_parameter_value(f'AshTattooStrength{n}')}, erwartet {row}")
            c = mat.get_vector_parameter_value(f"AshTattooColor{n}")
            if sum(abs(a - b) for a, b in zip((c.r, c.g, c.b), lin(farb[farbe]))) > 0.02:
                err(f"Tattoo {n or 1}: Farbe {c.r:.3f},{c.g:.3f},{c.b:.3f}, erwartet {farbe}")

    def pruefe_kahl():
        g = teil("MH_Hair", pawn())
        if g and g.get_editor_property("groom_asset") is not None:
            err("Haar_Keins: MH_Hair trägt noch ein Groom")

    STEPS = [(6.0, setze(wahl(**TESTWAHL))), (7.5, pruefe_teile),
             (8.0, setze(wahl(**dict(TESTWAHL, Haar="Haar_Keins")))), (9.0, pruefe_kahl), (9.5, None)]
elif PART == "unbekannt":
    # Zeilennamen, die es nicht (mehr) gibt -> Bauteile bleiben wie im Blueprint (Standardfigur), keine Fehlerzeile mit AshFigur im Protokoll
    def setze_unbekannt():
        figur().call_method("SetzeFigurLokal", (wahl(Kopf="Kopf_Gibtsnicht", Haar="Haar_Weg", Hautton="Haut_Nirgends", Bart="Bart_Fremd", Augenfarbe="Augen_X"), "Prüfling"))

    def pruefe_unbekannt():
        p = pawn()
        m = teil("MH_Face", p).get_editor_property("skeletal_mesh_asset")
        if not m or m.get_name() != K1_FACE:
            err(f"unbekannter Kopf: MH_Face trägt {m.get_name() if m else None}, erwartet Standard {K1_FACE}")
        g = teil("MH_Hair", p); ga = g.get_editor_property("groom_asset") if g else None
        if not ga or ga.get_name() != "GroomAsset_0":
            err(f"unbekanntes Haar: MH_Hair trägt {ga.get_name() if ga else None}, erwartet Standard GroomAsset_0")
        log = open("G:/Game/Ash/Saved/Logs/" + os.path.basename(sorted(__import__('glob').glob("G:/Game/Ash/Saved/Logs/Ash*.log"), key=os.path.getmtime)[-1]), encoding="utf-8", errors="ignore").read()[-200000:]
        schlecht = [z for z in log.splitlines() if "AshFigur" in z and ("Error" in z or "Accessed None" in z)]
        if schlecht:
            err(f"Fehlerzeilen mit AshFigur im Protokoll: {schlecht[-1][:160]}")

    STEPS = [(6.0, setze_unbekannt), (7.5, pruefe_unbekannt), (8.0, None)]
elif PART == "ich_sicht":
    # Ich-Sicht an -> neuer Kopf und Grooms ausgeblendet, Körper sichtbar (Taste V = AshCameraMode.SetFirstPerson wie check_first_person.py)
    def fp(an):
        def f():
            cm = next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshCameraMode")
            cm.call_method("SetFirstPerson", (an, False))
        return f

    def pruefe_fp():
        p = pawn()
        # Ich-Sicht = Owner No See auf Bauteilen mit Tag AshHideInFirstPerson (Tools/add_first_person.mjs), nicht Sichtbarkeit
        for n in ("MH_Face", "MH_Hair", "MH_Beard", "MH_Eyebrows"):
            c = teil(n, p)
            if not c or not c.component_has_tag("AshHideInFirstPerson"):
                err(f"Ich-Sicht: {n} ohne Tag AshHideInFirstPerson")
            elif not c.get_editor_property("owner_no_see"):
                err(f"Ich-Sicht: {n} für den eigenen Blick nicht ausgeblendet")
        if p.get_editor_property("mesh").get_editor_property("owner_no_see"):
            err("Ich-Sicht: Körper ausgeblendet")

    STEPS = [(6.0, setze(wahl(Kopf="Kopf_K1", Haar="Haar_Messy", Bart="Bart_Voll", Brauen="Brauen_Dense"))), (7.0, fp(True)), (8.5, pruefe_fp), (9.0, fp(False)), (9.5, None)]
elif PART == "datei":
    # Figur-Datei: SpeichereFigurDatei -> Ash/Saved/SaveGames/AshFigur.sav; LadeFigurDatei liefert dieselben Werte; Kodieren/Dekodieren Hin- und Rückweg
    TESTW = wahl(Kopf="Kopf_K1", Hautton="Haut_Braun", Haar="Haar_Lang", Haarfarbe="Haarfarbe_Rot", Bart="Bart_Kinn", Bartfarbe="Haarfarbe_Grau", Brauen="Brauen_Shaded", Augenfarbe="Augen_Gruen")

    def speichern():
        if os.path.exists(SAVE):
            os.remove(SAVE)
        figur().call_method("SpeichereFigurDatei", (TESTW, "Prüfling"))

    def laden():
        if not os.path.exists(SAVE):
            err(f"Figur-Datei fehlt: {SAVE}")
        w, n, ok = figur().call_method("LadeFigurDatei")
        if not ok:
            err("LadeFigurDatei: Gefunden false")
        if [str(x) for x in w][:8] != [str(x) for x in TESTW][:8] or n != "Prüfling":
            err(f"LadeFigurDatei: {[str(x) for x in w][:8]} / {n!r} statt Testwahl / 'Prüfling'")
        r = figur().call_method("Kodieren", (TESTW,))
        print(f"{TAG} Kodieren liefert {len(r) if hasattr(r, '__len__') else '?'} Werte: {r}")
        h, hc, pc, sc = tuple(r)[-4:]   # call_method gibt bei Listen-Eingabe auch die Eingabe zurück
        figur().call_method("Dekodieren", (h, hc, pc, sc))
        w2 = [str(x) for x in figur().get_editor_property("Wahl")][:8]
        if w2 != [str(x) for x in TESTW][:8]:
            err(f"Kodieren/Dekodieren: {w2} statt {[str(x) for x in TESTW][:8]} (Zahlen {h},{hc},{pc},{sc})")

    STEPS = [(6.0, speichern), (7.0, laden), (8.0, None)]
elif PART == "respawn":
    # Seit Aufgabe 0 (26.10.) ist die Figur-Datei die Wahrheit: der Abgleich jeder neuen Figur schickt sie einmal an den Server
    # (ServerSetzeFigur, 13 Felder + Name). Prüfung: Testwahl als Figur-Datei schreiben und anwenden, Tod -> neue Figur trägt die Datei.
    # Die vier ESRPG-Zahlen sind nur noch Rückfall ohne Datei. Die echte Figur-Datei wird gesichert und am Ende zurückgelegt.
    import shutil
    TESTW = wahl(Kopf="Kopf_K1", Hautton="Haut_Dunkel", Haar="Haar_Messy", Haarfarbe="Haarfarbe_Rot", Bart="Bart_Voll", Bartfarbe="Haarfarbe_Schwarz", Brauen="Brauen_Dense", Augenfarbe="Augen_Blau")
    SICHER = SAVE + ".respawn_sicherung"

    def datei_setzen():
        if os.path.exists(SAVE):
            shutil.copyfile(SAVE, SICHER)
        figur().call_method("SpeichereFigurDatei", (TESTW, "Prüfling"))
        figur().call_method("SetzeFigurLokal", (TESTW, "Prüfling"))
        print(f"{TAG} Figur-Datei mit Testwahl geschrieben und angewendet")

    def datei_zurueck():
        if os.path.exists(SICHER):
            shutil.copyfile(SICHER, SAVE); os.remove(SICHER)
            print(f"{TAG} Figur-Datei zurückgelegt")

    def pruefe_figur(label):
        def f():
            p = pawn()
            g = teil("MH_Hair", p); ga = g.get_editor_property("groom_asset") if g else None
            if not ga or "Messy" not in ga.get_name():
                err(f"{label}: Haar {ga.get_name() if ga else None}, erwartet Messy")
            b = teil("MH_Beard", p); ba = b.get_editor_property("groom_asset") if b else None
            if not ba or "Beard_L_Full" not in ba.get_name():
                err(f"{label}: Bart {ba.get_name() if ba else None}, erwartet Beard_L_Full")
            fn = str(figur(p).get_editor_property("FigurName"))
            if fn != "Prüfling":
                err(f"{label}: FigurName {fn!r} statt 'Prüfling'")
        return f

    def toeten():
        st["tot"] = pawn()
        pawn().call_method("ChangeHealth", (-100000.0, False, None))

    def neue_figur():
        if pawn() is st.get("tot"):
            err("nach dem Tod keine neue Figur")

    STEPS = [(6.0, datei_setzen), (8.0, pruefe_figur("nach Setzen")), (8.5, toeten), (24.0, neue_figur), (25.0, pruefe_figur("nach Wiedererscheinen")), (25.2, datei_zurueck), (25.5, None)]   # Todesbildschirm weckt nach 13 s selbst (check_tod_grab)
elif PART == "name":
    STEPS = [(6.0, nicht_gebaut("name")), (6.5, None)]
elif PART == "respawn":
    STEPS = [(6.0, nicht_gebaut("respawn")), (6.5, None)]
elif PART in ("koop", "koop_ohne_datei", "koop_spaet"):
    STEPS = [(6.0, nicht_gebaut(PART)), (6.5, None)]
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {PART}")


def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0:
        return
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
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


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet {PART}")
