import json
from pathlib import Path
from llmguard.research.embeddings import EmbeddingProvider
provider=EmbeddingProvider();report={'model_id':provider.model_id,'status':provider.status(),'dataset_version':'synthetic-v2','trained':False,'limitations':['No embedding weights are downloaded by standard CI.']}
if provider.status()['available']:
    report['status']['note']='Weights were not loaded automatically; run an explicit local setup before inference.'
Path('reports').mkdir(exist_ok=True);Path('reports/embedding-evaluation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
