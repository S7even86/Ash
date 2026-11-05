# Grundriss der leeren Testkarte H:\ASH L_AshTests (05.11.): gemeinsame Maße für n2_landschaft.py und n3_welt.py. Alles in Metern,
# Weltkoordinaten, Mitte der Landschaft bei 0/0. Landschaft 2016 × 2016 m (32 × 32 Bauteile zu 63 Quads, 1 m je Punkt).
import math
SPIEGEL = -0.5                      # Wasserspiegel von Meer und Fluss, wie V2
MITTE = 260                         # Mittelfeld ±260 m bleibt flach (Platz für die Stationen)
KUESTE_X0, KUESTE_X1, KUESTE_TIEF = 790, 1000, -8.0   # Osten: Strand fällt weich auf −8 m
MEER_KACHEL, MEER_KACHELN = 24.0, 64                  # Oceanology: halbe Kante 24 m × 64 = 1536 m
MEER_WEST = 816.0                                     # Westkante des Meeres (Vielfaches von 24 m), dort ist der Strand noch trocken
FLUSS_X0, FLUSS_X1 = -960.0, MEER_WEST                # Fluss von der Westkante bis zur Westkante des Meeres
FLUSS_BREITE = 18.0


def fluss_y(x): return 420 + 30 * math.sin(2 * math.pi * (x + 960) / 420)   # nördlich vom Mittelfeld, sanfte Schleifen


def fluss_h(d):                    # wie testkarte_v2/landschaft.py: Bett −3 m, Spiegel bei d 8 m, Ufer bis d 11 m, Böschung ~33°
    if d <= 2: return -3.0
    if d <= 8: return -3.0 + 2.5 * (1 - math.cos((d - 2) / 6 * math.pi)) / 2
    if d <= 11: return -0.5 + 0.5 * (1 - math.cos((d - 8) / 3 * math.pi)) / 2
    return 0.0


def kueste_h(x):
    t = min(max((x - KUESTE_X0) / (KUESTE_X1 - KUESTE_X0), 0.0), 1.0)
    return KUESTE_TIEF * (1 - math.cos(t * math.pi)) / 2


def huegel_h(x, y):                 # etwas Relief außerhalb des Mittelfelds, bis gut 9 m
    r = max(abs(x), abs(y))
    w = min(max((r - MITTE) / 160, 0.0), 1.0)
    w = w * w * (3 - 2 * w)
    h = 4.0 * (math.sin(x / 95) * math.cos(y / 120) + 1) + 2.0 * (math.sin((x + y) / 57) + 1)
    return h * w


def hoehe(x, y):
    h = huegel_h(x, y) * (1 - min(max((x - KUESTE_X0 + 120) / 120, 0.0), 1.0))   # Hügel laufen vor dem Strand aus
    if x >= KUESTE_X0: h = min(h, kueste_h(x))
    d = abs(y - fluss_y(x))
    if d <= 11: h = min(h, fluss_h(d))
    elif d < 40 and h > 0: h = h * ((d - 11) / 29) ** 2 * (3 - 2 * (d - 11) / 29)   # Hügel laufen zum Ufer hin auf 0 aus; nicht unter Wasser (sonst Landzungen an der Mündung, 05.11.)
    return h
