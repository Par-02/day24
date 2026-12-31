"""Day 24, Challenge 1: our own check. Can the dashboard container reach the API container?

The night merge broke this twice and pytest, check_docker and check_ci did not notice.
It reads Dockerfile and docker-compose.yml only, so Docker is not needed.
"""
import json
import shlex
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from scripts.check_docker import instructions

ROOT = Path(__file__).resolve().parent.parent


def services() -> dict:
    return yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))["services"]


def api_command() -> list[str]:
    """What the api container really runs: the compose command, else the Dockerfile CMD."""
    command = services()["api"].get("command")
    if command is None:
        lines = instructions((ROOT / "Dockerfile").read_text(encoding="utf-8"))
        command = [rest for word, rest in lines if word == "CMD"][-1]
    if isinstance(command, list):
        return [str(word) for word in command]
    return json.loads(command) if command.startswith("[") else shlex.split(command)


def option(words: list[str], name: str, default: str) -> str:
    for i, word in enumerate(words):
        if word == name:
            return words[i + 1]
        if word.startswith(name + "="):
            return word.split("=", 1)[1]
    return default


def dashboard_api_url():
    env = services()["dashboard"]["environment"]
    if isinstance(env, list):
        env = dict(item.split("=", 1) for item in env)
    return urlsplit(env["STORE_API_URL"])


def test_api_accepts_connections_from_other_containers():
    # uvicorn's default, 127.0.0.1, is reachable only from inside its own container
    assert option(api_command(), "--host", "127.0.0.1") == "0.0.0.0"


def test_dashboard_calls_the_api_service_by_name():
    assert dashboard_api_url().hostname == "api"


def test_dashboard_calls_the_port_the_api_listens_on():
    assert dashboard_api_url().port == int(option(api_command(), "--port", "8000"))
