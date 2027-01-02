from pathlib import Path
from unittest.mock import patch

from scripts import validate


FIXTURES = Path(__file__).parent / "fixtures"


def check_entries(folder):
    with patch.object(validate, "ROOT", FIXTURES / folder), patch.object(validate, "errors", []):
        return validate.main(), validate.errors


def test_rejects_tool_evidence_without_report():
    status, errors = check_entries("bad")
    assert status == 1
    assert len(errors) == 1
    assert "mcp-servers/example/server.yaml: evidence is 'tool' but no report" in errors[0]


def test_accepts_untested_server_without_report():
    status, errors = check_entries("good")
    assert status == 0
    assert errors == []
