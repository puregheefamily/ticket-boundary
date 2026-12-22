"""Tenant, contract, and tool-grant checks from the November boundary session.

The ticket table and the people are given. You decide who may read, which
status the contract accepts, and which MCP tools each person can see.
"""
from dataclasses import dataclass
from typing import Literal

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, ConfigDict, Field


class TicketQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ticket_id: str = Field(pattern=r"^T-\d{3}$")


class TicketView(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ticket_id: str
    status: Literal["open", "resolved"]


@dataclass(frozen=True)
class Actor:
    user: str
    tenant: str
    grants: frozenset[str]


TICKETS = {
    ("ABC Corp", "T-101"): "resolved",
    ("XYZ Inc", "T-102"): "closed",
    ("PQR Ltd", "T-103"): "open",
}
READ_TICKETS = "tickets:read"
READ_POLICY = "policy:read"
REFUND_POLICY = (
    "If you are not satisfied with your purchase, you can return it within 30 days for a full refund."
)

MAYA = Actor("maya", "ABC Corp", frozenset({READ_TICKETS, READ_POLICY}))
BEN = Actor("ben", "XYZ Inc", frozenset({READ_TICKETS}))
GUEST = Actor("guest", "XYZ Inc", frozenset())
PRIYA = Actor("priya", "PQR Ltd", frozenset({READ_TICKETS}))


def may_read(actor: Actor) -> bool:
    """True only when the actor has the tickets:read grant."""
    return READ_TICKETS in actor.grants


def read_ticket(query: TicketQuery, actor: Actor) -> TicketView:
    """Read one ticket for this actor's tenant.

    No tickets:read grant: raise PermissionError containing 'not authorized'.
    No row for (actor.tenant, ticket_id): raise LookupError containing 'not found'.
    Status closed: raise ValueError containing 'closed'. Do not return it.
    Otherwise return a TicketView. open and resolved are allowed.
    """
    if not may_read(actor):
        raise PermissionError("not authorized")
    status = TICKETS.get((actor.tenant, query.ticket_id))
    if status is None:
        raise LookupError("not found")
    if status == "closed":
        raise ValueError("closed")
    return TicketView(ticket_id=query.ticket_id, status=status)


def allowed_tools(actor: Actor) -> list[str]:
    """Tools this person may see, sorted alphabetically.

    add is available to every person.
    get_ticket requires tickets:read.
    read_refund_policy requires policy:read.
    """
    tools = ["add"]
    if may_read(actor):
        tools.append("get_ticket")
    if READ_POLICY in actor.grants:
        tools.append("read_refund_policy")
    return sorted(tools)


def refund_policy() -> str:
    """Return REFUND_POLICY unchanged."""
    return REFUND_POLICY


def build_mcp_server() -> FastMCP:
    """FastMCP named Support Desk.

    Tool add(a, b) returns the sum.
    Resource resource://refund_policy returns refund_policy().
    """
    server = FastMCP(name="Support Desk")

    @server.tool()
    def add(a: int, b: int) -> int:
        return a + b

    server.resource("resource://refund_policy")(refund_policy)
    return server
