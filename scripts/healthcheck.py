"""Report local setup health without printing secrets or sending prompt content."""
from __future__ import annotations
import importlib.util, json, os, shutil, urllib.request
from pathlib import Path

def probe(url):
    try:
        with urllib.request.urlopen(url,timeout=2) as response: return {'available':True,'status':response.status}
    except Exception as exc: return {'available':False,'reason':type(exc).__name__}
def main():
    cache=Path(os.getenv('HF_HOME',str(Path.home()/'.cache/huggingface')))/'hub/models--protectai--deberta-v3-base-prompt-injection-v2/snapshots'
    cached=any((p/'config.json').exists() and (p/'model.safetensors').exists() for p in cache.glob('*')) if cache.exists() else False
    report={'python':shutil.which('python') or 'unavailable','node':shutil.which('node') or 'unavailable','docker':shutil.which('docker') or 'unavailable','dependencies':{x:bool(importlib.util.find_spec(x)) for x in ('fastapi','sklearn','torch','transformers','huggingface_hub','pypdf')},'transformer_cache':cached,'gemini_key_configured':bool(os.getenv('GEMINI_API_KEY')),'backend':probe('http://127.0.0.1:8000/api/health'),'frontend':probe('http://127.0.0.1:4174/'),'database':Path('llmguard.sqlite3').exists()}
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
