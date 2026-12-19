import subprocess
import sys
from pathlib import Path


def test_it_exits_with_code_one_without_username() -> None:
    project = Path(__file__).resolve().parents[2]

    result = subprocess.run(
        [sys.executable, "cli.py"], cwd=project, capture_output=True, text=True, check=False
    )

    assert result.returncode == 1
    assert "No such argument: username" in result.stdout
