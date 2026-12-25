"""轨迹记录器：保存 Harness 每一轮的输入、回复和工具结果。"""

import json
from pathlib import Path
from typing import Any


class Tracer:
    """把运行步骤保存在内存中，并可写入 JSON 文件。"""

    def __init__(self):
        self.events: list[dict[str, Any]] = []

    def record(self, step: str, payload: dict[str, Any]) -> None:
        """添加一条轨迹事件。"""
        self.events.append({"step": step, "payload": payload})

    def save(self, path: Path) -> None:
        """把本次运行轨迹写到指定文件，便于打开查看。"""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.events, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
