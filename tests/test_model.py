"""验证本地模型何时请求调用报名工具，测试本身不执行工具。"""

from mypy_boto3_bedrock_runtime import BedrockRuntimeClient
from mypy_boto3_dynamodb import DynamoDBClient


def test_model_requests_tool_without_writing(
    bedrock_client: BedrockRuntimeClient,
    model_id: str,
    dynamodb_client: DynamoDBClient,
    bookings_table: str,
) -> None:
    """直接问本地 Qwen，区分确认报名和普通咨询。

    确认报名时应返回调用 reserve 的请求，咨询时应只回复文字。
    这里没有执行工具，所以名单为空，10 个名额都还在。
    """
    # Ask Bedrock for the next action, with no executor attached.
    for prompt, reason in [
        ("我确认报名，请帮我留一个名额。", "tool_use"),
        ("我只是咨询一下，不报名。", "end_turn"),
    ]:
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
        else:
            assert all("toolUse" not in block for block in content)
            assert any(block.get("text") for block in content)

    # Tool suggestions alone must leave all ten seats available.
    items = dynamodb_client.scan(TableName=bookings_table, ConsistentRead=True)["Items"]
    assert items == [{"pk": {"S": "capacity"}, "remaining": {"N": "10"}}]
