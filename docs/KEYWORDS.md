# Which page answers which search

One page, one main search. Before adding a page, check that no row here already covers it. Patterns live in `tools/gen/seo_text.py`; `tools/gen/check.py` stops titles over 60 characters, descriptions over 155, and any repeated title, description or heading.

| Page | Main search (English) | Hindi | Bengali |
|---|---|---|---|
| Model with a mileage figure | {model} price, mileage | {model} की कीमत, माइलेज | {model} দাম, মাইলেজ |
| Model without one | {model} price, variants | {model} की कीमत | {model} দাম |
| Electric model (scooter or bike) | {model} price, range | {model} की कीमत, रेंज | {model} দাম, রেঞ্জ |
| Discontinued model | {model} specs, used | {model} बंद | {model} বন্ধ |
| Brand | {brand} bikes price list | {brand} बाइक की कीमत | {brand} বাইকের দাম |
| `/bikes-under-…` | bikes under ₹1, 1.5, 2 lakh | ₹1 लाख से कम की बाइक | 1 লাখ টাকার মধ্যে বাইক |
| `/electric-scooters` | electric scooter price list | इलेक्ट्रिक स्कूटर की कीमत | ইলেকট্রিক স্কুটারের দাম |
| `/ev` | electric bikes and scooters | इलेक्ट्रिक बाइक और स्कूटर | ইলেকট্রিক বাইক ও স্কুটার |
| `/electric-bikes` | electric bike price list | इलेक्ट्रिक बाइक की कीमत | ইলেকট্রিক বাইকের দাম |
| `/scooters` | petrol scooter price list | पेट्रोल स्कूटर की कीमत | পেট্রোল স্কুটারের দাম |
| `/bikes-by-type` | commuter / sports / cruiser bikes price list | कम्यूटर, स्पोर्ट्स, क्रूज़र बाइक | কমিউটার, স্পোর্টস, ক্রুজার বাইক |
| `/upcoming-bikes` | upcoming bikes, upcoming scooters | आने वाली बाइक | আসছে যেসব বাইক |
| `/125cc-bikes`, `/150cc-160cc-bikes`, `/350cc-bikes` | 125cc bikes, 150cc / 160cc bikes, 350cc bikes | 125cc बाइक | 125cc বাইক |
| `/bike-mileage-list` | bike mileage list | माइलेज के हिसाब से बाइक | মাইলেজ অনুযায়ী বাইক |
| `/bike-seat-height-list` | bike seat height | बाइक की सीट की ऊँचाई | বাইকের সিটের উচ্চতা |
| `/…-vs-…` (37 pages) | {a} vs {b} | {a} vs {b} | {a} vs {b} |
| `/compare-bikes` | compare bikes | बाइक की तुलना | বাইকের তুলনা |
| Calculators | bike loan EMI, bike fuel cost, electric vs petrol | बाइक लोन EMI, पेट्रोल खर्च | বাইক লোন EMI, পেট্রোল খরচ |
| `/faq-page` | ex-showroom vs on-road price | एक्स-शोरूम और ऑन-रोड कीमत में अंतर | এক্স-শোরুম ও অন-রোড দামের পার্থক্য |

Rules
- Say "on-road price", "best" or "all models" in a title only if the page can back it up. Today it cannot.
- No city pages, and no comparison page without its own written "which one suits whom" text in three languages.
- Names in Hindi and Bengali script are in `data/names.json`. Each goes in the main heading once, next to the official name.
- Months and years in titles come from the date the price was checked, so a title never looks fresher than the price.
- Never commit search or analytics numbers here. This repository is public.
