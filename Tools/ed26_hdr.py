# wandelt einen Radiance-HDR (RGBE, unkomprimiert) in PNG (ed26)
import sys, numpy as np
from PIL import Image
d = open(sys.argv[1], 'rb').read()
i = d.index(b'+X') ; i = d.index(b'\n', i) + 1
h, w = 2048, 1024
a = np.frombuffer(d[i:i + w*h*4], dtype=np.uint8).reshape(h, w, 4).astype(np.float32)
f = np.where(a[..., 3:4] > 0, np.ldexp(1.0, a[..., 3:4].astype(int) - 136), 0)
rgb = np.clip((a[..., :3] * f) ** (1/2.2) * 255 * 1.0, 0, 255).astype(np.uint8)
im = Image.fromarray(rgb)
if len(sys.argv) > 3: im = im.crop(tuple(int(x) for x in sys.argv[3].split(',')))
im.save(sys.argv[2])
