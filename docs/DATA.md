# Wheelguru data format

`data/models/<slug>.json` and `data/brands/<slug>.json` are the only place facts live. Pages in
English, Hindi and Bengali are generated from them. Run `python3 tools/gen/validate.py` after editing.

## Rules
- Every price: integer rupees, **ex-showroom**, with the city, the source id and the date it was seen.
- Official manufacturer page first. If official pages disagree with each other, or the price could
  not be read on an official page, set the variant's `price` to `null` and explain in `price_note`.
  Trade press may be used only with `"official": false`, and the page then says so.
- Mileage and EV range are **claimed** figures with a source, or `null`. Never guess.
- Show a second price (`also`) only when the maker's own page gives none and neither figure can be shown to be old. If the maker gives a price, that is the only one in the table.
- `"battery_plan": true` marks a model whose battery is rented: the EMI example then says so, and the running-cost link is hidden.
- A bike that also runs on CNG keeps `"fuel": "petrol"` and gets `"cng": true`. Its `mileage_kmpl` is the petrol figure and is labelled so; the km/kg figure goes in `mileage.text`.
- If sources disagree on the mileage of the current version, set `headline.mileage_kmpl` to `null` and give every figure in `mileage.text`, the lower one first: the mileage list reads the first number.
- A spec that cannot be sourced is left out. No superlatives, no first-person test claims, no ratings,
  no road-test results, no text copied from any site: write original sentences.
- **Never write a rupee amount in prose** (summary, pros, cons, faqs, intro). The generator prints
  prices from `variants`, so a price can never disagree with itself.
- Numbers in prose must match `specs`.
- Text fields are `{"en": "...", "hi": "...", "bn": "..."}`. Lists are `{"en": [..], "hi": [..], "bn": [..]}`.

## Model
```json
{
  "slug": "yamaha-r-15", "brand": "yamaha-bikes", "name": "Yamaha R15 V4", "short": "R15 V4",
  "status": "on-sale",              // or "discontinued"
  "fuel": "petrol",                 // or "electric"
  "segment": "sports",              // commuter sports naked cruiser roadster adventure moped scooter
  "checked": "2027-01-01",
  "sources": [{"id": "s1", "title": "Yamaha India: R15 V4", "url": "https://...", "official": true, "seen": "2027-01-01"}],
  "city": "Delhi",                  // city the prices apply to, exactly as the source states
  "variants": [{"name": "Metallic Red", "price": 166200, "source": "s1", "note": {"en": "..."}}],
  "price_note": {"en": "..."},      // optional: conflicts, effective date, what is unconfirmed
  "headline": {"cc": 155, "power_ps": 18.4, "torque_nm": 14.2, "kerb_kg": 141, "seat_mm": 815, "tank_l": 11,
               "mileage_kmpl": null, "battery_kwh": null, "range_km": null},   // numbers or null, used by compare
  "headline_source": "s2",
  "headline_for": "Chetak C2501",   // optional: the variant the headline figures belong to, when the others differ
  "battery_text": "2.7 / 2.9 kWh",  // optional: shown in the rivals table when battery_kwh is null
  "mileage": {"text": {"en": "45 km/l"}, "kind": "claimed", "source": "s2"},   // or null
  "specs": [{"key": "engine", "value": {"en": "155 cc, single cylinder, liquid-cooled"}, "source": "s2"}],
  "colours": {"names": ["Racing Blue"], "source": "s1"},                       // or null
  "summary": {"en": "2 to 3 plain sentences: what it is, who it is for."},
  "suits": {"en": ["..."]},         // 2-3
  "pros": {"en": ["..."]},          // 3-4, each follows from a sourced spec
  "cons": {"en": ["..."]},          // 2-3, honest, each follows from a sourced spec
  "faqs": [{"q": {"en": "..."}, "a": {"en": "..."}}],   // 3-4. Price, mileage and EMI questions are added by the generator
  "rivals": ["yamaha-mt-15"],       // 2-4 slugs that exist in data/models; closest first, discontinued models last. The Compare button picks the first one with its own comparison page
  "owner_note": "What changed from the old page (plain English, not published)."
}
```
Spec keys: engine displacement power torque gearbox cooling fuel_tank battery motor range_claimed charging
top_speed kerb_weight seat_height ground_clearance wheelbase dimensions front_brake rear_brake abs
front_suspension rear_suspension front_tyre rear_tyre features warranty

## Brand
```json
{
  "slug": "yamaha-bikes", "name": "Yamaha", "site": "https://www.yamaha-motor-india.com",
  "checked": "2027-01-01", "sources": [ ...as above... ],
  "intro": {"en": "2 to 3 factual sentences about the brand's range in India."},
  "range": [{"name": "FZ-S Fi", "segment": "naked", "fuel": "petrol", "cc": 149, "price_from": 134200, "city": "Delhi", "source": "s4", "model": "yamaha-fz-s-fi"}],
  "faqs": [{"q": {"en": "..."}, "a": {"en": "..."}}],   // 2-3
  "owner_note": "..."
}
```
A range row, or a variant in a model file, may carry a second figure when two price sites are far apart (5 percent or more). The table then shows both:
`"also": {"price": 74490, "source": "a1"}`. The part of the source title before the colon is printed as its name.

`range` lists models on sale now whose starting price was read from a source; `model` is the slug when we have a page.

## Upcoming: `data/upcoming.json`
Models that are announced or reported but not yet delivered. Each item has:
- `brand`: if it matches the `name` of a brand file, the card also shows on that brand's page.
- `when`: `{"from": "2027-01", "to": "2027-03"}`, only as a source states it, or `null`.
- `basis`: `maker` if the company announced the model or its timing, `press` for everything else.
- `price`, `price_to`, `price_basis`: an expected price only if a source gives one, with whose figure it is.
- `sources` and a short `note` in three languages.

`validate.py` warns when a launch window has passed or the list is more than 30 days old, and fails if a model is
already in a price list. When a model goes on sale: delete it here and add a row to its brand file.
