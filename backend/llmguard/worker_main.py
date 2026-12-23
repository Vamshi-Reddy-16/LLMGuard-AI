"""Dedicated worker readiness process used by the optional compose profile."""
from __future__ import annotations
import os, time
from .inference_worker import InferenceWorker

def main() -> None:
    if os.getenv("LLMGUARD_JOB_MODE", "local").lower() == "redis":
        from .distributed_worker import DistributedWorker
        DistributedWorker().run_forever()
        return
    worker = InferenceWorker()
    print({"component": "inference-worker", "status": worker.status(), "pid": os.getpid()}, flush=True)
    try:
        while True: time.sleep(30)
    except KeyboardInterrupt: worker.shutdown()

if __name__ == "__main__": main()
