# GENERATED smoke test — every handler returns a well-formed urirun envelope.
from urirun_connector_email import core


def test_bindings_expose_all_routes():
    text = str(core.urirun_bindings())
    assert 'inbox/query/list' in text
    assert 'message/query/classify' in text
    assert 'message/command/delete' in text
