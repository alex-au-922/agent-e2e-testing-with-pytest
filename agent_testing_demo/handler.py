"""Public event for the local booking Lambda. Infrastructure belongs to the deployment."""

import os
from dataclasses import asdict
from typing import Annotated

import boto3
from botocore.config import Config
from pydantic import BaseModel, StringConstraints
from strands.models import BedrockModel

from .booking import BookingStore, book

NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class BookingRequest(BaseModel, extra="forbid"):
    confirmation_id: NonEmptyString
    prompt: NonEmptyString


def handle(event: dict[str, object], context: object) -> dict[str, object]:
    request = BookingRequest.model_validate(event)
    session = boto3.Session(
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
    client = session.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        endpoint_url=os.environ["DYNAMODB_ENDPOINT"],
        config=Config(read_timeout=2, retries={"total_max_attempts": 1}),
    )
    model = BedrockModel(
        model_id="qwen3-1.7b",
        endpoint_url="http://floci:4566",
        boto_session=session,
        boto_client_config=Config(read_timeout=60, retries={"total_max_attempts": 1}),
        streaming=False,
        temperature=0,
        max_tokens=96,
    )
    result = book(
        BookingStore(client, os.environ["BOOKINGS_TABLE"]),
        model,
        request.confirmation_id,
        request.prompt,
    )
    return asdict(result)
