from __future__ import annotations

import time
from typing import Any, Generator

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import (
    IMAGE_POLL_INTERVAL_SECONDS,
    IMAGE_TERMINAL_STATUSES,
    SuanlinfangApiError,
    request_json,
    submit_image_task_from_url,
)


class GenerateImageTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        api_key = self.runtime.credentials.get("api_key")
        prompt = (tool_parameters.get("prompt") or "").strip()
        if not prompt:
            yield self.create_text_message("prompt 不能为空")
            return
        model = (tool_parameters.get("model") or "").strip() or None
        init_image_url = (tool_parameters.get("init_image_url") or "").strip() or None
        seed_raw = (tool_parameters.get("seed") or "").strip()
        seed: int | None = None
        if seed_raw:
            try:
                seed = int(seed_raw)
                if seed < 0:
                    raise ValueError("seed 须为非负整数")
            except ValueError as exc:
                yield self.create_text_message(f"seed 参数不合法：{exc}")
                return
        try:
            wait_seconds = int((tool_parameters.get("wait_seconds") or "").strip() or 120)
        except ValueError:
            yield self.create_text_message("wait_seconds 必须是整数（10~300）")
            return
        wait_seconds = max(10, min(wait_seconds, 300))

        try:
            task_no, resolved_model = submit_image_task_from_url(
                api_key, prompt, model=model, init_image_url=init_image_url, seed=seed
            )
        except (SuanlinfangApiError, ValueError) as exc:
            yield self.create_text_message(str(exc))
            return

        elapsed = 0
        while True:
            time.sleep(IMAGE_POLL_INTERVAL_SECONDS)
            elapsed += int(IMAGE_POLL_INTERVAL_SECONDS)
            try:
                body = request_json("GET", f"/image/tasks/{task_no}", api_key)
            except SuanlinfangApiError as exc:
                yield self.create_text_message(str(exc))
                return
            status = body.get("status", "")
            if status in IMAGE_TERMINAL_STATUSES:
                break
            if elapsed >= wait_seconds:
                yield self.create_json_message(
                    {
                        "status": status,
                        "taskNo": task_no,
                        "model": resolved_model,
                        "hint": f"仍在生成（已等待 {wait_seconds} 秒，任务不丢失），请调用 get_image_task 继续查询",
                    }
                )
                return

        if status in ("failed", "expired"):
            yield self.create_text_message(
                f"生图任务失败：{body.get('errorMsg') or '未知原因'}（失败不扣费，可调整 prompt/参考图后重试）"
            )
            return
        payload: dict[str, Any] = {
            "status": "success",
            "taskNo": task_no,
            "model": resolved_model,
            "resultUrl": body.get("resultUrl", ""),
            "note": "下载链接 1 小时内有效，请提醒用户及时下载转存",
        }
        if body.get("inputUrl"):
            payload["inputUrl"] = body["inputUrl"]
        if body.get("expireAt"):
            payload["expireAt"] = body["expireAt"]
        if body.get("seed") is not None:
            payload["seed"] = body["seed"]
        yield self.create_json_message(payload)
