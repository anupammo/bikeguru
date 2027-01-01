# Brand and model plan

What the site covers, what was added on 1 January 2027, and what comes next. Facts live in `data/`; this page is only the plan.

## Categories
| Page | What goes in it |
| --- | --- |
| `/bikes-by-type` | Petrol motorcycles by type: commuter, naked, sports, roadster, cruiser, adventure |
| `/scooters` | Petrol scooters |
| `/electric-scooters`, `/electric-bikes` | Electric price lists |
| `/ev` | The electric category: both lists in short, electric brands, electric models to come, savings calculator |
| `/upcoming-bikes` | Announced or reported, not yet delivered |

A model enters a category by itself, from `segment` and `fuel` in its brand file. Nothing is sorted by hand.

## Brands
| Group | Brands |
| --- | --- |
| Had before | Yamaha, Royal Enfield, TVS, Bajaj, Hero, Honda, Suzuki, KTM, Jawa, Yezdi, BMW, Ather, Ola |
| Added, petrol | Triumph, Harley-Davidson, Kawasaki, Ducati, Aprilia, Vespa, BSA, Husqvarna, Benelli, Keeway |
| Added, electric | Vida, Ampere, River, Simple Energy, BGauss, Revolt, Ultraviolette, Oben, Matter, Kinetic, Kinetic Green |
| Only in Upcoming | VinFast, Norton, Italjet, Piaggio |
| Looked at, left out | CFMoto (India launch on hold), PURE EV (prices found, no evidence of volume yet) |

The Triumph Speed 400 and Harley-Davidson X440 moved from the Bajaj and Hero pages to their own brands. Their addresses did not change.

## Next, in this order
1. **Settle the disputed electric prices.** Vida, Chetak and TVS Orbiter differ most between price sites. Read the maker's own page or ask a dealer, then drop the second figure.
2. **Full pages for the biggest sellers we only list:** Honda Activa 110, TVS Jupiter, Suzuki Access 125, TVS iQube, Bajaj Chetak, Vida VX2, Honda Shine 125, Bajaj Pulsar 125, Hero HF Deluxe.
3. **Comparison pages** once both models have a page: iQube vs Chetak, Activa vs Jupiter.
4. **Logos or photos** for the added brands, only with permission to use them.
5. **Not settled:** KTM 890, 1290 and 1390 models (KTM lists them, the press says discontinued), Honda CB500, Rebel 500 and XR300L (pre-book), Aprilia SR Storm 125.

## Upkeep
- Monthly: read the launch news again and move models that have gone on sale into their brand file.
- Every 90 days at most: check every price again. `validate.py` warns when either is due.
