"""Hoerprobe: liest Musik ohne Editor aus .uasset, schreibt MP3s und eine lokale Hoerseite.

Aufruf: python -X utf8 Tools/hoerprobe.py [--nur "Paketname"] [--pruefen]
Neues Paket: Zeile in PAKETE ergaenzen, Skript erneut starten.
Ziel: J:/Lager/_Sicherung/AshLager_alt/Hoerprobe (index.html oeffnen). Vorhandene MP3s werden uebersprungen.
Die Seite bleibt lokal, weil die Musik Lizenzware ist.
"""
import ctypes, html, json, os, re, struct, subprocess, sys

LAGER = r"J:/Lager/AshLager_Environment/Content"
ZIEL = r"J:/Lager/_Sicherung/AshLager_alt/Hoerprobe"
OODLE = (r"G:\Unreal Engine\UE_5.8\Engine\Binaries\DotNET\AutomationTool\AutomationScripts"
         r"\BuildGraph\net10.0\runtimes\win-x64\native\oo2core.dll")
UEWAV_LIB = r"G:\Unreal Engine\UE_5.8\Engine\Source\Runtime\UEWavComp\Lib\uewav_w64.lib"
LINKER = r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\link.exe"
TPL = r"C:\Users\s7eve\Downloads\Neuer Ordner\Ok\tamplet"

# Name, Ordner, Lizenz, Herkunft, Namensfilter (optional)
PAKETE = [
    ("Medieval Village", LAGER + r"\Vendor\MedievalGameEnvironment\Audio\_Content\Music\wav", "Fab", "im Projekt", None),
    ("ESRPG", r"G:\Game\Ash\Content\EasySurvivalRPG\Audio\Sounds\Music", "Fab", "im Projekt", r"^SFX_"),
    ("Caves and Dungeons", LAGER + r"\CavesAndDungeons\WAV", "Personal", "Lager", None),
    ("Medieval Castle", LAGER + r"\Medieval_Environment\Asset\Sounds\Music\Wavs\Full_Tracks", "Personal", "Lager", None),
    ("Dark Fantasy Music", LAGER + r"\Demons_Realm\WAV", "Personal", "neu im Lager", None),
    ("Fantasy Music and Ambience", LAGER + r"\Fantasy_Music_Ambience\WAVs", "Personal", "neu im Lager", None),
    ("Dark Dungeon Ambient Music", LAGER + r"\Dark_Dungeon_Music_1\WAVs", "Personal", "neu im Lager", None),
    ("Sound Phenomenon Fantasy Orchestra", LAGER + r"\FantasyOrchestral\audio", "Personal, Professional, UE-Marktplatz", "neu im Lager", None),
    ("The Shimmering Expanse", LAGER + r"\Shimmering_Expanse\WAVs", "Personal", "neu im Lager", None),
    ("Free Action RPG Music Pack", LAGER + r"\ARPGMusicPack\wav", "CC-BY, Nennung in den Credits", "neu im Lager", None),
    ("Echo Fragments", LAGER + r"\EchoFragments\MP3", "Personal", "neu im Lager, eher Sci-Fi", None),
    ("Ambient Music Pack", LAGER + r"\Ambient_Music\WAVs", "Personal", "neu im Lager", r"^\d_(?!LOOP)"),
    ("Atmospheric Worlds", LAGER + r"\FreeAtmosGameMusic\wav", "Personal", "neu im Lager", None),
    ("RPG Music Pack: Starter Pack I", LAGER + r"\RPG_Lite_Edition\WAVs", "Personal", "neu im Lager", r"_Fade_Out$"),
    ("Fantasy Music Collection", LAGER + r"\FantasyPackFREE\SoundWave", "CC-BY, Nennung in den Credits", "neu im Lager", None),
    ("Nanite-Bundle", LAGER + r"\Vendor\Nanite_Env_Bundle_1\StunningNaturalPlace\Music", "Professional", "Lager", r"^A_Kind_Roar_Wav$"),
    ("Moore's RPG Template", TPL + r"\Moore's RPG Template v2.15 5.8\MooresRPGTemplate\Content", "Fab", "Vorlage", r"^SW_Music_"),
    ("Ultimate Multiplayer Survival Engine", TPL + r"\Ultimate Multiplayer Survival Engine 5.8", "Herkunft offen", "Vorlage", r"^WAV_Soundtrack"),
]
SCHLEIFE = re.compile(r"((?<!_Alt)_Loop(_[AB])?|_-_Loop|_[AB])$")  # Alt_Loop ist bei Atmospheric Worlds die einzige Fassung

oodle = ctypes.WinDLL(OODLE)
oodle.OodleLZ_Decompress.restype = ctypes.c_longlong
oodle.OodleLZ_Decompress.argtypes = [ctypes.c_char_p, ctypes.c_longlong, ctypes.c_char_p, ctypes.c_longlong,
                                     ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_longlong,
                                     ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_longlong, ctypes.c_int]


def lz4(q, n):
    a = bytearray(); i = 0
    while i < len(q):
        t = q[i]; i += 1; l = t >> 4
        if l == 15:
            while True:
                x = q[i]; i += 1; l += x
                if x != 255: break
        a += q[i:i + l]; i += l
        if i >= len(q): break
        off = q[i] | q[i + 1] << 8; i += 2; m = t & 15
        if m == 15:
            while True:
                x = q[i]; i += 1; m += x
                if x != 255: break
        m += 4; s = len(a) - off
        for k in range(m): a.append(a[s + k])
    return bytes(a[:n])


def puffer(b, s):
    """Liest einen FCompressedBuffer ab Stelle s; gibt die Rohdaten zurueck oder None."""
    method, _, _, exp = b[s + 8:s + 12]
    bloecke, roh = struct.unpack(">IQ", b[s + 12:s + 24])
    if method not in (0, 3, 4) or not 0 < bloecke < 100000 or not 0 < roh < 2 ** 32:
        return None
    if method == 0:
        return b[s + 64:s + 64 + roh]
    gr = struct.unpack(f">{bloecke}I", b[s + 64:s + 64 + 4 * bloecke])
    p = s + 64 + 4 * bloecke; a = []; rest = roh; bs = 1 << exp
    for g in gr:
        n = min(bs, rest); q = b[p:p + g]; p += g; rest -= n
        if g == n:
            a.append(q)
        elif method == 3:
            z = ctypes.create_string_buffer(n)
            if oodle.OodleLZ_Decompress(q, g, z, n, 1, 0, 0, None, 0, None, None, None, 0, 3) != n:
                return None
            a.append(z.raw)
        else:
            a.append(lz4(q, n))
    return b"".join(a)


def uewav():
    """Epics Oodle-Wave-Filter (Kennung 0xFFFF) liegt nur als .lib bei; daraus einmalig eine DLL linken."""
    dll = os.path.join(ZIEL, "uewav.dll")
    if not os.path.exists(dll):
        os.makedirs(ZIEL, exist_ok=True)
        subprocess.run([LINKER, "/NOLOGO", "/DLL", "/NOENTRY", "/NODEFAULTLIB", "/INCLUDE:uewav_decode16",
                        "/EXPORT:uewav_decode16", f"/OUT:{dll}", UEWAV_LIB], check=True, capture_output=True)
    d = ctypes.WinDLL(dll)
    d.uewav_decode16.restype = None
    d.uewav_decode16.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_longlong, ctypes.c_longlong]
    return d


def oodle_wave_entpacken(w):
    """Rechnet Oodle-Wave wie USoundWave::FEditorAudioBulkData::GetPayload nach PCM zurueck."""
    f = w.find(b"fmt ", 12, 4096) if w else -1
    if f < 0 or w[f + 8:f + 10] != b"\xff\xff":
        return w
    kanaele = struct.unpack("<H", w[f + 10:f + 12])[0]
    p = 12
    while w[p:p + 4] != b"data":
        p += 8 + struct.unpack("<I", w[p + 4:p + 8])[0]
        p += p % 2
    n = struct.unpack("<I", w[p + 4:p + 8])[0]
    daten = ctypes.create_string_buffer(w[p + 8:p + 8 + n], n)
    frei = ctypes.create_string_buffer(n)
    uewav().uewav_decode16(daten, frei, n // 2, kanaele)
    return w[:f + 8] + b"\x01\x00" + w[f + 10:p + 8] + daten.raw + w[p + 8 + n:]


def wave(pfad):
    return oodle_wave_entpacken(_wave(pfad))


def _wave(pfad):
    b = open(pfad, "rb").read()
    i = b.find(b"RIFF")
    while i >= 0:
        if b[i + 8:i + 12] == b"WAVE" and i + 8 + struct.unpack("<I", b[i + 4:i + 8])[0] <= len(b):
            return b[i:i + 8 + struct.unpack("<I", b[i + 4:i + 8])[0]]
        i = b.find(b"RIFF", i + 4)
    s = b.find(b"bcu\xb7")
    if s < 0:
        s = b.find(b"\xb7ucb")
    while s >= 0:
        r = puffer(b, s)
        if r and r[:4] == b"RIFF":
            return r
        s = b.find(b"\xb7ucb", s + 4)
    return None


def dauer(w):
    p = 12; br = 0
    while p + 8 <= len(w):
        k, n = w[p:p + 4], struct.unpack("<I", w[p + 4:p + 8])[0]
        if k == b"fmt ":
            br = struct.unpack("<I", w[p + 16:p + 20])[0]
        if k == b"data" and br:
            return n / br
        p += 8 + n + n % 2
    return 0


def titel(n):
    n = re.sub(r"^(WAV_Soundtrack_?|SFX_Music_|SW_Music_|SW_|WAV_|MP3_|S_|mx_|juanjo(_sound)?_-_)", "", n)
    n = re.sub(r"_?4[-_]4.*$|__by_juanjo_sound__wav$|_[Ww]av$|_Full$|_Fade_Out$", "", n)
    return re.sub(r"[_ ]+", " ", n).strip().capitalize() if n.islower() else re.sub(r"[_ ]+", " ", n).strip()


def mp3(w, ziel):
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "pipe:0", "-ac", "2", "-c:a", "libmp3lame", "-q:a", "3", ziel],
                       input=w, capture_output=True)
    return r.returncode == 0


def mischen(ordner, teile, ziel):
    args = ["ffmpeg", "-y", "-loglevel", "error"]
    for t in teile:
        args += ["-i", os.path.join(ordner, t)]
    args += ["-filter_complex", f"amix=inputs={len(teile)}:normalize=0", "-c:a", "libmp3lame", "-q:a", "3", os.path.join(ordner, ziel)]
    return subprocess.run(args, capture_output=True).returncode == 0


def sicher(n):
    return re.sub(r"[^A-Za-z0-9_.+-]+", "_", n)


KATALOG = os.path.join(ZIEL, "katalog.json")


def sammeln(nur):
    os.makedirs(ZIEL, exist_ok=True)
    kat = json.load(open(KATALOG, encoding="utf-8")) if os.path.exists(KATALOG) else {}
    fehler = []
    for name, ordner, lizenz, herkunft, muster in PAKETE:
        if nur and nur != name:
            continue
        unter = sicher(name); d = os.path.join(ZIEL, unter); os.makedirs(d, exist_ok=True)
        lst = {s["datei"]: s for s in kat.get(name, {}).get("stuecke", [])}
        for w, _, fs in os.walk(ordner):
            for f in sorted(fs):
                stamm = f[:-7]
                if not f.endswith(".uasset") or os.path.getsize(os.path.join(w, f)) < 200_000:
                    continue
                if muster and not re.search(muster, stamm):
                    continue
                if "Cue" in stamm or stamm.startswith(("CUE_", "SC_")) or SCHLEIFE.search(stamm):
                    continue
                datei = sicher(stamm) + ".mp3"; ziel = os.path.join(d, datei)
                if os.path.exists(ziel) and datei in lst:
                    continue
                roh = wave(os.path.join(w, f))
                if not roh or not mp3(roh, ziel):
                    fehler.append(f"{name}: {stamm}"); continue
                teil = os.path.basename(w)
                lst[datei] = {"datei": datei, "titel": titel(stamm), "dauer": round(dauer(roh)), "gruppe": teil if name == "Medieval Village" else ""}
                print(name, "|", stamm, flush=True)
        if name == "Medieval Village":
            for ziel, muster2, t in (("Wald_Mix.mp3", "mx_ForestMeadow_(Melody|Rhythmic|Sustain)", "Wald: alle Schichten zusammen"),
                                     ("Dorf_Mix.mp3", "mx_Village_.*Layer\\d_DIS", "Dorf: alle Schichten zusammen")):
                teile = [x for x in sorted(os.listdir(d)) if re.match(muster2, x)]
                if teile and not os.path.exists(os.path.join(d, ziel)) and mischen(d, teile, ziel):
                    lst[ziel] = {"datei": ziel, "titel": t, "dauer": lst[teile[0]]["dauer"], "gruppe": "Zusammengemischt"}
        kat[name] = {"name": name, "ordner": unter, "lizenz": lizenz, "herkunft": herkunft, "stuecke": sorted(lst.values(), key=lambda s: (s["gruppe"] != "Zusammengemischt", s["titel"]))}
        json.dump(kat, open(KATALOG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return kat, fehler


SEITE = r"""<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ash Hörprobe</title><style>
:root{color-scheme:dark;--bg:#14130f;--f:#1e1c17;--r:#39352c;--t:#ece6d8;--m:#a89f8c;--a:#d9a441;--g:#6fae6a;--n:#c5625a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t);font:15px/1.4 system-ui,sans-serif;padding:0 16px 130px}
main{max-width:1000px;margin:auto}h1{font-size:24px;margin:22px 0 4px}p{color:var(--m);margin:0 0 12px}
.leiste{position:sticky;top:0;background:var(--bg);padding:10px 0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;z-index:2;border-bottom:1px solid var(--r)}
button,select,input{font:inherit;color:var(--t);background:var(--f);border:1px solid var(--r);border-radius:6px;padding:5px 9px}button{cursor:pointer}
button:hover{border-color:var(--a)}h2{font-size:18px;margin:26px 0 2px}.info{color:var(--m);font-size:13px;margin-bottom:8px}
.st{display:grid;grid-template-columns:38px minmax(0,1fr) 50px auto;gap:8px;align-items:center;padding:7px 8px;border-bottom:1px solid var(--r)}
.st.an{background:#2a2518;outline:1px solid var(--a)}.play{width:36px;height:32px;padding:0}.d{color:var(--m);text-align:right;font-variant-numeric:tabular-nums}
.u{display:flex;flex-wrap:wrap;gap:4px;justify-content:flex-end}.u button{padding:3px 8px;font-size:13px}.u select{padding:3px;font-size:13px;max-width:125px}.u input{padding:3px 6px;font-size:13px;width:130px}
.u .ja.w{background:var(--g);color:#111}.u .so.w{background:var(--a);color:#111}.u .nein.w{background:var(--n);color:#111}
footer{position:fixed;left:0;right:0;bottom:0;background:#0f0e0b;border-top:1px solid var(--a);padding:8px 16px}footer div{max-width:1000px;margin:auto}#jetzt{font-weight:600;margin-bottom:4px}audio{width:100%}
label{color:var(--m)}@media(max-width:700px){.st{grid-template-columns:38px minmax(0,1fr) 50px}.u{grid-column:1/-1;justify-content:flex-start}}
</style></head><body><main><h1>Ash Hörprobe</h1><p>Anhören und bewerten. Die Urteile bleiben in diesem Browser gespeichert. Am Ende „Urteile kopieren“ drücken und in den Chat einfügen.</p>
<div class="leiste"><select id="f"><option value="">Alle Pakete</option></select><select id="z"><option value="">Alle Urteile</option><option value="offen">Noch offen</option><option value="ja">Gefällt</option><option value="so">Geht so</option><option value="nein">Nein</option></select>
<label><input type="checkbox" id="weiter" checked> automatisch weiter</label><button id="kopie">Urteile kopieren</button><span id="stand" class="info"></span></div><div id="liste"></div></main>
<footer><div><div id="jetzt">Nichts ausgewählt</div><audio id="ton" controls preload="none"></audio></div></footer>
<script>
const K=__KATALOG__,ORTE=['','Hauptmenü','Dorf','Wald','Nacht','Höhle','Ruine','Kampf','Boss','Lager/Ruhe','Spannung','Tod','Sieg'],S='ash-hoerprobe';
let U={};try{U=JSON.parse(localStorage.getItem(S))||{}}catch(e){}
const merk=()=>{try{localStorage.setItem(S,JSON.stringify(U))}catch(e){}stand()},e=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const zeit=d=>Math.floor(d/60)+':'+String(d%60).padStart(2,'0'),ton=document.getElementById('ton'),L=document.getElementById('liste');let alle=[],an=-1;
K.forEach(p=>{document.getElementById('f').add(new Option(p.name+' ('+p.stuecke.length+')',p.name));p.stuecke.forEach(s=>alle.push({...s,paket:p.name,pfad:p.ordner+'/'+encodeURIComponent(s.datei),id:p.name+'/'+s.datei}))});
function zeigen(){const fp=f.value,fz=z.value;let h='';K.forEach(p=>{if(fp&&fp!==p.name)return;const r=alle.map((s,i)=>[s,i]).filter(([s])=>s.paket===p.name&&(!fz||(fz==='offen'?!U[s.id]?.w:U[s.id]?.w===fz)));if(!r.length)return;const m=Math.round(p.stuecke.reduce((a,s)=>a+s.dauer,0)/60);
h+=`<h2>${e(p.name)}</h2><div class="info">${p.stuecke.length} Stücke, ${m} min · ${e(p.herkunft)} · Lizenz: ${e(p.lizenz)}</div>`;
r.forEach(([s,i])=>{const u=U[s.id]||{};h+=`<div class="st${i===an?' an':''}" data-i="${i}"><button class="play" title="Abspielen">▶</button><div>${e(s.titel)}</div><div class="d">${zeit(s.dauer)}</div><div class="u"><button class="ja${u.w==='ja'?' w':''}">Gefällt</button><button class="so${u.w==='so'?' w':''}">Geht so</button><button class="nein${u.w==='nein'?' w':''}">Nein</button><select title="Wofür?">${ORTE.map(o=>`<option${o===u.ort?' selected':''} value="${o}">${o||'Wofür?'}</option>`).join('')}</select><input placeholder="Notiz" value="${e(u.n||'')}"></div></div>`})});L.innerHTML=h;stand()}
function stand(){const n=Object.values(U).filter(u=>u.w).length;document.getElementById('stand').textContent=n+' von '+alle.length+' bewertet'}
function spiel(i){an=i;const s=alle[i];ton.src=s.pfad;ton.play();document.getElementById('jetzt').textContent=s.paket+': '+s.titel;document.querySelectorAll('.st').forEach(d=>d.classList.toggle('an',+d.dataset.i===i))}
L.addEventListener('click',ev=>{const d=ev.target.closest('.st');if(!d)return;const i=+d.dataset.i,b=ev.target;if(b.classList.contains('play'))return spiel(i);for(const w of['ja','so','nein'])if(b.classList.contains(w)){const u=U[alle[i].id]||(U[alle[i].id]={});u.w=u.w===w?'':w;merk();d.querySelectorAll('.ja,.so,.nein').forEach(x=>x.classList.toggle('w',x.classList.contains(u.w)))}});
L.addEventListener('change',ev=>{const d=ev.target.closest('.st');if(!d)return;const s=alle[+d.dataset.i],u=U[s.id]||(U[s.id]={});if(ev.target.tagName==='SELECT')u.ort=ev.target.value;else u.n=ev.target.value;merk()});
ton.addEventListener('ended',()=>{if(document.getElementById('weiter').checked&&an+1<alle.length)spiel(an+1)});
const f=document.getElementById('f'),z=document.getElementById('z');f.onchange=z.onchange=zeigen;
document.getElementById('kopie').onclick=async ev=>{const t=alle.filter(s=>U[s.id]&&(U[s.id].w||U[s.id].ort||U[s.id].n)).map(s=>{const u=U[s.id];return[s.paket,s.titel,({ja:'Gefällt',so:'Geht so',nein:'Nein'})[u.w]||'-',u.ort||'-',u.n||''].join(' | ')}).join('\n');try{await navigator.clipboard.writeText(t);ev.target.textContent='Kopiert'}catch(x){prompt('Bitte kopieren:',t)}setTimeout(()=>ev.target.textContent='Urteile kopieren',1500)};
zeigen();
</script></body></html>"""


def seite(kat):
    daten = [p for p in kat.values() if p["stuecke"]]
    t = SEITE.replace("__KATALOG__", json.dumps(daten, ensure_ascii=False).replace("</", "<\\/"))
    open(os.path.join(ZIEL, "index.html"), "w", encoding="utf-8").write(t)
    return sum(len(p["stuecke"]) for p in daten), sum(s["dauer"] for p in daten for s in p["stuecke"])


def rauschen(kat):
    """Musik hat ueber 8 kHz wenig Energie. Falsch entpackte Daten klingen wie Rauschen und liegen weit darueber."""
    treffer = []
    for p in kat.values():
        for s in p["stuecke"]:
            r = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(ZIEL, p["ordner"], s["datei"]), "-af",
                                "highpass=f=8000,volumedetect", "-f", "null", "-"], capture_output=True)
            m = re.search(rb"mean_volume: ([-\d.]+)", r.stderr)
            if not m or float(m.group(1)) > -25:
                treffer.append(f"{p['name']}: {s['titel']} ({m.group(1).decode() if m else 'keine Messung'} dB)")
    return treffer


if __name__ == "__main__":
    nur = sys.argv[sys.argv.index("--nur") + 1] if "--nur" in sys.argv else None
    kat, fehler = sammeln(nur)
    n, d = seite(kat)
    print(f"FERTIG {n} Stuecke, {d // 3600} h {d % 3600 // 60} min, Fehler: {len(fehler)}")
    for x in fehler:
        print(" FEHLT", x)
    if "--pruefen" in sys.argv:
        verdacht = rauschen(kat)
        print(f"PRUEFUNG: {len(verdacht)} verdaechtige Stuecke")
        for x in verdacht:
            print(" RAUSCHEN?", x)
