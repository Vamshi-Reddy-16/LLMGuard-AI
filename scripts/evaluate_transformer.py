import json
from pathlib import Path
from llmguard.transformer import TransformerProvider,MODEL_REVISION
p=TransformerProvider();report={'model_id':p.model_name,'revision':MODEL_REVISION,'availability':p.status().__dict__,'evaluation':'not rerun in Phase 15','historical_report':'evaluation/external_benchmark_full_report.json'}
Path('reports').mkdir(exist_ok=True);Path('reports/transformer-experiment-evaluation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
