"""Backend settings: defaults from environment variables, changeable per browser session.

| Variable            | Default                 | Meaning                                        |
|---------------------|-------------------------|------------------------------------------------|
| UI_BACKEND_MODE     | demo                    | `demo` (built-in data) or `live` (your APIs)   |
| RAG_API_URL         | http://localhost:8000   | Knowledge assistant FastAPI base URL           |
| AGENT_API_URL       | http://localhost:8001   | Data agent FastAPI base URL                    |
| UI_API_TIMEOUT      | 30                      | Seconds to wait for ordinary API calls         |
| UI_API_TOKEN        | (unset)                 | Sent as `Authorization: Bearer <token>`        |
| UI_DEMO_STEP_DELAY  | 0.8                     | Seconds between demo agent steps               |
| UI_DEMO_LATENCY     | 0.35                    | Simulated demo answer latency in seconds       |

A `.env` file in the project root is read at start-up; real environment variables win.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

Mode = Literal["demo", "live"]
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"


def load_dotenv(path: Path = ENV_FILE) -> None:
    """Read KEY=VALUE lines without overriding variables that are already set."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except ValueError:
        return default


@dataclass(frozen=True)
class BackendSettings:
    mode: Mode = "demo"
    rag_url: str = "http://localhost:8000"
    agent_url: str = "http://localhost:8001"
    timeout_s: float = 30.0
    api_token: str | None = None
    demo_step_delay_s: float = 0.8
    demo_latency_s: float = 0.35

    @property
    def is_demo(self) -> bool:
        return self.mode == "demo"

    @classmethod
    def from_env(cls) -> BackendSettings:
        load_dotenv()
        mode = os.environ.get("UI_BACKEND_MODE", "demo").strip().lower()
        return cls(
            mode="live" if mode in {"live", "http", "api"} else "demo",
            rag_url=os.environ.get("RAG_API_URL", cls.rag_url).strip().rstrip("/"),
            agent_url=os.environ.get("AGENT_API_URL", cls.agent_url).strip().rstrip("/"),
            timeout_s=_env_float("UI_API_TIMEOUT", cls.timeout_s),
            api_token=os.environ.get("UI_API_TOKEN") or None,
            demo_step_delay_s=_env_float("UI_DEMO_STEP_DELAY", cls.demo_step_delay_s),
            demo_latency_s=_env_float("UI_DEMO_LATENCY", cls.demo_latency_s),
        )
