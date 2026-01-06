def test_create_memory(kinic, mock_native_lib):
    mid = kinic.create("My Memory", "Description")
    assert mid == "mock-memory-id"
    mock_native_lib.create_memory.assert_called_with("test-identity", "My Memory", "Description", ic=False)

def test_list_memories(kinic, mock_native_lib):
    mems = kinic.list()
    assert mems == ["mock-memory-id"]
    mock_native_lib.list_memories.assert_called_with("test-identity", ic=False)

def test_insert_markdown(kinic, mock_native_lib):
    count = kinic.insert_markdown("mid", "tag", "content")
    assert count == 1
    mock_native_lib.insert_memory.assert_called_with("test-identity", "mid", "tag", text="content", ic=False)

def test_search(kinic, mock_native_lib):
    results = kinic.search("mid", "query")
    assert len(results) == 2
    assert results[0][0] == 0.9
    mock_native_lib.search_memories.assert_called_with("test-identity", "mid", "query", ic=False)
