# Texturen der Siegelkette aus der Zeichen-Maske (Tools/blender/out/siegel/T_Siegel_Maske.png = S7evens Zeichen A).
# Gravur eingraviert (dunkle, raue Rille), abgegriffene helle Kante daneben, gehämmerte Oberfläche.
# Farben nach docs/concept-art (S7even 07.10.): Bronze mit einem Hauch Schiefer-Grau (Archiv-Ladebild: „dark bronze-and-slate“),
# Glimmen in der Rille blass blau-grün (Startmenü: Mana-Licht in den Kanälen).
# Ausgabe: T_Siegelkette_D/R/M/H/N/E.png. Aufruf: python Tools/blender/make_siegel_textures.py
import numpy as np
from PIL import Image, ImageFilter

O = "G:/Game/Tools/blender/out/siegel/"
N = 2048
SLATE = 0.15                                  # Anteil Schiefer-Grau in der Bronze
GLOW = np.array([120, 215, 200.])             # blass blau-grün


def noise(scale, seed):
    r = np.random.default_rng(seed).random((N // scale + 2, N // scale + 2))
    return np.asarray(Image.fromarray((r * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC), dtype=np.float32) / 255


def mix(a, b, t):
    return np.array(a) * (1 - t) + np.array(b) * t


mask = np.asarray(Image.open(O + "T_Siegel_Maske.png").filter(ImageFilter.GaussianBlur(2)), dtype=np.float32) / 255
hammer = noise(40, 1) * 0.6 + noise(14, 2) * 0.3 + noise(4, 3) * 0.1
wear = np.clip((noise(220, 5) * 0.7 + noise(60, 6) * 0.3 - 0.5) * 1.0, 0, 0.3)
ring = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(5)), dtype=np.float32) / 255
edge = np.clip(ring - mask, 0, 1)
slate_tone = noise(160, 8) * SLATE                   # Schiefer ungleichmäßig, eher in den Flächen
dark = mix([58, 42, 27], [52, 55, 58], SLATE)
bright = mix([170, 124, 66], [140, 132, 120], SLATE * 0.6)
base = dark * (1 - wear[..., None]) + bright * wear[..., None]
base = base * (1 - slate_tone[..., None]) + np.array([50, 54, 58.]) * slate_tone[..., None]
base = base * (0.85 + 0.3 * hammer[..., None])
base = base * (1 - edge[..., None] * 0.6) + bright * edge[..., None] * 0.6
base = base * (1 - mask[..., None]) + np.array([10, 13, 14.]) * mask[..., None]
Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(O + "T_Siegelkette_D.png")
Image.fromarray((np.clip(0.5 + 0.15 * (1 - wear * 3) - 0.2 * edge + 0.4 * mask + 0.1 * slate_tone, 0, 1) * 255).astype(np.uint8)).save(O + "T_Siegelkette_R.png")
Image.fromarray(((1 - 0.5 * slate_tone) * 255).astype(np.uint8)).save(O + "T_Siegelkette_M.png")   # Schiefer-Stellen weniger metallisch
glow = np.asarray(Image.open(O + "T_Siegel_Maske.png").filter(ImageFilter.GaussianBlur(1)), dtype=np.float32) / 255
Image.fromarray(np.clip(GLOW * glow[..., None], 0, 255).astype(np.uint8)).save(O + "T_Siegelkette_E.png")
height = 0.5 + 0.08 * (hammer - 0.5) - 0.45 * np.asarray(Image.open(O + "T_Siegel_Hoehe.png"), dtype=np.float32) / 255
Image.fromarray((np.clip(height, 0, 1) * 255).astype(np.uint8)).save(O + "T_Siegelkette_H.png")
gy, gx = np.gradient(height * 8.0)
n = np.stack([-gx, gy, np.ones_like(gx)], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(O + "T_Siegelkette_N.png")   # DirectX-Grün (Unreal)
print("ASH-SIEGELTEX fertig")
