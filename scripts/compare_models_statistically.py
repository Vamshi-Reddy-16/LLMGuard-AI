import json
from pathlib import Path
report={'method':'descriptive artifact comparison','confidence_intervals':'not computed in this run','paired_tests':'not run because row-level predictions were not stored in the repository artifact','historical_report':'evaluation/external_benchmark_full_report.json','limitations':['No statistical significance claim is made.']}
Path('reports').mkdir(exist_ok=True);Path('reports/statistical-analysis.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
