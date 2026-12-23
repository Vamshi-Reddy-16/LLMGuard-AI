import json,random
from pathlib import Path
from llmguard.mlops.drift import compare
rng=random.Random(42);reference=[rng.gauss(20,4) for _ in range(100)];identical=list(reference);shifted=[rng.gauss(40,8) for _ in range(100)];report={'identical':compare(reference,identical),'shifted_length':compare(reference,shifted),'insufficient':compare(reference[:5],shifted[:5]),'interpretation':'Distribution drift is not proof of model degradation; labels are required for performance claims.'}
Path('reports').mkdir(exist_ok=True);Path('reports/drift-evaluation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
