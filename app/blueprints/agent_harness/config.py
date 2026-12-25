"""Agent Harness 专题自己的配置。

这个文件只读取当前目录下的 .env，不依赖项目根目录的 .env。
dotenv_values 直接返回文件内容，不会把变量写进整个应用的环境中。
"""

from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values


MODULE_DIR = Path(__file__).resolve().parent
ENV_FILE = MODULE_DIR / ".env"

# 明确给出路径，避免 dotenv 自动向上查找并读到项目根目录的 .env。
_ENV = dotenv_values(ENV_FILE)


@dataclass(frozen=True)
class HarnessConfig:
    """运行一次 Agent Harness 需要的配置。"""

    base_url: str
    api_key: str
    model_name: str
    max_steps: int
    trace_path: Path


config = HarnessConfig(
    base_url=_ENV.get("AGENT_HARNESS_BASE_URL", ""),
    api_key=_ENV.get("AGENT_HARNESS_API_KEY", ""),
    model_name=_ENV.get("AGENT_HARNESS_MODEL", ""),
    max_steps=int(_ENV.get("AGENT_HARNESS_MAX_STEPS", "5")),
    trace_path=MODULE_DIR / "traces" / "tracer.json",
)
