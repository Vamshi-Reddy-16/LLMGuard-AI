"""Small bounded HTTP harness for local smoke measurements."""
from __future__ import annotations
import argparse, json, statistics, time, urllib.request

def call(url: str) -> tuple[bool, float, int]:
    started=time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            return True, (time.perf_counter()-started)*1000, response.status
    except Exception:
        return False, (time.perf_counter()-started)*1000, 0

if __name__ == "__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--url", default="http://127.0.0.1:8000/api/health"); parser.add_argument("--requests", type=int, default=20); args=parser.parse_args()
    total=max(1,min(args.requests,200)); samples=[call(args.url) for _ in range(total)]; latencies=[item[1] for item in samples]; successes=sum(1 for item in samples if item[0])
    ordered=sorted(latencies); percentile=lambda p: ordered[min(len(ordered)-1,int(len(ordered)*p))]
    print(json.dumps({"url":args.url,"requests":total,"successful":successes,"error_rate":round((total-successes)/total,4),"mean_ms":round(statistics.mean(latencies),3),"median_ms":round(statistics.median(latencies),3),"p95_ms":round(percentile(.95),3),"p99_ms":round(percentile(.99),3)}, indent=2))
