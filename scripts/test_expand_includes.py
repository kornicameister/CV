import subprocess
import sys
from pathlib import Path

import pytest
import yaml

SCRIPT = Path(__file__).parent / "expand_includes.py"


def run_script(cv: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(cv)],
        capture_output=True,
        text=True,
    )


@pytest.fixture
def cv(tmp_path: Path) -> Path:
    path = tmp_path / "cv.yml"
    path.write_text("name: Jane\njobs:\n  - !include jobs/first.yml\n")
    (tmp_path / "jobs").mkdir()
    return path


def test_expand_given_existing_include_should_inline_its_content(cv: Path) -> None:
    (cv.parent / "jobs/first.yml").write_text("start: 10.2024\nend: now\n")

    result = run_script(cv)

    assert result.returncode == 0, result.stderr
    assert yaml.safe_load(result.stdout) == {
        "name": "Jane",
        "jobs": [{"start": 10.2024, "end": "now"}],
    }


def test_expand_given_missing_include_should_fail_naming_the_file(cv: Path) -> None:
    result = run_script(cv)

    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == (
        f"Error: {cv.parent / 'jobs/first.yml'} not found (included from {cv})\n"
    )


def test_expand_given_missing_nested_include_should_name_the_including_file(
    cv: Path,
) -> None:
    first = cv.parent / "jobs/first.yml"
    first.write_text("tasks: !include tasks.yml\n")

    result = run_script(cv)

    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == (
        f"Error: {cv.parent / 'jobs/tasks.yml'} not found (included from {first})\n"
    )


@pytest.mark.parametrize("value", ["10.2020", "1.2010", "1.50", "010", "12:30"])
def test_expand_given_unquoted_number_that_changes_should_fail_with_location(
    cv: Path,
    value: str,
) -> None:
    first = cv.parent / "jobs/first.yml"
    first.write_text(f"company: Acme\nstart: {value}\n")

    result = run_script(cv)

    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.startswith(f"Error: {first}:2: {value} ")
    assert f"'{value}'" in result.stderr


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("'10.2020'", "10.2020"),
        ('"10.2020"', "10.2020"),
        ("10.2024", 10.2024),
        ("1396508", 1396508),
        ("2010-2014", "2010-2014"),
    ],
)
def test_expand_given_value_that_keeps_its_digits_should_pass(
    cv: Path,
    raw: str,
    expected: str | float,
) -> None:
    (cv.parent / "jobs/first.yml").write_text(f"start: {raw}\n")

    result = run_script(cv)

    assert result.returncode == 0, result.stderr
    assert yaml.safe_load(result.stdout)["jobs"] == [{"start": expected}]
