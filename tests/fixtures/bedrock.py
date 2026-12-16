"""Keep the verified model weights outside both the checkout and test copies."""

import hashlib
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

import pytest
from testcontainers.core.container import DockerContainer
from testcontainers.core.network import Network
from testcontainers.core.wait_strategies import LogMessageWaitStrategy

MODEL_FILE = "Qwen3-1.7B-Q8_0.gguf"
URL = (
    "https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/"
    "90862c4b9d2787eaed51d12237eafdfe7c5f6077/" + MODEL_FILE
)
SHA256 = "061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a"


def verify(path: Path) -> None:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(1024 * 1024):
            digest.update(chunk)
    if digest.hexdigest() != SHA256:
        raise ValueError(f"Model SHA-256 mismatch. Check the file at {path}")


@pytest.fixture(scope="session")
def model_file() -> Path:
    cache = Path.home() / ".cache" / "hkpug-agent-e2e"
    target = cache / MODEL_FILE
    if target.is_file():
        verify(target)
        return target

    cache.mkdir(parents=True, exist_ok=True)
    print(f"下载 Qwen3 1.7B（1.83 GB）到 {cache}", flush=True)
    with TemporaryDirectory(dir=cache) as directory:
        temporary = Path(directory) / MODEL_FILE
        with urlopen(URL, timeout=120) as response, temporary.open("wb") as output:
            next_update = 100_000_000
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
                if output.tell() >= next_update:
                    print(f"已下载 {output.tell() // 1_000_000} MB", flush=True)
                    next_update += 100_000_000
        verify(temporary)
        temporary.replace(target)
    return target


@pytest.fixture(scope="session")
def model_id() -> str:
    """The deployment and llama.cpp must use the same model name."""
    return "qwen3-1.7b"


@pytest.fixture(scope="session")
def model_container(
    docker_network: Network, session_id: str, model_file: Path, model_id: str
) -> Iterator[DockerContainer]:
    """Load the local weights once for all tests using the Bedrock proxy."""
    container = (
        DockerContainer(
            "ghcr.io/ggml-org/llama.cpp:server"
            "@sha256:9547102e04ebb17443c8251ee0dd7fddfe4ecfe5a770d8a8dfba6ad12abc84b0"
        )
        .with_name(f"qwen-{session_id}")
        .with_network(docker_network)
        .with_volume_mapping(model_file, "/models/booking.gguf", mode="ro")
        .with_command(
            f"-m /models/booking.gguf --alias {model_id} --host 0.0.0.0 --port 8080 "
            "--no-ui --jinja --reasoning off --parallel 2 --ctx-size 8192 "
            "--threads 6 --temp 0 --seed 42"
        )
    )
    container.waiting_for(
        LogMessageWaitStrategy("listening on http").with_startup_timeout(120)
    )
    with container:
        yield container


@pytest.fixture(scope="session")
def model_internal_url(model_container: DockerContainer) -> str:
    """Only Floci needs to reach llama.cpp."""
    return f"http://{model_container.get_wrapped_container().name}:8080/v1"
