"""Vergleicht zwei .umap-Stände ohne Editor: liest Name- und Exporttabelle und aus jedem Bauteil Ort, Drehung, Maßstab. Schlüssel ist der Actor-Name (bleibt beim Versetzen gleich).
Aufruf (System-Python): python Tools/karte_vergleich.py <alt.umap> <neu.umap>   Gibt neu, weg, versetzt aus. Die drei Felder liest es hinter dem Eigenschafts-Tag (Größe 24, ein Flag-Byte); gegen die Editor-Werte geprüft.
Liest nur Eigenschaften, die vom Klassen-Standard abweichen: Ein Actor auf Standardlage hat keinen Eintrag."""
import struct, sys


class Paket:
    def __init__(self, pfad):
        self.d = d = open(pfad, "rb").read()
        self.p = 0
        assert self.i32() == -1641380927 or struct.unpack_from("<I", d, 0)[0] == 0x9E2A83C1
        legacy = self.i32()
        if legacy != -4:
            self.i32()
        self.p += 12          # FileVersionUE4, UE5, Licensee
        self.p += 20 + 4      # SavedHash, TotalHeaderSize
        n = self.i32()        # Custom-Versionen
        self.p += n * 20
        self.fstr()
        self.i32()            # PackageFlags
        nc, no = self.i32(), self.i32()
        self.p += 8           # SoftObjectPaths
        self.fstr()           # LocalizationId
        self.p += 8           # GatherableText
        ec, eo, ic, io = self.i32(), self.i32(), self.i32(), self.i32()
        self.namen = []
        self.p = no
        for _ in range(nc):
            self.namen.append(self.fstr())
            self.p += 4       # Hash
        # Länge eines Export-Eintrags: die mit aufsteigenden, plausiblen SerialOffset
        for lang in range(72, 140):
            off = [struct.unpack_from("<q", d, eo + k * lang + 36)[0] for k in range(min(ec, 40))]
            if all(0 < a < len(d) for a in off) and off == sorted(off):
                break
        else:
            raise RuntimeError("Export-Länge nicht gefunden")
        self.ex = []
        for k in range(ec):
            kl, su, te, ou, nm, nu, fl, gr, of = struct.unpack_from("<iiiiiiIqq", d, eo + k * lang)
            self.ex.append((kl, ou, self.name(nm, nu), gr, of))

    def i32(self):
        v = struct.unpack_from("<i", self.d, self.p)[0]; self.p += 4
        return v

    def fstr(self):
        n = self.i32()
        if n == 0:
            return ""
        if n > 0:
            s = self.d[self.p:self.p + n - 1].decode("latin-1"); self.p += n
        else:
            s = self.d[self.p:self.p - 2 * n - 2].decode("utf-16-le"); self.p += -2 * n
        return s

    def name(self, i, n):
        s = self.namen[i]
        return f"{s}_{n - 1}" if n else s

    def felder(self):
        """{Actor: {Bauteil: {Feld: (a, b, c)}}} und {Actor: Beschriftung}"""
        idx = {n: i for i, n in enumerate(self.namen)}
        such = {f: struct.pack("<ii", idx[f], 0) for f in ("RelativeLocation", "RelativeRotation", "RelativeScale3D") if f in idx}
        lab = struct.pack("<ii", idx["ActorLabel"], 0) if "ActorLabel" in idx else None
        aus, label = {}, {}
        for k, (kl, ou, nm, gr, of) in enumerate(self.ex):
            b = self.d[of:of + gr]
            if lab and lab in b:
                j = b.index(lab) + 8
                for t in range(j, min(j + 90, len(b) - 4)):
                    m = struct.unpack_from("<i", b, t)[0]
                    if 1 < m < 200 and t + 4 + m <= len(b) and b[t + 3 + m] == 0 and all(32 <= c < 127 or c >= 128 for c in b[t + 4:t + 3 + m]):
                        label[nm] = b[t + 4:t + 3 + m].decode("latin-1")
                        break
            if ou <= 0:
                continue
            ober = self.ex[ou - 1][2]
            for f, s in such.items():
                if s in b:
                    # Tag: Name, Typ, Innen-Name, ..., Größe 24 (Int32), ein Flag-Byte, dann die drei Double
                    j = b.find(struct.pack("<i", 24), b.index(s) + 16)
                    if j >= 0 and j + 29 <= len(b):
                        aus.setdefault(ober, {}).setdefault(nm, {})[f] = struct.unpack_from("<3d", b, j + 5)
        return aus, label


def vergleich(alt, neu):
    a, la = Paket(alt).felder()
    b, lb = Paket(neu).felder()
    pa, pb = Paket(alt), Paket(neu)
    aktor = lambda p: {e[2] for e in p.ex if e[1] > 0 and p.ex[e[1] - 1][2] == "PersistentLevel"}
    na, nb = aktor(pa), aktor(pb)
    name = lambda n: lb.get(n) or la.get(n) or n
    print("Actors", len(na), "->", len(nb))
    print("NEU", len(nb - na), sorted(name(n) for n in nb - na))
    print("WEG", len(na - nb), sorted(name(n) for n in na - nb))
    ver = []
    for n in sorted(na & nb):
        x, y = a.get(n, {}), b.get(n, {})
        for k in set(x) | set(y):
            for f in set(x.get(k, {})) | set(y.get(k, {})):
                u, v = x.get(k, {}).get(f), y.get(k, {}).get(f)
                if u != v and (u is None or v is None or max(abs(p - q) for p, q in zip(u, v)) > 0.5):
                    ver.append((name(n), k, f.replace("Relative", ""), u and [round(p) for p in u], v and [round(p) for p in v]))
    print("VERÄNDERT", len(ver))
    for z in ver:
        print(" ", z)


if __name__ == "__main__":
    vergleich(sys.argv[1], sys.argv[2])
