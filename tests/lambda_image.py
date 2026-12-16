"""Build only the public Lambda files. Save each runtime's finished coverage file."""

import io
import tarfile
from hashlib import sha256
from pathlib import Path

from docker import DockerClient
from docker.errors import ImageNotFound
from docker.models.containers import Container

ROOT = Path(__file__).resolve().parents[1]


def build_image(docker: DockerClient, root: Path = ROOT) -> str:
    # The four stage variants share their installed dependencies but never code.
    inputs = [
        root / name
        for name in ("Dockerfile", ".dockerignore", "pyproject.toml", "uv.lock")
    ]
    inputs.extend(sorted((root / "agent_testing_demo").glob("*.py")))
    digest = sha256()
    for path in inputs:
        digest.update(path.name.encode())
        digest.update(sha256(path.read_bytes()).digest())
    tag = f"hkpug-booking-lambda:{digest.hexdigest()[:24]}"
    try:
        docker.images.get(tag)
    except ImageNotFound:
        docker.images.build(path=str(root), tag=tag, rm=True, pull=False)
    return tag


def runtime(docker: DockerClient, name: str) -> Container:
    labels = ["io.floci.service=lambda", f"io.floci.resource-id={name}"]
    matches = docker.containers.list(filters={"label": labels})
    assert len(matches) == 1, (
        f"Expected one live Lambda for {name}, found {len(matches)}"
    )
    return matches[0]


def collect_coverage(container: Container) -> None:
    # The Lambda waits for another event. Save before Floci deletes the runtime.
    container.kill(signal="SIGUSR1")
    saved = container.exec_run(
        [
            "timeout",
            "10",
            "sh",
            "-c",
            "until ls /tmp/coverage/.coverage.*.H*h >/dev/null 2>&1; do sleep 0.05; done",
        ]
    )
    assert saved.exit_code == 0, (
        f"Coverage was not saved in {container.short_id}: {saved.output!r}"
    )
    archive, _ = container.get_archive("/tmp/coverage")
    with tarfile.open(fileobj=io.BytesIO(b"".join(archive))) as files:
        (member,) = [
            item
            for item in files.getmembers()
            if item.isfile() and Path(item.name).name.startswith(".coverage.")
        ]
        content = files.extractfile(member)
        assert content is not None
        target = ROOT / f"{Path(member.name).name}.{container.short_id}"
        target.write_bytes(content.read())
