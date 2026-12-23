import json
from pathlib import Path
baseline=json.loads(Path('evaluation/external_benchmark_full_report.json').read_text())['models']
names=['rules_only','logistic_regression','linear_svm','protectai_deberta','or_ensemble']
report={'dataset':'neuralchemy/prompt-injection-binary','rows':3211,'test_set_untouched':True,'ablations':{name:baseline.get({'logistic_regression':'logistic_regression','linear_svm':'linear_svm','protectai_deberta':'transformer','or_ensemble':'rule_transformer_or'}.get(name),{}) for name in names},'limitations':['Rules-only historical metric is not present in the stored external report and is omitted rather than fabricated.']}
Path('reports').mkdir(exist_ok=True);Path('reports/ablation-results.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
