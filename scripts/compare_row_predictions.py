"""Paired benchmark analysis from sanitized row-level prediction records."""
from __future__ import annotations
import argparse,json,random,math
from pathlib import Path
from sklearn.metrics import accuracy_score,f1_score
def bootstrap(values,seed=42,n=1000):
    rng=random.Random(seed);out=[]
    for _ in range(n):out.append(sum(values[rng.randrange(len(values))] for _ in values)/len(values))
    out.sort();return {'estimate':sum(values)/len(values),'lower':out[int(.025*n)],'upper':out[int(.975*n)],'samples':n}
def main():
    p=argparse.ArgumentParser();p.add_argument('--rows',required=True);p.add_argument('--output-dir',default='reports');a=p.parse_args();data=json.loads(Path(a.rows).read_text());records=data['records'];names=sorted(records[0]['detectors']);labels=[r['true_label'] for r in records];metrics={}
    for name in names:
        preds=[r['detectors'][name]['predicted_label'] for r in records];metrics[name]={'accuracy':accuracy_score(labels,preds),'macro_f1':f1_score(labels,preds,average='macro'),'accuracy_bootstrap_95':bootstrap([int(x==y) for x,y in zip(labels,preds)])}
    comparisons={}
    for left,right in [('transformer','linear_svm'),('transformer','logistic_regression')]:
        if left in names and right in names:
            correct_left=[r['detectors'][left]['predicted_label']==r['true_label'] for r in records];correct_right=[r['detectors'][right]['predicted_label']==r['true_label'] for r in records];b01=sum((not x) and y for x,y in zip(correct_left,correct_right));b10=sum(x and (not y) for x,y in zip(correct_left,correct_right));n=b01+b10;stat=(abs(b10-b01)-1)**2/n if n else 0;comparisons[f'{left}_vs_{right}']={'discordant_left_wrong_right_correct':b01,'discordant_left_correct_right_wrong':b10,'mcnemar_chi_square_cc':stat,'interpretation':'descriptive paired comparison; no significance threshold claim'}
    Path(a.output_dir).mkdir(exist_ok=True);Path(a.output_dir+'/paired-model-comparison.json').write_text(json.dumps({'rows':len(records),'metrics':metrics,'comparisons':comparisons,'raw_text_included':False},indent=2)+'\n');Path(a.output_dir+'/benchmark-confidence-intervals.json').write_text(json.dumps({'rows':len(records),'intervals':{k:v['accuracy_bootstrap_95'] for k,v in metrics.items()},'method':'nonparametric bootstrap over sanitized row predictions'},indent=2)+'\n');Path(a.output_dir+'/detector-agreement.json').write_text(json.dumps({'rows':len(records),'detectors':names,'agreement_matrix':{a:{b:sum(r['detectors'][a]['predicted_label']==r['detectors'][b]['predicted_label'] for r in records)/len(records) for b in names} for a in names}},indent=2)+'\n')
if __name__=='__main__':main()
