# Placeholder art for AI Date Night: seaside cafe background, Mohi, and the cafe table.
# Run with a Python that has numpy + Pillow:  python Tools/GeneratorScripts/make_date_art.py
# Sizes (camera orthographic size 5 = 10 units high, 17.78 wide at 16:9):
#   Cafe_Background 1920 x 1080 px / PPU 108 = 17.78 x 10 units (fills the screen)
#   Mohi, Mohi_Talk  640 x  840 px / PPU 120 =  5.33 x 7 units (pivot bottom centre, mouth closed / open)
#   Cafe_Table      1920 x  320 px / PPU 108 = 17.78 x 2.96 units (pivot bottom centre)
import math
import os
import random
import uuid

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "Assets", "Art")
os.makedirs(OUT, exist_ok=True)
random.seed(8)


def rgba(c, a=255):
    return tuple(int(max(0, min(255, v))) for v in c[:3]) + (int(a),)


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# ---------------------------------------------------------------- background
def make_background():
    W, H = 1920, 1080
    img = Image.new("RGBA", (W, H))
    px = np.zeros((H, W, 4), dtype=np.uint8)
    horizon = 600
    top, mid, low = (70, 60, 130), (235, 120, 110), (255, 190, 120)
    for y in range(horizon):
        t = y / horizon
        c = lerp(top, mid, t / 0.6) if t < 0.6 else lerp(mid, low, (t - 0.6) / 0.4)
        px[y, :, :3] = [int(v) for v in c]
    sea_top, sea_low = (190, 110, 120), (40, 50, 100)
    for y in range(horizon, H):
        t = (y - horizon) / (H - horizon)
        px[y, :, :3] = [int(v) for v in lerp(sea_top, sea_low, t)]
    px[..., 3] = 255
    img = Image.fromarray(px, "RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # sun with soft glow, half under the horizon
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    sx, sy = 1260, horizon - 10
    for r, a in ((260, 40), (190, 60), (140, 90)):
        gd.ellipse((sx - r, sy - r, sx + r, sy + r), fill=rgba((255, 210, 140), a))
    glow = glow.filter(ImageFilter.GaussianBlur(40))
    img = Image.alpha_composite(img, glow)
    d = ImageDraw.Draw(img, "RGBA")
    d.pieslice((sx - 95, sy - 95, sx + 95, sy + 95), 180, 360, fill=rgba((255, 225, 150)))

    # far shore silhouette with domes and minarets (Istanbul skyline feeling)
    shore = (110, 60, 100)
    pts = [(0, horizon)]
    x = 0
    while x < W:
        pts.append((x, horizon - random.randint(8, 30)))
        x += random.randint(40, 90)
    pts += [(W, horizon), (0, horizon)]
    d.polygon(pts, fill=rgba(shore))
    for cx, r in ((300, 46), (520, 34), (1650, 40)):
        d.pieslice((cx - r, horizon - 30 - r, cx + r, horizon - 30 + r), 180, 360, fill=rgba(shore))
        d.rectangle((cx - r, horizon - 32, cx + r, horizon), fill=rgba(shore))
        for mx in (cx - r - 28, cx + r + 28):
            d.rectangle((mx - 5, horizon - 30 - r - 70, mx + 5, horizon), fill=rgba(shore))
            d.polygon([(mx - 7, horizon - 30 - r - 70), (mx + 7, horizon - 30 - r - 70),
                       (mx, horizon - 30 - r - 100)], fill=rgba(shore))

    # sun reflection on the sea
    for i in range(26):
        y = horizon + 12 + i * 15
        w = 170 - i * 4 + random.randint(-20, 20)
        d.rounded_rectangle((sx - w // 2, y, sx + w // 2, y + 5), 3, fill=rgba((255, 215, 150), 150 - i * 4))
    for _ in range(70):
        x, y = random.randint(0, W), random.randint(horizon + 20, H - 60)
        d.line((x, y, x + random.randint(20, 60), y), fill=rgba((255, 200, 180), 60), width=2)

    # cafe railing in front of the sea
    rail_y = 760
    d.rectangle((0, rail_y, W, rail_y + 16), fill=rgba((60, 35, 40)))
    for x in range(20, W, 70):
        d.rectangle((x, rail_y + 16, x + 10, H), fill=rgba((60, 35, 40), 230))
    d.rectangle((0, rail_y + 120, W, rail_y + 130), fill=rgba((60, 35, 40)))

    # string lights across the top
    for row, (y0, sag) in enumerate(((40, 90), (10, 60))):
        prev = None
        for i in range(0, 41):
            x = i * W / 40
            y = y0 + sag * math.sin(math.pi * i / 40)
            if prev:
                d.line((prev[0], prev[1], x, y), fill=rgba((40, 30, 40)), width=3)
            prev = (x, y)
            if i % 2 == row % 2:
                col = random.choice([(255, 220, 140), (255, 180, 120), (255, 240, 200)])
                d.ellipse((x - 16, y - 4, x + 16, y + 28), fill=rgba(col, 60))
                d.ellipse((x - 7, y + 4, x + 7, y + 20), fill=rgba(col))
    return img


# ---------------------------------------------------------------- Mohi
def make_mohi(mouth_open=False):
    # Mohi: Uzbek look, fair skin, blue eyes, green hijab. mouth_open=True is the talking frame.
    S = 2  # draw at 2x, then shrink for smooth edges
    W, H = 640 * S, 840 * S
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    k = lambda *v: tuple(int(x * S) for x in v)
    P = lambda x, y: (int(x * S), int(y * S))

    hijab = (104, 156, 118)      # sage green
    hijab_dk = (74, 121, 90)
    hijab_hi = (146, 194, 152)
    skin = (250, 226, 210)       # fair
    skin_sh = (234, 198, 180)
    top = (236, 228, 214)        # cream sweater under the hijab
    top_sh = (205, 194, 176)
    brow = (70, 45, 35)
    iris = (70, 140, 210)        # blue eyes
    iris_dk = (35, 85, 150)

    # sweater / body (bottom is hidden by the table)
    d.rounded_rectangle(k(110, 560, 530, 900), 130 * S, fill=rgba(top))
    d.line(k(205, 690, 205, 860), fill=rgba(top_sh), width=6 * S)
    d.line(k(435, 690, 435, 860), fill=rgba(top_sh), width=6 * S)

    # hijab: back of the head, then the drape over the shoulders and chest
    d.ellipse(k(170, 90, 470, 430), fill=rgba(hijab))
    d.polygon([P(175, 300), P(150, 520), P(140, 640), P(230, 700), P(320, 720),
               P(410, 700), P(500, 640), P(490, 520), P(465, 300)], fill=rgba(hijab))
    # folds in the drape
    for pts in (((200, 470), (215, 560), (240, 670)), ((440, 470), (425, 560), (400, 670)),
                ((320, 600), (318, 650), (322, 712))):
        d.line([P(*p) for p in pts], fill=rgba(hijab_dk), width=5 * S, joint="curve")

    # face (a round face with soft, wide cheekbones)
    d.ellipse(k(218, 175, 422, 440), fill=rgba(skin))
    # face opening edge of the hijab (frames the face)
    d.arc(k(205, 160, 435, 455), 0, 360, fill=rgba(hijab_hi), width=12 * S)
    d.arc(k(196, 150, 444, 466), 200, 340, fill=rgba(hijab_dk), width=6 * S)
    # chin wrap under the face
    d.chord(k(218, 380, 422, 470), 20, 160, fill=rgba(hijab))
    d.arc(k(225, 395, 415, 462), 25, 155, fill=rgba(hijab_hi), width=5 * S)
    # small pin on the side of the hijab
    d.ellipse(k(418, 400, 432, 414), fill=rgba((240, 215, 140)))

    # eyebrows: dark, softly arched (dramatic lift)
    d.line([P(252, 262), P(272, 250), P(298, 256)], fill=rgba(brow), width=7 * S, joint="curve")
    d.line([P(342, 256), P(368, 250), P(388, 262)], fill=rgba(brow), width=7 * S, joint="curve")
    # almond-shaped eyes with blue irises
    for ex in (276, 364):
        d.ellipse(k(ex - 23, 286, ex + 23, 314), fill=rgba((255, 255, 255)))
        d.ellipse(k(ex - 12, 287, ex + 12, 313), fill=rgba(iris))
        d.ellipse(k(ex - 12, 287, ex + 12, 313), outline=rgba(iris_dk), width=2 * S)
        d.ellipse(k(ex - 5, 294, ex + 5, 306), fill=rgba((20, 25, 40)))
        d.ellipse(k(ex - 1, 291, ex + 5, 297), fill=rgba((255, 255, 255)))
        d.arc(k(ex - 25, 283, ex + 25, 317), 185, 355, fill=rgba((30, 20, 20)), width=4 * S)
        d.line(k(ex + 22, 292, ex + 31, 284), fill=rgba((30, 20, 20)), width=3 * S)
        d.arc(k(ex - 22, 296, ex + 22, 318), 20, 160, fill=rgba(skin_sh), width=2 * S)
    # nose
    d.line([P(320, 318), P(315, 352), P(325, 355)], fill=rgba(skin_sh), width=4 * S, joint="curve")
    # rosy cheeks
    for bx in (258, 382):
        d.ellipse(k(bx - 26, 345, bx + 26, 370), fill=rgba((240, 140, 150), 85))
    # mouth
    if mouth_open:
        d.ellipse(k(298, 372, 342, 404), fill=rgba((150, 50, 65)))
        d.chord(k(302, 372, 338, 388), 180, 360, fill=rgba((255, 255, 255)))
        d.chord(k(306, 390, 334, 404), 0, 180, fill=rgba((215, 105, 115)))
    else:
        d.chord(k(298, 374, 342, 398), 0, 180, fill=rgba((200, 85, 100)))
        d.line(k(296, 381, 344, 381), fill=rgba((160, 60, 75)), width=3 * S)

    return img.resize((640, 840), Image.LANCZOS)


# ---------------------------------------------------------------- table
def make_table():
    W, H = 1920, 320
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    wood, wood_dk, wood_hi = (140, 85, 55), (95, 55, 35), (175, 115, 75)
    d.rectangle((0, 60, W, H), fill=rgba(wood))
    d.rectangle((0, 40, W, 70), fill=rgba(wood_hi))
    d.rectangle((0, 70, W, 82), fill=rgba(wood_dk))
    for y in range(110, H, 46):
        d.line((0, y, W, y + random.randint(-6, 6)), fill=rgba(wood_dk, 120), width=3)
    # Turkish tea glasses on saucers
    for gx in (1000, 1560):
        d.ellipse((gx - 60, 62, gx + 60, 86), fill=rgba((235, 235, 240)))
        d.polygon([(gx - 26, -60 + 70), (gx + 26, -60 + 70), (gx + 16, 70), (gx - 16, 70)],
                  fill=rgba((200, 60, 30), 220))
        d.polygon([(gx - 30, -64 + 70), (gx + 30, -64 + 70), (gx + 26, -50 + 70), (gx - 26, -50 + 70)],
                  fill=rgba((255, 255, 255), 120))
    # simit on a plate
    px_, py_ = 1290, 64
    d.ellipse((px_ - 110, py_ - 14, px_ + 110, py_ + 24), fill=rgba((245, 245, 245)))
    d.ellipse((px_ - 80, py_ - 30, px_ + 80, py_ + 14), fill=rgba((185, 110, 50)))
    d.ellipse((px_ - 34, py_ - 16, px_ + 34, py_ + 2), fill=rgba((245, 245, 245)))
    for _ in range(40):
        a = random.uniform(0, 2 * math.pi)
        r = random.uniform(45, 75)
        x, y = px_ + r * math.cos(a), py_ - 8 + r * 0.27 * math.sin(a)
        d.ellipse((x - 2, y - 1, x + 2, y + 1), fill=rgba((250, 235, 190)))
    # alpha edges: top 2 rows stay transparent (rule 8)
    arr = np.asarray(img).copy()
    arr[:2, :, 3] = 0
    return Image.fromarray(arr, "RGBA")


def write_meta(png, ppu, alignment, pivot):
    meta = png + ".meta"
    guid = None
    if os.path.exists(meta):  # keep the guid so scene references stay valid
        for line in open(meta, encoding="utf-8"):
            if line.startswith("guid:"):
                guid = line.split()[1]
    guid = guid or uuid.uuid4().hex
    sprite_id = uuid.uuid4().hex
    text = TEMPLATE.format(guid=guid, ppu=ppu, alignment=alignment,
                           px=pivot[0], py=pivot[1], sprite_id=sprite_id)
    with open(meta, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return guid


TEMPLATE = """fileFormatVersion: 2
guid: {guid}
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {{}}
  serializedVersion: 13
  mipmaps:
    mipMapMode: 0
    enableMipMap: 0
    sRGBTexture: 1
    linearTexture: 0
    fadeOut: 0
    borderMipMap: 0
    mipMapsPreserveCoverage: 0
    alphaTestReferenceValue: 0.5
    mipMapFadeDistanceStart: 1
    mipMapFadeDistanceEnd: 3
  bumpmap:
    convertToNormalMap: 0
    externalNormalMap: 0
    heightScale: 0.25
    normalMapFilter: 0
    flipGreenChannel: 0
  isReadable: 0
  streamingMipmaps: 0
  streamingMipmapsPriority: 0
  vTOnly: 0
  ignoreMipmapLimit: 0
  grayScaleToAlpha: 0
  generateCubemap: 6
  cubemapConvolution: 0
  seamlessCubemap: 0
  textureFormat: 1
  maxTextureSize: 2048
  textureSettings:
    serializedVersion: 2
    filterMode: 1
    aniso: 1
    mipBias: 0
    wrapU: 1
    wrapV: 1
    wrapW: 1
  nPOTScale: 0
  lightmap: 0
  compressionQuality: 50
  spriteMode: 1
  spriteExtrude: 1
  spriteMeshType: 1
  alignment: {alignment}
  spritePivot: {{x: {px}, y: {py}}}
  spritePixelsToUnits: {ppu}
  spriteBorder: {{x: 0, y: 0, z: 0, w: 0}}
  spriteGenerateFallbackPhysicsShape: 1
  alphaUsage: 1
  alphaIsTransparency: 1
  spriteTessellationDetail: -1
  textureType: 8
  textureShape: 1
  singleChannelComponent: 0
  flipbookRows: 1
  flipbookColumns: 1
  maxTextureSizeSet: 0
  compressionQualitySet: 0
  textureFormatSet: 0
  ignorePngGamma: 0
  applyGammaDecoding: 0
  swizzle: 50462976
  cookieLightType: 0
  platformSettings:
  - serializedVersion: 4
    buildTarget: DefaultTexturePlatform
    maxTextureSize: 2048
    resizeAlgorithm: 0
    textureFormat: -1
    textureCompression: 1
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    ignorePlatformSupport: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
  - serializedVersion: 4
    buildTarget: Standalone
    maxTextureSize: 2048
    resizeAlgorithm: 0
    textureFormat: -1
    textureCompression: 1
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    ignorePlatformSupport: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
  spriteSheet:
    serializedVersion: 2
    sprites: []
    outline: []
    customData:
    physicsShape: []
    bones: []
    spriteID: {sprite_id}
    internalID: 0
    vertices: []
    indices:
    edges: []
    weights: []
    secondaryTextures: []
    spriteCustomMetadata:
      entries: []
    nameFileIdTable: {{}}
  mipmapLimitGroupName:
  pSDRemoveMatte: 0
  userData:
  assetBundleName:
  assetBundleVariant:
"""

if __name__ == "__main__":
    jobs = [
        ("Cafe_Background", make_background(), 108, 0, (0.5, 0.5)),
        ("Mohi", make_mohi(), 120, 7, (0.5, 0)),
        ("Mohi_Talk", make_mohi(mouth_open=True), 120, 7, (0.5, 0)),
        ("Cafe_Table", make_table(), 108, 7, (0.5, 0)),
    ]
    for name, img, ppu, align, pivot in jobs:
        path = os.path.join(OUT, name + ".png")
        img.save(path)
        g = write_meta(path, ppu, align, pivot)
        print(name, img.size, "ppu", ppu, "guid", g)
    # folder meta
    fm = OUT + ".meta"
    if not os.path.exists(fm):
        with open(fm, "w", encoding="utf-8", newline="\n") as f:
            f.write("fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n"
                    "  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
                    % uuid.uuid4().hex)
    print("date art done")
