# Writes map-base-leonida.njk: our raster (leonida-base.webp) plus a crisp SVG layer of roads, town streets,
# runways, county labels and the 9 x 13 grid. Everything is drawn from geo.py and our own pin data.
import sys, json, math, random
sys.path.insert(0, '.')
import geo
OUT, PINS = sys.argv[1], sys.argv[2]
D = json.load(open(PINS)); P = {p['id']: (p['x']*9, p['y']*13) for p in D['pins']}
random.seed(11)
f = lambda v: f"{v:.1f}".rstrip('0').rstrip('.')

def cr(pts, k=6, closed=False):
    out = []; n = len(pts)
    rng = range(n) if closed else range(n-1)
    for i in rng:
        p0 = pts[i-1] if (closed or i > 0) else pts[0]
        p1, p2 = pts[i], pts[(i+1) % n]
        p3 = pts[(i+2) % n] if (closed or i+2 < n) else pts[-1]
        for t in [j/k for j in range(k)]:
            t2, t3 = t*t, t*t*t
            out.append(tuple(0.5*((2*p1[j]) + (-p0[j]+p2[j])*t + (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2 + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0, 1)))
    if not closed: out.append(pts[-1])
    return out
def d(pts, closed=False): return "M" + " ".join(f"{f(x)} {f(y)}" for x, y in pts) + ("Z" if closed else "")

# ---- land clip (smoothed outline), so streets stop at the coast
clip = "".join(d(cr(p, closed=True), True) for p in [geo.MAIN] + geo.ISLANDS)

# ---- minor roads: link every town and landmark to its nearest neighbour or highway (a spanning tree)
REGION = {'vice-city', 'grassrivers', 'mount-kalaga-national-park', 'leonida-keys', 'port-gellhorn', 'ambrosia'}
nodes = [P[p['id']] for p in D['pins'] if p['category'] in ('place', 'landmark') and p['id'] not in REGION
         and p['id'] not in ('lake-leonida', 'leaf-links', 'mile-zero-air-station', 'vice-beach', 'key-lento', 'southwind', 'draper-island')]
hw = [pt for name, line in geo.ROADS.items() for pt in cr(line)]
dist = lambda a, b: math.hypot(a[0]-b[0], a[1]-b[1])
minor = []
seen = set()
def link(a, b):
    key = tuple(sorted([a, b]))
    if key in seen or dist(a, b) < 3: return
    seen.add(key)
    mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2
    nx, ny = -(b[1]-a[1]), b[0]-a[0]; L = math.hypot(nx, ny) or 1
    bend = random.uniform(-.15, .15)*dist(a, b)
    minor.append(cr([a, (mx + nx/L*bend, my + ny/L*bend), b], k=6))
for n in nodes:
    link(n, min(hw, key=lambda c: dist(n, c)))                   # every town reaches a highway
    for m in sorted((m for m in nodes if m != n), key=lambda m: dist(n, m))[:2]:
        if dist(n, m) < 120: link(n, m)                          # and its two nearest neighbours

# ---- town streets: a small skewed grid around each town; a big one for Vice City, Vice Beach and Port Gellhorn
def grid(cx, cy, rx, ry, step, ang):
    c, s = math.cos(ang), math.sin(ang); segs = []
    R = max(rx, ry)
    k = int(R/step) + 1
    for i in range(-k, k+1):
        for horiz in (0, 1):
            pts = []
            for j in range(-k*4, k*4+1):
                u, v = (j*step/4, i*step) if horiz else (i*step, j*step/4)
                x, y = cx + u*c - v*s, cy + u*s + v*c
                inside = ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1 - random.random()*0.12
                if inside: pts.append((x, y))
                elif len(pts) > 1: segs.append(pts); pts = []
                else: pts = []
            if len(pts) > 1: segs.append(pts)
    return "".join("M" + " ".join(f"{f(x)} {f(y)}" for x, y in (sg[0], sg[-1])) for sg in segs)
streets = []
streets.append(grid(624, 700, 68, 132, 6, .26))     # Vice City
streets.append(grid(806, 640, 12, 92, 5, .03))       # Vice Beach
streets.append(grid(262, 462, 30, 34, 5.5, -.2))     # Port Gellhorn
streets.append(grid(504, 462, 26, 22, 5.5, .1))      # Ambrosia
for p in D['pins']:
    if p['category'] == 'place' and p['id'] not in REGION | {'leonida-keys', 'vice-beach'}:
        x, y = P[p['id']]; streets.append(grid(x, y, 11, 9, 4.2, random.uniform(-.4, .4)))

# ---- runways
def runway(cx, cy, l, w, ang):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(-l/2, -w/2), (l/2, -w/2), (l/2, w/2), (-l/2, w/2)]
    return d([(cx + u*c - v*s, cy + u*s + v*c) for u, v in pts], True)
ax, ay = P['vice-city-international-airport']; mx_, my_ = P['mile-zero-air-station']
runways = runway(ax, ay-6, 46, 3.2, -.12) + runway(ax+4, ay+6, 40, 3.2, -.12) + runway(ax-2, ay, 30, 2.6, 1.2) + runway(mx_, my_, 34, 3, .35)

# ---- highway shields at a point along each line
shields = []
for name, line in geo.ROADS.items():
    pts = cr(line); x, y = pts[len(pts)//2]
    label = name.replace('I-', '')
    w = 9 + 5.2*len(label)
    cls = 'mt__sh mt__sh--i' if name.startswith('I-') else 'mt__sh'
    shields.append(f'<g class="{cls}" transform="translate({f(x)} {f(y)})"><rect x="{f(-w/2)}" y="-7.5" width="{f(w)}" height="15" rx="4"/><text y="4.2">{label}</text></g>')

highways = "".join(d(cr(line)) for line in geo.ROADS.values())
keys = d(cr(geo.KEYS_ROAD))
minor_d = "".join(d(m) for m in minor)

counties = [("Lummox", 449, 236), ("Kelly", 368, 528), ("Leonard", 640, 452), ("Vice-Dale", 560, 800), ("Mariana", 440, 900)]
county = "".join(f'<text x="{x}" y="{y}">{n}</text>' for n, x, y in counties)
gl = "".join(f'<line x1="{i*100}" y1="0" x2="{i*100}" y2="1300"/>' for i in range(1, 9)) + "".join(f'<line x1="0" y1="{j*100}" x2="900" y2="{j*100}"/>' for j in range(1, 13))
glab = "".join(f'<text x="{i*100+50}" y="22">{i+1}</text>' for i in range(9)) + "".join(f'<text x="14" y="{j*100+58}">{"ABCDEFGHIJKLM"[j]}</text>' for j in range(13))

svg = f'''{{#- Generated by our own script from geo.py and leonidaPlaces.json; edit those and re-run, not this file.
    Leonida drawn for GTA 6 Waypoints: the coast is our own outline, sketched square by square against the grid of
    Rockstar's printable map so pins line up (not traced), and the texture, roads and streets are our own rendering.
    No Rockstar artwork, map image, labels or icons are used. -#}}
<svg class="mt__base" viewBox="0 0 900 1300" preserveAspectRatio="none" aria-hidden="true" focusable="false">
  <defs><clipPath id="mt-land"><path d="{clip}"/></clipPath></defs>
  <image href="/assets/img/leonida-base.webp" x="0" y="0" width="900" height="1300" preserveAspectRatio="none"/>
  <g class="mt__grid">{gl}</g>
  <g clip-path="url(#mt-land)">
    <path class="mt__st" d="{"".join(streets)}"/>
    <path class="mt__rw" d="{runways}"/>
  </g>
  <path class="mt__rd" d="{minor_d}"/>
  <path class="mt__hw mt__hw--case" d="{highways}{keys}"/>
  <path class="mt__hw" d="{highways}{keys}"/>
  <g class="mt__shs">{"".join(shields)}</g>
  <g class="mt__county">{county}</g>
  <g class="mt__gl">{glab}</g>
</svg>
'''
open(OUT, 'w').write(svg)
print(OUT, len(svg))
