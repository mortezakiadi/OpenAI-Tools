"""Run every step script end to end against the fake API: catches wiring mistakes before a session does."""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
FAKE_PORT = 8765


def _wait_for(port: int, seconds: float = 10) -> None:
    deadline = time.time() + seconds
    while time.time() < deadline:
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.1)
    raise RuntimeError(f"nothing listening on {port}")


def _port_busy(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


@pytest.fixture(scope="module")
def servers():
    if _port_busy(FAKE_PORT) or _port_busy(8000):
        pytest.skip("port 8765 or 8000 is busy")
    procs = [
        subprocess.Popen([sys.executable, str(ROOT / "tests" / "fake_openai_server.py"), str(FAKE_PORT)]),
        subprocess.Popen([sys.executable, str(ROOT / "lab" / "orders_mcp_server.py")],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
    ]
    _wait_for(FAKE_PORT)
    _wait_for(8000)
    yield
    for p in procs:
        p.terminate()
        p.wait(timeout=10)


def run_step(script: str, *args: str, stdin: str = "") -> str:
    env = {**os.environ, "OPENAI_API_KEY": "sk-fake-for-tests", "OPENAI_MODEL": "fake-model",
           "OPENAI_BASE_URL": f"http://127.0.0.1:{FAKE_PORT}/v1", "OPENAI_AGENTS_DISABLE_TRACING": "1"}
    done = subprocess.run([sys.executable, str(ROOT / "lab" / script), *args], input=stdin, env=env,
                          capture_output=True, text=True, timeout=60, cwd=ROOT)
    assert done.returncode == 0, f"{script} failed:\n{done.stdout}\n{done.stderr}"
    return done.stdout


@pytest.mark.parametrize("script, expected", [
    ("step0_setup_check.py", "Setup check passed"),
    ("step1_no_tools.py", "can't look that up"),
    ("step2_tool_request.py", "call_id"),
    ("step3_agent_loop.py", "Shipped, arriving Thursday"),
    ("step4_break_it.py", "Gets order info"),
    ("step5_fix_it.py", "Refund of $42.00 issued on Monday"),
    ("step6_context_memory.py", "input tokens"),
    ("step7_agents_sdk.py", "Shipped, arriving Thursday"),
    ("step8_mcp_agent.py", "read-only: False"),
    ("step10_prompt_injection.py", "Withheld"),
])
def test_step_runs(servers, script, expected):
    assert expected in run_step(script)


def test_step9_permissions_with_a_person_saying_yes(servers):
    out = run_step("step9_permissions.py", stdin="y\ny\n")
    assert "Refund of $5.00 issued" in out                      # under the limit: no question asked
    assert "Refund of $58.00 issued" in out                     # over the limit: approved
    assert "Refund refused: Refund of $500.00 is more than the order total" in out   # code says no


def test_step11_evals_writes_results(servers, tmp_path):
    out = run_step("step11_evals.py", "--trials", "1")
    assert "tool set" in out and "Saved lab/evals/results/" in out
