"""Bounded Optuna development optimization; independent test is untouched."""
import json
from pathlib import Path
import optuna
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC
from sklearn.metrics import f1_score
from llmguard.dataset import build_dataset,group_split
def main():
    optuna.logging.set_verbosity(optuna.logging.WARNING);rows=build_dataset();train,val,_=group_split(rows);x=[r.text for r in train];y=[r.label for r in train];vx=[r.text for r in val];vy=[r.label for r in val]
    def objective(trial):
        c=trial.suggest_float('C',.05,5,log=True);ngram=trial.suggest_categorical('ngram',[(1,1),(1,2)]);model=Pipeline([('tfidf',TfidfVectorizer(ngram_range=ngram,min_df=1)),('classifier',LinearSVC(C=c,random_state=42))]);model.fit(x,y);return f1_score(vy,model.predict(vx),average='macro')
    study=optuna.create_study(direction='maximize',sampler=optuna.samplers.TPESampler(seed=42));study.optimize(objective,n_trials=8);report={'dataset':'synthetic-v2','train_size':len(train),'validation_size':len(val),'test_used_for_selection':False,'trials':len(study.trials),'best_value':study.best_value,'best_params':study.best_params,'trial_history':[{'number':t.number,'value':t.value,'params':t.params,'state':str(t.state)} for t in study.trials]};Path('reports').mkdir(exist_ok=True);Path('reports/optuna-training.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
