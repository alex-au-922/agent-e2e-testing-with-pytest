from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.parser import event_parser  # pyright: ignore[reportUnknownVariableType]
from aws_lambda_powertools.utilities.typing import LambdaContext
from boto3.session import Session
from botocore.config import Config
from pydantic import JsonValue
from strands.models import BedrockModel

from src.agent import BookingAgent
from src.booking import BookingStore
from src.errors import BookingNotCompleted
from src.models import BookingRequest, CheckIn, Request
from src.settings import Settings

logger = Logger(service="booking")


@logger.inject_lambda_context
@event_parser(model=Request)  # pyright: ignore[reportUntypedFunctionDecorator]
def handle(event: Request, context: LambdaContext) -> dict[str, JsonValue]:
    """Only booking needs the model. Ticket actions use the saved reservation."""
    settings = Settings.model_validate({})
    session = Session()
    store = BookingStore(
        session=session,
        table_name=settings.table_name,
    )
    match event.root:
        case BookingRequest() as request:
            model = BedrockModel(
                model_id=settings.model_id,
                boto_session=session,
                boto_client_config=Config(read_timeout=60),
                streaming=False,
                temperature=0,
                max_tokens=96,
            )
            agent = BookingAgent(
                store=store,
                model=model,
                confirmation_id=request.confirmation_id,
            )
            result = agent.run(request.prompt)
            if result is None:
                raise BookingNotCompleted("The agent did not complete the booking.")
        case CheckIn() as ticket:
            result = store.check_in(ticket=ticket)
        case ticket:
            result = store.cancel(ticket=ticket)
    logger.info("Booking action completed", booking_id=result.booking_id)
    return result.model_dump(mode="json")
