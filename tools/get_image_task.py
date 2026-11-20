from __future__ import annotations

from typing import Any, Generator

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import SuanlinfangApiError, request_json


class GetImageTaskTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        api_key = self.runtime.credentials.get("api_key")
        task_no = (tool_parameters.get("task_no") or "").strip()
        if not task_no:
            yield self.create_text_message("task_no 不能为空")
            return
        try:
            body = request_json("GET", f"/image/tasks/{task_no}", api_key)
        except SuanlinfangApiError as exc:
            yield self.create_text_message(str(exc))
            return
        payload: dict[str, Any] = {"status": body.get("status", "")}
        if body.get("resultUrl"):
            payload["resultUrl"] = body["resultUrl"]
        if body.get("inputUrl"):
            payload["inputUrl"] = body["inputUrl"]
        if body.get("expireAt"):
            payload["expireAt"] = body["expireAt"]
        if body.get("errorMsg"):
            payload["errorMsg"] = body["errorMsg"]
        yield self.create_json_message(payload)
