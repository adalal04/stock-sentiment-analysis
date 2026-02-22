import time

import httpx


class Http:
    def __init__(self, timeout: float = 20.0, headers: dict | None = None, retries: int = 3, backoff: float = 0.7) -> None:
        self.timeout = timeout
        self.headers = headers or {}
        self.retries = retries
        self.backoff = backoff

    def get_json(self, url: str, params: dict | None = None) -> dict:
        attempt = 0
        while True:
            attempt += 1
            try:
                with httpx.Client(timeout=self.timeout, headers=self.headers) as client:
                    resp = client.get(url, params=params)
                if resp.status_code in (429, 500, 502, 503, 504) and attempt <= self.retries:
                    time.sleep(self.backoff * attempt)
                    continue
                resp.raise_for_status()
                return resp.json()
            except (httpx.RequestError, httpx.HTTPStatusError):
                if attempt > self.retries:
                    raise
                time.sleep(self.backoff * attempt)
