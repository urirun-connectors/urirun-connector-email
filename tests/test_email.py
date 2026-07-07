# GENERATED smoke test — every handler returns a well-formed urirun envelope.
from urirun_connector_email import core


def test_bindings_expose_all_routes():
    text = str(core.urirun_bindings())
    assert 'inbox/query/list' in text
    assert 'message/query/classify' in text
    assert 'message/command/delete' in text


class _FakeIMAP:
    """In-memory IMAP4_SSL double: a Junk folder + one spam and one ham message in INBOX.

    ``mailboxes`` lives on the class so it survives across instances -- real IMAP handlers
    open a fresh connection (a fresh IMAP4_SSL(...)) per call, same as the mailbox server.
    """

    mailboxes = {
        "INBOX": {b"1": b"ham", b"2": b"spam"},
        "Junk": {},
    }
    _headers = {
        b"1": (b"From: friend@example.com\r\nSubject: Lunch tomorrow?\r\nDate: today\r\n"),
        b"2": (b"From: prize@lottery.biz\r\nSubject: You are a WINNER, click here\r\nDate: today\r\n"),
    }

    def __init__(self, host):
        self.host = host
        self._selected = "INBOX"

    def login(self, user, password):
        return "OK", [b"logged in"]

    def select(self, folder):
        self._selected = folder
        return "OK", [b"1"]

    def list(self):
        names = [f'(\\HasNoChildren) "/" "{name}"'.encode() for name in self.mailboxes]
        return "OK", names

    @staticmethod
    def _key(u):
        return u.encode() if isinstance(u, str) else u

    def uid(self, command, *args):
        command = command.lower()
        box = self.mailboxes[self._selected]
        if command == "search":
            return "OK", [b" ".join(sorted(box))]
        if command == "fetch":
            u = self._key(args[0])
            return "OK", [(b"1 (BODY[HEADER])", self._headers[u])]
        if command == "move":
            u, dest = self._key(args[0]), args[1]
            self.mailboxes[dest][u] = box.pop(u)
            return "OK", [b"done"]
        if command == "copy":
            u, dest = self._key(args[0]), args[1]
            self.mailboxes[dest][u] = box[u]
            return "OK", [b"done"]
        if command == "store":
            return "OK", [b"done"]
        raise AssertionError(f"unexpected uid command {command!r}")

    def expunge(self):
        return "OK", [b"done"]

    def logout(self):
        return "OK", [b"bye"]


def test_review_then_move_spam_to_junk(monkeypatch):
    """Live-shaped test for IFURI-033: folders -> inbox -> classify -> move, against a fake IMAP."""
    monkeypatch.setattr("imaplib.IMAP4_SSL", _FakeIMAP)

    fr = core.folders_query_list("imap.example.com", "me@example.com", "app-pass")
    assert fr["ok"] and fr["junk_folder"] == "Junk"

    il = core.inbox_query_list("imap.example.com", "me@example.com", "app-pass", limit=50)
    assert il["ok"] and il["count"] == 2

    cl = core.message_query_classify(il["messages"])
    assert cl["spam_count"] == 1
    spam_uids = cl["spam_uids"]
    assert spam_uids == ["2"]

    mv = core.message_command_move("imap.example.com", "me@example.com", "app-pass",
                                    dest=fr["junk_folder"], uids=spam_uids)
    assert mv["ok"] and mv["count"] == 1 and mv["moved"] == ["2"]

    il2 = core.inbox_query_list("imap.example.com", "me@example.com", "app-pass", limit=50)
    remaining_uids = {m["uid"] for m in il2["messages"]}
    assert remaining_uids == {"1"}
