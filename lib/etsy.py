"""The Etsy Open API v3 calls this app makes. Two endpoints, both public.

    GET /seller-taxonomy/nodes                       the category tree, once
    GET /listings/active?keywords=...&limit=100      the search results

No OAuth, no scopes, no member data: an application key is enough for both, and
nothing here can write to Etsy. Standard library only.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request

from . import tree as tree_mod

BASE = "https://api.etsy.com/v3/application"

# MEASURED 2026-08-20: the response headers on a 200 carried
#   x-limit-per-day 5000, x-limit-per-second 5,
#   x-remaining-today 1152, x-remaining-this-second 4
# So the per-second ceiling is 5. Sleeping 0.42s between calls keeps a single
# run under it with room to spare, and this app makes 2 requests for a normal
# search anyway.
SECONDS_BETWEEN_CALLS = 0.42

USER_AGENT = "filedunderwhat/1.0 (+https://github.com/ - taxonomy reader)"


class EtsyError(RuntimeError):
    """A request did not come back usable. Carries the status for the CLI."""

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


class Client:
    """Thin wrapper. Holds a key, counts requests, and never retries silently."""

    def __init__(self, api_key, timeout=45.0, sleep=SECONDS_BETWEEN_CALLS):
        # MEASURED 2026-08-20: sending only the keystring, with no shared
        # secret, returns HTTP 403
        #   {"error":"Shared secret is required in x-api-key header."}
        # which reads exactly like a revoked or mistyped key and sends you
        # looking in the wrong place. The header must be the two halves joined
        # by a colon: "keystring:shared_secret".
        self.api_key = (api_key or "").strip()
        if ":" not in self.api_key:
            raise EtsyError(
                "x-api-key must be 'keystring:shared_secret' -- the keystring "
                "on its own is a 403 that looks like a bad key")
        self.timeout = timeout
        self.sleep = sleep
        self.requests_made = 0
        # None until a 2xx tells us. See _remaining_from below for why this is
        # not initialised to 0.
        self.remaining_today = None
        self._last_call = 0.0

    # -- transport ---------------------------------------------------------

    def _throttle(self):
        gap = time.monotonic() - self._last_call
        if self._last_call and gap < self.sleep:
            time.sleep(self.sleep - gap)
        self._last_call = time.monotonic()

    def _remaining_from(self, status, headers):
        """Update the quota counter, but only from a response that had one.

        MEASURED 2026-08-20: on a 200, x-remaining-today was present and
        correct (1152, counting down by one per request). On a 400
        (?limit=200) and on a 403 (keystring with no shared secret), the header
        was ABSENT ENTIRELY -- not zero, not stale, missing.

        Either way a naive guard is wrong. Reading the header and coercing it
        turns "missing" into 0 in most languages, and then the very first 4xx
        of a run looks like an exhausted quota and aborts everything that
        follows. So: only a 2xx is allowed to move this number, and a value we
        cannot parse leaves it alone rather than zeroing it.
        """
        if not (200 <= status < 300):
            return
        raw = headers.get("x-remaining-today")
        if raw is None:
            return
        try:
            self.remaining_today = int(str(raw).strip())
        except (TypeError, ValueError):
            return

    def get(self, path, params=None):
        url = BASE + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        request = urllib.request.Request(url, headers={
            "x-api-key": self.api_key,
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        })
        self._throttle()
        self.requests_made += 1
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                status = response.status
                headers = response.headers
                body = response.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            headers = exc.headers
            body = exc.read().decode("utf-8", "replace")
            self._remaining_from(exc.code, headers)
            raise EtsyError(_explain(exc.code, body), exc.code)
        except urllib.error.URLError as exc:
            raise EtsyError("could not reach api.etsy.com: %s" % (exc.reason,))
        except TimeoutError:
            raise EtsyError("api.etsy.com did not answer within %gs" % self.timeout)

        self._remaining_from(status, headers)
        try:
            return json.loads(body)
        except ValueError:
            raise EtsyError("api.etsy.com sent something that is not JSON", status)

    # -- the two calls -----------------------------------------------------

    def taxonomy(self):
        """The seller taxonomy, whole. One request, reusable for the run.

        MEASURED 2026-08-20: 364,765 bytes, 3065 nodes, 15 departments. It is
        reference data -- category names and ids -- so one copy serves every
        search in a run.
        """
        payload = self.get(tree_mod.TAXONOMY_ENDPOINT)
        return tree_mod.Tree((payload or {}).get("results") or [])

    def search(self, keywords, pages=tree_mod.DEFAULT_PAGES):
        """Active listings matching the words. Returns (listings, total).

        Deliberately does NOT pass taxonomy_id.

        MEASURED 2026-08-20, with controls, keyword "mug":
          baseline                       count 2,785,535
          zzz_not_real=1  (negative)     count 2,785,535  -> unknown params are
                                         accepted and silently ignored
          min_price=999999 (positive)    count 0          -> a filter that does
                                         work changes the answer, so the
                                         controls are sound
          taxonomy_id=1062 (Mugs)        count 1,919,938, all results id 1062
          taxonomy_id=2078 (Digital
                            Prints)      count   77,775, all results id 2078
          taxonomy_id=6243 (Yarn)        count 2,785,535  -> IGNORED
          taxonomy_id=99999999           count 2,785,535  -> IGNORED

        The ones that were ignored are exactly the ids that exist in the seller
        tree and not in the buyer tree. Confirmed from the other side: buyer-
        only ids DO filter -- taxonomy_id=21 (Gardening & Work Gloves) cut
        "gloves" from 170,292 to 1,176, and taxonomy_id=12582 (Gifts > Birthday
        Gifts) cut "gift" from 52,408,757 to 1,340 -- while three seller-only
        ids (6227 Molds, 1918 Shower Curtains, 6243 Yarn) each returned a count
        identical to their baseline, to the digit.

        So the filter's id space is the BUYER tree while listings are stamped
        with SELLER ids, and the two do not round-trip: filtering by buyer id
        21 returned listings stamped 12645 and 6786, neither of which is 21.
        There is no filter value at all for the 8.3% of listings whose seller
        category is missing from the buyer tree, and a filter that silently
        does nothing would make this app quietly lie about a whole search.
        Grouping happens here, on results this app read itself.
        """
        listings = []
        total = None
        for page in range(max(1, int(pages))):
            payload = self.get("/listings/active", {
                "keywords": keywords,
                "limit": tree_mod.MAX_LIMIT_PER_PAGE,
                "offset": page * tree_mod.MAX_LIMIT_PER_PAGE,
            })
            payload = payload or {}
            if total is None:
                total = payload.get("count")
            batch = payload.get("results") or []
            listings.extend(batch)
            # Short page means there is nothing after it; stop rather than
            # spending another request to be told the same thing.
            if len(batch) < tree_mod.MAX_LIMIT_PER_PAGE:
                break
        return listings, total


def _explain(status, body):
    """Turn an HTTP status into something worth reading."""
    detail = ""
    try:
        parsed = json.loads(body)
        if isinstance(parsed, dict) and parsed.get("error"):
            detail = " -- %s" % parsed["error"]
    except ValueError:
        pass
    if status == 403:
        return ("HTTP 403%s. The x-api-key header must be "
                "'keystring:shared_secret'; the keystring alone gives exactly "
                "this." % detail)
    if status == 404:
        return "HTTP 404%s. Wrong path under %s." % (detail, BASE)
    if status == 429:
        return ("HTTP 429%s. Over the rate limit -- 5 requests a second, 5000 "
                "a day on an ordinary key." % detail)
    if status >= 500:
        return "HTTP %d%s. Etsy's end, not yours; try later." % (status, detail)
    return "HTTP %d%s." % (status, detail)
