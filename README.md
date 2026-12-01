# 30DayMapChallenge

Maps and spatial illustrations by **Ming Cao**.

| Day | Work | View and reproduce |
|---|---|---|
| 01 / Points | NYC Changing Station Explorer | [Instructions](01/README.md) |
| 02 / Lines | Waterfront Walks | [Instructions](02/README.md) |
| 03 / Polygons | Inside the Park | [Instructions](03/README.md) |
| 04 / My Data | Clusters of Play | [Instructions](04/README.md) |
| 05 / Sight | Seeing New York from the Water | [Instructions](05/README.md) |
| 06 / Vintage | A Changing Harbor Edge | [PNG](06/outputs/a_changing_harbor_edge.png) · [JPG](06/outputs/a_changing_harbor_edge.jpg) · [Instructions](06/README.md) |
| 08 / Utopia | A City at Stroller Speed | [PNG](08/outputs/a_city_at_stroller_speed.png) · [JPG](08/outputs/a_city_at_stroller_speed.jpg) · [Notes](08/README.md) |
| 09 / Urban-Rural | A Landscape of Surnames | [PNG](09/outputs/top20_anchors/a_landscape_of_surnames_top20.png) · [Notes](09/README.md) |
| 10 / Prompting Only | Heritage Across East Asia | [Interactive map](docs/10/index.html) · [PNG](10/outputs/heritage_across_east_asia_symbols_a.png) · [Notes](10/README.md) |
| 11 / Senses: Sound | Where Sounds Ripple | [GIF](11/outputs/where_sounds_ripple.gif) · [PNG](11/outputs/where_sounds_ripple.png) · [JPG](11/outputs/where_sounds_ripple.jpg) · [Notes](11/README.md) |
| 12 / Power | The Shape of Wind | [January PNG](12/output/The_Shape_of_Wind_January.png) · [September PNG](12/output/The_Shape_of_Wind_September.png) · [Methods](12/METHODS.md) |
| 13 / Interactions | Where Night Comes From | [Project notes](13/README.md) · Local outputs withheld pending publication clearance |
| 14 / Borgesian Map | Atlas of Impossible Places | [GIF](14/outputs/atlas_of_impossible_places_camera_preview.gif) · [Notes](14/README.md) · [Methods](14/METHODS.md) |
| 16 / Collaborative Map | Why Are the Trains Late? | [Project notes](16/README.md) · [Personal collection](https://mingc404.github.io/30DayMapChallenge/#day-16) · [GIF](16/outputs/day16_njt_disruptions.gif) · [PNG](16/outputs/day16_njt_disruptions.png) |
| 21 / OpenStreetMap | Three Street Fabrics of Manhattan | [PNG](21/outputs/day21_three_street_fabrics_of_manhattan.png) · [Notes](21/README.md) · Local gallery entry prepared |
| 22 / Projections | The Pacific, Reprojected | [GIF](22/outputs/day22_the_pacific_reprojected.gif) · [Mercator PNG](22/outputs/day22_merc.png) · [Equal Earth PNG](22/outputs/day22_eqearth.png) · [Notes](22/README.md) |
| 23 / Senses: Taste | A Tasting Map of Tea | [GIF](23/outputs/day23_a_tasting_map_of_tea.gif) / [Static PNG](23/outputs/day23_a_tasting_map_of_tea.png) / [Notes](23/README.md) / [Personal collection](docs/index.html#day-23) |
| 24 / Network | Getting Home to Summit | [GIF](24/summit/outputs/getting_home_to_summit.gif) / [Static PNG](24/summit/outputs/getting_home_to_summit.png) / [Notes](24/README.md) / [Personal collection](docs/index.html#day-24) |
| 25 / Is This a Map? | Taiwan: Two Landscapes | [GIF](25/outputs/day25_taiwan_two_landscapes.gif) / [Elevation PNG](25/outputs/day25_elevation.png) / [Population PNG](25/outputs/day25_population.png) / [Notes](25/README.md) / [Personal collection](docs/index.html#day-25) |
| 26 / Water | Looking for the Falls | [GIF](26/enfield/outputs/looking_for_the_falls_enfield_preview.gif) / [Static PNG](26/enfield/outputs/looking_for_the_falls_enfield_overview.png) / [Notes](26/README.md) / [Personal collection](docs/index.html#day-26) |
| 27 / New Tool | Among the Giants | [GIF](27/outputs/among_the_giants_summit_mist.gif) / [Static PNG](27/outputs/among_the_giants_final.png) / [Notes](27/README.md) / [Personal collection](docs/index.html#day-27) |
| 28 / Senses: Feeling | The Wanderer | [GIF](28/the_wanderer.gif) / [Static PNG](28/the_wanderer.png) / [Notes](28/README.md) / [Personal collection](docs/index.html#day-28) |
| 29 / Raster | Nanjing, Layer by Layer | [GIF](29/outputs/nanjing_layer_by_layer.gif) / [Static PNG](29/outputs/nanjing_layer_by_layer_modern.png) / [Notes](29/README.md) / [Personal collection](docs/index.html#day-29) |
| 30 / Pen & Paper | Oilfield Childhood | [PNG](30/d30-oilfield-plan-sketch-v5.png) / [Notes](30/README.md) / [Personal collection](docs/index.html#day-30) |

Numbered folders contain each map's scripts and outputs. Shared original data, metadata and licenses are in `data_raw/`; generated web pages are in `docs/`. Each day's README identifies its sources and limits. Maps use NYC Open Data, OpenStreetMap, institutional collections and other credited sources; data timestamps do not imply current field verification.

To preview the public-safe collection, run `node scripts/serve_gallery.cjs` and open `http://127.0.0.1:8026/30DayMapChallenge/`. For the complete local Day 13 review, build and serve with `--local-preview`; see `docs/GALLERY.md`. Static PNG/JPG/GIF files can be viewed directly. Rendering dependencies are documented per day; local caches and temporary work directories are excluded from Git.

Third-party multilingual names and fields are preserved; see [language exceptions](docs/source_language_exceptions.md). `COMMIT_FILES.txt` lists the current proposed publication changes. No commit, push or deployment is performed by map renderers.

The collection is generated from `scripts/gallery_entries.json` with `node scripts/prepare_gallery.cjs`. Cover images open real interactive maps when available, otherwise full-size artwork. Day 07 remains unfinished and is omitted. Day 13 is present as a pending-release card; its restricted map and PNG are not in `docs/`. See [gallery maintenance](docs/GALLERY.md) and [review report](GALLERY_REVIEW.md).

The visual directory contains all 27 publicly illustrated works: a viewport-height-aware 9 × 3 desktop grid aligned with the title, and three columns on phones. Update the complete existing page with `node scripts/gallery_visual_index.cjs`; check desktop first-screen fit and mobile navigation with `node scripts/check_visual_index.cjs`. Thumbnail and final-cover crops are recorded in `scripts/gallery_crop_sources.json`.

Final LinkedIn cover: [1500 × 1050 PNG](outputs/linkedin/30daymapchallenge_2026_ming_cao_landscape.png). Rebuild with `25/.venv/Scripts/python.exe scripts/build_linkedin_landscape.py`; [cleanup audit](outputs/linkedin/cleanup.json).
