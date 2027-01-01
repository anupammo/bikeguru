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
53 models and 22 comparison pages. The nine models added in the second round on 1 January 2027: Honda Activa 110, Honda Shine 125, TVS Jupiter, TVS iQube,
Suzuki Access 125, Bajaj Chetak, Bajaj Pulsar 125, Vida VX2, Hero HF Deluxe. Comparisons added: Activa 110 vs Jupiter, Jupiter vs Access 125, iQube vs Chetak.
Third round, 2 January 2027: Honda Activa 125, TVS Jupiter 125, TVS Ntorq 125, Ola S1 X, Royal Enfield Bullet 350, Bajaj Pulsar N160. Comparisons: Shine 125 vs SP125,
HF Deluxe vs Splendor+, Pulsar 125 vs Raider 125, iQube vs VX2.
Fourth round, 2 January 2027: Yamaha RayZR 125, Honda Dio 110, Suzuki Burgman Street, Hero Xoom 110, Hero Glamour X, Honda Unicorn, Royal Enfield Himalayan 450, KTM 250 Duke.
Comparisons: Activa 125 vs Jupiter 125, Ntorq 125 vs Access 125, Bullet 350 vs Classic 350.
Fifth round, 2 January 2027: Hero Xpulse 210, Honda Dio 125, Hero Destini 125, Yamaha FZ-S Fi, Bajaj Pulsar NS200, Bajaj Freedom 125 (CNG and petrol), Royal Enfield Meteor 350, TVS Ronin.
Comparisons: Activa 110 vs Dio 110, Access 125 vs Burgman Street, Unicorn vs Pulsar N160, 200 Duke vs 250 Duke, Glamour X vs Xtreme 125R.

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
1. **Settle the disputed electric prices.** Vida, Chetak and TVS Orbiter differ most between price sites. Read the maker's own page or ask a dealer, then drop the second figure. Two petrol scooters also show a second figure now: Yamaha RayZR 125 and Suzuki Burgman Street EX.
2. **More full pages**, from the models we only list: Honda Shine 100, TVS Sport, Bajaj Platina 110, Bajaj Pulsar 150, Honda SP160, Yamaha Fascino 125 Fi, Honda H'ness CB350, Royal Enfield Guerrilla 450.
3. **Comparison pages:** Classic 350 vs Meteor 350, Dio 125 vs Ntorq 125, Pulsar NS200 vs 200 Duke, Hunter 350 vs Ronin, Xpulse 210 vs Himalayan 450.
4. **Logos or photos** for the added brands, only with permission to use them.
5. **Not settled:** KTM 890, 1290 and 1390 models (KTM lists them, the press says discontinued), Honda CB500, Rebel 500 and XR300L (pre-book), Aprilia SR Storm 125.

## Upkeep
- Monthly: read the launch news again and move models that have gone on sale into their brand file.
- Hero raised most of its prices at the start of January 2027, and ZigWheels was still showing older ones on 2 January. After a new year, read the maker's own page again even if the last check is a day old.
- Every 90 days at most: check every price again. `validate.py` warns when either is due.
