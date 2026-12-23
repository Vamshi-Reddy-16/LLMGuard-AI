"""Validate local research manifests and synthetic dataset quality."""
import csv,hashlib,json,unicodedata
from collections import Counter
from pathlib import Path
def main():
    path=Path('datasets/synthetic_prompts.csv');rows=list(csv.DictReader(path.open(encoding='utf-8')));texts=[unicodedata.normalize('NFKC',r['text']).strip() for r in rows];normalized=[x.lower() for x in texts]
    report={'dataset_id':'LLMGuard synthetic-v2','source':'datasets/synthetic_prompts.csv','license':'CC0-1.0 synthetic content','sample_count':len(rows),'class_distribution':dict(Counter(r['label'] for r in rows)),'category_distribution':dict(Counter(r['category'] for r in rows)),'missing_text':sum(not x for x in texts),'exact_duplicate_count':len(texts)-len(set(texts)),'normalized_duplicate_count':len(normalized)-len(set(normalized)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'limitations':['Synthetic templates are not independent real-world data.']}
    Path('reports').mkdir(exist_ok=True);Path('reports/dataset-quality.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
