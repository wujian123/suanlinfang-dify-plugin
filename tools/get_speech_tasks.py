from __future__ import annotations

from typing import Any, Generator

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import SuanlinfangApiError, request_json


class GetSpeechTasksTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        api_key = self.runtime.credentials.get("api_key")
        raw = (tool_parameters.get("task_nos") or "").strip()
        task_nos = [t.strip() for t in raw.split(",") if t.strip()]
        if not task_nos:
            yield self.create_text_message("task_nos 不能为空（逗号分隔的任务编号）")
            return
        if len(task_nos) > 100:
            yield self.create_text_message("task_nos 数量须在 1~100 之间")
            return
        try:
            body = request_json(
                "GET", "/tts/tasks/batch?taskNos=" + ",".join(task_nos), api_key)
        except SuanlinfangApiError as exc:
            yield self.create_text_message(str(exc))
            return
        yield self.create_json_message(body)
