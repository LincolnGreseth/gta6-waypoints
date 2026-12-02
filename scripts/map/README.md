# Leonida base map

Our own drawing of Leonida for /map/. Nothing here comes from Rockstar's map image, art, labels or icons.

- `geo.py`: our rough outline, islands, lake and highways, sketched square by square against the 9 x 13 grid of
  Rockstar's printable map so pins line up. Not traced.
- `render.py`: draws the texture (water, terrain, wetlands, towns) to `src/assets/img/leonida-base.webp`.
- `overlay.py`: writes `src/_includes/partials/map-base-leonida.njk` (roads, streets, runways, labels, grid).

Both need Python 3 with numpy and Pillow (not part of the site build). From this folder:

    python3 render.py ../../src/assets/img/leonida-base.webp ../../src/_data/leonidaPlaces.json
    python3 overlay.py ../../src/_includes/partials/map-base-leonida.njk ../../src/_data/leonidaPlaces.json

The texture is random-seeded, so re-running gives the same image.
