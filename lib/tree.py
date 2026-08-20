"""Resolving a listing's taxonomy_id into a category path, and summarising a search.

Pure: no network, no I/O, no printing. Everything here is a function of the rows
handed in, so the tests can drive it without a key.

Every threshold below carries the measurement that produced it. The measurements
were taken on 2026-08-20 against api.etsy.com/v3/application with one ordinary
application key: both taxonomy trees, plus 600 listings from six searches
("mug", "ring", "poster", "candle", "scarf", "lamp"), 100 results each.
"""

from __future__ import annotations

import html
import re
import textwrap
import unicodedata

# --------------------------------------------------------------------------
# What the two trees actually are.
#
# MEASURED 2026-08-20, GET /buyer-taxonomy/nodes and GET /seller-taxonomy/nodes:
#
#   buyer  tree: 4507 nodes, depth 0..7, 17 top-level departments
#   seller tree: 3065 nodes, depth 1..6, 15 top-level departments
#
# They are not the same tree, and they are not two separate id spaces either.
# They overlap: 2149 ids appear in both, 2358 are buyer-only, 916 are
# seller-only. Where an id appears in both, the two trees agree completely --
# all 2149 shared ids had an identical name AND an identical full path. So the
# danger is never a wrong name, it is a missing one.
#
# The buyer tree carries two departments the seller tree has no equivalent of:
# "Kids & Baby" and "Gifts" (Gifts > Birthday Gifts, Gifts Under 30, ...).
# Those are merchandising shelves, not places a seller can file anything.
# --------------------------------------------------------------------------

# MEASURED 2026-08-20: of 600 real listings, taxonomy_id resolved in the
#   seller tree 600/600 (100.0%)
#   buyer  tree 550/600 ( 91.7%)
# 50 listings resolved ONLY in the seller tree; 0 resolved only in the buyer
# tree; 0 resolved in neither. A listing's taxonomy_id is therefore a SELLER
# id, and building this app on the buyer tree would silently lose 8.3% of every
# search. Worse, the lost 8.3% is not random -- 12 of the 17 seller-only ids
# seen belonged to "Craft Supplies & Tools" (Yarn, Molds, Cabochons, Findings,
# Patterns), which is exactly the interesting end of the distribution.
TAXONOMY_ENDPOINT = "/seller-taxonomy/nodes"

# MEASURED 2026-08-20: /listings/active carried a non-null taxonomy_id on
# 600/600 results, and the key was present on 600/600. It is not one of the
# fields that endpoint quietly drops (contrast includes=Images, which it
# accepts and ignores), so the search response alone is enough and no second
# /listings/batch call is needed.
TAXONOMY_ID_IS_ALWAYS_PRESENT = True

# MEASURED 2026-08-20: GET /listings/active?limit=200 -> HTTP 400
# {"error":"Value must be <= 100"}. 100 is the hard ceiling for one page.
MAX_LIMIT_PER_PAGE = 100

# MEASURED 2026-08-20, keyword "mug", three pages of 100:
#   offset   0 -> 24 distinct categories, 24 cumulative
#   offset 100 -> 17 distinct categories, 31 cumulative
#   offset 200 -> 15 distinct categories, 35 cumulative
# One page already finds 24/35 = 69% of the categories three pages find, so one
# page is the default and extra pages are opt-in rather than the other way
# round. Each extra page is another request against a shared daily quota.
DEFAULT_PAGES = 1

# MEASURED 2026-08-20: the share of results sitting in the single largest
# DEPARTMENT, per search --
#   lamp 91%, mug 83%, ring 74%, scarf 70%, candle 67%, poster 49%
# Five of the six searches have a clear majority department; "poster" does not.
# Below this line the search is genuinely split and calling the non-leading
# half "the thin end" would misdescribe half the page: for "poster", Art &
# Collectibles held 49 results and Home & Living held 40 -- the 51% outside the
# leader is not a tail, it is the other half of a two-horse race. So under 50%
# the app ranks the departments and says so, and prints no thin end at all.
LEADING_DEPARTMENT_MAJORITY = 0.50

# MEASURED 2026-08-20: results filed outside the leading department, per search
#   poster 51%, candle 33%, scarf 30%, ring 26%, mug 17%, lamp 9%; mean 27.7%.
# Never zero and never everything, in six out of six searches -- which is what
# earns this its own section rather than a footnote.
#
# MEASURED 2026-08-20: distinct leaf categories per 100 results --
#   candle 46, ring 36, lamp 33, mug 24, scarf 23, poster 16; mean 29.7
# and distinct departments per 100 results -- 6 to 9, mean 7.7. Across all 600
# listings: 143 distinct leaf categories spread over 12 departments.
#
# MEASURED 2026-08-20: results sitting in a category that holds exactly one
# result -- candle 32%, ring 21%, lamp 21%, mug 17%, poster 11%, scarf 7%;
# mean 18.2%. About one result in five is the only thing in its category. A
# full category list is therefore mostly one-line entries, so the list is cut
# at this many and the remainder is counted rather than printed.
CATEGORY_LIST_LIMIT = 12

# How many individual listings to print under "filed outside <department>".
#
# MEASURED 2026-08-20: results outside the leading department ran 9% to 51% of
# a search, mean 27.7% -- so a default 100-result search has about 28 of them.
# Each one needs a wrapped title (mean title 98.4 characters, 60.8% of them
# over 80) plus its category line plus a spacer, which is three or four lines
# each: printing all 28 buries the two summaries above under ~100 lines. Cut at
# the same 12 as the category list and count the rest; --all prints every one.
THIN_END_LIST_LIMIT = 12

# The seller tree does not join its levels with anything -- this separator is
# the app's own. Kept as a constant because the verdict scan in the tests
# splits data lines on it.
SEP = " › "  # single right-pointing angle quotation mark

# What the app prints when a taxonomy_id is not in the tree it is holding.
#
# MEASURED 2026-08-20: this happened 0 times in 600 listings against the seller
# tree -- and 50 times against the buyer tree. The branch is not hypothetical,
# it is what the wrong tree looks like from the inside, and it is also what a
# stale cached tree looks like after Etsy adds a category. It has to degrade to
# the bare number rather than drop the row: dropping rows would quietly shrink
# every count and every share on the page, which is the one failure a counting
# tool must not have.
UNKNOWN_DEPARTMENT = "not in this copy of the tree"


class Category:
    """One resolved (or unresolved) taxonomy_id."""

    __slots__ = ("taxonomy_id", "path", "department", "leaf", "known")

    def __init__(self, taxonomy_id, path, department, leaf, known):
        self.taxonomy_id = taxonomy_id
        self.path = path
        self.department = department
        self.leaf = leaf
        self.known = known

    def __repr__(self):  # pragma: no cover - debugging aid
        return "Category(%r, %r, known=%r)" % (self.taxonomy_id, self.path, self.known)

    def __eq__(self, other):
        return (isinstance(other, Category)
                and self.path == other.path
                and self.taxonomy_id == other.taxonomy_id
                and self.known == other.known)

    def __hash__(self):
        return hash((self.taxonomy_id, self.path, self.known))


class Tree:
    """id -> path, built once from the nested /seller-taxonomy/nodes response.

    Reference data only: category names. Nothing here is about a shop, a member
    or a listing.
    """

    def __init__(self, nodes):
        self._path = {}
        self._walk(nodes or [], [])

    def _walk(self, rows, trail):
        for row in rows:
            if not isinstance(row, dict):
                continue
            node_id = row.get("id")
            name = str(row.get("name") or "").strip()
            # A node with no usable id, or an empty name, cannot be printed --
            # but its children still can, so recurse past it on the unchanged
            # trail instead of returning and losing the whole subtree.
            if isinstance(node_id, int) and not isinstance(node_id, bool) and name:
                here = trail + [name]
                self._path[node_id] = here
            else:
                here = trail
            self._walk(row.get("children") or [], here)

    def __len__(self):
        return len(self._path)

    def __contains__(self, taxonomy_id):
        return taxonomy_id in self._path

    def departments(self):
        return sorted({trail[0] for trail in self._path.values() if trail})

    def resolve(self, taxonomy_id):
        """Always returns a Category. Never raises, never returns None."""
        # bool is a subclass of int in Python and True would index as 1, which
        # is a real category ("Accessories"). Rule it out explicitly.
        if not isinstance(taxonomy_id, int) or isinstance(taxonomy_id, bool):
            return Category(taxonomy_id, "", UNKNOWN_DEPARTMENT, "", False)
        trail = self._path.get(taxonomy_id)
        if trail is None:
            return Category(taxonomy_id, "", UNKNOWN_DEPARTMENT, "", False)
        return Category(taxonomy_id, SEP.join(trail), trail[0], trail[-1], True)


def clean_title(raw):
    """Etsy sends titles HTML-escaped; print them as the seller typed them.

    MEASURED 2026-08-20: 34 of 600 titles (5.7%) contained an HTML entity, all
    of them &#39; (22 titles) or &quot; (17 titles). 65 of 600 (10.8%)
    contained non-ASCII characters -- German, French, en-dashes. Titles ran
    17..145 characters raw and 17..140 decoded, mean 98.4, and 365 of 600
    (60.8%) were over 80 characters. That last number is why the renderer wraps
    instead of truncating: at a terminal width, truncation would cut the median
    title roughly in half.
    """
    text = html.unescape(str(raw or ""))
    # Sellers do paste newlines and tabs into titles; collapse anything that
    # would break the line layout.
    text = re.sub(r"\s+", " ", text).strip()
    # Drop control characters, which would move the cursor mid-line.
    return "".join(c for c in text if unicodedata.category(c)[0] != "C")


def wrap_title(text, width, indent):
    """Wrap, never truncate. Returns a list of already-indented lines."""
    if not text:
        return [indent + "(untitled)"]
    room = max(20, width - len(indent))
    lines = textwrap.wrap(text, room, break_long_words=True, break_on_hyphens=False)
    return [indent + line for line in (lines or ["(untitled)"])]


class Row:
    """One listing, reduced to what this app shows."""

    __slots__ = ("listing_id", "title", "category", "url")

    def __init__(self, listing_id, title, category, url=""):
        self.listing_id = listing_id
        self.title = title
        self.category = category
        self.url = url


def build_rows(listings, tree):
    rows = []
    for item in listings or []:
        if not isinstance(item, dict):
            continue
        rows.append(Row(
            listing_id=item.get("listing_id"),
            title=clean_title(item.get("title")),
            category=tree.resolve(item.get("taxonomy_id")),
            url=str(item.get("url") or ""),
        ))
    return rows


class Tally:
    """A name, how many results carry it, and its share of the search."""

    __slots__ = ("name", "count", "share")

    def __init__(self, name, count, total):
        self.name = name
        self.count = count
        self.share = (count / total) if total else 0.0


def _ranked(names, total):
    """Count, then order: most results first, ties by first appearance.

    The tie-break is not written out because it is already guaranteed. A dict
    iterates in insertion order, so counts.items() is in order of first
    appearance, and sorted() is stable, so equal counts keep that order. An
    explicit index alongside would be dead weight that no test could
    distinguish -- it was tried, and mutating it away changed nothing.

    It matters that ties are broken at all: MEASURED 2026-08-20, 7%-32% of a
    search's results sit in a category holding exactly one result, so a typical
    page is a long run of ties, and an unstable order would reshuffle the
    bottom of the list on every run of the same search.
    """
    counts = {}
    for name in names:
        counts[name] = counts.get(name, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: -kv[1])
    return [Tally(name, count, total) for name, count in ranked]


def category_label(category):
    """The display string for a category, resolved or not."""
    if category.known:
        return category.path
    return "%s (id %s)" % (UNKNOWN_DEPARTMENT, category.taxonomy_id)


class Report:
    """Everything the renderer needs. No formatting decisions live here."""

    def __init__(self, keyword, rows, total_available=None, source="live"):
        self.keyword = keyword
        self.rows = rows
        self.source = source
        self.total_available = total_available
        self.read = len(rows)

        self.departments = _ranked([r.category.department for r in rows], self.read)
        self.categories = _ranked([category_label(r.category) for r in rows], self.read)
        self.unresolved = [r for r in rows if not r.category.known]

        self.leading = self.departments[0] if self.departments else None

        # Is there a majority department at all? See LEADING_DEPARTMENT_MAJORITY.
        self.has_majority = bool(
            self.leading and self.leading.share >= LEADING_DEPARTMENT_MAJORITY)

        # The results filed somewhere other than the leading department. Named
        # for where they sit in the distribution and nothing else: every one of
        # them was filed by the person who made the thing, choosing from a fixed
        # list, and this app has no way of knowing what the right answer was.
        if self.leading is not None:
            self.thin_end = [r for r in rows
                             if r.category.department != self.leading.name]
        else:
            self.thin_end = []

        self.singletons = [t for t in self.categories if t.count == 1]

    @property
    def distinct_categories(self):
        return len(self.categories)

    @property
    def distinct_departments(self):
        return len(self.departments)
