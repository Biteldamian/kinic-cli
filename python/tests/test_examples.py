
import subprocess
import sys
import os

# Helper to run script
def run_example(script_name, args):
    script_path = os.path.join(os.path.dirname(__file__), '../examples', script_name)
    cmd = [sys.executable, script_path] + args
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result

def test_full_demo_help():
    """Check if full_demo.py help runs"""
    res = run_example('full_demo.py', ['--help'])
    assert res.returncode == 0
    assert "Kinic SDK Full Demo" in res.stdout

def test_secure_team_memory_help():
    """Check if secure_team_memory.py help runs"""
    res = run_example('secure_team_memory.py', ['--help'])
    assert res.returncode == 0
    assert "Setup a Secure Team Memory" in res.stdout

def test_rag_payment_flow_help():
    """Check if rag_payment_flow.py help runs"""
    res = run_example('rag_payment_flow.py', ['--help'])
    assert res.returncode == 0
    assert "RAG Driven Payment Agent" in res.stdout

# Note: We avoid running actual canister creations in CI/Test unless we have a mocked env or local replica
# but checking help ensures imports and syntax are correct.
