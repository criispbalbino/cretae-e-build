import subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_S = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"

# (start, end, scene, caption lines)
SCENES = [
    (0.0, 3.0, "hook", None),
    (3.0, 4.1, "natal", ["NO NATAL."]),
    (4.1, 5.2, "reveillon", ["NO RÉVEILLON."]),
    (5.2, 6.3, "virada", ["NA VIRADA."]),
    (6.3, 7.3, "dia1", ["NO DIA 1º."]),
    (7.3, 99, "final", ["E NO RESTO", "DO ANO TAMBÉM."]),
]
HOOK = ["\u201cVocês abrem no Natal", "e no Ano Novo?\u201d"]

rng = np.random.default_rng(7)
SNOW = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 7), rng.uniform(120, 320), rng.uniform(0, 6.28)) for _ in range(260)]
CONF = [(rng.uniform(0, W), rng.uniform(-H, H), rng.uniform(8, 18), rng.uniform(250, 520), rng.uniform(0, 6.28),
         [(255, 205, 70), (255, 235, 160), (240, 240, 245), (215, 170, 60)][rng.integers(0, 4)]) for _ in range(170)]
SPARK = [(rng.uniform(60, W - 60), rng.uniform(200, 1300), rng.uniform(0, 6.28), rng.uniform(14, 34)) for _ in range(40)]
# fireworks: (t0 relative to scene, x, y, color)
FW = [(-0.2, 260, 300, (255, 90, 130)), (0.05, 830, 280, (255, 210, 90)), (0.3, 560, 230, (130, 200, 255)), (0.55, 300, 330, (190, 255, 150)), (0.7, 800, 330, (255, 160, 220))]
FW_P = [[(rng.uniform(0, 6.28), rng.uniform(150, 230)) for _ in range(46)] for _ in FW]


def scene_at(t):
    for s in SCENES:
        if s[0] <= t < s[1]:
            return s
    return SCENES[-1]


def vignette():
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1 - 0.35 * np.clip(d - 0.55, 0, None) ** 1.4, 0.55, 1)[..., None].astype(np.float32)
VIG = vignette()


def glow_layer(draw_fn, blur):
    core = Image.new("RGB", (W, H))
    draw_fn(ImageDraw.Draw(core))
    small = core.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur / 4))
    g = np.asarray(small.resize((W, H), Image.BILINEAR), np.float32)
    return np.asarray(core, np.float32), g


def natal(img, lt, t):
    img = img * np.array([1.07, 0.97, 0.86], np.float32) * VIG
    def strands(d, big):
        for k, (y0, sag, off) in enumerate([(205, 120, 0), (330, 95, 35)]):
            pts = [(x, y0 + sag * (1 - ((x - W / 2) / (W / 2)) ** 2)) for x in range(-20, W + 40, 10)]
            if not big:
                d.line(pts, fill=(25, 45, 25), width=4)
            cols = [(255, 45, 45), (60, 235, 100), (255, 200, 70), (255, 240, 210)]
            for i, x in enumerate(range(off, W + 20, 72)):
                y = y0 + sag * (1 - ((x - W / 2) / (W / 2)) ** 2) + 14
                tw = 0.55 + 0.45 * math.sin(t * 9 + i * 1.7 + k)
                c = tuple(int(v * tw) for v in cols[(i + k) % 4])
                r = 30 if big else 11
                d.ellipse([x - r, y - r, x + r, y + r * 1.25], fill=c)
    core, g = glow_layer(lambda d: strands(d, True), 36)
    lay = Image.new("RGB", (W, H)); strands(ImageDraw.Draw(lay), False)
    lay = np.asarray(lay, np.float32)
    mask = lay.max(axis=2, keepdims=True) > 0
    img = np.where(mask, lay, img) + g * 1.4
    snow = Image.new("L", (W, H)); d = ImageDraw.Draw(snow)
    for x, y, r, v, ph in SNOW:
        yy = (y + v * t) % H; xx = x + 25 * math.sin(t * 1.5 + ph)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=235)
    s = np.asarray(snow.filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
    return img * (1 - s) + 255 * s


def reveillon(img, lt, t):
    img = (img * np.array([1.06, 1.03, 0.94], np.float32) + 18) * VIG
    conf = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(conf)
    for x, y, sz, v, ph, c in CONF:
        yy = (y + v * (t - 3)) % (H + 100) - 50; xx = x + 30 * math.sin(t * 2 + ph)
        a = t * 5 + ph; w2 = sz * abs(math.cos(a)) + 2; h2 = sz * 0.55
        ca, sa = math.cos(ph + t), math.sin(ph + t)
        pts = [(xx + px * ca - py * sa, yy + px * sa + py * ca) for px, py in [(-w2, -h2), (w2, -h2), (w2, h2), (-w2, h2)]]
        d.polygon(pts, fill=c + (255,))
    ca = np.asarray(conf, np.float32); al = ca[..., 3:] / 255
    img = img * (1 - al) + ca[..., :3] * al
    def stars(dr):
        for x, y, ph, s in SPARK:
            k = max(0, math.sin(t * 7 + ph)) ** 3
            if k < 0.05: continue
            L = s * k * 1.6
            dr.line([(x - L, y), (x + L, y)], fill=(255, 240, 190), width=3)
            dr.line([(x, y - L), (x, y + L)], fill=(255, 240, 190), width=3)
    core, g = glow_layer(stars, 16)
    return img + core * 0.9 + g * 2.0


def virada(img, lt, t):
    base = img * np.array([0.26, 0.30, 0.48], np.float32) * VIG
    light = np.zeros(3, np.float32)
    def bursts(dr):
        for (t0, cx, cy, col), parts in zip(FW, FW_P):
            age = lt - t0
            if age < 0 or age > 0.9: continue
            fade = (1 - age / 0.9) ** 1.5
            c = tuple(int(v * fade) for v in col)
            for ang, sp in parts:
                pos = []
                for a in (max(0, age - 0.12), age):
                    r = sp * (1 - math.exp(-4.5 * a))
                    pos.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r + 120 * a * a))
                dr.line(pos, fill=c, width=5)
                x, y = pos[1]
                dr.ellipse([x - 5, y - 5, x + 5, y + 5], fill=tuple(min(255, v + 60) for v in c))
            light[:] += np.array(col, np.float32) / 255 * fade * 0.35
    core, g = glow_layer(bursts, 30)
    return base + img * light * 0.55 + core + g * 1.6


def dia1(img, lt, t):
    sh = int(28 + 18 * math.sin(lt * 9))
    ghost = np.roll(img, sh, axis=1)
    g = img * 0.62 + ghost * 0.38
    gray = g.mean(axis=2, keepdims=True)
    g = (g * 0.55 + gray * 0.45) * 1.18 + 38
    p = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))
    return np.asarray(p, np.float32)


FX = {"natal": natal, "reveillon": reveillon, "virada": virada, "dia1": dia1}


def text_layer(lines, font_path, size, cy, upper=True):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(font_path, size)
    lh = int(size * 1.08)
    y = cy - lh * len(lines) / 2
    boxes = []
    for ln in lines:
        w = d.textlength(ln, font=f)
        boxes.append(((W - w) / 2, y, ln)); y += lh
    sh = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(sh)
    for x, y, ln in boxes:
        sd.text((x, y + 4), ln, font=f, fill=(0, 0, 0, 210), stroke_width=6 if upper else 3, stroke_fill=(0, 0, 0, 210))
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    for x, y, ln in boxes:
        d.text((x, y), ln, font=f, fill=(255, 255, 255, 255), stroke_width=3 if upper else 1, stroke_fill=(20, 20, 20, 255))
    return Image.alpha_composite(sh, lay)


TXT = {"hook": text_layer(HOOK, FONT_S, 70, 1080, upper=False)}
for s in SCENES[1:]:
    TXT[s[2]] = text_layer(s[3], FONT_B, 100 if len(s[3]) == 1 else 92, 1380)

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-t", "9", "-i", SRC, "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", str(FPS), "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-t", "9", "-i", SRC, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = n / FPS
    s = scene_at(t)
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
    if s[2] in FX:
        img = FX[s[2]](img, t - s[0], t)
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    fr = Image.alpha_composite(fr, TXT[s[2]])
    enc.stdin.write(fr.convert("RGB").tobytes())
    n += 1
enc.stdin.close(); enc.wait()
print("frames", n)
