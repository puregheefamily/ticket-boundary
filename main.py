from src.boundary import MAYA, GUEST, BEN, TicketQuery, allowed_tools, read_ticket


def main() -> None:
    ticket = read_ticket(TicketQuery(ticket_id="T-101"), MAYA)
    guest_blocked = False
    try:
        read_ticket(TicketQuery(ticket_id="T-101"), GUEST)
    except PermissionError:
        guest_blocked = True
    names = ", ".join(allowed_tools(MAYA))
    print("=== TICKET BOUNDARY REPORT ===")
    print(f"Maya T-101: {ticket.status}")
    print(f"Guest blocked: {guest_blocked}")
    print(f"Tools for Maya: {names}")


if __name__ == "__main__":
    main()
