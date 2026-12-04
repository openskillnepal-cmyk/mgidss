from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date, datetime
from email.utils import parsedate_to_datetime
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup
import httpx


@dataclass
class SearchLead:
    """Discovery lead returned by a search provider (not automatically verified evidence)."""

    title: str
    url: str | None
    snippet: str
    publisher: str | None = None
    source_type: str = "media"
    publication_date: date | None = None
    data_period_start: date | None = None
    data_period_end: date | None = None
    provider_name: str = "unknown"
    raw_content: str | None = None
    metadata: dict = field(default_factory=dict)


@dataclass
class SearchOutcome:
    leads: list[SearchLead] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


class BaseSearchProvider(ABC):
    """Replaceable research search/retrieval provider interface."""

    provider_name: str = "base"

    @abstractmethod
    def search(self, query: str, max_results: int = 5) -> SearchOutcome:
        """Search accessible sources and return discovery leads + any provider errors."""


class RSSFeedSearchProvider(BaseSearchProvider):
    """Searches configured public RSS/Atom feeds (e.g., government/news feeds) safely."""

    provider_name = "rss_feed"

    def __init__(self, feed_urls: list[str] | None = None, timeout: float = 8.0) -> None:
        self.feed_urls = feed_urls or []
        self.timeout = timeout

    def search(self, query: str, max_results: int = 5) -> SearchOutcome:
        leads: list[SearchLead] = []
        errors: list[str] = []
        terms = [t.lower() for t in query.split() if len(t) > 2]

        for feed_url in self.feed_urls:
            try:
                with httpx.Client(timeout=self.timeout, follow_redirects=True) as client:
                    res = client.get(feed_url, headers={"User-Agent": "MGIDSS-Research-Bot/1.0"})
                    res.raise_for_status()
                root = ET.fromstring(res.text)
                items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
                for item in items:
                    title = (
                        item.findtext("title")
                        or item.findtext("{http://www.w3.org/2005/Atom}title")
                        or ""
                    ).strip()
                    link = item.findtext("link") or ""
                    if not link:
                        link_el = item.find("{http://www.w3.org/2005/Atom}link")
                        if link_el is not None:
                            link = link_el.attrib.get("href", "")
                    desc = (
                        item.findtext("description")
                        or item.findtext("{http://www.w3.org/2005/Atom}summary")
                        or ""
                    ).strip()
                    pub_raw = (
                        item.findtext("pubDate")
                        or item.findtext("{http://www.w3.org/2005/Atom}updated")
                        or ""
                    ).strip()
                    pub_date: date | None = None
                    if pub_raw:
                        try:
                            pub_date = parsedate_to_datetime(pub_raw).date()
                        except Exception:
                            try:
                                pub_date = datetime.fromisoformat(pub_raw.replace("Z", "+00:00")).date()
                            except Exception:
                                pub_date = None

                    haystack = f"{title} {desc}".lower()
                    if not terms or any(t in haystack for t in terms):
                        clean_desc = BeautifulSoup(desc, "html.parser").get_text(" ", strip=True)
                        leads.append(
                            SearchLead(
                                title=title or feed_url,
                                url=link or feed_url,
                                snippet=clean_desc[:1000],
                                source_type="media",
                                publication_date=pub_date,
                                provider_name=self.provider_name,
                                raw_content=clean_desc,
                            )
                        )
                        if len(leads) >= max_results:
                            return SearchOutcome(leads=leads, errors=errors)
            except Exception as exc:
                errors.append(f"RSS provider error for '{feed_url}': {exc}")

        return SearchOutcome(leads=leads, errors=errors)


class PublicWebSearchProvider(BaseSearchProvider):
    """Searches public DuckDuckGo HTML endpoint (no paid API key required)."""

    provider_name = "public_web_ddg"

    def __init__(self, timeout: float = 8.0) -> None:
        self.timeout = timeout

    def search(self, query: str, max_results: int = 5) -> SearchOutcome:
        leads: list[SearchLead] = []
        errors: list[str] = []
        url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
        try:
            with httpx.Client(timeout=self.timeout, follow_redirects=True) as client:
                res = client.get(url, headers={"User-Agent": "MGIDSS-Research-Bot/1.0"})
                res.raise_for_status()
            soup = BeautifulSoup(res.text, "html.parser")
            for result in soup.select(".result")[:max_results]:
                a = result.select_one(".result__a")
                snip = result.select_one(".result__snippet")
                if not a:
                    continue
                leads.append(
                    SearchLead(
                        title=a.get_text(" ", strip=True),
                        url=a.get("href"),
                        snippet=snip.get_text(" ", strip=True) if snip else "",
                        source_type="media",
                        provider_name=self.provider_name,
                    )
                )
        except Exception as exc:
            errors.append(f"Web search provider '{self.provider_name}' failed: {exc}")
        return SearchOutcome(leads=leads, errors=errors)


def fetch_url_text(url: str, timeout: float = 8.0) -> tuple[str | None, date | None, str | None]:
    """Safely retrieve accessible public webpage text and meta publication date."""
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            res = client.get(url, headers={"User-Agent": "MGIDSS-Research-Bot/1.0"})
            res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        pub_date: date | None = None
        for meta_name in ("article:published_time", "date", "pubdate", "DC.date.issued"):
            tag = soup.find("meta", attrs={"property": meta_name}) or soup.find(
                "meta", attrs={"name": meta_name}
            )
            if tag and tag.get("content"):
                try:
                    pub_date = datetime.fromisoformat(tag["content"][:10]).date()
                    break
                except Exception:
                    pass
        text = soup.get_text(" ", strip=True)
        return text[:15000], pub_date, None
    except Exception as exc:
        return None, None, f"Failed to retrieve '{url}': {exc}"
