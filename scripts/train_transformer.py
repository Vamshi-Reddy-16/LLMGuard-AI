"""Report the safe status of optional transformer research training."""
import json
from pathlib import Path
from llmguard.transformer import TransformerProvider,MODEL_REVISION
status=TransformerProvider().status();report={'model_id':status.model_name,'revision':MODEL_REVISION,'status':status.__dict__,'trained':False,'device':status.device,'training':'not run','limitations':['Fine-tuning is intentionally opt-in and no checkpoint is committed.','Pretrained inference must not be described as fine-tuning.']}
Path('reports').mkdir(exist_ok=True);Path('reports/transformer-experiment.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
