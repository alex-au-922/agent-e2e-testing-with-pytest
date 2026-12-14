import asyncio

import pytest
from pydantic import BaseModel
from strands.types.content import Message, Messages
from strands.types.streaming import StreamEvent
from strands.types.tools import ToolResultStatus

from agent_testing_demo.scripted_model import OUTCOME_UNKNOWN, ScriptedModel

PROMPT: Messages = [{"role": "user", "content": [{"text": "Book my seat."}]}]


def stream_events(model: ScriptedModel, messages: Messages) -> list[StreamEvent]:
    async def collect() -> list[StreamEvent]:
        return [event async for event in model.stream(messages)]

    return asyncio.run(collect())


def requested_call(model: ScriptedModel, messages: Messages) -> str:
    events = stream_events(model, messages)
    (block,) = [
        event["contentBlockStart"] for event in events if "contentBlockStart" in event
    ]
    assert "start" in block and "toolUse" in block["start"]

    call = block["start"]["toolUse"]
    assert call is not None and call["name"] == "reserve"
    last_event = events[-1]
    assert "messageStop" in last_event
    stop = last_event["messageStop"]
    assert "stopReason" in stop and stop["stopReason"] == "tool_use"
    return call["toolUseId"]


def tool_reply(
    tool_id: str, text: str, status: ToolResultStatus = "success"
) -> Message:
    return {
        "role": "user",
        "content": [
            {
                "toolResult": {
                    "toolUseId": tool_id,
                    "status": status,
                    "content": [{"text": text}],
                }
            }
        ],
    }


def test_model_config_updates_existing_settings() -> None:
    model = ScriptedModel()
    model.update_config(temperature=0.2, max_tokens=100)
    model.update_config(temperature=0.1)

    assert model.get_config() == {"temperature": 0.1, "max_tokens": 100}


def test_model_rejects_structured_output() -> None:
    class Receipt(BaseModel):
        booking_id: str

    with pytest.raises(NotImplementedError, match="emits tool calls and text"):
        ScriptedModel().structured_output(Receipt, PROMPT)


@pytest.mark.parametrize(
    "messages, error",
    [
        pytest.param([], "expected a user message", id="empty"),
        pytest.param(
            [{"role": "assistant", "content": [{"text": "Ready."}]}],
            "expected a user message",
            id="assistant-message",
        ),
        pytest.param(
            [tool_reply("unrequested-call", "booking-1")],
            "expected the original request",
            id="unsolicited-tool-result",
        ),
    ],
)
def test_model_rejects_invalid_first_turn(messages: Messages, error: str) -> None:
    with pytest.raises(RuntimeError, match=error):
        stream_events(ScriptedModel(), messages)


def test_model_rejects_result_from_a_different_call() -> None:
    model = ScriptedModel()
    requested_call(model, PROMPT)

    with pytest.raises(RuntimeError, match="expected a result from its last call"):
        stream_events(model, [tool_reply("unrelated-call", "booking-1")])


@pytest.mark.parametrize(
    "text, status",
    [
        pytest.param("Table unreachable", "error", id="tool-error"),
        pytest.param("", "success", id="empty-receipt"),
    ],
)
def test_model_rejects_a_result_without_a_booking_id(
    text: str, status: ToolResultStatus
) -> None:
    model = ScriptedModel()
    first_call = requested_call(model, PROMPT)

    with pytest.raises(RuntimeError, match="Unexpected reserve tool result"):
        stream_events(model, [tool_reply(first_call, text, status)])


def test_model_stops_when_the_outcome_is_unknown_after_retry() -> None:
    model = ScriptedModel()
    first_call = requested_call(model, PROMPT)
    print("收到确认单  →  要求调用 reserve")

    retry_call = requested_call(model, [tool_reply(first_call, OUTCOME_UNKNOWN)])
    assert retry_call != first_call
    print("第一次结果未知  →  再要求调用一次 reserve")

    with pytest.raises(RuntimeError, match="still unknown after one retry"):
        stream_events(model, [tool_reply(retry_call, OUTCOME_UNKNOWN)])
    print("第二次结果未知  →  停低报错，冇第三次调用")
