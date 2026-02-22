from app.services.sec.parsers import parse_recent_filings, to_cik_10
from app.utils.http import Http


class SecClient:
    base_url = "https://data.sec.gov/submissions"

    def __init__(self, user_agent: str) -> None:
        self.http = Http(timeout=30.0, headers={"User-Agent": user_agent, "Accept-Encoding": "gzip"})

    def submissions(self, cik: str) -> list[dict]:
        cik_10 = to_cik_10(cik)
        payload = self.http.get_json(f"{self.base_url}/CIK{cik_10}.json")
        return parse_recent_filings(cik_10, payload)
