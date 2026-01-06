import pytest
from unittest.mock import MagicMock
import sys
import os

# Ensure we can import kinic_py from source
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

@pytest.fixture
def mock_native_lib():
    """Mock the native _lib module"""
    # We cheat a bit by patching kinic_py.native BEFORE it is imported/used 
    # or by patching where it is used.
    # Since kinic_py imports _lib as native, we patch kinic_py.native
    with pytest.MonkeyPatch.context() as mp:
        mock = MagicMock()
        # Setup common return values
        mock.create_memory.return_value = "mock-memory-id"
        mock.list_memories.return_value = ["mock-memory-id"]
        mock.insert_memory.return_value = 1
        mock.search_memories.return_value = [(0.9, "Result 1"), (0.8, "Result 2")]
        mock.ask_ai.return_value = MagicMock(prompt="Prompt", response="Answer")
        # For raw tuple return in updated bindings
        # The binding returns (prompt, response) tuple actually? 
        # Checking memories.py: return ask_ai(...) -> tuple[str, str]
        # Checking lib.rs: Ok((result.prompt, result.response))
        # So we should mock return value as tuple
        mock.ask_ai.return_value = ("Prompt", "Answer")
        
        # We need to patch where the native module is USED, which is inside memories.py
        # memories.py imports it as 'native'
        mp.setattr("kinic_py.memories.native", mock)
        mp.setattr("kinic_py.native", mock)
        yield mock

@pytest.fixture
def kinic(mock_native_lib):
    from kinic_py import KinicMemories
    return KinicMemories("test-identity")
