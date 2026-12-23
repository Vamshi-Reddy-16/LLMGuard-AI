import json
from pathlib import Path
from llmguard.research.ensemble import weighted_score,selective
from llmguard.research.calibration import expected_calibration_error
scores=[.1,.2,.4,.7,.9];labels=[0,0,1,1,1];probabilities=[weighted_score({'rules':x,'classical':x}) for x in scores]
report={'method':'bounded research fixture','scores':scores,'selective_outputs':[selective(x) for x in scores],'ece':expected_calibration_error(probabilities,labels),'limitations':['Thresholds are illustrative and not production policy settings.','No independent test labels were used for selection.']}
Path('reports').mkdir(exist_ok=True);Path('reports/ensemble-research.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
