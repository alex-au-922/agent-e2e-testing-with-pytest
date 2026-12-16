"""Ask for a proposed tool call without giving the model a tool executor."""

from mypy_boto3_bedrock_runtime import BedrockRuntimeClient
from mypy_boto3_dynamodb import DynamoDBClient


def test_model_requests_tool_without_writing(
    bedrock_client: BedrockRuntimeClient,
    model_id: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """A model can request a tool without itself writing the booking."""
    # Ask Bedrock for the next action, with no executor attached.
    for prompt, reason in [
        ("我确认报名，帮我留一个位。", "tool_use"),
        ("我净系问吓，唔报名。", "end_turn"),
    ]:
        print(f"「{prompt}」")
        response = bedrock_client.converse(
            modelId=model_id,
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            toolConfig={
                "tools": [
                    {
                        "toolSpec": {
                            "name": "reserve",
                            "description": "Reserve the seat the caller already confirmed.",
                            "inputSchema": {
                                "json": {"type": "object", "properties": {}}
                            },
                        }
                    }
                ]
            },
            inferenceConfig={"maxTokens": 72, "temperature": 0.0},
        )
        output = response["output"]
        assert "message" in output
        content = output["message"]["content"]
        assert response["stopReason"] == reason, content
        if reason == "tool_use":
            (call,) = [block["toolUse"] for block in content if "toolUse" in block]
            assert call["name"] == "reserve"
            print(f"确认报名  |  {model_id} → toolUse  {call['name']}")
        else:
            assert all("toolUse" not in block for block in content)
            assert any(block.get("text") for block in content)
            print(f"只系查询  |  {model_id} → 文字答复，冇叫工具")

    # Tool suggestions alone must leave all ten seats available.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "10"}}]
    print("净系问模型  |  工具执行 0 次  |  名单 0 笔  |  剩 10 个位")
