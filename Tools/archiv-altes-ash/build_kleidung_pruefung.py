# Kleidung 28.10. (S7even: „schau dir mit dem, was du gelernt hast, nochmal die anderen Sachen an, was importiert ist und was noch hinzu kann“):
# Prüfseite „Kleidung Prüfung“ – Bestand im Spiel (Nahbilder je Set, Maskenprobe), Befunde mit Vorschlägen, MetaHuman-fertige Kandidaten aus dem Lager.
# Quellen: Play-Bilder Ash/Saved/KleidungSichtung/neu_2810/P_<Set>_<Ansicht>.png (Fotokamera, §59), Lager-Fotos AshLager/Saved/Screenshots/WindowsEditor.
# Urteile in den Sammlungen `urteil_bestand`, `urteil_aenderung`, `urteil_neu`. Ausgabe: docs/tests/seiten/kleidung-pruefung.html
import base64
import html
import io
import os

from PIL import Image

SPIEL = "G:/Game/Ash/Saved/KleidungSichtung/neu_2810/"
LAGER = "G:/AshLager/AshLager/Saved/Screenshots/WindowsEditor/"
ZIEL = "G:/Game/docs/tests/seiten/kleidung-pruefung.html"


def uri(pfad, breite, box=None, q=72):
    im = Image.open(pfad).convert("RGB")
    if box:
        w, h = im.size
        im = im.crop((int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])))
    im.thumbnail((breite, breite * 2))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def knoepfe(key, sammlung, etiketten):
    k = "".join(f'<button type="button" data-wert="{w}">{html.escape(t)}</button>' for w, t in zip(("gut", "geht", "nein"), etiketten))
    return f'<div class="urteil" data-key="{key}" data-sammlung="{sammlung}" role="group" aria-label="Urteil">{k}<input type="text" placeholder="Notiz" aria-label="Notiz"><span class="stand" aria-live="polite"></span></div>'


# Bestand: Set -> (Titel, [(Zeile, Name, Herkunft, Weg, Befund, Ampel)])
SETS = [
    ("A_Leinen", "Leinen", [
        ("Ash_Cloth_Linen_Body", "Leinenhemd mit Seil", "CGTrader Teil 650 (starr, nicht MetaHuman)", "umgebunden – richtig, passt sonst nicht", "passt, Seil in der Falte", "ok"),
        ("Ash_Cloth_Linen_Legs", "Leinenhose", "Teil 650", "umgebunden – richtig", "passt", "ok"),
        ("Ash_Cloth_Linen_Feet", "Schuhe", "Teil 650", "umgebunden – richtig", "passt", "ok"),
        ("Ash_Cloth_Linen_Head", "Leinenhaube", "ROG (eigenes Skelett)", "umgebunden – richtig", "passt (Ohren bedeckt)", "ok")]),
    ("B_Wolle", "Wolle", [
        ("Ash_Cloth_Wool_Body", "Wollwams", "ROG 052", "umgebunden, ROG-Material", "passt; Maske lässt vorn an der Brust ein Stück Haut stehen (unter dem Kragen) – Durchstechen möglich", "warn"),
        ("Ash_Cloth_Wool_Legs", "Wollhose", "ROG 081", "umgebunden, ROG-Material", "passt", "ok"),
        ("Ash_Cloth_Wool_Feet", "Wollstiefel", "Krieger-Paket 693 (Manny, nicht MetaHuman)", "umgebunden – richtig; aber Ersatzmaterial statt Original", "passt, Farbe geschätzt", "warn"),
        ("Ash_Cloth_Wool_Head", "Wollmütze", "Form der Leinenhaube", "eigene Instanz", "passt", "ok")]),
    ("C_Leder", "Leder", [
        ("Ash_Cloth_Leather_Body", "Lederwams", "Sketchfab Lederrüstung MetaHuman", "unverändert, nur zerlegt – richtig", "passt", "ok"),
        ("Ash_Cloth_Leather_Legs", "Lederhose (Kette + Schurz)", "dieselbe Rüstung", "unverändert – richtig", "passt; mit Leinenhemd schaut der Hemdsaum durch den Schurz (Bild unten)", "warn"),
        ("Ash_Cloth_Leather_Feet", "Lederstiefel", "dieselbe Rüstung", "unverändert – richtig", "passt", "ok"),
        ("Ash_Cloth_Leather_Hands", "Lederhandschuhe", "ROG 236", "umgebunden – richtig", "Maske nur über Abstand – Finger können durchstechen wie beim Schurken", "warn"),
        ("Ash_Cloth_Leather_Head", "Ledermütze", "ROG 6", "umgebunden – richtig", "passt", "ok")]),
    ("D_Lederschuhe", "Mischung: Leinenhemd, Lederhose, Lederschuhe", [
        ("Ash_Cloth_Leather_Shoes", "Lederschuhe", "Moore 623 – schon MetaHuman", "FALSCH: umgebunden + Ersatzmaterial (Farbe entsättigt)", "nach §59 neu: Original mit Moore-Material, Farbe über Instanz einstellbar", "fehler")]),
]
AENDERUNG = [
    ("a1", "Lederschuhe als Original", "Moore-Schuhe unverändert mit ihrem Material übernehmen (Farbe über die Farbmaske einstellbar), statt umgebunden mit Ersatzfarbe."),
    ("a2", "Lederhandschuhe: Maske über ganze Hände", "Wie beim Schurken: Hand und Finger immer ausblenden, damit nichts durchsticht."),
    ("a3", "Wollstiefel mit Originalmaterial", "Material des Krieger-Pakets nach Vendor holen statt Ersatzmaterial; die Form bleibt umgebunden (Paket passt nicht zu MetaHuman)."),
    ("a4", "Wollwams: Brust-Maske schließen", "Haut unter dem Kragen über die Brustknochen mit ausblenden."),
    ("a5", "Leinenhemd unter den Lederschurz", "Hemdsaum so legen, dass er unter dem Schurz der Lederhose bleibt (zur Leinenhose sitzt er dann etwas enger)."),
    ("a6", "Erste, entstellte Schurken-Fassung löschen", "SK_AshRogue_*_MH, MI_AshRogue_*, Texturen/Schurke – nirgends mehr benutzt."),
]
# Kandidaten: (Schlüssel, Titel, Gruppe, Bild (Lager), Text)
NEU = [
    ("n_kette", "Kettenkrieger (Moore)", "Mittlere Rüstung", "kombi_10", "Kettenhaube, Kettenhemd, Kettenhose, Kettenstiefel, Kettenhandschuhe – alles schon MetaHuman (_MH), Lager 585/601/619/624/609. Passt zu Bogen und Schwert."),
    ("n_paladin", "Paladin (Polyphoria)", "Schwere Rüstung", "kombi_14", "Helm, Plattenbrust, die Hose 335 (gefällt dir schon), Armschienen, Stiefel – Polyphoria wie der Schurke, Farben einstellbar. Lager 328/330/335/332/336."),
    ("n_platte", "Plattenritter (Moore)", "Schwere Rüstung (Alternative)", "kombi_12", "Barbute, Plattenbrust, Plattenbeine, Sabatons, Panzerhandschuhe – MetaHuman, auch schwarz und grün. Lager 586/604/622/627/612."),
    ("n_assassine", "Schurken-Zusätze", "Leichte Rüstung", "kl_262", "Assassinen-Kapuze 262, Kapuze mit Maske 263, Wams-Variante 268, kurze Stiefel 280 – gleiches Paket, schon in Vendor."),
    ("n_buerger", "Bürger (Moore)", "Alltag / Dorf", "kombi_03", "Jacke, Hose, Kleid in vier Farben, Hut (Bycocket) – MetaHuman, für Händler und Dorfleute oder als Wollstufe."),
    ("n_kultist", "Kultisten (Polyphoria)", "Gegner", "kombi_15", "Kapuzen, Roben, Masken – MetaHuman, für Gegner statt Spieler."),
]


def set_karte(sid, titel, teile):
    bilder = "".join(
        f'<figure><img src="{uri(SPIEL + f"P_{sid}_{a}.png", 520)}" alt="{html.escape(titel)} {t}" loading="lazy"><figcaption>{t}</figcaption></figure>'
        for a, t in (("vorn", "vorn"), ("seite", "Seite"), ("maske", "Maskenprobe: Kleidung aus"), ("kopf", "Kopf"), ("hand", "Hände"), ("fuss", "Füße")))
    zeilen = "".join(
        f'<tr class="a-{amp}"><td><b>{html.escape(n)}</b></td><td>{html.escape(her)}</td><td>{html.escape(weg)}</td><td>{html.escape(bef)}</td>'
        f'<td>{knoepfe(z, "urteil_bestand", ("Passt", "Ändern", "Raus"))}</td></tr>' for z, n, her, weg, bef, amp in teile)
    return (f'<section class="set" id="{sid}"><h2>{html.escape(titel)}</h2><div class="bilder">{bilder}</div>'
            f'<div class="tab"><table><thead><tr><th>Stück</th><th>Herkunft</th><th>Weg</th><th>Befund</th><th>Urteil</th></tr></thead><tbody>{zeilen}</tbody></table></div></section>')


teile_html = "".join(set_karte(*s) for s in SETS)
aend_html = "".join(f'<article class="karte"><h3>{html.escape(t)}</h3><p>{html.escape(x)}</p>{knoepfe(k, "urteil_aenderung", ("Ja, machen", "Später", "Nein"))}</article>' for k, t, x in AENDERUNG)
neu_html = "".join(
    f'<article class="karte neu"><figure><img src="{uri(LAGER + b + ".png", 360, (0.25, 0.0, 0.75, 1.0))}" alt="{html.escape(t)}" loading="lazy"></figure>'
    f'<div><p class="gruppe">{html.escape(g)}</p><h3>{html.escape(t)}</h3><p>{html.escape(x)}</p>{knoepfe(k, "urteil_neu", ("Bauen", "Später", "Nein"))}</div></article>'
    for k, t, g, b, x in NEU)

seite = f'''<title>Kleidung Prüfung</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Source+Sans+3:wght@400;600&display=swap">
<style>
:root {{ --bg:#f2efe8; --fg:#29231f; --mute:#6c6157; --karte:#fbf9f4; --rand:#d8cfc1; --akzent:#1f4e8c; --akzent-fg:#fff;
  --gut:#2f6b3a; --geht:#8a6a1c; --nein:#8c2f2f; --warn-bg:#f6ecd2; --fehler-bg:#f4dcd9;
  --display:"Cormorant Garamond", Georgia, serif; --text:"Source Sans 3", "Segoe UI", system-ui, sans-serif; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#1b1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#252220; --rand:#3d3632; --akzent:#6fa0dc; --akzent-fg:#0e1a2a;
  --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --warn-bg:#3a3222; --fehler-bg:#3d2523; color-scheme: dark }} }}
:root[data-theme="dark"] {{ --bg:#1b1917; --fg:#ece4d8; --mute:#a69a8c; --karte:#252220; --rand:#3d3632; --akzent:#6fa0dc; --akzent-fg:#0e1a2a;
  --gut:#7ccf8a; --geht:#e0b85a; --nein:#e07a7a; --warn-bg:#3a3222; --fehler-bg:#3d2523; color-scheme: dark }}
body {{ background: var(--bg); color: var(--fg); font-family: var(--text); font-size: 15px; line-height: 1.45; padding-block: 0 48px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }}
main {{ max-width: 1240px; margin: 0 auto; display: grid; gap: 26px; padding-top: 22px; }}
h1 {{ font-family: var(--display); font-size: clamp(30px, 4vw, 42px); margin: 0; text-wrap: balance; }}
h2 {{ font-family: var(--display); font-size: 28px; margin: 0; }} h3 {{ margin: 0; font-size: 17px; }}
.vorwort {{ max-width: 72ch; color: var(--mute); display: grid; gap: 6px; }} .vorwort p {{ margin: 0; }}
.set {{ display: grid; gap: 12px; }}
.bilder {{ display: grid; gap: 8px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 240px), 1fr)); }}
figure {{ margin: 0; }} figure img {{ width: 100%; height: auto; border-radius: 4px; display: block; }}
figcaption {{ font-size: 12px; color: var(--mute); margin-top: 2px; }}
.tab {{ overflow-x: auto; }} table {{ border-collapse: collapse; width: 100%; min-width: 760px; font-size: 14px; }}
th, td {{ text-align: left; vertical-align: top; padding: 6px 8px; border-bottom: 1px solid var(--rand); }}
th {{ font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: var(--mute); }}
tr.a-warn td {{ background: var(--warn-bg); }} tr.a-fehler td {{ background: var(--fehler-bg); }}
.karten {{ display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 340px), 1fr)); }}
.karte {{ background: var(--karte); border: 1px solid var(--rand); border-radius: 6px; padding: 12px; display: grid; gap: 8px; align-content: start; min-width: 0; }}
.karte p {{ margin: 0; }} .karte.neu {{ grid-template-columns: minmax(0, 130px) minmax(0, 1fr); gap: 12px; }}
.gruppe {{ font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--akzent); font-weight: 600; }}
.urteil {{ display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }}
.urteil button {{ font: inherit; font-size: 13px; padding: 3px 9px; border-radius: 4px; border: 1px solid var(--rand); background: transparent; color: var(--fg); cursor: pointer; }}
.urteil button[data-wert="gut"].an {{ background: var(--gut); border-color: var(--gut); color: var(--bg); }}
.urteil button[data-wert="geht"].an {{ background: var(--geht); border-color: var(--geht); color: var(--bg); }}
.urteil button[data-wert="nein"].an {{ background: var(--nein); border-color: var(--nein); color: var(--bg); }}
.urteil input {{ font: inherit; font-size: 13px; flex: 1 1 110px; min-width: 0; padding: 2px 6px; border: 1px solid var(--rand); border-radius: 4px; background: var(--bg); color: var(--fg); }}
.stand {{ font-size: 11px; color: var(--mute); }}
button:focus-visible, input:focus-visible {{ outline: 2px solid var(--akzent); outline-offset: 2px; }}
@media (max-width: 560px) {{ .karte.neu {{ grid-template-columns: 1fr; }} }}
</style>
<main>
  <h1>Kleidung Prüfung</h1>
  <div class="vorwort">
    <p>Alle Kleidungsstücke im Spiel, nach dem Weg aus §59 nachgesehen: Was schon zu MetaHuman passt, gehört unverändert ins Spiel; Umbinden nur, wo es nicht passt. Bilder aus Play vom 28.10. (Fotokamera, je Set vorn, Seite, Kopf, Hände, Füße). „Maskenprobe“: alle Kleidung aus – sichtbare Haut dort, wo Kleidung sitzt, kann durchstechen.</p>
    <p>Gelb = kleiner Befund, Rot = falsch gebaut. Das Schurken-Set ist schon nach dem neuen Weg gebaut und fehlt hier.</p>
  </div>
  <section><h2>Bestand im Spiel</h2></section>
  {teile_html}
  <section><h2>Was ich ändern würde</h2><div class="karten">{aend_html}</div></section>
  <section><h2>Was noch dazukommen kann</h2><p class="vorwort">Nur MetaHuman-fertige Pakete – kommen unverändert mit Originalmaterial ins Spiel (Farben einstellbar). Bilder aus dem Lager.</p><div class="karten">{neu_html}</div></section>
</main>
<script>
(async () => {{
  const db = await (window.claude && window.claude.use ? window.claude.use("db") : Promise.resolve(null));
  const gruppen = [...document.querySelectorAll(".urteil")];
  if (!db) {{ gruppen.forEach(g => g.querySelector(".stand").textContent = "Speicher nicht verfügbar"); return; }}
  const vorhanden = {{}};
  for (const s of ["urteil_bestand", "urteil_aenderung", "urteil_neu"]) {{
    try {{ const snap = await db.collection(s).limit(500).get(); for (const d of snap.docs) if (d.exists) vorhanden[s + "/" + d.id] = d.data(); }} catch (e) {{ }}
  }}
  for (const g of gruppen) {{
    const pfad = g.dataset.sammlung + "/" + g.dataset.key, stand = g.querySelector(".stand"), notiz = g.querySelector("input");
    const knoepfe = [...g.querySelectorAll("button[data-wert]")];
    let aktuell = vorhanden[pfad] || null;
    const zeige = d => {{ knoepfe.forEach(b => b.classList.toggle("an", !!d && d.wert === b.dataset.wert)); if (d && typeof d.notiz === "string" && document.activeElement !== notiz) notiz.value = d.notiz; }};
    if (aktuell) {{ zeige(aktuell); stand.textContent = "gespeichert"; }}
    const speichern = async wert => {{
      const d = {{ wert: wert ?? (aktuell && aktuell.wert) ?? null, notiz: notiz.value, schluessel: g.dataset.key, zeit: new Date().toISOString() }};
      stand.textContent = "speichert …";
      try {{ await db.doc(pfad).set(d); aktuell = d; zeige(d); stand.textContent = "gespeichert"; }} catch (e) {{ stand.textContent = "Fehler beim Speichern"; }}
    }};
    knoepfe.forEach(b => b.addEventListener("click", () => speichern(b.dataset.wert)));
    let t; notiz.addEventListener("input", () => {{ clearTimeout(t); t = setTimeout(() => speichern(null), 900); }});
  }}
}})();
</script>
'''
open(ZIEL, "w", encoding="utf-8").write(seite)
print("geschrieben", ZIEL, round(os.path.getsize(ZIEL) / 1e6, 2), "MB")
