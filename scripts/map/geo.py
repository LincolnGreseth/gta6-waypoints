# Our own rough outline of Leonida, sketched by eye cell by cell against the 9 x 13 grid of Rockstar's
# printable map so pins line up. Coordinates are in "map units": 102 per grid square (918 x 1326),
# converted to the 900 x 1300 viewBox below. Not traced; deliberately low detail.
import json, math
F = 900/918
def V(pts): return [(x*F, y*F) for x, y in pts]
MAIN = V([
 (330,235),(372,205),(398,186),(415,165),(446,178),(470,170),(500,186),(520,178),(560,182),(590,204),(612,196),
 (636,222),(652,244),(690,286),(702,332),(686,352),(692,374),(712,400),(740,418),(752,440),(744,480),(728,520),
 (712,560),(704,590),(700,610),(690,640),(696,660),(708,690),(700,720),(704,756),(696,790),(668,830),
 (640,858),(612,880),(618,904),(606,930),(590,985),(562,1035),(536,1050),(516,1030),(506,1022),(484,1022),
 (470,1010),(446,1004),(432,988),(392,952),(370,946),(352,930),(346,920),(326,908),(306,876),(296,846),
 (278,816),(262,800),(250,770),(234,746),(228,724),(246,708),(236,690),(214,666),(214,640),(230,610),
 (208,580),(210,548),(196,510),(214,494),(236,482),(250,466),(266,444),(256,422),(274,412),(292,402),
 (288,372),(298,342),(296,312),(310,284)])
def blob(cx, cy, rx, ry, n=10, rot=0, seed=0):
    pts = []
    for i in range(n):
        a = 2*math.pi*i/n
        w = 1 + 0.18*math.sin(3*a + seed) + 0.1*math.cos(5*a + seed*2)
        x, y = rx*w*math.cos(a), ry*w*math.sin(a)
        c, s = math.cos(rot), math.sin(rot)
        pts.append((cx + x*c - y*s, cy + x*s + y*c))
    return V(pts)
ISLANDS = [
 blob(232,392,38,18,seed=1),            # Draper Island
 blob(214,330,26,9,rot=-.3,seed=2),     # Zephyr Islands
 blob(342,200,30,8,rot=-.5,seed=3),     # Featherstone Islands
 blob(528,142,26,12,seed=4),            # Hyde Island
 blob(492,160,16,7,seed=5),             # Saint Attaway Islands
 blob(598,178,26,12,rot=.4,seed=6),     # Frampton Islands
 blob(724,320,16,22,seed=7),            # Little Hardin Island
 blob(108,520,14,34,rot=.2,seed=8),     # Sandbars
 blob(150,578,22,10,seed=9),            # Crude Islands
 blob(135,720,10,70,rot=.12,seed=10),   # Belpoint
 blob(286,850,18,10,seed=11),           # Bobcat Key
 blob(180,1110,22,26,seed=12),          # Riquezas Keys
 blob(250,1140,50,44,seed=13),          # Southwind / Mile Zero
 blob(328,1128,18,7,seed=14),           # Permit Keys
 blob(413,1146,12,8,seed=15),           # Maroon Key
 blob(410,1190,30,8,rot=-.1,seed=16),   # Abismo Key
 blob(522,1110,40,10,rot=-.6,seed=17),   # Key Lento
 blob(576,1015,22,8,rot=-.9,seed=18),   # Shoeless Keys
 blob(638,975,10,26,rot=.3,seed=19),    # Corsair Key
 blob(765,836,40,10,rot=-.2,seed=20),   # Gloriana Key
 blob(690,862,24,9,seed=21),            # Catalan Key
 blob(820,795,24,26,seed=22),           # Dalton Island
 blob(762,742,34,14,seed=23),           # Port Vice City
 blob(738,684,14,11,seed=24),           # Starfish Island
 blob(712,610,10,8,seed=25),            # small bay keys
 blob(730,552,20,14,seed=26),           # Leaf Links
 blob(822,640,22,105,rot=.03,seed=27),  # Vice Beach barrier island
 blob(694,816,18,10,seed=28),           # Oceanarium islands
 blob(470,1162,16,6,rot=-.3,seed=29),   # keys along Route 1A
 blob(368,1162,14,6,seed=30),
]
KEYS_ROAD = V([(548,1046),(510,1112),(452,1150),(400,1168),(332,1152),(280,1150)])
LAKE = V([(520,370),(565,352),(606,380),(612,430),(590,470),(548,472),(520,440),(514,400)])
# Highways: our own simplified lines between towns, named as Rockstar's map numbers them.
ROADS = {
 "I-404": V([(286,500),(340,520),(420,560),(470,600),(520,660),(560,690),(610,690)]),
 "I-297": V([(300,420),(380,360),(470,345),(525,350),(560,330),(640,300)]),
 "I-97":  V([(690,300),(700,380),(700,470),(670,560),(640,640),(610,720),(600,800)]),
 "35":    V([(515,300),(512,385),(505,470),(508,560),(512,680),(520,780),(540,880),(548,960),(548,1046)]),
 "628":   V([(330,290),(380,290),(450,250),(545,215),(612,250)]),
 "183":   V([(270,712),(300,690),(345,640),(380,595),(400,520)]),
 "82":    V([(360,800),(400,770),(440,740),(500,730)]),
}
