
from app.mcp_server.tools import (
    create_note_tool,
    list_notes_tool,
    search_notes_tool
)


def test_mcp_note_tools():
    result = create_note_tool(
        "MCP test note",
        "Testing MCP note creation."
    )

    assert result["success"] is True

    notes = list_notes_tool()
    assert len(notes) > 0

    found = search_notes_tool("MCP test note")
    assert len(found) > 0
