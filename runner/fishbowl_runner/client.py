from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from .auth import auth_headers
from .models import Actor


class HttpClient:
    def __init__(self, base_url: str, default_headers: dict[str, str], timeout: float = 20.0, dry_run: bool = True):
        self.base_url = base_url.rstrip("/")
        self.default_headers = default_headers
        self.timeout = timeout
        self.dry_run = dry_run

    def request(
        self,
        actor: Actor,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        form_body: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        if params:
            url += "?" + urllib.parse.urlencode(params, doseq=True)

        merged_headers = auth_headers(self.default_headers, actor)
        if headers:
            merged_headers.update(headers)

        body_bytes = None
        body_preview: Any = None
        if json_body is not None:
            body_bytes = json.dumps(json_body).encode("utf-8")
            body_preview = json_body
            merged_headers.setdefault("Content-Type", "application/json; charset=UTF-8")
        elif form_body is not None:
            body_bytes = urllib.parse.urlencode(form_body).encode("utf-8")
            body_preview = form_body
            merged_headers["Content-Type"] = "application/x-www-form-urlencoded"

        if self.dry_run:
            return {
                "ok": True,
                "dry_run": True,
                "request": {
                    "actor": actor.name,
                    "method": method,
                    "url": url,
                    "headers": merged_headers,
                    "body": body_preview,
                },
            }

        req = urllib.request.Request(url=url, method=method.upper(), headers=merged_headers, data=body_bytes)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read()
                text = raw.decode("utf-8", errors="replace")
                try:
                    data = json.loads(text)
                except json.JSONDecodeError:
                    data = {"raw_text": text}
                return {
                    "ok": 200 <= resp.status < 300,
                    "status_code": resp.status,
                    "data": data,
                    "headers": dict(resp.headers),
                    "dry_run": False,
                    "request": {
                        "actor": actor.name,
                        "method": method,
                        "url": url,
                    },
                }
        except urllib.error.HTTPError as e:
            raw = e.read()
            text = raw.decode("utf-8", errors="replace")
            try:
                data = json.loads(text)
            except json.JSONDecodeError:
                data = {"raw_text": text}
            return {
                "ok": False,
                "status_code": e.code,
                "data": data,
                "headers": dict(e.headers),
                "dry_run": False,
                "request": {
                    "actor": actor.name,
                    "method": method,
                    "url": url,
                },
            }
