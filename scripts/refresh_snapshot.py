"""Refresh using EIA API v2 or a workbook; preserve saved data on failure."""
import argparse
import hashlib
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import tempfile
import urllib.request
from homepulse.refresh import read_workbook,refresh
from homepulse.eia_api import EIAClient,EIAError,load_api_key

ROOT=Path(__file__).resolve().parents[1]
URL='https://www.eia.gov/electricity/data/state/xls/861m/HS861M%202010-.xlsx'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--workbook',type=Path)
    group.add_argument('--download',action='store_true')
    group.add_argument('--api',action='store_true',help='Use EIA_API_KEY from environment or ignored .env.local')
    parser.add_argument('--api-start',default='2010-01')
    parser.add_argument('--api-end',help='Optional YYYY-MM upper bound; defaults to last closed calendar month')
    parser.add_argument('--node',default='node')
    parser.add_argument('--web-root',type=Path,default=ROOT/'web-app-20261116')
    parser.add_argument('--snapshots',type=Path,default=ROOT/'data/refresh-snapshots')
    args=parser.parse_args()
    mode='api_v2' if args.api else 'workbook'
    success=False
    with tempfile.TemporaryDirectory() as temp:
        source=args.workbook
        try:
            if args.api:
                template=json.loads((args.web_root/'public/assets/homepulse-data.json').read_text())
                result=EIAClient(load_api_key(ROOT)).fetch_residential(template['states'],start=args.api_start,end=args.api_end)
                rows,provenance=result.rows,result.provenance
            else:
                provenance={'provider':'EIA','mode':'workbook','retrieved_at':datetime.now(timezone.utc).isoformat()}
            if args.download:
                source=Path(temp)/'eia.xlsx'
                with urllib.request.urlopen(URL,timeout=45) as response:
                    source.write_bytes(response.read(40_000_000))
                provenance['endpoint']=URL
            if not args.api:
                provenance['workbook_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
                rows=read_workbook(source)
            def check(path):
                subprocess.run([args.node,str(args.web_root/'scripts/validate-payload.mjs'),str(path)],check=True,capture_output=True)
            receipt=refresh(args.web_root/'public/assets/homepulse-data.json',rows,args.snapshots,check,provenance=provenance)
            success=True
        except EIAError as error:
            receipt={'status':'failed','active_snapshot':'unchanged','mode':mode,'error_code':error.code,'reason':str(error)}
        except Exception as error:
            # Unexpected exceptions or provider responses may contain request keys.
            receipt={'status':'failed','active_snapshot':'unchanged','mode':mode,
                'error_code':'validation_or_refresh_failed','reason':'Download, validation or refresh failed; saved app data is unchanged.',
                'error_type':type(error).__name__}
    receipt['completed_at']=datetime.now(timezone.utc).isoformat()
    args.snapshots.mkdir(parents=True,exist_ok=True)
    with (args.snapshots/'run-log.jsonl').open('a') as log:
        log.write(json.dumps(receipt)+'\n')
    print(json.dumps(receipt,indent=2))
    if not success:
        raise SystemExit(1)

if __name__=='__main__':main()
