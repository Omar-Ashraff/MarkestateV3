"""
Web Researcher — Free, Key-less Web Search
==========================================
Lightweight wrapper around DuckDuckGo's HTML endpoint that returns a
small list of titled text snippets.  Used by the Market Research Agent
to enrich its knowledge base with current market signals.

Why DuckDuckGo HTML?
--------------------
- No API key, no rate-limit registration, no billing — fits the
  "100% free" project requirement.
- Returns dense text snippets that are perfect for retrieval-augmented
  prompts (we never need the full page).
- If the network is offline or DuckDuckGo blocks the request, every
  call returns [] silently — the Market Research Agent has fallback
  layers (knowledge base + portfolio intel) so the pipeline never
  breaks.

Note: this is a best-effort research helper, not a production crawler.
We intentionally keep request volume tiny (≤ 4 queries per pipeline
run) and we cache results in-process so re-running the demo doesn't
hammer the endpoint.
"""

from __future__ import annotations

import html
import re
import urllib.parse
import urllib.request
from typing import List, Dict


class WebResearcher:
    _ENDPOINT  = "https://html.duckduckgo.com/html/"
    _UA        = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
    _TIMEOUT_S = 6  # short — we never want to block the pipeline
    _CACHE: dict[str, list[dict]] = {}

    # Regex to yank result blocks out of the HTML.  Kept simple on
    # purpose; if DuckDuckGo changes its markup we just return [].
    _RESULT_RX = re.compile(
        r'<a[^>]+class="result__a"[^>]*href="(?P<url>[^"]+)"[^>]*>(?P<title>.*?)</a>'
        r'.*?<a[^>]+class="result__snippet"[^>]*>(?P<snippet>.*?)</a>',
        re.DOTALL | re.IGNORECASE,
    )
    _TAG_RX = re.compile(r"<[^>]+>")

    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """Return up to `top_k` {title, url, snippet} dicts."""
        cache_key = f"{query}::{top_k}"
        if cache_key in self._CACHE:
            return self._CACHE[cache_key]

        try:
            data = urllib.parse.urlencode({"q": query}).encode("utf-8")
            req = urllib.request.Request(
                self._ENDPOINT,
                data=data,
                headers={"User-Agent": self._UA},
            )
            with urllib.request.urlopen(req, timeout=self._TIMEOUT_S) as resp:
                body = resp.read().decode("utf-8", errors="ignore")
        except Exception:
            self._CACHE[cache_key] = []
            return []

        results: list[dict] = []
        for m in self._RESULT_RX.finditer(body):
            if len(results) >= top_k:
                break
            title   = self._clean(m.group("title"))
            url     = self._clean(m.group("url"))
            snippet = self._clean(m.group("snippet"))
            if title and snippet:
                results.append({"title": title, "url": url, "snippet": snippet})

        self._CACHE[cache_key] = results
        return results

    # ------------------------------------------------------------------
    @classmethod
    def _clean(cls, raw: str) -> str:
        """Strip HTML tags & decode entities to plain text."""
        if not raw:
            return ""
        text = cls._TAG_RX.sub("", raw)
        text = html.unescape(text)
        return re.sub(r"\s+", " ", text).strip()