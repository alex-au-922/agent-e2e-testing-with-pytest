from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.parser import event_parser  # pyright: ignore[reportUnknownVariableType]
from aws_lambda_powertools.utilities.typing import LambdaContext
from boto3.session import Session
from botocore.config import Config
from pydantic import JsonValue
from strands.models import BedrockModel

from src.agent import BookingAgent
from src.booking import BookingStore
from src.models import BookingRequest
from src.settings import Settings

logger = Logger(service="booking")


@logger.inject_lambda_context
@event_parser(model=BookingRequest)  # pyright: ignore[reportUntypedFunctionDecorator]
def handle(event: BookingRequest, context: LambdaContext) -> dict[str, JsonValue]:
    """Reserve one seat for a validated confirmation and return its receipt."""
    settings = Settings.model_validate({})
    session = Session()
    store = BookingStore(
        client=session.client(  # pyright: ignore[reportUnknownMemberType]
            "dynamodb", config=Config(read_timeout=2)
        ),
        table_name=settings.table_name,
    )
    model = BedrockModel(
        model_id=settings.model_id,
        boto_session=session,
        boto_client_config=Config(read_timeout=60),
        streaming=False,
        temperature=0,
        max_tokens=96,
    )
    agent = BookingAgent(
        store=store, model=model, confirmation_id=event.confirmation_id
    )
    result = agent.run(event.prompt)
    logger.info(
        "Booking completed", booking_id=result.booking_id, tool_calls=result.tool_calls
    )
    return result.model_dump(mode="json")
