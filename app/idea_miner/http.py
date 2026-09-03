from __future__ import annotations

import hashlib
import json
import random
import time
from collections import defaultdict
from urllib.parse import urlparse

import requests


class ProviderError(RuntimeError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


class SafeHttpClient:
    def __init__(self, *, user_agent="math-content-farm/1.5 (+https://github.com/Sunchiezo38/math-content-farm)", timeout=(5, 20), max_bytes=2_000_000, retries=2, min_interval=0.25):
        self.user_agent, self.timeout, self.max_bytes, self.retries, self.min_interval = user_agent, timeout, max_bytes, retries, min_interval
        self._last = defaultdict(float)
        self.metrics = {"requests": 0, "cache_hits": 0, "retries": 0, "failures": []}

    def get_json(self, url: str, *, provider_id: str, params=None, allowed_domains: set[str] | None = None, allow_content_types: set[str] | None = None, raw_text: bool = False):
        parsed = urlparse(url)
        if parsed.scheme != "https" or (allowed_domains and parsed.hostname not in allowed_domains):
            raise ProviderError("INVALID_RESPONSE", "only allowlisted HTTPS provider URLs are permitted")
        wait = self.min_interval - (time.monotonic() - self._last[provider_id])
        if wait > 0:
            time.sleep(wait)
        self._last[provider_id] = time.monotonic()
        headers = {"User-Agent": self.user_agent, "Accept": "application/json"}
        for attempt in range(self.retries + 1):
            self.metrics["requests"] += 1
            try:
                response = requests.get(url, params=params, headers=headers, timeout=self.timeout, allow_redirects=False, stream=True)
                if response.status_code == 429:
                    if attempt >= self.retries:
                        raise ProviderError("PROVIDER_RATE_LIMITED", "provider rate limit exhausted")
                    delay = min(8, float(response.headers.get("Retry-After", 2)))
                    self.metrics["retries"] += 1; time.sleep(delay); continue
                if response.status_code >= 500:
                    raise requests.RequestException(f"HTTP {response.status_code}")
                if response.status_code >= 400:
                    raise ProviderError("PROVIDER_UNAVAILABLE", f"HTTP {response.status_code}")
                content_type = response.headers.get("content-type", "").split(";", 1)[0].lower()
                if "json" not in content_type and content_type not in (allow_content_types or set()):
                    raise ProviderError("INVALID_RESPONSE", "provider did not return JSON")
                body = bytearray()
                for chunk in response.iter_content(65536):
                    body.extend(chunk)
                    if len(body) > self.max_bytes:
                        raise ProviderError("INVALID_RESPONSE", "response exceeds configured size")
                if raw_text:
                    return bytes(body).decode("utf-8", errors="replace")
                try:
                    return json.loads(bytes(body))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise ProviderError("INVALID_RESPONSE", "provider returned invalid JSON") from exc
            except ProviderError:
                raise
            except (requests.Timeout, requests.ConnectionError) as exc:
                if attempt >= self.retries:
                    raise ProviderError("PROVIDER_TIMEOUT", str(exc)) from exc
                self.metrics["retries"] += 1; time.sleep((2 ** attempt) * .25 + random.random() * .1)
            except requests.RequestException as exc:
                if attempt >= self.retries:
                    raise ProviderError("PROVIDER_UNAVAILABLE", str(exc)) from exc
                self.metrics["retries"] += 1; time.sleep((2 ** attempt) * .25)
        raise ProviderError("PROVIDER_UNAVAILABLE", "request failed")


def digest(value: str | bytes) -> str:
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode("utf-8")).hexdigest()
