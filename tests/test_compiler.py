"""
Tests for the xvcl compiler.

Run with: pytest tests/ -v
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional

import pytest

TESTS_DIR = Path(__file__).parent
XVCL_DIR = TESTS_DIR / "xvcl"
EXPECTED_DIR = TESTS_DIR / "expected"


def compile_xvcl(source_file: Path, output_file: Optional[Path] = None) -> tuple:
    """Compile an xvcl file and return (output, stderr, returncode).

    If output_file is None, compiles to a temp file and returns its contents.
    """
    if output_file is None:
        with tempfile.NamedTemporaryFile(suffix=".vcl", delete=False) as f:
            output_file = Path(f.name)
        cleanup = True
    else:
        cleanup = False

    try:
        result = subprocess.run(
            [sys.executable, "-m", "xvcl.compiler", str(source_file), "-o", str(output_file)],
            capture_output=True,
            text=True,
            cwd=TESTS_DIR.parent,
        )

        output = output_file.read_text() if result.returncode == 0 and output_file.exists() else ""
        return output, result.stderr, result.returncode
    finally:
        if cleanup and output_file.exists():
            output_file.unlink()


def get_feature_tests() -> list[tuple[str, Path, Path]]:
    """Find all feature tests (xvcl files with matching expected files)."""
    tests = []
    for xvcl_file in sorted(XVCL_DIR.glob("*.xvcl")):
        if xvcl_file.name.startswith("error_"):
            continue
        expected_file = EXPECTED_DIR / xvcl_file.with_suffix(".vcl").name
        if expected_file.exists():
            tests.append((xvcl_file.stem, xvcl_file, expected_file))
    return tests


def get_error_tests() -> list[tuple[str, Path, list[str]]]:
    """Find all error tests (xvcl files starting with 'error_').

    Each leading '// ERROR:' line is text that must appear in the error output.
    '// ERROR-AT: N' requires the error to point at line N of the test file.
    """
    tests = []
    for xvcl_file in sorted(XVCL_DIR.glob("error_*.xvcl")):
        expected_errors = []
        for line in xvcl_file.read_text().split("\n"):
            if line.startswith("// ERROR:"):
                expected_errors.append(line.removeprefix("// ERROR:").strip())
            elif line.startswith("// ERROR-AT:"):
                line_number = line.removeprefix("// ERROR-AT:").strip()
                expected_errors.append(f"--> {xvcl_file}:{line_number}\n")
            else:
                break
        if expected_errors:
            tests.append((xvcl_file.stem, xvcl_file, expected_errors))
    return tests


def strip_ansi(text: str) -> str:
    """Remove ANSI escape codes from text."""
    import re

    return re.sub(r"\x1b\[[0-9;]*m", "", text)


class TestFeatures:
    """Tests for xvcl features that should compile successfully."""

    @pytest.mark.parametrize("name,xvcl_file,expected_file", get_feature_tests())
    def test_feature(self, name: str, xvcl_file: Path, expected_file: Path):
        """Test that xvcl compiles to expected output."""
        output, stderr, returncode = compile_xvcl(xvcl_file)

        assert returncode == 0, f"Compilation failed:\n{strip_ansi(stderr)}"

        expected = expected_file.read_text()
        assert output.strip() == expected.strip(), (
            f"Output mismatch for {name}:\n=== Expected ===\n{expected}\n=== Got ===\n{output}"
        )


class TestErrors:
    """Tests for xvcl error handling."""

    @pytest.mark.parametrize("name,xvcl_file,expected_errors", get_error_tests())
    def test_error(self, name: str, xvcl_file: Path, expected_errors: list[str]):
        """Test that xvcl produces expected error message."""
        output, stderr, returncode = compile_xvcl(xvcl_file)

        assert returncode != 0, f"Expected compilation to fail for {name}"
        stderr_clean = strip_ansi(stderr)
        for expected_error in expected_errors:
            assert expected_error in stderr_clean, (
                f"Expected error '{expected_error}' not found in:\n{stderr_clean}"
            )


class TestWarnings:
    """Tests for warnings printed by successful compilations."""

    def test_unused_const_warning(self, tmp_path: Path):
        """The warning points at the right line after a multi-line #const, without colors when piped."""
        source_file = tmp_path / "main.xvcl"
        source_file.write_text(
            '#const LIST = [\n  1,\n  2\n]\n#const UNUSED = 5\nset req.http.X = "{{LIST[0]}}";\n'
        )

        _, stderr, returncode = compile_xvcl(source_file)

        assert returncode == 0, stderr
        assert "Constant 'UNUSED' is defined but never used" in stderr
        assert f"--> {source_file}:5\n" in stderr
        assert "\x1b[" not in stderr


class TestCLI:
    """Tests for the command line."""

    def run_cli(self, source_file: Path, *args: str, **env: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "xvcl.compiler", str(source_file), *args],
            capture_output=True,
            cwd=TESTS_DIR.parent,
            env={**os.environ, **env},
        )

    def test_default_output_replaces_only_the_final_suffix(self, tmp_path: Path):
        """A .xvcl directory name must not be changed when deriving the output path."""
        source_dir = tmp_path / "sources.xvcl"
        source_dir.mkdir()
        source_file = source_dir / "main.xvcl"
        source_file.write_text("sub vcl_recv {\n}\n")

        result = self.run_cli(source_file)

        output_file = source_dir / "main.vcl"
        assert result.returncode == 0, result.stderr
        assert output_file.read_text().strip() == "sub vcl_recv {\n}"

    def test_sources_are_utf8(self, tmp_path: Path):
        """Files are always UTF-8, even when the terminal can't print the check mark."""
        (tmp_path / "names.xvcl").write_bytes('\ufeff#const NAME = "\u00e9"\n'.encode())
        source_file = tmp_path / "main.xvcl"
        source_file.write_bytes(
            '\ufeff#include "names.xvcl"\nset req.http.X = "{{NAME}}{{len(NAME)}}";\n'.encode()
        )

        result = self.run_cli(source_file, PYTHONUTF8="0", LC_ALL="en_US.ISO8859-1")

        assert result.returncode == 0, result.stderr
        output = (tmp_path / "main.vcl").read_bytes().decode()
        assert output.strip() == 'set req.http.X = "\u00e91";'

    def test_json_errors_are_only_json(self, tmp_path: Path):
        """Python warns about "\\.", but that must not be mixed with the JSON."""
        source_file = tmp_path / "main.xvcl"
        source_file.write_text('#const UNUSED = "^www\\."\n')

        result = self.run_cli(source_file, "--error-format", "json", PYTHONWARNINGS="default")

        assert result.returncode == 0
        assert json.loads(result.stderr)["diagnostics"][0]["rule"] == "unused-const"

    def test_include_skips_directories(self, tmp_path: Path):
        """A directory can't be included, so keep looking for a file."""
        (tmp_path / "backends").mkdir()
        (tmp_path / "lib").mkdir()
        (tmp_path / "lib" / "backends").write_text("sub included {\n}\n")
        source_file = tmp_path / "main.xvcl"
        source_file.write_text('#include "backends"\n')

        result = self.run_cli(source_file, "-I", str(tmp_path / "lib"))

        assert result.returncode == 0, result.stderr
        assert "sub included" in (tmp_path / "main.vcl").read_text()


FALCO_DIR = XVCL_DIR / "falco"


def get_falco_tests() -> list[tuple[str, Path]]:
    """Find all xvcl files in falco/ that should produce valid VCL for falco lint."""
    tests = []
    if not FALCO_DIR.exists():
        return tests
    for xvcl_file in sorted(FALCO_DIR.glob("*.xvcl")):
        tests.append((xvcl_file.stem, xvcl_file))
    return tests


def run_falco_lint(vcl_content: str) -> tuple[str, int]:
    """Run falco lint on VCL content. Returns (output, returncode)."""
    import shutil

    falco_path = shutil.which("falco")
    if falco_path is None:
        pytest.skip("falco not installed")

    with tempfile.NamedTemporaryFile(suffix=".vcl", delete=False, mode="w") as f:
        f.write(vcl_content)
        vcl_file = Path(f.name)

    try:
        result = subprocess.run(
            [falco_path, "lint", "-I", str(TESTS_DIR / "xvcl"), str(vcl_file)],
            capture_output=True,
            text=True,
        )
        return result.stdout + result.stderr, result.returncode
    finally:
        vcl_file.unlink()


class TestFalcoValidation:
    """Tests that compiled VCL passes falco lint."""

    @pytest.mark.parametrize("name,xvcl_file", get_falco_tests())
    def test_falco_lint(self, name: str, xvcl_file: Path):
        """Test that compiled VCL passes falco lint."""
        output, stderr, returncode = compile_xvcl(xvcl_file)
        assert returncode == 0, f"Compilation failed:\n{strip_ansi(stderr)}"

        falco_output, falco_returncode = run_falco_lint(output)
        # falco returns 1 for lint errors
        if falco_returncode != 0:
            # Ignore certain falco warnings/errors that aren't actual issues
            if "backend" in output.lower() and "first_byte_timeout" in falco_output:
                pytest.skip("falco warning about missing backend properties (not an xvcl issue)")
            assert falco_returncode == 0, (
                f"falco lint failed for {name}:\n{falco_output}\n\nGenerated VCL:\n{output}"
            )

    @pytest.mark.parametrize(
        "name,xvcl_file",
        [case for case in get_falco_tests() if case[1].with_suffix(".test.vcl").exists()],
    )
    def test_falco_runtime(self, name: str, xvcl_file: Path):
        """Test generated VCL behavior with an adjacent Falco test file."""
        import shutil

        falco_path = shutil.which("falco")
        if falco_path is None:
            pytest.skip("falco not installed")

        output, stderr, returncode = compile_xvcl(xvcl_file)
        assert returncode == 0, f"Compilation failed:\n{strip_ansi(stderr)}"

        with tempfile.TemporaryDirectory() as temp_dir:
            main_file = Path(temp_dir) / f"{name}.vcl"
            test_file = Path(temp_dir) / f"{name}.test.vcl"
            main_file.write_text(output)
            test_file.write_text(xvcl_file.with_suffix(".test.vcl").read_text())

            result = subprocess.run(
                [falco_path, "test", str(main_file)],
                capture_output=True,
                text=True,
                cwd=temp_dir,
            )

        falco_output = result.stdout + result.stderr
        assert result.returncode == 0, (
            f"falco test failed for {name}:\n{falco_output}\n\nGenerated VCL:\n{output}"
        )
