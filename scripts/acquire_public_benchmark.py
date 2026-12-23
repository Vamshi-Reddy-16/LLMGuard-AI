"""Acquire an authorized public benchmark without committing its contents."""
from __future__ import annotations
import argparse, hashlib, json, pathlib, urllib.request

def main():
    p=argparse.ArgumentParser(); p.add_argument('--url',required=True); p.add_argument('--license',required=True); p.add_argument('--revision',default='unspecified'); p.add_argument('--output',default='external_benchmark.jsonl'); p.add_argument('--max-bytes',type=int,default=100_000_000)
    a=p.parse_args(); target=pathlib.Path(a.output); data=urllib.request.urlopen(a.url,timeout=30).read(a.max_bytes+1)
    if len(data)>a.max_bytes: raise SystemExit('download exceeds configured max-bytes')
    target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(data)
    manifest={'source_url':a.url,'revision':a.revision,'license':a.license,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'redistribution':'not committed; verify license before use'}
    target.with_suffix(target.suffix+'.manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8'); print(json.dumps(manifest,indent=2))
if __name__=='__main__': main()
