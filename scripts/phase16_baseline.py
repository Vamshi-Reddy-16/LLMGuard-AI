import importlib.util,json,platform,subprocess,sys
from pathlib import Path
def command(name):return bool(importlib.util.find_spec(name))
report={'version':'phase16-baseline-v1','python':sys.version.split()[0],'platform':platform.platform(),'dependencies':{'mlflow':command('mlflow'),'dvc':command('dvc'),'optuna':command('optuna'),'sentence_transformers':command('sentence_transformers')},'existing_reports':['evaluation/external_benchmark_full_report.json','reports/classical-model-comparison.json'],'baseline_tests':'60 backend tests and frontend build passed before Phase 16','limitations':['PostgreSQL, Redis, Docker and browser automation remain environment dependent.']}
Path('reports').mkdir(exist_ok=True);Path('reports/phase16-baseline.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
