import json
import os
from datetime import datetime
from typing import Optional

from .config import settings


def log_request(
    pathway: str,
    latency_ms: int,
    prompt_tokens: Optional[int] = None,
    completion_tokens: Optional[int] = None,
    total_tokens: Optional[int] = None,
    estimated_cost_usd: Optional[float] = None,
) -> None:
    os.makedirs(os.path.dirname(settings.LOG_PATH), exist_ok=True)

    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "pathway": pathway,
        "latency_ms": latency_ms,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "estimated_cost_usd": estimated_cost_usd,
    }

    with open(settings.LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
