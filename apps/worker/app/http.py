import time
import json
import ast

import httpx


class Http:
    def __init__(self, timeout: float = 20.0, headers: dict | None = None, retries: int = 6, backoff: float = 0.7):
        self.timeout = timeout
        self.headers = headers or {}
        self.retries = retries
        self.backoff = backoff

    def get_json(self, url: str, params: dict | None = None) -> dict:
        for attempt in range(1, self.retries + 2):
            try:
                with httpx.Client(timeout=self.timeout, headers=self.headers) as client:
                    resp = client.get(url, params=params)
                if resp.status_code in (429, 500, 502, 503, 504) and attempt <= self.retries:
                    retry_after = resp.headers.get("Retry-After")
                    if retry_after and retry_after.isdigit():
                        time.sleep(max(float(retry_after), self.backoff * attempt))
                    else:
                        time.sleep(self.backoff * attempt)
                    continue
                resp.raise_for_status()
                try:
                    return resp.json()
                except json.JSONDecodeError:
                    # Some providers occasionally wrap JSON payloads with anti-JSON prefixes.
                    txt = resp.text.strip()
                    if txt.startswith(")]}'"):
                        txt = txt[4:].lstrip()
                    if txt.startswith("while(1);"):
                        txt = txt[len("while(1);") :].lstrip()
                    try:
                        return json.loads(txt)
                    except json.JSONDecodeError:
                        # Sometimes an API returns a Python-like dict string with single quotes.
                        try:
                            parsed = ast.literal_eval(txt)
                            if isinstance(parsed, dict):
                                return parsed
                        except (ValueError, SyntaxError):
                            pass
                        # If a malformed prefix/suffix exists, parse only the first JSON object.
                        start = txt.find("{")
                        end = txt.rfind("}")
                        if start != -1 and end != -1 and end > start:
                            return json.loads(txt[start : end + 1])
                        raise
            except (httpx.RequestError, httpx.HTTPStatusError, json.JSONDecodeError):
                if attempt > self.retries:
                    raise
                time.sleep(self.backoff * attempt)
