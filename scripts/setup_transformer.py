"""Download the pinned prompt-injection detector to the local HF cache.

This command is optional and never runs during CI. It uses Transformers' default
safe loading path with remote code disabled. The model is not committed.
"""
from __future__ import annotations
import argparse
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MODEL="protectai/deberta-v3-base-prompt-injection-v2"
REVISION="90c9989b1a342275dd0d1a95aad283c04e075671"
def main():
    p=argparse.ArgumentParser(); p.add_argument('--model',default=MODEL); p.add_argument('--revision',default=REVISION); a=p.parse_args()
    AutoTokenizer.from_pretrained(a.model, revision=a.revision, trust_remote_code=False)
    model=AutoModelForSequenceClassification.from_pretrained(a.model, revision=a.revision, trust_remote_code=False)
    print({'model':a.model,'revision':a.revision,'labels':model.config.id2label,'cached':True})
if __name__=='__main__': main()
