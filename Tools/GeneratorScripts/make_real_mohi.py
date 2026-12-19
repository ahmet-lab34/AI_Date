# Builds the realistic Mohi frames from the two Artlist images in Tools/ArtSources/:
#   mohi_scene.png  (Artlist "Nano Banana 2", text-to-image, mouth closed)
#   mohi_talk.png   (edit of the same image, mouth open; the whole frame shifted a little)
# Only the mouth area of mohi_talk is lined up (offset -9, +1 px) and blended into mohi_scene,
# so nothing but the mouth changes while she talks.
# Output (Assets/Art/Real/): Mohi_Cafe.png, Mohi_Cafe_Talk.png
#   1935 x 1080 px / PPU 108 = 17.92 x 10 units (fills the 10-unit-high camera view)
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_date_art import write_meta  # same sprite .meta template

SRC = os.path.join(HERE, "..", "ArtSources")
OUT = os.path.join(HERE, "..", "..", "Assets", "Art", "Real")
os.makedirs(OUT, exist_ok=True)

a = np.asarray(Image.open(os.path.join(SRC, "mohi_scene.png")).convert("RGB")).astype(float)
b = np.asarray(Image.open(os.path.join(SRC, "mohi_talk.png")).convert("RGB")).astype(float)
assert a.shape == b.shape == (1536, 2752, 3), a.shape

DX, DY = -9, 1                 # found by matching the lower face (nose to chin)
CX, CY, RX, RY = 1898, 545, 95, 58  # mouth ellipse in the source image
shifted = np.roll(np.roll(b, -DY, axis=0), -DX, axis=1)
H, W = a.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - CX) / RX) ** 2 + ((yy - CY) / RY) ** 2)
mask = np.clip((1.35 - r) / 0.45, 0, 1)[..., None]  # 1 on the mouth, soft edge
talk = a * (1 - mask) + shifted * mask

SIZE = (1935, 1080)
for name, arr in (("Mohi_Cafe", a), ("Mohi_Cafe_Talk", talk)):
    img = Image.fromarray(arr.clip(0, 255).astype("uint8"), "RGB").resize(SIZE, Image.LANCZOS)
    path = os.path.join(OUT, name + ".png")
    img.save(path)
    print(name, img.size, "guid", write_meta(path, 108, 0, (0.5, 0.5)))

fm = OUT + ".meta"
if not os.path.exists(fm):
    import uuid
    with open(fm, "w", encoding="utf-8", newline="\n") as f:
        f.write("fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n"
                "  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
                % uuid.uuid4().hex)
print("real mohi done")
