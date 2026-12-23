"""Build deterministic group-aware synthetic research split manifest."""
import json
from pathlib import Path
from llmguard.dataset import build_dataset,group_split
rows=build_dataset();train,val,test=group_split(rows);report={'dataset_version':'synthetic-v2','seed':42,'group_aware':True,'split_sizes':{'train':len(train),'validation':len(val),'test':len(test)},'test_groups':sorted({x.group_id for x in test}),'independent_external_test':'evaluation/external_benchmark_full_report.json','external_used_for_training':False};Path('reports/research-splits.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
