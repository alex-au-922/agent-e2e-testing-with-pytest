"""Disposable AWS endpoints and separate Lambda runtimes for each pytest case."""

import json
from collections.abc import Generator, Iterator
from contextlib import ExitStack, closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, cast
from uuid import uuid4

import boto3
import docker
import pytest
from botocore.config import Config
from docker import DockerClient
from testcontainers.core.container import DockerContainer
from testcontainers.core.network import Network
from testcontainers.core.wait_strategies import HttpWaitStrategy, LogMessageWaitStrategy

from tests.lambda_image import build_image, collect_coverage, runtime
from tests.local_model import model_file

if TYPE_CHECKING:
    from mypy_boto3_dynamodb import DynamoDBClient
    from mypy_boto3_lambda import LambdaClient

MODEL_ID = "qwen3-1.7b"


@dataclass(frozen=True)
class BookingTable:
    endpoint: str
    name: str
    client: DynamoDBClient
    test_id: str


@dataclass(frozen=True)
class FaultProxy:
    endpoint: str
    fault: str
    container: DockerContainer


@pytest.fixture(scope="session")
def docker_network() -> Iterator[Network]:
    with Network() as network:
        yield network


def local_service(image: str, port: int) -> DockerContainer:
    service = DockerContainer(image)
    # Docker supports a host address plus a dynamic port. Testcontainers types
    # expose only the simpler integer form, which binds every host interface.
    service.ports[str(port)] = ("127.0.0.1", None)  # pyright: ignore[reportArgumentType]
    return service


def inference(network: Network) -> DockerContainer:
    return (
        DockerContainer(
            "ghcr.io/ggml-org/llama.cpp:server"
            "@sha256:9547102e04ebb17443c8251ee0dd7fddfe4ecfe5a770d8a8dfba6ad12abc84b0"
        )
        .with_network(network)
        .with_network_aliases("inference")
        .with_volume_mapping(model_file(), "/models/booking.gguf", mode="ro")
        .with_command(
            f"-m /models/booking.gguf --alias {MODEL_ID} --host 0.0.0.0 --port 8080 "
            "--no-ui --jinja --reasoning off --parallel 2 --ctx-size 8192 "
            "--threads 6 --temp 0 --seed 42"
        )
        .waiting_for(
            LogMessageWaitStrategy("listening on http").with_startup_timeout(120)
        )
    )


@pytest.fixture(scope="session")
def endpoint(docker_network: Network, request: pytest.FixtureRequest) -> Iterator[str]:
    session_id = uuid4().hex[:12]
    name = f"floci-booking-{session_id}"
    port = 4566
    floci = (
        local_service(
            "floci/floci:2.3.0"
            "@sha256:e0b292df4dc9559b7b1bf4f51bdda4bb8e269276236438cd03cae661260ea8a9",
            port,
        )
        .with_network(docker_network)
        .with_network_aliases("floci")
        .with_name(name)
        .with_volume_mapping("/var/run/docker.sock", "/var/run/docker.sock", "rw")
        .with_env("FLOCI_HOSTNAME", name)
        .with_env("FLOCI_BASE_URL", f"http://{name}:4566")
        .with_env("FLOCI_SERVICES_DOCKER_NETWORK", docker_network.name)
        .with_env("FLOCI_SERVICES_LAMBDA_DOCKER_HOST_OVERRIDE", name)
        .with_env("FLOCI_SERVICES_LAMBDA_EPHEMERAL", "false")
        .with_env("FLOCI_DOCKER_RESOURCE_NAMESPACE", session_id)
        .with_env("FLOCI_DNS_CONTAINER_FALLBACK_ENABLED", "false")
        .waiting_for(HttpWaitStrategy(port, "/_floci/health"))
    )
    with ExitStack() as services:
        if getattr(request, "param", "proxy") == "proxy":
            services.enter_context(inference(docker_network))
            floci.with_env("FLOCI_SERVICES_BEDROCK_RUNTIME_BACKEND", "proxy")
            floci.with_env(
                "FLOCI_SERVICES_BEDROCK_RUNTIME_PROXY_URL", "http://inference:8080/v1"
            )
            floci.with_env("FLOCI_SERVICES_BEDROCK_RUNTIME_PROXY_PASSTHROUGH", "true")
        services.enter_context(floci)
        yield f"http://{floci.get_container_host_ip()}:{floci.get_exposed_port(port)}"


@pytest.fixture
def fault_proxy(
    docker_network: Network, request: pytest.FixtureRequest, tmp_path: Path
) -> Iterator[FaultProxy]:
    fault = cast(str, request.param)
    alias = f"openresty-{uuid4().hex[:12]}"
    mode = tmp_path / "fault_mode.lua"
    mode.write_text(f"return {json.dumps(fault)}\n")
    scripts = Path(__file__).with_name("openresty")
    port = 8080
    with (
        local_service(
            "openresty/openresty:1.29.2.5-1-alpine"
            "@sha256:57ff12584886d4bdcd415b52580ef194d06f361ebaeb07f9155b1af8ac957cf6",
            port,
        )
        .with_network(docker_network)
        .with_network_aliases(alias)
        .with_volume_mapping(
            scripts / "nginx.conf", "/usr/local/openresty/nginx/conf/nginx.conf"
        )
        .with_volume_mapping(scripts / "booking_fault.lua", "/faults/booking_fault.lua")
        .with_volume_mapping(mode, "/faults/fault_mode.lua")
        .waiting_for(HttpWaitStrategy(port, "/health"))
    ) as container:
        yield FaultProxy(
            f"http://{alias}:{port}",
            fault,
            container,
        )


@pytest.fixture
def table(endpoint: str, request: pytest.FixtureRequest) -> Iterator[BookingTable]:
    client = boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        endpoint_url=endpoint,
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )
    name = f"bookings-{uuid4().hex}"
    client.create_table(
        TableName=name,
        AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}],
        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
        BillingMode="PAY_PER_REQUEST",
    )
    client.get_waiter("table_exists").wait(
        TableName=name, WaiterConfig={"Delay": 1, "MaxAttempts": 20}
    )
    try:
        client.put_item(
            TableName=name, Item={"pk": {"S": "capacity"}, "remaining": {"N": "10"}}
        )
        yield BookingTable(endpoint, name, client, request.node.nodeid)
    finally:
        client.delete_table(TableName=name)
        client.close()


@pytest.fixture(scope="session")
def docker_client() -> Iterator[DockerClient]:
    with closing(docker.from_env()) as client:
        yield client


@pytest.fixture(scope="session")
def lambda_image(docker_client: DockerClient) -> str:
    return build_image(docker_client)


@pytest.fixture(scope="session")
def lambda_client(endpoint: str) -> Iterator[LambdaClient]:
    client = boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "lambda",
        endpoint_url=endpoint,
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",
        config=Config(read_timeout=150, retries={"total_max_attempts": 1}),
    )
    with closing(client):
        yield client


@dataclass(frozen=True)
class BookingLambda:
    name: str
    client: LambdaClient


@dataclass(frozen=True)
class Deployment:
    client: LambdaClient
    docker: DockerClient
    image: str
    table: BookingTable

    @contextmanager
    def deploy(self, proxy: FaultProxy | None = None) -> Generator[BookingLambda]:
        name = f"book-{uuid4().hex}"
        self.client.create_function(
            FunctionName=name,
            PackageType="Image",
            Code={"ImageUri": self.image},
            ImageConfig={"Command": ["agent_testing_demo.handler.handle"]},
            Role="arn:aws:iam::000000000000:role/local-booking",
            Timeout=120,
            MemorySize=1024,
            Environment={
                "Variables": {
                    "BOOKINGS_TABLE": self.table.name,
                    "DYNAMODB_ENDPOINT": proxy.endpoint
                    if proxy
                    else "http://floci:4566",
                    "COVERAGE_CONTEXT": self.table.test_id,
                }
            },
        )
        try:
            yield BookingLambda(name, self.client)
        finally:
            try:
                collect_coverage(runtime(self.docker, name))
            finally:
                self.client.delete_function(FunctionName=name)


@pytest.fixture
def deployment(
    lambda_client: LambdaClient,
    docker_client: DockerClient,
    lambda_image: str,
    table: BookingTable,
) -> Deployment:
    return Deployment(lambda_client, docker_client, lambda_image, table)


@pytest.fixture
def function(deployment: Deployment) -> Iterator[BookingLambda]:
    with deployment.deploy() as deployed:
        yield deployed
