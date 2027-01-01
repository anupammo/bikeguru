# Wheelguru

Bike and scooter prices, specs and mileage for India, in English, Hindi and Bengali. Every price carries a source and the date it was checked.

Live: https://wheelguru.anupammondal.in

## How it works

Facts live in `data/`, one file per bike and per brand. A small Python script turns them into plain HTML in `public/`, which is the only folder that is published. There is nothing to install.

```bash
python3 tools/gen/validate.py --langs en,hi,bn   # check the data
python3 tools/gen/build.py                       # build public/
python3 tools/og/render.py                       # draw new or changed share images
python3 tools/gen/check.py                       # check links, tags, languages, old addresses
```

## Updating a price

1. Open `data/models/<bike>.json` and change `price`, the source's `seen` date and `checked`.
2. Run the four commands above and commit `data/` and `public/` together.

The data format and its rules are in [docs/DATA.md](docs/DATA.md).

## Moving to another domain

Steps are in [docs/LAUNCH.md](docs/LAUNCH.md).

`ads` in `site.json` turns AdSense on or off for every page, and the privacy policy follows it.

## Folders

| Folder | What it holds |
| --- | --- |
| `data/` | Prices, specs and text for bikes and brands |
| `data/upcoming.json` | Models announced or reported but not on sale. Plan for brands and models: `docs/CATALOGUE.md` |
| `static/` | CSS, JavaScript and fonts |
| `tools/gen/` | The page generator, page text and checks |
| `static/assets/img/` | Bike photos and brand logos kept from the first version of the site. A file named after a page (`yamaha-r-15.webp`) appears there by itself; delete the file and the page goes back to its drawing |
| `tools/gen/cat_text.py` | Text of the category pages |
| `tools/gen/seo_text.py`, `data/names.json` | Titles, headings, descriptions, comparison and list pages, names in Hindi and Bengali. Map: `docs/KEYWORDS.md` |
| `tools/og/shots.cjs` | Screenshots shown when the app is installed. Run while `public/` is being served, then build again |
| `tools/og/` | Share image and icon drawing |
| `verification/` | `ads.txt` and site verification files, copied unchanged |
| `docs/` | Data format, keyword map, launch steps and the list of old addresses |
| `public/` | The built site. Never edit it by hand |

The HTML pages, `images/`, `res/` and `misc/` in the top folder are the old site. They are not published.

Licensed under GPL-3.0. Inter and Noto Sans fonts are under the SIL Open Font License. Brand and model names belong to their owners.
