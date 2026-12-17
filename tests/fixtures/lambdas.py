"""Declare lambdas fixture values and own their resource cleanup."""

import io
import shutil
import tarfile
import textwrap
from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import pytest
from docker import DockerClient
from mypy_boto3_lambda import LambdaClient
from testcontainers.core.image import DockerImage

from tests.fixtures import ROLE, ROOT


@pytest.fixture(scope="session")
def lambda_image(
    session_id: str, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[str]:
    """Build one instrumented Lambda image from an inline Dockerfile."""
    build_dir = tmp_path_factory.mktemp("lambda_build")
    (build_dir / "Dockerfile").write_text(
        textwrap.dedent(
            r"""
                FROM public.ecr.aws/lambda/python:3.14@sha256:fc4e15a5e09e2c9b6184810ea0fdc87afe1c1c734c98cbe27d739a35c3f15e7e AS base

                FROM ghcr.io/astral-sh/uv:0.9.2@sha256:6dbd7c42a9088083fa79e41431a579196a189bcee3ae68ba904ac2bf77765867 AS uv
                FROM base AS builder
                COPY --from=uv /uv /usr/local/bin/uv
                COPY pyproject.toml uv.lock /build/
                WORKDIR /build
                RUN uv export --frozen --no-dev --group runtime --format requirements-txt --output-file /tmp/requirements.txt \
                    && uv pip install --python /var/lang/bin/python3 --target /packages --require-hashes --requirements /tmp/requirements.txt

                FROM base
                COPY --from=builder /packages ${LAMBDA_TASK_ROOT}/
                COPY pyproject.toml /build/pyproject.toml
                ENV AWS_EXECUTION_ENV=AWS_Lambda_python3.14 \
                    COVERAGE_FILE=/tmp/coverage/.coverage OTEL_SDK_DISABLED=true
                COPY src /var/task/src
                WORKDIR /var/task
                ENTRYPOINT [ \
                    "/var/lang/bin/python3", \
                    "-m", "coverage", "run", \
                    "--rcfile=/build/pyproject.toml", \
                    "--save-signal=USR1", \
                    "-m", "awslambdaric" \
                ]
            """,
        ).strip()
        + "\n"
    )
    shutil.copytree(
        ROOT / "src", build_dir / "src", ignore=shutil.ignore_patterns("__pycache__")
    )
    for name in ("pyproject.toml", "uv.lock"):
        shutil.copy(ROOT / name, build_dir / name)
    with DockerImage(
        build_dir,
        tag=f"booking-lambdas:{session_id}",
        labels={"pytest.session": session_id},
    ) as image:
        yield str(image)


def _collect_coverage(client: DockerClient, function_name: str) -> None:
    """Signal native coverage and copy only after its completed file appears."""
    containers = client.containers.list(
        filters={
            "label": [
                "io.floci.service=lambda",
                f"io.floci.resource-id={function_name}",
            ]
        }
    )
    for container in containers:
        container.kill(signal="SIGUSR1")
        # coverage.py closes the database before adding its final hash suffix.
        result = container.exec_run(
            [
                "timeout",
                "10",
                "sh",
                "-c",
                "until ls /tmp/coverage/.coverage.*.H*h >/dev/null 2>&1; do sleep 0.05; done",
            ]
        )
        assert result.exit_code == 0, result.output
        archive, _ = container.get_archive("/tmp/coverage")
        with tarfile.open(fileobj=io.BytesIO(b"".join(archive))) as saved:
            for member in saved.getmembers():
                if member.isfile() and Path(member.name).name.startswith(".coverage."):
                    content = saved.extractfile(member)
                    assert content is not None
                    target = (
                        ROOT
                        / "output/coverage"
                        / f"{Path(member.name).name}.{container.short_id}"
                    )
                    target.write_bytes(content.read())


@pytest.fixture
def test_function_name(request: pytest.FixtureRequest) -> str:
    """Carry the test name and case parameters into coverage.py."""
    return request.node.name


@pytest.fixture
def function_count() -> int:
    """Use two isolated runtimes only for recovery or concurrency tests."""
    return 1


@pytest.fixture
def booking_functions(
    lambda_client: LambdaClient,
    lambda_image: str,
    bookings_table: str,
    model_id: str,
    floci_internal_url: str,
    bedrock_internal_url: str,
    fault_proxy_internal_url: str,
    docker_client: DockerClient,
    test_function_name: str,
    function_count: int,
) -> Iterator[list[str]]:
    """Register this test's functions with one shared table and test name."""
    names: list[str] = []
    arns: list[str] = []
    try:
        for _ in range(function_count):
            name = f"booking-{uuid4().hex}"
            response = lambda_client.create_function(
                FunctionName=name,
                Role=ROLE,
                PackageType="Image",
                Code={"ImageUri": lambda_image},
                ImageConfig={"Command": ["src.handler.handle"]},
                Timeout=120,
                MemorySize=1024,
                Environment={
                    "Variables": {
                        "BOOKING_TABLE_NAME": bookings_table,
                        "BOOKING_MODEL_ID": model_id,
                        "AWS_ENDPOINT_URL": floci_internal_url,
                        "AWS_ENDPOINT_URL_BEDROCK_RUNTIME": bedrock_internal_url,
                        "HTTP_PROXY": fault_proxy_internal_url,
                        "AWS_MAX_ATTEMPTS": "1",
                        "COVERAGE_CONTEXT": test_function_name,
                    }
                },
            )
            names.append(name)
            arns.append(response["FunctionArn"])
        yield arns
    finally:
        try:
            for name in names:
                _collect_coverage(docker_client, name)
        finally:
            for name in names:
                lambda_client.delete_function(FunctionName=name)


@pytest.fixture
def booking_function(booking_functions: list[str]) -> str:
    """Expose the single ARN to a test that needs only one function."""
    (arn,) = booking_functions
    return arn
