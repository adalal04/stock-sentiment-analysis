from datetime import date

from app.services.gdelt.parsers import parse_artlist, parse_timeline_volraw
from app.utils.http import Http


class GdeltClient:
    base_url = "https://api.gdeltproject.org/api/v2/doc/doc"

    def __init__(self) -> None:
        self.http = Http(timeout=30.0)

    def timeline_vol_raw(self, query: str, start_date: date, end_date: date) -> list[dict]:
        params = {
            "query": query,
            "mode": "TimelineVolRaw",
            "format": "json",
            "startdatetime": f"{start_date.strftime('%Y%m%d')}000000",
            "enddatetime": f"{end_date.strftime('%Y%m%d')}235959",
        }
        payload = self.http.get_json(self.base_url, params=params)
        return parse_timeline_volraw(payload)

    def art_list(self, query: str, start_date: date, end_date: date, maxrecords: int = 250) -> list[dict]:
        params = {
            "query": query,
            "mode": "ArtList",
            "format": "json",
            "maxrecords": maxrecords,
            "startdatetime": f"{start_date.strftime('%Y%m%d')}000000",
            "enddatetime": f"{end_date.strftime('%Y%m%d')}235959",
        }
        payload = self.http.get_json(self.base_url, params=params)
        return parse_artlist(payload)
