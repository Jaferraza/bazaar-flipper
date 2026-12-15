import json
from email.utils import parsedate_to_datetime
from http.client import HTTPException
from math import isfinite
from time import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener



CATALOG_URL = "https://api.craftersmc.net/v1/resources/skyblock/bazaar/items"

class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class CatalogError(Exception):
    pass

class RateLimitError(CatalogError):
    def __init__(self, retry_seconds):
        super().__init__("Craftersmc ratelimit reached")
        self.retry_seconds = retry_seconds

def retry_after_seconds(error):
    header = error.headers.get("Retry-After", "")
    if header.isascii() and header.isdigit():
        try:
            seconds = float(int(header))
            if isfinite(seconds):
                return seconds
        except (ValueError, OverflowError):
            pass

    if header:
        try:
            deadline = parsedate_to_datetime(header).timestamp()
            return max(0,deadline - time())
        except (ValueError, TypeError, OverflowError):
            pass
    try:
        body = json.load(error)
        seconds = body.get("retryAfter") if isinstance(body, dict) else None
        if type(seconds) in (int, float) and seconds >=0 and isfinite(seconds):
            return seconds
    except (ValueError, OverflowError, TypeError, OSError, HTTPException):
        pass
    return None

def fetch_catalog(api_key):
    request = request(CATALOG_URL, headers={"Accept": "application/json", "X-API-Key": api_key}
    )
    opener = build_opener(NoRedirects())

    try:
        with opener.open(request, timeout=15) as response:
            payload = json.load(response)
            
    except HTTPError as error:
        with error:
            if error.code in (401, 403):
                raise CatalogError("check api key and its bazaar access") from None
            if error.code == 429:
                raise RateLimitError(retry_after_seconds(error)) from None
            raise CatalogError(f"catalog request failed (HTTP {error.code})") from None
    except (OSError, ValueError, HTTPException):
        raise CatalogError("Craftersmc didn't return a catalog")
    items = payload.get("items")
    if not isinstance(items, list) or not items:
        raise CatalogError("Craftersmc gave a missing or emply catalog lol")
    for item_id in items:
        if not isinstance(item_id, str) or not item_id.strip():
            raise CatalogError("Craftersmc returned an invalid item id")
    return list(dict.fromkeys(items))
    