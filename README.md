# filedunderwhat

What Etsy thinks the things in your search results are.

Every Etsy listing carries a `taxonomy_id`: the one category its seller filed it under,
chosen from a fixed tree of 3,065. A search matches words, not categories, so the results of
one search are spread across many of them — and the results page never shows you which. This
reads a search, resolves every `taxonomy_id` against the published tree, and prints where the
things actually sit.

![The demo run for "candle"](docs/screenshot.png)

## Run it

```bash
python filedunderwhat.py candle          # frozen sample data, no key, no network
python filedunderwhat.py poster          # the other sample search
```

Python 3.8+. No dependencies — standard library only.

For a real search, supply an Etsy application key and add `--live`:

```bash
export ETSY_API_KEY="keystring:shared_secret"
python filedunderwhat.py teapot --live
python filedunderwhat.py teapot --live --pages 3 --all
```

`--all` prints every result filed outside the leading department instead of the first 12.
`--width` sets the page width. `--demo-keywords` lists what the sample covers.

```bash
python test_filedunderwhat.py            # 57 tests
```

## What it measured

Everything below was measured on **2026-08-20** against `api.etsy.com/v3/application` with one
ordinary application key: both taxonomy trees, plus 600 listings from six searches of 100
results each. The numbers are in the source as named constants, each with the measurement
that produced it in a comment above it.

### A search really is scattered

| Search | Distinct categories | Departments | Largest category | Largest department | Outside it |
|---|---|---|---|---|---|
| mug | 24 | 8 | 68% | 83% | 17% |
| ring | 36 | 9 | 26% | 74% | 26% |
| poster | 16 | 7 | 36% | 49% | 51% |
| candle | 46 | 8 | 14% | 67% | 33% |
| scarf | 23 | 8 | 31% | 70% | 30% |
| lamp | 33 | 6 | 19% | 91% | 9% |

Mean: 29.7 categories and 7.7 departments per 100 results; the largest single category holds
32.3% on average, and 27.7% of a search sits outside its leading department. Across all 600
listings there were **143** distinct categories in **12** departments, and 7%–32% of each
search (mean 18.2%) sat in a category holding exactly one result.

`taxonomy_id` was present and non-null on **600/600** results, so `/listings/active` alone is
enough and no second `/listings/batch` call is needed.

### The two trees are not the same tree

This is the one thing worth getting right, and getting it backwards would make every category
name the app prints wrong or missing.

| | |
|---|---|
| Buyer tree | 4,507 nodes, depth 0–7, 17 departments |
| Seller tree | 3,065 nodes, depth 1–6, 15 departments |
| Ids in both | 2,149 — **identical name and identical full path in all 2,149** |
| Buyer-only ids | 2,358 (including two whole departments, "Gifts" and "Kids & Baby") |
| Seller-only ids | 916 |

A listing's `taxonomy_id` is a **seller** id:

- resolved in the seller tree: **600/600 (100%)**
- resolved in the buyer tree: **550/600 (91.7%)**
- resolved only in the seller tree: **50**; only in the buyer tree: **0**; in neither: **0**

So the buyer tree would silently lose 8.3% of every search, and not at random — 12 of the 17
seller-only categories seen were under Craft Supplies & Tools, which is exactly the
interesting end of the distribution. The app resolves against `/seller-taxonomy/nodes`.

### `taxonomy_id` as a search filter: works, then silently doesn't

Tested with controls, because several Etsy parameters return 200 and are ignored.

| Request (keyword `mug`) | `count` | |
|---|---|---|
| baseline | 2,785,535 | |
| `zzz_not_real=1` — negative control | 2,785,535 | unknown params are accepted and ignored |
| `min_price=999999` — positive control | 0 | a filter that works does change the answer |
| `taxonomy_id=1062` (Mugs) | 1,919,938 | applied; all results id 1062 |
| `taxonomy_id=2078` (Digital Prints) | 77,775 | applied; all results id 2078 |
| `taxonomy_id=6243` (Yarn) | 2,785,535 | **silently ignored** |
| `taxonomy_id=99999999` | 2,785,535 | **silently ignored** |

The ones ignored are precisely the seller-only ids. Confirmed from the other side: buyer-only
ids *do* filter — `taxonomy_id=21` (Gardening & Work Gloves) cut "gloves" from 170,292 to
1,176, and `taxonomy_id=12582` (Gifts › Birthday Gifts) cut "gift" from 52,408,757 to 1,340 —
while three seller-only ids (6227 Molds, 1918 Shower Curtains, 6243 Yarn) each returned a
count identical to their baseline, to the digit.

**The filter's id space is the buyer tree while listings are stamped with seller ids, and the
two do not round-trip:** filtering by buyer id 21 returned listings stamped 12645 and 6786,
neither of which is 21. There is no filter value at all for the 8.3% of listings whose
category is missing from the buyer tree. So this app never sends it, and groups the results
it read itself.

### Other measurements

- `limit` caps at 100 — `limit=200` is `400 {"error":"Value must be <= 100"}`.
- Extra pages find less than you would think: for "mug", 24 categories in page one, 31 after
  two pages, 35 after three. One page is the default.
- Titles: 34/600 (5.7%) carried an HTML entity, all `&#39;` or `&quot;`; 65/600 (10.8%)
  contained non-ASCII; 17–145 characters raw, 17–140 decoded, mean 98.4, and 365/600 (60.8%)
  over 80 characters — hence wrap, never truncate.
- `is_supply` is not a proxy for the Craft Supplies department: only 27 of 49 listings in that
  department were flagged, and 9 of 36 flagged listings were outside it. The app uses the
  taxonomy path and ignores the flag.
- Headers on a 200: `x-limit-per-day 5000`, `x-limit-per-second 5`, `x-remaining-today`
  counting down correctly.

## It does not deliver a verdict

A listing filed somewhere unexpected is **not** mislabelled, and the app never says it is.
The seller chose the closest fit from a fixed list they did not write, the app never sees the
item, and it has no idea what the right answer would be.

Reading the actual minority results makes the point — they are almost all sensible:

- **The same word, a different object.** "ring" returns shower curtain rings, a *Lord of the
  Rings* wall plaque, and a Mahjong dice dish; "lamp" returns lampwork glass pendants.
- **The thing, or the means to make it.** "scarf" returns scarves, and also the yarn
  (`Craft Supplies & Tools › Yarn & Fiber › Yarn`) and the knitting pattern.
- **A file, not an object.** A third of "poster" results are `Prints › Digital Prints` — a
  download, not something posted to you.

So the app was shaped around *showing the category*, not around detecting a problem. It ranks
the departments, lists the categories, and shows the results sitting outside the leading
department under the neutral heading `FILED OUTSIDE <department>`. When no department holds
half — "poster" was 49% Art & Collectibles against 40% Home & Living — it prints no such
section at all, because a two-horse race has no odd one out.

A test scans the app's own generated lines for judgement words and fails if one reaches the
screen. It is scoped to data lines and deliberately excludes listing titles, which are the
seller's words: measured on the same 600 listings, one title was "Intellectual Bad Ass 15Oz
White Mug" and two more contained "gaming". A second test plants a verdict and proves the
scan still fires; a third proves the ban list matches none of the 7,572 real category names
(which is why "lazy" and "stuff" are not on it — "Lazy Susans" and "Stuffed Animals &
Plushies" are real categories).

## Layout

```
filedunderwhat.py          CLI and renderer; output is (kind, text) pairs so tests can
                           scan data lines without tripping over seller titles
lib/tree.py                taxonomy resolution, counting, and the thresholds — pure
lib/etsy.py                the two API calls
lib/mock.py                a frozen slice of the real tree and 200 real listings, so the
                           demo needs no key and no network
test_filedunderwhat.py     57 tests
public/                    four pages and a stylesheet
docs/screenshot.png        generated from the demo output
```

The demo exercises every branch, including a `taxonomy_id` that resolves to nothing: one demo
listing keeps its real id (1148) while that category is deliberately withheld from the frozen
tree, reproducing what 50 of 600 live listings did against the wrong tree. Every demo `url` is
the empty string — no fabricated links.

## Traps worth knowing

- **`x-api-key` must be `keystring:shared_secret`.** The keystring alone returns
  `403 "Shared secret is required in x-api-key header."`, which reads exactly like a revoked
  key. The client checks for the colon before calling anything.
- **Do not trust `x-remaining-today` off a non-2xx.** On a 200 it was present and correct
  (1152); on a 400 and on a 403 it was *absent entirely*. Coercing a missing header gives 0 in
  most languages, and a quota guard built on that aborts on the first 4xx of a run. Only a 2xx
  moves the counter here.
- **`includes=` is honoured on `/listings/batch` and silently ignored on `/listings/active`.**
  Not a problem for this app, since `taxonomy_id` is on the search response already.
- **Windows and UTF-8.** One title in ten is non-ASCII and the category separator is too, so
  the CLI reconfigures stdout to UTF-8; without it the first German title kills the run with
  `UnicodeEncodeError` under cp1252. Files are opened with an explicit encoding for the same
  reason.
- **`sys.dont_write_bytecode = True` at the top of the test runner.** Python invalidates a
  `.pyc` on mtime with one-second granularity, so a mutation run that rewrites a file twice in
  the same second silently tests the *old* code and reports a pass.

## Licence and standing

Independent tool, not endorsed or certified by Etsy, Inc. "Etsy" is a trademark of Etsy, Inc.
It reads two public endpoints with an application key, holds no OAuth scope, and cannot write
anything to Etsy. It stores nothing: see `public/nothing-kept.html`.
