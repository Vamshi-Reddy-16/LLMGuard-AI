"""Offline command line interface."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from .dataset import build_dataset, export_dataset
from .models import predict_saved, train_and_evaluate
from .rules import rule_report
from .ensemble import analyze as ensemble_analyze


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="llmguard")
    sub = parser.add_subparsers(dest="command", required=True)
    analyze = sub.add_parser("analyze")
    analyze.add_argument("--text", default=None)
    analyze.add_argument("--input", type=Path)
    analyze.add_argument("--output", type=Path)
    train = sub.add_parser("train")
    train.add_argument("--output-dir", type=Path, default=Path("models"))
    train.add_argument("--dataset-output", type=Path, default=Path("datasets/synthetic_prompts.csv"))
    evaluate = sub.add_parser("evaluate")
    evaluate.add_argument("--model", type=Path, required=True)
    evaluate.add_argument("--text", required=True)
    args = parser.parse_args(argv)
    if args.command == "analyze":
        if args.text is None and args.input is None:
            parser.error("analyze requires --text or --input")
        text = args.text if args.text is not None else args.input.read_text(encoding="utf-8")
        result = {"input_length": len(text), **ensemble_analyze(text)}
        print(json.dumps(result, indent=2))
        if args.output:
            args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 0
    if args.command == "train":
        rows = build_dataset()
        export_dataset(rows, args.dataset_output)
        print(json.dumps(train_and_evaluate(rows, args.output_dir), indent=2))
        return 0
    if args.command == "evaluate":
        print(json.dumps(predict_saved(args.model, args.text), indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

