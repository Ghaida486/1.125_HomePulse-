"""Deterministic API contract tests; fixtures are not a live EIA retrieval."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.error
from urllib.parse import parse_qs, urlsplit

import pandas as pd
import pytest

from homepulse.eia_api import EIAClient, EIAError, load_api_key
from homepulse.refresh import refresh, read_workbook, validate_observations

ROOT = Path(__file__).resolve().parents[1]
KEY = "synthetic-test-key-never-a-real-key"


def record(period="2010-01", state="MA", **changes):
    return dict(period=period, stateid=state, sectorid="RES", sales="1.25",
        customers="500", **{"sales-units":"million kilowatthours", "customers-units":"number of customers"}) | changes


def payload(records, total=None):
    return {"response":{"frequency":"monthly", "total":str(total if total is not None else len(records)), "data":records},
            "request":{"api_key":KEY}}  # Mimic a provider echo that must not be saved.


def test_pages_filters_units_and_secret_free_provenance(monkeypatch):
    monkeypatch.setattr("homepulse.eia_api.PAGE_SIZE", 2)
    rows = [record("2010-01","MA"), record("2010-01","WA"), record("2010-02","MA"), record("2010-02","WA")]
    requests = []
    def transport(url, timeout):
        query = parse_qs(urlsplit(url).query); requests.append(query)
        offset = int(query["offset"][0])
        return payload(rows[offset:offset+2],4)
    result = EIAClient(KEY, transport=transport).fetch_residential(["MA","WA"],end="2010-02")
    assert result.rows.sales_mwh.tolist() == [1250]*4
    assert result.rows.customers.tolist() == [500]*4
    assert result.provenance["pages"] == 2 and result.provenance["requests"] == 2
    assert KEY not in json.dumps(result.provenance) and KEY not in result.rows.to_csv()
    assert requests[0]["facets[sectorid][]"] == ["RES"]
    assert requests[0]["facets[stateid][]"] == ["MA","WA"]
    assert requests[0]["data[0]"] == ["sales"] and requests[0]["data[1]"] == ["customers"]
    assert requests[0]["frequency"] == ["monthly"]
    assert requests[1]["offset"] == ["2"]
    assert requests[0]["sort[1][column]"] == ["stateid"]


@pytest.mark.parametrize("change,code", [
    ({"sales-units":"unknown"},"unexpected_units"),
    ({"customers-units":"thousands"},"unexpected_units"),
    ({"customers":"2.5"},"invalid_count"),
    ({"sales":None},"invalid_value"),
    ({"sales":"NaN"},"invalid_value"),
    ({"sales":"-1"},"invalid_value"),
    ({"sectorid":"COM"},"unexpected_scope"),
    ({"stateid":"US"},"unexpected_scope"),
    ({"period":"2010-13"},"invalid_period"),
])
def test_rejects_wrong_scope_units_and_values(change,code):
    client = EIAClient(KEY,transport=lambda *a:payload([record(**change)]))
    with pytest.raises(EIAError) as caught:
        client.fetch_residential(["MA"],end="2010-01")
    assert caught.value.code == code


def test_transient_errors_have_bounded_retries():
    calls, waits = [], []
    def transport(url,timeout):
        calls.append(url)
        if len(calls)<3:
            raise urllib.error.HTTPError(url,429 if len(calls)==1 else 503,KEY,{},io.BytesIO(KEY.encode()))
        return payload([record()])
    result = EIAClient(KEY,transport=transport,sleeper=waits.append).fetch_residential(["MA"],end="2010-01")
    assert len(calls)==3 and waits==[1,2]
    assert result.provenance["retries"]==2
    assert KEY not in json.dumps(result.provenance)


@pytest.mark.parametrize("mode", ["authentication", "timeout", "provider_error"])
def test_failure_messages_never_expose_key(mode):
    calls=[]; waits=[]
    def transport(url,timeout):
        calls.append(url)
        if mode=="authentication":
            raise urllib.error.HTTPError(url,403,KEY,{},io.BytesIO(KEY.encode()))
        if mode=="timeout": raise TimeoutError(url)
        return {"error":KEY}
    with pytest.raises(EIAError) as caught:
        EIAClient(KEY,transport=transport,sleeper=waits.append).fetch_residential(["MA"],end="2010-01")
    assert KEY not in str(caught.value) and "api_key=" not in str(caught.value)
    assert len(calls)==(3 if mode=="timeout" else 1)


@pytest.mark.parametrize("mode", ["duplicate","empty_page","changed_total","wrong_frequency","missing_state"])
def test_bad_pagination_or_coverage_is_rejected(monkeypatch,mode):
    monkeypatch.setattr("homepulse.eia_api.PAGE_SIZE",1)
    def transport(url,timeout):
        page=int(parse_qs(urlsplit(url).query)["offset"][0])
        rows=[record()] if page==0 or mode=="duplicate" else [record("2010-02")]
        data=payload(rows,2)
        if mode=="empty_page" and page: data["response"]["data"]=[]
        if mode=="changed_total" and page: data["response"]["total"]="3"
        if mode=="wrong_frequency": data["response"]["frequency"]="annual"
        return data
    states=["MA","WA"] if mode=="missing_state" else ["MA"]
    with pytest.raises(EIAError):
        EIAClient(KEY,transport=transport).fetch_residential(states,end="2010-02")


def test_config_uses_environment_or_ignored_file_without_echoing(tmp_path,monkeypatch):
    monkeypatch.delenv("EIA_API_KEY",raising=False)
    with pytest.raises(EIAError):load_api_key(tmp_path)
    (tmp_path/".env.local").write_text("EIA_API_KEY="+KEY+"\n")
    assert load_api_key(tmp_path)==KEY
    monkeypatch.setenv("EIA_API_KEY","different-test-key")
    assert load_api_key(tmp_path)=="different-test-key"


def test_api_fixture_refresh_keeps_previous_snapshot_and_archives_normalized_data(tmp_path):
    """Replay included real workbook-derived rows through a mocked API boundary."""
    template=json.loads((ROOT/"web-app-20261116/public/assets/homepulse-data.json").read_text())
    template["metadata"]["latest_eia_observation"]="2026-08"
    original=json.dumps(template).encode()
    template=json.loads(original)
    obs=validate_observations(read_workbook(ROOT/"data/sources/eia_monthly_state_sales.xlsx"),template["states"])
    obs=obs.sort_values(["date","state"])
    records=[record(str(r.date)[:7],r.state,sales=str(r.sales_mwh/1000),customers=str(r.customers))
             for r in obs.itertuples()]
    def transport(url,timeout):
        q=parse_qs(urlsplit(url).query);offset=int(q["offset"][0]);length=int(q["length"][0])
        return payload(records[offset:offset+length],len(records))
    data=EIAClient(KEY,transport=transport).fetch_residential(template["states"],end="2026-08")
    active=tmp_path/"homepulse-data.json";active.write_bytes(original)
    fallback=tmp_path/"homepulse-fallback.json";fallback.write_bytes(original)
    def validate(path):
        output=json.loads(path.read_text())
        assert output["metadata"]["refresh_source"]["mode"]=="api_v2"
        assert len(output["forecasts"])==153
    receipt=refresh(active,data.rows,tmp_path/"archive",validate,provenance=data.provenance)
    assert fallback.read_bytes()==original
    assert receipt["source_rows"]==10200
    assert KEY not in active.read_text() and KEY not in json.dumps(receipt)
    archive=tmp_path/"archive"/receipt["snapshot"]
    assert (archive/"source-normalized.csv").is_file()
    assert KEY not in (archive/"manifest.json").read_text()
    before=(active.read_bytes(),fallback.read_bytes())
    # Even a valid API response cannot promote incomplete state-month coverage.
    with pytest.raises(ValueError):
        refresh(active,data.rows.iloc[:-1],tmp_path/"archive",validate,provenance=data.provenance)
    assert (active.read_bytes(),fallback.read_bytes())==before


def test_missing_key_cli_keeps_saved_assets_and_writes_safe_failure_log(tmp_path):
    web=tmp_path/"web"; assets=web/"public/assets"; assets.mkdir(parents=True)
    template=json.loads((ROOT/"web-app-20261116/public/assets/homepulse-data.json").read_text())
    template["metadata"]["latest_eia_observation"]="2026-08"
    original=json.dumps(template).encode()
    for name in ["homepulse-data.json","homepulse-fallback.json"]:
        (assets/name).write_bytes(original)
    env=os.environ.copy();env["EIA_API_KEY"]=""
    result=subprocess.run([sys.executable,"scripts/refresh_snapshot.py","--api",
        "--web-root",str(web),"--snapshots",str(tmp_path/"logs")],cwd=ROOT,
        env=env,capture_output=True,text=True)
    assert result.returncode==1
    receipt=json.loads(result.stdout)
    assert receipt["error_code"]=="missing_api_key" and receipt["active_snapshot"]=="unchanged"
    assert "Traceback" not in result.stderr
    for name in ["homepulse-data.json","homepulse-fallback.json"]:
        assert (assets/name).read_bytes()==original
    assert json.loads((tmp_path/"logs/run-log.jsonl").read_text())["error_code"]=="missing_api_key"
