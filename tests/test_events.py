"""Tests unitaires du parsing et de la normalisation des logs HDFS."""
from datetime import datetime
from src.events import norm_content, norm_token, parse_line


def test_parse_valid_hdfs_line():
    line = "081109 203518 143 INFO dfs.DataNode: Receiving block blk_123 from 10.0.0.1"
    parsed = parse_line(line)
    assert parsed is not None
    ts, level, component, block_id, content = parsed
    assert ts == datetime(2008, 11, 9, 20, 35, 18)
    assert level == "INFO"
    assert component == "dfs.DataNode"
    assert block_id == "blk_123"
    assert "Receiving block" in content


def test_parse_rejects_malformed_line():
    assert parse_line("this is not an HDFS log line") is None


def test_parse_rejects_invalid_date():
    assert parse_line("081332 203518 143 INFO dfs.DataNode: block blk_123") is None


def test_parse_rejects_line_without_block_id():
    assert parse_line("081109 203518 143 INFO dfs.DataNode: operation completed") is None


def test_normalization_replaces_tokens_containing_digits():
    assert norm_token("blk_123") == "<*>"
    assert norm_token("DataNode") == "DataNode"
    assert norm_content("Receiving blk_123 from node42") == "Receiving <*> from <*>"
