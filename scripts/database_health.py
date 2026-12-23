"""Print safe database diagnostics for local development."""
from llmguard.database import health


if __name__ == "__main__":
    result = health()
    print({"engine": result.engine, "configured_url": result.configured_url, "available": result.available, "detail": result.detail})
