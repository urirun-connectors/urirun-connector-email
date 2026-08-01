# Author: Tom Sapletta · https://tom.sapletta.com
# Part of the ifURI solution.
"""Route contracts for the current headless IMAP email surface."""
from __future__ import annotations

from urirun_connectors_toolkit.contract_gate import Contract

_HEAD = {"ok": "const:true", "connector": "const:email"}
_REMOTE_ERRORS = ("unauthenticated", "unreachable")
_CREDS = {"imap_host": "?str", "user": "?str", "password": "?str"}

CONTRACTS: dict[str, Contract] = {
    "inbox/query/list": Contract(
        version="v1", effect="query",
        inp={**_CREDS, "folder": "?str", "limit": "?int"},
        out={**_HEAD, "action": "const:email-list", "count": "int", "messages": "list"},
        errors=_REMOTE_ERRORS,
        examples=({
            "payload": {"imap_host": "imap.example.com", "user": "me@example.com", "password": "secret"},
            "result": {"ok": True, "connector": "email", "action": "email-list", "count": 0, "messages": []},
        },),
    ),
    "message/query/classify": Contract(
        version="v1", effect="query", inp={"messages": "?list"},
        out={**_HEAD, "action": "const:email-classify", "classified": "list",
             "spam_count": "int", "spam_uids": "list"},
        examples=({
            "payload": {"messages": [{"uid": "1", "subject": "Lottery winner", "from": "x@example.com"}]},
            "result": {"ok": True, "connector": "email", "action": "email-classify",
                       "classified": [{"uid": "1", "subject": "Lottery winner", "from": "x@example.com",
                                       "spam": True, "score": 2, "reasons": ["winner", "lottery"]}],
                       "spam_count": 1, "spam_uids": ["1"]},
        },),
    ),
    "folders/query/list": Contract(
        version="v1", effect="query", inp=_CREDS,
        out={**_HEAD, "action": "const:email-folders", "folders": "list", "junk_folder": "?str"},
        errors=_REMOTE_ERRORS,
        examples=({
            "payload": {"imap_host": "imap.example.com", "user": "me@example.com", "password": "secret"},
            "result": {"ok": True, "connector": "email", "action": "email-folders",
                       "folders": ["INBOX", "Junk"], "junk_folder": "Junk"},
        },),
    ),
    "message/command/delete": Contract(
        version="v1", effect="command", reversible=False,
        inp={**_CREDS, "folder": "?str", "uids": "?list"},
        out={**_HEAD, "action": "const:email-delete", "deleted": "list", "count": "int"},
        errors=("precondition-unmet", *_REMOTE_ERRORS),
        examples=({
            "payload": {"imap_host": "imap.example.com", "user": "me@example.com",
                        "password": "secret", "uids": ["1"]},
            "result": {"ok": True, "connector": "email", "action": "email-delete",
                       "deleted": ["1"], "count": 1},
        },),
    ),
    "message/command/move": Contract(
        version="v1", effect="command", reversible=True, inverse_route="message/command/move",
        inp={**_CREDS, "folder": "?str", "dest": "?str", "uids": "?list"},
        out={**_HEAD, "action": "const:email-move", "dest": "str", "moved": "list", "count": "int"},
        errors=("precondition-unmet", *_REMOTE_ERRORS),
        examples=({
            "payload": {"imap_host": "imap.example.com", "user": "me@example.com",
                        "password": "secret", "dest": "Junk", "uids": ["1"]},
            "result": {"ok": True, "connector": "email", "action": "email-move",
                       "dest": "Junk", "moved": ["1"], "count": 1},
        },),
    ),
    "doctor/query/report": Contract(
        version="v1", effect="query", inp={},
        out={**_HEAD, "version": "str", "status": "const:ready"},
        examples=({"payload": {}, "result": {"ok": True, "connector": "email",
                                               "version": "0.1.0", "status": "ready"}},),
    ),
}
