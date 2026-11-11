# Abnahme-Handtests je Tiergruppe (S7even 30.10.: Alternativen direkt daneben zeigen, „es soll kein Tier fehlen“):
# baut docs/tests/seiten/tier-abnahme-<gruppe>.html und docs/tests/2026-10-30-tier-abnahme-<gruppe>-handtest.md. Prüft, dass jede Nummer der Karte vorkommt oder begründet fehlt.
# „--nummern“ schreibt fehlende Bilder nach Saved/tier_abnahme_nummern.json für Tools/tierpakete_bilder.py. Aufruf sonst ohne Argument.
import base64
import io
import json
import os
import sys

from PIL import Image

S = "G:/AshLager/AshLager/Saved/"
BILD = S + "Screenshots/WindowsEditor/tier_T%d.png"
mod = {int(m["nr"]): m for m in json.load(open(S + "tierpakete_pruefung.json", encoding="utf-8"))["modelle"]}
tiere_idx = json.load(open(S + "sichtung_tiere.json", encoding="utf-8"))["tiere"]
clips = json.load(open(S + "tierpakete_clips.json", encoding="utf-8"))
ORD = {"Forest Animals Pack": "ForestAnimalsPack", "AnimX Forest Animals": "AnimX", "Animalia Gray Wolf jung": "Animalia", "ROG Creatures Wolf": "ROG_Creatures", "Animal Variety Pack": "AnimalVarietyPack",
       "Farm Animals Pack": "FarmAnimalsPack", "Small Animal Behavior Set": "SmallAnimalBehaviorSet", "Animal Behavior Kit Pro": "AnimalBehaviorKit", "Quadruped Fantasy Creatures": "QuadrapedCreatures",
       "Ripper Dog": "RipperDog", "Animal Pack Ultra": "Animal_pack_ultra", "Fishing System": "FishingSystem"}
LIZ = {"Animal Variety Pack": "in deiner Fab-Bibliothek", "African Animals Pack": "in deiner Fab-Bibliothek", "Quadruped Fantasy Creatures": "in deiner Fab-Bibliothek", "Animal Pack Ultra": "nicht in deiner Bibliothek",
       "Ripper Dog": "nicht in deiner Bibliothek", "Animal Behavior Kit Pro": "offen, UnrealAll-Link"}
# Gleiche Modelle oder Hilfsteile: bewusst nicht einzeln gezeigt
WEG = {**{n: "Hilfsmodell Animalia" for n in range(27, 33)}, **{n: "Zubehör Zentaur" for n in range(70, 76)}, 37: "gleich T3", 38: "gleich T4", 39: "gleich T5", 40: "gleich T45", 41: "gleich T7",
       65: "gleich T61", 66: "gleich T62", 67: "gleich T60", 93: "gleich T94", **{n: "Variante Krähe" for n in range(115, 123)}, **{n: "Variante Möwe" for n in range(124, 134)}}
# Punkt: Name, Rolle, Plan, Erwartet, Nummern, erste Nummer ist Empfehlung (True) oder gleichrangig (False)
P = lambda n, r, pl, e, t, emp=True: (n, r, pl, e, t, emp)
GRUPPEN = {
    "wild": ("Abnahme Wild und Gegner", [
        P("Wolf", "Normaler Gegner", "Forest hat 3 feste Felle (normal, dunkel, arktisch) und gleicht dem Wolf in Ash. Farbton und Größe je Tier geplant.", "Ein Modell taugt als normaler Wolf im Rudel.", [7, 25, 24, 92, 26]),
        P("Alphawolf", "Mini-Boss oder Quest-Gegner (deine Wahl: ROG)", "ROG hat Farbregler für Fell und Körper sowie blaue oder gelbe Augen. Größer als der normale Wolf geplant.", "Wirkt deutlich gefährlicher als der normale Wolf.", [33, 34, 35]),
        P("Bär", "Starker Gegner", "Forest ist am leichtesten und hat die meisten Angriffe. AnimX hat mehr Arten und mehr Clips, aber sehr viele Ecken. Mit Fell: T8–T12, ohne Fell: T13–T17.", "Wirkt schwer und gefährlich.", [1, 14, 9, 8, 10, 13, 15, 11, 16, 12, 17, 79, 63]),
        P("Wildschwein", "Gegner und Jagdtier", "Forest hat 4 Morph-Ziele, noch nicht angesehen.", "Wirkt wie ein Wildschwein und passt in den Wald.", [2, 90]),
        P("Hirsch", "Jagdtier, wehrt sich mit dem Geweih", "Forest bildet ein Paar mit der Hirschkuh.", "Passt als Jagdtier.", [4, 19, 18, 83, 61]),
        P("Hirschkuh", "Jagdtier", "T60 hat keine Textur.", "Passt als Jagdtier.", [3, 84, 62, 60]),
        P("Hase", "Kleines Jagdtier", "Forest hat mehr Clips, Small Animal sah im Bild besser aus.", "Passt als kleines Jagdtier.", [6, 58, 91]),
        P("Fuchs", "Optional: Fell und Wildleben", "Noch nicht entschieden, ob er in den Slice kommt.", "Lohnt sich als zusätzliches Tier.", [5, 23, 21, 22, 20]),
        P("Hund", "Optional: Begleiter, Dorf", "Das Modell stammt aus dem Kit mit UnrealAll-Link. Der Schäferhund aus Fab ist noch nicht geladen.", "Taugt als Hund.", [59], False),
        P("Kleintiere und Kriechtiere", "Optional: Leben in der Welt, Keller, Gefahr", "Alle aus Animal Pack Ultra, je 1–7 Clips.", "Einzelne lohnen sich. Welche, in die Notiz schreiben.", [106, 89, 88, 85, 95, 96, 110, 97, 94, 103], False),
    ]),
    "nutz": ("Abnahme Nutztiere", [
        P("Huhn und Henne", "Zucht, Eier, Federn", "Küken = verkleinert. Hahn: größer, anderer Farbton. Farm hat 3 Gefieder-Farben.", "Passt als Henne; Grundlage für Hahn und Küken.", [42, 54, 81]),
        P("Schwein", "Zucht, Fleisch", "Farm: sauber oder dreckig, 7 Morph-Ziele noch nicht angesehen. Ferkel = verkleinert. Eber: größer oder das Wildschwein.", "Passt als Sau; Grundlage für Ferkel.", [45, 101]),
        P("Kuh", "Zucht, Milch, Leder", "3 Farben. Kalb = verkleinert.", "Passt als Kuh; Grundlage für das Kalb.", [43]),
        P("Stier", "Männchen zur Kuh (Vorschlag)", "Eigenes Modell mit Hörnern, nur 6 Clips. Eigenes Skelett, keine gemeinsamen Animationen mit der Kuh.", "Passt als Stier neben der Kuh.", [80]),
        P("Schaf", "Zucht, Wolle, Fleisch", "Lamm = verkleinert. Widder: größer, das Modell hat bereits Hörner.", "Passt als Schaf; Grundlage für Lamm und Widder.", [46]),
        P("Ziege", "Zucht, Milch", "Zicklein = verkleinert. T86 hat nur 7 Clips.", "Passt als Ziege; Grundlage für das Zicklein.", [44, 86]),
        P("Ziegenbock", "Männchen zur Ziege (deine Wahl: T87)", "T87 ist eigentlich ein Steinbock, 5 Clips, kein Angriff. Eigenes Skelett.", "Passt als Bock neben der Ziege.", [87]),
    ]),
    "voegel": ("Abnahme Vögel", [
        P("Federn aus der Zucht", "Sichere Federquelle", "Dieselben Hühner wie auf der Seite Nutztiere. Fasan und Rebhuhn als Umfärbung denkbar, noch nicht im Bild geprüft.", "Reicht als sichere Federquelle.", [42, 54, 81]),
        P("Krähe", "Wilder Vogel zum Jagen", "Rabe und Elster als Umfärbung denkbar, noch nicht im Bild geprüft. Der Schwarm (T114) ist nicht jagbar.", "Passt als jagbarer Vogel.", [36, 114]),
        P("Gans", "Hof oder wild", "Wildgans und Ente als Umfärbung und Größe denkbar. Kann nicht fliegen, keine Treffer-Reaktion.", "Passt als Hof- oder Wildvogel.", [111]),
        P("Steinadler", "Seltene, bessere Federn", "Bussard und Falke als Umfärbung denkbar. Kann fliegen, aber nicht sitzen oder fressen. Das Bild zeigt ihn in Flughaltung am Boden.", "Passt als seltener Vogel.", [98]),
        P("Möwe", "Stimmung an Ufer und Küste", "Etwa 12 Modelle (T123–T133), Bewegung im Material, nicht jagbar. Das Bild zeigt sie am Boden; zum Flug die Demo-Karte unter Vendor/Critters/VOL2_Birds/Maps öffnen.", "Der Flug überzeugt.", [123]),
    ]),
    "fische": ("Abnahme Fische", [
        P("Barsch", "Fang und Essen, gibt es schon im Spiel", "Nur Schwimmen und schnell Schwimmen.", "Passt als Barsch.", [104]),
        P("Forelle", "Fang und Essen, gibt es schon im Spiel", "Animal Pack Ultra hat keine Forelle. T109 und T108 wären umgefärbte Lachse. T57 ist echt, aber ein Paket mehr.", "Ein Modell taugt als Forelle.", [109, 57, 108]),
        P("Hecht", "Fang und Essen", "Nur Schwimmen und schnell Schwimmen.", "Passt als Hecht.", [105]),
        P("Vierter Fisch", "Fang und Essen (du wolltest 4 Stück)", "Rotauge als Vorschlag, die anderen stehen zur Wahl.", "Ein Fisch passt in die Gewässer.", [107, 102, 99, 55, 56, 112, 113]),
        P("Hai", "Optional: Gefahr im Meer", "Nur Schwimmen, schnell Schwimmen, Angriff.", "Lohnt sich als Gefahr.", [100], False),
    ]),
    "fantasy": ("Abnahme Fantasy und Afrika", [
        P("Fantasy-Gegner", "Optional: Monster, Bosse", "Barghest, Zentaur, Greif, Bergdrache aus Quadruped (Fab). Ripper Dog nicht in der Bibliothek. Riesenspinne aus dem Kit mit UnrealAll-Link.", "Einzelne passen in die Welt. Welche, in die Notiz schreiben.", [68, 69, 76, 77, 78, 64], False),
        P("Afrikanische Tiere", "Optional: nur falls ein solches Gebiet kommt", "Aus dem African Animals Pack (Fab), passt bisher nicht in die Welt.", "Einzelne lohnen sich. Welche, in die Notiz schreiben.", [50, 51, 53, 52, 48, 49, 47, 82], False),
    ]),
}
alle = sorted(n for _, (_, pts) in GRUPPEN.items() for p in pts for n in p[4])
fehlt = [n for n in mod if n not in alle and n not in WEG]
assert not fehlt, f"Tiere fehlen auf den Seiten: {fehlt}"
if "--nummern" in sys.argv:
    json.dump(sorted({n for n in alle if not os.path.exists(BILD % n)}), open(S + "tier_abnahme_nummern.json", "w"))
    sys.exit()


def skelett(m):
    o = ORD.get(m["paket"])
    if not o:
        return {}
    s = clips.get(o, {})
    n = m["modell"].lower()
    for k in s:
        if k.lower().replace("_skeleton", "") == n:
            return s[k]
    for wort in ["bear", "wolf", "fennec", "fox", "deer", "dog", "spider", "rabbit", "chicken", "barghest", "griffon", "dragon", "centaur", "crow", "butterfly"]:
        if wort in n:
            ziel = "fox" if wort == "fennec" else wort
            for k in s:
                if ziel in k.lower():
                    return s[k]
    return {}


def bild(t):
    im = Image.open(BILD % t).convert("RGB").crop((190, 90, 810, 650)).resize((380, 343))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=68)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def anzahl(m):
    return next((x["animationen"] for x in tiere_idx if x["paket"] == m["paket"] and x["tier"] == m["tier"]), 0)


vorlage = open("G:/Game/Tools/tier_abnahme_vorlage.html", encoding="utf-8").read()
for gid, (titel, punkte) in GRUPPEN.items():
    daten, md = [], [f"# Handtest: {titel}", "", "Karte im Lager: `/Game/Sichtung/L_Sichtung_18_Tiere`. Seite: `tests/seiten/tier-abnahme-" + gid + ".html`. Je Punkt ein Modell wählen. Urteile: passt / falsch / später.", ""]
    for i, (name, rolle, plan, erw, nummern, emp) in enumerate(punkte, 1):
        karten = []
        for t in nummern:
            m = mod[t]
            karten.append({"t": t, "modell": m["modell"], "paket": m["paket"], "liz": LIZ.get(m["paket"], "offen"), "ecken": m.get("ecken"), "lods": m.get("lods"), "tex": m.get("textur_max"), "n": anzahl(m), "clips": skelett(m), "bild": bild(t)})
        daten.append({"id": gid + "_" + str(i), "name": name, "rolle": rolle, "plan": plan, "erwartet": erw, "emp": emp, "karten": karten})
        md.append(f"{i}. **{name}.** **Ort:** Lager, Karte `L_Sichtung_18_Tiere`, Nummern {', '.join('T' + str(n) for n in nummern)} (Actor `Karte_T0001` usw.). **So geht's:** Actor im Outliner wählen, mit F heranfahren, Clips im Animations-Fenster des Modells abspielen. **Erwartet:** {erw}")
    html = vorlage.replace("<title>Abnahme</title>", f"<title>{titel}</title>").replace("/*TITEL*/", titel).replace("/*DATEN*/[]", json.dumps(daten, ensure_ascii=False, separators=(",", ":")))
    open(f"G:/Game/docs/tests/seiten/tier-abnahme-{gid}.html", "w", encoding="utf-8").write(html)
    open(f"G:/Game/docs/tests/2026-10-30-tier-abnahme-{gid}-handtest.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    leer = [k["t"] for d in daten for k in d["karten"] if not k["clips"] and k["n"]]
    print(gid, len(html) // 1024, "KB, ohne Clip-Liste:", leer)
print("Abgedeckt", len(set(alle)), "weggelassen", len(WEG))
