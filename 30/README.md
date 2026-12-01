# Day 30 / Pen & Paper — Oilfield Childhood

By **Ming Cao**.

## Final artwork

[Owner-confirmed v5 PNG](d30-oilfield-plan-sketch-v5.png). The gallery publishes a byte-identical copy as `docs/assets/30/oilfield_childhood.png`; the image itself is unchanged. Attribution appears beside the artwork in the gallery.

## Gallery description

A memory map of growing up in the Huabei Oilfield. Pumpjacks stood in wheat fields, beside family housing compounds, and near parks. Schools, hospitals, and industrial sites were all part of the landscape I knew as a child.

## Sources and limits

The street grid, facility locations and relationships combine childhood memories; they are schematic, with no precise scale. The black-and-white drawing was developed with built-in image generation as a reference for redrawing with pen and paper. It is not a surveyed plan or a historical reconstruction.

- [Huabei Oilfield photo collection](https://www.sohu.com/a/407780669_120053872), published 2020: historic Huizhan Road, Huaxing housing, well sites and mineral-area parks. Individual photographs are not all dated.
- [Renqiu oilfield family account and well photographs](https://www.sohu.com/a/455388079_120523144), published 2021: pumpjack form and well-site surroundings.
- [Huabei Petrochemical panorama, Renqiu](https://m.bjnews.com.cn/detail/1750048190168062.html), published 2025: tank groups, process towers and pipe racks; publication year is not a confirmed photography date.
- [Thomas Pflaum, Duisburg-Bruckhausen](https://www.ruhrfoto.com/ruhrfoto09.html), 2010–2016 photographs: residential streets and industrial facilities in the same view.
- [Sumgait residential blocks, 1964, TASS photograph reproduced online](https://visualhistory.livejournal.com/1709548.html), and [Sumgait street photograph, 1959](https://russiainphoto.ru/photos/173518/): repeated housing and street-space relationships.
- The owner-uploaded *The Urban Factory* image guided overhead viewpoint, block scale and detail density. Its original file is not present in this checkout; it was not copied into the gallery.

Ruhr and Soviet examples are composition references only, not evidence of the planning origins of Huabei Oilfield. Some original image links could not be loaded during reference collection; source pages and captions were retained as links rather than claiming a complete visual survey. No third-party reference photograph is embedded in the gallery.

## Working inputs

`d30-oilfield-plan-sketch-v3.png` and `d30-oilfield-plan-sketch-v4.png` remain as edit inputs. The four `*prompt.txt` files preserve generation and editing instructions; `d30-v5-imagegen-prompt.txt` is the final edit prompt using v4. Image generation is not deterministic. The superseded v2 composition is not required by this edit chain and has been removed after a reference audit. The gallery uses only v5.

## Local gallery preparation

Run `node scripts/update_final_days.cjs`, then `node scripts/check_final_days.cjs` from the repository root. `gallery-entry.json` is the Day 30 entry; `scripts/gallery_entries.json` is the shared registry. No commit, push or deployment is performed.
