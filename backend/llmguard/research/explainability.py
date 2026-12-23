"""Sanitized research explanations for lexical models."""
from __future__ import annotations
import time
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from ..dataset import build_dataset,group_split
from ..dlp import mask
def explain_text(text,top_k=8):
    started=time.perf_counter();safe=mask(text);rows=build_dataset();train,_,_=group_split(rows);vectorizer=TfidfVectorizer(ngram_range=(1,2));x=vectorizer.fit_transform([r.text for r in train]);model=LogisticRegression(max_iter=1000,random_state=42).fit(x,[r.label for r in train]);query=vectorizer.transform([safe]);score=float(model.predict_proba(query)[0,1]);coefs=model.coef_[0];values=query.toarray()[0];indices=[i for i in range(len(values)) if values[i]>0];indices=sorted(indices,key=lambda i:abs(values[i]*coefs[i]),reverse=True)[:top_k];features=vectorizer.get_feature_names_out();return {'model_id':'research-logistic-word-tfidf','prediction':int(score>=.5),'score':round(score,6),'method':'signed_tf_idf_coefficient_contribution','contributing_features':[{'feature':features[i],'contribution':round(float(values[i]*coefs[i]),6)} for i in indices],'limitations':['Feature contributions are statistical associations, not causal explanations.','Sensitive spans are redacted before modeling.'],'runtime_ms':round((time.perf_counter()-started)*1000,3)}
