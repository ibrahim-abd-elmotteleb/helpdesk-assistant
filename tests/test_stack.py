"""Needs the Docker services: docker compose up --build --wait"""

import subprocess

import httpx
import pytest

pytestmark = pytest.mark.stack


def test_everything_is_healthy():
    response = httpx.get("http://localhost:8100/health", timeout=20)
    assert response.status_code == 200, response.text


@pytest.mark.parametrize("queue", ["tickets", "documents"])
def test_each_worker_does_only_its_own_jobs(queue):
    code = (
        f"from helpdesk.worker import ping_{queue} as job\n"
        "result = job.delay()\n"
        "print(result.get(timeout=20), result.status)"
    )
    command = ["docker", "compose", "exec", "-T", "api", "python", "-c", code]
    done = subprocess.run(command, capture_output=True, text=True, timeout=60)  # noqa: S603
    assert done.stdout.split() == [queue, "SUCCESS"], done.stderr
