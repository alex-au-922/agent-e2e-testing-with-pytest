"""Emit a predictable booking conversation through the Strands model interface."""

from collections.abc import AsyncGenerator, AsyncIterator
from uuid import uuid4

from pydantic import BaseModel
from strands.models import Model
from strands.types.content import Messages
from strands.types.streaming import StreamEvent

OUTCOME_UNKNOWN = "outcome_unknown"


class ScriptedModel(Model):
    def __init__(self) -> None:
        self._config: dict[str, object] = {}
        self._last_tool_id: str | None = None
        self._attempts = 0

    def update_config(self, **model_config: object) -> None:
        self._config.update(model_config)

    def get_config(self) -> dict[str, object]:
        return self._config.copy()

    def structured_output(
        self,
        output_model: type[BaseModel],
        prompt: Messages,
        system_prompt: str | None = None,
        **kwargs: object,
    ) -> AsyncGenerator[dict[str, object]]:
        raise NotImplementedError("The booking script emits tool calls and text.")

    async def stream(
        self, messages: Messages, *args: object, **kwargs: object
    ) -> AsyncIterator[StreamEvent]:
        if not messages or messages[-1]["role"] != "user":
            raise RuntimeError(
                "The booking script expected a user message or tool result."
            )

        results = [
            block["toolResult"]
            for block in messages[-1]["content"]
            if "toolResult" in block
        ]
        if self._last_tool_id is None:
            if results:
                raise RuntimeError("The booking script expected the original request.")
        else:
            if len(results) != 1 or results[0]["toolUseId"] != self._last_tool_id:
                raise RuntimeError(
                    "The booking script expected a result from its last call."
                )

            result = results[0]
            content = result["content"]
            reply = content[0].get("text") if len(content) == 1 else None
            if result["status"] != "success" or not reply:
                raise RuntimeError(f"Unexpected reserve tool result: {result!r}")

            if reply != OUTCOME_UNKNOWN:
                yield {"messageStart": {"role": "assistant"}}
                yield {"contentBlockDelta": {"delta": {"text": reply}}}
                yield {"contentBlockStop": {}}
                yield {"messageStop": {"stopReason": "end_turn"}}
                return

            if self._attempts == 2:
                raise RuntimeError(
                    "The booking outcome is still unknown after one retry."
                )

        self._attempts += 1
        self._last_tool_id = uuid4().hex
        yield {"messageStart": {"role": "assistant"}}
        yield {
            "contentBlockStart": {
                "start": {
                    "toolUse": {"name": "reserve", "toolUseId": self._last_tool_id}
                }
            }
        }
        yield {"contentBlockDelta": {"delta": {"toolUse": {"input": "{}"}}}}
        yield {"contentBlockStop": {}}
        yield {"messageStop": {"stopReason": "tool_use"}}
