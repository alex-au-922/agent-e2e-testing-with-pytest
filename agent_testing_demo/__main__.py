import argparse
import json
from dataclasses import asdict
from typing import Annotated

import boto3
from botocore.config import Config
from pydantic import BaseModel, Field, HttpUrl, StringConstraints
from strands.models import BedrockModel

from .booking import BookingStore, book

MODEL_ID = "qwen3-1.7b"

NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Options(BaseModel):
    endpoint: HttpUrl
    table: Annotated[
        str, Field(min_length=3, max_length=255, pattern=r"^[A-Za-z0-9_.-]+$")
    ]
    crash_after_commit: bool
    confirmation_id: NonEmptyString
    prompt: NonEmptyString


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local booking agent.")
    parser.add_argument(
        "--endpoint",
        required=True,
        help="Local Floci endpoint for Bedrock and DynamoDB.",
    )
    parser.add_argument("--table", required=True)
    parser.add_argument(
        "--crash-after-commit",
        action="store_true",
        help="Local drill only. Stop after a new booking, before returning its receipt.",
    )
    commands = parser.add_subparsers(required=True)
    booking = commands.add_parser(
        "book", help="Complete a previously confirmed booking."
    )
    booking.add_argument("--confirmation-id", required=True)
    booking.add_argument("--prompt", required=True)
    options = Options.model_validate(vars(parser.parse_args()))

    endpoint = str(options.endpoint)
    session = boto3.Session(
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
    client = session.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        endpoint_url=endpoint,
        config=Config(read_timeout=2, retries={"total_max_attempts": 1}),
    )
    model = BedrockModel(
        model_id=MODEL_ID,
        endpoint_url=endpoint,
        boto_session=session,
        boto_client_config=Config(read_timeout=60, retries={"total_max_attempts": 1}),
        streaming=False,
        temperature=0,
        max_tokens=96,
    )
    result = book(
        BookingStore(client, options.table),
        model,
        options.confirmation_id,
        options.prompt,
        crash_after_commit=options.crash_after_commit,
    )
    print(json.dumps(asdict(result)))


if __name__ == "__main__":
    main()
