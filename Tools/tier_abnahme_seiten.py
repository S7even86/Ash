# Abnahme-Handtests je Tiergruppe (S7even 30.10.): baut docs/tests/seiten/tier-abnahme-<gruppe>.html und docs/tests/2026-10-30-tier-abnahme-<gruppe>-handtest.md.
# Daten: Saved/tierpakete_pruefung.json, tierpakete_clips.json, Bilder von Tools/tierpakete_bilder.py. Aufruf: python Tools/tier_abnahme_seiten.py
import base64
import io
import json

from PIL import Image

S = "G:/AshLager/AshLager/Saved/"
mod = {m["nr"]: m for m in json.load(open(S + "tierpakete_pruefung.json", encoding="utf-8"))["modelle"]}
clips = json.load(open(S + "tierpakete_clips.json", encoding="utf-8"))
FOREST, FARM, ROG, APU, AVP = "Forest Animals", "Farm Animals", "ROG Creatures", "Animal Pack Ultra", "Animal Variety"
LIZ = {FOREST: "offen", FARM: "offen", ROG: "offen", APU: "nicht in deiner Bibliothek", AVP: "in deiner Fab-Bibliothek", "Critters": "offen"}
ORD = {FOREST: "ForestAnimalsPack", FARM: "FarmAnimalsPack", ROG: "ROG_Creatures", APU: "Animal_pack_ultra", AVP: "AnimalVarietyPack"}
# T, Name, Paket, Skelett, Rolle, Plan und Hinweise, Erwartet
GRUPPEN = {
    "wild": ("Abnahme Wild und Gegner", "Wild und Gegner", [
        (7, "Wolf", FOREST, "SK_Wolf_Skeleton", "Normaler Gegner", "3 feste Felle: normal, dunkel, arktisch. Zusätzlich Farbton und Größe je Tier geplant. Gleiches Modell wie im Animal Variety Pack, also wie der Wolf in Ash. Springen und Schwimmen fehlen.", "Taugt als normaler Wolf im Rudel."),
        (33, "Alphawolf grau", ROG, "SKEL_Wolf", "Mini-Boss oder Quest-Gegner", "Farbregler für Fellansatz, Fellspitzen und Körper, blaue oder gelbe Augen. Größer als der normale Wolf geplant.", "Wirkt deutlich gefährlicher als der normale Wolf."),
        (34, "Alphawolf weiß", ROG, "SKEL_Wolf", "Variante des Alphawolfs", "Gleiches Modell und gleiche Animationen wie der graue, anderes Fell.", "Taugt als besondere Variante."),
        (1, "Bär", FOREST, "SK_Bear_Skeleton", "Starker Gegner", "1 Fell ohne Regler, Farbton und Größe wären selbst zu bauen. Der Bär kann auf zwei Beinen und auf vier angreifen. Springen und Schwimmen fehlen.", "Wirkt schwer und gefährlich."),
        (2, "Wildschwein", FOREST, "SK_Boar_Skeleton", "Gegner und Jagdtier", "1 Fell ohne Regler. 4 Morph-Ziele vorhanden, noch nicht angesehen.", "Wirkt wie ein Wildschwein und passt in den Wald."),
        (4, "Hirsch", FOREST, "SK_DeerStag_Skeleton", "Jagdtier, wehrt sich mit dem Geweih", "1 Fell ohne Regler. Echtes Paar mit der Hirschkuh.", "Passt als Jagdtier."),
        (3, "Hirschkuh", FOREST, "SK_DeerDoe_Skeleton", "Jagdtier", "1 Fell ohne Regler, kein Angriff.", "Passt als Jagdtier."),
        (6, "Hase", FOREST, "Rabbit_Skeleton", "Kleines Jagdtier", "1 Fell ohne Regler, keine Treffer-Reaktion.", "Passt als kleines Jagdtier."),
        (5, "Fuchs", FOREST, "SK_Fox_Skeleton", "Optional: Fell und Wildleben", "1 Fell ohne Regler. Noch nicht entschieden, ob er in den Slice kommt.", "Lohnt sich als zusätzliches Tier."),
    ]),
    "nutz": ("Abnahme Nutztiere", "Nutztiere", [
        (42, "Huhn (Henne)", FARM, "SK_Chicken_Skeleton", "Zucht, Eier, Federn", "3 Gefieder-Farben. Küken = verkleinert. Hahn müsste gebaut werden (größer, anderer Farbton). Eigener Fress-Clip fehlt.", "Passt als Henne; Grundlage für Hahn und Küken."),
        (45, "Schwein", FARM, "SK_Pig_Skeleton", "Zucht, Fleisch", "Sauber oder dreckig, 7 Morph-Ziele noch nicht angesehen. Ferkel = verkleinert. Eber: größer, Hauer in Blender oder das Forest-Wildschwein.", "Passt als Sau; Grundlage für Ferkel."),
        (43, "Kuh", FARM, "SK_Cow_Skeleton", "Zucht, Milch, Leder", "3 Farben. Kalb = verkleinert.", "Passt als Kuh; Grundlage für das Kalb."),
        (80, "Stier (Vorschlag)", APU, "Cattle_Rig_Skeleton", "Männchen zur Kuh", "Eigenes Modell mit Hörnern, spart Arbeit in Blender. Nur 6 Clips, die Kuh hat 27. Eigenes Skelett, keine gemeinsamen Animationen mit der Kuh.", "Passt als Stier neben der Kuh."),
        (46, "Schaf", FARM, "SK_Sheep_Skeleton", "Zucht, Wolle, Fleisch", "1 Fell. Lamm = verkleinert. Widder: größer, das Modell hat bereits Hörner.", "Passt als Schaf; Grundlage für Lamm und Widder."),
        (44, "Ziege", FARM, "SK_Goat_Skeleton", "Zucht, Milch", "1 Fell. Zicklein = verkleinert.", "Passt als Ziege; Grundlage für das Zicklein."),
        (87, "Ziegenbock", APU, "Ibex_Rig_Skeleton", "Männchen zur Ziege (deine Wahl)", "Eigentlich ein Steinbock. Nur 5 Clips, kein Angriff, kein Liegen, die Ziege hat 27. Eigenes Skelett.", "Passt als Bock neben der Ziege."),
    ]),
    "voegel": ("Abnahme Vögel", "Vögel", [
        (42, "Huhn", FARM, "SK_Chicken_Skeleton", "Federn aus der Zucht", "Auch auf der Seite Nutztiere. Fasan oder Rebhuhn als umgefärbte Wildvögel denkbar, noch nicht im Bild geprüft.", "Reicht als sichere Federquelle."),
        (36, "Krähe", AVP, "SK_Crow_Skeleton", "Wilder Vogel zum Jagen", "Rabe und Elster als Umfärbung denkbar, noch nicht im Bild geprüft. Einziges Tier aus diesem Paket.", "Passt als jagbarer Vogel."),
        (111, "Gans", APU, "swan_goose_rig_exp_Skeleton", "Hof oder wild", "Wildgans und Ente als Umfärbung und Größe denkbar. Kann nicht fliegen, keine Treffer-Reaktion.", "Passt als Hof- oder Wildvogel."),
        (98, "Steinadler", APU, "golden_eagle_exp17_Skeleton", "Seltene, bessere Federn", "Bussard und Falke als Umfärbung denkbar. Kann fliegen, aber nicht sitzen oder fressen. Das Bild zeigt ihn in Flughaltung am Boden.", "Passt als seltener Vogel."),
        (114, "Krähen-Schwarm", "Critters", None, "Stimmung über Ruinen und Gräbern", "9 Modelle, Bewegung im Material, sehr sparsam. Nicht jagbar, keine Federn. Das Bild zeigt sie am Boden, den Flug habe ich nicht gesehen.", "Demo-Karte unter Vendor/Critters/VOL2_Birds/Maps: Der Flug überzeugt."),
        (123, "Möwen-Schwarm", "Critters", None, "Stimmung an Ufer und Küste", "Etwa 12 Modelle, Bewegung im Material. Das Bild zeigt sie am Boden.", "Demo-Karte: Der Flug überzeugt."),
    ]),
    "fische": ("Abnahme Fische", "Fische", [
        (104, "Barsch", APU, "perch_fish_rig_exp_Skeleton", "Fang und Essen, gibt es schon im Spiel", "Nur Schwimmen und schnell Schwimmen.", "Passt als Barsch."),
        (109, "Lachs, auch als Forelle gedacht", APU, "salmon_rig_exp_Skeleton", "Fang und Essen", "Das Paket hat keine Forelle, die es als Essen schon gibt. Vorschlag: Lachs umfärben. Alternative wäre die echte Forelle aus Small Animal (T57), ein Paket mehr.", "Taugt als Lachs und umgefärbt als Forelle."),
        (105, "Hecht", APU, "pike_rig_exp_Skeleton", "Fang und Essen", "Nur Schwimmen und schnell Schwimmen.", "Passt als Hecht."),
        (107, "Rotauge", APU, "red_eye_fish_rig_exp_Skeleton", "Fang und Essen", "Nur Schwimmen und schnell Schwimmen. Sehr klein.", "Passt als kleiner Fisch."),
    ]),
}


def bild(t):
    im = Image.open(f"{S}Screenshots/WindowsEditor/tier_T{t}.png").convert("RGB").crop((190, 90, 810, 650)).resize((520, 470))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=74)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


vorlage = open("G:/Game/Tools/tier_abnahme_vorlage.html", encoding="utf-8").read()
for gid, (titel, kurz, tiere) in GRUPPEN.items():
    daten, md = [], [f"# Handtest: {titel}", "", "Karte im Lager: `/Game/Sichtung/L_Sichtung_18_Tiere`. Seite: `tests/seiten/tier-abnahme-" + gid + ".html`. Urteile: passt / falsch / später.", ""]
    for i, (t, name, paket, sk, rolle, plan, erwartet) in enumerate(tiere, 1):
        m = mod[str(t)]
        h = clips[ORD[paket]][sk] if sk else {}
        daten.append({"t": t, "name": name, "paket": paket, "liz": LIZ[paket], "rolle": rolle, "plan": plan, "erwartet": erwartet, "ecken": m.get("ecken"), "lods": m.get("lods"), "tex": m.get("textur_max"), "clips": h, "bild": bild(t)})
        md.append(f"{i}. **{name} (T{t}).** **Ort:** Lager, Karte `L_Sichtung_18_Tiere`, Actor `Karte_T{t:04d}`. **So geht's:** Actor im Outliner wählen, mit F heranfahren, Clips im Animations-Fenster des Modells abspielen. **Erwartet:** {erwartet}")
    html = vorlage.replace("<title>Abnahme</title>", f"<title>{titel}</title>").replace("/*TITEL*/", titel).replace("/*DATEN*/[]", json.dumps(daten, ensure_ascii=False, separators=(",", ":")))
    open(f"G:/Game/docs/tests/seiten/tier-abnahme-{gid}.html", "w", encoding="utf-8").write(html)
    open(f"G:/Game/docs/tests/2026-10-30-tier-abnahme-{gid}-handtest.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(gid, len(html) // 1024, "KB")
