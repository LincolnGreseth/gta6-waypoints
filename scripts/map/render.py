# Renders our own texture for the Leonida base map from geo.py (outline) and our pin data.
import sys, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '.')
import geo
OUT, PINS = sys.argv[1], sys.argv[2]
S = float(__import__("os").environ.get("S", "2"))   # pixels per viewBox unit
W, H = int(900*S), int(1300*S)
rng = np.random.default_rng(7)
D = json.load(open(PINS)); P = {p['id']: (p['x']*9, p['y']*13) for p in D['pins']}

def cr(pts, k=8):
    out = []; n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[i-1], pts[i], pts[(i+1) % n], pts[(i+2) % n]
        for t in np.linspace(0, 1, k, endpoint=False):
            t2, t3 = t*t, t*t*t
            out.append(tuple(0.5*((2*p1[j]) + (-p0[j]+p2[j])*t + (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2 + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0, 1)))
    return out
def mask(polys, ss=3):
    im = Image.new('L', (W*ss, H*ss), 0); d = ImageDraw.Draw(im)
    for poly in polys: d.polygon([(x*S*ss, y*S*ss) for x, y in cr(poly)], fill=255)
    return np.asarray(im.resize((W, H), Image.LANCZOS), dtype=np.float32)/255
def noise(scale, octaves=5, persist=.55):
    acc = np.zeros((H, W), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        gw, gh = max(2, int(W/scale*2**o)), max(2, int(H/scale*2**o))
        g = Image.fromarray((rng.random((gh, gw))*255).astype(np.uint8))
        acc += amp*np.asarray(g.resize((W, H), Image.BICUBIC), np.float32)/255; tot += amp; amp *= persist
    return acc/tot
def blur(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r*S)), np.float32)/255
def ell(cx, cy, rx, ry, soft=1.0):
    yy, xx = np.mgrid[0:H, 0:W]; d = ((xx/S-cx)/rx)**2 + ((yy/S-cy)/ry)**2
    return np.clip((1.0 - d)/soft, 0, 1)
def mix(a, b, t): return a*(1-t[..., None]) + b*t[..., None]
C = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)

n1, n2, n3 = noise(160), noise(40, 4), noise(10, 3)
nc = noise(22, 4); nb = noise(90, 3)
def rough(m, amt, big=0.0):   # break up a smooth outline into an irregular coast
    m = np.clip((blur(m, 10) - 0.5 + (nb - 0.5)*big)*6 + 0.5, 0, 1) if big else m
    return np.clip((blur(m, 3) - 0.5 + (nc - 0.5)*amt)*9 + 0.5, 0, 1)
land = np.maximum(rough(mask([geo.MAIN]), 0.9, 1.1), rough(mask(geo.ISLANDS), 0.7))
lake = rough(mask([geo.LAKE]), 0.6, 0.9)
land = land*(1-lake)
# water: deep sea, lighter shallows along every coast, a little swell texture
shallow = np.clip(blur(land, 26)*1.8, 0, 1)
reef = np.clip(blur(land, 9)*2.2, 0, 1)
water = mix(np.broadcast_to(C('#0b1520'), (H, W, 3)).copy(), C('#14303f'), shallow)
water = mix(water, C('#1d4a57'), reef*0.75)
water += ((n2-.5)*10)[..., None]
# land: height (higher in the north and around Mount Kalaga), hillshade, colour by height and wetness
yy, xx = np.mgrid[0:H, 0:W]; vy, vx = yy/S, xx/S
height = blur(n1*0.75 + n2*0.25, 2)
height *= np.clip(1.2 - vy/650, 0.15, 1.2) + blur(ell(450, 290, 190, 150, 1.0)**1.5, 40)*0.9
gy, gx = np.gradient(height*60)
shade = np.clip(0.92 + (-gx*0.7 - gy*0.7)*1.1, 0.6, 1.25)
wet = np.clip(ell(400, 880, 190, 130, .8) + ell(432, 618, 60, 45, .8) + ell(480, 960, 90, 60, .8) + ell(610, 900, 60, 70, .9), 0, 1)
wet = blur(np.clip((blur(wet, 30) - 0.25 + (n2 - 0.5)*1.2)*2.2, 0, 1), 6)
dry = mix(np.broadcast_to(C('#2d3a2c'), (H, W, 3)).copy(), C('#38452f'), np.clip(n2*1.3-.2, 0, 1))
dry *= (0.94 + (n3-.5)*0.18)[..., None]
dry = mix(dry, C('#4a4a3c'), np.clip((height-.75)*2.2, 0, 1))          # bare high ground
swamp = mix(np.broadcast_to(C('#1f3328'), (H, W, 3)).copy(), C('#2b4632'), n3)
ground = mix(dry, swamp, wet)
chan = np.clip(1 - np.abs(nc - 0.5)/0.025, 0, 1)
pools = np.clip(np.clip((n3 - 0.62)*6, 0, 1)*np.clip((n2-.45)*4, 0, 1) + chan*0.9, 0, 1)*wet
ground = mix(ground, C('#18333d'), pools)
ground *= shade[..., None]
# towns: grey urban blobs with a faint street grid
urban = np.zeros((H, W), np.float32)
big = {'vice-city': (630, 700, 95, 150), 'port-gellhorn': (268, 470, 34, 40), 'ambrosia': (505, 465, 32, 28),
       'hamlet': (515, 895, 34, 30), 'capri': (250, 692, 26, 22), 'vice-beach': (808, 640, 14, 95),
       'waning-sands': (690, 430, 28, 30), 'belville': (603, 514, 30, 26), 'millport': (608, 296, 26, 22)}
for k, (cx, cy, rx, ry) in big.items(): urban = np.maximum(urban, ell(cx, cy, rx, ry, .8))
for p in D['pins']:
    if p['category'] == 'place' and p['id'] not in big and p['id'] != 'leonida-keys':
        x, y = P[p['id']]; urban = np.maximum(urban, ell(x, y, 9, 8, .9)*0.6)
urban = np.clip((blur(urban, 4)*1.3 + (nc - 0.5)*1.1 + (n3-.5)*0.3 - 0.4)*3.5, 0, 1)*land
grid = ((np.abs(((xx*0.96 + yy*0.28) % (4*S)) - 2*S) < .45) | (np.abs(((yy*0.96 - xx*0.28) % (4*S)) - 2*S) < .45)).astype(np.float32)
city = mix(np.broadcast_to(C('#393b42'), (H, W, 3)).copy(), C('#4b4d55'), grid*0.6)
city *= (0.92 + (n3-.5)*0.35)[..., None]
ground = mix(ground, city, urban*0.95)
# sand on the coast: a thin rim, wider on the east-coast beaches
rim = np.clip(land - blur(land, 1.6)*1.0, 0, 1)*3
beach = np.clip(rim*(0.35 + 0.65*(vx > 690)), 0, 1)
ground = mix(ground, C('#8a8061'), beach*0.7)
img = mix(water, ground, land)
lakec = mix(np.broadcast_to(C('#14303f'), (H, W, 3)).copy(), C('#1d4a57'), np.clip(blur(1-lake, 6)*1.5, 0, 1))
img = mix(img, lakec, lake)
# vignette, then save
vig = np.clip(1.08 - (((vx-450)/600)**2 + ((vy-650)/800)**2)*0.35, .75, 1.05)
img = np.clip(img*vig[..., None], 0, 255).astype(np.uint8)
Image.fromarray(img).save(OUT, 'WEBP', quality=72, method=6)
print(OUT, W, H)
