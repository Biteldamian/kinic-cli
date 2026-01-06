import os
from unittest.mock import MagicMock
from kinic_py import FileIngester

def test_ingest_directory(kinic, tmp_path):
    # Setup dummy directory
    d = tmp_path / "docs"
    d.mkdir()
    p1 = d / "doc1.md"
    p1.write_text("# Doc 1")
    p2 = d / "doc2.txt"
    p2.write_text("Text file")
    
    # Mock kinic methods
    kinic.insert_markdown_file = MagicMock(return_value=1)
    
    ingester = FileIngester(kinic)
    total = ingester.ingest_directory("mid", str(d))
    
    assert total == 2
    assert kinic.insert_markdown_file.call_count == 2
