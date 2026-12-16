"""Validate a confirmed booking and run one agent for this request."""

from dataclasses import asdict
from typing import Annotated

from boto3.session import Session
from botocore.config import Config
from pydantic import BaseModel, StringConstraints
from strands.models import BedrockModel

from src.agent import BookingAgent
from src.booking import BookingStore
from src.settings import Settings

NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class BookingRequest(BaseModel, extra="forbid"):
    confirmation_id: NonEmptyString
    prompt: NonEmptyString


def handle(event: dict[str, object], context: object) -> dict[str, object]:
    request = BookingRequest.model_validate(event)
    settings = Settings.model_validate({})
    session = Session()
    client = session.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        config=Config(read_timeout=2),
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
        store=BookingStore(client, settings.table_name),
        model=model,
        confirmation_id=request.confirmation_id,
    )
    return asdict(agent.run(request.prompt))
