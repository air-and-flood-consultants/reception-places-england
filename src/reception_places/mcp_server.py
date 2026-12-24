"""An MCP server, so an AI assistant can ask the same three questions: reception-places-mcp"""

from __future__ import annotations

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from . import __version__, tool

server = MCPServer(
    "reception-places-england",
    version=__version__,
    instructions="Likely number of children in reception at state primary schools in England in January 2027, 2028 and 2029, from open data. Always give "
    "the range first, then the middle, and say that about 1 in 5 falls outside the range. Do not add the middles up for a council. Never call a school at risk, never rank schools, and never advise a cut, a merger or a "
    "closure from it. It does not know about new homes, changed places or closures. Never guess a school or a location.",
)


def _ask(question, *args) -> dict:
    """Pass the reason on, so the assistant can put it right instead of guessing."""
    try:
        return question(*args)
    except tool.NotFound as e:
        raise ToolError(str(e)) from e


@server.tool()
def school_reception(query: str, council: str | None = None) -> dict:
    """One state primary school in England, by name, full postcode or URN: the likely range for reception in each of the next three years, every
    intake since 2012, and what past forecasts said against what happened. Several matches come back as a list: ask the user which one. If the answer
    says that other schools have all these words, or its name is not the one the user gave, ask the user whether it is the right school."""
    return _ask(tool.school, query, council)


@server.tool()
def council_receptions(council: str) -> dict:
    """Every state primary school in an English council area with its likely ranges, in alphabetical order. It is not a ranking."""
    return _ask(tool.council, council)


@server.tool()
def receptions_near(x: float, y: float, km: float = 2.0) -> dict:
    """State primary schools within a distance of a spot in England (latitude and longitude, or easting and northing), with their likely ranges."""
    return _ask(tool.near, x, y, km)


def main():
    server.run()


if __name__ == "__main__":
    main()
