from datetime import date
from urllib.parse import quote

from app.services.wiki.parsers import parse_pageviews
from app.utils.http import Http


class WikiClient:
    base_url = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article"

    def __init__(self) -> None:
        self.http = Http(timeout=30.0)

    def pageviews_daily(self, wiki_title: str, start_date: date, end_date: date) -> list[dict]:
        article = quote(wiki_title, safe="")
        url = (
            f"{self.base_url}/en.wikipedia.org/all-access/all-agents/"
            f"{article}/daily/{start_date.strftime('%Y%m%d')}00/{end_date.strftime('%Y%m%d')}00"
        )
        payload = self.http.get_json(url)
        return parse_pageviews(payload)
