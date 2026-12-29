# SkinNectar

*Built in 2024 as a college project; improved in December 2026: fixed the app so it starts,
corrected the ingredient matching, added input validation, tests and pinned requirements.*

A skincare routine finder. You choose your skin type, a budget and up to two skin concerns, and it
suggests products for each step of a routine (cleanser, treatment, face mask, eye cream,
moisturiser, sun protection) from a table of 1,472 Sephora products.

![Routine finder showing cleanser suggestions for dry skin](docs/routine-finder.jpg)

## How it works

The recommender ([`skinnectar/recommender.py`](skinnectar/recommender.py)) is a transparent,
rule-based filter, not a trained model:

1. **Skin type:** keep products marked as suitable for it (each product lists the skin types it
   suits).
2. **Budget:** keep products at or under the price.
3. **Concern → ingredient:** each concern maps to an ingredient known to address it, under every
   name it appears with on ingredient labels:

   | Concern | Ingredient matched (label names) |
   |---|---|
   | Acne | salicylic acid |
   | Dryness | hyaluronic acid, sodium hyaluronate |
   | Hyperpigmentation | vitamin C: ascorbic acid, ascorbyl … |
   | Wrinkles | retinol, retinyl … |
   | Dark spots | niacinamide |
   | Uneven texture | glycolic acid |
   | Dullness | vitamins C and E: ascorbic acid, ascorbyl …, tocopherol |

   A product matches if its ingredient list contains any of them.
4. **Rank:** group the matches by category and sort each group by customer rating, highest first.

Matching label names matters: only 79 products list "hyaluronic acid", but 496 list its salt,
"sodium hyaluronate".

## Data

`cosmetic.csv` holds 1,630 skincare products scraped from Sephora (category, brand, name, price,
rating, suitable skin types, ingredients, URL). `Preprocessing.ipynb` cleans it into
`cosmetic_pre.csv`: 1,472 unique products from 116 brands, with prices from $3 to $370, and the
skin types turned into one column each.

| Category | Products |
|---|---|
| Moisturizer | 298 |
| Cleanser | 281 |
| Face Mask | 266 |
| Treatment | 248 |
| Eye cream | 209 |
| Sun protect | 170 |

`Modeling.ipynb` is the original console prototype of the recommender. The later cells of
`Preprocessing.ipynb` explore TF-IDF and cosine similarity over ingredient lists; that experiment
isn't used by the app.

## Run it

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
flask --app app run
```

Open <http://127.0.0.1:5000>. The form posts to `/recommend`, which returns JSON grouped by
category. A missing budget, unknown skin type or unknown concern returns a 400 error with a message.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

17 tests cover the filters, grouping and rating order, the ingredient synonyms, input validation,
the real dataset (every concern finds products), and the Flask endpoint.

## Fixed in December 2026

- `app.py` couldn't start: it read the CSV from a hard-coded Windows path that isn't in the repo.
- "Dullness" mapped to the phrase "vitamin C + E acid", which appears in no ingredient list, so it
  never matched a product. Other concerns missed most products because only the ingredient's
  common name was matched.
- A missing budget or an unexpected skin type crashed the server with a 500 error.
- Debug mode was always on; it's now opt-in with `FLASK_DEBUG=1`.
- Product text from the scraped data was inserted into the page as raw HTML; it's escaped now.

## Project layout

```
app.py                     Flask app (form + /recommend)
skinnectar/recommender.py  the recommendation logic
templates/index.html       the routine-finder page
tests/                     pytest tests
cosmetic.csv               raw product data
cosmetic_pre.csv           cleaned data used by the app
Preprocessing.ipynb        data cleaning (and a TF-IDF experiment)
Modeling.ipynb             first, console version of the recommender
Web D/                     static pages from the original site design
```

## Limitations

- Product data dates from the original scrape, so prices and products may have changed.
- One ingredient per concern is a simplification, and ingredient presence says nothing about its
  concentration.
- Not medical or dermatological advice.

## License

Code: [MIT](LICENSE). Product names, brands and descriptions belong to their owners.
