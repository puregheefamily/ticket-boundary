# NOV3 — Ticket Boundary

A person, a tenant, and a contract are three different checks. Edit only `src/boundary.py`. The people and the ticket table are already filled in.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

`.env` must not be committed. No provider key is required.

## Who can read what

| Person | Tenant | Grants | T-101 | T-102 | T-103 |
|---|---|---|---|---|---|
| Maya | ABC Corp | tickets and policy | resolved | not found | not found |
| Ben | XYZ Inc | tickets | not found | closed, refused | not found |
| Priya | PQR Ltd | tickets | not found | not found | open |
| Guest | XYZ Inc | none | not authorized | not authorized | not authorized |

`T-102` exists, and Ben's tenant matches, but the status is `closed`. The contract allows only `open` and `resolved`, so raise `ValueError` and include the word `closed`. Do not return that row.

A ticket id must look like `T-101`. An extra field on the query is rejected by the model.

## Tools

| Person | Tools, in alphabetical order |
|---|---|
| Guest | `add` |
| Ben or Priya | `add`, `get_ticket` |
| Maya | `add`, `get_ticket`, `read_refund_policy` |

The refund policy sentence is the one already stored in `REFUND_POLICY`. The MCP server name is `Support Desk`. `add(2, 3)` is 5.

```text
=== TICKET BOUNDARY REPORT ===
Maya T-101: resolved
Guest blocked: True
Tools for Maya: add, get_ticket, read_refund_policy
```

## Reflection

1. Why can Ben not read T-101 even though he has tickets:read?
2. Why is a closed ticket refused even though the row exists?
