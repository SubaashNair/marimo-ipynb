"""Start a real marimo server for browser acceptance tests."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

import pytest

pytest.importorskip("pytest_playwright")

ROOT = Path(__file__).resolve().parents[2]


def serve_viewer(tmp_path_factory, filename):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    log_path = tmp_path_factory.mktemp("marimo") / "server.log"
    with log_path.open("w") as log:
        proc = subprocess.Popen(
            [sys.executable, "-m", "marimo", "run", filename,
             "--host", "127.0.0.1", "--port", str(port), "--headless"],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
            env={**os.environ, "PYTHONUNBUFFERED": "1"},
        )
        try:
            for _ in range(120):
                if proc.poll() is not None:
                    pytest.fail(log_path.read_text())
                try:
                    with urlopen(url, timeout=1) as response:
                        if response.status == 200:
                            break
                except OSError:
                    time.sleep(0.5)
            else:
                pytest.fail("marimo server startup timed out:\n" + log_path.read_text())
            yield url
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()

@pytest.fixture(scope="session")
def viewer_url(tmp_path_factory):
    subprocess.run([sys.executable, "examples/generate_benchmark.py"], cwd=ROOT, check=True)
    yield from serve_viewer(tmp_path_factory, "examples/benchmark_viewer.py")


@pytest.fixture(scope="session")
def rich_viewer_url(tmp_path_factory):
    yield from serve_viewer(tmp_path_factory, "examples/rich_table_viewer.py")


@pytest.fixture(scope="session")
def plotly_viewer_url(tmp_path_factory):
    yield from serve_viewer(tmp_path_factory, "examples/plotly_viewer.py")


@pytest.fixture(scope="session")
def presentation_viewer_url(tmp_path_factory):
    yield from serve_viewer(tmp_path_factory, "examples/presentation_viewer.py")
