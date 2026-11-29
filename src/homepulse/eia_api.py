"""Narrow EIA v2 residential-sales client for offline snapshot refreshes.

Credentials and raw HTTP responses never enter returned records, logs or browser
assets. Production requests use one fixed HTTPS endpoint and disallow redirects.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request

import pandas as pd

ENDPOINT = "https://api.eia.gov/v2/electricity/retail-sales/data/"
PAGE_SIZE = 5000
MAX_PAGES = 20
MAX_BYTES = 8_000_000


class EIAError(ValueError):
    """A safe, fixed explanation; never include provider messages or URLs with keys."""
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)


def load_api_key(project_root):
    key = os.environ.get("EIA_API_KEY")
    if key is None:
        path = Path(project_root)/".env.local"
        if path.is_file():
            for line in path.read_text().splitlines():
                if line.startswith("EIA_API_KEY="):
                    key = line.partition("=")[2]
                    break
    if not key or not re.fullmatch(r"[A-Za-z0-9_-]{8,128}", key):
        raise EIAError("missing_api_key", "Configure EIA_API_KEY locally; saved app data remains available.")
    return key


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise EIAError("redirect_rejected", "EIA redirected the request; no credentials were forwarded.")


def _get_json(url, timeout):
    request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "HomePulse/1.0"})
    with urllib.request.build_opener(_NoRedirect()).open(request, timeout=timeout) as response:
        raw = response.read(MAX_BYTES+1)
    if len(raw) > MAX_BYTES:
        raise EIAError("response_too_large", "EIA response exceeded the permitted size.")
    try:
        return json.loads(raw)
    except (ValueError, UnicodeError):
        raise EIAError("invalid_json", "EIA returned an unreadable JSON response.") from None


def _number(value):
    if isinstance(value, bool) or value is None:
        raise EIAError("invalid_value", "EIA contains a missing or invalid numeric value.")
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise EIAError("invalid_value", "EIA contains an invalid numeric value.") from None
    if not result.is_finite() or result <= 0:
        raise EIAError("invalid_value", "EIA sales and account counts must be finite and positive.")
    return result


def _month(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value):
        raise EIAError("invalid_period", "EIA periods must be calendar months in YYYY-MM format.")
    return value


def _row(record, states, start, end):
    if not isinstance(record, dict):
        raise EIAError("invalid_schema", "EIA data rows must be objects.")
    month = _month(record.get("period"))
    if not start <= month <= end or record.get("stateid") not in states or record.get("sectorid") != "RES":
        raise EIAError("unexpected_scope", "EIA returned data outside the requested residential state/month scope.")
    sales_unit = str(record.get("sales-units", "")).strip().lower()
    # Explicit units matter: 1 million kWh = 1,000 MWh.
    factors = {"million kilowatthours": Decimal(1000), "megawatthours": Decimal(1),
               "kilowatthours": Decimal("0.001")}
    if sales_unit not in factors or str(record.get("customers-units", "")).strip().lower() != "number of customers":
        raise EIAError("unexpected_units", "EIA sales or account-count units changed; refresh stopped.")
    sales = _number(record.get("sales"))*factors[sales_unit]
    customers = _number(record.get("customers"))
    if customers != customers.to_integral_value():
        raise EIAError("invalid_count", "EIA residential account counts must be whole numbers.")
    return dict(year=int(month[:4]), month=int(month[5:]), state=record["stateid"],
                sales_mwh=float(sales), customers=int(customers), source_status="EIA API v2")


@dataclass
class EIAData:
    rows: pd.DataFrame
    provenance: dict


class EIAClient:
    def __init__(self, api_key, *, transport=_get_json, sleeper=time.sleep, timeout=30, attempts=3):
        if not api_key or not re.fullmatch(r"[A-Za-z0-9_-]{8,128}", api_key):
            raise EIAError("missing_api_key", "A locally configured EIA API key is required.")
        if not 1 <= attempts <= 3 or not 0 < timeout <= 30:
            raise ValueError("Use one to three attempts and a timeout no longer than 30 seconds.")
        self._key = api_key
        self._transport = transport
        self._sleep = sleeper
        self.timeout = timeout
        self.attempts = attempts
        self.requests = 0
        self.retries = 0

    def _request(self, params):
        url = ENDPOINT+"?"+urllib.parse.urlencode(params+[("api_key", self._key)])
        failure = None
        for attempt in range(self.attempts):
            self.requests += 1
            try:
                payload = self._transport(url, self.timeout)
                if not isinstance(payload, dict) or "error" in payload:
                    raise EIAError("provider_error", "EIA reported an error; inspect configuration without exposing credentials.")
                return payload
            except urllib.error.HTTPError as error:
                code = error.code
                error.close()
                if code in (401, 403):
                    raise EIAError("authentication", "EIA rejected the API key; verify the local configuration.") from None
                if code != 429 and not 500 <= code < 600:
                    raise EIAError("http_error", "EIA rejected the request; saved app data is unchanged.") from None
                failure = EIAError("rate_limit" if code == 429 else "service_unavailable",
                    "EIA remained unavailable after bounded retries; saved app data is unchanged.")
            except (urllib.error.URLError, TimeoutError, socket.timeout, OSError):
                failure = EIAError("connection_failed", "EIA could not be reached after bounded retries; saved app data is unchanged.")
            if attempt+1 < self.attempts:
                self.retries += 1
                self._sleep(2**attempt)
        raise failure from None

    def fetch_residential(self, states, *, start="2010-01", end=None):
        start = _month(start)
        last_closed = (pd.Timestamp(datetime.now(timezone.utc).date()).replace(day=1)-pd.DateOffset(months=1)).strftime("%Y-%m")
        end = _month(end or last_closed)
        if start > end or end > last_closed:
            raise EIAError("invalid_period", "Request a historical range ending no later than the last closed month.")
        states = sorted(set(states))
        if not states or any(not re.fullmatch(r"[A-Z]{2}", s) for s in states):
            raise ValueError("Explicit two-letter state codes are required.")
        params = [("frequency", "monthly"), ("data[0]", "sales"), ("data[1]", "customers"),
                  ("facets[sectorid][]", "RES"), ("start", start), ("end", end),
                  ("sort[0][column]", "period"), ("sort[0][direction]", "asc"),
                  ("sort[1][column]", "stateid"), ("sort[1][direction]", "asc"), ("length", PAGE_SIZE)]
        params += [("facets[stateid][]", state) for state in states]
        rows, seen, total, offset = [], set(), None, 0
        self.requests = self.retries = 0
        for page in range(MAX_PAGES):
            payload = self._request(params+[("offset", offset)])
            response = payload.get("response")
            if not isinstance(response, dict) or response.get("frequency") != "monthly" or not isinstance(response.get("data"), list):
                raise EIAError("invalid_schema", "EIA response does not match the monthly data schema.")
            count = response.get("total")
            if isinstance(count, bool) or not re.fullmatch(r"\d+", str(count)):
                raise EIAError("invalid_schema", "EIA response lacks a valid total row count.")
            count = int(count)
            if not 0 < count <= MAX_PAGES*PAGE_SIZE:
                raise EIAError("row_budget", "EIA result is empty or exceeds the bounded row budget.")
            if total is not None and total != count:
                raise EIAError("changed_total", "EIA changed during pagination; discard this refresh and retry later.")
            total = count
            batch = response["data"]
            if not batch or len(batch) > PAGE_SIZE or offset+len(batch) > total:
                raise EIAError("incomplete_page", "EIA pagination is incomplete or inconsistent.")
            for item in batch:
                row = _row(item, states, start, end)
                key = (row["state"], row["year"], row["month"])
                if key in seen:
                    raise EIAError("duplicate", "Duplicate EIA state-month; refresh stopped.")
                seen.add(key); rows.append(row)
            offset += len(batch)
            if offset == total:
                break
        if offset != total:
            raise EIAError("page_budget", "EIA exceeded the page budget; no partial refresh was accepted.")
        frame = pd.DataFrame(rows).sort_values(["state", "year", "month"]).reset_index(drop=True)
        first = frame.groupby("state").first()
        if set(first.index) != set(states) or any(f"{int(r.year):04d}-{int(r.month):02d}" != start for r in first.itertuples()):
            raise EIAError("incomplete_history", "EIA history does not start at the requested month for every state.")
        # Do not retain raw responses: EIA may echo the request/API key in them.
        digest = hashlib.sha256(frame.to_csv(index=False).encode()).hexdigest()
        return EIAData(frame, dict(provider="EIA", mode="api_v2", endpoint=ENDPOINT,
            frequency="monthly", sector="RES", requested_start=start, requested_end=end,
            retrieved_at=datetime.now(timezone.utc).isoformat(), pages=page+1,
            requests=self.requests, retries=self.retries, rows=len(frame),
            normalized_source_sha256=digest, output_sales_unit="MWh", output_accounts_unit="count"))
