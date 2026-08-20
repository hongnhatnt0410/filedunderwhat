#!/usr/bin/env python3
"""filedunderwhat -- what Etsy thinks the things in your search results are.

Every Etsy listing carries a taxonomy_id: the category the seller filed it
under, chosen from a fixed list of 3065. A search matches words, not
categories, so the results of one search are spread across many of them -- and
the results page never shows you which. This reads the search, resolves each
taxonomy_id against the published category tree, and prints where the things
actually sit.

    python filedunderwhat.py candle            # demo data, no key needed
    python filedunderwhat.py candle --live     # needs ETSY_API_KEY

It has no opinion about any of it. A listing filed somewhere surprising was
still filed there by the person who made it, picking the closest fit from a
list they did not write, and this app has no idea what the right answer would
have been. It counts and it shows; it does not judge.
"""

from __future__ import annotations

import argparse
import os
import sys

from lib import mock
from lib import tree as tree_mod

# Line kinds. The tests scan lines by kind, so these are part of the contract:
#
#   CHROME -- fixed text this app wrote. Headings, rules, explanation.
#   DATA   -- generated from Etsy's category tree and this app's counting.
#             This is the app speaking about the listings, and it is the one
#             place a verdict could leak in, so it is what the tests scan.
#   QUOTED -- a listing title, exactly as the seller typed it. Not scanned:
#             MEASURED 2026-08-20, of 600 real titles one was "Intellectual Bad
#             Ass 15Oz White Mug" and two more contained "gaming". Those are
#             the seller's words about their own thing, and a scan that tripped
#             over them would be scanning the wrong text.
CHROME = "chrome"
DATA = "data"
QUOTED = "quoted"

DEFAULT_WIDTH = 92

# Below this the page stops being readable rather than merely narrow: the
# longest heading the app emits, "FILED OUTSIDE <DEPARTMENT>   (n of n)", needs
# 41 columns for the widest live department name, and a category path that
# cannot show one whole level is not telling anyone anything. Clamp instead of
# producing a page that overflows whatever the caller asked for.
MIN_WIDTH = 48

# The width of the share bar at its longest, in characters.
BAR_WIDTH = 34
BAR_FULL = "█"   # full block
BAR_EMPTY = "·"  # middle dot


# Everything on a department row except the bar: two leading spaces, the name,
# then "  " + count(4) + "  " + share(4) + "  ". 16 characters plus the name.
BAR_ROW_FURNITURE = 16
MIN_BAR_WIDTH = 8


def _bar(count, share, bar_width=BAR_WIDTH):
    """One block per 1/bar_width of the search, but never none for a real row.

    MEASURED 2026-08-20: the smallest department in a search is routinely a
    single result -- across the six searches, 6 to 9 departments appeared per
    100 results and the smaller ones held 1 or 2. At 34 characters wide, 1 of
    100 rounds to zero blocks, so the row with a count of 1 drew an empty bar
    that read as nothing at all. Anything present gets at least one block.
    """
    filled = int(round(share * bar_width))
    filled = max(0, min(bar_width, filled))
    if count > 0 and filled == 0:
        filled = 1
    return BAR_FULL * filled + BAR_EMPTY * (bar_width - filled)


def _pct(share):
    """Whole percent, one code path.

    MEASURED 2026-08-20: /listings/active caps limit at 100 per page, so a
    default run reads 100 results and the smallest possible non-zero share is
    1%. There is nothing to round down to zero, and the count sits in the
    column alongside in any case.
    """
    return "%.0f%%" % (share * 100.0)


def render(report, width=DEFAULT_WIDTH, show_all=False):
    """Build the whole page as (kind, text) pairs. No printing here."""
    width = max(MIN_WIDTH, int(width))
    out = []

    def chrome(text=""):
        out.append((CHROME, text))

    def data(text):
        out.append((DATA, text))

    def wrapped(kind, text, indent="  ", hang=None):
        """Emit a sentence or a path, wrapped to the page, never cut short.

        Category paths run long -- the deepest in the live seller tree is 6
        levels and the longest seen in the sample was "Craft Supplies & Tools >
        Patterns & How To > Craft Machine Files > Embroidery Machine Files" at
        97 characters with its indent, which ran off a 92-column page. Wrapping
        with a hanging indent keeps the continuation visibly subordinate.
        """
        lines = tree_mod.wrap_title(text, width, indent)
        out.append((kind, lines[0]))
        if len(lines) > 1:
            tail = tree_mod.wrap_title(
                " ".join(line.strip() for line in lines[1:]), width,
                indent if hang is None else hang)
            for line in tail:
                out.append((kind, line))

    # -- header ------------------------------------------------------------
    total = report.total_available
    if total is None:
        scope = "%d listings read" % report.read
    else:
        scope = "%d of %s active listings" % (report.read, "{:,}".format(total))
    source = "demo data" if report.source == "demo" else "live from Etsy"
    wrapped(CHROME, "filedunderwhat   “%s”   %s   %s"
            % (report.keyword, scope, source), indent="", hang="   ")
    chrome("=" * width)

    if not report.rows:
        chrome("")
        wrapped(CHROME, "Etsy returned no active listings for that word, so "
                        "there is nothing to file. Try a different one.",
                indent="", hang="")
        chrome("")
        return out

    # -- departments -------------------------------------------------------
    chrome("")
    chrome("WHERE ETSY HAS THEM FILED")
    chrome("")
    # A bar-chart row cannot wrap and still be a bar chart, so it is the one
    # place the page is measured out rather than flowed: give the names what
    # they need, give the bar what is left, and never let the sum exceed the
    # page. The longest department name in the live seller tree is "Electronics
    # & Accessories" at 25 characters; UNKNOWN_DEPARTMENT is 28, which is the
    # real maximum this app can print.
    widest_name = max(len(t.name) for t in report.departments)
    name_room = min(widest_name,
                    max(10, width - BAR_ROW_FURNITURE - MIN_BAR_WIDTH))
    bar_width = max(MIN_BAR_WIDTH, width - BAR_ROW_FURNITURE - name_room)
    for tally in report.departments:
        label = tally.name
        if len(label) > name_room:
            # Only reachable on a terminal too narrow for the names.
            label = label[:name_room - 1] + "…"
        data("  %-*s  %4d  %4s  %s" % (name_room, label, tally.count,
                                       _pct(tally.share),
                                       _bar(tally.count, tally.share,
                                            bar_width)))

    chrome("")
    leading = report.leading
    if report.has_majority:
        # Five of six measured searches land here.
        wrapped(DATA, "%s holds %s of the %d results read." % (
            leading.name, _pct(leading.share), report.read),
                indent="  ", hang="  ")
    else:
        # MEASURED 2026-08-20: "poster" -- Art & Collectibles 49, Home & Living
        # 40. No majority, so there is no tail to point at, and the app says
        # only what it can see.
        top = report.departments[:2]
        wrapped(DATA, "No department holds half. The top two are %s." % (
            " and ".join("%s at %s" % (t.name, _pct(t.share)) for t in top)),
                indent="  ", hang="  ")
        wrapped(CHROME, "A search this split has no odd one out -- it is two "
                        "searches sharing a word.", indent="  ", hang="  ")

    # -- categories --------------------------------------------------------
    chrome("")
    shown = report.categories[:tree_mod.CATEGORY_LIST_LIMIT]
    chrome("THE CATEGORIES THEMSELVES")
    chrome("")
    # The count and share columns are "  %4d  %4s  " = 14 characters, so a
    # wrapped path has to resume at column 14 to sit under its own first line.
    path_indent = " " * 14
    for tally in shown:
        lines = tree_mod.wrap_title(tally.name, width, path_indent)
        data("  %4d  %4s  %s" % (tally.count, _pct(tally.share),
                                 lines[0].lstrip()))
        for extra in lines[1:]:
            data(extra)
    # One line, always printed, so the shape of the tail is stated whether or
    # not the list was cut. MEASURED 2026-08-20: 7%-32% of a search's results
    # sit in a category holding exactly one result (mean 18.2%), and a search
    # runs to 16-46 distinct categories, so the part not shown is most of it.
    chrome("")
    wrapped(DATA, "%d categories in all; %d hold one result each; %d shown "
                  "above." % (report.distinct_categories,
                              len(report.singletons), len(shown)),
            indent="  ", hang="  ")

    # -- the thin end ------------------------------------------------------
    if report.has_majority and report.thin_end:
        chrome("")
        data("FILED OUTSIDE %s   (%d of %d)" % (
            leading.name.upper(), len(report.thin_end), report.read))
        chrome("")
        shown_rows = report.thin_end if show_all \
            else report.thin_end[:tree_mod.THIN_END_LIST_LIMIT]
        for row in shown_rows:
            for line in tree_mod.wrap_title(row.title, width, "  "):
                out.append((QUOTED, line))
            wrapped(DATA, tree_mod.category_label(row.category),
                    indent="      ", hang="        ")
            chrome("")
        rest = report.thin_end[len(shown_rows):]
        if rest:
            # Count the departments of what is NOT shown, not of the whole
            # section -- otherwise the number describes rows already on screen.
            elsewhere = len({r.category.department for r in rest})
            wrapped(DATA, "and %d more, in %d %s. --all lists them."
                    % (len(rest), elsewhere,
                       "department" if elsewhere == 1 else "departments"),
                    indent="  ", hang="  ")

    # -- unresolved --------------------------------------------------------
    if report.unresolved:
        chrome("")
        # MEASURED 2026-08-20: 0 of 600 live listings against the seller tree,
        # 50 of 600 against the buyer tree. When it happens the row stays and
        # keeps its place in every count above -- dropping it would shrink the
        # totals without saying so.
        count = len(report.unresolved)
        sentence = ("%d listing%s carr%s a taxonomy_id this copy of the tree "
                    "does not have. %s counted above, under “%s”."
                    % (count, "" if count == 1 else "s",
                       "ies" if count == 1 else "y",
                       "It is" if count == 1 else "They are",
                       tree_mod.UNKNOWN_DEPARTMENT))
        wrapped(DATA, sentence, indent="  ", hang="  ")

    # -- footer ------------------------------------------------------------
    chrome("")
    chrome("-" * width)
    wrapped(CHROME,
            "Each category above is the one the seller chose for their own "
            "listing, from a fixed list of 3065. This app reads that choice "
            "and counts it. It has no way of knowing what the right category "
            "would be, and nothing here says any listing is in the wrong one.",
            indent="", hang="")
    return out


def to_text(lines):
    return "\n".join(text for _kind, text in lines)


def load_demo(keyword):
    tree = tree_mod.Tree(mock.DEMO_TREE)
    listings = mock.listings(keyword)
    rows = tree_mod.build_rows(listings, tree)
    return tree_mod.Report(keyword, rows, mock.count(keyword), source="demo")


def load_live(keyword, api_key, pages):
    from lib.etsy import Client  # imported here so the demo needs no network code
    client = Client(api_key)
    tree = client.taxonomy()
    listings, total = client.search(keyword, pages=pages)
    rows = tree_mod.build_rows(listings, tree)
    report = tree_mod.Report(keyword, rows, total, source="live")
    report.requests_made = client.requests_made
    report.remaining_today = client.remaining_today
    return report


def main(argv=None):
    # Titles carry non-ASCII -- MEASURED 2026-08-20, 65 of 600 (10.8%) -- and
    # the category separator is one too. On Windows the default console codec
    # is cp1252 and printing either one dies with UnicodeEncodeError, taking
    # the whole run down at the first German title.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):  # pragma: no cover - not a tty
            pass

    parser = argparse.ArgumentParser(
        prog="filedunderwhat",
        description="What Etsy thinks the things in your search results are.")
    parser.add_argument("keyword", nargs="?", default="candle",
                        help="the word to search for (default: candle)")
    parser.add_argument("--live", action="store_true",
                        help="call Etsy instead of using the frozen demo data")
    parser.add_argument("--pages", type=int, default=tree_mod.DEFAULT_PAGES,
                        help="pages of %d results to read, live only "
                             "(default: %d)" % (tree_mod.MAX_LIMIT_PER_PAGE,
                                                tree_mod.DEFAULT_PAGES))
    parser.add_argument("--width", type=int, default=DEFAULT_WIDTH,
                        help="output width (default: %d)" % DEFAULT_WIDTH)
    parser.add_argument("--all", action="store_true",
                        help="print every listing filed outside the leading "
                             "department, not just the first %d"
                             % tree_mod.THIN_END_LIST_LIMIT)
    parser.add_argument("--demo-keywords", action="store_true",
                        help="list the words the demo data covers, then exit")
    args = parser.parse_args(argv)

    if args.demo_keywords:
        for word in mock.DEMO_KEYWORDS:
            print(word)
        return 0

    if args.live:
        api_key = os.environ.get("ETSY_API_KEY", "")
        if not api_key:
            print("ETSY_API_KEY is not set. It must be the two halves joined "
                  "by a colon:", file=sys.stderr)
            print("    keystring:shared_secret", file=sys.stderr)
            print("The keystring on its own returns 403.", file=sys.stderr)
            return 2
        from lib.etsy import EtsyError
        try:
            report = load_live(args.keyword, api_key, args.pages)
        except EtsyError as exc:
            print("filedunderwhat: %s" % exc, file=sys.stderr)
            return 1
    else:
        if args.keyword not in mock.DEMO_KEYWORDS:
            print("The demo data only covers: %s"
                  % ", ".join(mock.DEMO_KEYWORDS), file=sys.stderr)
            print("Use --live for anything else.", file=sys.stderr)
            return 2
        report = load_demo(args.keyword)

    print(to_text(render(report, width=args.width, show_all=args.all)))

    if args.live:
        remaining = getattr(report, "remaining_today", None)
        note = "%d request(s)" % getattr(report, "requests_made", 0)
        if remaining is not None:
            note += ", %d left on the key today" % remaining
        print("\n[%s]" % note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
