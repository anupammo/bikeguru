# Brand and model plan

What the site covers, what was added on 1 and 2 January 2027, and what comes next. Facts live in `data/`; this page is only the plan.

## Categories
| Page | What goes in it |
| --- | --- |
| `/bikes-by-type` | Petrol motorcycles by type: commuter, naked, sports, roadster, cruiser, adventure |
| `/scooters` | Petrol scooters |
| `/electric-scooters`, `/electric-bikes` | Electric price lists |
| `/ev` | The electric category: both lists in short, electric brands, electric models to come, savings calculator |
| `/upcoming-bikes` | Announced or reported, not yet delivered |

A model enters a category by itself, from `segment` and `fuel` in its brand file. Nothing is sorted by hand.

## Full pages
37 models. The nine added in the second round on 1 January 2027: Honda Activa 110, Honda Shine 125, TVS Jupiter, TVS iQube,
Suzuki Access 125, Bajaj Chetak, Bajaj Pulsar 125, Vida VX2, Hero HF Deluxe. Comparisons added: Activa 110 vs Jupiter, Jupiter vs Access 125, iQube vs Chetak.
Third round, 2 January 2027: Honda Activa 125, TVS Jupiter 125, TVS Ntorq 125, Ola S1 X, Royal Enfield Bullet 350, Bajaj Pulsar N160. Comparisons: Shine 125 vs SP125,
HF Deluxe vs Splendor+, Pulsar 125 vs Raider 125, iQube vs VX2.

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
2. **More full pages**, from the models we only list: Yamaha RayZR, Honda Dio, Suzuki Burgman Street, Hero Xoom, Hero Glamour, Honda Unicorn, Royal Enfield Himalayan 450, KTM 250 Duke.
3. **Comparison pages:** Activa 125 vs Jupiter 125, Ntorq 125 vs Access 125, Bullet 350 vs Classic 350.
4. **Logos or photos** for the added brands, only with permission to use them.
5. **Not settled:** KTM 890, 1290 and 1390 models (KTM lists them, the press says discontinued), Honda CB500, Rebel 500 and XR300L (pre-book), Aprilia SR Storm 125.

## Upkeep
- Monthly: read the launch news again and move models that have gone on sale into their brand file.
- Every 90 days at most: check every price again. `validate.py` warns when either is due.
