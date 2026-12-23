"""Print verified acquisition metadata; never downloads by default."""
import json
from pathlib import Path
REGISTRY=[{'dataset_id':'neuralchemy/prompt-injection-binary','source_url':'https://huggingface.co/datasets/neuralchemy/prompt-injection-binary','license':'Apache-2.0','revision':'96406c78b3da75dac9977ced4ad4d0db156a60bcf','status':'acquired and evaluated','sample_count':3211,'redistribution':'not committed'}]
Path('reports').mkdir(exist_ok=True);Path('reports/research-dataset-registry.json').write_text(json.dumps(REGISTRY,indent=2)+'\n');print(json.dumps(REGISTRY,indent=2))
