"""Refresh from the official EIA workbook or a local copy. Fail closed on errors."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import urllib.request
from homepulse.refresh import read_workbook,refresh

ROOT=Path(__file__).resolve().parents[1]
URL='https://www.eia.gov/electricity/data/state/xls/861m/HS861M%202010-.xlsx'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--workbook',type=Path)
    group.add_argument('--download',action='store_true')
    parser.add_argument('--node',default='node')
    parser.add_argument('--web-root',type=Path,default=ROOT/'web-app-20261116')
    parser.add_argument('--snapshots',type=Path,default=ROOT/'data/refresh-snapshots')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        source=args.workbook
        try:
            if args.download:
                source=Path(temp)/'eia.xlsx'
                with urllib.request.urlopen(URL,timeout=45) as response:
                    source.write_bytes(response.read(40_000_000))
            def check(path):
                subprocess.run([args.node,str(args.web_root/'scripts/validate-payload.mjs'),str(path)],check=True)
            receipt=refresh(args.web_root/'dist/assets/homepulse-data.json',read_workbook(source),args.snapshots,check)
            receipt['source']=URL if args.download else 'Local EIA workbook'
            print(json.dumps(receipt,indent=2))
        except Exception as error:
            # URL contains no API key. Do not print credential-bearing responses.
            print(json.dumps({'status':'failed','active_snapshot':'unchanged','reason':str(error)}))
            raise SystemExit(1)

if __name__=='__main__':main()
