#!/usr/bin/env python3
"""Tests for filedunderwhat. Standard library only: python test_filedunderwhat.py

Every rule these check is a rule with a measured number behind it in the source.
The point of the suite is that breaking any one of those rules turns something
here red -- which was checked by actually breaking each one in turn and
confirming the suite noticed.
"""

# Python decides a .pyc is stale by comparing the source mtime, and that
# comparison has one-second granularity. A mutation run rewrites a file, runs
# the suite, and rewrites it back, all inside the same second -- so the cached
# bytecode looks current, the OLD code gets imported, and every mutation
# "survives" while the harness reports a clean pass. Nothing below is safe
# without this line.
import sys
sys.dont_write_bytecode = True

import io
import re
import unittest

import filedunderwhat as app
from lib import mock
from lib import tree as tree_mod


# --------------------------------------------------------------------------
# A small tree written out by hand, so the tests do not depend on the frozen
# demo slice staying exactly as it is.
# --------------------------------------------------------------------------
TINY_TREE = [
    {"id": 1, "name": "Home & Living", "children": [
        {"id": 2, "name": "Lighting", "children": [
            {"id": 3, "name": "Table Lamps", "children": []},
        ]},
    ]},
    {"id": 10, "name": "Craft Supplies & Tools", "children": [
        {"id": 11, "name": "Yarn & Fiber", "children": [
            {"id": 12, "name": "Yarn", "children": []},
        ]},
    ]},
]


def listing(listing_id, title, taxonomy_id, url=""):
    return {"listing_id": listing_id, "title": title,
            "taxonomy_id": taxonomy_id, "url": url}


def report_from(pairs, keyword="thing", total=None):
    """pairs: (title, taxonomy_id). Builds a Report through the real path."""
    tree = tree_mod.Tree(TINY_TREE)
    rows = tree_mod.build_rows(
        [listing(i, title, tid) for i, (title, tid) in enumerate(pairs)], tree)
    return tree_mod.Report(keyword, rows, total)


class TestTree(unittest.TestCase):
    """Resolving an id, and refusing to guess when it does not resolve."""

    def setUp(self):
        self.tree = tree_mod.Tree(TINY_TREE)

    def test_seller_taxonomy_is_the_endpoint(self):
        # RULE: listing taxonomy_id is a SELLER id. MEASURED 2026-08-20:
        # 600/600 resolved in the seller tree, 550/600 in the buyer tree.
        self.assertEqual(tree_mod.TAXONOMY_ENDPOINT, "/seller-taxonomy/nodes")

    def test_resolves_full_path(self):
        found = self.tree.resolve(3)
        self.assertTrue(found.known)
        self.assertEqual(found.department, "Home & Living")
        self.assertEqual(found.leaf, "Table Lamps")
        self.assertEqual(
            found.path,
            "Home & Living" + tree_mod.SEP + "Lighting" + tree_mod.SEP + "Table Lamps")

    def test_department_is_the_top_of_the_path(self):
        self.assertEqual(self.tree.resolve(12).department, "Craft Supplies & Tools")

    def test_unknown_id_resolves_to_nothing_but_still_returns(self):
        # RULE: an id the tree does not have must degrade, never drop the row
        # and never raise. MEASURED 2026-08-20: 0/600 against the seller tree,
        # 50/600 against the buyer tree.
        found = self.tree.resolve(999999)
        self.assertFalse(found.known)
        self.assertEqual(found.department, tree_mod.UNKNOWN_DEPARTMENT)
        self.assertIn("999999", tree_mod.category_label(found))

    def test_missing_taxonomy_id_resolves_to_nothing(self):
        for value in (None, "", "1", 1.0, [], {}):
            self.assertFalse(self.tree.resolve(value).known, repr(value))

    def test_true_is_not_taxonomy_id_one(self):
        # bool subclasses int, and id 1 is a real department, so True would
        # quietly resolve to "Home & Living" without this guard.
        self.assertFalse(self.tree.resolve(True).known)

    def test_malformed_node_does_not_lose_its_children(self):
        tree = tree_mod.Tree([
            {"id": None, "name": "", "children": [
                {"id": 77, "name": "Kept", "children": []},
            ]},
            "not a dict",
        ])
        self.assertTrue(tree.resolve(77).known)
        self.assertEqual(tree.resolve(77).path, "Kept")

    def test_len_and_contains(self):
        self.assertEqual(len(self.tree), 6)
        self.assertIn(3, self.tree)
        self.assertNotIn(999999, self.tree)


class TestTitles(unittest.TestCase):
    """Titles arrive escaped, long, and occasionally full of whitespace."""

    def test_entities_are_decoded(self):
        # MEASURED 2026-08-20: 34/600 titles carried an entity, all &#39; or
        # &quot;.
        self.assertEqual(tree_mod.clean_title("Mum&#39;s &quot;Best&quot;"),
                         'Mum\'s "Best"')

    def test_whitespace_is_collapsed(self):
        self.assertEqual(tree_mod.clean_title("a\n\tb   c "), "a b c")

    def test_control_characters_are_dropped(self):
        self.assertEqual(tree_mod.clean_title("a\x00\x07b"), "ab")

    def test_none_becomes_empty(self):
        self.assertEqual(tree_mod.clean_title(None), "")

    def test_wrap_never_truncates(self):
        # RULE: wrap, never truncate. MEASURED 2026-08-20: titles reach 140
        # characters decoded and 60.8% are over 80, so truncating would cut the
        # median title roughly in half.
        title = ("Handmade Baptism Candle Favors for Guests in bulk, "
                 "Christening Bulk Favors, 1st Birthday Favors, First "
                 "Communion Favor, Baby Shower Favors")
        lines = tree_mod.wrap_title(title, 40, "  ")
        self.assertGreater(len(lines), 1)
        self.assertEqual(" ".join(line.strip() for line in lines), title)
        for line in lines:
            self.assertLessEqual(len(line), 40)

    def test_wrap_keeps_a_word_longer_than_the_page(self):
        lines = tree_mod.wrap_title("x" * 200, 40, "  ")
        self.assertEqual("".join(line.strip() for line in lines), "x" * 200)

    def test_empty_title_is_marked_not_blank(self):
        self.assertEqual(tree_mod.wrap_title("", 40, "  "), ["  (untitled)"])


class TestReport(unittest.TestCase):
    """Counting, ranking, and deciding whether there is a leading department."""

    def test_ranked_most_common_first(self):
        report = report_from([("a", 3), ("b", 3), ("c", 12)])
        self.assertEqual(report.departments[0].name, "Home & Living")
        self.assertEqual(report.departments[0].count, 2)

    def test_ties_break_by_first_appearance_not_dict_order(self):
        report = report_from([("a", 12), ("b", 3)])
        self.assertEqual([t.name for t in report.departments],
                         ["Craft Supplies & Tools", "Home & Living"])

    def test_shares_are_of_results_read(self):
        report = report_from([("a", 3)] * 3 + [("b", 12)])
        self.assertAlmostEqual(report.departments[0].share, 0.75)

    def test_majority_at_exactly_half(self):
        # RULE: LEADING_DEPARTMENT_MAJORITY is 0.50 and the boundary counts as
        # a majority. MEASURED 2026-08-20: "poster" sat at 49% and is the case
        # this threshold exists to catch.
        report = report_from([("a", 3), ("b", 3), ("c", 12), ("d", 12)])
        self.assertAlmostEqual(report.leading.share, 0.50)
        self.assertTrue(report.has_majority)

    def test_no_majority_just_below_half(self):
        # Three groups are needed for a leader under half -- with two, the
        # bigger one is always at least 50%. The third here is the unresolved
        # bucket, which is exactly how it arises in practice.
        report = report_from([("a", 3), ("b", 3), ("c", 12), ("d", 12),
                              ("e", 999999)])
        self.assertAlmostEqual(report.leading.share, 0.40)
        self.assertFalse(report.has_majority)

    def test_thin_end_is_everything_outside_the_leading_department(self):
        # RULE: the thin end is defined by department, not by category.
        # MEASURED 2026-08-20: off-department share ran 9%-51%, mean 27.7%.
        report = report_from([("a", 3), ("b", 3), ("c", 3), ("stray", 12)])
        self.assertEqual([r.title for r in report.thin_end], ["stray"])

    def test_unresolved_rows_are_counted_not_dropped(self):
        # RULE: a row whose id does not resolve keeps its place in every count.
        report = report_from([("a", 3), ("b", 3), ("gone", 999999)])
        self.assertEqual(report.read, 3)
        self.assertEqual(len(report.unresolved), 1)
        self.assertIn(tree_mod.UNKNOWN_DEPARTMENT,
                      [t.name for t in report.departments])
        self.assertEqual(sum(t.count for t in report.departments), 3)

    def test_singletons(self):
        report = report_from([("a", 3), ("b", 3), ("c", 12)])
        self.assertEqual([t.count for t in report.singletons], [1])

    def test_empty_search(self):
        report = report_from([])
        self.assertEqual(report.read, 0)
        self.assertIsNone(report.leading)
        self.assertFalse(report.has_majority)
        self.assertEqual(report.thin_end, [])


class TestRender(unittest.TestCase):
    """The page itself: widths, caps, and which lines carry which kind."""

    def setUp(self):
        self.candle = app.load_demo("candle")
        self.poster = app.load_demo("poster")

    def lines(self, report, **kwargs):
        return app.render(report, **kwargs)

    def test_nothing_overflows_the_page(self):
        for width in (48, 60, 72, 92, 140):
            for report in (self.candle, self.poster):
                for show_all in (False, True):
                    for _kind, text in self.lines(report, width=width,
                                                  show_all=show_all):
                        self.assertLessEqual(
                            len(text), width,
                            "width=%d: %r" % (width, text))

    def test_width_is_clamped_not_obeyed_into_nonsense(self):
        # RULE: below MIN_WIDTH the page is clamped, so an absurd width gives
        # the narrowest real page rather than a broken one.
        clamped = app.to_text(self.lines(self.candle, width=5))
        narrowest = app.to_text(self.lines(self.candle, width=app.MIN_WIDTH))
        self.assertEqual(clamped, narrowest)
        self.assertLessEqual(max(len(t) for _k, t in self.lines(
            self.candle, width=5)), app.MIN_WIDTH)

    def test_category_list_is_capped(self):
        # RULE: CATEGORY_LIST_LIMIT. MEASURED 2026-08-20: a search runs to
        # 16-46 distinct categories, most holding one result.
        text = app.to_text(self.lines(self.candle))
        self.assertIn("46 categories in all", text)
        self.assertIn("12 shown above", text)

    def test_thin_end_is_capped_and_all_lifts_the_cap(self):
        # RULE: THIN_END_LIST_LIMIT.
        capped = app.to_text(self.lines(self.candle))
        self.assertIn("and 22 more", capped)
        every = app.to_text(self.lines(self.candle, show_all=True))
        self.assertNotIn("and 22 more", every)

    def test_split_search_gets_no_thin_end(self):
        # RULE: below LEADING_DEPARTMENT_MAJORITY there is no odd one out.
        # MEASURED 2026-08-20: "poster" -- 49% Art & Collectibles, 40% Home &
        # Living.
        text = app.to_text(self.lines(self.poster))
        self.assertIn("No department holds half", text)
        self.assertNotIn("FILED OUTSIDE", text)

    def test_majority_search_gets_a_thin_end(self):
        text = app.to_text(self.lines(self.candle))
        self.assertIn("FILED OUTSIDE HOME & LIVING", text)
        self.assertIn("(34 of 100)", text)

    def test_the_leading_share_is_stated_in_words(self):
        text = app.to_text(self.lines(self.candle))
        self.assertIn("Home & Living holds 66% of the 100 results read.", text)

    def test_percentages_are_whole_and_signed(self):
        self.assertEqual(app._pct(0.5), "50%")
        self.assertEqual(app._pct(0.014), "1%")
        self.assertEqual(app._pct(1.0), "100%")

    def test_bar_is_never_empty_for_a_department_that_exists(self):
        # RULE: a count of 1 must not draw a blank bar.
        self.assertIn(app.BAR_FULL, app._bar(1, 0.01))
        self.assertNotIn(app.BAR_FULL, app._bar(0, 0.0))

    def test_bar_scales(self):
        self.assertEqual(app._bar(50, 1.0, 10), app.BAR_FULL * 10)
        self.assertEqual(app._bar(0, 0.0, 10), app.BAR_EMPTY * 10)

    def test_unresolved_is_reported_on_the_page(self):
        text = app.to_text(self.lines(self.candle))
        self.assertIn(str(mock.WITHHELD_TAXONOMY_ID), text)
        self.assertIn(tree_mod.UNKNOWN_DEPARTMENT, text)

    def test_empty_report_renders_without_a_chart(self):
        text = app.to_text(self.lines(report_from([])))
        self.assertIn("no active listings", text)
        self.assertNotIn("WHERE ETSY HAS THEM FILED", text)

    def test_line_kinds_are_all_present(self):
        kinds = {kind for kind, _text in self.lines(self.candle)}
        self.assertEqual(kinds, {app.CHROME, app.DATA, app.QUOTED})


class TestDemo(unittest.TestCase):
    """The demo has to run with no key, the same way every time."""

    def test_deterministic(self):
        first = app.to_text(app.render(app.load_demo("candle")))
        second = app.to_text(app.render(app.load_demo("candle")))
        self.assertEqual(first, second)

    def test_no_fabricated_urls(self):
        # RULE: demo data invents no link. Every url is the empty string.
        for keyword in mock.DEMO_KEYWORDS:
            for item in mock.listings(keyword):
                self.assertEqual(item["url"], "")

    def test_demo_reaches_the_unresolved_branch(self):
        # The frozen tree deliberately withholds one real category so this
        # branch is exercised by simply running the demo.
        tree = tree_mod.Tree(mock.DEMO_TREE)
        self.assertNotIn(mock.WITHHELD_TAXONOMY_ID, tree)
        report = app.load_demo("candle")
        self.assertEqual(len(report.unresolved), 1)

    def test_demo_reaches_both_majority_branches(self):
        self.assertTrue(app.load_demo("candle").has_majority)
        self.assertFalse(app.load_demo("poster").has_majority)

    def test_demo_carries_escaped_and_non_ascii_titles(self):
        titles = [t for _kw, _id, _tid, t in mock.DEMO_LISTINGS]
        self.assertTrue(any(any(ord(c) > 127 for c in t) for t in titles))
        self.assertTrue(any(len(t) > 100 for t in titles))

    def test_counts_are_the_measured_ones(self):
        self.assertEqual(len(mock.listings("candle")), 100)
        self.assertEqual(len(mock.listings("poster")), 100)


class TestClient(unittest.TestCase):
    """The parts of the client that do not need the network."""

    def make(self):
        from lib.etsy import Client
        return Client("keystring:secret")

    def test_keystring_alone_is_refused_before_the_403(self):
        # RULE: x-api-key must be keystring:shared_secret. MEASURED 2026-08-20:
        # the keystring alone returns 403 "Shared secret is required in
        # x-api-key header." -- which reads like a dead key.
        from lib.etsy import Client, EtsyError
        with self.assertRaises(EtsyError):
            Client("1t79sb0gnl62w9idp7nsypyz")
        with self.assertRaises(EtsyError):
            Client("")

    def test_quota_only_moves_on_a_2xx(self):
        # RULE: the Number(null) trap. MEASURED 2026-08-20: a 200 carried
        # x-remaining-today: 1152; a 400 and a 403 carried no such header at
        # all. Coercing a missing header gives 0 in most languages, and a guard
        # built on that aborts on the first 4xx of a run.
        client = self.make()
        self.assertIsNone(client.remaining_today)

        client._remaining_from(400, {})
        self.assertIsNone(client.remaining_today)
        client._remaining_from(403, {"x-remaining-today": "0"})
        self.assertIsNone(client.remaining_today)

        client._remaining_from(200, {"x-remaining-today": "1152"})
        self.assertEqual(client.remaining_today, 1152)

        # A 4xx after a good read must not wipe what the good read established.
        client._remaining_from(429, {"x-remaining-today": "0"})
        self.assertEqual(client.remaining_today, 1152)

        # Nor may an unparseable value on a 200.
        client._remaining_from(200, {"x-remaining-today": "not a number"})
        self.assertEqual(client.remaining_today, 1152)

    def test_search_sends_no_taxonomy_id_and_asks_for_a_full_page(self):
        # RULE: never send taxonomy_id as a filter. MEASURED 2026-08-20: it is
        # silently ignored for seller-only ids -- taxonomy_id=6243 (Yarn) left
        # "scarf" at its baseline count of 783,570, unchanged to the digit,
        # exactly as the nonsense parameter zzz_not_real=1 did.
        client = self.make()
        seen = []

        def fake_get(path, params=None):
            seen.append((path, params))
            return {"count": 7, "results": []}

        client.get = fake_get
        client.search("mug")
        self.assertEqual(len(seen), 1)
        path, params = seen[0]
        self.assertEqual(path, "/listings/active")
        self.assertNotIn("taxonomy_id", params)
        self.assertEqual(params["limit"], tree_mod.MAX_LIMIT_PER_PAGE)
        self.assertEqual(params["keywords"], "mug")

    def test_short_page_stops_paging(self):
        client = self.make()
        calls = []

        def fake_get(path, params=None):
            calls.append(params["offset"])
            return {"count": 3, "results": [listing(1, "x", 3)] * 3}

        client.get = fake_get
        listings, total = client.search("mug", pages=5)
        self.assertEqual(calls, [0])
        self.assertEqual(total, 3)
        self.assertEqual(len(listings), 3)

    def test_full_page_keeps_paging(self):
        client = self.make()
        calls = []

        def fake_get(path, params=None):
            calls.append(params["offset"])
            return {"count": 999,
                    "results": [listing(1, "x", 3)] * tree_mod.MAX_LIMIT_PER_PAGE}

        client.get = fake_get
        listings, _total = client.search("mug", pages=3)
        self.assertEqual(calls, [0, 100, 200])
        self.assertEqual(len(listings), 300)


# --------------------------------------------------------------------------
# The verdict scan.
#
# The app must never tell anyone a listing is in the wrong category. It has no
# way of knowing: the seller chose from a fixed list of 3065, and the app never
# sees the thing being sold.
#
# The scan is scoped to DATA lines -- the ones this app writes about the
# listings. It deliberately does NOT scan QUOTED lines, which are titles as the
# seller typed them. That is not a loophole, it is the only way the check can
# work: MEASURED 2026-08-20, of 600 real titles, one was "Intellectual Bad Ass
# 15Oz White Mug" and two lamp titles contained "gaming". Scanning the seller's
# own words for the app's opinions would fail on those and prove nothing.
#
# The ban list itself was checked against every category name Etsy publishes --
# all 3065 seller nodes and all 4507 buyer nodes, 7572 paths -- and matches
# none of them. That check is why "lazy" and "stuff" are not on it as bare
# words: "Lazy Susans" and "Stuffed Animals & Plushies" are real categories.
# --------------------------------------------------------------------------
VERDICT_WORDS = [
    r"wrong", r"mislabel\w*", r"miscategor\w*", r"misfiled", r"incorrect\w*",
    r"bogus", r"fake", r"spam\w*", r"should\s+be", r"belongs?\s+(?:in|under)",
    r"sloppy", r"deceptive", r"misleading", r"scam\w*", r"suspicious",
    r"violat\w+", r"abus\w+", r"keyword\s+stuffing", r"mistake\w*",
    r"careless", r"dishonest", r"cheat\w*", r"(?:does\s+not|doesn.t)\s+belong",
    r"bad", r"error\w*", r"junk", r"clutter\w*", r"gaming",
]
VERDICT_RE = re.compile(r"\b(?:%s)\b" % "|".join(VERDICT_WORDS), re.I)


def scan_for_verdicts(rendered):
    """Return the DATA lines that read as a judgement. Ignores everything else."""
    return [text for kind, text in rendered
            if kind == app.DATA and VERDICT_RE.search(text)]


class TestNoVerdicts(unittest.TestCase):

    def test_no_verdict_reaches_the_data_lines(self):
        for keyword in mock.DEMO_KEYWORDS:
            report = app.load_demo(keyword)
            for show_all in (False, True):
                rendered = app.render(report, show_all=show_all)
                self.assertEqual(
                    scan_for_verdicts(rendered), [],
                    "a verdict reached the page for %r" % keyword)

    def test_the_scan_fires_when_a_verdict_is_planted(self):
        """The check above is only worth anything if it can fail.

        Plant a judgement in the one place a real one could come from -- a
        rendered category line -- and confirm the scan catches it.
        """
        planted = [
            {"id": 1, "name": "Home & Living", "children": [
                {"id": 2, "name": "Wrongly Filed Junk", "children": []},
            ]},
        ]
        tree = tree_mod.Tree(planted)
        rows = tree_mod.build_rows(
            [listing(1, "a lamp", 2), listing(2, "another", 2)], tree)
        rendered = app.render(tree_mod.Report("lamp", rows, 2))
        hits = scan_for_verdicts(rendered)
        self.assertTrue(hits, "the scan failed to notice a planted verdict")
        self.assertTrue(any("Wrongly Filed Junk" in h for h in hits))

    def test_the_scan_fires_on_a_planted_summary_verdict(self):
        """A verdict in the app's own summary line, not in Etsy's data."""
        rendered = list(app.render(app.load_demo("candle")))
        rendered.append((app.DATA, "  34 of these are in the wrong category."))
        self.assertTrue(scan_for_verdicts(rendered))

    def test_a_sellers_own_words_do_not_trip_the_scan(self):
        """Scoping proved necessary by real data, not by argument.

        MEASURED 2026-08-20: this exact title came back from a search for
        "mug". If titles were scanned, the suite would fail on a listing whose
        seller simply named their product.
        """
        rendered = [(app.QUOTED, "  Intellectual Bad Ass 15Oz White Mug"),
                    (app.QUOTED, "  Dar.th Va.der Resin Lamp gaming")]
        self.assertEqual(scan_for_verdicts(rendered), [])
        # ...and the same words on a DATA line would be caught.
        self.assertTrue(scan_for_verdicts(
            [(app.DATA, "  Intellectual Bad Ass 15Oz White Mug")]))

    def test_ban_list_matches_no_real_category_name(self):
        """A ban word that collides with a real category is a time bomb."""
        for _kw, _lid, _tid, _title in mock.DEMO_LISTINGS[:1]:
            pass
        tree = tree_mod.Tree(mock.DEMO_TREE)
        for taxonomy_id in range(1, 13000):
            found = tree.resolve(taxonomy_id)
            if found.known:
                self.assertIsNone(
                    VERDICT_RE.search(found.path),
                    "ban list hits a real category: %r" % found.path)


class TestCli(unittest.TestCase):

    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        real_out, real_err = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = out, err
        try:
            code = app.main(argv)
        finally:
            sys.stdout, sys.stderr = real_out, real_err
        return code, out.getvalue(), err.getvalue()

    def test_demo_run(self):
        code, out, _err = self.run_main(["candle"])
        self.assertEqual(code, 0)
        self.assertIn("WHERE ETSY HAS THEM FILED", out)

    def test_unknown_demo_keyword_is_refused_without_calling_etsy(self):
        code, _out, err = self.run_main(["teapot"])
        self.assertEqual(code, 2)
        self.assertIn("demo data only covers", err)

    def test_demo_keywords_listing(self):
        code, out, _err = self.run_main(["--demo-keywords"])
        self.assertEqual(code, 0)
        self.assertEqual(out.split(), list(mock.DEMO_KEYWORDS))

    def test_live_without_a_key_explains_the_format(self):
        import os
        saved = os.environ.pop("ETSY_API_KEY", None)
        try:
            code, _out, err = self.run_main(["candle", "--live"])
        finally:
            if saved is not None:
                os.environ["ETSY_API_KEY"] = saved
        self.assertEqual(code, 2)
        self.assertIn("keystring:shared_secret", err)


if __name__ == "__main__":
    unittest.main(verbosity=2)
