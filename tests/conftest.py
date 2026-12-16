"""Register fixture modules and isolate each pytest run's coverage data."""

import pytest

from tests.fixtures import ROOT

pytest_plugins = (
    "tests.fixtures.docker",
    "tests.fixtures.bedrock",
    "tests.fixtures.floci",
    "tests.fixtures.proxy",
    "tests.fixtures.dynamodb",
    "tests.fixtures.lambdas",
)


def pytest_sessionstart(session: pytest.Session) -> None:
    """Keep saved HTML reports when collecting tests or inspecting fixtures."""
    if session.config.option.collectonly or session.config.option.setupplan:
        return
    folder = ROOT / "output/coverage"
    folder.mkdir(parents=True, exist_ok=True)
    for data in folder.glob(".coverage*"):
        if data.is_file():
            data.unlink()
