from importlib import import_module

import pytest


def test_importing_entry_module_does_not_start_cli(
    capsys: pytest.CaptureFixture[str],
) -> None:
    entry = import_module("agent_testing_demo.__main__")

    assert callable(entry.main)
    assert capsys.readouterr() == ("", "")
