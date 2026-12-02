# Content Pipeline

One input should produce three outputs: **site update → Shorts → email (if big).**

## 1. Intake: where new info comes from
**Pre-launch (monitor daily)**
- Rockstar Newswire and Rockstar's official socials → `Confirmed`
- Take-Two investor releases and earnings calls → `Confirmed`
- PlayStation / Xbox store listings → `Confirmed`
- Established outlets (IGN, GameSpot, Eurogamer, Dexerto, etc.) → `Reported`, naming the outlet
- Leakers and social posts → `Rumor` at most, and only if they're the story. **Never leaked material itself.**

**Post-launch**
- Lincoln's own play → `Confirmed` once verified in-game
- Patch notes → `Confirmed`
- Community discoveries → `Unverified — testing` until reproduced

## 2. Findings log
Everything found in-game goes into `content-ops/findings-log.md`, newest first:

```
## 2026-11-19 21:40
- What: [collectible / vehicle / money method / tip]
- Where: [region, landmark, map coords if we have them]
- How: [steps to get it]
- Numbers: [$ amount, time, count]
- Clip: raw/2026-11-19/clip-014.mp4  (timestamp 02:13)
- Verified: yes / needs retest
- Page: /collectibles/xxx/   Short: yes / no
```

## Clip naming
Every capture file maps back to a finding, so a Short or a guide screenshot can always be traced to the moment it was recorded.

- **Raw clips:** `raw/YYYY-MM-DD/clip-###.mp4`, numbered from `001` per day in recording order (launch night: `raw/2026-11-19/clip-001.mp4`, `clip-002.mp4`, …). Rename straight off the capture card or console share folder; don't keep the device's default names.
- **Screenshots:** `raw/YYYY-MM-DD/shot-###.png`, same numbering rules.
- **Log it:** every finding in `content-ops/findings-log.md` names the clip and the timestamp inside it: `raw/2026-11-19/clip-014.mp4 @ 02:13`. One clip can back several findings (several timestamps).
- **Exports:** OpusClip / CapCut exports keep the source in the filename: `raw/2026-11-19/exports/clip-014_02m13s_fast-money.mp4`. The Shorts script (`content-ops/shorts/…`) lists the same source under SOURCES, so every published Short points to a clip and a finding.
- **Site images:** when a frame goes on the site it's renamed by the image rule in `STYLE_GUIDE.md` (`gta-6-[topic]-[detail].webp`), and the guide's `sources:` keeps the clip reference.
- `raw/` is gitignored. Never commit clips or screenshots, and back them up off the console.

## 3. Turn findings into content
| Input | Site output | Shorts | Email |
|---|---|---|---|
| Rockstar announcement | Update `/everything-confirmed/` + news post | 1–2 (reaction, breakdown) | If major |
| New confirmed detail | Living page update | 1 | Weekly roundup |
| Launch-week finding | Guide page or map pin | 1–3 | Day-one / weekly |
| Patch | News post + update affected guides | 1 ("what changed") | Weekly |

## 4. Shorts script template
Save as `content-ops/shorts/YYYY-MM-DD-slug.md`:

```
# [Working title]
Page: /path/          Status: Confirmed / Reported / Rumor
Length: 20–40s

HOOK (0–2s, spoken + on-screen):
[Question or surprising fact; no graphic violence in first 7s]

BEATS:
1. [shot]  — VO: "..."   — Text: "..."
2. ...
3. ...

PAYOFF / ANSWER:

CTA: "Full map and list at gta6waypoints.com" (on-screen + pinned comment)

TITLE: GTA 6: [specific hook] (under 60 chars)
CAPTION: [1 line] + link
HASHTAGS: #GTA6 #GTAVI #Leonida + 1–2 topic-specific
THUMBNAIL/COVER: [frame], no gore, no Rockstar logo
SOURCES: [links]
```

## 5. Shorts rules
- "GTA 6" goes in the title, caption and on-screen text every time, so the algorithm groups us with other GTA 6 content.
- Commentary or analysis on everything. Never repost trailer clips without adding something.
- No graphic violence in the first 7 seconds or in thumbnails. No shock-value kill compilations.
- Cross-post the same edit to YouTube Shorts, TikTok and Instagram Reels without watermarks.
- Pin a comment with the page link.

## 6. Checklist data (checklist tool)
`src/_data/<name>.json`, rendered with `{% set cl = <name> %}{% include "partials/checklist-tool.njk" %}` (example: `checklistDemo.json`, page `/tools/checklist-demo/`, draft):
```json
{
  "id": "hidden-packages",                 // localStorage key wp-cl-<id>; never change once live
  "title": "GTA 6 hidden packages checklist",
  "categories": [
    { "id": "vice-city", "name": "Vice City",
      "items": [ { "id": "hp-001", "label": "Behind the lifeguard tower", "note": "Missable? no", "guide": "/collectibles/hidden-packages/#hp-001" } ] }
  ]
}
```
Item and category `id`s are permanent (they're what visitors' saved ticks point at). Add new items at the end; never reuse an id. Progress export/import is JSON `{ checklist, exported, items: [ids] }`.

## 7. Map pin data (map tool)
`src/_data/<name>.json`, rendered with `{% set pins = <name> %}{% include "partials/map-tool.njk" %}`. Live: `leonidaPlaces.json` on `/map/`. Demo: `pinsDemo.json`, page `/tools/map-demo/` (draft).
```json
{
  "id": "leonida",                          // localStorage key wp-map-<id>
  "base": "leonida",                        // our own schematic (map-base-leonida.njk); leave out for a neutral grid
  "trackFound": false,                      // false = a place finder; leave out for collectibles (found checkboxes)
  "checked": "2026-12-02",
  "source": { "name": "Rockstar Games: official Leonida map", "url": "https://www.rockstargames.com/VI/media" },
  "categories": [ { "id": "place", "name": "Regions and towns", "color": "#EE4B83" } ],
  "pins": [ { "id": "vice-city", "category": "place", "title": "Vice City", "x": 68.5, "y": 52.0,
              "grid": "G7", "county": "Vice-Dale County", "note": "Leonida's biggest city.",
              "status": "confirmed", "aliases": "VC", "guide": "/locations/" } ]
}
```
`x`/`y` are percentages (0–100) of the plot. The base is always our own drawing; never put pins on an image of the GTA 6 map from Rockstar, trailers, leaks or other fan sites.

Two kinds of pin can go live:
- **Named places** (towns, neighborhoods, landmarks): only names printed on Rockstar's official map. `grid` is the square on Rockstar's printable map (columns 1–9, rows A–M) where the name is printed, and `status` is `confirmed`, or `unverified` if we had to judge where it goes. Recheck the official map when Rockstar updates it and bump `checked`.
- **Things found in the game** (collectibles, stores, activities): copy each finding from `findings-log.md` (where + how verified) into a pin, with `verified` set to the date we checked it. These pins need a `verified` date to go live.

Never copy pins, coordinates or descriptions from other map sites, and never use leaked files.

## 8. Publishing checklist (site)
- [ ] Answer in the first two sentences
- [ ] Status badge, `updated:` date, sources
- [ ] Linked up to its hub and across to 2+ related pages
- [ ] Title and meta lengths OK
- [ ] Images compressed WebP with alt text
- [ ] Deployed → request indexing in Search Console
