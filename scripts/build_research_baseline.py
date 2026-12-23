import json
from pathlib import Path
external=json.loads(Path('evaluation/external_benchmark_full_report.json').read_text())
classical=json.loads(Path('models/classical_report.json').read_text())
report={'protocol':'phase15-v1','historical_artifacts':{'external_dataset':external.get('dataset'),'external_rows':external.get('evaluated_rows',external.get('downloaded_test_rows')),'models':external.get('models',{}),'synthetic_classical':classical},'limitations':['Historical values were read from repository artifacts and not recomputed in this command.','Synthetic and independent partitions are not interchangeable.']}
Path('reports').mkdir(exist_ok=True);Path('reports/research-baseline.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
