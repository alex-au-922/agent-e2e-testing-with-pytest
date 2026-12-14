"""Keep the verified model weights outside both the checkout and test copies."""

import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

MODEL_FILE = "Qwen3-1.7B-Q8_0.gguf"
URL = (
    "https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/"
    "90862c4b9d2787eaed51d12237eafdfe7c5f6077/" + MODEL_FILE
)
SHA256 = "061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a"


def verify(path: Path) -> None:
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != SHA256:
            raise ValueError(f"Model SHA-256 mismatch. Check the file at {path}")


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
